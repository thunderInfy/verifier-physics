"""Replay the local Rusanov modulus and check the complete Lean output."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

BASE = Path(__file__).resolve().parent.parent
LIMIT = runpy.run_path(str(BASE / "rational-limit/replay.py"))
GAP = runpy.run_path(str(BASE / "rational-gap/replay.py"))
LEAN = LIMIT["LEAN"]
STANDARD = LIMIT["STANDARD"]
SMALLER = LIMIT["SMALLER"]
EXAMPLES = LIMIT["EXAMPLES"]
MODULUS = (
    "local_real_iff",
    "localBudget",
    "local_levelOptimum_budget",
    "local_finiteRadii_nonempty",
    "local_real_radius",
    "local_no_stabilization",
    "searchQuadratic_local_budget",
)
BUDGETS = (("1/2", "45"), ("1/4", "115"))


def report_names():
    inherited = LIMIT["report_names"]()
    shared = GAP["CHECKER"] + GAP["COMPLETE"] + tuple(
        f"NumSpec.Edge.{name}" for name in GAP["OPTIMUM"]
    )
    extra = GAP["STRICT"] + GAP["THREE"] + GAP["GAP"]
    reports = inherited + tuple(f"NumSpec.Edge.{name}" for name in extra + MODULUS)
    if (len(inherited) != 61 or shared != inherited[:47] or len(extra) != 10
            or len(reports) != 78 or len(set(reports)) != 78
            or GAP["STANDARD"] != STANDARD or GAP["EXCEPTIONS"] != SMALLER):
        sys.exit("Unexpected axiom inventory.")
    if len(EXAMPLES) != 9 or GAP["EXAMPLES"] != EXAMPLES[:4]:
        sys.exit("Unexpected inherited evaluations.")
    return reports


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    reports = report_names()
    common = LIMIT["REFINE"]["OPT"]["FRAGMENTS"]
    if GAP["FRAGMENTS"] != common + ("Strict", "Three", "Gap"):
        sys.exit("Unexpected shared fragments.")
    fragments = common + ("Refine", "Real", "Limit", "Strict", "Three", "Gap", "Modulus")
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
        *(f"#eval (levelOptimum {args}).map Prod.fst" for args, _ in EXAMPLES),
        *(f"#eval localBudget ({eps})" for eps, _ in BUDGETS),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    expected = "".join(f"'{name}' {SMALLER.get(name, STANDARD)}\n" for name in reports)
    expected += "".join(f"{result}\n" for _, result in EXAMPLES + BUDGETS)
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
