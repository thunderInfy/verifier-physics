"""Replay both fragments and require the exact axiom reports, traces and witnesses."""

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
HALVING_REPORTS = (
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
CACHE_REPORTS = (
    ("runCached", NONE),
    ("bisectCached", NONE),
    ("runCached_projection", NONE),
    ("planCached_spec", STANDARD),
    ("bisectCached_spec", STANDARD),
)
CASES = (
    (0, 8, 1, "(1, [4, 2, 1])", "(1, [4, 2, 1], some 101)"),
    (0, 8, 8, "(8, [4, 6, 7])", "(8, [4, 6, 7], none)"),
    (0, 8, 4, "(4, [4, 2, 3])", "(4, [4, 2, 3], some 104)"),
    (7, 8, 8, "(8, [])", "(8, [], none)"),
    (3, 10, 6, "(6, [6, 4, 5])", "(6, [6, 4, 5], some 106)"),
    (4, 36, 12, "(12, [20, 12, 8, 10, 11])", "(12, [20, 12, 8, 10, 11], some 112)"),
)


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    reports = HALVING_REPORTS + CACHE_REPORTS
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        (HERE.parent / "rational-halving" / "Halving.lean").read_text(encoding="utf-8"),
        (HERE / "Cache.lean").read_text(encoding="utf-8"),
        *(f"#print axioms {PREFIX}.{name}" for name, _ in reports),
        *(f"#eval {PREFIX}.bisect (fun B => decide ({n} ≤ B)) {lo} {hi}"
          for lo, hi, n, _, _ in CASES),
        *(f"#eval {PREFIX}.bisectCached (fun B => if {n} ≤ B then some (100 + B) else none) {lo} {hi}"
          for lo, hi, n, _, _ in CASES),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    expected = "".join(f"'{PREFIX}.{name}' {report}\n" for name, report in reports)
    expected += "".join(f"{plain}\n" for _, _, _, plain, _ in CASES)
    expected += "".join(f"{cached}\n" for _, _, _, _, cached in CASES)
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
