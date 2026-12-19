"""Check the enumerated CFL history proof and the exact combined Lean output."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
LIMIT = runpy.run_path(str(BASE / "rational-limit/replay.py"))
PLATEAU = runpy.run_path(str(BASE / "rational-plateau/replay.py"))
LEAN = LIMIT["LEAN"]
STANDARD = "depends on axioms: [propext, Classical.choice, Quot.sound]"
REDUCED = "depends on axioms: [propext, Quot.sound]"
HISTORY = tuple(
    (f"NumSpec.Edge.Plateau.{name}", STANDARD)
    for name in ("value", "finite_history", "history_radii", "no_sound_signal")
)


def inventory():
    limit = tuple((name, LIMIT["SMALLER"].get(name, STANDARD))
                  for name in LIMIT["report_names"]())
    plateau = PLATEAU["NEW_REPORTS"]
    reports = limit + plateau
    if (len(limit) != 61 or len(plateau) != 9 or len(dict(reports + HISTORY)) != 74
            or LIMIT["STANDARD"] != STANDARD or PLATEAU["STANDARD"] != STANDARD
            or plateau[:2] != (("NumSpec.Edge.Plateau.base", REDUCED),
                               ("NumSpec.Edge.Plateau.perturbed", REDUCED))
            or any(report != STANDARD for _, report in plateau[2:])):
        sys.exit("Unexpected axiom inventory.")

    optimum = LIMIT["REFINE"]["OPT"]
    if (PLATEAU["FRAGMENTS"] != optimum["FRAGMENTS"] + ("Plateau",)
            or PLATEAU["OPTIMUM"] != optimum["OPTIMUM"]
            or len(LIMIT["EXAMPLES"]) != 9 or len(PLATEAU["NEW_EXAMPLES"]) != 4
            or PLATEAU["EXAMPLES"] != LIMIT["EXAMPLES"][:4]):
        sys.exit("Unexpected shared optimum prefix or evaluations.")
    fragments = optimum["FRAGMENTS"] + ("Refine", "Real", "Limit", "Plateau", "History")
    return fragments, reports, LIMIT["EXAMPLES"] + PLATEAU["NEW_EXAMPLES"]


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    fragments, reports, examples = inventory()
    sources = [BASE / "Checker.lean"] + [
        BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in fragments
    ]
    # Checker emits the first three reports itself.
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in sources),
        *(f"#print axioms {name}" for name, _ in reports[3:]),
        "open NumSpec NumSpec.Edge",
        *(f"#eval (levelOptimum {args}).map Prod.fst" for args, _ in examples),
        *(f"#print axioms {name}" for name, _ in HISTORY),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    expected = "".join(f"'{name}' {report}\n" for name, report in reports)
    expected += "".join(f"{result}\n" for _, result in examples)
    expected += "".join(f"'{name}' {report}\n" for name, report in HISTORY)
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
