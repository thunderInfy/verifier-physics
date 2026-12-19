"""Replay the finite CFL refinement proofs and require exact Lean output."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
OPT = runpy.run_path(str(BASE / "rational-optimum/replay.py"))
LEAN = OPT["LEAN"]
LEVELS, CUTOFF, MINIMUM = OPT["LEVELS"], OPT["CUTOFF"], OPT["MINIMUM"]
STANDARD = "depends on axioms: [propext, Classical.choice, Quot.sound]"
REFINE = (
    ("NumSpec.Edge.levels_subset", STANDARD),
    ("NumSpec.Edge.levelOptimum_refine", STANDARD),
    ("NumSpec.Edge.levelOptimum_table", STANDARD),
    ("NumSpec.Edge.levelOptimum_eventually_lt", STANDARD),
)
EXAMPLES = OPT["EXAMPLES"] + (
    ("Paper.localFlux []", "none"),
    ("(.square .L) [-1, 1]", "none"),
    ("(.square .L) [-1, 1, 2]", "some (2 / 3)"),
    ("Paper.localFlux [-1, 1]", "some 1"),
    ("Paper.localFlux [-1, 1, 2]", "some (1 / 2)"),
)


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    # Checker prints three reports itself. Request the shared prefix only once.
    checker = LEVELS["CHECKER"]
    shared = LEVELS["INHERITED"]
    cutoff = tuple((name, STANDARD) for name in CUTOFF["CUTOFF"])
    minimum = MINIMUM["MINIMUM"]
    inherited = shared + LEVELS["LEVELS"] + cutoff + minimum + OPT["OPTIMUM"]
    requested = inherited + REFINE
    reports = checker + requested
    exceptions = {
        "NumSpec.Edge.bestPairs": "does not depend on any axioms",
        "NumSpec.Edge.bestPairs_length": "does not depend on any axioms",
        "NumSpec.Edge.bestPairs_mem": "depends on axioms: [propext]",
        "NumSpec.Edge.blockMin": "does not depend on any axioms",
    }
    if OPT["EXAMPLES"] != (
        ("Paper.localFlux [-2/5, 2/5]", "some 1"),
        ("Paper.localFlux [-2/5, 2/5, 1/2]", "some (5 / 13)"),
        ("(.scale (-1) .L) [0, 1]", "some 0"),
        ("(.lit 0) [0, 1]", "none"),
    ):
        sys.exit("Unexpected inherited evaluations.")
    if (len(checker + shared) != 35 or len(checker + inherited) != 47
            or len(reports) != 51 or len(dict(reports)) != 51
            or tuple(name for name, _ in checker) != CUTOFF["CHECKER"]
            or CUTOFF["CHECKER"] != MINIMUM["CHECKER"]
            or CUTOFF["REPORTS"] != shared + cutoff or MINIMUM["REPORTS"] != shared + minimum
            or any(report != exceptions.get(name, STANDARD) for name, report in reports)):
        sys.exit("Unexpected axiom inventory.")

    sources = [BASE / "Checker.lean"] + [
        BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in OPT["FRAGMENTS"]
    ] + [HERE / "Refine.lean"]
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in sources),
        *(f"#print axioms {name}" for name, _ in requested),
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
    expected = "".join(f"'{name}' {report}\n" for name, report in reports)
    expected += "".join(f"{result}\n" for _, result in EXAMPLES)
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
