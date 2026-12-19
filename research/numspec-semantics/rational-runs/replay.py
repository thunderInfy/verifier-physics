"""Replay the miss proof and check run collapse, first witnesses and call counts."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
MISS = runpy.run_path(str(BASE / "rational-miss/replay.py"))
COUNTED = MISS["COUNTED"]
QUADRATIC = COUNTED["QUADRATIC"]
LEAN = COUNTED["LEAN"]
STANDARD = COUNTED["STANDARD"]
NO_AXIOMS = QUADRATIC["NO_AXIOMS"]
HELPERS = (
    ("RunsWithin", NO_AXIOMS),
    ("runs_collapse", NO_AXIOMS),
    ("runs_map", NO_AXIOMS),
    ("runs_append", NO_AXIOMS),
    ("runs_head", NO_AXIOMS),
    ("runs_pairs", STANDARD),
    ("runs_shortlist", STANDARD),
    ("runs_count", STANDARD),
    ("runs_search", STANDARD),
)
PRIVATE = MISS["PRIVATE"].union(name for name, _ in HELPERS)
RUNS = (
    ("collapseRuns", NO_AXIOMS),
    ("searchRuns", STANDARD),
    *HELPERS,
    ("searchRuns_fst", STANDARD),
    ("searchRuns_le", STANDARD),
    ("searchRuns_miss", STANDARD),
)
HIT = "some (1, (1 / 3, -1 / 2, 1 / 3), 1 / 3, -1 / 3, 1 / 3)"
EVALS = (
    ("collapseRuns [-2, -2, 2, -2, -2, 1, 1, 1, -1]", "[-2, 2, -2, 1, -1]"),
    (
        "let xs : List ℚ := [2/5, 1/2, -2/5, -2/5, 2/5, 1/2]\n"
        "      (collapseRuns (xs.mergeSort (fun a b => |b| ≤ |a|)), "
        "(searchRuns Paper.spec xs).2, (searchCounted Paper.spec xs).2)",
        "([1 / 2, 2 / 5, -2 / 5, 2 / 5], 17, 25)",
    ),
    (
        "let r := searchRuns Paper.spec []\n"
        "      (collapseRuns [], r.1.isNone, r.2)",
        "([], true, 0)",
    ),
    (
        "let xs := levels 11\n"
        "      let r := searchRuns Paper.spec xs\n"
        "      (r.1.isNone, r.2, (searchCounted Paper.spec xs).2)",
        "(true, 90, 165)",
    ),
    (
        "let xs := levels 12\n"
        "      let r := searchRuns Paper.spec xs\n"
        "      let fields := fun w : Witness => (w.lam, w.u, w.v)\n"
        "      (r.1.map fields, (searchQuadratic Paper.spec xs).map fields, "
        "r.2, (searchCounted Paper.spec xs).2)",
        f"({HIT}, {HIT}, 29, 49)",
    ),
    (
        "((List.range 13).map fun b => (searchRuns Paper.spec (levels b)).2).sum",
        "323",
    ),
)


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    checker = tuple((name, STANDARD) for name in QUADRATIC["CHECKER"])
    inherited = QUADRATIC["REPORTS"] + tuple(
        (f"NumSpec.Edge.{name}", STANDARD) for name in COUNTED["COUNTED"]
    )
    inherited += tuple(
        (f"NumSpec.Edge.{name}", STANDARD) for name in MISS["HELPERS"] + ("searchCounted_miss",)
    )
    reports = inherited + tuple((f"NumSpec.Edge.{name}", report) for name, report in RUNS)
    inventory = checker + reports
    if len(checker + inherited) != 49 or len(inventory) != 63 or len(dict(inventory)) != 63:
        sys.exit("Unexpected axiom inventory.")
    evals = COUNTED["EVALS"] + tuple(
        (
            f"let xs : List ℚ := {xs}\n"
            "      ((searchQuadratic Paper.spec xs).isNone, xs.toFinset.card, "
            "(searchCounted Paper.spec xs).2)",
            f"(true, {distinct}, {calls})",
        )
        for xs, distinct, calls in MISS["MISSES"]
    )
    if len(evals) != 11 or len(EVALS) != 6:
        sys.exit("Unexpected evaluation count.")
    evals += EVALS
    sources = [BASE / "Checker.lean"] + [
        BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in COUNTED["FRAGMENTS"]
    ] + [MISS["HERE"] / "Miss.lean", HERE / "Runs.lean"]
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in sources),
        *(f"#print axioms {name}" for name, _ in reports),
        "open NumSpec NumSpec.Edge",
        *(f"#eval {expr}" for expr, _ in evals),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    expected = ""
    for name, report in inventory:
        prefix = "_private._stdin.0." if name.split(".")[-1] in PRIVATE else ""
        expected += f"'{prefix}{name}' {report}\n"
    expected += "".join(f"{result}\n" for _, result in evals)
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
