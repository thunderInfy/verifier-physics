"""Replay exact real identification and the sharp sample minimum."""

import os
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
LEAN = BASE.parents[1] / "lean"
SUPPORT = (
    "rays/Evaluate.lean", "rays/Certificate.lean",
    "sectors/Common.lean", "sectors/Check.lean", "sectors/Glue.lean", "sectors/Sharp.lean",
    "center/Check.lean", "center/Glue.lean", "center/Sharp.lean", "center/Challenge.lean",
    "transfer/Substitution.lean", "transfer/Endpoints.lean",
    "join/Positive.lean", "join/Zero.lean", "join/Examples.lean",
    "language/Consistency.lean", "language/Grammar.lean", "language/Examples.lean",
)
FILES = (
    "fan/Compile.lean", "fan/Represent.lean", "reconstruct/Samples.lean",
    "reconstruct/Normalize.lean", "querylower/Kernel.lean",
    "querylower/Reversal.lean", "querylower/Lower.lean",
    "identify/Identify.lean", "identify/Examples.lean",
    "realprobes/Upper.lean", "realprobes/Lower.lean", "realprobes/Minimum.lean",
)
REPORTS = (
    "consistency_iff_diagonal", "split_answer", "eval_probe", "probe_distinguishes",
    "encard_range_le", "sector_card", "table_promise", "ambiguity_of_lt_eight",
    "eight_le_encard", "encard_probes", "identification_minimum", "eight_suffice",
    "range_lt_eight", "not_distinguishes", "eight_le_length", "certifiesLocal_iff",
    "local_minimum", "matching_sharp_zero",
)
CENTER_OUTPUT = (
    "Positive center | forward (0, 2), reverse (1, 0)",
    "Negative center | forward (0, 0), reverse (0, 1)",
)
AXIOMS = ("propext", "Classical.choice", "Quot.sound")


def main():
    env = os.environ.copy()
    if not env.get("LEAN_PATH"):
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Prebuild the pinned Lean dependencies or supply LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))
    source = "\n".join((
        "import Mathlib.Tactic.Linarith",
        "import Mathlib.Tactic.Choose",
        "import Mathlib.Data.Set.Card",
        "import Mathlib.NumberTheory.Real.Irrational",
        "import Mathlib.LinearAlgebra.Dimension.Constructions",
        (BASE / "Checker.lean").read_text(encoding="utf-8"),
        "noncomputable section",
        *((BASE / name).read_text(encoding="utf-8") for name in SUPPORT),
        "end",
        *((BASE / name).read_text(encoding="utf-8") for name in FILES),
    ))
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=source, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)

    reports = []
    for line in run.stdout.splitlines():
        if not line.strip() or line in CENTER_OUTPUT:
            continue
        name, _, report = line.partition(" ")
        if report.startswith("depends on axioms: [") and report.endswith("]"):
            used = report.removeprefix("depends on axioms: [")[:-1].split(", ")
            if not set(used).issubset(AXIOMS):
                sys.exit(f"Unexpected axioms for {name}")
        elif report != "does not depend on any axioms":
            sys.exit(f"Unexpected Lean output: {line}")
        if name.startswith("'NumSpec.RealProbes."):
            reports.append(name)
    expected = [f"'NumSpec.RealProbes.{name}'" for name in REPORTS]
    if reports != expected:
        sys.exit(f"Expected {expected}, got {reports}")


if __name__ == "__main__":
    main()
