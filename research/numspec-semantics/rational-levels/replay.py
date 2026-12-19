"""Check the quadratic replay and the finite physical level theorems together."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
QUADRATIC = runpy.run_path(str(BASE / "rational-quadratic/replay.py"))
LEAN = QUADRATIC["LEAN"]
STANDARD = "depends on axioms: [propext, Classical.choice, Quot.sound]"
CHECKER = tuple((name, STANDARD) for name in QUADRATIC["CHECKER"])
INHERITED = QUADRATIC["REPORTS"]
LEVELS = (
    ("NumSpec.Edge.searchQuadratic_none_iff", STANDARD),
    ("NumSpec.Edge.paper_holdsOn_and_refuted", STANDARD),
)
FRAGMENTS = (
    "Complete", "Edge", "Search", "Pairs", "Scores", "Shortlist", "Adjacent", "Quadratic", "Levels",
)


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    # Checker prints its own three reports. Keep the parent inventory in order.
    requested = INHERITED + LEVELS
    reports = CHECKER + requested
    exceptions = {
        "NumSpec.Edge.bestPairs": "does not depend on any axioms",
        "NumSpec.Edge.bestPairs_length": "does not depend on any axioms",
        "NumSpec.Edge.bestPairs_mem": "depends on axioms: [propext]",
    }
    if (len(CHECKER + INHERITED) != 35 or len(dict(reports)) != 37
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
