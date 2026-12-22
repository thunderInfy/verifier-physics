"""A first Lean step for the depth-positivity bound of Roe's scheme.

    uv run python research/next-paper/roe-lean/check.py write     # RoeProblem.lean and Leaves.lean
    uv run python research/next-paper/roe-lean/check.py build     # compile what changed, in order, timed
    uv run python research/next-paper/roe-lean/check.py measure   # every module three times
    uv run python research/next-paper/roe-lean/check.py probe     # one cell of other sign cases, timing only
    uv run python research/next-paper/roe-lean/check.py mutants   # changed bytes and changed data: these must fail
    uv run python research/next-paper/roe-lean/check.py estimate  # all leaves, from the recorded times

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


# (case, number of the shared cell): one cell of each case of degree 5 with v2 > 0, one cell each of degree 3 and 1
# without multipliers, and last the cell with the most multipliers, which does not fit into the memory
PROBES = [(("R", (1,), 0), 4), (("R", (-1,), 0), 6), (("R", (-1,), 3), 3), (("L", (1,), 0), 3),
          (("L", (-1,), 0), 3), (("L", (-1,), 3), 0), (("L", (1,), 1), 2), (("L", (-1,), 1), 2),
          (("R", (-1,), 0), 3)]


def measure(packages: Path) -> bool:
    runs = []
    for _ in range(3):
        run = {}
        for name in MODULES:
            r = lean(packages, OUT / f"{name}.lean", "-o", str(OUT / f"{name}.olean"))
            run[name] = {k: r[k] for k in ("exit", "wall_s", "peak_kb")}
            print(name, *run[name].values(), flush=True)
        runs.append(run)
        record("measure", runs)
    return all(not r["exit"] for run in runs for r in run.values())


def probe(packages: Path) -> bool:
    """Lean may use 9000 MB: a cell that needs more is over the bar anyway. All cells but the last must pass."""
    path, rows = OUT / "Probe.lean", []
    path.write_text("import SignCase\n")
    empty = lean(packages, path)["wall_s"]
    for case, pick in PROBES:
        text, number = leaves.probe(FIXTURES.parent, case, pick)
        path.write_text(text)
        r = lean(packages, path, "-M", "9000")
        rows.append({"case": case, "cell": pick + 1, "leaves": number, "multiplier_leaves": text.count("(.mult"),
                     **r, "output": r["output"][:300]})
        print(rows[-1], flush=True)
        record("probe", {"empty_s": empty, "cells": rows})
    return all(not r["exit"] for r in rows[:-1])


def estimate() -> None:
    """Two estimates for all leaves, in seconds. `one_rate`: every leaf costs what a leaf of the proved case costs.
    `by_case`: the rate of the probed cell for its case, and the mean rate of its degree for every other case."""
    runs = json.loads(RECORD.read_text())
    empty, size = runs["probe"]["empty_s"], {(so, case): k for so, case, k in leaves.counts(FIXTURES.parent)}
    own = (1, leaves.CASE)
    seconds = sorted(r["Leaves"]["wall_s"] for r in runs["measure"])[1] - empty
    rate = {(1, (r["case"][0], tuple(r["case"][1]), r["case"][2])): (r["wall_s"] - empty) / r["leaves"]
            for r in runs["probe"]["cells"] if not r["exit"]}
    rate[own] = seconds / size[own]
    degrees, total = leaves.degrees(FIXTURES.parent), {}
    for d in (5, 3, 1):
        known = [k for k in rate if degrees[k] == d]
        mean = sum(rate[k] * size[k] for k in known) / sum(size[k] for k in known)
        here = [k for k in size if degrees[k] == d]
        total[d] = {"leaves": sum(size[k] for k in here), "seconds": round(sum(rate.get(k, mean) * size[k] for k in here))}
    result = {"one_rate": round(rate[own] * sum(size.values())), "by_case": sum(t["seconds"] for t in total.values()),
              "by_degree": total, "seconds_per_leaf": {str(k[1]): round(v, 2) for k, v in rate.items()}}
    record("estimate", result)
    print(result)


# Changed inputs. In the bytes: the first `2*sqrt(...)` under the depth flux becomes `3*sqrt(...)`. In the data: the value of
# phi at the first generator of cell 1, and the first multiplier in tree 1, made 10 % smaller.
# (Twice that multiplier still passes: the inequality has room there, and any multiplier that works is a proof.)
FLUX = (b"*(hR - hL))/(2*sqrt(", b"*(hR - hL))/(3*sqrt(")
PHI = ("def cell1 : Cell := ⟨(1, 0, 1, 629967)", "def cell1 : Cell := ⟨(1, 0, 1, 692964)")
MULTIPLIER = ("(.c 7051134649632817152)", "(.c 6346021184669535436)")

# `redo` works out the stored generators again, so that a changed phi reaches the leaves. `why` names the parts that fail.
LOOK = """
def redo : Tree → Gens → Tree
  | .split i j r s _ a b, V =>
    let w := comb r s (V.getD i []) (V.getD j [])
    .split i j r s w (redo a (V.set j w)) (redo b (V.set i w))
  | t, _ => t

