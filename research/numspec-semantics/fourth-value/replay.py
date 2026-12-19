"""Replay the fourth-value proof and check all inherited axiom reports."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RIGIDITY = HERE.parent / "rigidity"
JOINT = runpy.run_path(str(RIGIDITY / "joint" / "replay.py"))
BASE = JOINT["BASE"]
LEAN = BASE["LEAN"]
RESULTS = (
    "lower_bound",
    "T_consistent",
    "T_values",
    "T_fourth",
    "T_one",
    "T_underCFL",
    "optimal",
    "simultaneous_minimum",
    "minimum",
    "rusanov_data",
    "rusanov_optimal",
    "rusanov_disagreement",
    "rusanov_endpoints",
)
INTERVAL_RESULTS = (
    "W_step",
    "W_upper",
    "upper_bound",
    "upper_bound_of_binding",
    "simultaneous_interval",
    "interval_iff",
    "rusanov_interval_iff",
    "rusanov_simultaneous",
)
SLACK_RESULTS = (
    "optimal_upper_bound",
    "simultaneous_full_interval",
    "simultaneous_coefficient",
    "full_interval_iff",
    "slack_one_interval",
    "slack_four_interval",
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
    names.extend(f"NumSpec.Rigidity.Fourth.{name}" for name in (*RESULTS, *INTERVAL_RESULTS))
    names.extend(f"NumSpec.Rigidity.Fourth.{name}" for name in SLACK_RESULTS)
    expected = {"NumSpec.sound", "NumSpec.Paper.accepted", "NumSpec.Paper.refuted", *names}
    if len(expected) != 68 + len(SLACK_RESULTS):
        sys.exit("Unexpected theorem inventory.")
    module = "\n".join([
        "import Mathlib.Data.Real.Archimedean",
        "import Mathlib.Tactic.Linarith",
        (HERE.parent / "Checker.lean").read_text(encoding="utf-8"),
        (RIGIDITY / "Rigidity.lean").read_text(encoding="utf-8"),
        (RIGIDITY / "sharp" / "Sharp.lean").read_text(encoding="utf-8"),
        (RIGIDITY / "joint" / "Joint.lean").read_text(encoding="utf-8"),
        (HERE / "Fourth.lean").read_text(encoding="utf-8"),
        (HERE / "Interval.lean").read_text(encoding="utf-8"),
        (HERE / "Slack.lean").read_text(encoding="utf-8"),
        *(f"#print axioms {name}" for name in names),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)

    for line in run.stdout.splitlines():
        match = BASE["REPORT"].fullmatch(line)
        if not match or match[1] not in expected:
            sys.exit(f"Unexpected Lean output: {line}")
        expected.remove(match[1])
        if match[2] and not set(match[2].split(", ")) <= BASE["ALLOWED"]:
            sys.exit(f"Unexpected axioms: {line}")
    if expected:
        sys.exit(f"Missing axiom reports: {sorted(expected)}")


if __name__ == "__main__":
    main()
