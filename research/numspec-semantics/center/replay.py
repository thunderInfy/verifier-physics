"""Check the center certificates in one Lean module with prebuilt dependencies."""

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
    "center/Challenge.lean", "center/Controls.lean",
)
REPORTS = (
    "sound", "Paper.accepted", "Paper.refuted", "Rays.sound",
    "Sectors.sound", "Sectors.Local.accepted", "Sectors.Local.acceptedRev",
    "Sectors.Local.bounds", "Sectors.glue", "Sectors.lower_sound",
    "Sectors.monotone_zero", "Sectors.sharp", "Sectors.step_iff",
    "Center.sound", "Center.glue", "Center.lower_sound", "Center.step_iff", "Center.sharp",
    "Center.Challenge.formula", "Center.Challenge.consistent", "Center.Challenge.mixed",
    "Center.Challenge.computed", "Center.Challenge.separate", "Center.Challenge.accepted",
    "Center.Challenge.sharp_half", "Center.Challenge.step_half",
    "Center.Controls.localAccepted", "Center.Controls.zeroAccepted", "Center.Controls.wrongSign",
    "Center.Controls.overshoot", "Center.Controls.zeroEndpoint", "Center.Controls.unresolved",
)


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
    first = REPORTS.index("Center.Challenge.formula")
    expected[first:first] = [
        "Positive center | forward (0, 2), reverse (1, 0)",
        "Negative center | forward (0, 0), reverse (0, 1)",
    ]
    if run.stdout.splitlines() != expected:
        sys.exit("Unexpected Lean endpoints or axiom reports.")


if __name__ == "__main__":
    main()