def why : Tree → Gens → List String
  | .split i j r s w a b, V =>
    (if rowEq w (comb r s (V.getD i []) (V.getD j [])) then [] else ["split"]) ++ why a (V.set j w) ++ why b (V.set i w)
  | .pos b, V => if check sys (.pos b) V then [] else ["pos"]
  | .out t b, V => if check sys (.out t b) V then [] else ["out"]
  | .mult d b ms, V => if check sys (.mult d b ms) V then [] else ["mult"]

#eval why (redo tree1 cell1.root) cell1.root
theorem mutant : check sys (redo tree1 cell1.root) cell1.root = true := by decide +kernel
end OneStep
"""


def swap(text, old, new):
    assert old in text
    return text.replace(old, new, 1)


def mutants(packages: Path) -> bool:
    """The unchanged first cell must compile. Every other entry must not."""
    raw, name = PROBLEM.read_bytes(), str(PROBLEM.relative_to(ROOT))
    good, bad = problem_source(raw, name), problem_source(swap(raw, *FLUX), name)
    table = lambda text: text[text.index("unpackAll ["):text.index("theorem size")]
    data = (HERE / "Leaves.lean").read_text()
    first = data[:data.index("theorem ok1")] + LOOK
    texts = {"cell 1, unchanged": first,
             "flux coefficient in the bytes only": swap(
                 good, table(good), table(bad)).replace("#print axioms reads", "-- accepted by the reader? equal to p?\n"
                 "#eval ((readProblem bytes).isSome, decide (readProblem bytes = some p))"),
             "flux coefficient in the bytes, formula trees written again": bad,
             "phi of cell 1": swap(first, *PHI),
             "a multiplier of cell 1": swap(first, *MULTIPLIER)}
    path, done, ok = OUT / "Mutant.lean", {}, True
    for what, text in texts.items():
        path.write_text(text)
        r = lean(packages, path)
        done[what] = {"exit": r["exit"], "output": r["output"][:1500]}
        print(what, r["exit"], r["output"][:1500], flush=True)
        ok &= (r["exit"] == 0) == (what == "cell 1, unchanged")
        record("mutants", done)
    return ok


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("what", choices=["write", "build", "measure", "probe", "mutants", "estimate"])
    ap.add_argument("--packages", type=Path, default=LEAN / ".lake/packages")
    ap.add_argument("--all", action="store_true", help="build: also what has not changed")
    a = ap.parse_args()
    if a.what == "write":
        (HERE / "RoeProblem.lean").write_text(problem_source(PROBLEM.read_bytes(), str(PROBLEM.relative_to(ROOT))))
        (HERE / "Leaves.lean").write_text(leaves.source(FIXTURES.parent))
        return 0
    if a.what == "estimate":
        estimate()
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    packages = a.packages.resolve()
    ok = build(packages, a.all)
    if a.what != "build":
        ok = ok and {"measure": measure, "probe": probe, "mutants": mutants}[a.what](packages)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
