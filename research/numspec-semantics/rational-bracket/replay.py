"""Check the complete offline transcript for the square prefix bounds."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
INVERSE = runpy.run_path(str(HERE.parent / "rational-inverse-rate/replay.py"))
LEAN = INVERSE["LEAN"]
BRACKET = (
    "NumSpec.Edge.localBracketIndex",
    "NumSpec.Edge.le_localBracketIndex_iff",
    "NumSpec.Edge.searchQuadratic_local_bracket_lower",
    "NumSpec.Edge.searchQuadratic_local_bracket_upper",
    "NumSpec.Edge.localLeast_bracket",
    "NumSpec.Edge.localBracket_width",
)
SMALLER = {"NumSpec.Edge.localBracket_width": "depends on axioms: [propext]"}
CASES = (
    ("2", "0"),
    ("1", "1"),
    ("1/2", "1"),
    ("3/8 - 1/1000", "2"),
    ("3/8", "2"),
    ("3/8 + 1/1000", "1"),
    ("15/43", "3"),
    ("1/3 + 1/10^18", "333333333"),
)


def sources():
    paths = tuple(INVERSE["sources"]()) + (HERE / "Bracket.lean",)
    if len(paths) != len(set(paths)) or paths[-2] != INVERSE["HERE"] / "InverseRate.lean":
        sys.exit("Unexpected source fragments.")
    return paths


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    reports = INVERSE["report_names"]()
    inherited = INVERSE["evaluations"]()
    checks = inherited + tuple((f"localBracketIndex ({c})", result) for c, result in CASES)
    if len(reports) != 138 or len(BRACKET) != 6 or len(set(reports + BRACKET)) != 144:
        sys.exit("Unexpected axiom inventory.")
    if len(inherited) != 24 or len(CASES) != 8 or len(dict(checks)) != 32:
        sys.exit("Unexpected evaluation inventory.")

    # Checker prints the first three reports.
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in sources()),
        *(f"#print axioms {name}" for name in reports[3:]),
        "open NumSpec NumSpec.Edge",
        *(f"#eval {expr}" for expr, _ in checks),
        *(f"#print axioms {name}" for name in BRACKET),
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
    expected += "".join(
        f"'{name}' {SMALLER.get(name, INVERSE['STANDARD'])}\n" for name in BRACKET
    )
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
