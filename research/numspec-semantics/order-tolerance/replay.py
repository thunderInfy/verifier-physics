"""Replay the finite order module with the sharp normalized tolerance results."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
FINITE = runpy.run_path(str(BASE / "finite-order/replay.py"))
FAMILY = FINITE["FAMILY"]
LEAN = FINITE["LEAN"]
RESULTS = [
    "NumSpec.Pipeline.order_max_drop",
    "NumSpec.Pipeline.order_tolerance_iff",
    "NumSpec.Pipeline.finite_order_tolerance",
]


def inventory():
    printed, requested = FINITE["inventory"]()
    inherited = printed + requested
    if (len(inherited) != 261 or len(RESULTS) != 3
            or len(set(inherited + RESULTS)) != 264):
        sys.exit("Unexpected theorem inventory.")
    return printed, requested + RESULTS


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    if env.get("LEAN_PATH"):
        if not all(Path(p).is_absolute() for p in env["LEAN_PATH"].split(os.pathsep)):
            sys.exit("Supply absolute library directories in LEAN_PATH.")
    else:
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Supply the pinned, prebuilt libraries in LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))

    printed, requested = inventory()
    # The family already includes Checker, Rigidity and Sharp.
    sources = (
        *FAMILY["SPELLING"]["COMPLETE"]["SOURCES"][3:],
        BASE / "rigidity/inverse/Inverse.lean",
        BASE / "four-synthesis/Synthesis.lean",
        BASE / "four-synthesis/Examples.lean",
        BASE / "four-guide/Link.lean",
        BASE / "checked-spelling/Spelling.lean",
        BASE / "byte-roundtrip/Roundtrip.lean",
        BASE / "four-file/File.lean",
        BASE / "order-file/Family.lean",
        BASE / "order-grid/Grid.lean",
        BASE / "finite-order/Finite.lean",
        HERE / "Tolerance.lean",
    )
    module = "\n".join([
        "import Mathlib.Data.Set.Finite.Basic",
        "import Mathlib.Data.Int.ModEq",
        FAMILY["DISCOVER"].source(FAMILY["FILE"]["BYTE"]["CORE"]),
        *(path.read_text(encoding="utf-8") for path in sources),
        *(f"#print axioms {name}" for name in requested),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    FAMILY["check_output"](run.stdout, printed, requested)


if __name__ == "__main__":
    main()
