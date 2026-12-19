"""Check the finite table and raw compact acceptance in one offline Lean module."""

from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
TABLE = runpy.run_path(str(HERE.parent / "rational-table/replay.py"))
ROUNDTRIP = TABLE["ROUNDTRIP"]
EXPORT = TABLE["EXPORT"]
check_inventory = TABLE["check_inventory"]
REPORTS = TABLE["FAIL"]["PRODUCER"]["standard"](f"NumSpec.Edge.{name}" for name in (
    "replayPair_table_iff",
    "replayPair_export_table_iff",
    "replayPair_file_table_iff",
    "replayPair_accept_le",
    "replayPair_export_15_43",
    "replayPair_accept_isGreatest",
))
CASES = (
    ("(localTable (15/43), replayPair [49, 53, 47, 52, 51] (exportCodes (15/43)))",
     "(some (62, 1191), some (15 / 43, 62, true, 1191))"),
    ("(localTable (1/2), replayPair [49, 47, 50] lateFileBytes)",
     "(some (12, 31), some (1 / 2, 24, false, 14))"),
)


def replay() -> tuple[bytes, bytes]:
    module, expected = TABLE["replay"]()
    source = (HERE / "TableReplay.lean").read_text(encoding="utf-8")
    suffix, results = ROUNDTRIP["stage"](source, REPORTS, CASES)
    module += suffix
    check_inventory(module, 417, 214)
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
