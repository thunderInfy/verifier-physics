"""Replay validation and missed-prefix savings in one checked Lean transcript."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
VALIDATION = runpy.run_path(str(BASE / "rational-validation/replay.py"))
COST = runpy.run_path(str(BASE / "rational-run-cost/replay.py"))
LEAN = VALIDATION["LEAN"]
STANDARD = VALIDATION["STANDARD"]
PRIVATE = VALIDATION["PRIVATE"] | COST["PRIVATE"]
REPLAY = (
    "checkFirstRuns_levels_exact", "prefixSaving", "searchRuns_levels_saving",
    "scheduleRuns_saving", "checkFirstRuns_saving",
)


def reports():
    inherited = VALIDATION["reports"]() + tuple(
        (f"NumSpec.Edge.{name}", STANDARD) for name in COST["COST"]
    )
    inventory = inherited + tuple((f"NumSpec.Edge.{name}", STANDARD) for name in REPLAY)
    if len(inherited) != 87 or len(inventory) != 92 or len(dict(inventory)) != 92:
        sys.exit("Unexpected axiom inventory.")
    return inventory


def evaluations():
    inherited = VALIDATION["evaluations"]() + tuple(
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
    replay = (
        (
            "(searchRuns Paper.spec (levels 12)).1.map fun w =>\n"
            "        let d := (levels 11).toFinset.card\n"
            "        (d, 11 - d, prefixSaving 11, 1 + 3 * d * (d - 1), "
            "checkFirstRuns Paper.spec 12 w)",
            "some (6, 5, 75, 91, true, 91)",
        ),
    )
    schedules = tuple(
        (
            f"let bs := {bs}\n"
            "      let calls := scheduleRuns Paper.spec bs\n"
            f"      (calls, calls + prefixSaving {bound}, scheduleChecks Paper.spec bs)",
            result,
        )
        for bs, bound, result in (
            ([12, 11], 11, "(119, 194, 214)"),
            ([11, 12, 11], 11, "(209, 284, 379)"),
            ([3], 3, "(0, 0, 0)"),
        )
    )
    evals = inherited + replay + schedules
    if len(inherited) != 26 or len(evals) != 30 or len(dict(evals)) != 30:
        sys.exit("Unexpected evaluation inventory.")
    return evals


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    inventory = reports()
    evals = evaluations()
    fragments = VALIDATION["COUNTED"]["FRAGMENTS"] + (
        "Miss", "Runs", "Levels", "Encoding", "Certificate", "Validation",
    )
    sources = [BASE / "Checker.lean"] + [
        BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in fragments
    ] + [COST["HERE"] / "RunCost.lean", HERE / "ReplayCost.lean"]
    if len(sources) != 18 or len(set(sources)) != 18:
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
