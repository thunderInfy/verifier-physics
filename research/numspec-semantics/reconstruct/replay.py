"""Check reconstruction as one module against the pinned, prebuilt dependencies."""

import os
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
LEAN = BASE.parents[1] / "lean"
SUPPORT = (
    "rays/Evaluate.lean", "sectors/Common.lean", "sectors/Check.lean",
    "language/Consistency.lean", "language/Grammar.lean",
)
FILES = (
    "fan/Compile.lean", "fan/Represent.lean", "reconstruct/Samples.lean",
    "reconstruct/Normalize.lean", "reconstruct/Tests.lean",
)
REPORTS = (
    "compile_mem", "eval_compile", "represent", "Table.ext", "sampleFlux_compile",
    "samples_eq_sampleFlux", "sampleFlux_congr", "eval_compile_iff", "eval_compile_samples",
    "resolved_coneQuadratic", "normalize_mem", "normalize_compile", "normalize_idempotent",
    "eval_normalize_of_coneQuadratic", "eval_normalize", "H_normalize",
    "monotoneUnderCFL_normalize_iff", "sampleFlux_eq_iff",
    "oracle_samples", "localFlux_samples", "literal_zero_test",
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

    missing = {f"'NumSpec.Fan.{name}'" for name in REPORTS}
    for line in run.stdout.splitlines():
        name, _, report = line.partition(" ")
        if report.startswith("depends on axioms: [") and report.endswith("]"):
            used = report.removeprefix("depends on axioms: [")[:-1].split(", ")
            if not set(used) <= AXIOMS:
                sys.exit(f"Unexpected axioms for {name}")
        elif report != "does not depend on any axioms":
            if line.strip():
                sys.exit(f"Unexpected Lean output: {line}")
            continue
        missing.discard(name)
    if missing:
        sys.exit(f"Missing axiom reports for {sorted(missing)}")


if __name__ == "__main__":
    main()
