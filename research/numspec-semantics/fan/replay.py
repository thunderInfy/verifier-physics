"""Replay the fan compiler and its proofs against prebuilt Lean dependencies."""

import os
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
LEAN = BASE.parents[1] / "lean"
FILES = (
    "rays/Evaluate.lean", "sectors/Common.lean", "sectors/Check.lean",
    "language/Consistency.lean", "language/Grammar.lean",
)
REPORTS = (
    "cover", "represent",
    "axisHat_linear", "diagonalHat_atom", "quadratic_compile", "eval_compile", "sample_checks",
    "compile_mem", "compile_resolved", "linear_axisHat", "linear_diagonalHat",
)
AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


def main():
    env = os.environ.copy()
    if not env.get("LEAN_PATH"):
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Prebuild the pinned Lean dependencies or supply LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))
    source = "\n".join((
        "import Mathlib.Tactic.Linarith",
        (BASE / "Checker.lean").read_text(encoding="utf-8"),
        "noncomputable section",
        *((BASE / name).read_text(encoding="utf-8") for name in FILES),
        "end",
        (BASE / "fan/Compile.lean").read_text(encoding="utf-8"),
        (BASE / "fan/Represent.lean").read_text(encoding="utf-8"),
    ))
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=source, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)

    missing = {f"'NumSpec.Fan.{name}'" for name in REPORTS}
    for line in run.stdout.splitlines():
        name, _, report = line.partition(" ")
        if report.startswith("depends on axioms: [") and report.endswith("]"):
            used = report.removeprefix("depends on axioms: [")[:-1].split(", ")
            if not set(used) <= AXIOMS:
                sys.exit(f"Unexpected axioms for {name}")
        elif report != "does not depend on any axioms":
            continue
        missing.discard(name)
    if missing:
        sys.exit(f"Missing axiom reports for {sorted(missing)}")


if __name__ == "__main__":
    main()
