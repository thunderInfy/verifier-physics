"""From the bytes of a spec to its order of consistency, in Lean.

    uv run python research/bytes-to-order/check.py write      # LaxWendroff.lean from the spec on disk
    uv run python research/bytes-to-order/check.py build      # the three modules, timed
    uv run python research/bytes-to-order/check.py measure    # LaxWendroff.lean and an imports-only file, 3 runs each
    uv run python research/bytes-to-order/check.py mutants    # changed specs, and one that must still pass

`--packages DIR` is a `.lake/packages` with a built Mathlib (default: lean/.lake/packages). It is only read. Our own
modules and scratch files go to lean/.lake/build/bytes-to-order. build, measure and mutants write their part of
runs.json. Nothing in this script is trusted by the theorems except the copy of the bytes, which `write` makes and
tests/test_bytes_to_order.py compares with the disk.
"""
import argparse
import ast
import json
import os
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEAN = ROOT / "lean"
OUT = LEAN / ".lake/build/bytes-to-order"
SPEC = ROOT / "schemes/advection-lax-wendroff.json"
READER = ROOT / "research/milestone-burgers/SpecReader.lean"
GENERATED = HERE / "LaxWendroff.lean"
RECORD = HERE / "runs.json"
HEADER = "import Mathlib.Data.Real.Sqrt\n"
AXIOMS = "".join(f"'BytesToOrder.{t}' depends on axioms: [propext, Classical.choice, Quot.sound]\n"
                 for t in ("bytes_to_order", "bytes_not_order_three"))
REFUSED = """theorem refused : (readJson bytes).isSome = true ∧ readSpec bytes = none := by decide +kernel
#print axioms refused
end BytesToOrder
"""

FLUX = '"a*(uL + uR)/2 - a^2*lam*(uR - uL)/2"'
MUTANTS = {
    "1 second term /2 to /3": (FLUX, FLUX[:-2] + '3"'),
    "2 claimed order 2 to 3": ('"consistent_order": 2', '"consistent_order": 3'),
    "3 PDE flux a*u to 2*a*u": ('"flux": "a*u"', '"flux": "2*a*u"'),
    "4 sign of the second term": (FLUX, FLUX.replace(" - a^2", " + a^2")),
    "5 extra update key": (FLUX, FLUX + ',\n  "update": "u0"'),
    "6 consistent_order_p not named": ('  "consistent_order_p",\n', ""),
    "control: a = 3/2": ('"a": "1"', '"a": "3/2"'),
}
EXPECTED = {"1": ["moments"], "2": ["moments"], "3": ["pde_flux"], "4": ["moments"], "5": ["reads"], "6": ["reads"]}


def tree(text: str, names: list[str]) -> str:
    """The formula as a Lean term. Python's grammar agrees with the reader's on these texts; if not, `reads` fails."""
    def go(e) -> str:
        match e:
            case ast.Name(id=n):
                return f"(.var {names.index(n)})"
            case ast.Constant(value=int(n)):
                return f"(.num {n})"
            case ast.BinOp(left=x, op=ast.Div(), right=ast.Constant(value=int(n))):
                return f"(.divNum {go(x)} {n})"
            case ast.BinOp(left=x, op=ast.Pow(), right=ast.Constant(value=int(n))):
                return f"(.pow {go(x)} {n})"
            case ast.BinOp(left=x, op=ast.Add() | ast.Sub() | ast.Mult() as op, right=y):
                return f"(.{ {'Add': 'add', 'Sub': 'sub', 'Mult': 'mul'}[type(op).__name__]} {go(x)} {go(y)})"
        raise ValueError(f"not in the fragment: {ast.dump(e)}")
    return go(ast.parse(text.replace("^", "**"), mode="eval").body)


def source(raw: bytes, name: str) -> str:
    spec = json.loads(raw)
    rows = [raw[i:i + 64] for i in range(0, len(raw), 64)]
    return (HERE / "Order.lean.in").read_text() % {
        "name": name, "count": len(raw),
        "rows": ",\n".join(f"  ({len(r)}, 0x{r.hex()})" for r in rows),
        "pde": tree(spec["pde"]["flux"], ["u", "a"]),
        "flux": tree(spec["scheme"]["numerical_flux"], ["uL", "uR", "a", "lam"]),
        "a": spec["params"]["a"], "order": spec["claims"]["consistent_order"]}


def mutant(raw: bytes, key: str) -> bytes:
    old, new = (s.encode() for s in MUTANTS[key])
    assert raw.count(old) == 1, key
    return raw.replace(old, new)


