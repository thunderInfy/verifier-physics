"""Check the center search together with the full run-cost transcript and strict cutoff."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
COST = runpy.run_path(str(BASE / "rational-run-cost/replay.py"))
STRICT = runpy.run_path(str(BASE / "rational-strict/replay.py"))
RUNS = COST["RUNS"]
MISS = COST["MISS"]
COUNTED = COST["COUNTED"]
QUADRATIC = COST["QUADRATIC"]
ENCODING = COST["ENCODING"]
LEAN = COST["LEAN"]
STANDARD = COST["STANDARD"]
HELPERS = (
    "centerBlock", "centerSteps", "count_outer", "count_center_block",
    "center_search",
)
PRIVATE = COST["PRIVATE"].union(HELPERS)
CENTER = HELPERS + (
    "searchCenter", "searchCenter_fst", "searchCenter_le", "searchCenter_hit",
    "searchCenter_levels_miss",
)
HIT = RUNS["HIT"]
EVALS = (
    (
        "let a := searchCenter Paper.spec.bound []\n"
        "      (a.1.isNone, a.2)",
        "(true, 0)",
    ),
    (
        "let xs : List ℚ := [2/5, 1/2, -2/5, -2/5, 2/5, 1/2]\n"
        "      let a := searchCenter Paper.spec.bound xs\n"
        "      let fields := fun w : Witness => (w.lam, w.u, w.v)\n"
        "      (a.1.map fields, (searchQuadratic Paper.spec xs).map fields, "
        "a.2, (searchRuns Paper.spec xs).2)",
        "(some (1, (-2 / 5, 2 / 5, -2 / 5), -2 / 5, 1 / 2, -2 / 5), "
        "some (1, (-2 / 5, 2 / 5, -2 / 5), -2 / 5, 1 / 2, -2 / 5), 5,\n  17)",
    ),
    (
        "([0, -1] : List ℚ).map fun c =>\n"
        "      let xs : List ℚ := [1, -1, 1]\n"
        "      let a := searchCenter c xs\n"
        "      (a.1.isNone, a.2, (searchRuns ⟨Paper.localFlux, c⟩ xs).2)",
        "[(true, 3, 9), (true, 3, 9)]",
    ),
    (
        "let xs := levels 11\n"
        "      let a := searchCenter Paper.spec.bound xs\n"
        "      (a.1.isNone, a.2, (searchRuns Paper.spec xs).2)",
        "(true, 30, 90)",
    ),
    (
        "let xs := levels 12\n"
        "      let a := searchCenter Paper.spec.bound xs\n"
        "      let b := searchRuns Paper.spec xs\n"
        "      let fields := fun w : Witness => (w.lam, w.u, w.v)\n"
        "      (a.1.map fields, b.1.map fields, (searchQuadratic Paper.spec xs).map fields, "
        "a.2, b.2)",
        f"({HIT}, {HIT},\n  {HIT}, 8, 29)",
    ),
    (
        "let bs := [20, 12, 8, 10, 11]\n"
        "      let a := bs.map fun b => (searchCenter Paper.spec.bound (levels b)).2\n"
        "      let r := bs.map fun b => (searchRuns Paper.spec (levels b)).2\n"
        "      (a, r, a.sum, r.sum, scheduleChecks Paper.spec bs)",
        "([12, 8, 12, 20, 30], [45, 29, 36, 60, 90], 82, 260, 487)",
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
        (f"NumSpec.Edge.{name}", STANDARD)
        for name in COUNTED["COUNTED"] + MISS["HELPERS"] + ("searchCounted_miss",)
    ) + tuple((f"NumSpec.Edge.{name}", report) for name, report in RUNS["RUNS"])
    reports = inherited + tuple((name, STANDARD) for name in ENCODING["ENCODING"])
    reports += tuple((f"NumSpec.Edge.{name}", STANDARD) for name in COST["COST"])
    inventory = checker + reports
    if len(checker + inherited) != 63 or len(inventory) != 70 or len(dict(inventory)) != 70:
        sys.exit("Unexpected axiom inventory.")

    cutoff = (("NumSpec.Edge.local_cutoff_strict", STANDARD),)
    if (STRICT["CHECKER"] != QUADRATIC["CHECKER"]
            or STRICT["REPORTS"] != QUADRATIC["REPORTS"] + cutoff):
        sys.exit("Unexpected strict dependencies.")
    reports += cutoff + tuple((f"NumSpec.Edge.{name}", STANDARD) for name in CENTER)
    inventory = checker + reports
    if len(inventory) != 81 or len(dict(inventory)) != 81:
        sys.exit("Unexpected center axiom inventory.")

    evals = COUNTED["EVALS"] + tuple(
        (
            f"let xs : List ℚ := {xs}\n"
            "      ((searchQuadratic Paper.spec xs).isNone, xs.toFinset.card, "
            "(searchCounted Paper.spec xs).2)",
            f"(true, {distinct}, {calls})",
        )
        for xs, distinct, calls in MISS["MISSES"]
    ) + RUNS["EVALS"]
    if len(evals) != 17 or len(COST["PREFIXES"]) != 4:
        sys.exit("Unexpected evaluation count.")
    evals += tuple(
        (
            f"let xs := levels {bound}\n"
            "      let runs := searchRuns Paper.spec xs\n"
            "      let counted := searchCounted Paper.spec xs\n"
            "      let zs := xs.mergeSort (fun a b => |b| ≤ |a|)\n"
            "      ((searchQuadratic Paper.spec xs).isNone, runs.1.isNone, counted.1.isNone, "
            "xs.toFinset.card, (collapseRuns zs).length, runs.2, counted.2)",
            f"(true, true, true, {distinct}, {distinct}, {runs}, {counted})",
        )
        for bound, distinct, runs, counted in COST["PREFIXES"]
    )

    if len(evals) != 21 or len(EVALS) != 6:
        sys.exit("Unexpected center evaluation count.")
    evals += EVALS
    sources = [BASE / "Checker.lean"] + [
        BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in COUNTED["FRAGMENTS"]
    ] + [
        MISS["HERE"] / "Miss.lean",
        RUNS["HERE"] / "Runs.lean",
        ENCODING["HERE"] / "Encoding.lean",
        COST["HERE"] / "RunCost.lean",
        STRICT["HERE"] / "Strict.lean",
        HERE / "Center.lean",
    ]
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
