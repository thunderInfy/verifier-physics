"""Replay the Burgers flux proof and check every axiom report and evaluation."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
OPTIMUM = runpy.run_path(str(BASE / "rational-optimum/replay.py"))
LEAN = OPTIMUM["LEAN"]
STANDARD = "depends on axioms: [propext, Classical.choice, Quot.sound]"
ATTAINMENT = (
    "F", "P", "G", "eval_F", "consistent", "homogeneous", "G_mono", "G_increment",
    "monotoneUnderCFL_iff", "holdsOn_iff", "levelOptimum_eq_one",
)
EXAMPLES = OPTIMUM["EXAMPLES"] + (("Attainment.F [0, 1/2, 1, -1]", "some 1"),)


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    levels = OPTIMUM["LEVELS"]
    cutoff = OPTIMUM["CUTOFF"]
    minimum = OPTIMUM["MINIMUM"]
    checker = levels["CHECKER"]
    shared = levels["INHERITED"]
    bounds = tuple((name, STANDARD) for name in cutoff["CUTOFF"])
    inherited = shared + levels["LEVELS"] + bounds + minimum["MINIMUM"] + OPTIMUM["OPTIMUM"]
    exceptions = {
        "NumSpec.Edge.bestPairs": "does not depend on any axioms",
        "NumSpec.Edge.bestPairs_length": "does not depend on any axioms",
        "NumSpec.Edge.bestPairs_mem": "depends on axioms: [propext]",
        "NumSpec.Edge.blockMin": "does not depend on any axioms",
    }
    added = tuple((f"NumSpec.Edge.Attainment.{name}", STANDARD) for name in ATTAINMENT)
    requested = inherited + added
    reports = checker + requested
    if (len(checker + shared) != 35 or len(checker + inherited) != 47
            or len(reports) != 58 or len(dict(reports)) != 58 or len(EXAMPLES) != 5
            or tuple(name for name, _ in checker) != cutoff["CHECKER"]
            or cutoff["CHECKER"] != minimum["CHECKER"]
            or cutoff["REPORTS"] != shared + bounds
            or minimum["REPORTS"] != shared + minimum["MINIMUM"]
            or any(report != exceptions.get(name, STANDARD) for name, report in reports)):
        sys.exit("Unexpected replay inventory.")

    sources = [BASE / "Checker.lean"] + [
        BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in OPTIMUM["FRAGMENTS"]
    ]
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in sources),
        (HERE / "Attainment.lean").read_text(encoding="utf-8"),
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
