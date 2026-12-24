"""Roe's scheme with the second Harten-Hyman fix keeps every depth positive: compile, print statements and axioms.

    uv run python research/next-paper/hh2-run-lean/check.py [--packages DIR] [--write | --problem]

Compiles, one after the other in a temporary directory: the reader (SpecReader.lean), Statement.lean of ../roe-lean,
RunStatement.lean and LongStatement.lean of ../roe-run-lean, Hh1Problem.lean and Flux.lean of ../hh1-run-lean, all
unchanged, then the modules here. A last module prints the statements and their axioms. Then the mutants: a changed
statement, or a changed problem file, with the same proof, which Lean must reject inside the theorem named here.
Hh2Problem.lean must be exactly what `problem_module` writes for problem.json; `--problem` writes it and stops.
Exit 0 only if all of that holds. `--write` records the run in check.json, which tests/test_hh2_run_lean.py compares
with the files, without Lean.

`--packages DIR` is a `.lake/packages` with a built Mathlib (default: lean/.lake/packages). It is only read.
"""
import argparse
import importlib.util
import json
import os
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
HH1_RUN = HERE.parent / "hh1-run-lean"
_spec = importlib.util.spec_from_file_location("hh1_run_lean_check", HH1_RUN / "check.py")
hh1 = importlib.util.module_from_spec(_spec)        # its translation of a problem file is used as it is
_spec.loader.exec_module(hh1)
hll, base, ROE_RUN, HLL_RUN = hh1.hll, hh1.base, hh1.ROE_RUN, hh1.HLL_RUN
ROOT, LEAN, AXIOMS, FORBIDDEN, sha256 = base.ROOT, base.LEAN, base.AXIOMS, base.FORBIDDEN, base.sha256

RECORD = HERE / "check.json"
PROBLEM = HERE / "problem.json"
OWN = ("Hh2Problem", "Hh2Flux", "Kappa", "SchemeRun", "HalfJump", "CertClosing", "CaseSlower", "CertDeep",
       "CaseFasterDeep", "CertShallow", "CaseFasterShallow", "CaseBothFixed", "CaseFaster", "SchemeFace", "Hh2Run",
       "Hh2Limit", "Hh2Stall")
BEFORE = ("SpecReader", "Statement", "RunStatement", "LongStatement", "Hh1Problem", "Flux")
SOURCES = {**{m: hh1.SOURCES[m] for m in BEFORE}, **{m: HERE / f"{m}.lean" for m in OWN}}
THEOREMS = ("hh2_reads", "bytes_eq_scheme", "bytes_eq_scheme_zero_div_zero", "defined_pair_iff", "undefined_face",
            "kappa2_attained", "one_div_kappa2", "one_face", "hh2_scheme_run_positive", "hh2_run_positive",
            "hh2_run_defined_iff", "hh2_limit", "mirror_step", "hh2_run_stalls", "hh2_positive_and_stalls",
            "hh2_stalls_at_every_cfl", "hh2_file_stalls", "hh1_same_start")

L1 = "(mL/sqrt(hL) + mR/sqrt(hR))/(sqrt(hL) + sqrt(hR)) - sqrt(g*(hL + hR)/2)"
Q1 = f"(-min(min(-abs({L1}), mL/hL - sqrt(g*hL) - ({L1})), {L1} - (mR/hR - sqrt(g*hR))))"
START, AFTER = "(W : Row) (hg : 0 < g) (hW : ∀ i < n, {} < (W i).1)", "{} < (schemeRun g n lam W k i).1 :="
STALL = "theorem hh2_run_stalls (g h V : ℝ) (hg : 0 < g) (hh : 0 < h) (hV : √(g * h) {} V)"
TIME = "lam k < {} / (V - √(g * h)) ∧\n      ∀ k ≤ N, ∀ i < 2,"
# name: (file, [(old text, new text, how often the old text occurs)], module that must fail, theorem that must fail)
MUTANTS = {
    "CFL number at most 8/9": ("Hh2Run", [("≤ 1 / kappa2)", "≤ 8 / 9)", 3)], "Hh2Run", "hh2_scheme_run_positive"),
    "q1 = |l1|": ("problem.json", [(Q1, f"abs({L1})", 4)], "Hh2Flux", "bytes_fst"),
    "depths > 1/100": (
        "Hh2Run", [(text.format(0), text.format("1 / 100"), 1) for text in (START, AFTER)],
        "Hh2Run", "hh2_scheme_run_positive"),
    "√(g h) ≤ V": ("Hh2Stall", [(STALL.format("<"), STALL.format("≤"), 1)], "Hh2Stall", "hh2_run_stalls"),
    "sum < 1/(V − √(g h))": ("Hh2Stall", [(TIME.format(2), TIME.format(1), 1)], "Hh2Stall", "hh2_run_stalls"),
}


def problem_module(raw: bytes) -> str:
    """Hh2Problem.lean for these bytes: the module of ../hll-run-lean/check.py with this scheme's name."""
    return hll.problem_module(raw).replace("hll", "hh2").replace("Flux.lean", "Hh2Flux.lean")


def hashes() -> dict:
    files = (*SOURCES.values(), PROBLEM, ROE_RUN / "check.py", HLL_RUN / "check.py",
             HH1_RUN / "check.py")
    return {str(p.relative_to(ROOT)): sha256(p) for p in files}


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
        return {"Hh2Problem": problem_module(text.encode()), last: text_of(last)}
    return {last: text}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--packages", type=Path, default=LEAN / ".lake/packages")
    ap.add_argument("--write", action="store_true", help="record the run in check.json")
    ap.add_argument("--problem", action="store_true", help="write Hh2Problem.lean from problem.json and stop")
    a = ap.parse_args()
    if a.problem:
        SOURCES["Hh2Problem"].write_text(problem_module(PROBLEM.read_bytes()))
        return 0
    for pin in base.PINS:
        if (a.packages.resolve().parents[1] / pin).read_bytes() != (LEAN / pin).read_bytes():
            ap.error(f"{pin} beside --packages is not ours")
    before = hashes()
    if text_of("Hh2Problem") != problem_module(PROBLEM.read_bytes()):
        ap.error("Hh2Problem.lean is not the module of problem.json")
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
        shown = base.lean(folder, "Shown", f"import Hh2Stall\nopen OneStep\n{asks}", env, False)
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
