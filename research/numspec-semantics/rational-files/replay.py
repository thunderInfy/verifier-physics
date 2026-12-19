"""Replay the literal file decisions and the unique accepted export in one module."""

from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
OUTCOMES = runpy.run_path(str(HERE.parent / "rational-outcomes/replay.py"))
RESCALING = runpy.run_path(str(HERE.parent / "rational-rescaling/replay.py"))
ROUNDTRIP = OUTCOMES["ROUNDTRIP"]
EXPORT = ROUNDTRIP["EXPORT"]
REPORTS = ROUNDTRIP["COMPACT"]["CENTER"]["PRODUCER"]["standard"](f"NumSpec.Edge.{name}" for name in (
    "lateFile_reject_bounds",
    "halfFile_export_exact",
    "lateFile_earlier_unique_export",
))
CASES = (
    ("let run := replayPair [49, 47, 50]\n"
     "  (run halfFileBytes, run (exportCodes (1/2)))",
     "(some (1 / 2, 12, true, 31), some (1 / 2, 12, true, 31))"),
    ("(replayPair [49, 47, 50] lateFileBytes).map fun (_, n, _, calls) =>\n"
     "  let d := (levels (n - 1)).dedup.length\n"
     "  let cap := 1 + d * (d - 1)\n"
     "  (d, cap, decide (1 < calls ∧ calls ≤ cap))",
     "some (12, 133, true)"),
)


def replay() -> tuple[bytes, bytes]:
    common, transcript = ROUNDTRIP["replay"]()
    module, expected = OUTCOMES["replay"]()
    scaled, output = RESCALING["replay"]()
    for source, results in ((module, expected), (scaled, output)):
        if not source.startswith(common) or not results.startswith(transcript):
            sys.exit("Inconsistent round-trip module or expected output.")

    module += scaled[len(common):]
    expected += output[len(transcript):]
    OUTCOMES["check_inventory"](module, 379, 194)

    source = (HERE / "Files.lean").read_text(encoding="utf-8")
    suffix, results = ROUNDTRIP["stage"](source, REPORTS, CASES)
    module += suffix
    if (module.count(b"def halfFileBytes :") != 1
            or module.count(b"def NumSpec.Edge.lateFileBytes :") != 1):
        sys.exit("Expected one definition for each fixture.")
    OUTCOMES["check_inventory"](module, 382, 196)
    return module, expected + results


def main():
    module, expected = replay()
    try:
        env = EXPORT["lean_env"]()
    except EXPORT["ExportError"] as exc:
        sys.exit(str(exc))
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=EXPORT["LEAN"], env=env,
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
