"""Replay the sharp monotonicity and primitive bounds with their dependencies in one Lean process."""

import os
from pathlib import Path
from runpy import run_path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LOCALITY = run_path(str(HERE.parent / "locality/replay.py"))
LEAN = LOCALITY["LEAN"]
THRESHOLD = (
    "shift", "gap", "root", "root_spec", "box_iff", "monoAt_iff", "underCFL_iff",
)
RADIUS = ("radius_bounds", "small_radius")
FIXED_BOX = (
    "Good", "peak_at_cutoff", "peak_above", "good_iff", "fixed_thresholds", "iterate_iff",
)


def module():
    return "\n".join([
        "import Mathlib.Data.Real.Sqrt",
        "import Mathlib.Topology.Order.IntermediateValue",
        "import Mathlib.Topology.Instances.Real.Lemmas",
        LOCALITY["module"](),
        (HERE / "Threshold.lean").read_text(encoding="utf-8"),
        *(f"#print axioms NumSpec.Primitive.Threshold.{name}" for name in THRESHOLD),
        (HERE / "Radius.lean").read_text(encoding="utf-8"),
        *(f"#print axioms NumSpec.Primitive.Threshold.{name}" for name in RADIUS),
        (HERE / "FixedBox.lean").read_text(encoding="utf-8"),
        *(f"#print axioms NumSpec.Primitive.Threshold.{name}" for name in FIXED_BOX),
    ])


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    if not env.get("LEAN_PATH"):
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Prebuild the pinned Lean dependencies or supply LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module(), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    names = (
        *LOCALITY["INHERITED"], *LOCALITY["QUERIES"],
        *(f"Primitive.Threshold.{name}" for name in THRESHOLD),
        *(f"Primitive.Threshold.{name}" for name in RADIUS),
        *(f"Primitive.Threshold.{name}" for name in FIXED_BOX),
    )
    expected = [
        f"'NumSpec.{name}' depends on axioms: [propext, Classical.choice, Quot.sound]"
        for name in names
    ]
    if run.stdout.splitlines() != expected:
        sys.exit("Unexpected Lean axiom report.")


if __name__ == "__main__":
    main()
