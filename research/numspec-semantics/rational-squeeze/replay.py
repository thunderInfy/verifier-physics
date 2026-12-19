"""Replay the scalar squeeze and require the exact ordered axiom reports."""

import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LEAN = HERE.parents[2] / "lean"
THEOREMS = (
    "NumSpec.Edge.scaled_cutoff_squeeze",
    "NumSpec.Edge.scaled_cutoff_epsilon",
)
STANDARD = "depends on axioms: [propext, Classical.choice, Quot.sound]"


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        "import Mathlib.Data.Real.Basic",
        "import Mathlib.Tactic.NormNum",
        "import Mathlib.Tactic.Ring",
        (HERE / "Squeeze.lean").read_text(encoding="utf-8"),
        *(f"#print axioms {name}" for name in THEOREMS),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    if run.stdout != "".join(f"'{name}' {STANDARD}\n" for name in THEOREMS):
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
