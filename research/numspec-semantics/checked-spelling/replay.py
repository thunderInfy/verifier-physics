"""Replay discovery, synthesis, translation and checked spelling together."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
GUIDE = runpy.run_path(str(BASE / "four-guide/replay.py"))
COMPLETE = runpy.run_path(str(BASE / "text-complete/replay.py"))
DISCOVER = GUIDE["DISCOVER"]
LEAN = GUIDE["LEAN"]
RESULTS = (
    "NumSpec.Spelling.represent",
    "NumSpec.Spelling.Preserves.polynomial",
    "NumSpec.Spelling.Preserves.coefficients",
    "NumSpec.Spelling.Preserves.resolved_iff",
    "NumSpec.Spelling.Preserves.accepted",
    "NumSpec.Rigidity.Synthesis.candidate_spellable",
    "NumSpec.Rigidity.Synthesis.checked_spelling_iff",
)


def inventory():
    printed, requested = GUIDE["inventory"]()
    inherited = printed + requested
    _, complete = COMPLETE["inventory"]()
    extra = [name for name in complete if name not in inherited]
    reports = inherited + extra + list(RESULTS)
    if (len(inherited) != 208 or len(extra) != 6 or extra != list(COMPLETE["RESULTS"])
            or len(set(reports)) != len(reports)):
        sys.exit("Unexpected theorem inventory.")
    return printed, requested + extra + list(RESULTS)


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
        *COMPLETE["SOURCES"][1:],  # Discovery already includes Checker.
        BASE / "rigidity/inverse/Inverse.lean",
        BASE / "four-synthesis/Synthesis.lean",
        BASE / "four-synthesis/Examples.lean",
        BASE / "four-guide/Link.lean",
        HERE / "Spelling.lean",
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
    if lines[len(printed):-len(requested)] != GUIDE["SYNTHESIS"]["EVALUATIONS"]:
        sys.exit("Unexpected evaluation output or line count.")
    reports = lines[:len(printed)] + lines[-len(requested):]
    for name, line in zip(printed + requested, reports, strict=True):
        match = DISCOVER["REPORT"].fullmatch(line)
        if not match or match[1] != name:
            sys.exit(f"Expected axiom report for {name}, got {line}")
        if match[2] and not set(match[2].split(", ")) <= DISCOVER["AXIOMS"]:
            sys.exit(f"Unexpected axioms: {line}")


if __name__ == "__main__":
    main()
