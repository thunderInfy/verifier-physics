"""Replay certified synthesis and digit-tree representability in one Lean module."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
SYNTHESIS = runpy.run_path(str(BASE / "four-synthesis/replay.py"))
OPTIMAL = runpy.run_path(str(BASE / "text-optimal/replay.py"))
DISCOVER = SYNTHESIS["DISCOVER"]
LEAN = SYNTHESIS["LEAN"]
RESULTS = ("tree_iff", "certified_without_tree", "tree_with_excluded_radius")


def inventory():
    core, synthesis = SYNTHESIS["inventory"]()
    requested, optimal = OPTIMAL["inventory"]()
    # Checker reports are already in Discovery. Grammar and Parser print their
    # own reports. Request only the additional Values and Optimal results.
    shared = set(core + synthesis)
    printed = [name for name in optimal if name not in shared and name not in requested]
    extra = [name for name in requested if name not in shared]
    inherited = core + printed + synthesis + extra
    link = [f"NumSpec.Rigidity.Synthesis.{name}" for name in RESULTS]
    if (len(shared) != 189 or len(printed) != 3
            or sum(name.startswith("NumSpec.Text.Values.") for name in extra) != 7
            or sum(name.startswith("NumSpec.Text.Optimal.") for name in extra) != 6
            or len(inherited) != 205 or len(set(inherited + link)) != 205 + len(link)
            or len(SYNTHESIS["EVALUATIONS"]) != 9):
        sys.exit("Unexpected replay inventory.")
    return core + printed, synthesis + extra + link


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
        *OPTIMAL["SOURCES"][1:],  # Discovery already includes Checker.
        BASE / "rigidity/inverse/Inverse.lean",
        BASE / "four-synthesis/Synthesis.lean",
        BASE / "four-synthesis/Examples.lean",
        HERE / "Link.lean",
    )
    module = "\n".join([
        "import Mathlib.Data.Int.ModEq",
        DISCOVER["source"](),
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
    if lines[len(printed):-len(requested)] != SYNTHESIS["EVALUATIONS"]:
        sys.exit("Unexpected evaluation output or line count.")
    reports = lines[:len(printed)] + lines[-len(requested):]
    for name, line in zip(printed + requested, reports, strict=True):
        match = OPTIMAL["VALUES"]["REPORT"].fullmatch(line)
        if not match or match[1] != name:
            sys.exit(f"Expected axiom report for {name}, got {line}")
        if match[2] and not set(match[2].split(", ")) <= DISCOVER["AXIOMS"]:
            sys.exit(f"Unexpected axioms: {line}")


if __name__ == "__main__":
    main()
