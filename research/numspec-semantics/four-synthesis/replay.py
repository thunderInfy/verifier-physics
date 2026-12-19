"""Check four-value synthesis and its dependencies in one pinned Lean module."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
INVERSE = runpy.run_path(str(BASE / "rigidity/inverse/replay.py"))
DISCOVER = INVERSE["DISCOVER"]
EXPLICIT = runpy.run_path(str(BASE / "four-explicit/replay.py"))
FOUR = EXPLICIT["FOUR"]
FOURTH = FOUR["FOURTH"]
JOINT = FOUR["JOINT"]
LEAN = DISCOVER["LEAN"]

RESULTS = (
    "compile_quadratic",
    "eval_compile",
    "matches_iff_values",
    "observe_iff",
    "admissible_iff",
    "cast_optimum",
    "upper_bound",
    "candidate_spec",
    "synthesize_complete",
    "synthesize_sound",
    "rejected_iff",
)
EVALUATIONS = [
    "(3/4, 3/4, -1/2, 3/4) radius=1/2 certified=true matched=true probe=3/4",
    "(3/4, 3/4, -1/2, 3/2) radius=1/2 certified=true matched=true probe=15/16",
    "(3/4, 3/4, -1/2, 2) radius=2/5 certified=true matched=true probe=19/16",
    "(3/4, 3/4, -1/2, 17/11) radius=22/45 certified=true matched=true probe=169/176",
    "(3/4, 3/4, -1/2, 1/2) rejected",
    "(3/2, 1/2, -1/4, 3/2) radius=1/3 certified=true matched=true probe=3/4",
    "(3/2, 1/2, -1/4, 9/4) radius=1/3 certified=true matched=true probe=17/16",
    "(1/2, 3/2, -1/4, 9/4) radius=1/3 certified=true matched=true probe=27/16",
    "(3/2, 1/2, -1/4, 3) radius=2/7 certified=true matched=true probe=3/2",
]


def inventory():
    # Discovery prints its own reports, including Checker. Share the rigidity
    # chain between Inverse and Fourth, requesting each theorem just once.
    core = [
        f"{ns}.{name}"
        for ns, names in INVERSE["CORE_REPORTS"].items()
        for name in names.split()
    ]
    groups = [
        ("", JOINT["BASE"]["RESULTS"]),
        ("Sharp.", JOINT["SHARP"]["RESULTS"]),
        ("Joint.", JOINT["RESULTS"]),
        ("Inverse.", INVERSE["RESULTS"]),
        ("Fourth.", FOURTH["RESULTS"]),
        ("Fourth.", FOURTH["INTERVAL_RESULTS"]),
        ("Fourth.", FOURTH["SLACK_RESULTS"]),
        ("Four.", FOUR["RESULTS"]),
        ("Explicit.", EXPLICIT["RESULTS"]),
        ("Synthesis.", RESULTS),
    ]
    names = [f"NumSpec.Rigidity.{prefix}{name}" for prefix, group in groups for name in group]
    expected = core + names
    if len(expected) != 178 + len(RESULTS) or len(set(expected)) != len(expected):
        sys.exit("Unexpected theorem inventory.")
    return core, names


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

    core, names = inventory()
    files = (
        "rigidity/Rigidity", "rigidity/sharp/Sharp", "rigidity/joint/Joint",
        "rigidity/inverse/Inverse", "fourth-value/Fourth", "fourth-value/Interval",
        "fourth-value/Slack", "four-data/Four", "four-explicit/Explicit",
        "four-synthesis/Synthesis", "four-synthesis/Examples",
    )
    module = "\n".join([
        DISCOVER["source"](),
        *((BASE / f"{name}.lean").read_text(encoding="utf-8") for name in files),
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
    if len(lines) != len(core) + len(names) + len(EVALUATIONS):
        sys.exit("Unexpected number of Lean output lines.")
    if lines[len(core):-len(names)] != EVALUATIONS:
        sys.exit("Unexpected evaluation output.")
    reports = lines[:len(core)] + lines[-len(names):]
    for name, line in zip(core + names, reports, strict=True):
        match = DISCOVER["REPORT"].fullmatch(line)
        if not match or match[1] != name:
            sys.exit(f"Expected axiom report for {name}, got {line}")
        if match[2] and not set(match[2].split(", ")) <= DISCOVER["AXIOMS"]:
            sys.exit(f"Unexpected axioms: {line}")


if __name__ == "__main__":
    main()
