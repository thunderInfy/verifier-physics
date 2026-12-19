"""Check the direct producer, validation and replay costs in one offline Lean run."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
PRODUCER = runpy.run_path(str(BASE / "rational-producer/replay.py"))
REPLAY = runpy.run_path(str(BASE / "rational-replay-cost/replay.py"))
LEAN = PRODUCER["LEAN"]
CASES = tuple(
    (
        f"(localDirectCertificate ({c})).map fun (n, bs, w) =>\n"
        f"      let s : Claim := ⟨Paper.localFlux, {c}⟩\n"
        "      let b := n - 1\n"
        "      (n, (levels b).toFinset.card, checkFirstRuns s n w, "
        "scheduleRuns s bs, scheduleChecks s bs, prefixSaving b)",
        result,
    )
    for c, result in (
        ("1/3", "none"),
        ("2", "some (4, 1, (true, 1), 8, 14, 0)"),
        ("1/2", "some (12, 6, (true, 91), 260, 487, 75)"),
        ("3/8", "some (35, 19, (true, 1027), 2494, 4474, 810)"),
    )
)


def sources():
    paths = PRODUCER["sources"]() + (
        BASE / "rational-validation/Validation.lean",
        BASE / "rational-run-cost/RunCost.lean",
        BASE / "rational-replay-cost/ReplayCost.lean",
        HERE / "CertifiedCost.lean",
    )
    if len(paths) != 46 or len(set(paths)) != 46:
        sys.exit("Unexpected source inventory.")
    return paths


def checks():
    stages = PRODUCER["checks"]()
    reports = PRODUCER["reports"](
        REPLAY["reports"](), {f"NumSpec.Edge.{name}" for name in REPLAY["PRIVATE"]}
    )
    cases = REPLAY["evaluations"]()
    # Verify the shared transcript before skipping it, including private names.
    inherited_reports = {item for axioms, _ in stages for item in axioms}
    inherited_cases = {item for _, evals in stages for item in evals}
    if not (set(reports[:75]) <= inherited_reports and set(cases[:19]) <= inherited_cases):
        sys.exit("Inconsistent inherited checks.")
    stages += (
        (reports[75:83], cases[19:22]),  # Validation
        (reports[83:87], cases[22:26]),  # RunCost
        (reports[87:], cases[26:]),  # ReplayCost
        (PRODUCER["standard"](("NumSpec.Edge.localDirectCertificate_cost",)), CASES),
    )
    names = [name for axioms, _ in stages for name, _ in axioms]
    expressions = [" ".join(expr.split()) for _, evals in stages for expr, _ in evals]
    if not (len(names) == len(set(names)) == 230
            and len(expressions) == len(set(expressions)) == 91):
        sys.exit("Unexpected or duplicate replay check.")
    return stages


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    module = [
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in sources()),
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
