"""Replay the parser and raw feasibility proofs with the optimal tree module."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
OPTIMAL = runpy.run_path(str(HERE.parent / "text-optimal/replay.py"))
LEAN = OPTIMAL["LEAN"]
SOURCES = (*OPTIMAL["SOURCES"], HERE / "Complete.lean", HERE / "Raw.lean")
RESULTS = (
    "NumSpec.Text.parse_complete",
    "NumSpec.Text.parse_iff",
    "NumSpec.Text.spell_injective",
    "NumSpec.Text.translate_spell",
    "NumSpec.Text.Raw.exists_iff",
    "NumSpec.Text.Raw.radius_isGreatest",
)


def inventory():
    # The first six reports are emitted by Checker and Parser themselves.
    names, inherited = OPTIMAL["inventory"]()
    expected = [*inherited, *RESULTS]
    if len(inherited) != 101 or len(expected) != 107 or len(set(expected)) != len(expected):
        sys.exit("Unexpected theorem inventory.")
    return [*names, *RESULTS], expected


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    if env.get("LEAN_PATH"):
        if not all(Path(p).is_absolute() for p in env["LEAN_PATH"].split(os.pathsep)):
            sys.exit("Supply only absolute library directories in LEAN_PATH.")
    else:
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Supply LEAN_PATH with the pinned Lean dependencies.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))

    names, expected = inventory()
    module = "\n".join([
        "import Mathlib.Data.Int.ModEq",
        "import Mathlib.Data.Real.Archimedean",
        "import Mathlib.Tactic.Linarith",
        *(path.read_text(encoding="utf-8") for path in SOURCES),
        *(f"#print axioms {name}" for name in names),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)

    lines = run.stdout.splitlines()
    if len(lines) != len(expected):
        sys.exit(f"Expected {len(expected)} axiom reports, got {len(lines)} lines.")
    for name, line in zip(expected, lines):
        match = OPTIMAL["VALUES"]["REPORT"].fullmatch(line)
        if not match or match[1] != name:
            sys.exit(f"Expected axiom report for {name}, got {line}")
        if match[2] and not set(match[2].split(", ")) <= OPTIMAL["VALUES"]["ALLOWED"]:
            sys.exit(f"Unexpected axioms: {line}")


if __name__ == "__main__":
    main()
