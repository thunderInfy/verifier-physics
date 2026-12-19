"""Check the exact combined transcript for both bisection traces and their costs."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
DIRECT = runpy.run_path(str(BASE / "rational-direct/replay.py"))
COUNTED = runpy.run_path(str(BASE / "rational-counted/replay.py"))
LEAN = DIRECT["LEAN"]
STANDARD = DIRECT["STANDARD"]
TRACE = ("NumSpec.Edge.scheduleChecks_bound", "NumSpec.Edge.local_trace_checks")
CASES = (
    ("(localDirect (1/2)).map fun (N, bs) => (N, bs.length, scheduleChecks Paper.spec bs)",
     "some (12, 5, 487)"),
    ("(localBisect (1/2)).map fun (N, bs) => (N, bs.length, scheduleChecks Paper.spec bs)",
     "some (12, 8, 483)"),
    ("localBudget (1/2 - 1/3)", "217"),
)


def sources():
    direct = DIRECT["sources"]()
    counted = (BASE / "Checker.lean",) + tuple(
        BASE / f"rational-{name.lower()}/{name}.lean" for name in COUNTED["FRAGMENTS"]
    )
    if direct[:9] != counted[:-1]:
        sys.exit("Unexpected shared sources.")
    paths = direct + (counted[-1], HERE / "TraceCost.lean")
    if len(paths) != 37 or len(set(paths)) != len(paths):
        sys.exit("Unexpected source inventory.")
    return paths


def reports():
    names, expected = DIRECT["reports"]()
    quadratic = COUNTED["QUADRATIC"]
    shared = tuple((name, STANDARD) for name in quadratic["CHECKER"]) + quadratic["REPORTS"]
    if (names[:35] != tuple(name for name, _ in shared)
            or expected.splitlines()[:35] != [f"'{name}' {result}" for name, result in shared]):
        sys.exit("Inconsistent shared axiom reports.")

    counted = tuple(f"NumSpec.Edge.{name}" for name in COUNTED["COUNTED"])
    names += DIRECT["DIRECT"] + counted + TRACE
    if len(names) != 177 or len(set(names)) != len(names):
        sys.exit("Unexpected axiom inventory.")
    for name in DIRECT["DIRECT"] + counted + TRACE:
        prefix = "_private._stdin.0." if name.split(".")[-1] in COUNTED["PRIVATE"] else ""
        expected += f"'{prefix}{name}' {STANDARD}\n"
    return names, expected


def evaluations():
    # Counted already evaluates the linear schedule on List.range 13.
    cases = DIRECT["evaluations"]() + DIRECT["CASES"] + COUNTED["EVALS"] + CASES
    if len(cases) != 58 or len(dict(cases)) != len(cases):
        sys.exit("Unexpected evaluation inventory.")
    return cases


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    names, expected = reports()
    cases = evaluations()
    # Checker prints the first three reports.
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in sources()),
        *(f"#print axioms {name}" for name in names[3:]),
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
    expected += "".join(f"{result}\n" for _, result in cases)
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
