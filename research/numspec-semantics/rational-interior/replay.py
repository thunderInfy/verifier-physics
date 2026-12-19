"""Replay the strict interior proof and check the complete ordered transcript."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BRACKET = runpy.run_path(str(HERE.parent / "rational-bracket/replay.py"))
INVERSE = BRACKET["INVERSE"]
LEAN = BRACKET["LEAN"]
INTERIOR = (
    "NumSpec.Edge.interior_square_subset",
    "NumSpec.Edge.interior_window_subset",
    "NumSpec.Edge.interior_prefix_cutoff",
    "NumSpec.Edge.localLeast_interior",
)


def sources():
    paths = BRACKET["sources"]() + (HERE / "Interior.lean",)
    if len(paths) != len(set(paths)) or paths[-2] != BRACKET["HERE"] / "Bracket.lean":
        sys.exit("Unexpected source fragments.")
    return paths


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    reports = INVERSE["report_names"]()
    bracket = BRACKET["BRACKET"]
    inherited = INVERSE["evaluations"]()
    cases = BRACKET["CASES"]
    checks = inherited + tuple((f"localBracketIndex ({c})", result) for c, result in cases)
    if (len(reports) != 138 or len(bracket) != 6 or len(INTERIOR) != 4
            or len(set(reports + bracket + INTERIOR)) != 148):
        sys.exit("Unexpected axiom inventory.")
    if len(inherited) != 24 or len(cases) != 8 or len(dict(checks)) != 32:
        sys.exit("Unexpected evaluation inventory.")

    # Checker prints the first three reports.
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in sources()),
        *(f"#print axioms {name}" for name in reports[3:]),
        "open NumSpec NumSpec.Edge",
        *(f"#eval {expr}" for expr, _ in checks),
        *(f"#print axioms {name}" for name in bracket + INTERIOR),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    expected = "".join(INVERSE["report"](name) for name in reports)
    expected += "".join(f"{result}\n" for _, result in checks)
    expected += "".join(
        f"'{name}' {BRACKET['SMALLER'].get(name, INVERSE['STANDARD'])}\n" for name in bracket
    )
    expected += "".join(
        f"'_private._stdin.0.{name}' {INVERSE['STANDARD']}\n" for name in INTERIOR[:-1]
    )
    expected += INVERSE["report"](INTERIOR[-1])
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
