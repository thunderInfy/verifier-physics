"""Replay the prefix bounds and compare the complete ordered Lean transcript."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

BASE = Path(__file__).resolve().parent.parent
MODULUS = runpy.run_path(str(BASE / "rational-modulus/replay.py"))
RECTANGLE = runpy.run_path(str(BASE / "rational-rectangle/replay.py"))
WINDOW = runpy.run_path(str(BASE / "rational-window/replay.py"))
LEAN = MODULUS["LEAN"]
STANDARD = MODULUS["STANDARD"]
SMALLER = {**MODULUS["SMALLER"], "NumSpec.Edge.windowIndex": "does not depend on any axioms"}
PREFIX = (
    "NumSpec.Edge.local_levelOptimum_window",
    "NumSpec.Edge.local_levelOptimum_window_real",
    "NumSpec.Edge.local_levelOptimum_prefix",
    "NumSpec.Edge.local_levelOptimum_prefix_real",
)
TRIPLES = (
    ("Paper.localFlux [-windowX 2, windowX 2, windowY 2]", "some (3 / 8)"),
    ("Paper.localFlux [-windowX 3, windowX 3, windowY 3]", "some (15 / 43)"),
)


def report_names():
    inherited = MODULUS["report_names"]()
    shared = WINDOW["INHERITED"] + WINDOW["COMPLETE"] + WINDOW["EDGE"] + WINDOW["SEARCH"]
    extra = RECTANGLE["SPACING"]["SPACING"] + RECTANGLE["RECTANGLE"]
    reports = (inherited + tuple(f"NumSpec.Edge.{name}" for name in extra)
               + WINDOW["ENCODING"] + WINDOW["WINDOW"] + PREFIX)
    if (len(inherited) != 78 or shared != inherited[:13]
            or len(reports) != 104 or len(set(reports)) != 104):
        sys.exit("Unexpected axiom inventory.")
    return reports


def evaluations():
    examples = MODULUS["EXAMPLES"]
    budgets = MODULUS["BUDGETS"]
    grids = RECTANGLE["SPACING"]["GRIDS"] + RECTANGLE["CASES"]
    if (len(examples) != 9 or len(budgets) != 2 or len(grids) != 4
            or set(examples).intersection(grids) != {("Paper.localFlux [-1, 1]", "some 1")}):
        sys.exit("Unexpected inherited evaluations.")
    extra = tuple(case for case in grids if case not in examples) + TRIPLES

    def optima(cases):
        return tuple((f"(levelOptimum {args}).map Prod.fst", result) for args, result in cases)

    checks = optima(examples) + tuple((f"localBudget ({e})", r) for e, r in budgets) + optima(extra)
    if len(checks) != 16 or len(dict(checks)) != 16:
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
    common = MODULUS["LIMIT"]["REFINE"]["OPT"]["FRAGMENTS"]
    gap = common + ("Strict", "Three", "Gap")
    if MODULUS["GAP"]["FRAGMENTS"] != gap or RECTANGLE["GAP"]["FRAGMENTS"] != gap:
        sys.exit("Unexpected shared fragments.")
    fragments = common + (
        "Refine", "Real", "Limit", "Strict", "Three", "Gap", "Modulus",
        "Spacing", "Rectangle", "Encoding", "Window", "Prefix",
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
