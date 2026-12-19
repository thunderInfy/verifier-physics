"""Check the extra shock comparison against the original checker in one Lean module."""

import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEAN = HERE.parents[2] / "lean"
REPORTS = (
    "sound", "Paper.accepted", "Paper.refuted",
    "ExtraCut.eval_f", "ExtraCut.consistent", "ExtraCut.secant",
    "ExtraCut.monotone", "ExtraCut.failure", "ExtraCut.sharp",
    "ExtraCut.no_theta", "ExtraCut.no_quadratic",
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
        "import Mathlib.Tactic.FieldSimp",
        (HERE.parent / "Checker.lean").read_text(encoding="utf-8"),
        (HERE / "ExtraCut.lean").read_text(encoding="utf-8"),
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
