"""Replay both minima and check the exact ordered comparison transcript."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
INVERSE = runpy.run_path(str(BASE / "rational-inverse-rate/replay.py"))
LIMIT = runpy.run_path(str(BASE / "rational-height-limit/replay.py"))
MINIMUM = LIMIT["MINIMUM"]
LEAN = INVERSE["LEAN"]
COMPARISON = (
    "NumSpec.Edge.localLeast_scaled_tendsto",
    "NumSpec.Edge.localLeast_div_height_sq_tendsto",
    "NumSpec.Edge.localLeast_div_height_sq_eventually",
)


def sources():
    # InverseRate already includes the HeightLimit inputs through Height.
    shared = (BASE / "Checker.lean",) + tuple(
        BASE / f"rational-{name.lower()}" / f"{name}.lean"
        for name in LIMIT["GAP"]["FRAGMENTS"] + ("Spacing", "Height")
    )
    paths = tuple(INVERSE["sources"]()) + (
        MINIMUM["HERE"] / "Minimal.lean", LIMIT["HERE"] / "HeightLimit.lean",
        HERE / "Comparison.lean",
    )
    if (LEAN != LIMIT["LEAN"] or len(paths) != len(set(paths))
            or tuple(path for path in paths if path in shared) != shared):
        sys.exit("Unexpected shared fragments.")
    return paths


def report_names():
    inverse = INVERSE["report_names"]()
    minimal = tuple(f"NumSpec.Edge.{name}" for name in MINIMUM["MINIMAL"])
    reports = inverse + minimal + LIMIT["LIMIT"]
    if (len(inverse) != 138 or inverse[:3] != LIMIT["GAP"]["CHECKER"]
            or len(minimal) != 5 or len(LIMIT["LIMIT"]) != 2
            or len(COMPARISON) != 3 or len(set(reports + COMPARISON)) != 148):
        sys.exit("Unexpected axiom inventory.")
    return reports


def evaluations():
    inverse = INVERSE["evaluations"]()
    cases = MINIMUM["CASES"]
    checks = inverse + (
        *((f"localMinHeight ({c})", result) for c, result, _ in cases),
        *((f"(localHeightWitness ({c})).map (check ⟨Paper.localFlux, {c}⟩)", result)
          for c, _, result in cases),
    )
    if len(inverse) != 24 or len(cases) != 7 or len(dict(checks)) != 38:
        sys.exit("Unexpected evaluation inventory.")
    return checks


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    reports = report_names()
    checks = evaluations()
    # Checker prints the first three reports.
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        "import Mathlib.Topology.Instances.Rat",
        *(path.read_text(encoding="utf-8") for path in sources()),
        *(f"#print axioms {name}" for name in reports[3:]),
        "open NumSpec NumSpec.Edge",
        *(f"#eval {expr}" for expr, _ in checks),
        *(f"#print axioms {name}" for name in COMPARISON),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    report = INVERSE["report"]
    expected = "".join(report(name) for name in reports)
    expected += "".join(f"{result}\n" for _, result in checks)
    expected += "".join(report(name) for name in COMPARISON)
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
