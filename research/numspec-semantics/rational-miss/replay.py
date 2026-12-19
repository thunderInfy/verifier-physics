"""Replay the counted search and check the exact cost of a miss."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
COUNTED = runpy.run_path(str(BASE / "rational-counted/replay.py"))
QUADRATIC = COUNTED["QUADRATIC"]
LEAN = COUNTED["LEAN"]
STANDARD = COUNTED["STANDARD"]
HELPERS = ("miss_countList_length", "miss_strict_succ", "miss_strict_length")
PRIVATE = COUNTED["PRIVATE"].union(HELPERS)
MISSES = (
    ("levels 11", 6, 165),
    ("[1, 1, 1]", 1, 0),
    ("[]", 0, 0),
)


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    checker = tuple((name, STANDARD) for name in QUADRATIC["CHECKER"])
    inherited = QUADRATIC["REPORTS"] + tuple(
        (f"NumSpec.Edge.{name}", STANDARD) for name in COUNTED["COUNTED"]
    )
    reports = inherited + tuple(
        (f"NumSpec.Edge.{name}", STANDARD) for name in HELPERS + ("searchCounted_miss",)
    )
    if len(checker + inherited) != 45 or len(dict(checker + reports)) != 49:
        sys.exit("Unexpected axiom inventory.")
    evals = COUNTED["EVALS"] + tuple(
        (
            f"let xs : List ℚ := {xs}\n"
            "      ((searchQuadratic Paper.spec xs).isNone, xs.toFinset.card, "
            "(searchCounted Paper.spec xs).2)",
            f"(true, {distinct}, {calls})",
        )
        for xs, distinct, calls in MISSES
    )
    sources = [BASE / "Checker.lean"] + [
        BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in COUNTED["FRAGMENTS"]
    ] + [HERE / "Miss.lean"]
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in sources),
        *(f"#print axioms {name}" for name, _ in reports),
        "open NumSpec NumSpec.Edge",
        *(f"#eval {expr}" for expr, _ in evals),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    expected = ""
    for name, report in checker + reports:
        prefix = "_private._stdin.0." if name.split(".")[-1] in PRIVATE else ""
        expected += f"'{prefix}{name}' {report}\n"
    expected += "".join(f"{result}\n" for _, result in evals)
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
