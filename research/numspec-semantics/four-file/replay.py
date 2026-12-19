"""Replay the file bounds, byte roundtrips and checked spelling in one module."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
SPELLING = runpy.run_path(str(BASE / "checked-spelling/replay.py"))
BYTE = runpy.run_path(str(BASE / "byte-roundtrip/replay.py"))
DISCOVER = BYTE["replay"]
LEAN = DISCOVER.LEAN
RESULTS = [
    "NumSpec.Pipeline.four_attained",
    "NumSpec.Pipeline.four_iff",
    "NumSpec.Pipeline.four_false_proposal",
]


def inventory():
    printed, requested = SPELLING["inventory"]()
    spelling = set(printed + requested)
    core = [f"NumSpec.{name}" for name in BYTE["INHERITED"]]
    byte = [f"NumSpec.{name}" for name in BYTE["RESULTS"]]
    extra = [name for name in byte if name not in spelling]
    inherited = core + requested + extra
    if (len(spelling) != 221 or len(set(core + byte)) != 108
            or len(spelling.intersection(core + byte)) != 90
            or core[:len(printed)] != printed or len(core) != 101
            or len(requested) != 135 or len(extra) != 3
            or set(inherited) != spelling.union(core + byte)
            or len(inherited) != 239 or len(set(inherited + RESULTS)) != 239 + len(RESULTS)):
        sys.exit("Unexpected theorem inventory.")
    return core, requested + extra + RESULTS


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
    # Pipeline already includes Checker, Grammar and Parser.
    sources = (
        *SPELLING["COMPLETE"]["SOURCES"][3:],
        BASE / "rigidity/inverse/Inverse.lean",
        BASE / "four-synthesis/Synthesis.lean",
        BASE / "four-synthesis/Examples.lean",
        BASE / "four-guide/Link.lean",
        BASE / "checked-spelling/Spelling.lean",
        BASE / "byte-roundtrip/Roundtrip.lean",
        HERE / "File.lean",
    )
    module = "\n".join([
        "import Mathlib.Data.Int.ModEq",
        DISCOVER.source(BYTE["CORE"]),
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

    lines = run.stdout.splitlines()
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


if __name__ == "__main__":
    main()
