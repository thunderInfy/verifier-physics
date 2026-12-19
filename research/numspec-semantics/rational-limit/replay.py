"""Replay the real CFL limit with the exact inherited reports and evaluations."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
REFINE = runpy.run_path(str(BASE / "rational-refine/replay.py"))
REAL = runpy.run_path(str(BASE / "rational-real/replay.py"))
LEAN = REFINE["LEAN"]
STANDARD = "depends on axioms: [propext, Classical.choice, Quot.sound]"
SMALLER = {
    "NumSpec.Edge.bestPairs": "does not depend on any axioms",
    "NumSpec.Edge.bestPairs_length": "does not depend on any axioms",
    "NumSpec.Edge.bestPairs_mem": "depends on axioms: [propext]",
    "NumSpec.Edge.blockMin": "does not depend on any axioms",
}
LIMIT = (
    "NumSpec.Edge.finiteRadii",
    "NumSpec.Edge.real_lower_bounds_iff",
    "NumSpec.Edge.finiteRadii_empty_iff",
    "NumSpec.Edge.real_radius_nonneg",
    "NumSpec.Edge.real_radius_iff",
    "NumSpec.Edge.finiteRadii_converge",
    "NumSpec.Edge.finiteRadii_stabilize_iff",
)
EXAMPLES = (
    ("Paper.localFlux [-2/5, 2/5]", "some 1"),
    ("Paper.localFlux [-2/5, 2/5, 1/2]", "some (5 / 13)"),
    ("(.scale (-1) .L) [0, 1]", "some 0"),
    ("(.lit 0) [0, 1]", "none"),
    ("Paper.localFlux []", "none"),
    ("(.square .L) [-1, 1]", "none"),
    ("(.square .L) [-1, 1, 2]", "some (2 / 3)"),
    ("Paper.localFlux [-1, 1]", "some 1"),
    ("Paper.localFlux [-1, 1, 2]", "some (1 / 2)"),
)


def report_names():
    levels = REFINE["LEVELS"]
    cutoff = REFINE["CUTOFF"]
    minimum = REFINE["MINIMUM"]
    shared = levels["INHERITED"]
    cutoffs = tuple((name, STANDARD) for name in cutoff["CUTOFF"])
    inherited = (levels["CHECKER"] + shared + levels["LEVELS"] + cutoffs
                 + minimum["MINIMUM"] + REFINE["OPT"]["OPTIMUM"] + REFINE["REFINE"])
    names = tuple(name for name, _ in inherited)
    reports = names + REAL["RESULTS"] + LIMIT
    if (len(levels["CHECKER"]) != 3 or len(names) != 51 or len(reports) != 61
            or len(set(reports)) != len(reports) or not SMALLER.keys() <= set(names)
            or names[:5] != REAL["CHECKER"] + REAL["COMPLETE"]
            or names[:3] != cutoff["CHECKER"] or names[:3] != minimum["CHECKER"]
            or cutoff["REPORTS"] != shared + cutoffs
            or minimum["REPORTS"] != shared + minimum["MINIMUM"]
            or any(report != SMALLER.get(name, STANDARD) for name, report in inherited)):
        sys.exit("Unexpected axiom inventory.")
    if REFINE["EXAMPLES"] != EXAMPLES:
        sys.exit("Unexpected inherited evaluations.")
    return reports


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    reports = report_names()
    fragments = REFINE["OPT"]["FRAGMENTS"] + ("Refine", "Real", "Limit")
    sources = [BASE / "Checker.lean"] + [
        BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in fragments
    ]
    # Checker already prints the first three reports.
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in sources),
        *(f"#print axioms {name}" for name in reports[3:]),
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
    expected = "".join(f"'{name}' {SMALLER.get(name, STANDARD)}\n" for name in reports)
    expected += "".join(f"{result}\n" for _, result in EXAMPLES)
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
