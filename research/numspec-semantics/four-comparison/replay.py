"""Check the two sharp radius proofs and their comparison in one Lean module."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
SECTOR = runpy.run_path(str(HERE.parent / "four-sector" / "replay.py"))
INTERPOLATION = runpy.run_path(str(HERE.parent / "interpolation" / "replay.py"))
FOUR = SECTOR["FOUR"]
FOURTH = FOUR["FOURTH"]
RIGIDITY = FOUR["RIGIDITY"]
JOINT = FOUR["JOINT"]
BASE = FOUR["BASE"]
LEAN = BASE["LEAN"]
RESULTS = (
    "shock_formula",
    "quadratic",
    "radii",
    "negative_h",
    "formula_gap",
    "formula_eq_iff",
    "sector_gap",
    "decomposition",
    "ratio_eq_iff",
    "family",
    "formula_relative_bound",
    "formula_sharpness",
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
            sys.exit("Supply cached library directories in LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))

    names = [f"NumSpec.Rigidity.{name}" for name in BASE["RESULTS"]]
    names.extend(f"NumSpec.Rigidity.Sharp.{name}" for name in JOINT["SHARP"]["RESULTS"])
    names.extend(f"NumSpec.Rigidity.Joint.{name}" for name in JOINT["RESULTS"])
    for group in ("RESULTS", "INTERVAL_RESULTS", "SLACK_RESULTS"):
        names.extend(f"NumSpec.Rigidity.Fourth.{name}" for name in FOURTH[group])
    names.extend(f"NumSpec.Rigidity.Four.{name}" for name in FOUR["RESULTS"])
    # Checker.lean prints these three reports directly.
    initial = ["NumSpec.sound", "NumSpec.Paper.accepted", "NumSpec.Paper.refuted"]
    if (len(initial) + len(names), len(SECTOR["RESULTS"]), len(INTERPOLATION["RESULTS"])) != (83, 12, 13):
        sys.exit("Unexpected inherited theorem inventory.")
    names.extend(f"NumSpec.Rigidity.Sector.{name}" for name in SECTOR["RESULTS"])
    names.extend(f"NumSpec.Rigidity.Interpolation.{name}" for name in INTERPOLATION["RESULTS"])
    names.extend(f"NumSpec.Rigidity.Comparison.{name}" for name in RESULTS)
    expected = initial + names
    if len(set(expected)) != len(expected):
        sys.exit("Duplicate theorem name.")

    sources = [
        HERE.parent / "Checker.lean",
        RIGIDITY / "Rigidity.lean",
        RIGIDITY / "sharp" / "Sharp.lean",
        RIGIDITY / "joint" / "Joint.lean",
        FOUR["PARENT"] / "Fourth.lean",
        FOUR["PARENT"] / "Interval.lean",
        FOUR["PARENT"] / "Slack.lean",
        FOUR["HERE"] / "Four.lean",
        SECTOR["HERE"] / "Sector.lean",
        INTERPOLATION["HERE"] / "Interpolation.lean",
        HERE / "Comparison.lean",
    ]
    module = "\n".join([
        "import Mathlib.Data.Real.Archimedean",
        "import Mathlib.Tactic.Linarith",
        *(source.read_text(encoding="utf-8") for source in sources),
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
        if match[2] is not None and not set(match[2].split(", ")) <= BASE["ALLOWED"]:
            sys.exit(f"Unexpected axioms: {line}")


if __name__ == "__main__":
    main()
