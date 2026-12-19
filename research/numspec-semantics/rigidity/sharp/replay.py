"""Replay the rigidity results and their exact extremizers in one Lean module."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RIGIDITY = HERE.parent
# Reuse the inherited theorem list, toolchain location and axiom policy.
BASE = runpy.run_path(str(RIGIDITY / "replay.py"))
LEAN = BASE["LEAN"]
RESULTS = (
    "A_underCFL",
    "B_underCFL",
    "reflect_A_underCFL",
    "A_consistent",
    "reflect_A_consistent",
    "B_consistent",
    "A_error",
    "reflect_A_error",
    "B_values",
    "B_error",
    "B_defect_sum",
    "A_radius",
    "reflect_A_radius",
    "B_radius",
    "nonneg_isGreatest",
    "nonpos_isGreatest",
    "mixed_isGreatest",
)


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    if not env.get("LEAN_PATH"):
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Prebuild the pinned Lean dependencies or supply LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))

    names = [f"NumSpec.Rigidity.{name}" for name in BASE["RESULTS"]]
    names.extend(f"NumSpec.Rigidity.Sharp.{name}" for name in RESULTS)
    module = "\n".join([
        "import Mathlib.Data.Real.Archimedean",
        "import Mathlib.Tactic.Linarith",
        (RIGIDITY.parent / "Checker.lean").read_text(encoding="utf-8"),
        (RIGIDITY / "Rigidity.lean").read_text(encoding="utf-8"),
        (HERE / "Sharp.lean").read_text(encoding="utf-8"),
        *(f"#print axioms {name}" for name in names),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)

    expected = {"NumSpec.sound", "NumSpec.Paper.accepted", "NumSpec.Paper.refuted", *names}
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
