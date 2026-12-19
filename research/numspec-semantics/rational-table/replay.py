"""Replay the common file checks once, both prefix proofs and the exact lookup."""

from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
SAFE = runpy.run_path(str(HERE.parent / "rational-table-safe/replay.py"))
FAIL = runpy.run_path(str(HERE.parent / "rational-table-fail/replay.py"))
FILES = SAFE["FILES"]
ROUNDTRIP = FILES["ROUNDTRIP"]
EXPORT = FILES["EXPORT"]
check_inventory = FILES["OUTCOMES"]["check_inventory"]
PRIVATE = ("NumSpec.Edge.tableLeast",)
REPORTS = FAIL["PRODUCER"]["standard"](
    ("NumSpec.Edge.localTable", *PRIVATE, "NumSpec.Edge.localTable_spec",
     "NumSpec.Edge.localTable_none_iff", "NumSpec.Edge.localTable_iff"),
    private=PRIVATE,
)
CASES = (
    ("localTable 2", "some (4, 1)"),
    ("localTable 1", "some (6, 3)"),
    ("localTable (2/3)", "some (9, 13)"),
    ("localTable (1/2)", "some (12, 31)"),
    ("localTable (3/7)", "some (16, 57)"),
    ("localTable (2/5)", "some (28, 183)"),
    ("localTable (5/13)", "some (29, 211)"),
    ("localTable (3/8)", "some (35, 343)"),
    ("localTable (9/25)", "some (48, 651)"),
    ("localTable (5/14)", "some (55, 931)"),
    ("localTable (15/43)", "some (62, 1191)"),
    ("localTable (8/23)", "none"),
    ("localTable (1/3)", "none"),
)


def replay() -> tuple[bytes, bytes]:
    common, transcript = FILES["replay"]()
    module, expected = common, transcript
    for driver, name in ((SAFE, "TableSafe.lean"), (FAIL, "TableFail.lean")):
        suffix, results = ROUNDTRIP["stage"](
            (driver["HERE"] / name).read_text(encoding="utf-8"), driver["REPORTS"], driver["CASES"],
        )
        if driver["replay"]() != (common + suffix, transcript + results):
            sys.exit(f"Inconsistent shared module or expected output for {name}.")
        module += suffix
        expected += results

    check_inventory(module, 406, 199)
    source = (HERE / "Table.lean").read_text(encoding="utf-8")
    suffix, results = ROUNDTRIP["stage"](source, REPORTS, CASES)
    module += suffix
    check_inventory(module, 411, 212)
    if sum(line.startswith(b"example ") for line in module.splitlines()) != 62:
        sys.exit("Unexpected kernel example inventory.")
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
