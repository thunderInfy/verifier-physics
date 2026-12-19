"""Replay the small prefix proofs and the full center search transcript offline."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
CENTER = runpy.run_path(str(BASE / "rational-center/replay.py"))
COST = CENTER["COST"]
STRICT = CENTER["STRICT"]
RUNS = CENTER["RUNS"]
MISS = CENTER["MISS"]
COUNTED = CENTER["COUNTED"]
QUADRATIC = CENTER["QUADRATIC"]
ENCODING = CENTER["ENCODING"]
LEAN = CENTER["LEAN"]
STANDARD = CENTER["STANDARD"]
PRIVATE = CENTER["PRIVATE"] | {"centerSteps_first"}
SMALL = (
    "searchCenter_two", "searchCenter_three", "centerSteps_first",
    "searchCenter_four", "searchCenter_eight",
)


def reports():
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
    reports += cutoff + tuple((f"NumSpec.Edge.{name}", STANDARD) for name in CENTER["CENTER"])
    inventory = checker + reports
    if len(inventory) != 81 or len(dict(inventory)) != 81:
        sys.exit("Unexpected center axiom inventory.")

    inventory += tuple((f"NumSpec.Edge.{name}", STANDARD) for name in SMALL)
    if len(inventory) != 86 or len(dict(inventory)) != 86:
        sys.exit("Unexpected small prefix axiom inventory.")
    return inventory


def evaluations():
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

    evals += CENTER["EVALS"]
    if len(evals) != 27 or len(dict(evals)) != 27:
        sys.exit("Unexpected center evaluation count.")
    hits = tuple(
        (
            f"let r := searchCenter ({c}) (levels {bound})\n"
            "      (r.1.map (fun w => (w.lam, w.u, w.v)), r.2)",
            f"(some ({c}, {fields}), 1)",
        )
        for c in ("2", "1001 / 1000")
        for bound, fields in (
            (4, "(-1, -1, -1), -1, 0, -1"),
            (8, "(0, -1, 0), 0, -1 / 2, 0"),
        )
    )
    misses = tuple(
        (
            f"let r := searchCenter {c} (levels {bound})\n"
            "      (r.1.isNone, r.2)",
            f"(true, {calls})",
        )
        for c, bound, calls in ((2, 2, 0), (2, 3, 0), (1, 4, 2))
    )
    evals += hits + misses
    if len(evals) != 34 or len(dict(evals)) != 34:
        sys.exit("Unexpected small prefix evaluation inventory.")
    return evals


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    inventory = reports()
    evals = evaluations()
    sources = [BASE / "Checker.lean"] + [
        BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in COUNTED["FRAGMENTS"]
    ] + [
        MISS["HERE"] / "Miss.lean",
        RUNS["HERE"] / "Runs.lean",
        ENCODING["HERE"] / "Encoding.lean",
        COST["HERE"] / "RunCost.lean",
        STRICT["HERE"] / "Strict.lean",
        CENTER["HERE"] / "Center.lean",
        HERE / "CenterSmall.lean",
    ]
    if len(sources) != 17 or len(set(sources)) != 17:
        sys.exit("Unexpected source inventory.")
    # Checker prints the first three reports.
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in sources),
        *(f"#print axioms {name}" for name, _ in inventory[3:]),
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
