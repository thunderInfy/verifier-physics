"""Replay pointwise detection with the rational probes and checker completeness."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
QUERY = runpy.run_path(str(BASE / "rational-query/replay.py"))
RANDOM = QUERY["RANDOM"]
FAMILY = RANDOM["FAMILY"]
LEAN = RANDOM["LEAN"]
RESULTS = [
    "NumSpec.fixed_ratio_witness",
    "NumSpec.check_complete",
    "NumSpec.Adaptive.Order.exists_rejecting_probe",
    "NumSpec.Adaptive.Order.false_acceptance_cofinal",
    "NumSpec.Adaptive.Order.pointwise_separation",
]


def inventory():
    printed, requested = QUERY["inventory"]()
    inherited = printed + RANDOM["ORDER"]["PROTOCOL"] + requested + RANDOM["RESULTS"] + QUERY["RESULTS"]
    if (len(inherited) != 283 or len(RESULTS) != 5
            or len(set(inherited + RESULTS)) != 288):
        sys.exit("Unexpected theorem inventory.")
    return printed, requested


def check_output(output, printed, requested):
    lines = output.splitlines(keepends=True)
    QUERY["check_output"]("".join(lines[:292]), printed, requested)
    expected = [RANDOM["ORDER"]["report"](name) + "\n" for name in RESULTS]
    if lines[292:] != expected:
        sys.exit(f"Unexpected pointwise comparison reports. Expected {expected!r}")


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Supply absolute prebuilt library directories in LEAN_PATH.")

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
        BASE / "rational-query/Query.lean",
        BASE / "rational-complete/Complete.lean",
        HERE / "Pointwise.lean",
    )
    reports = requested + RANDOM["RESULTS"] + QUERY["RESULTS"] + RESULTS
    module = "\n".join([
        "import Mathlib.Probability.Distributions.Geometric",
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Set.Finite.Basic",
        "import Mathlib.Data.Int.ModEq",
        FAMILY["DISCOVER"].source(FAMILY["FILE"]["BYTE"]["CORE"]),
        *(path.read_text(encoding="utf-8") for path in sources),
        *(f"#print axioms {name}" for name in reports),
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
