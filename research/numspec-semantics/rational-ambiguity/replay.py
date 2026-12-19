"""Replay the complete file checks and the two ambiguous rejections in one module."""

from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
FILES = runpy.run_path(str(HERE.parent / "rational-files/replay.py"))
EXPORT = FILES["EXPORT"]
REPORTS = FILES["ROUNDTRIP"]["COMPACT"]["CENTER"]["PRODUCER"]["standard"](
    f"NumSpec.Edge.{name}" for name in (
        "ambiguityWitness",
        "ambiguity_admissible",
        "ambiguity_drops",
        "ambiguity_checks",
        "ambiguity_refutation",
        "ambiguity_depth",
        "ambiguity_proposal",
        "ambiguity_no_acceptance",
        "ambiguity_files",
        "ambiguity_replays",
        "replayPair_cannot_predict_check",
    )
)
CASES = (
    ("let w := ambiguityWitness (16/17)\n"
     "  let file := certificateBytes 64 w\n"
     "  (file.length, check ⟨Paper.localFlux, 8/23⟩ w, replayPair [56, 47, 50, 51] file)",
     "(64, true, some (8 / 23, 64, false, 1))"),
    ("let w := ambiguityWitness (15/16)\n"
     "  let file := certificateBytes 64 w\n"
     "  (file.length, check ⟨Paper.localFlux, 8/23⟩ w, replayPair [56, 47, 50, 51] file)",
     "(64, false, some (8 / 23, 64, false, 1))"),
)


def replay() -> tuple[bytes, bytes]:
    module, expected = FILES["replay"]()
    source = (HERE / "Ambiguity.lean").read_text(encoding="utf-8")
    suffix, results = FILES["ROUNDTRIP"]["stage"](source, REPORTS, CASES)
    module += suffix
    FILES["OUTCOMES"]["check_inventory"](module, 393, 198)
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
