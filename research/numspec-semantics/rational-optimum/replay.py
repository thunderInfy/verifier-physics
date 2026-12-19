"""Replay the sharp finite-level CFL bound and check the exact Lean output."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
LEVELS = runpy.run_path(str(BASE / "rational-levels/replay.py"))
CUTOFF = runpy.run_path(str(BASE / "rational-cutoff/replay.py"))
MINIMUM = runpy.run_path(str(BASE / "rational-minimum/replay.py"))
LEAN = LEVELS["LEAN"]
FRAGMENTS = LEVELS["FRAGMENTS"] + ("Cutoff", "Minimum", "Optimum")
STANDARD = "depends on axioms: [propext, Classical.choice, Quot.sound]"
OPTIMUM = (
    ("NumSpec.Edge.levelOptimum", STANDARD),
    ("NumSpec.Edge.levelOptimum_none_iff", STANDARD),
    ("NumSpec.Edge.levelOptimum_spec", STANDARD),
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

    # Checker prints its three reports. Request the rest of the shared prefix once.
    checker = LEVELS["CHECKER"]
    shared = LEVELS["INHERITED"]
    cutoff = tuple((name, STANDARD) for name in CUTOFF["CUTOFF"])
    minimum = MINIMUM["MINIMUM"]
    requested = shared + LEVELS["LEVELS"] + cutoff + minimum + OPTIMUM
    reports = checker + requested
    exceptions = {
        "NumSpec.Edge.bestPairs": "does not depend on any axioms",
        "NumSpec.Edge.bestPairs_length": "does not depend on any axioms",
        "NumSpec.Edge.bestPairs_mem": "depends on axioms: [propext]",
        "NumSpec.Edge.blockMin": "does not depend on any axioms",
    }
    if (len(checker + shared) != 35 or len(reports) != 47 or len(dict(reports)) != 47
            or tuple(name for name, _ in checker) != CUTOFF["CHECKER"]
            or CUTOFF["CHECKER"] != MINIMUM["CHECKER"]
            or CUTOFF["REPORTS"] != shared + cutoff or MINIMUM["REPORTS"] != shared + minimum
            or any(report != exceptions.get(name, STANDARD) for name, report in reports)):
        sys.exit("Unexpected axiom inventory.")

    sources = [BASE / "Checker.lean"] + [
        BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in FRAGMENTS
    ]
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
