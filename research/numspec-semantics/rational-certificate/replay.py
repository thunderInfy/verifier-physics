"""Replay the level and encoding proofs once, then check first-prefix certificates."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

BASE = Path(__file__).resolve().parent.parent
LEVELS = runpy.run_path(str(BASE / "rational-levels/replay.py"))
ENCODING = runpy.run_path(str(BASE / "rational-encoding/replay.py"))
LEAN = LEVELS["LEAN"]
STANDARD = "depends on axioms: [propext, Classical.choice, Quot.sound]"
EXCEPTIONS = {
    "NumSpec.Edge.bestPairs": "does not depend on any axioms",
    "NumSpec.Edge.bestPairs_length": "does not depend on any axioms",
    "NumSpec.Edge.bestPairs_mem": "depends on axioms: [propext]",
}
CERTIFICATE = (
    "witnessDepth", "witnessDepth_le_iff", "checkFirstPrefix", "checkFirstPrefix_iff",
    "exists_checkFirstPrefix_iff", "searchQuadratic_onLevels", "searchQuadratic_checkFirstPrefix",
)

# Check the actual hit, then double its states and halve its ratio.
EXAMPLES = (
    ("(searchQuadratic Paper.spec (levels 12)).map fun w => "
     "(w.lam, w.u, w.v, witnessDepth w, checkFirstPrefix Paper.spec 12 w, "
     "checkFirstPrefix Paper.spec 11 w, checkFirstPrefix Paper.spec 12 { w with lam := 0 })",
     "some (1, (1 / 3, -1 / 2, 1 / 3), (1 / 3, -1 / 3, 1 / 3), 12, true, false, false)"),
    ("let w : Witness := ⟨1/2, (2/3, -1, 2/3), (2/3, -2/3, 2/3)⟩; "
     "(check Paper.spec w, witnessDepth w, (searchQuadratic Paper.spec (levels 23)).isSome, "
     "checkFirstPrefix Paper.spec 24 w)", "(true, 24, true, false)"),
)


def report_names():
    levels = LEVELS["CHECKER"] + LEVELS["INHERITED"] + LEVELS["LEVELS"]
    shared = ENCODING["INHERITED"] + ENCODING["COMPLETE"] + ENCODING["EDGE"] + ENCODING["SEARCH"]
    names = tuple(name for name, _ in levels)
    reports = names + ENCODING["ENCODING"] + tuple(f"NumSpec.Edge.{n}" for n in CERTIFICATE)
    if (len(LEVELS["CHECKER"] + LEVELS["INHERITED"]) != 35 or len(levels) != 37
            or len(shared) != 13 or names[:13] != shared or len(ENCODING["ENCODING"]) != 3
            or any(report != EXCEPTIONS.get(name, STANDARD) for name, report in levels)
            or len(reports) != 47 or len(set(reports)) != 47):
        sys.exit("Unexpected axiom inventory.")
    return reports


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    reports = report_names()
    fragments = LEVELS["FRAGMENTS"] + ("Encoding", "Certificate")
    if (len(fragments) != 11 or len(set(fragments)) != 11
            or len(EXAMPLES) != 2 or len(dict(EXAMPLES)) != 2):
        sys.exit("Unexpected replay inventory.")
    sources = [BASE / "Checker.lean"] + [
        BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in fragments
    ]
    # Checker prints the first three reports.
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in sources),
        *(f"#print axioms {name}" for name in reports[3:]),
        "open NumSpec NumSpec.Edge",
        *(f"#eval {expr}" for expr, _ in EXAMPLES),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    expected = "".join(f"'{name}' {EXCEPTIONS.get(name, STANDARD)}\n" for name in reports)
    expected += "".join(f"{result}\n" for _, result in EXAMPLES)
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
