"""Check mixed adaptive queries and the complete inherited Lean output."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
BURGERS = runpy.run_path(str(BASE / "rational-burgers-history/replay.py"))
LEAN = BURGERS["LEAN"]
STANDARD = "depends on axioms: [propext, Classical.choice, Quot.sound]"
FREE = "does not depend on any axioms"
PROTOCOL = tuple((f"NumSpec.Adaptive.RunFrom.{name}", FREE) for name in ("replay", "unique"))
MIXED = (
    "bad", "F_spec", "bad_spec", "uniform_error", "Query", "Answer", "answer",
    "replay_tail", "Yes", "acceptance_le_tail", "acceptance_le", "no_tail_gap", "no_gap",
    "nearby_counterexample",
)


def inventory():
    fragments, inherited, examples = BURGERS["inventory"]()
    mixed = tuple(
        (f"NumSpec.Edge.Attainment.Mixed.{name}", STANDARD)
        for name in MIXED
    )
    # Checker and Protocol emit their own reports before the requested prints.
    reports = inherited[:3] + PROTOCOL + inherited[3:] + mixed
    if (len(inherited) != 97 or len(examples) != 16 or BURGERS["STANDARD"] != STANDARD
            or len(reports) != 113 or len(dict(reports)) != len(reports)):
        sys.exit("Unexpected replay inventory.")
    return fragments, reports, examples


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    fragments, reports, examples = inventory()
    sources = [
        BASE / "Checker.lean",
        *(BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in fragments),
        BASE / "rational-burgers-history/BurgersHistory.lean",
        BASE / "adaptive/Protocol.lean",
        HERE / "Mixed.lean",
    ]
    module = "\n".join([
        "import Mathlib.MeasureTheory.Measure.MeasureSpace",
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in sources),
        *(f"#print axioms {name}" for name, _ in reports[5:]),
        "open NumSpec NumSpec.Edge",
        *(f"#eval (levelOptimum {args}).map Prod.fst" for args, _ in examples),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    expected = "".join(f"'{name}' {report}\n" for name, report in reports)
    expected += "".join(f"{result}\n" for _, result in examples)
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
