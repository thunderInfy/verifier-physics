"""Replay the height and prefix proofs and require an exact Lean transcript."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
HEIGHT = runpy.run_path(str(BASE / "rational-height/replay.py"))
SPACING = HEIGHT["SPACING"]
GAP = HEIGHT["GAP"]
LEAN = HEIGHT["LEAN"]
REFINE = runpy.run_path(str(BASE / "rational-refine/replay.py"))["REFINE"]
FIRST = ("paper_first_prefix_iff", "paper_height_and_prefix_iff")
PREFIXES = (("(levels 11)", "none"), ("(levels 12)", "some true"))


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    inherited = (GAP["OPTIMUM"] + GAP["STRICT"] + GAP["THREE"] + GAP["GAP"]
                 + SPACING["SPACING"] + HEIGHT["HEIGHT"] + HEIGHT["SMALL_HEIGHT"])
    height = GAP["COMPLETE"] + tuple(f"NumSpec.Edge.{name}" for name in inherited)
    requested = height + tuple(name for name, _ in REFINE) + tuple(
        f"NumSpec.Edge.{name}" for name in FIRST
    )
    reports = GAP["CHECKER"] + requested
    examples = GAP["EXAMPLES"] + SPACING["GRIDS"] + (
        HEIGHT["FULL_HEIGHT_THREE"], (f"Paper.localFlux {HEIGHT['FULL_HEIGHT_TWO']}", "some (1 / 2)"),
    )
    searches = HEIGHT["SEARCH"] + PREFIXES
    if (len(GAP["CHECKER"] + height) != 80 or len(REFINE) != 4
            or any(report != GAP["STANDARD"] for _, report in REFINE)
            or len(reports) != 86 or len(set(reports)) != 86
            or len(examples) != 8 or len(dict(examples)) != 8
            or len(searches) != 4 or len(dict(searches)) != 4):
        sys.exit("Unexpected replay inventory.")

    fragments = GAP["FRAGMENTS"] + ("Spacing", "Height", "Refine", "First")
    sources = [BASE / "Checker.lean"] + [
        BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in fragments
    ]
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in sources),
        *(f"#print axioms {name}" for name in requested),
        "open NumSpec NumSpec.Edge",
        *(f"#eval (levelOptimum {args}).map Prod.fst" for args, _ in examples),
        *(f"#eval (searchQuadratic Paper.spec {xs}).map (check Paper.spec)" for xs, _ in searches),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    expected = "".join(
        f"'{name}' {GAP['EXCEPTIONS'].get(name, GAP['STANDARD'])}\n" for name in reports
    )
    expected += "".join(f"{result}\n" for _, result in examples + searches)
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
