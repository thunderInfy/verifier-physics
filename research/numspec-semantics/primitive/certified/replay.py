"""Check the certified cumulative results in one pinned Lean process."""

import os
from pathlib import Path
from runpy import run_path
import subprocess
import sys

BASE = Path(__file__).resolve().parents[2]
UNIT = run_path(str(BASE / "unitradius/replay.py"))
DISCOVER = UNIT["DISCOVER"]
TRANSFER = run_path(str(BASE / "primitive/transfer/replay.py"))
SHOCK = TRANSFER["SHOCK"]
LEAN = UNIT["LEAN"]
FILES = UNIT["FILES"] + (
    "rigidity/Rigidity", "envelope/Envelope", "shock/Shock", "primitive/Primitive",
    "primitive/converse/Converse", "primitive/transfer/Transfer",
    "primitive/cumulative/Cumulative", "primitive/certified/Certified",
)
IMPORTS = (
    "Mathlib.Analysis.Normed.Group.InfiniteSum", "Mathlib.Topology.Algebra.InfiniteSum.Ring",
    "Mathlib.Algebra.Group.Support", "Mathlib.Data.Set.Finite.Basic",
    "Mathlib.Logic.Function.Iterate", "Mathlib.Tactic.FieldSimp",
)

# Exact names for the queries already present in the fragments.
EMBEDDED = {
    "": ("sound", "Paper.accepted", "Paper.refuted"),
    "Rays": ("sound",),
    "Sectors": (
        "sound", "Local.accepted", "Local.acceptedRev", "Local.bounds", "glue",
        "lower_sound", "monotone_zero", "sharp", "step_iff",
    ),
    "Center": ("sound", "glue", "lower_sound", "step_iff", "sharp"),
    "Transfer": (
        "selectMax_subst", "linear_subst", "quadratic_subst", "endpointDelta_eq",
        "sideQuad_subst", "endpoint_gap", "endpoint_transfer",
    ),
    "Join": (
        "positive_ternary", "positive_delta", "positive_check", "positive_certify",
        "positive_sharp", "zero_ternary", "stationary", "zero_delta", "zero_check",
        "zero_certify", "zero_sharp",
    ),
    "Pick": (
        "best_valid", "best_slope", "coefficient_bounds", "check", "select_vertex",
        "select_valid", "select_slope", "dominates", "lower", "diagonal", "one_le_M", "positive",
    ),
    "Classify": (
        "lower_of_nonpos", "monotone_of_nonpos", "spec", "spec_of_eq", "unsupported_iff",
        "negative_iff", "positive_iff", "unlimited_iff", "positive_or_negative",
    ),
    "Language": (
        "Resolved.diagonal", "Resolved.consistency_iff", "signedSquare_samples",
        "AtomLine.comparable", "Atom.lines", "Linear.lines", "Quadratic.forms", "Quadratic.resolved",
    ),
    "Discover": (
        "spec", "spec_of_eq", "unsupported_iff", "unlimited", "finite_of_eq", "resolved_of_finite",
        "step_iff", "counterexample", "radius_unique", "samples_iff", "of_samples",
        "of_consistent", "of_quadratic", "burgers_unsupported_iff", "accepted_iff",
        "accepts_iff", "burgers_invalid_iff", "burgers_spec",
    ),
    "Fan": (
        "axisHat_linear", "diagonalHat_atom", "compile_mem", "compile_resolved",
        "linear_axisHat", "linear_diagonalHat", "quadratic_compile", "eval_compile",
        "sample_checks", "cover", "represent", "Table.ext", "sampleFlux_compile",
        "samples_eq_sampleFlux", "sampleFlux_congr", "eval_compile_iff", "eval_compile_samples",
        "resolved_coneQuadratic", "normalize_mem", "normalize_compile", "normalize_idempotent",
        "eval_normalize_of_coneQuadratic", "eval_normalize", "H_normalize",
        "monotoneUnderCFL_normalize_iff", "sampleFlux_eq_iff",
    ),
    "Text": ("Tree.correct", "parse_spell", "sound"),
    "File": ("sound",),
    "Decode": (
        "layout_true", "disjoint", "extract_layout", "decode_iff", "delete_layout", "decode_delete",
    ),
    "Pipeline": (
        "certified_iff", "success_iff", "malformed_iff", "unsupported_iff", "inconsistent_iff",
        "sound", "delete", "delete_layout",
    ),
    "UnitRadius": UNIT["REPORTS"],
    "Envelope": SHOCK["ENVELOPE"],
    "Primitive": TRANSFER["PRIMITIVE"],
    "Primitive.Converse": (
        "D_valley", "D_peak", "valley_finite", "peak_finite", "valley_admissible",
        "peak_admissible", "flux_le", "cost_iff_flux", "peak_bound", "valley_away",
        "valley_corner", "flux_of_tests", "cost_iff_tests", "cost_iff_finite",
        "cost_iff_preserves", "cost_iff_iterates",
    ),
    "Primitive.Cumulative": (
        "D_P", "Q_eq", "summable_S", "mass_S", "P_S", "summable_g", "iterate",
        "cost_iff_prefix", "flux_iff_prefix", "flux_iff_evolution",
    ),
}
EXTRA = {
    "": TRANSFER["EXTRA"],
    "Rigidity": SHOCK["RIGIDITY"],
    "Shock": SHOCK["SHOCK"],
    "Primitive.Transfer": TRANSFER["TRANSFER"],
    "Primitive.Certified": (
        "Solver", "decoded_solver", "Stable", "prefix_peak", "PeakErased", "Solver.evolution",
        "Solver.corner", "Solver.eq_lower_iff", "Solver.stable_of_lt", "Solver.endpoint_peak",
        "Solver.lt_iff_stable", "certified_file",
    ),
}


def names(groups):
    for namespace, declarations in groups.items():
        prefix = f"NumSpec.{namespace}." if namespace else "NumSpec."
        for name in declarations:
            yield prefix + name


def module():
    imports = dict.fromkeys(f"import {name}" for name in IMPORTS)
    body = []
    for line in DISCOVER["source"](FILES).splitlines():
        if line.startswith("import "):
            imports[line] = None
        else:
            body.append(line)
    queries = [f"#print axioms {name}" for name in names(EXTRA)]
    return "\n".join([*imports, *body, *queries])


def check_reports(output):
    expected = {*names(EMBEDDED), *names(EXTRA)}
    for line in output.splitlines():
        match = DISCOVER["REPORT"].fullmatch(line)
        if not match or match[1] not in expected:
            sys.exit(f"Unexpected Lean output: {line}")
        expected.remove(match[1])
        if match[2] and not set(match[2].split(", ")) <= DISCOVER["AXIOMS"]:
            sys.exit(f"Unexpected Lean axioms: {line}")
    if expected:
        sys.exit(f"Missing axiom reports: {sorted(expected)}")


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
    check_reports(run.stdout)


if __name__ == "__main__":
    main()