def lean(packages: Path, path: Path, *args: str) -> dict:
    """One Lean process under /usr/bin/time -v."""
    paths = [OUT, *sorted(packages.glob("*/.lake/build/lib/lean"))]
    env = os.environ | {"LEAN_PATH": os.pathsep.join(map(str, paths))}
    p = subprocess.run(["/usr/bin/time", "-v", "lean", "-DwarningAsError=true", *args, str(path)], cwd=LEAN, env=env,
                       capture_output=True, text=True)
    m, s = re.search(r"Elapsed.*: (?:0:)?(\d+):([\d.]+)$", p.stderr, re.M).groups()
    kb = re.search(r"Maximum resident set size \(kbytes\): (\d+)", p.stderr)[1]
    return {"exit": p.returncode, "wall_s": round(60 * int(m) + float(s), 2), "peak_kb": int(kb),
            "output": p.stdout.replace(str(path), path.name)}


def record(part: str, value) -> None:
    old = json.loads(RECORD.read_text()) if RECORD.exists() else {}
    RECORD.write_text(json.dumps(old | {part: value}, indent=1, ensure_ascii=False) + "\n")


def build(packages: Path, everything: bool) -> bool:
    """Compile what changed since the last build, and everything after it. `--all` compiles all three."""
    done = json.loads(RECORD.read_text()).get("build", {}) if RECORD.exists() and not everything else {}
    fresh = True
    for name, text in {"SpecReader": HEADER + READER.read_text(), "OneSpec": (HERE / "OneSpec.lean").read_text(),
                       "ThreePoint": (HERE / "ThreePoint.lean").read_text()}.items():
        path = OUT / f"{name}.lean"
        fresh = fresh and name in done and path.exists() and path.read_text() == text
        if fresh:
            continue
        path.write_text(text)
        done.pop(name, None)
        r = lean(packages, path, "-o", str(OUT / f"{name}.olean"))
        print(name, r["exit"], r["wall_s"], "s", r["peak_kb"], "kB\n" + r["output"])
        if r["exit"]:
            return False
        done[name] = r
        record("build", done)
    return True


def measure(packages: Path) -> bool:
    bare = OUT / "ImportsOnly.lean"
    bare.write_text("import ThreePoint\n")
    runs = {"imports_only": [], "LaxWendroff": []}
    for _ in range(3):
        runs["imports_only"].append(lean(packages, bare))
        runs["LaxWendroff"].append(lean(packages, GENERATED))
    for name, rs in runs.items():
        print(name, *rs, sep="\n  ")
    record("measure", runs)
    return all(r["exit"] == 0 for r in runs["imports_only"]) and all(
        r["exit"] == 0 and r["output"] == AXIOMS for r in runs["LaxWendroff"])


def mutants(packages: Path) -> bool:
    raw, done = SPEC.read_bytes(), {}
    for i, key in enumerate(MUTANTS):
        path = OUT / f"Mutant{i}.lean"
        path.write_text(source(mutant(raw, key), f"a changed spec ({key})"))
        r = lean(packages, path)
        lines = path.read_text().split("\n")
        at = [int(n) for n in re.findall(r":(\d+):\d+: error", r["output"])]
        r["fails_in"] = [next(m[1] for x in reversed(lines[:n]) if (m := re.match(r"theorem (\w+)", x))) for n in at]
        if r["fails_in"] == ["reads"]:  # refused by readSpec, and not because the JSON is broken
            why = path.read_text().split("theorem reads ")[0] + REFUSED
            path = OUT / f"Mutant{i}Refused.lean"
            path.write_text(why)
            r["valid_json_but_refused"] = lean(packages, path)
        done[key] = r
        print(f"== {key}: exit {r['exit']}, fails in {r['fails_in']}\n{r['output']}{r.get('valid_json_but_refused', '')}")
    record("mutants", done)
    return all((r["exit"] == 0 and r["output"] == AXIOMS) if k.startswith("control") else r["fails_in"] == EXPECTED[k[0]]
               for k, r in done.items())


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("what", choices=["write", "build", "measure", "mutants"])
    ap.add_argument("--packages", type=Path, default=LEAN / ".lake/packages")
    ap.add_argument("--all", action="store_true", help="build: also what has not changed")
    a = ap.parse_args()
    if a.what == "write":
        GENERATED.write_text(source(SPEC.read_bytes(), str(SPEC.relative_to(ROOT))))
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    packages = a.packages.resolve()
    if a.what == "build":
        return 0 if build(packages, a.all) else 1
    return 0 if {"measure": measure, "mutants": mutants}[a.what](packages) else 1


if __name__ == "__main__":
    raise SystemExit(main())
