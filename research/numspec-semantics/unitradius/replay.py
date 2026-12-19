"""Replay the eight-cone unit-radius characterization in one pinned Lean process."""

import os
import runpy
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DISCOVER = runpy.run_path(str(BASE / "discover/replay.py"))
LEAN = DISCOVER["LEAN"]
FILES = DISCOVER["CORE"] + (
    "fan/Compile", "fan/Represent", "reconstruct/Samples",
    "reconstruct/Normalize", "text/Grammar", "text/Parser", "file/File", "decode/Decode",
    "pipeline/Pipeline",
    "unitradius/Bounds", "unitradius/Segment",
    "unitradius/Formula", "unitradius/Transfer", "unitradius/Examples",
)
REPORTS = {
    "diagonal", "consistent_iff", "radius_iff_mono", "forward_iff", "reverse_iff",
    "mixed", "segment_consistent", "forced", "segment_mono", "parameter", "mono_iff", "radius_iff",
    "eval_segment", "table_iff_formula", "formula_iff", "accepted_iff_formula", "certified_file",
    "segment_radius", "interior", "mixed_matters",
}


def check_reports(module, output):
    reports = set()
    for line in output.splitlines():
        match = DISCOVER["REPORT"].fullmatch(line)
        if not match:
            sys.exit(f"Unexpected Lean output: {line}")
        name, used = match.groups()
        if used and not set(used.split(", ")) <= DISCOVER["AXIOMS"]:
            sys.exit(f"Unexpected axioms for {name}: {used}")
        reports.add(name)
    if len(reports) != module.count("#print axioms "):
        sys.exit("Missing or duplicate Lean axiom reports.")
    missing = {f"NumSpec.UnitRadius.{name}" for name in REPORTS} - reports
    if missing:
        sys.exit(f"Missing axiom reports for {sorted(missing)}")


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    if not env.get("LEAN_PATH"):
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Prebuild the pinned Lean dependencies or supply LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))
    module = DISCOVER["source"](FILES)
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    check_reports(module, run.stdout)


if __name__ == "__main__":
    main()
