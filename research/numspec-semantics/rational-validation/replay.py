"""Replay run compression and first-prefix validation in one Lean module."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

BASE = Path(__file__).resolve().parent.parent
RUNS = runpy.run_path(str(BASE / "rational-runs/replay.py"))
CERT = runpy.run_path(str(BASE / "rational-certificate/replay.py"))
COUNTED = RUNS["COUNTED"]
MISS = RUNS["MISS"]
QUADRATIC = RUNS["QUADRATIC"]
LEAN = RUNS["LEAN"]
STANDARD = RUNS["STANDARD"]
VALIDATION = (
    "checkFirstRuns", "checkFirstRuns_fst", "accepted_pred", "checkFirstRuns_exact",
    "scheduleRuns", "scheduleRuns_le", "searchRuns_pos", "checkFirstRuns_le",
)
PRIVATE = RUNS["PRIVATE"].union({"accepted_pred", "searchRuns_pos"})


def reports():
    checker = tuple((name, STANDARD) for name in QUADRATIC["CHECKER"])
    shared = checker + QUADRATIC["REPORTS"]
    counted = COUNTED["COUNTED"] + MISS["HELPERS"] + ("searchCounted_miss",)
    runs = shared + tuple((f"NumSpec.Edge.{name}", STANDARD) for name in counted)
    runs += tuple((f"NumSpec.Edge.{name}", report) for name, report in RUNS["RUNS"])
    cert = CERT["report_names"]()
    if (len(checker) != 3 or len(shared) != 35 or len(counted) != 14 or len(runs) != 63
            or tuple(name for name, _ in shared) != cert[:35]
            or any(report != CERT["EXCEPTIONS"].get(name, STANDARD) for name, report in shared)):
        sys.exit("Unexpected inherited axiom inventory.")
    inventory = runs + tuple((name, STANDARD) for name in cert[35:])
    inventory += tuple((f"NumSpec.Edge.{name}", STANDARD) for name in VALIDATION)
    if len(inventory) != 83 or len(dict(inventory)) != 83:
        sys.exit("Unexpected axiom inventory.")
    return inventory


def evaluations():
    misses = tuple(
        (
            f"let xs : List ℚ := {xs}\n"
            "      ((searchQuadratic Paper.spec xs).isNone, xs.toFinset.card, "
            "(searchCounted Paper.spec xs).2)",
            f"(true, {distinct}, {calls})",
        )
        for xs, distinct, calls in MISS["MISSES"]
    )
    runs = COUNTED["EVALS"] + misses + RUNS["EVALS"]
    # The inherited scheduleChecks evaluation already checks the original cost of 487.
    examples = (
        (
            "(searchRuns Paper.spec (levels 12)).1.map fun w =>\n"
            "        let alt := { w with lam := 9/10 }\n"
            "        (checkFirstRuns Paper.spec 12 w, checkFirstRuns Paper.spec 11 w, "
            "checkFirstRuns Paper.spec 12 { w with lam := 0 }, "
            "Encodable.encode alt.lam, checkFirstRuns Paper.spec 12 alt)",
            "some ((true, 91), (false, 1), (false, 1), 352, true, 91)",
        ),
        ("scheduleRuns Paper.spec [20, 12, 8, 10, 11]", "260"),
        ("checkFirstRuns Paper.spec 24 ⟨1/2, (2/3, -1, 2/3), (2/3, -2/3, 2/3)⟩",
         "(false, 50)"),
    )
    evals = runs + CERT["EXAMPLES"] + examples
    if (len(COUNTED["EVALS"] + misses) != 11 or len(runs) != 17 or len(CERT["EXAMPLES"]) != 2
            or len(evals) != 22 or len(dict(evals)) != 22):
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
    fragments = COUNTED["FRAGMENTS"] + ("Miss", "Runs", "Levels", "Encoding", "Certificate", "Validation")
    if len(fragments) != 15 or len(set(fragments)) != 15:
        sys.exit("Unexpected source inventory.")
    sources = [BASE / "Checker.lean"] + [
        BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in fragments
    ]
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
