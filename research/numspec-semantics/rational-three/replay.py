"""Replay the finite-level module with the sharp local flux cutoffs."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

BASE = Path(__file__).resolve().parent.parent
PARENT = runpy.run_path(str(BASE / "rational-levels/replay.py"))
LEAN = PARENT["LEAN"]
STANDARD = "depends on axioms: [propext, Classical.choice, Quot.sound]"
THREE = (
    "NumSpec.Edge.local_two_iff",
    "NumSpec.Edge.local_three_iff",
    "NumSpec.Edge.searchQuadratic_local_three_iff",
    "NumSpec.Edge.searchQuadratic_local_example_iff",
)


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    inherited = PARENT["INHERITED"] + PARENT["LEVELS"]
    requested = inherited + tuple((name, STANDARD) for name in THREE)
    reports = PARENT["CHECKER"] + requested
    exceptions = {
        "NumSpec.Edge.bestPairs": "does not depend on any axioms",
        "NumSpec.Edge.bestPairs_length": "does not depend on any axioms",
        "NumSpec.Edge.bestPairs_mem": "depends on axioms: [propext]",
    }
    if (len(PARENT["CHECKER"] + inherited) != 37 or len(reports) != 41
            or len(dict(reports)) != 41
            or any(report != exceptions.get(name, STANDARD) for name, report in reports)):
        sys.exit("Unexpected axiom inventory.")

    sources = [BASE / "Checker.lean"] + [
        BASE / f"rational-{name.lower()}" / f"{name}.lean"
        for name in PARENT["FRAGMENTS"] + ("Three",)
    ]
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in sources),
        *(f"#print axioms {name}" for name, _ in requested),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    expected = "".join(f"'{name}' {report}\n" for name, report in reports)
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
