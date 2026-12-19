"""Check the exact direct center gap and all inherited checks in one offline run."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
CENTER = runpy.run_path(str(BASE / "rational-center-producer/replay.py"))
DEPTH = runpy.run_path(str(BASE / "rational-depth-gap/replay.py"))
SMALL = runpy.run_path(str(BASE / "rational-center-small/replay.py"))
PRODUCER = CENTER["PRODUCER"]
LEAN = CENTER["LEAN"]
HELPER = "NumSpec.Edge.bisectCached_four"
REPORTS = PRODUCER["standard"]((
    HELPER,
    "NumSpec.Edge.localDirectCenter_above_one",
    "NumSpec.Edge.scheduleCenter_above_one",
    "NumSpec.Edge.localDirectCenter_cost_above_one",
    "NumSpec.Edge.localDirectCenter_depth_gap",
    "NumSpec.Edge.localDirectCenter_gap_three",
    "NumSpec.Edge.localDirectCenter_gap_one_iff",
    "NumSpec.Edge.localDirectCenter_gap_ne_two",
), {HELPER})
CASES = tuple(
    (
        f"let c : ℚ := {c}\n"
        "      (localDirectCenter c).map fun (n, bs, w) =>\n"
        "        let replay := checkFirstCenter c n w\n"
        "        let calls := scheduleCenter c bs\n"
        "        (n, bs, w.lam, w.u, w.v, replay, calls, calls - replay.2)",
        result,
    )
    for c, result in (
        ("1/3", "none"),
        ("999/1000", "some (6, [20, 12, 8, 6, 5], 999 / 1000, "
         "(0, -1, 0), (0, -1 / 2, 0), (true, 3), 6, 3)"),
        ("1", "some (6, [20, 12, 8, 6, 5], 1, (0, -1, 0), (0, -1 / 2, 0), (true, 3), 6, 3)"),
        ("1001/1000", "some (4, [8, 4, 2, 3], 1001 / 1000, "
         "(-1, -1, -1), (-1, 0, -1), (true, 1), 2, 1)"),
    )
)


def sources():
    paths = CENTER["sources"]() + (
        DEPTH["HERE"] / "DepthGap.lean",
        SMALL["HERE"] / "CenterSmall.lean",
        HERE / "SharpGap.lean",
    )
    if len(paths) != 52 or len(set(paths)) != 52 or not set(DEPTH["sources"]()) <= set(paths):
        sys.exit("Unexpected source inventory.")
    return paths


def checks():
    stages = CENTER["checks"]()
    depth = DEPTH["checks"]()
    small = PRODUCER["reports"](
        SMALL["reports"](), {f"NumSpec.Edge.{name}" for name in SMALL["PRIVATE"]}
    )
    examples = SMALL["evaluations"]()
    # Only the final depth stage and the small prefix checks extend the transcript.
    stages += (depth[-1], (small[-5:], examples[-7:]), (REPORTS, CASES))
    reports = [item for axioms, _ in stages for item in axioms]
    cases = [item for _, evals in stages for item in evals]
    if (len(reports) != 274 or len(dict(reports)) != 274
            or len(cases) != 122 or len({" ".join(expr.split()) for expr, _ in cases}) != 122):
        sys.exit("Unexpected or duplicate replay check.")
    for axioms, evals in depth + ((small, examples),):
        if not (set(axioms) <= set(reports) and set(evals) <= set(cases)):
            sys.exit("Missing or inconsistent inherited checks.")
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
