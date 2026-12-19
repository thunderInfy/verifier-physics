"""Replay rational queries after the randomized order comparisons."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
RANDOM = runpy.run_path(str(BASE / "random-order/replay.py"))
FAMILY = RANDOM["FAMILY"]
LEAN = RANDOM["LEAN"]
RESULTS = [
    "NumSpec.Adaptive.Order.probe",
    "NumSpec.Adaptive.Order.probe_valid",
    "NumSpec.Adaptive.Order.probe_encode",
    "NumSpec.Adaptive.Order.probe_covers",
    "NumSpec.Adaptive.Order.probeQuery",
    "NumSpec.Adaptive.Order.probeQuery_lam",
    "NumSpec.Adaptive.Order.probe_answer",
]


def inventory():
    printed, requested = RANDOM["inventory"]()
    inherited = printed + RANDOM["ORDER"]["PROTOCOL"] + requested + RANDOM["RESULTS"]
    if (len(inherited) != 276 or len(RESULTS) != 7
            or len(set(inherited + RESULTS)) != 283):
        sys.exit("Unexpected theorem inventory.")
    return printed, requested


def check_output(output, printed, requested):
    # The parent checks 276 reports and nine evaluations in their original order.
    lines = output.splitlines(keepends=True)
    RANDOM["check_output"]("".join(lines[:285]), printed, requested)
    expected = [RANDOM["ORDER"]["report"](name) + "\n" for name in RESULTS]
    if lines[285:] != expected:
        sys.exit(f"Unexpected rational query reports. Expected {expected!r}")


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
        BASE / "random-order/Random.lean",
        HERE / "Query.lean",
    )
    module = "\n".join([
        "import Mathlib.MeasureTheory.Measure.MeasureSpace",
        "import Mathlib.Data.Set.Finite.Basic",
        "import Mathlib.Data.Int.ModEq",
        FAMILY["DISCOVER"].source(FAMILY["FILE"]["BYTE"]["CORE"]),
        *(path.read_text(encoding="utf-8") for path in sources),
        *(f"#print axioms {name}" for name in requested + RANDOM["RESULTS"] + RESULTS),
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
