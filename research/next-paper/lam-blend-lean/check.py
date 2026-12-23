"""The exact time-step limit for blends of Richtmyer and Lax-Friedrichs: compile the proof from source, print statements
and axioms.

    uv run python research/next-paper/lam-blend-lean/check.py [--packages DIR] [--write]

Compiles the modules here one after the other in a temporary directory. A last module prints the statements and their
axioms. Then the mutants: a changed main statement with the same proof, which Lean must reject inside that theorem.
Exit 0 only if all of that holds. `--write` records the run in check.json, which tests/test_lam_blend_lean.py compares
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
_spec = importlib.util.spec_from_file_location("roe_run_lean_check", HERE.parent / "roe-run-lean/check.py")
base = importlib.util.module_from_spec(_spec)       # its compiler call and its small helpers are used as they are
_spec.loader.exec_module(base)
ROOT, LEAN, AXIOMS, FORBIDDEN, sha256 = base.ROOT, base.LEAN, base.AXIOMS, base.FORBIDDEN, base.sha256

RECORD = HERE / "check.json"
OWN = ("Blend", "Enough", "OnlyIf", "Cases")
SOURCES = {m: HERE / f"{m}.lean" for m in OWN}
MAIN = "monotone_iff"
THEOREMS = (MAIN, "limit_of_pos", "limit_of_zero", "shift_right", "shift_left", "lax_friedrichs", "force", "richtmyer",
            "prescribed_courant", "burgers")

SHIFTS = """ ∨
      (∀ u ∈ Icc lo hi, lam * deriv f u = 1) ∨
      (∀ u ∈ Icc lo hi, lam * deriv f u = -1)"""
HEAD = """ :
    MonotoneIn (Icc lo hi) (update lam w f) ↔"""
# name: (old text, new text); each occurs once in OnlyIf.lean, in the statement of the main theorem
MUTANTS = {
    "w (1 + lam |f'|) at most 11/10": ("≤ 1)" + SHIFTS, "≤ 11 / 10)" + SHIFTS),
    "exact shifts dropped": (SHIFTS, ""),
    "lo < hi dropped": (" (hI : lo < hi)" + HEAD, HEAD),
}


def hashes() -> dict:
    return {str(p.relative_to(ROOT)): sha256(p) for p in (*SOURCES.values(), HERE.parent / "roe-run-lean/check.py")}


def text_of(module: str) -> str:
    return SOURCES[module].read_text()


def mutate(name: str) -> str:
    """OnlyIf.lean with the changed statement."""
    text, (old, new) = text_of("OnlyIf"), MUTANTS[name]
    if text.count(old) != 1:
        raise SystemExit(f"mutant {name!r}: the text to change occurs {text.count(old)} times, not once")
    return text.replace(old, new)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--packages", type=Path, default=LEAN / ".lake/packages")
    ap.add_argument("--write", action="store_true", help="record the run in check.json")
    a = ap.parse_args()
    for pin in base.PINS:
        if (a.packages.resolve().parents[1] / pin).read_bytes() != (LEAN / pin).read_bytes():
            ap.error(f"{pin} beside --packages is not ours")
    before = hashes()
    for module in SOURCES:
        if FORBIDDEN.search(text_of(module)):
            ap.error(f"{module} has a forbidden word")
    runs, mutants = {}, {}
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        libs = [tmp, *map(str, sorted(a.packages.resolve().glob("*/.lake/build/lib/lean")))]
        env = os.environ | {"LEAN_PATH": os.pathsep.join(libs)}
        for module in SOURCES:
            run = base.lean(folder, module, text_of(module), env)
            if run["exit"]:
                print(run["output"], file=sys.stderr)
                return 1
            runs[module] = {k: run[k] for k in ("exit", "wall_s", "peak_kb")}
        asks = "".join(f"#check @{t}\n#print axioms {t}\n" for t in THEOREMS)
        shown = base.lean(folder, "Shown", f"import Cases\nopen LamBlend\n{asks}", env, False)
        print(shown["output"])
        found = re.findall(r"'LamBlend\.(\w+)' (?:depends on axioms: \[(.*?)\]|does not depend on any axioms)",
                           shown["output"], re.S)
        axioms = {t: sorted(re.split(r",\s*", ax)) if ax else [] for t, ax in found}
        if shown["exit"] or set(axioms) != set(THEOREMS) or not all(set(ax) <= AXIOMS for ax in axioms.values()):
            print("NOT CHECKED: the statements or the axioms are not the expected ones", file=sys.stderr)
            return 1
        for name in MUTANTS:
            text = mutate(name)
            run = base.lean(folder, "OnlyIfMutant", text, env, False)
            failed = base.failed_theorems(text, run["output"])
            print(f"  mutant {name}: errors in {failed}\n{run['output'][:1500]}")
            if not run["exit"] or failed != [MAIN]:
                print(f"NOT CHECKED: mutant {name}\n{run['output']}", file=sys.stderr)
                return 1
            mutants[name] = {"exit": run["exit"], "errors_in": failed}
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
