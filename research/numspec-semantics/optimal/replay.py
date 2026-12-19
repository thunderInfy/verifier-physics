"""Check the adaptive optimum in one module with the pinned Lean toolchain."""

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
    "adaptive/Protocol", "optimal/Optimal",
)


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (replay.LEAN / "lean-toolchain").read_text().strip()
    if not env.get("LEAN_PATH"):
        paths = sorted((replay.LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Prebuild the pinned Lean dependencies or supply LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))

    module = "import Mathlib.LinearAlgebra.Dimension.Constructions\n" + replay.source(FILES)
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=replay.LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    # Only center/Challenge contributes evaluations in this module.
    replay.EVALUATIONS = replay.EVALUATIONS[:2]
    replay.check_reports(module, run.stdout)


if __name__ == "__main__":
    main()
