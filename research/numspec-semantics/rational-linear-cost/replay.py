"""Check the exact miss and encoding replays together with the linear scan bounds."""

import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
LEAN = HERE.parents[2] / "lean"
FRAGMENTS = (
    "Complete", "Edge", "Search", "Pairs", "Scores", "Shortlist", "Adjacent",
    "Quadratic", "Counted", "Miss", "Encoding",
)

# Checker.lean prints these three reports itself.
CHECKER = ("NumSpec.sound", "NumSpec.Paper.accepted", "NumSpec.Paper.refuted")
COMPLETE = ("NumSpec.fixed_ratio_witness", "NumSpec.check_complete")
MISS = (
    "boxes_iff", "compress_spec", "edge_complete",
    "searchList_sound", "searchList_iff", "search_sound", "search_eventually", "search_complete",
    "bestPairs", "bestPairs_length", "bestPairs_mem", "bestPairs_head", "bestPairs_cover",
    "leftScore", "rightScore", "center_iff", "left_iff", "right_iff", "center_dominates",
    "shortlist", "shortlist_length", "shortlist_iff",
    "searchAdjacent_sound", "searchAdjacent_iff", "searchAdjacent_eventually",
    "searchQuadratic", "searchQuadratic_sound", "searchQuadratic_iff",
    "searchQuadratic_eventually", "searchQuadratic_bound",
    "countList", "countSteps", "searchCounted", "scheduleChecks",
    "countList_fst", "searchCounted_fst", "countList_append", "countSteps_flat",
    "searchCounted_exact", "searchCounted_bound",
    "miss_countList_length", "miss_strict_succ", "miss_strict_length", "searchCounted_miss",
)
ENCODING = ("mem_levels_iff_encode_lt", "mem_levels_of_height", "height_of_mem_levels")
LINEAR = ("linear_levels_card", "prefix_miss_checks", "linear_miss_checks")
PRIVATE = {
    "countList", "countSteps", "countList_fst", "countList_append", "countSteps_flat",
    "miss_countList_length", "miss_strict_succ", "miss_strict_length", "linear_levels_card",
}
STANDARD = "depends on axioms: [propext, Classical.choice, Quot.sound]"
SMALLER = {
    "bestPairs": "does not depend on any axioms",
    "bestPairs_length": "does not depend on any axioms",
    "bestPairs_mem": "depends on axioms: [propext]",
}
EVALS = (
    ("(searchCounted Paper.spec []).2", "0"),
    ("(searchCounted Paper.spec [1, 1, 1]).2", "0"),
    ("(searchCounted Paper.spec [-2/5, 2/5]).2", "6"),
    ("(searchCounted Paper.spec [-2/5, 2/5, 1/2]).2", "13"),
    ("(searchCounted ⟨.scale (-1) .L, 1⟩ [0, 1, 2]).2", "1"),
    ("scheduleChecks Paper.spec (List.range 13)", "619"),
    ("scheduleChecks Paper.spec [1, 2, 4, 8, 16, 12, 10, 11]", "483"),
    ("scheduleChecks Paper.spec [20, 12, 8, 10, 11]", "487"),
) + tuple(
    (
        f"let xs : List ℚ := {xs}\n"
        "      ((searchQuadratic Paper.spec xs).isNone, xs.toFinset.card, "
        "(searchCounted Paper.spec xs).2)",
        f"(true, {distinct}, {calls})",
    )
    for xs, distinct, calls in (("levels 11", 6, 165), ("[1, 1, 1]", 1, 0), ("[]", 0, 0))
)


def report(name):
    short = name.split(".")[-1]
    prefix = "_private._stdin.0." if short in PRIVATE else ""
    return f"'{prefix}{name}' {SMALLER.get(short, STANDARD)}\n"


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    reports = COMPLETE + tuple(f"NumSpec.Edge.{name}" for name in MISS + ENCODING + LINEAR)
    if (len(CHECKER + COMPLETE + MISS), len(ENCODING), len(set(CHECKER + reports))) != (49, 3, 55):
        sys.exit("Unexpected axiom inventory.")
    sources = [BASE / "Checker.lean"] + [
        BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in FRAGMENTS
    ] + [HERE / "LinearCost.lean"]
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in sources),
        *(f"#print axioms {name}" for name in reports),
        "open NumSpec NumSpec.Edge",
        *(f"#eval {expr}" for expr, _ in EVALS),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    expected = "".join(report(name) for name in CHECKER + reports)
    expected += "".join(f"{result}\n" for _, result in EVALS)
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
