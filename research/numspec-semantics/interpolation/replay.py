"""Replay the positive-part interpolation proof and check every ordered axiom report."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
FOUR = runpy.run_path(str(HERE.parent / "four-data" / "replay.py"))
FOURTH = FOUR["FOURTH"]
RIGIDITY = FOUR["RIGIDITY"]
JOINT = FOUR["JOINT"]
BASE = FOUR["BASE"]
LEAN = BASE["LEAN"]
RESULTS = (
    "consistent",
    "observations",
    "negative_h_loss",
    "underCFL_iff",
    "radius_isGreatest",
    "optimum_isGreatest",
    "reciprocal_loss",
    "optimal_iff",
    "three_mul_bound",
    "relative_bound",
    "family",
    "sharpness",
    "separation",
)


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    if env.get("LEAN_PATH"):
        if not all(Path(p).is_absolute() for p in env["LEAN_PATH"].split(os.pathsep)):
            sys.exit("Supply only absolute library directories in LEAN_PATH.")
    else:
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Prebuild the pinned Lean dependencies or supply LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))

    names = [f"NumSpec.Rigidity.{name}" for name in BASE["RESULTS"]]
    names.extend(f"NumSpec.Rigidity.Sharp.{name}" for name in JOINT["SHARP"]["RESULTS"])
    names.extend(f"NumSpec.Rigidity.Joint.{name}" for name in JOINT["RESULTS"])
    for group in ("RESULTS", "INTERVAL_RESULTS", "SLACK_RESULTS"):
        names.extend(f"NumSpec.Rigidity.Fourth.{name}" for name in FOURTH[group])
    names.extend(f"NumSpec.Rigidity.Four.{name}" for name in FOUR["RESULTS"])
    names.extend(f"NumSpec.Rigidity.Interpolation.{name}" for name in RESULTS)
    # Checker.lean prints the first three reports itself.
    expected = ["NumSpec.sound", "NumSpec.Paper.accepted", "NumSpec.Paper.refuted", *names]
    if len(expected) != 83 + len(RESULTS) or len(set(expected)) != len(expected):
        sys.exit("Unexpected theorem inventory.")

    module = "\n".join([
        "import Mathlib.Data.Real.Archimedean",
        "import Mathlib.Tactic.Linarith",
        (HERE.parent / "Checker.lean").read_text(encoding="utf-8"),
        (RIGIDITY / "Rigidity.lean").read_text(encoding="utf-8"),
        (RIGIDITY / "sharp" / "Sharp.lean").read_text(encoding="utf-8"),
        (RIGIDITY / "joint" / "Joint.lean").read_text(encoding="utf-8"),
        (FOUR["PARENT"] / "Fourth.lean").read_text(encoding="utf-8"),
        (FOUR["PARENT"] / "Interval.lean").read_text(encoding="utf-8"),
        (FOUR["PARENT"] / "Slack.lean").read_text(encoding="utf-8"),
        (FOUR["HERE"] / "Four.lean").read_text(encoding="utf-8"),
        (HERE / "Interpolation.lean").read_text(encoding="utf-8"),
        *(f"#print axioms {name}" for name in names),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)

    lines = run.stdout.splitlines()
    if len(lines) != len(expected):
        sys.exit(f"Expected {len(expected)} axiom reports, got {len(lines)} lines.")
    for name, line in zip(expected, lines):
        match = BASE["REPORT"].fullmatch(line)
        if not match or match[1] != name:
            sys.exit(f"Expected axiom report for {name}, got {line}")
        if match[2] and not set(match[2].split(", ")) <= BASE["ALLOWED"]:
            sys.exit(f"Unexpected axioms: {line}")


if __name__ == "__main__":
    main()
