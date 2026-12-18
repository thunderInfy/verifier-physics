"""Replay the classifier and its kernel checks with the pinned Lean dependencies."""

import os
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
LEAN = BASE.parents[1] / "lean"
FILES = (
    "rays/Evaluate.lean", "rays/Certificate.lean",
    "sectors/Common.lean", "sectors/Check.lean", "sectors/Glue.lean", "sectors/Sharp.lean",
    "center/Check.lean", "center/Glue.lean", "center/Sharp.lean",
    "pick/Select.lean", "pick/Positive.lean",
)
REPORTS = (
    "sound", "Paper.accepted", "Paper.refuted", "Rays.sound",
    "Sectors.sound", "Sectors.Local.accepted", "Sectors.Local.acceptedRev",
    "Sectors.Local.bounds", "Sectors.glue", "Sectors.lower_sound",
    "Sectors.monotone_zero", "Sectors.sharp", "Sectors.step_iff",
    "Center.sound", "Center.glue", "Center.lower_sound", "Center.step_iff", "Center.sharp",
    "Pick.best_valid", "Pick.best_slope", "Pick.coefficient_bounds", "Pick.check",
    "Pick.select_vertex", "Pick.select_valid", "Pick.select_slope", "Pick.dominates", "Pick.lower",
    "Pick.diagonal", "Pick.one_le_M", "Pick.positive",
    "Classify.lower_of_nonpos", "Classify.monotone_of_nonpos",
    "Classify.spec", "Classify.spec_of_eq",
    "Classify.unsupported_iff", "Classify.negative_iff", "Classify.positive_iff",
    "Classify.unlimited_iff", "Classify.positive_or_negative",
    "Classify.Examples.local_positive", "Classify.Examples.zero_unlimited",
    "Classify.Examples.left_negative", "Classify.Examples.right_negative",
    "Classify.Examples.axis_negative", "Classify.Examples.unresolved_priority",
)


def main():
    env = os.environ.copy()
    if not env.get("LEAN_PATH"):
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Prebuild the pinned Lean dependencies or supply LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))
    source = "\n".join((
        "import Mathlib.Data.Real.Archimedean",
        "import Mathlib.Tactic.Linarith",
        (BASE / "Checker.lean").read_text(encoding="utf-8"),
        "noncomputable section",
        *((BASE / name).read_text(encoding="utf-8") for name in FILES),
        "end",
        (BASE / "classify/Classify.lean").read_text(encoding="utf-8"),
        (BASE / "classify/Examples.lean").read_text(encoding="utf-8"),
    ))
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=source, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    expected = [
        f"'NumSpec.{name}' depends on axioms: [propext, Classical.choice, Quot.sound]"
        for name in REPORTS
    ]
    if run.stdout.splitlines() != expected:
        sys.exit("Unexpected Lean axiom report.")


if __name__ == "__main__":
    main()
