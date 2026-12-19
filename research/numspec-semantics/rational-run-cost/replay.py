"""Check the decoded prefix cost proofs and the full inherited Runs transcript."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
RUNS = runpy.run_path(str(BASE / "rational-runs/replay.py"))
ENCODING = runpy.run_path(str(BASE / "rational-encoding/replay.py"))
MISS = RUNS["MISS"]
COUNTED = RUNS["COUNTED"]
QUADRATIC = RUNS["QUADRATIC"]
LEAN = RUNS["LEAN"]
STANDARD = RUNS["STANDARD"]
PRIVATE = RUNS["PRIVATE"] | {"runs_card"}
COST = (
    "runs_card",
    "collapseRuns_levels_length",
    "searchRuns_levels_miss",
    "searchRuns_levels_lt",
)
PREFIXES = (
    (0, 0, 0, 0),
    (3, 1, 0, 0),
    (4, 2, 6, 12),
    (11, 6, 90, 165),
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
    reports += tuple((f"NumSpec.Edge.{name}", STANDARD) for name in COST)
    inventory = checker + reports
    if len(checker + inherited) != 63 or len(inventory) != 70 or len(dict(inventory)) != 70:
        sys.exit("Unexpected axiom inventory.")

    evals = COUNTED["EVALS"] + tuple(
        (
            f"let xs : List ℚ := {xs}\n"
            "      ((searchQuadratic Paper.spec xs).isNone, xs.toFinset.card, "
            "(searchCounted Paper.spec xs).2)",
            f"(true, {distinct}, {calls})",
        )
        for xs, distinct, calls in MISS["MISSES"]
    ) + RUNS["EVALS"]
    if len(evals) != 17 or len(PREFIXES) != 4:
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
        for bound, distinct, runs, counted in PREFIXES
    )

    sources = [BASE / "Checker.lean"] + [
        BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in COUNTED["FRAGMENTS"]
    ] + [
        MISS["HERE"] / "Miss.lean",
        RUNS["HERE"] / "Runs.lean",
        ENCODING["HERE"] / "Encoding.lean",
        HERE / "RunCost.lean",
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
