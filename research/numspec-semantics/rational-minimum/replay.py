"""Replay the streaming minimum and require the exact ordered axiom reports."""

import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LEAN = HERE.parents[2] / "lean"
STANDARD = "depends on axioms: [propext, Classical.choice, Quot.sound]"
NO_AXIOMS = "does not depend on any axioms"
# Checker.lean prints the first three reports itself.
CHECKER = ("NumSpec.sound", "NumSpec.Paper.accepted", "NumSpec.Paper.refuted")
SHARED = (
    "NumSpec.fixed_ratio_witness",
    "NumSpec.check_complete",
    "NumSpec.Edge.boxes_iff",
    "NumSpec.Edge.compress_spec",
    "NumSpec.Edge.edge_complete",
    "NumSpec.Edge.searchList_sound",
    "NumSpec.Edge.searchList_iff",
    "NumSpec.Edge.search_sound",
    "NumSpec.Edge.search_eventually",
    "NumSpec.Edge.search_complete",
)
PAIRS = (
    ("NumSpec.Edge.bestPairs", NO_AXIOMS),
    ("NumSpec.Edge.bestPairs_length", NO_AXIOMS),
    ("NumSpec.Edge.bestPairs_mem", "depends on axioms: [propext]"),
    ("NumSpec.Edge.bestPairs_head", STANDARD),
    ("NumSpec.Edge.bestPairs_cover", STANDARD),
)
SCORES = (
    "NumSpec.Edge.leftScore",
    "NumSpec.Edge.rightScore",
    "NumSpec.Edge.center_iff",
    "NumSpec.Edge.left_iff",
    "NumSpec.Edge.right_iff",
    "NumSpec.Edge.center_dominates",
)
SHORTLIST = (
    "NumSpec.Edge.shortlist",
    "NumSpec.Edge.shortlist_length",
    "NumSpec.Edge.shortlist_iff",
)
ADJACENT = (
    "NumSpec.Edge.searchAdjacent_sound",
    "NumSpec.Edge.searchAdjacent_iff",
    "NumSpec.Edge.searchAdjacent_eventually",
)
QUADRATIC = (
    "NumSpec.Edge.searchQuadratic",
    "NumSpec.Edge.searchQuadratic_sound",
    "NumSpec.Edge.searchQuadratic_iff",
    "NumSpec.Edge.searchQuadratic_eventually",
    "NumSpec.Edge.searchQuadratic_bound",
)
MINIMUM = (
    ("NumSpec.Edge.blockMin", NO_AXIOMS),
    ("NumSpec.Edge.blockMin_none_iff", STANDARD),
    ("NumSpec.Edge.blockMin_spec", STANDARD),
)
REPORTS = (
    *((name, STANDARD) for name in SHARED),
    *PAIRS,
    *((name, STANDARD) for name in SCORES + SHORTLIST + ADJACENT + QUADRATIC),
    *MINIMUM,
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
        (HERE.parent / "Checker.lean").read_text(encoding="utf-8"),
        (HERE.parent / "rational-complete" / "Complete.lean").read_text(encoding="utf-8"),
        (HERE.parent / "rational-edge" / "Edge.lean").read_text(encoding="utf-8"),
        (HERE.parent / "rational-search" / "Search.lean").read_text(encoding="utf-8"),
        (HERE.parent / "rational-pairs" / "Pairs.lean").read_text(encoding="utf-8"),
        (HERE.parent / "rational-scores" / "Scores.lean").read_text(encoding="utf-8"),
        (HERE.parent / "rational-shortlist" / "Shortlist.lean").read_text(encoding="utf-8"),
        (HERE.parent / "rational-adjacent" / "Adjacent.lean").read_text(encoding="utf-8"),
        (HERE.parent / "rational-quadratic" / "Quadratic.lean").read_text(encoding="utf-8"),
        (HERE / "Minimum.lean").read_text(encoding="utf-8"),
        *(f"#print axioms {name}" for name, _ in REPORTS),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    expected = "".join(f"'{name}' {STANDARD}\n" for name in CHECKER)
    expected += "".join(f"'{name}' {report}\n" for name, report in REPORTS)
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
