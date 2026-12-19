"""Replay persistence with the inherited fixed-flux results and exact axiom reports."""

import os
from pathlib import Path
from runpy import run_path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
TRANSFER = run_path(str(HERE.parent / "transfer/replay.py"))
SHOCK = TRANSFER["SHOCK"]
LEAN = TRANSFER["LEAN"]
PERSISTENCE = (
    "neighbor_bounds", "eq_lower_after_one_iff", "eq_lower_initial_iff",
    "minimizers_after_one", "sharp_step",
)


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    if not env.get("LEAN_PATH"):
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Prebuild the pinned Lean dependencies or supply LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))

    queries = [
        *TRANSFER["EXTRA"],
        *(f"Primitive.Transfer.{name}" for name in TRANSFER["TRANSFER"]),
        *(f"Primitive.Persistence.{name}" for name in PERSISTENCE),
    ]
    module = "\n".join([
        "import Mathlib.Logic.Function.Iterate",
        "import Mathlib.Tactic.FieldSimp",
        SHOCK["module"](),
        (HERE.parent / "Primitive.lean").read_text(encoding="utf-8"),
        (HERE.parent / "transfer/Transfer.lean").read_text(encoding="utf-8"),
        (HERE / "Persistence.lean").read_text(encoding="utf-8"),
        *(f"#print axioms NumSpec.{name}" for name in queries),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    names = [
        "sound", "Paper.accepted", "Paper.refuted",
        *(f"Envelope.{name}" for name in SHOCK["ENVELOPE"]),
        *(f"Rigidity.{name}" for name in SHOCK["RIGIDITY"]),
        *(f"Shock.{name}" for name in SHOCK["SHOCK"]),
        *(f"Primitive.{name}" for name in TRANSFER["PRIMITIVE"]),
        *queries,
    ]
    expected = [
        f"'NumSpec.{name}' depends on axioms: [propext, Classical.choice, Quot.sound]"
        for name in names
    ]
    if run.stdout.splitlines() != expected:
        sys.exit("Unexpected Lean axiom report.")


if __name__ == "__main__":
    main()
