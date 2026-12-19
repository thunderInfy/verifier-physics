"""Check rational completeness together with the original counterexample checker."""

import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LEAN = HERE.parents[2] / "lean"
INHERITED = ("NumSpec.sound", "NumSpec.Paper.accepted", "NumSpec.Paper.refuted")
RESULTS = ("NumSpec.fixed_ratio_witness", "NumSpec.check_complete")


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        (HERE.parent / "Checker.lean").read_text(encoding="utf-8"),
        (HERE / "Complete.lean").read_text(encoding="utf-8"),
        *(f"#print axioms {name}" for name in RESULTS),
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
        for name in INHERITED + RESULTS
    )
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
