"""Distance of the midpoint oscillator from the true solution: compile the Lean proof, print its axioms, and check that
changed statements fail.

    uv run python research/lagrangian-to-code/lean/check_midpoint_accuracy.py [--write]

1. `lake build` of the imported module of lean/PhysVerify. This does nothing if it is up to date.
2. Compiles MidpointAccuracy.lean in a temporary directory, with HEADER in front (the file has no `import` lines).
   Warnings are errors. A second module prints the statements and their axioms.
3. Compiles changed statements (MUTANTS) with the same proof. Lean must reject each in the theorem named. A rejected proof
   does not show that the changed statement is false. Two statements are proved false, in Lean and in the file itself:
   `no_phase_term_false` and `demo_within_121_false`.

Exit 0 only if all of that holds. `--write` records the run in check_midpoint_accuracy.json, which
tests/test_midpoint_accuracy.py compares with the files, without Lean. The functions that run Lean are those of
check_quartic.py; its hash is recorded too.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_quartic as shared  # noqa: E402

HERE, ROOT, LEAN = shared.HERE, shared.ROOT, shared.LEAN
sha256, AXIOMS, FORBIDDEN = shared.sha256, shared.AXIOMS, shared.FORBIDDEN
RECORD = HERE / "check_midpoint_accuracy.json"
MODULE = "MidpointAccuracy"
IMPORTED = "PhysVerify.MidpointRounding"
HEADER = "".join(f"import {m}\n" for m in (
    "Mathlib.Analysis.Calculus.Deriv.MeanValue",
    "Mathlib.Analysis.Complex.Trigonometric",
    "Mathlib.Analysis.SpecialFunctions.Trigonometric.ArctanDeriv",
    "Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds",
    "Mathlib.Tactic",
    IMPORTED))
SPACE = "PhysVerify.LagrangianToCode.MidpointAccuracy"
THEOREMS = ("oscillation_exists", "midpoint_trajectory_error", "phaseLag_bounds", "trajectory_error_le", "tenth_nearest",
            "demo_within", "demo_exceeds", "demo_within_121_false", "no_phase_term_false")

# name: (old text, new text, how often the old text occurs, a theorem that must fail).
MUTANTS = {
    "10 N u instead of 20 N u": ("20 * N * u", "10 * N * u", 4, "run_error"),
    "the program turns by h w, so no phase lag": ("2 * Real.arctan (h * w / 2)", "h * w", 2, "cos_stepAngle"),
    "t_N = N/10 instead of N h": ("(N * z 0 2)", "(N / 10)", 8, "midpoint_trajectory_error"),
}


def source() -> str:
    return HEADER + (HERE / f"{MODULE}.lean").read_text()


def hashes() -> dict:
    """The proof and every file of lean/PhysVerify behind it."""
    todo, seen = [IMPORTED], set()
    while todo:
        path = LEAN / (todo.pop().replace(".", "/") + ".lean")
        if path not in seen:
            seen.add(path)
            todo += re.findall(r"^import (PhysVerify\.[\w.]+)", path.read_text(), re.M)
    return {str(p.relative_to(ROOT)): sha256(p) for p in (*sorted(seen), HERE / f"{MODULE}.lean")}


def scripts() -> dict:
    return {name: sha256(HERE / name) for name in ("check_midpoint_accuracy.py", "check_quartic.py")}


def mutate(name: str) -> str:
    old, new, count, _ = MUTANTS[name]
    text = source()
    if text.count(old) != count:
        raise SystemExit(f"mutant {name!r}: the text to change occurs {text.count(old)} times, not {count}")
    return text.replace(old, new)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--write", action="store_true", help="record the run in check_midpoint_accuracy.json")
    a = ap.parse_args()
    before = hashes(), scripts()
    for path in before[0]:
        if FORBIDDEN.search((ROOT / path).read_text()):
            return shared.refuse(f"{path} has a forbidden word")
    built = subprocess.run(["lake", "build", IMPORTED], cwd=LEAN, capture_output=True, text=True)
    if built.returncode:
        return shared.refuse("lake build", built.stdout + built.stderr)
    mutants = {}
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        libs = [tmp, str(LEAN / ".lake/build/lib/lean"),
                *map(str, sorted((LEAN / ".lake/packages").resolve().glob("*/.lake/build/lib/lean")))]
        env = os.environ | {"LEAN_PATH": os.pathsep.join(libs)}
        run = shared.lean(folder, MODULE, source(), env)
        if run["exit"]:
            return shared.refuse(MODULE, run["output"])

        asks = "".join(f"#check @{t}\n#print axioms {t}\n" for t in THEOREMS)
        shown = shared.lean(folder, "Shown", f"import {MODULE}\nopen {SPACE}\n{asks}", env, False)
        print(shown["output"])
        found = dict(re.findall(rf"'{re.escape(SPACE)}\.([\w.]+)' depends on axioms: \[(.*?)\]", shown["output"], re.S))
        axioms = {t: sorted(re.split(r",\s*", ax)) for t, ax in found.items()}
        if shown["exit"] or list(axioms) != list(THEOREMS) or not all(set(ax) <= AXIOMS for ax in axioms.values()):
            return shared.refuse("the statements or the axioms are not the expected ones")

        def compile_mutant(name: str) -> tuple[str, dict]:
            own = folder / f"mutant{list(MUTANTS).index(name)}"
            own.mkdir()
            text = mutate(name)
            return text, shared.lean(own, "Mutant", text, env, False)

        with ThreadPoolExecutor(2) as pool:      # two Lean processes at a time
            compiled = list(pool.map(compile_mutant, MUTANTS))
        for (name, (*_, must_fail)), (text, changed) in zip(MUTANTS.items(), compiled):
            failed = shared.failed_in(text, changed["output"])
            first = re.search(r"error(?:\([\w.]+\))?: (.*)", changed["output"])
            first = first[1] if first else ""
            print(f"  changed statement {name}: errors in {failed}, the first is: {first}", flush=True)
            if not changed["exit"] or must_fail not in failed:
                return shared.refuse(f"changed statement {name}", changed["output"])
            mutants[name] = {"exit": changed["exit"], "errors_in": failed, "first_error": first}
    if before != (hashes(), scripts()):
        return shared.refuse("a source changed during the run")
    if a.write:
        RECORD.write_text(json.dumps({
            "sources": before[0], "scripts": before[1],
            "toolchain": (LEAN / "lean-toolchain").read_text().strip(),
            "lake_manifest_sha256": sha256(LEAN / "lake-manifest.json"),
            "command": "lean -j2 -DwarningAsError=true --root=DIR SOURCE -o OLEAN", "header": HEADER,
            "run": {k: run[k] for k in ("exit", "wall_s", "peak_kb")},
            "axioms": axioms, "changed_statements": mutants}, indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
