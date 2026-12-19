"""Replay the CFL-one characterization and its dependencies as one Lean module."""

import os
from pathlib import Path
from runpy import run_path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LEAN = ROOT.parents[1] / "lean"
# Reuse the exact theorem lists without running either standalone replay.
RIGIDITY = run_path(str(ROOT / "rigidity/replay.py"))["RESULTS"]
ENVELOPE = run_path(str(ROOT / "envelope/replay.py"))["REPORTS"]
SHOCK = (
    "slots", "axes", "exterior", "lift_consistent", "lift_underCFL", "lift", "characterize",
    "diagonal_upper", "quadrant_bounds", "bounds",
    "lift_diagonal", "WithDiagonal.bounds", "endpoints", "extrema", "attainable_iff", "gap",
)


def module():
    imports = {}
    body = []
    for path in (
        ROOT / "Checker.lean",
        ROOT / "rigidity/Rigidity.lean",
        ROOT / "envelope/Envelope.lean",
        HERE / "Shock.lean",
    ):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("import "):
                imports[line] = None
            else:
                body.append(line)
        body.append("")
    # Checker and Envelope already contain their own queries.
    queries = [f"#print axioms NumSpec.Rigidity.{name}" for name in RIGIDITY]
    queries.extend(f"#print axioms NumSpec.Shock.{name}" for name in SHOCK)
    return "\n".join([*imports, *body, *queries])


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    if not env.get("LEAN_PATH"):
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Prebuild the pinned Lean dependencies or supply LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module(), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    names = [
        "sound", "Paper.accepted", "Paper.refuted",
        *(f"Envelope.{name}" for name in ENVELOPE),
        *(f"Rigidity.{name}" for name in RIGIDITY),
        *(f"Shock.{name}" for name in SHOCK),
    ]
    expected = [
        f"'NumSpec.{name}' depends on axioms: [propext, Classical.choice, Quot.sound]"
        for name in names
    ]
    if run.stdout.splitlines() != expected:
        sys.exit("Unexpected Lean axiom report.")


if __name__ == "__main__":
    main()
