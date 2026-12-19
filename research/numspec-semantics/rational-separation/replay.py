"""Check both bisection costs against the linear misses in one Lean transcript."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
TRACE = runpy.run_path(str(BASE / "rational-trace-cost/replay.py"))
LINEAR = runpy.run_path(str(BASE / "rational-linear-cost/replay.py"))
LEAN = TRACE["LEAN"]
NEW = (
    "LocalCheckSeparation", "separation_pow",
    "local_check_separation", "local_check_separation_near",
)


def sources():
    paths = TRACE["sources"]() + (
        BASE / "rational-miss/Miss.lean",
        BASE / "rational-linear-cost/LinearCost.lean",
        HERE / "Separation.lean",
    )
    if len(paths) != 40 or len(set(paths)) != len(paths):
        sys.exit("Unexpected source inventory.")
    return paths


def reports():
    names, expected = TRACE["reports"]()
    shared = LINEAR["CHECKER"] + LINEAR["COMPLETE"] + tuple(
        f"NumSpec.Edge.{name}" for name in LINEAR["MISS"][:-4] + LINEAR["ENCODING"]
    )
    if any(name not in names or LINEAR["report"](name) not in expected for name in shared):
        sys.exit("Inconsistent shared axiom reports.")
    extra = tuple(f"NumSpec.Edge.{name}" for name in LINEAR["MISS"][-4:] + LINEAR["LINEAR"])
    names += extra
    expected += "".join(LINEAR["report"](name) for name in extra)
    new = tuple(f"NumSpec.Edge.{name}" for name in NEW)
    if len(names) != 184 or len(set(names + new)) != 188:
        sys.exit("Unexpected axiom inventory.")
    return names, expected, new


def evaluations():
    cases = TRACE["evaluations"]()
    if any(case not in cases for case in LINEAR["EVALS"][:-3]):
        sys.exit("Inconsistent shared evaluations.")
    cases += LINEAR["EVALS"][-3:]
    if len(cases) != 61 or len(dict(cases)) != len(cases):
        sys.exit("Unexpected evaluation inventory.")
    return cases


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    names, expected, new = reports()
    cases = evaluations()
    # Checker prints the first three reports.
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in sources()),
        *(f"#print axioms {name}" for name in names[3:]),
        "open NumSpec NumSpec.Edge",
        *(f"#eval {expr}" for expr, _ in cases),
        *(f"#print axioms {name}" for name in new),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    expected += "".join(f"{result}\n" for _, result in cases)
    for name in new:
        prefix = "_private._stdin.0." if name.endswith(".separation_pow") else ""
        expected += f"'{prefix}{name}' {TRACE['STANDARD']}\n"
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
