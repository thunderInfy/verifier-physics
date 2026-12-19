"""Replay randomized order comparisons together with the deterministic proof."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
ORDER = runpy.run_path(str(BASE / "adaptive-order/replay.py"))
FAMILY = ORDER["FAMILY"]
LEAN = ORDER["LEAN"]
RESULTS = [
    "NumSpec.Adaptive.Order.false_sequence",
    "NumSpec.Adaptive.Order.Yes",
    "NumSpec.Adaptive.Order.acceptance_le",
    "NumSpec.Adaptive.Order.no_gap",
]


def inventory():
    printed, requested = ORDER["inventory"]()
    inherited = printed + ORDER["PROTOCOL"] + requested
    if (len(inherited) != 272 or len(RESULTS) != 4
            or len(set(inherited + RESULTS)) != 276):
        sys.exit("Unexpected theorem inventory.")
    return printed, requested


def check_output(output, printed, requested):
    # The parent pins the nine evaluations and both in-source Protocol reports.
    lines = output.splitlines(keepends=True)
    ORDER["check_output"]("".join(lines[:281]), printed, requested)
    expected = [ORDER["report"](name) + "\n" for name in RESULTS]
    if lines[281:] != expected:
        sys.exit(f"Unexpected randomized comparison reports. Expected {expected!r}")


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
        BASE / "adaptive/Protocol.lean",
        BASE / "adaptive-order/Boolean.lean",
        HERE / "Random.lean",
    )
    module = "\n".join([
        "import Mathlib.MeasureTheory.Measure.MeasureSpace",
        "import Mathlib.Data.Set.Finite.Basic",
        "import Mathlib.Data.Int.ModEq",
        FAMILY["DISCOVER"].source(FAMILY["FILE"]["BYTE"]["CORE"]),
        *(path.read_text(encoding="utf-8") for path in sources),
        *(f"#print axioms {name}" for name in requested + RESULTS),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    check_output(run.stdout, printed, requested)


if __name__ == "__main__":
    main()
