"""Check real bounds together with rational completeness and the original checker."""

import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LEAN = HERE.parents[2] / "lean"
CHECKER = ("NumSpec.sound", "NumSpec.Paper.accepted", "NumSpec.Paper.refuted")
COMPLETE = ("NumSpec.fixed_ratio_witness", "NumSpec.check_complete")
RESULTS = ("NumSpec.real_failure_iff", "NumSpec.real_holds_iff", "NumSpec.unbounded_iff_constant")


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        (HERE.parent / "Checker.lean").read_text(encoding="utf-8"),
        (HERE.parent / "rational-complete" / "Complete.lean").read_text(encoding="utf-8"),
        (HERE / "Real.lean").read_text(encoding="utf-8"),
        *(f"#print axioms {name}" for name in COMPLETE + RESULTS),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    expected = "".join(
        f"'{name}' depends on axioms: [propext, Classical.choice, Quot.sound]\n"
        for name in CHECKER + COMPLETE + RESULTS
    )
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
