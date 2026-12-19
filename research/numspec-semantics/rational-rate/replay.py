"""Replay the scaled prefix limit and compare the complete ordered Lean transcript."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

BASE = Path(__file__).resolve().parent.parent
PREFIX = runpy.run_path(str(BASE / "rational-prefix/replay.py"))
SQUEEZE = runpy.run_path(str(BASE / "rational-squeeze/replay.py"))
LEAN = PREFIX["LEAN"]
STANDARD = PREFIX["STANDARD"]
SMALLER = PREFIX["SMALLER"]
RATE = (
    "NumSpec.Edge.local_levelOptimum_scaled",
    "NumSpec.Edge.local_levelOptimum_scaled_epsilon",
    "NumSpec.Edge.local_levelOptimum_scaled_limit",
    "NumSpec.Edge.local_levelOptimum_scaled_tendsto",
    "NumSpec.Edge.searchQuadratic_local_scaled_budget",
)


def report_names():
    inherited = PREFIX["report_names"]()
    squeeze = SQUEEZE["THEOREMS"]
    reports = inherited + squeeze + RATE
    if (len(inherited) != 104 or len(squeeze) != 2 or SQUEEZE["STANDARD"] != STANDARD
            or len(reports) != 111 or len(set(reports)) != 111):
        sys.exit("Unexpected axiom inventory.")
    return reports


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    reports = report_names()
    checks = PREFIX["evaluations"]()
    modulus = PREFIX["MODULUS"]
    common = modulus["LIMIT"]["REFINE"]["OPT"]["FRAGMENTS"]
    gap = common + ("Strict", "Three", "Gap")
    if modulus["GAP"]["FRAGMENTS"] != gap or PREFIX["RECTANGLE"]["GAP"]["FRAGMENTS"] != gap:
        sys.exit("Unexpected shared fragments.")
    fragments = common + (
        "Refine", "Real", "Limit", "Strict", "Three", "Gap", "Modulus",
        "Spacing", "Rectangle", "Encoding", "Window", "Prefix", "Squeeze", "Rate",
    )
    if len(fragments) != len(set(fragments)):
        sys.exit("Duplicate fragment.")
    sources = [BASE / "Checker.lean"] + [
        BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in fragments
    ]
    # Checker prints the first three reports.
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in sources),
        *(f"#print axioms {name}" for name in reports[3:]),
        "open NumSpec NumSpec.Edge",
        *(f"#eval {expr}" for expr, _ in checks),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    expected = "".join(f"'{name}' {SMALLER.get(name, STANDARD)}\n" for name in reports)
    expected += "".join(f"{result}\n" for _, result in checks)
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
