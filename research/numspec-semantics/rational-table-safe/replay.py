"""Check the signed prefix bounds after the complete file replay."""

from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
FILES = runpy.run_path(str(HERE.parent / "rational-files/replay.py"))
ROUNDTRIP = FILES["ROUNDTRIP"]
EXPORT = ROUNDTRIP["EXPORT"]
check_inventory = FILES["OUTCOMES"]["check_inventory"]
PRIVATE = ("NumSpec.Edge.tableSafe_prefix",)
REPORTS = ROUNDTRIP["COMPACT"]["CENTER"]["PRODUCER"]["standard"](
    PRIVATE + tuple(f"NumSpec.Edge.table_safe_{b}" for b in (3, 5, 8, 11, 15, 27, 28, 34, 47, 54, 61)),
    private=PRIVATE,
)
CASES = (
    ("((levels 27).dedup.filter fun a => |a| < 1/4).mergeSort", "[-1 / 5, 0]"),
    ("let xs := ((levels 47).dedup.filter fun a => |a| < 2/3).mergeSort\n"
     "  (xs.headD 0, xs.getLastD 0)", "(-3 / 5, 1 / 2)"),
)


def replay() -> tuple[bytes, bytes]:
    module, expected = FILES["replay"]()
    source = (HERE / "TableSafe.lean").read_text(encoding="utf-8")
    suffix, results = ROUNDTRIP["stage"](source, REPORTS, CASES)
    module += suffix
    check_inventory(module, 394, 198)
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
