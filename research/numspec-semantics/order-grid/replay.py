"""Check the grid results after the sharp rigidity module, in declaration order."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
SHARP = runpy.run_path(str(HERE.parent / "rigidity/sharp/replay.py"))
BASE = SHARP["BASE"]
LEAN = SHARP["LEAN"]
RESULTS = (
    "flux_consistent",
    "endpoint_step",
    "pass",
    "pass_iff",
    "continuum_iff",
    "finite_gap",
    "threshold_iff",
    "quarter_pass",
    "eighth_drop",
)


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    if not env.get("LEAN_PATH"):
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Prebuild the pinned Lean dependencies or supply LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))
    if not all(Path(p).is_absolute() for p in env["LEAN_PATH"].split(os.pathsep)):
        sys.exit("LEAN_PATH must contain absolute library paths.")

    names = [
        *(f"NumSpec.Rigidity.{name}" for name in BASE["RESULTS"]),
        *(f"NumSpec.Rigidity.Sharp.{name}" for name in SHARP["RESULTS"]),
        *(f"NumSpec.Rigidity.Grid.{name}" for name in RESULTS),
    ]
    module = "\n".join([
        "import Mathlib.Data.Real.Archimedean",
        "import Mathlib.Tactic.Linarith",
        "import Mathlib.Data.Set.Finite.Basic",
        (HERE.parent / "Checker.lean").read_text(encoding="utf-8"),
        (BASE["HERE"] / "Rigidity.lean").read_text(encoding="utf-8"),
        (SHARP["HERE"] / "Sharp.lean").read_text(encoding="utf-8"),
        (HERE / "Grid.lean").read_text(encoding="utf-8"),
        *(f"#print axioms {name}" for name in names),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)

    expected = ["NumSpec.sound", "NumSpec.Paper.accepted", "NumSpec.Paper.refuted", *names]
    reports = run.stdout.splitlines()
    if len(reports) != len(expected):
        sys.exit(f"Expected {len(expected)} axiom reports, got {len(reports)}.")
    for name, line in zip(expected, reports):
        match = BASE["REPORT"].fullmatch(line)
        if not match or match[1] != name:
            sys.exit(f"Expected axiom report for {name}, got {line}")
        if match[2] and not set(match[2].split(", ")) <= BASE["ALLOWED"]:
            sys.exit(f"Unexpected axioms: {line}")


if __name__ == "__main__":
    main()
