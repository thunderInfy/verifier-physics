"""Check the producer trace and center call bounds in one offline Lean transcript."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
PRODUCER = runpy.run_path(str(BASE / "rational-producer/replay.py"))
CENTER = runpy.run_path(str(BASE / "rational-center-validation/replay.py"))
LEAN = PRODUCER["LEAN"]

HALVING = (
    "NumSpec.Edge.Halving.depthGap_plan",
    "NumSpec.Edge.Halving.bisect_length_ge",
)
HELPERS = (
    "NumSpec.Edge.depthGap_probe",
    "NumSpec.Edge.depthGap_length",
    "NumSpec.Edge.depthGap_schedule",
    "NumSpec.Edge.depthGap_bracket",
)
THEOREMS = (
    "NumSpec.Edge.localDirect_depth_gap",
    "NumSpec.Edge.localDirect_depth_gap_three",
)
CASES = (
    (
        "[1, 5].map fun n => Halving.bisect (fun b => decide (n ≤ b)) 0 5",
        "[(1, [2, 1]), (5, [2, 3, 4])]",
    ),
    *(
        (
            f"let c : ℚ := {c}\n"
            "      (localDirectCertificate c).map fun (n, bs, w) =>\n"
            "        let replay := checkFirstCenter c n w\n"
            "        let calls := scheduleCenter c bs\n"
            "        (n, bs, bs.length, replay, calls, calls - replay.2)",
            result,
        )
        for c, result in (
            ("1/2", "some (12, [20, 12, 8, 10, 11], 5, (true, 31), 82, 51)"),
            ("3/8", "some (35, [40, 28, 34, 37, 35], 5, (true, 343), 814, 471)"),
        )
    ),
)


def sources():
    paths = PRODUCER["sources"]() + (
        BASE / "rational-validation/Validation.lean",
        BASE / "rational-run-cost/RunCost.lean",
        BASE / "rational-replay-cost/ReplayCost.lean",
        BASE / "rational-center/Center.lean",
        BASE / "rational-center-validation/CenterValidation.lean",
        HERE / "DepthGap.lean",
    )
    if len(paths) != 48 or len(set(paths)) != 48:
        sys.exit("Unexpected source inventory.")
    return paths


def additional(inherited, items, count):
    known = dict(inherited)
    if any(key in known and known[key] != result for key, result in items):
        sys.exit("Conflicting expectations for shared checks.")
    extra = tuple(item for item in items if item[0] not in known)
    if len(extra) != count or len(dict(items)) != len(items):
        sys.exit("Unexpected check inventory.")
    return extra


def checks():
    stages = PRODUCER["checks"]()
    reports = tuple(item for axioms, _ in stages for item in axioms)
    cases = tuple(item for _, evals in stages for item in evals)
    center = CENTER["reports"]()
    private = {name for name, _ in center if name.split(".")[-1] in CENTER["PRIVATE"]}
    extra = additional(reports, PRODUCER["reports"](center, private), 35)
    examples = additional(cases, CENTER["evaluations"](), 24)
    halving = PRODUCER["reports"](
        ((name, "depends on axioms: [propext, Quot.sound]") for name in HALVING), HALVING[:1]
    )
    gap = halving + PRODUCER["standard"](HELPERS + THEOREMS, HELPERS)
    if len(dict(reports + extra + gap)) != 255 or len(dict(cases + examples + CASES)) != 103:
        sys.exit("Unexpected combined inventory.")
    return stages + ((extra, examples), (gap, CASES))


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
