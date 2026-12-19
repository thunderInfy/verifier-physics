"""Check direct center discovery and independent replay in one offline Lean run."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
CERTIFIED = runpy.run_path(str(BASE / "rational-certified-cost/replay.py"))
VALIDATION = runpy.run_path(str(BASE / "rational-center-validation/replay.py"))
PRODUCER = CERTIFIED["PRODUCER"]
LEAN = CERTIFIED["LEAN"]
STANDARD = PRODUCER["STANDARD"]
REPORTS = PRODUCER["reports"]((
    ("NumSpec.Edge.localDirectCenter", STANDARD),
    ("NumSpec.Edge.localDirectCenter_eq", STANDARD),
    ("NumSpec.Edge.square_extra_probe", "depends on axioms: [propext, Quot.sound]"),
    ("NumSpec.Edge.center_probe_pos", STANDARD),
    ("NumSpec.Edge.localDirectCenter_cost", STANDARD),
), {"NumSpec.Edge.square_extra_probe", "NumSpec.Edge.center_probe_pos"})
CASES = tuple(
    (
        f"(localDirectCenter ({c})).map fun (n, bs, w) =>\n"
        f"      (n, bs, checkFirstCenter ({c}) n w, scheduleCenter ({c}) bs,\n"
        f"       scheduleRuns ⟨Paper.localFlux, {c}⟩ bs)",
        result,
    )
    for c, result in (
        ("1/3", "none"),
        ("2", "some (4, [8, 4, 2, 3], (true, 1), 2, 8)"),
        ("1/2", "some (12, [20, 12, 8, 10, 11], (true, 31), 82, 260)"),
        ("3/8", "some (35, [40, 28, 34, 37, 35], (true, 343), 814, 2494)"),
    )
)


def sources():
    paths = CERTIFIED["sources"]() + (
        BASE / "rational-center/Center.lean",
        BASE / "rational-center-validation/CenterValidation.lean",
        HERE / "CenterProducer.lean",
    )
    if len(paths) != len(set(paths)) or len(paths) != 49:
        sys.exit("Unexpected source inventory.")
    return paths


def checks():
    stages = CERTIFIED["checks"]()
    reports = PRODUCER["reports"](
        VALIDATION["reports"](), {f"NumSpec.Edge.{name}" for name in VALIDATION["PRIVATE"]}
    )
    cases = VALIDATION["evaluations"]()
    # The certified transcript already includes replay cost and the strict cutoff.
    shared_reports = {item for axioms, _ in stages for item in axioms}
    shared_cases = {item for _, evals in stages for item in evals}
    if not (set(reports[:93]) <= shared_reports and set(cases[:30]) <= shared_cases):
        sys.exit("Inconsistent shared checks.")
    stages += (
        (reports[93:103], cases[30:36]),  # Center
        (reports[103:], cases[36:]),  # CenterValidation
        (REPORTS, CASES),
    )
    names = [name for axioms, _ in stages for name, _ in axioms]
    expressions = [" ".join(expr.split()) for _, evals in stages for expr, _ in evals]
    if not (len(names) == len(set(names)) == 253
            and len(expressions) == len(set(expressions)) == 108):
        sys.exit("Unexpected or duplicate replay check.")
    return stages


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    fragments = [path.read_text(encoding="utf-8") for path in sources()]
    if sum(line.startswith("example ") for src in fragments for line in src.splitlines()) != 61:
        sys.exit("Unexpected kernel example inventory.")
    module = [
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *fragments,
        "open NumSpec NumSpec.Edge",
    ]
    expected = []
    for index, (axioms, cases) in enumerate(checks()):
        # Checker already prints the first three reports.
        start = 3 if index == 0 else 0
        module.extend(f"#print axioms {name}" for name, _ in axioms[start:])
        module.extend(f"#eval {expr}" for expr, _ in cases)
        expected.extend(result for _, result in axioms + cases)

    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input="\n".join(module), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    if run.stdout != "".join(f"{result}\n" for result in expected):
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
