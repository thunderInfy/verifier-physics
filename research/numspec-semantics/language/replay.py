"""Replay the syntax and consistency proofs against prebuilt Lean dependencies."""

import os
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
LEAN = BASE.parents[1] / "lean"
FILES = (
    "rays/Evaluate.lean", "rays/Certificate.lean",
    "sectors/Common.lean", "sectors/Check.lean", "sectors/Glue.lean", "sectors/Sharp.lean",
    "center/Check.lean", "center/Glue.lean", "center/Sharp.lean", "center/Challenge.lean",
    "language/Consistency.lean", "language/Grammar.lean", "language/Examples.lean",
)
REPORTS = (
    "Resolved.diagonal", "Resolved.consistency_iff", "signedSquare_samples",
    "AtomLine.comparable", "Atom.lines", "Linear.lines", "Quadratic.forms",
    "Quadratic.resolved", "localFlux_mem", "challenge_mem", "localFlux_consistent",
    "challenge_consistent", "signedSquare_mem", "signedSquare_inconsistent",
    "crossing_unresolved",
)
AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


def main():
    env = os.environ.copy()
    if not env.get("LEAN_PATH"):
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Prebuild the pinned Lean dependencies or supply LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))
    source = "\n".join((
        "import Mathlib.Tactic.Linarith",
        (BASE / "Checker.lean").read_text(encoding="utf-8"),
        "noncomputable section",
        *((BASE / name).read_text(encoding="utf-8") for name in FILES),
    ))
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=source, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)

    missing = {f"'NumSpec.Language.{name}'" for name in REPORTS}
    for line in run.stdout.splitlines():
        name, _, report = line.partition(" ")
        if report.startswith("depends on axioms: [") and report.endswith("]"):
            used = report.removeprefix("depends on axioms: [")[:-1].split(", ")
            if not set(used) <= AXIOMS:
                sys.exit(f"Unexpected axioms for {name}")
        elif report != "does not depend on any axioms":
            continue
        missing.discard(name)
    if missing:
        sys.exit(f"Missing axiom reports for {sorted(missing)}")


if __name__ == "__main__":
    main()
