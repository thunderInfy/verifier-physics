"""Replay inverse synthesis with the pinned, prebuilt Lean libraries."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RIGIDITY = HERE.parent
DISCOVER = runpy.run_path(str(RIGIDITY.parent / "discover" / "replay.py"))
JOINT = runpy.run_path(str(RIGIDITY / "joint" / "replay.py"))
LEAN = DISCOVER["LEAN"]

# The discovery core already prints these reports, including Checker.lean.
CORE_REPORTS = {
    "NumSpec": "sound Paper.accepted Paper.refuted",
    "NumSpec.Rays": "sound",
    "NumSpec.Sectors": (
        "sound Local.accepted Local.acceptedRev Local.bounds glue "
        "lower_sound monotone_zero sharp step_iff"
    ),
    "NumSpec.Center": "sound glue lower_sound step_iff sharp",
    "NumSpec.Transfer": (
        "selectMax_subst linear_subst quadratic_subst endpointDelta_eq "
        "sideQuad_subst endpoint_gap endpoint_transfer"
    ),
    "NumSpec.Join": (
        "positive_ternary positive_delta positive_check positive_certify positive_sharp "
        "zero_ternary stationary zero_delta zero_check zero_certify zero_sharp"
    ),
    "NumSpec.Pick": (
        "best_valid best_slope coefficient_bounds check select_vertex select_valid "
        "select_slope dominates lower diagonal one_le_M positive"
    ),
    "NumSpec.Classify": (
        "lower_of_nonpos monotone_of_nonpos spec spec_of_eq unsupported_iff negative_iff "
        "positive_iff unlimited_iff positive_or_negative"
    ),
    "NumSpec.Language": (
        "Resolved.diagonal Resolved.consistency_iff signedSquare_samples "
        "AtomLine.comparable Atom.lines Linear.lines Quadratic.forms Quadratic.resolved"
    ),
    "NumSpec.Discover": (
        "spec spec_of_eq unsupported_iff unlimited finite_of_eq resolved_of_finite "
        "step_iff counterexample radius_unique samples_iff of_samples of_consistent "
        "of_quadratic burgers_unsupported_iff accepted_iff accepts_iff burgers_invalid_iff "
        "burgers_spec"
    ),
}
RESULTS = (
    "compile_quadratic",
    "eval_compile",
    "matches_iff_values",
    "observe_iff",
    "upper_bound",
    "synthesize_complete",
    "synthesize_sound",
    "rejected_iff",
    "Examples.local_observations",
    "Examples.local_defects",
    "Examples.local_third",
    "Examples.synthesized_half",
    "Examples.rejected_sample",
)


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    if not env.get("LEAN_PATH"):
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Prebuild the pinned Lean dependencies or supply LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))

    names = [f"NumSpec.Rigidity.{name}" for name in JOINT["BASE"]["RESULTS"]]
    names.extend(f"NumSpec.Rigidity.Sharp.{name}" for name in JOINT["SHARP"]["RESULTS"])
    names.extend(f"NumSpec.Rigidity.Joint.{name}" for name in JOINT["RESULTS"])
    names.extend(f"NumSpec.Rigidity.Inverse.{name}" for name in RESULTS)
    module = "\n".join([
        DISCOVER["source"](DISCOVER["CORE"]),
        (RIGIDITY / "Rigidity.lean").read_text(encoding="utf-8"),
        (RIGIDITY / "sharp" / "Sharp.lean").read_text(encoding="utf-8"),
        (RIGIDITY / "joint" / "Joint.lean").read_text(encoding="utf-8"),
        (HERE / "Inverse.lean").read_text(encoding="utf-8"),
        *(f"#print axioms {name}" for name in names),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)

    expected = {f"{ns}.{name}" for ns, group in CORE_REPORTS.items() for name in group.split()}
    expected.update(names)
    for line in run.stdout.splitlines():
        match = DISCOVER["REPORT"].fullmatch(line)
        if not match or match[1] not in expected:
            sys.exit(f"Unexpected Lean output: {line}")
        expected.remove(match[1])
        if match[2] and not set(match[2].split(", ")) <= DISCOVER["AXIOMS"]:
            sys.exit(f"Unexpected axioms: {line}")
    if expected:
        sys.exit(f"Missing axiom reports: {sorted(expected)}")


if __name__ == "__main__":
    main()
