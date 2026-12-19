"""Replay the first successful prefix limit and check the entire ordered transcript."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
LEAST = runpy.run_path(str(BASE / "rational-least/replay.py"))
RATE = runpy.run_path(str(BASE / "rational-rate/replay.py"))
PREFIX = RATE["PREFIX"]
LEAN = LEAST["LEAN"]
STANDARD = LEAST["STANDARD"]
SMALLER = {**LEAST["SMALLER"], **RATE["SMALLER"]}
PRIVATE = LEAST["PRIVATE"]
INVERSE_RATE = (
    "NumSpec.Edge.localLeast_scaled_epsilon",
    "NumSpec.Edge.localLeast_scaled_limit",
)


def report_names():
    least = LEAST["report_names"]()
    rate = RATE["report_names"]()
    inherited = least + tuple(name for name in rate if name not in least)
    reports = inherited + INVERSE_RATE
    if (len(least) != 110 or len(rate) != 111 or len(inherited) != 136
            or len(reports) != 138 or len(set(reports)) != 138
            or RATE["STANDARD"] != STANDARD or len(SMALLER) != 7
            or not SMALLER.keys() <= set(inherited)
            or any(LEAST["SMALLER"].get(name, STANDARD) != RATE["SMALLER"].get(name, STANDARD)
                   for name in set(least).intersection(rate))):
        sys.exit("Unexpected axiom inventory.")
    return reports


def evaluations():
    least = LEAST["evaluations"]()
    rate = PREFIX["evaluations"]()
    # Preserve the first occurrence of each expression and reject conflicting results.
    cases = dict(least + rate)
    if (len(least) != 21 or len(rate) != 16 or len(cases) != 24
            or any(cases[expr] != result for expr, result in least + rate)):
        sys.exit("Unexpected evaluation inventory.")
    return tuple(cases.items())


def sources():
    common = LEAST["MODULUS"]["LIMIT"]["REFINE"]["OPT"]["FRAGMENTS"]
    gap = common + ("Strict", "Three", "Gap")
    if (RATE["LEAN"] != LEAN or PREFIX["MODULUS"]["LIMIT"]["REFINE"]["OPT"]["FRAGMENTS"] != common
            or LEAST["FIRST"]["GAP"]["FRAGMENTS"] != gap
            or PREFIX["MODULUS"]["GAP"]["FRAGMENTS"] != gap
            or PREFIX["RECTANGLE"]["GAP"]["FRAGMENTS"] != gap):
        sys.exit("Unexpected shared fragments.")
    fragments = common + (
        "Refine", "Real", "Limit", "Strict", "Three", "Gap", "Modulus",
        "Spacing", "Height", "First", "Least",
        "Rectangle", "Encoding", "Window", "Prefix", "Squeeze", "Rate",
    )
    if len(fragments) != len(set(fragments)):
        sys.exit("Duplicate fragment.")
    yield BASE / "Checker.lean"
    for name in fragments:
        yield BASE / f"rational-{name.lower()}" / f"{name}.lean"
    yield HERE / "InverseRate.lean"


def report(name):
    prefix = "_private._stdin.0." if name in PRIVATE else ""
    return f"'{prefix}{name}' {SMALLER.get(name, STANDARD)}\n"


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    inherited = report_names()[:-len(INVERSE_RATE)]
    cases = evaluations()
    # Checker prints the first three reports.
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in sources()),
        *(f"#print axioms {name}" for name in inherited[3:]),
        "open NumSpec NumSpec.Edge",
        *(f"#eval {expr}" for expr, _ in cases),
        *(f"#print axioms {name}" for name in INVERSE_RATE),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    expected = "".join(report(name) for name in inherited)
    expected += "".join(f"{result}\n" for _, result in cases)
    expected += "".join(report(name) for name in INVERSE_RATE)
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
