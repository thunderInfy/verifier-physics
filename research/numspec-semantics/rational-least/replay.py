"""Replay the least prefix proof and require the complete ordered Lean transcript."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

BASE = Path(__file__).resolve().parent.parent
MODULUS = runpy.run_path(str(BASE / "rational-modulus/replay.py"))
FIRST = runpy.run_path(str(BASE / "rational-first/replay.py"))
HEIGHT = FIRST["HEIGHT"]
SPACING = FIRST["SPACING"]
LEAN = MODULUS["LEAN"]
STANDARD = MODULUS["STANDARD"]
PRIVATE = ("NumSpec.Edge.scanPrefix", "NumSpec.Edge.scanPrefix_least")
SMALLER = {
    **MODULUS["SMALLER"],
    **dict.fromkeys(PRIVATE, "does not depend on any axioms"),
}
LEAST = (
    "scanPrefix", "scanPrefix_least", "localLeast", "localLeast_none_iff",
    "searchQuadratic_local_none", "localLeast_spec", "localLeast_half",
)
CASES = (("1/2", "some 12"), ("1/3", "none"))


def report_names():
    modulus = MODULUS["report_names"]()
    spacing = SPACING["SPACING"]
    height = HEIGHT["HEIGHT"] + HEIGHT["SMALL_HEIGHT"]
    first = FIRST["FIRST"]
    reports = modulus + tuple(
        f"NumSpec.Edge.{name}" for name in spacing + height + first + LEAST
    )
    if (len(modulus) != 78 or len(spacing) != 7 or len(height) != 16 or len(first) != 2
            or len(reports) != 110 or len(set(reports)) != 110
            or len(FIRST["REFINE"]) != 4
            or any(name not in modulus or report != STANDARD for name, report in FIRST["REFINE"])):
        sys.exit("Unexpected axiom inventory.")
    return reports


def evaluations():
    # The four gap examples already occur at the start of the modulus examples.
    examples = MODULUS["EXAMPLES"] + SPACING["GRIDS"] + (
        HEIGHT["FULL_HEIGHT_THREE"], (f"Paper.localFlux {HEIGHT['FULL_HEIGHT_TWO']}", "some (1 / 2)"),
    )
    searches = HEIGHT["SEARCH"] + FIRST["PREFIXES"]
    cases = (
        *((f"(levelOptimum {args}).map Prod.fst", result) for args, result in examples),
        *((f"localBudget ({eps})", result) for eps, result in MODULUS["BUDGETS"]),
        *((f"(searchQuadratic Paper.spec {xs}).map (check Paper.spec)", result)
          for xs, result in searches),
        *((f"localLeast ({c})", result) for c, result in CASES),
    )
    if (FIRST["GAP"]["EXAMPLES"] != examples[:4] or len(examples) != 13
            or len(MODULUS["BUDGETS"]) != 2 or len(searches) != 4
            or len(cases) != 21 or len(dict(cases)) != 21):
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
    common = MODULUS["LIMIT"]["REFINE"]["OPT"]["FRAGMENTS"]
    if FIRST["GAP"]["FRAGMENTS"] != common + ("Strict", "Three", "Gap"):
        sys.exit("Unexpected shared fragments.")
    fragments = common + (
        "Refine", "Real", "Limit", "Strict", "Three", "Gap", "Modulus",
        "Spacing", "Height", "First", "Least",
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
    # Lean reports private declarations under their internal stdin names.
    expected = "".join(
        f"'{('_private._stdin.0.' if name in PRIVATE else '')}{name}' {SMALLER.get(name, STANDARD)}\n"
        for name in reports
    )
    expected += "".join(f"{result}\n" for _, result in cases)
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
