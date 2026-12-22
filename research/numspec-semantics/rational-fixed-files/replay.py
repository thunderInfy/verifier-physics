"""Replay the fixed certificates and the sharp uniform byte budget."""

from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PARENT = runpy.run_path(str(HERE.parent / "rational-table-replay/replay.py"))
ROUNDTRIP = PARENT["ROUNDTRIP"]
EXPORT = PARENT["EXPORT"]
check_inventory = PARENT["check_inventory"]
standard = PARENT["TABLE"]["FAIL"]["PRODUCER"]["standard"]
REPORTS = standard(f"NumSpec.Edge.{name}" for name in (
    "fixedFile",
    "replayPair_fixedFile_bound",
    "replayPair_fixedFile_table_iff",
))
OPTIMAL_REPORTS = standard(f"NumSpec.Edge.{name}" for name in (
    "firstAboveThreeSevenths",
    "firstAboveThreeSevenths_unpacked",
    "firstAboveThreeSevenths_table",
    "firstAboveThreeSevenths_isLeast",
    "firstAboveThreeSevenths_step_digits",
    "replayPair_firstAboveThreeSevenths_lower",
    "replayPair_file_budget_isLeast",
))
CASES = (
    ("[4, 6, 9, 12, 16, 28, 29, 35, 48, 55, 62].map fun n => (fixedFile n).length",
     "[113, 114, 114, 115, 115, 115, 115, 115, 115, 115, 115]"),
    ("fixedFile 5", "[]"),
    ("replayPair [49, 47, 50] (fixedFile 12)", "some (1 / 2, 12, true, 31)"),
    ("replayPair [51, 47, 55] (fixedFile 12)", "some (3 / 7, 12, false, 1)"),
)


def file_case(file, result):
    return (
        f"let file := {file}\n"
        "      (file.length, (replayPair (proposalBytes firstAboveThreeSevenths) file).map Prod.snd)",
        result,
    )


OPTIMAL_CASES = (
    ("(proposalBytes firstAboveThreeSevenths).length", "65"),
    ("unpackProposal (proposalBytes firstAboveThreeSevenths)",
     "some (42857142857142857142857142857140 / 99999999999999999999999999999993)"),
    ("localTable firstAboveThreeSevenths", "some (12, 31)"),
    file_case("fixedFile 12", "(115, some (12, true, 31))"),
    file_case("certificateBytes 12 ⟨fixed12.lam, (-1/3, 1/3, -1/3), (-1/3, 1/2, -1/3)⟩",
              "(117, some (12, true, 31))"),
    file_case("(let d : ℚ := 2 * 10^32 + 4; "
              "certificateBytes 12 { fixed12 with lam := (6*d + 1)/(7*d) })",
              "(117, some (12, true, 31))"),
    file_case("(fixedFile 12).dropLast", "(114, none)"),
)


def replay() -> tuple[bytes, bytes]:
    module, expected = PARENT["replay"]()
    source = (HERE / "FixedFiles.lean").read_text(encoding="utf-8")
    suffix, results = ROUNDTRIP["stage"](source, REPORTS, CASES)
    module += suffix
    check_inventory(module, 420, 218)
    expected += results

    source = (HERE / "OptimalFiles.lean").read_text(encoding="utf-8")
    suffix, results = ROUNDTRIP["stage"](source, OPTIMAL_REPORTS, OPTIMAL_CASES)
    module += suffix
    check_inventory(module, 427, 225)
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
