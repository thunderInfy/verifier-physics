"""Replay the threshold proofs and check every axiom report and query trace."""

import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LEAN = HERE.parents[2] / "lean"
PREFIX = "NumSpec.Edge.Halving"
STANDARD = "depends on axioms: [propext, Classical.choice, Quot.sound]"
SMALLER = "depends on axioms: [propext, Quot.sound]"
NONE = "does not depend on any axioms"
REPORTS = (
    ("Plan", NONE),
    ("run", NONE),
    ("Bounds", NONE),
    ("Bounds.length_le", NONE),
    ("plan", NONE),
    ("bisect", NONE),
    ("plan_bounds", SMALLER),
    ("plan_trace", STANDARD),
    ("bisect_spec", STANDARD),
    ("Bounds.width_le", SMALLER),
    ("exists_plan_iff", STANDARD),
)
CASES = (
    (0, 8, 1, "(1, [4, 2, 1])"),
    (0, 8, 8, "(8, [4, 6, 7])"),
    (0, 8, 4, "(4, [4, 2, 3])"),
    (7, 8, 8, "(8, [])"),
    (3, 10, 6, "(6, [6, 4, 5])"),
    (4, 36, 12, "(12, [20, 12, 8, 10, 11])"),
)


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        (HERE / "Halving.lean").read_text(encoding="utf-8"),
        *(f"#print axioms {PREFIX}.{name}" for name, _ in REPORTS),
        *(f"#eval {PREFIX}.bisect (fun B => decide ({n} ≤ B)) {lo} {hi}"
          for lo, hi, n, _ in CASES),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    expected = "".join(f"'{PREFIX}.{name}' {report}\n" for name, report in REPORTS)
    expected += "".join(f"{result}\n" for _, _, _, result in CASES)
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
