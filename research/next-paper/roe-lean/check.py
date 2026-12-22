"""A first Lean step for the depth-positivity bound of Roe's scheme.

    uv run python research/next-paper/roe-lean/check.py write     # RoeProblem.lean and Leaves.lean
    uv run python research/next-paper/roe-lean/check.py build     # compile what changed, in order, timed

`--packages DIR` is a `.lake/packages` with a built Mathlib (default: lean/.lake/packages). It is only read. Our own
modules and scratch files go to lean/.lake/build/roe-lean. Nothing in this script is trusted by the theorems except the
copy of the bytes, which `write` makes and tests/test_roe_lean.py compares with the disk.
"""
import argparse
import ast
import json
import os
import re
import subprocess
from pathlib import Path

import leaves

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LEAN = ROOT / "lean"
OUT = LEAN / ".lake/build/roe-lean"
FIXTURES = HERE.parent / "derived-cfl/fixtures"
PROBLEM = FIXTURES / "problem.json"
READER = ROOT / "research/milestone-burgers/SpecReader.lean"
RECORD = HERE / "runs.json"
HEADER = "import Mathlib.Data.Real.Sqrt\n"
MODULES = ["SpecReader", "Statement", "RoeProblem", "Failing", "Checker", "SignCase", "Leaves"]


def tree(text: str, names: list[str]) -> str:
    """The formula as a Lean term. If Python and the reader disagree on a text, `reads` fails."""
    def go(e) -> str:
        match e:
            case ast.Name(id=n):
                return f"(.var {names.index(n)})"
            case ast.Constant(value=int(n)):
                return f"(.num {n})"
            case ast.UnaryOp(op=ast.USub(), operand=x):
                return f"(.neg {go(x)})"
            case ast.BinOp(left=x, op=ast.Pow(), right=ast.Constant(value=int(n))):
                return f"(.pow {go(x)} {n})"
            case ast.BinOp(left=x, op=op, right=y):
                return f"(.{ {'Add': 'add', 'Sub': 'sub', 'Mult': 'mul', 'Div': 'div'}[type(op).__name__]} {go(x)} {go(y)})"
            case ast.Call(func=ast.Name(id="sqrt" | "abs" | "min" as f), args=xs):
                return f"(.{f} {' '.join(map(go, xs))})"
        raise ValueError(f"not in the fragment: {ast.dump(e)}")
    return go(ast.parse(text.strip().replace("^", "**"), mode="eval").body)


def problem_source(raw: bytes, name: str) -> str:
    q = json.loads(raw)
    (g,), (a, b) = q["parameters"], q["state"]
    cell, pair = [a, b, g], [a + "L", b + "L", a + "R", b + "R", g]
    rows = [raw[i:i + 64] for i in range(0, len(raw), 64)]
    return (HERE / "Problem.lean.in").read_text() % {
        "name": name, "count": len(raw),
        "rows": ",\n".join(f"  ({len(r)}, 0x{r.hex()})" for r in rows),
        "f0": tree(q["flux"][0], cell), "f1": tree(q["flux"][1], cell),
        "F0": tree(q["numerical_flux"][0], pair), "F1": tree(q["numerical_flux"][1], pair),
        "speed": tree(q["speed"], cell),
        "pairs": ", ".join("({}, {})".format(*(tree(s, pair) for s in c.split("<"))) for c in q["pair_hypotheses"]),
        "positive": [[a, b].index(n) for n in q["domain"]] + [2],
        "keep": str(q["keep_positive"] == b).lower()}


def lean(packages: Path, path: Path, *args: str) -> dict:
    """One Lean process under /usr/bin/time -v."""
    paths = [OUT, *sorted(packages.glob("*/.lake/build/lib/lean"))]
    env = os.environ | {"LEAN_PATH": os.pathsep.join(map(str, paths))}
    p = subprocess.run(["/usr/bin/time", "-v", "lean", "-j2", "-DwarningAsError=true", *args, str(path)], cwd=LEAN,
                       env=env, capture_output=True, text=True)
    clock = re.search(r"Elapsed.*: ([\d:.]+)$", p.stderr, re.M)[1]
    wall = 0.0
    for part in clock.split(":"):
        wall = 60 * wall + float(part)
    kb = re.search(r"Maximum resident set size \(kbytes\): (\d+)", p.stderr)[1]
    return {"exit": p.returncode, "wall_s": round(wall, 2), "peak_kb": int(kb),
            "output": p.stdout.replace(str(path), path.name)}


def record(part: str, value) -> None:
    old = json.loads(RECORD.read_text()) if RECORD.exists() else {}
    RECORD.write_text(json.dumps(old | {part: value}, indent=1, ensure_ascii=False) + "\n")


def build(packages: Path, everything: bool) -> bool:
    """Compile what changed since the last build, and everything after it. `--all` compiles every module."""
    done = json.loads(RECORD.read_text()).get("build", {}) if RECORD.exists() and not everything else {}
    fresh = True
    for name in MODULES:
        text = HEADER + READER.read_text() if name == "SpecReader" else (HERE / f"{name}.lean").read_text()
        path = OUT / f"{name}.lean"
        fresh = fresh and name in done and path.exists() and path.read_text() == text
        if fresh:
            continue
        path.write_text(text)
        done.pop(name, None)
        r = lean(packages, path, "-o", str(OUT / f"{name}.olean"))
        print(name, r["exit"], r["wall_s"], "s", r["peak_kb"], "kB\n" + r["output"], flush=True)
        if r["exit"]:
            return False
        done[name] = r
        record("build", done)
    return True


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("what", choices=["write", "build"])
    ap.add_argument("--packages", type=Path, default=LEAN / ".lake/packages")
    ap.add_argument("--all", action="store_true", help="build: also what has not changed")
    a = ap.parse_args()
    if a.what == "write":
        (HERE / "RoeProblem.lean").write_text(problem_source(PROBLEM.read_bytes(), str(PROBLEM.relative_to(ROOT))))
        (HERE / "Leaves.lean").write_text(leaves.source(FIXTURES.parent))
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    return 0 if build(a.packages.resolve(), a.all) else 1


if __name__ == "__main__":
    raise SystemExit(main())
