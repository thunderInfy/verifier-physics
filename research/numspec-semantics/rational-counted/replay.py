"""Replay the quadratic search, counted search and fixed probe schedules."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
QUADRATIC = runpy.run_path(str(BASE / "rational-quadratic/replay.py"))
LEAN = QUADRATIC["LEAN"]
STANDARD = QUADRATIC["STANDARD"]
FRAGMENTS = (
    "Complete", "Edge", "Search", "Pairs", "Scores", "Shortlist", "Adjacent",
    "Quadratic", "Counted",
)
COUNTED = (
    "countList", "countSteps", "searchCounted", "scheduleChecks",
    "countList_fst", "searchCounted_fst", "countList_append", "countSteps_flat",
    "searchCounted_exact", "searchCounted_bound",
)
PRIVATE = {"countList", "countSteps", "countList_fst", "countList_append", "countSteps_flat"}
EVALS = (
    ("(searchCounted Paper.spec []).2", "0"),
    ("(searchCounted Paper.spec [1, 1, 1]).2", "0"),
    ("(searchCounted Paper.spec [-2/5, 2/5]).2", "6"),
    ("(searchCounted Paper.spec [-2/5, 2/5, 1/2]).2", "13"),
    ("(searchCounted ⟨.scale (-1) .L, 1⟩ [0, 1, 2]).2", "1"),
    ("scheduleChecks Paper.spec (List.range 13)", "619"),
    ("scheduleChecks Paper.spec [1, 2, 4, 8, 16, 12, 10, 11]", "483"),
    ("scheduleChecks Paper.spec [20, 12, 8, 10, 11]", "487"),
)


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    checker = tuple((name, STANDARD) for name in QUADRATIC["CHECKER"])
    inherited = QUADRATIC["REPORTS"]
    reports = inherited + tuple((f"NumSpec.Edge.{name}", STANDARD) for name in COUNTED)
    if len(checker + inherited) != 35 or len(dict(checker + reports)) != 45:
        sys.exit("Unexpected axiom inventory.")
    sources = [BASE / "Checker.lean"] + [
        BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in FRAGMENTS
    ]
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in sources),
        *(f"#print axioms {name}" for name, _ in reports),
        "open NumSpec NumSpec.Edge",
        *(f"#eval {expr}" for expr, _ in EVALS),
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
    expected += "".join(f"{result}\n" for _, result in EVALS)
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
