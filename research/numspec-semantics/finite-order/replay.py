"""Replay the unit-box results and the scaling proofs in one Lean module."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
GRID = runpy.run_path(str(HERE.parent / "order-grid/replay.py"))
BASE = GRID["BASE"]
SHARP = GRID["SHARP"]
LEAN = GRID["LEAN"]
RESULTS = (
    "order_scale",
    "order_pass",
    "order_drop",
    "order_gap",
    "order_suite_gap",
)


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    if not env.get("LEAN_PATH"):
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Supply the pinned, prebuilt libraries in LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))
    if not all(Path(p).is_absolute() for p in env["LEAN_PATH"].split(os.pathsep)):
        sys.exit("Supply absolute library directories in LEAN_PATH.")

    printed = ["NumSpec.sound", "NumSpec.Paper.accepted", "NumSpec.Paper.refuted"]
    inherited = [
        *(f"NumSpec.Rigidity.{name}" for name in BASE["RESULTS"]),
        *(f"NumSpec.Rigidity.Sharp.{name}" for name in SHARP["RESULTS"]),
        *(f"NumSpec.Rigidity.Grid.{name}" for name in GRID["RESULTS"]),
    ]
    requested = inherited + [f"NumSpec.Pipeline.{name}" for name in RESULTS]
    expected = printed + requested
    if len(printed + inherited) != 49 or len(expected) != 54 or len(set(expected)) != 54:
        sys.exit("Unexpected theorem inventory.")

    module = "\n".join([
        "import Mathlib.Data.Real.Archimedean",
        "import Mathlib.Tactic.Linarith",
        "import Mathlib.Data.Set.Finite.Basic",
        (HERE.parent / "Checker.lean").read_text(encoding="utf-8"),
        (BASE["HERE"] / "Rigidity.lean").read_text(encoding="utf-8"),
        (SHARP["HERE"] / "Sharp.lean").read_text(encoding="utf-8"),
        (GRID["HERE"] / "Grid.lean").read_text(encoding="utf-8"),
        (HERE / "Finite.lean").read_text(encoding="utf-8"),
        *(f"#print axioms {name}" for name in requested),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)

    reports = run.stdout.splitlines()
    if len(reports) != len(expected):
        sys.exit(f"Expected {len(expected)} axiom reports, got {len(reports)}.")
    for name, line in zip(expected, reports, strict=True):
        match = BASE["REPORT"].fullmatch(line)
        if not match or match[1] != name:
            sys.exit(f"Expected axiom report for {name}, got {line}")
        if match[2] and not set(match[2].split(", ")) <= BASE["ALLOWED"]:
            sys.exit(f"Unexpected axioms: {line}")


if __name__ == "__main__":
    main()
