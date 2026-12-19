"""Replay the prefix bisection proof and check the entire ordered Lean transcript."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

BASE = Path(__file__).resolve().parent.parent
LEAST = runpy.run_path(str(BASE / "rational-least/replay.py"))
LEAN = LEAST["LEAN"]
STANDARD = LEAST["STANDARD"]
BISECT = (
    "bisectPrefix", "bisectPrefix_spec", "localBisect", "localBisect_bound", "localBisect_fst",
)
PRIVATE = LEAST["PRIVATE"] + ("NumSpec.Edge.bisectPrefix", "NumSpec.Edge.bisectPrefix_spec")
SMALLER = {
    **LEAST["SMALLER"],
    "NumSpec.Edge.bisectPrefix": "does not depend on any axioms",
}
CASES = (
    ("localBisect (1/2)", "some (12, [1, 2, 4, 8, 16, 12, 10, 11])"),
    ("localBisect (1/3)", "none"),
    ("bisectPrefix (fun j => decide (7 ≤ j)) 9", "(7, [1, 2, 4, 8, 6, 7])"),
    ("bisectPrefix (fun j => decide (8 ≤ j)) 9", "(8, [1, 2, 4, 8, 6, 7])"),
    ("bisectPrefix (fun j => decide (9 ≤ j)) 9", "(9, [1, 2, 4, 8, 16, 12, 10, 9])"),
)


def report_names():
    inherited = LEAST["report_names"]()
    reports = inherited + tuple(f"NumSpec.Edge.{name}" for name in BISECT)
    if len(inherited) != 110 or len(reports) != 115 or len(set(reports)) != 115:
        sys.exit("Unexpected axiom inventory.")
    return reports


def evaluations():
    inherited = LEAST["evaluations"]()
    cases = inherited + CASES
    if len(inherited) != 21 or len(cases) != 26 or len(dict(cases)) != 26:
        sys.exit("Unexpected evaluation inventory.")
    return cases


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    reports = report_names()
    cases = evaluations()
    common = LEAST["MODULUS"]["LIMIT"]["REFINE"]["OPT"]["FRAGMENTS"]
    if LEAST["FIRST"]["GAP"]["FRAGMENTS"] != common + ("Strict", "Three", "Gap"):
        sys.exit("Unexpected shared fragments.")
    fragments = common + (
        "Refine", "Real", "Limit", "Strict", "Three", "Gap", "Modulus",
        "Spacing", "Height", "First", "Least", "Bisect",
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
        *(f"#eval {expr}" for expr, _ in cases),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    expected = "".join(
        f"'{('_private._stdin.0.' if name in PRIVATE else '')}{name}' {SMALLER.get(name, STANDARD)}\n"
        for name in reports
    )
    expected += "".join(f"{result}\n" for _, result in cases)
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
