"""Replay the height proof and check the complete ordered Lean transcript."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
SPACING = runpy.run_path(str(BASE / "rational-spacing/replay.py"))
GAP = SPACING["GAP"]
LEAN = SPACING["LEAN"]
HEIGHT = (
    "height_magnitudeGap", "height_ratio", "local_height_safe", "local_height_iff",
    "local_levelOptimum_height", "height_three",
)
SMALL_HEIGHT = (
    "HeightBound.mono", "local_height_one_safe", "local_height_one_iff",
    "height_two_magnitude", "height_two_magnitudeGap", "local_height_two_safe",
    "local_height_two_iff", "local_levelOptimum_height_one", "local_levelOptimum_height_two",
    "paper_min_height_iff",
)
FULL_HEIGHT_THREE = (
    "Paper.localFlux [-3, -2, -3/2, -1, -2/3, -1/2, -1/3, 0, 1/3, 1/2, 2/3, 1, 3/2, 2, 3]",
    "some (2 / 5)",
)
FULL_HEIGHT_TWO = "[-2, -1, -1/2, 0, 1/2, 1, 2]"
SEARCH = (
    ("[-1/2, 1/2, 2/3]", "some true"),
    (FULL_HEIGHT_TWO, "none"),
)


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    inherited = GAP["OPTIMUM"] + GAP["STRICT"] + GAP["THREE"] + GAP["GAP"] + SPACING["SPACING"]
    requested = GAP["COMPLETE"] + tuple(f"NumSpec.Edge.{name}" for name in inherited + HEIGHT)
    requested += tuple(f"NumSpec.Edge.{name}" for name in SMALL_HEIGHT)
    reports = GAP["CHECKER"] + requested
    examples = GAP["EXAMPLES"] + SPACING["GRIDS"] + (
        FULL_HEIGHT_THREE, (f"Paper.localFlux {FULL_HEIGHT_TWO}", "some (1 / 2)"),
    )
    if (len(reports) - len(HEIGHT) - len(SMALL_HEIGHT) != 64
            or len(reports) - len(SMALL_HEIGHT) != 70
            or len(reports) != 80 or len(set(reports)) != 80
            or len(examples) != 8 or len(dict(examples)) != 8
            or len(SEARCH) != 2 or len(dict(SEARCH)) != 2):
        sys.exit("Unexpected replay inventory.")

    sources = [BASE / "Checker.lean"] + [
        BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in GAP["FRAGMENTS"]
    ] + [BASE / "rational-spacing/Spacing.lean", HERE / "Height.lean"]
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in sources),
        *(f"#print axioms {name}" for name in requested),
        "open NumSpec NumSpec.Edge",
        *(f"#eval (levelOptimum {args}).map Prod.fst" for args, _ in examples),
        *(f"#eval (searchQuadratic Paper.spec {xs}).map (check Paper.spec)" for xs, _ in SEARCH),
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
    expected += "".join(f"{result}\n" for _, result in examples + SEARCH)
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
