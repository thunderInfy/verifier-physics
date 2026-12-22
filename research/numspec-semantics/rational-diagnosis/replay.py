"""Check the diagnosis proofs and the ordered raw replay outcomes offline."""

from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
FILES = runpy.run_path(str(HERE.parent / "rational-files/replay.py"))
ROUNDTRIP = FILES["ROUNDTRIP"]
EXPORT = FILES["EXPORT"]
PRODUCER = ROUNDTRIP["COMPACT"]["CENTER"]["PRODUCER"]
REPORTS = PRODUCER["reports"](
    (
        ("NumSpec.Edge.Diagnosis", "does not depend on any axioms"),
        ("NumSpec.Edge.Diagnosis.toBool", "depends on axioms: [propext]"),
    )
) + PRODUCER["standard"](f"NumSpec.Edge.{name}" for name in (
    "diagnoseCenter",
    "diagnoseCenter_projection",
    "diagnosePair",
    "diagnosePair_projection",
    "diagnosePair_sound",
    "diagnosePair_refutes",
))
CASES = (
    ("diagnosePair [49, 47, 50] halfFileBytes",
     "some ((1 : Rat)/2, 12, NumSpec.Edge.Diagnosis.accepted, 31)"),
    ("diagnosePair [49, 47, 50] lateFileBytes",
     "some ((1 : Rat)/2, 24, NumSpec.Edge.Diagnosis.nonminimal, 14)"),
    ("diagnosePair [49, 47, 50] (certificateBytes 13 halfWitness)",
     "some ((1 : Rat)/2, 13, NumSpec.Edge.Diagnosis.wrongDepth, 1)"),
    ("diagnosePair [49, 47, 50] (certificateBytes 13 { halfWitness with lam := 6/7 })",
     "some ((1 : Rat)/2, 13, NumSpec.Edge.Diagnosis.invalidWitness, 1)"),
    ("diagnosePair [49, 47, 50] halfFileBytes.dropLast", "none"),
    ("diagnosePair [49, 47, 51] halfFileBytes",
     "some ((1 : Rat)/3, 12, NumSpec.Edge.Diagnosis.invalidWitness, 1)"),
)


def stage(cases):
    source = (HERE / "Diagnosis.lean").read_text(encoding="utf-8")
    return ROUNDTRIP["stage"](source, REPORTS, cases)


def replay() -> tuple[bytes, bytes]:
    module, expected = FILES["replay"]()
    suffix, results = stage(CASES)
    module += suffix
    FILES["OUTCOMES"]["check_inventory"](module, 390, 202)
    return module, expected + results


def proof_replay() -> tuple[bytes, bytes]:
    checker = runpy.run_path(str(HERE.parent / "rational-roundtrip/check.py"))
    source, expected, _ = checker["proof_context"]()
    suffix, results = stage(())
    module = source.encode("utf-8") + suffix
    FILES["OUTCOMES"]["check_inventory"](module, 122, 0)
    return module, expected + results


def verify(module, expected, *, timeout=EXPORT["TIMEOUT"], synchronous=False):
    try:
        env = EXPORT["lean_env"]()
    except EXPORT["ExportError"] as exc:
        sys.exit(str(exc))
    cmd = ["lean", "-j1", "-DwarningAsError=true", "--stdin"]
    if synchronous:
        cmd.insert(-1, "-DElab.async=false")
    run = subprocess.run(
        cmd, cwd=EXPORT["LEAN"], env=env,
        input=module, capture_output=True, timeout=timeout,
    )
    sys.stdout.buffer.write(run.stdout)
    sys.stderr.buffer.write(run.stderr)
    if run.returncode:
        sys.exit(run.returncode)
    if run.stderr or run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    verify(*replay())
