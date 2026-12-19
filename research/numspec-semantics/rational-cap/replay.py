"""Replay the signed span proof and check the complete ordered Lean output."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

BASE = Path(__file__).resolve().parent.parent
LEAST = runpy.run_path(str(BASE / "rational-least/replay.py"))
LEAN = LEAST["LEAN"]
STANDARD = LEAST["STANDARD"]
SMALLER = LEAST["SMALLER"]
HELPERS = (
    "span_increment", "capStates", "cap_cover", "cap_bounds", "cap_span",
    "capWitness", "cap_failure",
)
PRIVATE = LEAST["PRIVATE"] + tuple(f"NumSpec.Edge.{name}" for name in HELPERS)
CAP = (
    "SignedSpan", "span_increment", "local_span_safe", "capStates", "cap_cover",
    "cap_bounds", "cap_span", "capWitness", "cap_failure", "local_cap_iff", "localLeast_cap_iff",
)
CONTROLS = (
    ("decide ((-4/7 : ℚ) ∈ levels 64)", "true"),
    ("decide ((4/7 : ℚ) ∈ levels 64)", "false"),
    ("check ⟨Paper.localFlux, 8/23⟩ (capWitness (8/23))", "false"),
    ("check ⟨Paper.localFlux, 7/20⟩ (capWitness (7/20))", "true"),
)


def report_names():
    inherited = LEAST["report_names"]()
    reports = inherited + tuple(f"NumSpec.Edge.{name}" for name in CAP)
    if (len(inherited) != 110 or len(reports) != 121 or len(set(reports)) != 121
            or len(PRIVATE) != 9 or not set(PRIVATE) <= set(reports)):
        sys.exit("Unexpected axiom inventory.")
    return reports


def evaluations():
    inherited = LEAST["evaluations"]()
    cases = inherited + CONTROLS
    if len(inherited) != 21 or len(cases) != 25 or len(dict(cases)) != 25:
        sys.exit("Unexpected evaluation inventory.")
    return cases


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    reports = report_names()
    cases = evaluations()
    common = LEAST["MODULUS"]["LIMIT"]["REFINE"]["OPT"]["FRAGMENTS"]
    if LEAST["FIRST"]["GAP"]["FRAGMENTS"] != common + ("Strict", "Three", "Gap"):
        sys.exit("Unexpected shared fragments.")
    fragments = common + (
        "Refine", "Real", "Limit", "Strict", "Three", "Gap", "Modulus",
        "Spacing", "Height", "First", "Least", "Cap",
    )
    if len(fragments) != len(set(fragments)):
        sys.exit("Duplicate fragment.")
    sources = [BASE / "Checker.lean"] + [
        BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in fragments
    ]
    # Checker prints the first three reports.
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in sources),
        *(f"#print axioms {name}" for name in reports[3:]),
        "open NumSpec NumSpec.Edge",
        *(f"#eval {expr}" for expr, _ in cases),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    # Lean reports private declarations under their internal stdin names.
    expected = "".join(
        f"'{('_private._stdin.0.' if name in PRIVATE else '')}{name}' {SMALLER.get(name, STANDARD)}\n"
        for name in reports
    )
    expected += "".join(f"{result}\n" for _, result in cases)
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
