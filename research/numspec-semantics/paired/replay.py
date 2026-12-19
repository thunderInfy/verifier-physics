"""Check both query models and exact paired recovery in a single Lean module."""

import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from discover import replay
from optimal import replay as optimal

# optimal.FILES includes the discovery core, rational queries and adaptive protocol.
FILES = optimal.FILES + (
    "identify/Identify", "identify/Examples",
    "realprobes/Upper", "realprobes/Lower", "realprobes/Minimum",
    "paired/Recovery", "paired/Decision", "paired/Examples",
)
IMPORTS = (
    "Mathlib.Tactic.Choose", "Mathlib.Data.Set.Card",
    "Mathlib.NumberTheory.Real.Irrational", "Mathlib.LinearAlgebra.Dimension.Constructions",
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


if __name__ == "__main__":
    main()
