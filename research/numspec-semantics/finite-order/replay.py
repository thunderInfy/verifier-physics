"""Replay the checked Burgers family, grid and finite order comparisons together."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
FAMILY = runpy.run_path(str(BASE / "order-file/replay.py"))
GRID = runpy.run_path(str(BASE / "order-grid/replay.py"))
LEAN = FAMILY["LEAN"]
RESULTS = [
    "NumSpec.Pipeline.order_scale",
    "NumSpec.Pipeline.order_pass",
    "NumSpec.Pipeline.order_drop",
    "NumSpec.Pipeline.order_gap",
    "NumSpec.Pipeline.order_suite_gap",
    "NumSpec.Pipeline.finite_order",
    "NumSpec.Pipeline.finite_suite",
]


def inventory():
    printed, requested = FAMILY["inventory"]()
    inherited = printed + requested
    shared = [
        "NumSpec.sound", "NumSpec.Paper.accepted", "NumSpec.Paper.refuted",
        *(f"NumSpec.Rigidity.{name}" for name in GRID["BASE"]["RESULTS"]),
        *(f"NumSpec.Rigidity.Sharp.{name}" for name in GRID["SHARP"]["RESULTS"]),
    ]
    grid = [f"NumSpec.Rigidity.Grid.{name}" for name in GRID["RESULTS"]]
    if (len(inherited) != 245 or len(shared) != 40 or len(grid) != 9
            or set(inherited).intersection(shared + grid) != set(shared)
            or len(set(shared + grid)) != 49
            or len(RESULTS) != 7 or len(set(inherited + grid + RESULTS)) != 261):
        sys.exit("Unexpected theorem inventory.")
    return printed, requested + grid + RESULTS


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
        HERE / "Finite.lean",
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
