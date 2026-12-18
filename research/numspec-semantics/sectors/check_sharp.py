"""Replay both directions at the radius discovered from the bound-free input."""

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "rays"))

import check_rays as rays  # noqa: E402

FILES = ("Common.lean", "Check.lean", "Glue.lean", "Sharp.lean", "Local.lean", "Examples.lean")
THEOREMS = (
    "sound", "Paper.accepted", "Paper.refuted", "Rays.sound",
    "Paper.independent_iff", "Paper.target_i_iff", "Paper.independent_refuted",
    "Rays.Local.accepted", "Rays.Local.above",
    "Sectors.sound", "Sectors.Local.accepted", "Sectors.Local.acceptedRev",
    "Sectors.Local.bounds", "Sectors.glue", "Sectors.lower_sound",
    "Sectors.monotone_zero", "Sectors.sharp", "Sectors.step_iff",
    "Sectors.Local.certified", "Sectors.Local.target_i", "Sectors.Local.target_ii",
)


def source(data):
    parts = [rays.source(*data)]
    parts.extend((HERE / f).read_bytes() for f in FILES)
    return b"\n".join(parts)


def check(data):
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=rays.ROOT / "lean",
        input=source(data), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=True,
    )
    report = run.stdout.decode()
    lines = report.splitlines()
    for name in THEOREMS:
        expected = (f"'NumSpec.{name}' depends on axioms: "
                    "[propext, Classical.choice, Quot.sound]")
        rays.require(lines.count(expected) == 1, f"unexpected Lean report for {name}")
    rays.require(len(lines) == len(THEOREMS), "unexpected Lean report lines")
    return report


if __name__ == "__main__":
    data = rays.discover()
    try:
        report = check(data)
    except subprocess.CalledProcessError as exc:
        sys.stderr.buffer.write(exc.stdout)
        sys.exit(exc.returncode)
    print("R =", data[0])
    print(report, end="")
