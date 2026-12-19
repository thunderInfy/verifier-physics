"""Replay the least state height transcript and check both scaling theorems."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
MINIMUM = runpy.run_path(str(BASE / "rational-minimal/replay.py"))
HEIGHT = MINIMUM["HEIGHT"]
SPACING = MINIMUM["SPACING"]
GAP = MINIMUM["GAP"]
LEAN = MINIMUM["LEAN"]
LIMIT = ("NumSpec.Edge.localMinHeight_scaled", "NumSpec.Edge.localMinHeight_scaled_tendsto")


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    inherited = GAP["OPTIMUM"] + GAP["STRICT"] + GAP["THREE"] + GAP["GAP"] + SPACING["SPACING"]
    names = inherited + HEIGHT["HEIGHT"] + HEIGHT["SMALL_HEIGHT"] + MINIMUM["MINIMAL"]
    requested = GAP["COMPLETE"] + tuple(f"NumSpec.Edge.{name}" for name in names)
    reports = GAP["CHECKER"] + requested
    examples = GAP["EXAMPLES"] + SPACING["GRIDS"] + (
        HEIGHT["FULL_HEIGHT_THREE"], (f"Paper.localFlux {HEIGHT['FULL_HEIGHT_TWO']}", "some (1 / 2)"),
    )
    search = HEIGHT["SEARCH"]
    cases = MINIMUM["CASES"]
    if (len(GAP["CHECKER"] + GAP["COMPLETE"] + inherited) != 64
            or len(HEIGHT["HEIGHT"]) != 6 or len(HEIGHT["SMALL_HEIGHT"]) != 10
            or len(MINIMUM["MINIMAL"]) != 5 or len(reports) != 85
            or len(examples) != 8 or len(dict(examples)) != 8
            or len(search) != 2 or len(dict(search)) != 2
            or len(cases) != 7 or len({c for c, _, _ in cases}) != 7
            or len(LIMIT) != 2 or len(set(reports + LIMIT)) != 87):
        sys.exit("Unexpected replay inventory.")

    sources = [BASE / "Checker.lean"] + [
        BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in GAP["FRAGMENTS"]
    ] + [BASE / "rational-spacing/Spacing.lean", BASE / "rational-height/Height.lean",
         BASE / "rational-minimal/Minimal.lean", HERE / "HeightLimit.lean"]
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        "import Mathlib.Topology.Instances.Rat",
        *(path.read_text(encoding="utf-8") for path in sources),
        *(f"#print axioms {name}" for name in requested),
        "open NumSpec NumSpec.Edge",
        *(f"#eval (levelOptimum {args}).map Prod.fst" for args, _ in examples),
        *(f"#eval (searchQuadratic Paper.spec {xs}).map (check Paper.spec)" for xs, _ in search),
        *(f"#eval localMinHeight ({c})" for c, _, _ in cases),
        *(f"#eval (localHeightWitness ({c})).map (check ⟨Paper.localFlux, {c}⟩)"
          for c, _, _ in cases),
        *(f"#print axioms {name}" for name in LIMIT),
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
    expected += "".join(f"{result}\n" for _, result in examples + search)
    expected += "".join(f"{minimum}\n" for _, minimum, _ in cases)
    expected += "".join(f"{checked}\n" for _, _, checked in cases)
    expected += "".join(f"'{name}' {GAP['STANDARD']}\n" for name in LIMIT)
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
