"""Replay the inherited checks and prove acceptance of the supplied file in Lean."""

from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
CENTER = runpy.run_path(str(BASE / "rational-center-producer/replay.py"))
EXPORT = runpy.run_path(str(BASE / "rational-export/export.py"))
FIXTURE = BASE / "rational-check/half.json"
STANDARD = CENTER["STANDARD"]
PURE = "does not depend on any axioms"
REPORTS = CENTER["PRODUCER"]["reports"]((
    ("NumSpec.Edge.ratChars", PURE),
    ("NumSpec.Edge.tripleChars", PURE),
    ("NumSpec.Edge.certificateBytes", PURE),
    ("NumSpec.Edge.checkCanonical", STANDARD),
    ("NumSpec.Edge.checkCanonical_iff", STANDARD),
    ("NumSpec.Edge.checkCanonical_sound", STANDARD),
    ("NumSpec.Edge.halfWitness", STANDARD),
    ("NumSpec.Edge.halfWitness_drop", STANDARD),
    ("NumSpec.Edge.halfWitness_replay", STANDARD),
    ("NumSpec.Edge.halfFileBytes", PURE),
    ("NumSpec.Edge.halfFile_accepted", STANDARD),
    ("NumSpec.Edge.halfFile_refutation", STANDARD),
    ("NumSpec.Edge.halfFile_missing_lf", STANDARD),
), {"NumSpec.Edge.ratChars", "NumSpec.Edge.tripleChars"})

FILE_PROOFS = """
theorem halfFile_accepted : checkCanonical (1/2) halfFileBytes 12 halfWitness = true := by
  rw [checkCanonical, Bool.and_eq_true, decide_eq_true_eq, halfWitness_replay]
  exact ⟨by decide +kernel, rfl⟩

theorem halfFile_refutation :
    ¬ Paper.spec.holds ∧ IsLeast {B | ¬ HoldsOn Paper.spec (levels B)} 12 :=
  checkCanonical_sound halfFile_accepted

theorem halfFile_missing_lf :
    checkCanonical (1/2) halfFileBytes.dropLast 12 halfWitness = false := by
  rw [checkCanonical, halfWitness_replay]
  decide +kernel

end NumSpec.Edge
"""


def file_proofs(data: bytes):
    if len(data) != 53:
        sys.exit("Expected a 53-byte certificate.")
    literal = ", ".join(f"{byte:d}" for byte in data)
    return f"namespace NumSpec.Edge\ndef halfFileBytes : List ℕ := [{literal}]\n" + FILE_PROOFS


def replay(data: bytes):
    proofs = file_proofs(data)
    fragments = [path.read_text(encoding="utf-8") for path in CENTER["sources"]()]
    if sum(line.startswith("example ") for src in fragments for line in src.splitlines()) != 61:
        sys.exit("Unexpected kernel example inventory.")
    module = [
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *fragments,
        "open NumSpec NumSpec.Edge",
    ]
    expected = []
    for index, (axioms, cases) in enumerate(CENTER["checks"]()):
        # Checker.lean prints the first three reports.
        start = 3 if index == 0 else 0
        module.extend(f"#print axioms {name}" for name, _ in axioms[start:])
        module.extend(f"#eval {expr}" for expr, _ in cases)
        expected.extend(result for _, result in axioms + cases)

    module.extend([(HERE / "Canonical.lean").read_text(encoding="utf-8"), proofs])
    module.extend(f"#print axioms {name}" for name, _ in REPORTS)
    expected.extend(result for _, result in REPORTS)
    return "\n".join(module).encode("utf-8"), "".join(line + "\n" for line in expected).encode("utf-8")


def main():
    module, expected = replay(FIXTURE.read_bytes())
    try:
        env = EXPORT["lean_env"]()
    except EXPORT["ExportError"] as exc:
        sys.exit(str(exc))
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=CENTER["LEAN"], env=env,
        input=module, capture_output=True, timeout=EXPORT["TIMEOUT"],
    )
    sys.stdout.buffer.write(run.stdout)
    sys.stderr.buffer.write(run.stderr)
    if run.returncode:
        sys.exit(run.returncode)
    if run.stderr or run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
