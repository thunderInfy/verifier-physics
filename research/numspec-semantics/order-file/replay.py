"""Replay the checked Burgers family after the four-file module."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
FILE = runpy.run_path(str(BASE / "four-file/replay.py"))
SPELLING = FILE["SPELLING"]
DISCOVER = FILE["DISCOVER"]
LEAN = FILE["LEAN"]
RESULTS = [
    "NumSpec.Pipeline.order_file",
    "NumSpec.Pipeline.order_weight",
    "NumSpec.Pipeline.order_weight_close",
]


def inventory():
    printed, requested = FILE["inventory"]()
    inherited = printed + requested
    if (len(printed) != 101 or len(inherited) != 242
            or len(RESULTS) != 3 or len(set(inherited + RESULTS)) != 245):
        sys.exit("Unexpected theorem inventory.")
    return printed, requested + RESULTS


def check_output(output, printed, requested):
    lines = output.splitlines()
    evaluations = SPELLING["GUIDE"]["SYNTHESIS"]["EVALUATIONS"]
    if len(evaluations) != 9 or lines[len(printed):-len(requested)] != evaluations:
        sys.exit("Unexpected synthesis output or line count.")
    reports = lines[:len(printed)] + lines[-len(requested):]
    for name, line in zip(printed + requested, reports, strict=True):
        match = DISCOVER.REPORT.fullmatch(line)
        if not match or match[1] != name:
            sys.exit(f"Expected axiom report for {name}, got {line}")
        if match[2] and not set(match[2].split(", ")) <= DISCOVER.AXIOMS:
            sys.exit(f"Unexpected axioms: {line}")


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
    # Keep Family in the same module as the private checked_tree theorem.
    sources = (
        *SPELLING["COMPLETE"]["SOURCES"][3:],
        BASE / "rigidity/inverse/Inverse.lean",
        BASE / "four-synthesis/Synthesis.lean",
        BASE / "four-synthesis/Examples.lean",
        BASE / "four-guide/Link.lean",
        BASE / "checked-spelling/Spelling.lean",
        BASE / "byte-roundtrip/Roundtrip.lean",
        BASE / "four-file/File.lean",
        HERE / "Family.lean",
    )
    module = "\n".join([
        "import Mathlib.Data.Int.ModEq",
        DISCOVER.source(FILE["BYTE"]["CORE"]),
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
    check_output(run.stdout, printed, requested)


if __name__ == "__main__":
    main()
