"""Replay the local Rusanov gap with the exact inherited reports and evaluations."""

import os
from pathlib import Path
import subprocess
import sys

BASE = Path(__file__).resolve().parent.parent
LEAN = BASE.parents[1] / "lean"
FRAGMENTS = (
    "Complete", "Edge", "Search", "Pairs", "Scores", "Shortlist", "Adjacent", "Quadratic",
    "Levels", "Cutoff", "Minimum", "Optimum", "Strict", "Three", "Gap",
)
STANDARD = "depends on axioms: [propext, Classical.choice, Quot.sound]"
NO_AXIOMS = "does not depend on any axioms"
EXCEPTIONS = {
    "NumSpec.Edge.bestPairs": NO_AXIOMS,
    "NumSpec.Edge.bestPairs_length": NO_AXIOMS,
    "NumSpec.Edge.bestPairs_mem": "depends on axioms: [propext]",
    "NumSpec.Edge.blockMin": NO_AXIOMS,
}
# Checker.lean prints the first three reports itself.
CHECKER = ("NumSpec.sound", "NumSpec.Paper.accepted", "NumSpec.Paper.refuted")
COMPLETE = ("NumSpec.fixed_ratio_witness", "NumSpec.check_complete")
OPTIMUM = (
    "boxes_iff", "compress_spec", "edge_complete",
    "searchList_sound", "searchList_iff", "search_sound", "search_eventually", "search_complete",
    "bestPairs", "bestPairs_length", "bestPairs_mem", "bestPairs_head", "bestPairs_cover",
    "leftScore", "rightScore", "center_iff", "left_iff", "right_iff", "center_dominates",
    "shortlist", "shortlist_length", "shortlist_iff",
    "searchAdjacent_sound", "searchAdjacent_iff", "searchAdjacent_eventually",
    "searchQuadratic", "searchQuadratic_sound", "searchQuadratic_iff",
    "searchQuadratic_eventually", "searchQuadratic_bound",
    "searchQuadratic_none_iff", "paper_holdsOn_and_refuted",
    "cutoff", "cutoff_nonneg", "cutoff_iff", "shortlist_rebind",
    "blockMin", "blockMin_none_iff", "blockMin_spec",
    "levelOptimum", "levelOptimum_none_iff", "levelOptimum_spec",
)
STRICT = ("local_cutoff_strict",)
THREE = (
    "local_two_iff", "local_three_iff",
    "searchQuadratic_local_three_iff", "searchQuadratic_local_example_iff",
)
GAP = (
    "local_levelOptimum_strict", "local_holdsOn_above_third", "local_levelOptimum_three",
    "local_three_between", "local_holds_iff",
)
EXAMPLES = (
    ("Paper.localFlux [-2/5, 2/5]", "some 1"),
    ("Paper.localFlux [-2/5, 2/5, 1/2]", "some (5 / 13)"),
    ("(.scale (-1) .L) [0, 1]", "some 0"),
    ("(.lit 0) [0, 1]", "none"),
)


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    requested = COMPLETE + tuple(
        f"NumSpec.Edge.{name}" for name in OPTIMUM + STRICT + THREE + GAP
    )
    reports = CHECKER + requested
    if (len(CHECKER + COMPLETE + OPTIMUM) != 47 or len(STRICT + THREE) != 5
            or len(reports) != 57 or len(set(reports)) != 57 or len(dict(EXAMPLES)) != 4):
        sys.exit("Unexpected replay inventory.")

    sources = [BASE / "Checker.lean"] + [
        BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in FRAGMENTS
    ]
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in sources),
        *(f"#print axioms {name}" for name in requested),
        "open NumSpec NumSpec.Edge",
        *(f"#eval (levelOptimum {args}).map Prod.fst" for args, _ in EXAMPLES),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    expected = "".join(f"'{name}' {EXCEPTIONS.get(name, STANDARD)}\n" for name in reports)
    expected += "".join(f"{result}\n" for _, result in EXAMPLES)
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
