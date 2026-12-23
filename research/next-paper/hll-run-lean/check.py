"""HLL keeps every depth positive for a whole run: compile the proof from source, print statements and axioms.

    uv run python research/next-paper/hll-run-lean/check.py [--packages DIR] [--write | --problem]

Compiles, one after the other in a temporary directory: the reader (SpecReader.lean), Statement.lean of ../roe-lean,
RunStatement.lean and LongStatement.lean of ../roe-run-lean, all unchanged, then the modules here. A last module prints
the statements and their axioms. Then the mutants: a changed statement, or a changed problem file, with the same proof,
which Lean must reject inside the theorem named here.
HllProblem.lean must be exactly what `problem_module` writes for problem.json; `--problem` writes it and stops.
Exit 0 only if all of that holds. `--write` records the run in check.json, which tests/test_hll_run_lean.py compares
with the files, without Lean.

`--packages DIR` is a `.lake/packages` with a built Mathlib (default: lean/.lake/packages). It is only read.
"""
import argparse
import ast
import importlib.util
import json
import os
import re
import sys
import tempfile
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROE_RUN = HERE.parent / "roe-run-lean"
_spec = importlib.util.spec_from_file_location("roe_run_lean_check", ROE_RUN / "check.py")
base = importlib.util.module_from_spec(_spec)       # its compiler call and its small helpers are used as they are
_spec.loader.exec_module(base)
ROOT, LEAN, AXIOMS, FORBIDDEN, sha256 = base.ROOT, base.LEAN, base.AXIOMS, base.FORBIDDEN, base.sha256

RECORD = HERE / "check.json"
PROBLEM = HERE / "problem.json"
OWN = ("HllProblem", "Flux", "Face", "Step", "HllRun")
SOURCES = {"SpecReader": base.READER, "Statement": base.ROE / "Statement.lean",
           "RunStatement": ROE_RUN / "RunStatement.lean", "LongStatement": ROE_RUN / "LongStatement.lean",
           **{m: HERE / f"{m}.lean" for m in OWN}}
THEOREMS = ("hll_reads", "flux_fst", "flux_snd", "update_pos", "rowStep_pos", "hll_run_positive",
            "hll_run_from_the_roe_start", "hll_run_from_rowStart")

ROE_RIGHT = "-((mL/sqrt(hL) + mR/sqrt(hR))/(sqrt(hL) + sqrt(hR)) + sqrt(g*(hL + hR)/2))"
CFL = "p.speedAt g (p.rowRun g n lam W k i) ≤ "
START, AFTER = "< (W i).1) →", "< (p.rowRun g n lam W k i).1) ∧"
# name: (file, [(old text, new text, how often the old text occurs)], module that must fail, theorem that must fail)
MUTANTS = {
    "CFL number at most 2": ("HllRun", [(CFL + "1)", CFL + "2)", 1)], "HllRun", "hll_run_positive"),
    "uR + cR dropped from s2": (
        "problem.json", [("min(" + ROE_RIGHT + ", -(mR/hR + sqrt(g*hR)))", ROE_RIGHT, 6)], "Flux", "flux_fst"),
    "depths > 1/100": (
        "HllRun", [("0 " + START, "1 / 100 " + START, 1), ("0 " + AFTER, "1 / 100 " + AFTER, 1)],
        "HllRun", "hll_run_positive"),
}

HEAD = '''import Statement

/-!
# The bytes of problem.json, and the problem they give

Written by check.py from the file on disk. The byte table is the only input. The formula trees below were made by
check.py from the same text; `hll_reads` checks them against the reader in Statement.lean. What they say in readable
form is in Flux.lean.
-/

namespace OneStep
open BurgersGodunov.Spec (Bytes unpackAll)

/-- The file, %(count)d bytes, in rows `(length, hexadecimal)`. -/
def hllBytes : Bytes := unpackAll [
%(rows)s]

theorem hllBytes_size : hllBytes.length = %(count)d := by decide +kernel

/-- The problem in the file. Places: `h m g` in `flux` and `speed`, `hL mL hR mR g` in `numericalFlux`. -/
def hll : Problem where
%(fields)s

/-- The reader takes `hll`, and nothing else, from the bytes. -/
theorem hll_reads : readProblem hllBytes = some hll := by decide +kernel

end OneStep
'''


def tree(text: str, names: list[str]) -> str:
    """The formula as a term of Statement.lean. Python's grouping is the reader's for all formulas of the file; a wrong
    tree would make `hll_reads` fail."""
    def go(e):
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
                name = {"Add": "add", "Sub": "sub", "Mult": "mul", "Div": "div"}[type(op).__name__]
                return f"(.{name} {go(x)} {go(y)})"
            case ast.Call(func=ast.Name(id="sqrt" | "abs" | "min" as f), args=xs):
                return f"(.{f} {' '.join(map(go, xs))})"
        raise ValueError(f"not in the language: {ast.dump(e)}")
    return go(ast.parse(text.replace("^", "**"), mode="eval").body)


