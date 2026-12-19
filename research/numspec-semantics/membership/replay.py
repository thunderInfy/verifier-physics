"""Check the joined query and membership proofs in a single offline Lean module."""

import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from discover import replay

FILES = (
    "fan/Compile", "fan/Represent", "reconstruct/Samples", "reconstruct/Normalize",
    "queryupper/Query", "querylower/Kernel", "querylower/Reversal", "querylower/Lower",
    "join/Examples", "identify/Identify", "identify/Examples",
    "invisible/Flux", "invisible/Finite",
    "adaptive/Protocol", "adaptive/Uniform", "adaptive/Queries",
    "density/Perturbation", "density/Samples", "density/Queries",
    "membership/Membership",
)


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (replay.LEAN / "lean-toolchain").read_text().strip()
    if not env.get("LEAN_PATH"):
        paths = sorted((replay.LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Prebuild the pinned Lean dependencies or supply LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))
    module = "\n".join((
        "import Mathlib.Topology.Algebra.Ring.Real",
        "import Mathlib.LinearAlgebra.Dimension.Constructions",
        replay.source(replay.CORE + replay.EXAMPLES + FILES),
    ))
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=replay.LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    replay.check_reports(module, run.stdout)


if __name__ == "__main__":
    main()
