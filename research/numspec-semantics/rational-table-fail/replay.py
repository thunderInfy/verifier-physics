"""Replay the strict Rusanov failures after the shared file checks."""

from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
FILES = runpy.run_path(str(HERE.parent / "rational-files/replay.py"))
ROUNDTRIP = FILES["ROUNDTRIP"]
EXPORT = FILES["EXPORT"]
PRODUCER = ROUNDTRIP["COMPACT"]["CENTER"]["PRODUCER"]
DEPTHS = (4, 6, 9, 12, 16, 28, 29, 35, 48, 55, 62)
HELPER = "NumSpec.Edge.tableFail"
REPORTS = PRODUCER["standard"](
    (HELPER, *(f"NumSpec.Edge.table_fail_{n}" for n in DEPTHS)), private=(HELPER,),
)
CASES = (
    ("([5/13, 2/5] : List ℚ).map fun c => check ⟨Paper.localFlux, c⟩ "
     "⟨c / (1/4), (1/5, -1/4, 1/5), (1/5, -1/5, 1/5)⟩", "[false, true]"),
)


def replay() -> tuple[bytes, bytes]:
    module, expected = FILES["replay"]()
    source = (HERE / "TableFail.lean").read_text(encoding="utf-8")
    suffix, results = ROUNDTRIP["stage"](source, REPORTS, CASES)
    module += suffix
    FILES["OUTCOMES"]["check_inventory"](module, 394, 197)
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