def problem_module(raw: bytes) -> str:
    """HllProblem.lean for these bytes of a problem file without pair conditions."""
    q = json.loads(raw)
    (g,), (a, b) = q["parameters"], q["state"]
    if q["pair_hypotheses"]:
        raise ValueError("a pair condition")
    cell, pair = [a, b, g], [a + "L", b + "L", a + "R", b + "R", g]
    fields = [
        "flux := ({}, {})".format(*(tree(f, cell) for f in q["flux"])),
        "numericalFlux := ({}, {})".format(*(tree(f, pair) for f in q["numerical_flux"])),
        "speed := " + tree(q["speed"], cell),
        "pairs := []",
        "positive := " + str([[a, b].index(n) for n in q["domain"]] + [2]),
        "keep := " + str(q["keep_positive"] == b).lower()]
    wrapped = (textwrap.fill(f, 118, initial_indent="  ", subsequent_indent="    ") for f in fields)
    rows = (raw[i:i + 48] for i in range(0, len(raw), 48))
    return HEAD % {"count": len(raw), "fields": "\n".join(wrapped),
                   "rows": ",\n".join(f"  ({len(r)}, 0x{r.hex()})" for r in rows)}


def hashes() -> dict:
    return {str(p.relative_to(ROOT)): sha256(p) for p in (*SOURCES.values(), PROBLEM, ROE_RUN / "check.py")}


def text_of(module: str) -> str:
    text = SOURCES[module].read_text()
    return base.HEADER + text if module == "SpecReader" else text


def mutate(name: str) -> dict[str, str]:
    """The modules to compile for a mutant, in order, with their texts. The last one must fail."""
    source, changes, last, _ = MUTANTS[name]
    text = PROBLEM.read_text() if source == "problem.json" else text_of(source)
    for old, new, count in changes:
        if text.count(old) != count:
            raise SystemExit(f"mutant {name!r}: the text to change occurs {text.count(old)} times, not {count}")
        text = text.replace(old, new)
    if source == "problem.json":
        return {"HllProblem": problem_module(text.encode()), last: text_of(last)}
    return {last: text}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--packages", type=Path, default=LEAN / ".lake/packages")
    ap.add_argument("--write", action="store_true", help="record the run in check.json")
    ap.add_argument("--problem", action="store_true", help="write HllProblem.lean from problem.json and stop")
    a = ap.parse_args()
    if a.problem:
        SOURCES["HllProblem"].write_text(problem_module(PROBLEM.read_bytes()))
        return 0
    for pin in base.PINS:
        if (a.packages.resolve().parents[1] / pin).read_bytes() != (LEAN / pin).read_bytes():
            ap.error(f"{pin} beside --packages is not ours")
    before = hashes()
    if text_of("HllProblem") != problem_module(PROBLEM.read_bytes()):
        ap.error("HllProblem.lean is not the module of problem.json")
    for module in SOURCES:
        if FORBIDDEN.search(text_of(module)):
            ap.error(f"{module} has a forbidden word")
    runs, mutants = {}, {}
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp) / "main"
        folder.mkdir()
        libs = [str(folder), *map(str, sorted(a.packages.resolve().glob("*/.lake/build/lib/lean")))]
        env = os.environ | {"LEAN_PATH": os.pathsep.join(libs)}
        for module in SOURCES:
            run = base.lean(folder, module, text_of(module), env)
            if run["exit"]:
                print(run["output"], file=sys.stderr)
                return 1
            runs[module] = {k: run[k] for k in ("exit", "wall_s", "peak_kb")}
        asks = "".join(f"#check @{t}\n#print axioms {t}\n" for t in THEOREMS)
        shown = base.lean(folder, "Shown", f"import HllRun\nopen OneStep\n{asks}", env, False)
        print(shown["output"])
        found = re.findall(r"'OneStep\.(\w+)' (?:depends on axioms: \[(.*?)\]|does not depend on any axioms)",
                           shown["output"], re.S)
        axioms = {t: sorted(re.split(r",\s*", ax)) if ax else [] for t, ax in found}
        if shown["exit"] or set(axioms) != set(THEOREMS) or not all(set(ax) <= AXIOMS for ax in axioms.values()):
            print("NOT CHECKED: the statements or the axioms are not the expected ones", file=sys.stderr)
            return 1
        for i, (name, (*_, last, must_fail)) in enumerate(MUTANTS.items()):
            changed = Path(tmp) / f"mutant{i}"      # searched before `main`, so a changed module hides the original
            changed.mkdir()
            menv = env | {"LEAN_PATH": os.pathsep.join([str(changed), *libs])}
            for module, text in mutate(name).items():
                run = base.lean(changed, module, text, menv, module != last)
                if module != last and run["exit"]:
                    print(f"NOT CHECKED: mutant {name}, {module}\n{run['output']}", file=sys.stderr)
                    return 1
            failed = base.failed_theorems(text, run["output"])
            print(f"  mutant {name}: errors in {failed}\n{run['output'][:1500]}")
            if not run["exit"] or must_fail not in failed:
                print(f"NOT CHECKED: mutant {name}\n{run['output']}", file=sys.stderr)
                return 1
            mutants[name] = {"module": last, "exit": run["exit"], "errors_in": failed}
    if before != hashes():
        ap.error("a source changed during the run")
    if a.write:
        RECORD.write_text(json.dumps({
            "sources": before, "check_py_sha256": sha256(Path(__file__)),
            "toolchain": (LEAN / "lean-toolchain").read_text().strip(),
            "lake_manifest_sha256": sha256(LEAN / "lake-manifest.json"),
            "command": "lean -j2 -DwarningAsError=true --root=DIR SOURCE -o OLEAN", "runs": runs,
            "wall_s": round(sum(r["wall_s"] for r in runs.values()), 1),
            "peak_kb": max(r["peak_kb"] for r in runs.values()),
            "axioms": axioms, "mutants": mutants}, indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
