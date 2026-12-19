"""Check optimal tree representations in one pinned Lean module."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
EXPLICIT = runpy.run_path(str(ROOT / "four-explicit/replay.py"))
VALUES = runpy.run_path(str(ROOT / "text-values/replay.py"))
LEAN = EXPLICIT["LEAN"]
FOUR = EXPLICIT["FOUR"]
FOURTH = EXPLICIT["FOURTH"]
JOINT = EXPLICIT["JOINT"]
RIGIDITY = EXPLICIT["RIGIDITY"]
SOURCES = (
    *VALUES["SOURCES"],  # Checker, Grammar, Parser, Values
    RIGIDITY / "Rigidity.lean",
    RIGIDITY / "sharp/Sharp.lean",
    RIGIDITY / "joint/Joint.lean",
    FOUR["PARENT"] / "Fourth.lean",
    FOUR["PARENT"] / "Interval.lean",
    FOUR["PARENT"] / "Slack.lean",
    EXPLICIT["PARENT"] / "Four.lean",
    ROOT / "four-explicit/Explicit.lean",
    HERE / "Optimal.lean",
)
RESULTS = (
    "flux_representable",
    "radius_isGreatest",
    "exists_iff",
    "positive_iff",
    "translated_necessary",
    "separation",
)


def inventory():
    # Checker and Parser already print these reports in source order.
    printed = [
        "NumSpec.sound", "NumSpec.Paper.accepted", "NumSpec.Paper.refuted",
        "NumSpec.Text.Tree.correct", "NumSpec.Text.parse_spell", "NumSpec.Text.sound",
    ]
    groups = [
        ("NumSpec.Text.Values", VALUES["RESULTS"]),
        ("NumSpec.Rigidity", EXPLICIT["BASE"]["RESULTS"]),
        ("NumSpec.Rigidity.Sharp", JOINT["SHARP"]["RESULTS"]),
        ("NumSpec.Rigidity.Joint", JOINT["RESULTS"]),
        ("NumSpec.Rigidity.Fourth", FOURTH["RESULTS"]),
        ("NumSpec.Rigidity.Fourth", FOURTH["INTERVAL_RESULTS"]),
        ("NumSpec.Rigidity.Fourth", FOURTH["SLACK_RESULTS"]),
        ("NumSpec.Rigidity.Four", FOUR["RESULTS"]),
        ("NumSpec.Rigidity.Explicit", EXPLICIT["RESULTS"]),
        ("NumSpec.Text.Optimal", RESULTS),
    ]
    names = [f"{ns}.{name}" for ns, results in groups for name in results]
    expected = printed + names
    if (set(printed) != VALUES["INHERITED"] or len(expected) != 95 + len(RESULTS)
            or len(set(expected)) != len(expected)):
        sys.exit("Unexpected theorem inventory.")
    return names, expected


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

    names, expected = inventory()
    module = "\n".join([
        "import Mathlib.Data.Int.ModEq",
        "import Mathlib.Data.Real.Archimedean",
        "import Mathlib.Tactic.Linarith",
        *(path.read_text(encoding="utf-8") for path in SOURCES),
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
        match = VALUES["REPORT"].fullmatch(line)
        if not match or match[1] != name:
            sys.exit(f"Expected axiom report for {name}, got {line}")
        if match[2] and not set(match[2].split(", ")) <= VALUES["ALLOWED"]:
            sys.exit(f"Unexpected axioms: {line}")


if __name__ == "__main__":
    main()
