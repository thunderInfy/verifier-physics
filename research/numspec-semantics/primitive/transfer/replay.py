"""Replay the fixed-flux primitive results and check the exact axiom reports."""

import os
from pathlib import Path
from runpy import run_path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
SHOCK = run_path(str(HERE.parents[1] / "shock/replay.py"))
LEAN = SHOCK["LEAN"]
PRIMITIVE = (
    "D_T", "admissible_step", "admissible_iterate", "cost_iff_local", "step_bounds",
    "lower_step", "lower_iterate", "upper_iterate", "minimum_fixed", "LF_consistent",
    "LF_monoAt", "dip_admissible", "LF_dip", "LF_lower_changed", "LF_not_cost",
)
TRANSFER = (
    "consistent", "monoAt", "cost", "flux_zero", "shock_nonneg",
    "lower_iterate", "upper_iterate", "minimum_fixed",
    "eq_lower_iff", "eq_lower_succ_iff", "strict_step", "strict_iterate", "eq_lower_iterate_iff",
    "minimizers_of_strict", "minimizers_of_flux_lt", "endpoint_peak",
)
# Include the remaining public Checker lemmas beyond its three embedded queries.
EXTRA = ("eval_cast", "H_cast", "check_iff", "Paper.values")


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    if not env.get("LEAN_PATH"):
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Prebuild the pinned Lean dependencies or supply LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))

    queries = [*EXTRA, *(f"Primitive.Transfer.{name}" for name in TRANSFER)]
    module = "\n".join([
        "import Mathlib.Logic.Function.Iterate",
        "import Mathlib.Tactic.FieldSimp",
        SHOCK["module"](),
        (HERE.parent / "Primitive.lean").read_text(encoding="utf-8"),
        (HERE / "Transfer.lean").read_text(encoding="utf-8"),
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
        *(f"Primitive.{name}" for name in PRIMITIVE),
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
