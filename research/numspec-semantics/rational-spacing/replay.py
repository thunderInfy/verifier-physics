"""Replay the spacing proof and compare the entire Lean transcript."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
GAP = runpy.run_path(str(BASE / "rational-gap/replay.py"))
LEAN = GAP["LEAN"]
SPACING = (
    "local_spacing_safe", "local_spacing_iff", "local_levelOptimum_spacing",
    "uniform_magnitudeGap", "local_uniform_iff", "local_levelOptimum_uniform",
    "uniform_cutoff_error",
)
GRIDS = (
    ("Paper.localFlux [-2, -1, 0, 1, 2]", "some (1 / 2)"),
    ("Paper.localFlux [-1, 0, 1]", "some 1"),
)


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    inherited = GAP["OPTIMUM"] + GAP["STRICT"] + GAP["THREE"] + GAP["GAP"]
    requested = GAP["COMPLETE"] + tuple(f"NumSpec.Edge.{name}" for name in inherited + SPACING)
    reports = GAP["CHECKER"] + requested
    examples = GAP["EXAMPLES"] + GRIDS
    if (len(reports) - len(SPACING) != 57 or len(reports) != 64 or len(set(reports)) != 64
            or len(examples) != 6 or len(dict(examples)) != 6):
        sys.exit("Unexpected replay inventory.")

    sources = [BASE / "Checker.lean"] + [
        BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in GAP["FRAGMENTS"]
    ] + [HERE / "Spacing.lean"]
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in sources),
        *(f"#print axioms {name}" for name in requested),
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
    expected = "".join(
        f"'{name}' {GAP['EXCEPTIONS'].get(name, GAP['STANDARD'])}\n" for name in reports
    )
    expected += "".join(f"{result}\n" for _, result in examples)
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
