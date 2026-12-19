"""Check the standalone envelope proofs and their exact Lean axiom reports."""

import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEAN = HERE.parents[2] / "lean"
REPORTS = (
    "quadratic_increment", "axis_bound", "bounds", "L_admissible", "U_admissible",
    "extrema", "Admissible.mix", "gap", "intermediate",
)


def main():
    env = os.environ.copy()
    if not env.get("LEAN_PATH"):
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Prebuild the pinned Lean dependencies or supply LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=(HERE / "Envelope.lean").read_text(encoding="utf-8"),
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    expected = [
        f"'NumSpec.Envelope.{name}' depends on axioms: [propext, Classical.choice, Quot.sound]"
        for name in REPORTS
    ]
    if run.stdout.splitlines() != expected:
        sys.exit("Unexpected Lean axiom report.")


if __name__ == "__main__":
    main()
