"""Replay the width, cap and fit proofs in one offline Lean invocation."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
WIDTH = runpy.run_path(str(BASE / "rational-width/replay.py"))
CAP = runpy.run_path(str(BASE / "rational-cap/replay.py"))
PRODUCER = WIDTH["CENTER"]["PRODUCER"]
LEAN = WIDTH["LEAN"]
REPORTS = PRODUCER["standard"]((
    "NumSpec.Edge.checkFirstCenter_cap_lt",
    "NumSpec.Edge.localDirectCenter_fit_iff",
))
CASES = tuple(
    (
        f"(localDirectCenter ({c})).map fun (n, _, w) => "
        f"(n, checkFirstCenter ({c}) n w, decide (1 ≤ n ∧ n ≤ 64))",
        result,
    )
    for c, result in (
        ("8/23", "some (80, (true, 1893), false)"),
        ("15/43", "some (62, (true, 1191), true)"),
    )
)


def sources():
    # Reconstruct the shared prefix from the cap replay through Least.
    least = CAP["LEAST"]
    common = least["MODULUS"]["LIMIT"]["REFINE"]["OPT"]["FRAGMENTS"]
    if least["FIRST"]["GAP"]["FRAGMENTS"] != common + ("Strict", "Three", "Gap"):
        sys.exit("Unexpected shared fragments.")
    fragments = common + (
        "Refine", "Real", "Limit", "Strict", "Three", "Gap", "Modulus",
        "Spacing", "Height", "First", "Least",
    )
    shared = (BASE / "Checker.lean",) + tuple(
        BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in fragments
    )
    paths = WIDTH["sources"]() + (BASE / "rational-cap/Cap.lean", HERE / "Fit.lean")
    if paths[:24] != shared or len(paths) != len(set(paths)) or len(paths) != 52:
        sys.exit("Unexpected source inventory.")
    return paths


def checks():
    stages = WIDTH["checks"]()
    reports = PRODUCER["reports"](
        ((name, CAP["SMALLER"].get(name, CAP["STANDARD"])) for name in CAP["report_names"]()),
        CAP["PRIVATE"],
    )
    cases = CAP["evaluations"]()
    first_reports, first_cases = stages[0]
    if reports[:110] != first_reports[:110] or cases[:21] != first_cases[:21]:
        sys.exit("Inconsistent shared cap checks.")
    stages += ((reports[110:], cases[21:]), (REPORTS, CASES))
    names = [name for reports, _ in stages for name, _ in reports]
    expressions = [" ".join(expr.split()) for _, cases in stages for expr, _ in cases]
    if not (len(names) == len(set(names)) == 272
            and len(expressions) == len(set(expressions)) == 115):
        sys.exit("Unexpected or duplicate replay check.")
    return stages


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    fragments = [path.read_text(encoding="utf-8") for path in sources()]
    if sum(line.startswith("example ") for src in fragments for line in src.splitlines()) != 62:
        sys.exit("Unexpected kernel example inventory.")
    module = [
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *fragments,
        "open NumSpec NumSpec.Edge",
    ]
    expected = []
    for index, (reports, cases) in enumerate(checks()):
        # Checker.lean prints the first three reports.
        start = 3 if index == 0 else 0
        module.extend(f"#print axioms {name}" for name, _ in reports[start:])
        module.extend(f"#eval {expr}" for expr, _ in cases)
        expected.extend(result for _, result in reports + cases)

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
