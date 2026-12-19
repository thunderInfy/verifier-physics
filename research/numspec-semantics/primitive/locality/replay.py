"""Check the finite-sample perturbation in one serial Lean invocation."""

import os
from pathlib import Path
from runpy import run_path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PRIMITIVE = HERE.parent
BASE = run_path(str(PRIMITIVE.parent / "shock/replay.py"))
LEAN = BASE["LEAN"]

# The shock module and Primitive.lean include these queries.
INHERITED = (
    "sound", "Paper.accepted", "Paper.refuted",
    *(f"Envelope.{name}" for name in BASE["ENVELOPE"]),
    *(f"Rigidity.{name}" for name in BASE["RIGIDITY"]),
    *(f"Shock.{name}" for name in BASE["SHOCK"]),
    *(f"Primitive.{name}" for name in (
        "D_T", "admissible_step", "admissible_iterate", "cost_iff_local", "step_bounds",
        "lower_step", "lower_iterate", "upper_iterate", "minimum_fixed", "LF_consistent",
        "LF_monoAt", "dip_admissible", "LF_dip", "LF_lower_changed", "LF_not_cost",
    )),
)
PEAK = (
    "consistent", "vanishes", "G_increment", "G_symm", "G_change", "parts", "monoAt",
    "deficit", "exceeds_cost", "not_cost", "peak_slopes", "peak_admissible", "peak_lower",
    "peak_step", "lower_lost", "half_radius",
)
LOCALITY = (
    "size", "perturb", "unchanged", "close", "sample_cap", "agreement",
    "mono_small", "mono_large",
    "consistent", "vanishes", "peak_failure", "indistinguishable",
)
QUERIES = (
    *(f"Primitive.Peak.{name}" for name in PEAK),
    *(f"Primitive.Locality.{name}" for name in LOCALITY),
)


def module():
    return "\n".join([
        "import Mathlib.Logic.Function.Iterate",
        "import Mathlib.Tactic.FieldSimp",
        BASE["module"](),
        (PRIMITIVE / "Primitive.lean").read_text(encoding="utf-8"),
        (PRIMITIVE / "peak/Peak.lean").read_text(encoding="utf-8"),
        (HERE / "Locality.lean").read_text(encoding="utf-8"),
        *(f"#print axioms NumSpec.{name}" for name in QUERIES),
    ])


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
    expected = [
        f"'NumSpec.{name}' depends on axioms: [propext, Classical.choice, Quot.sound]"
        for name in (*INHERITED, *QUERIES)
    ]
    if run.stdout.splitlines() != expected:
        sys.exit("Unexpected Lean axiom report.")


if __name__ == "__main__":
    main()
