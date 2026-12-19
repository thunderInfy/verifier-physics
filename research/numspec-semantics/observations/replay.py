"""Replay file certification and observation transfer in one offline Lean module."""

import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from discover import replay

FILES = replay.CORE + (
    "center/Challenge", "language/Examples", "join/Examples",
    "fan/Compile", "fan/Represent", "reconstruct/Samples", "reconstruct/Normalize",
    "queryupper/Query", "querylower/Kernel", "querylower/Reversal", "querylower/Lower",
    "identify/Identify", "identify/Examples", "invisible/Flux", "invisible/Finite",
    "adaptive/Protocol", "adaptive/Uniform", "adaptive/Queries",
    "density/Perturbation", "density/Samples", "density/Queries", "membership/Membership",
    "optimal/Optimal", "realprobes/Upper", "realprobes/Lower", "realprobes/Minimum",
    "text/Grammar", "text/Parser", "file/File", "decode/Decode", "pipeline/Pipeline",
    "paired/Recovery", "paired/Decision", "paired/Examples",
    "observations/Observations", "observations/Agreement",
)
IMPORTS = (
    "Mathlib.Topology.Algebra.Ring.Real", "Mathlib.LinearAlgebra.Dimension.Constructions",
    "Mathlib.Tactic.Choose", "Mathlib.Data.Set.Card", "Mathlib.NumberTheory.Real.Irrational",
)


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (replay.LEAN / "lean-toolchain").read_text().strip()
    if not env.get("LEAN_PATH"):
        paths = sorted((replay.LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Prebuild the pinned Lean dependencies or supply LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))

    module = "".join(f"import {name}\n" for name in IMPORTS) + replay.source(FILES)
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=replay.LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    # Only center/Challenge contributes evaluations.
    replay.EVALUATIONS = replay.EVALUATIONS[:2]
    replay.check_reports(module, run.stdout)
    required = {
        "Observations": (
            "policy_accepts", "transfer", "Transfer.identify", "obstruction",
            "coefficients_eq", "solve_eq", "Transfer.certificate_eq", "Transfer.paired",
            "agreement", "paired_obstruction",
        ),
        "Paired": (
            "realizes_iff", "unique_replies", "recover", "reconstruct", "witness",
            "compatible_iff", "accepts_iff", "certificate", "coefficients_eq", "solve_eq",
            "spec", "answer_iff", "local_run_lower", "local_realizes", "local_third",
            "same_table", "reject_conflict",
        ),
    }
    for namespace, names in required.items():
        for name in names:
            full = f"NumSpec.{namespace}.{name}"
            if f"'{full}' " not in run.stdout:
                sys.exit(f"Missing axiom report for {full}.")


if __name__ == "__main__":
    main()
