"""Replay the Burgers rigidity results against prebuilt Lean libraries."""

import os
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LEAN = HERE.parents[2] / "lean"
RESULTS = (
    "underCFL_eval_iff",
    "UnderCFL.left_mono",
    "UnderCFL.right_anti",
    "UnderCFL.center",
    "quadratic_increment",
    "Consistent.zero",
    "UnderCFL.J_step",
    "UnderCFL.J_upper",
    "UnderCFL.mixed_nonpos",
    "UnderCFL.defects_nonneg",
    "UnderCFL.J_lower",
    "UnderCFL.cfl_le_one",
    "UnderCFL.defect_sum_le",
    "UnderCFL.mixed_bound",
    "UnderCFL.axis_upper",
    "UnderCFL.nonneg_bound",
    "Consistent.reflect",
    "UnderCFL.reflect",
    "UnderCFL.nonpos_bound",
    "UnderCFL.rigidity",
)
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}
REPORT = re.compile(r"'([^']+)' (?:depends on axioms: \[(.*)\]|does not depend on any axioms)")


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    if not env.get("LEAN_PATH"):
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Prebuild the pinned Lean dependencies or supply LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))

    names = [f"NumSpec.Rigidity.{name}" for name in RESULTS]
    module = "\n".join([
        "import Mathlib.Data.Real.Archimedean",
        "import Mathlib.Tactic.Linarith",
        (HERE.parent / "Checker.lean").read_text(encoding="utf-8"),
        (HERE / "Rigidity.lean").read_text(encoding="utf-8"),
        *(f"#print axioms {name}" for name in names),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)

    # Checker.lean also prints these three reports.
    expected = {"NumSpec.sound", "NumSpec.Paper.accepted", "NumSpec.Paper.refuted", *names}
    for line in run.stdout.splitlines():
        match = REPORT.fullmatch(line)
        if not match or match[1] not in expected:
            sys.exit(f"Unexpected Lean output: {line}")
        expected.remove(match[1])
        if match[2] and not set(match[2].split(", ")) <= ALLOWED:
            sys.exit(f"Unexpected axioms: {line}")
    if expected:
        sys.exit(f"Missing axiom reports: {sorted(expected)}")


if __name__ == "__main__":
    main()
