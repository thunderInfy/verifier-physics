"""Replay both extensions of the file checks and diagnose the literal certificates."""

from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
DIAGNOSIS = runpy.run_path(str(HERE.parent / "rational-diagnosis/replay.py"))
AMBIGUITY = runpy.run_path(str(HERE / "replay.py"))
FILES = DIAGNOSIS["FILES"]
PRODUCER = DIAGNOSIS["PRODUCER"]
REPORTS = PRODUCER["reports"]((
    ("NumSpec.Edge.dropFileBytes", "does not depend on any axioms"),
    ("NumSpec.Edge.tieFileBytes", "does not depend on any axioms"),
    ("NumSpec.Edge.diagnosisTag", "does not depend on any axioms"),
)) + PRODUCER["standard"](f"NumSpec.Edge.{name}" for name in (
    "diagnosePair_tag",
    "diagnosePair_of_replayPair",
    "replayPair_cannot_predict_diagnosis",
    "dropFile_bytes",
    "tieFile_bytes",
    "dropFile_diagnosis",
    "tieFile_diagnosis",
    "dropFile_refutation",
))
CASES = (
    ("diagnosePair [56, 47, 50, 51] dropFileBytes",
     "some ((8 : Rat)/23, 64, NumSpec.Edge.Diagnosis.wrongDepth, 1)"),
    ("diagnosePair [56, 47, 50, 51] tieFileBytes",
     "some ((8 : Rat)/23, 64, NumSpec.Edge.Diagnosis.invalidWitness, 1)"),
)


def fixture(name):
    data = (HERE / f"{name}.json").read_bytes()
    if len(data) != 64:
        sys.exit(f"Expected a 64-byte {name} certificate.")
    literal = ", ".join(f"{byte:d}" for byte in data)
    return f"def NumSpec.Edge.{name}FileBytes : List ℕ := [{literal}]\n"


def replay() -> tuple[bytes, bytes]:
    common, transcript = FILES["replay"]()
    module, expected = common, transcript
    stage = FILES["ROUNDTRIP"]["stage"]
    for driver, name in ((DIAGNOSIS, "Diagnosis.lean"), (AMBIGUITY, "Ambiguity.lean")):
        source = (driver["HERE"] / name).read_text(encoding="utf-8")
        suffix, results = stage(source, driver["REPORTS"], driver["CASES"])
        if driver["replay"]() != (common + suffix, transcript + results):
            sys.exit(f"Inconsistent module or expected output for {name}.")
        module += suffix
        expected += results

    source = fixture("drop") + fixture("tie") + (HERE / "Distinguish.lean").read_text(encoding="utf-8")
    suffix, results = stage(source, REPORTS, CASES)
    module += suffix
    FILES["OUTCOMES"]["check_inventory"](module, 412, 206)
    return module, expected + results


if __name__ == "__main__":
    DIAGNOSIS["verify"](*replay())
