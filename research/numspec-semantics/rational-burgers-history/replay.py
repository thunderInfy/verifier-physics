"""Check the combined Burgers history module and its exact Lean output."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
HISTORY = runpy.run_path(str(BASE / "rational-history/replay.py"))
ATTAINMENT = runpy.run_path(str(BASE / "rational-attainment/replay.py"))
LEAN = HISTORY["LEAN"]
STANDARD = "depends on axioms: [propext, Classical.choice, Quot.sound]"
REDUCED = "depends on axioms: [propext, Quot.sound]"
SMALLER = {
    "NumSpec.Edge.bestPairs": "does not depend on any axioms",
    "NumSpec.Edge.bestPairs_length": "does not depend on any axioms",
    "NumSpec.Edge.bestPairs_mem": "depends on axioms: [propext]",
    "NumSpec.Edge.blockMin": "does not depend on any axioms",
    "NumSpec.Edge.Plateau.base": REDUCED,
    "NumSpec.Edge.Plateau.perturbed": REDUCED,
}
BURGERS = (
    "G_K", "eval_G_K", "consistent_G_K", "homogeneous_G_K", "agree_ray",
    "monotoneUnderCFL_G_K_iff", "history_radii", "holdsOn_G_K_iff",
    "levelOptimum_eq_zero", "finite_agreement", "finite_history", "no_sound_signal",
)
EXAMPLES = (
    ("(Attainment.G_K 2) [0, 1/2, 1, -1]", "some 1"),
    ("(Attainment.G_K 2) [0, 1/2, 1, -1, 3]", "some 0"),
)


def inventory():
    fragments, inherited, examples = HISTORY["inventory"]()
    history = inherited + HISTORY["HISTORY"]
    optimum = ATTAINMENT["OPTIMUM"]
    attainment = ATTAINMENT["ATTAINMENT"]
    reports = history + tuple(
        (f"NumSpec.Edge.Attainment.{name}", STANDARD) for name in attainment + BURGERS
    )
    if (len(history) != 74 or len(attainment) != 11 or len(reports) != 97
            or len(dict(reports)) != len(reports) or not SMALLER.keys() <= dict(reports).keys()
            or any(report != SMALLER.get(name, STANDARD) for name, report in reports)
            or ATTAINMENT["STANDARD"] != STANDARD or ATTAINMENT["LEAN"] != LEAN
            or optimum["FRAGMENTS"] != HISTORY["LIMIT"]["REFINE"]["OPT"]["FRAGMENTS"]
            or optimum["OPTIMUM"] != HISTORY["LIMIT"]["REFINE"]["OPT"]["OPTIMUM"]
            or len(examples) != 13 or len(ATTAINMENT["EXAMPLES"]) != 5
            or ATTAINMENT["EXAMPLES"][:4] != examples[:4]):
        sys.exit("Unexpected replay inventory.")
    return fragments + ("Attainment",), reports, examples + ATTAINMENT["EXAMPLES"][4:] + EXAMPLES


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    fragments, reports, examples = inventory()
    sources = [BASE / "Checker.lean"] + [
        BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in fragments
    ] + [HERE / "BurgersHistory.lean"]
    # Checker emits the first three reports itself.
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in sources),
        *(f"#print axioms {name}" for name, _ in reports[3:]),
        "open NumSpec NumSpec.Edge",
        *(f"#eval (levelOptimum {args}).map Prod.fst" for args, _ in examples),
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
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
