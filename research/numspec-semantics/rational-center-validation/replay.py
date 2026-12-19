"""Check center validation and the inherited proofs in one offline Lean transcript."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
REPLAY = runpy.run_path(str(BASE / "rational-replay-cost/replay.py"))
CENTER = runpy.run_path(str(BASE / "rational-center/replay.py"))
STRICT = CENTER["STRICT"]
LEAN = REPLAY["LEAN"]
STANDARD = REPLAY["STANDARD"]
HELPERS = ("scheduleCenter_le", "centerSteps_pos")
PRIVATE = REPLAY["PRIVATE"].union(CENTER["PRIVATE"], HELPERS)
VALIDATION = (
    "checkFirstCenter", "checkFirstCenter_fst", "checkFirstCenter_le",
    "checkFirstCenter_exact", "scheduleCenter", *HELPERS, "checkFirstCenter_schedule",
)


def reports():
    inherited = REPLAY["reports"]()
    cutoff = (("NumSpec.Edge.local_cutoff_strict", STANDARD),)
    shared = tuple((name, STANDARD) for name in STRICT["CHECKER"])
    if (len(shared) != 3 or inherited[:35] != shared + STRICT["REPORTS"][:-1]
            or STRICT["REPORTS"][-1:] != cutoff):
        sys.exit("Unexpected strict dependencies.")
    inherited += cutoff + tuple((f"NumSpec.Edge.{name}", STANDARD) for name in CENTER["CENTER"])
    inventory = inherited + tuple((f"NumSpec.Edge.{name}", STANDARD) for name in VALIDATION)
    if len(inherited) != 103 or len(inventory) != 111 or len(dict(inventory)) != 111:
        sys.exit("Unexpected axiom inventory.")
    return inventory


def evaluations():
    inherited = REPLAY["evaluations"]() + CENTER["EVALS"]
    examples = (
        (
            "(searchCenter (1/2) (levels 12)).1.map fun w =>\n"
            "        (checkFirstCenter (1/2) 12 w, checkFirstRuns Paper.spec 12 w)",
            "some ((true, 31), true, 91)",
        ),
        (
            "(searchCenter (1/2) (levels 12)).1.map fun w =>\n"
            "        (checkFirstCenter (1/2) 11 w, checkFirstCenter (1/2) 12 { w with lam := 0 })",
            "some ((false, 1), false, 1)",
        ),
        (
            "let w : Witness := ⟨1/2, (2/3, -1, 2/3), (2/3, -2/3, 2/3)⟩\n"
            "      (check Paper.spec w, witnessDepth w, checkFirstCenter (1/2) 24 w, "
            "checkFirstRuns Paper.spec 24 w)",
            "(true, 24, (false, 14), false, 50)",
        ),
        (
            "let bs := [20, 12, 8, 10, 11]\n"
            "      let d := (levels 11).toFinset.card\n"
            "      let calls := scheduleCenter (1/2) bs\n"
            "      (calls, calls + (levels 12).toFinset.card + 2*d*(d-1), scheduleRuns Paper.spec bs)",
            "(82, 149, 260)",
        ),
        (
            "let bs := [11, 12, 11]\n"
            "      (scheduleCenter (1/2) bs, scheduleRuns Paper.spec bs)",
            "(68, 209)",
        ),
        (
            "(searchCenter 2 (levels 4)).1.map fun w =>\n"
            "        let s : Claim := ⟨Paper.localFlux, 2⟩\n"
            "        ((levels 3).toFinset.card, checkFirstCenter 2 4 w, checkFirstRuns s 4 w, "
            "scheduleCenter 2 [4, 3], scheduleRuns s [4, 3])",
            "some (1, (true, 1), (true, 1), 1, 3)",
        ),
        (
            "let w : Witness := ⟨2, (-1, -1, 0), (0, 0, 0)⟩\n"
            "      (checkFirstPrefix ⟨Paper.localFlux, 2⟩ 4 w, checkFirstCenter 2 4 w)",
            "(true, true, 1)",
        ),
    )
    evals = inherited + examples
    if len(inherited) != 36 or len(evals) != 43 or len(dict(evals)) != 43:
        sys.exit("Unexpected evaluation inventory.")
    return evals


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    inventory = reports()
    evals = evaluations()
    fragments = REPLAY["VALIDATION"]["COUNTED"]["FRAGMENTS"] + (
        "Miss", "Runs", "Levels", "Encoding", "Certificate", "Validation",
    )
    sources = [BASE / "Checker.lean"] + [
        BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in fragments
    ] + [
        REPLAY["COST"]["HERE"] / "RunCost.lean",
        REPLAY["HERE"] / "ReplayCost.lean",
        STRICT["HERE"] / "Strict.lean",
        CENTER["HERE"] / "Center.lean",
        HERE / "CenterValidation.lean",
    ]
    if len(sources) != 21 or len(set(sources)) != 21:
        sys.exit("Unexpected source inventory.")
    # Checker prints the first three reports.
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in sources),
        *(f"#print axioms {name}" for name, _ in inventory[3:]),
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
    for name, report in inventory:
        prefix = "_private._stdin.0." if name.split(".")[-1] in PRIVATE else ""
        expected += f"'{prefix}{name}' {report}\n"
    expected += "".join(f"{result}\n" for _, result in evals)
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
