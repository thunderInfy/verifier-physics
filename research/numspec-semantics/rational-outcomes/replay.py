"""Replay the shared round trip, call bounds, rejection and accepted outcomes once."""

from pathlib import Path
import re
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BOUND = runpy.run_path(str(HERE.parent / "rational-replay-bound/replay.py"))
REJECTION = runpy.run_path(str(HERE.parent / "rational-rejection/replay.py"))
ROUNDTRIP = BOUND["ROUNDTRIP"]
EXPORT = ROUNDTRIP["EXPORT"]
REPORTS = REJECTION["PRODUCER"]["standard"](f"NumSpec.Edge.{name}" for name in (
    "replayPair_accept_unique",
    "replayPair_exportCodes_exact_iff",
    "replayPair_reject_many_unique",
    "halfWitness_drop_at",
    "halfWitness_check_iff",
    "halfFile_distinct_acceptances",
))
CASES = (
    ("decide (certificateBytes 12 { halfWitness with lam := 9/10 } = halfFileBytes)", "false"),
    ("replayPair [49, 47, 50] (certificateBytes 12 { halfWitness with lam := 9/10 })",
     "some (1 / 2, 12, true, 31)"),
    ("replayPair [49, 47, 50] (certificateBytes 12 { halfWitness with lam := 6/7 })",
     "some (1 / 2, 12, false, 1)"),
    ("check Paper.spec { halfWitness with lam := 11/10 }", "false"),
)


def check_inventory(module, reports, evaluations):
    for prefix, count in ((b"#print axioms ", reports), (b"#eval ", evaluations)):
        commands = re.findall(rb"^" + prefix + rb".*(?:\n[ \t]+.*)*", module, re.MULTILINE)
        if len(commands) != count or len({b" ".join(cmd.split()) for cmd in commands}) != count:
            sys.exit("Unexpected or duplicate replay check.")


def replay() -> tuple[bytes, bytes]:
    common, transcript = ROUNDTRIP["replay"]()
    module, expected = common, transcript
    for driver, name in ((BOUND, "ReplayBound.lean"), (REJECTION, "Rejection.lean")):
        suffix, results = ROUNDTRIP["stage"](
            (driver["HERE"] / name).read_text(encoding="utf-8"), driver["REPORTS"], driver["CASES"],
        )
        if driver["replay"]() != (common + suffix, transcript + results):
            sys.exit(f"Inconsistent shared module or expected output for {name}.")
        module += suffix
        expected += results

    check_inventory(module, 353, 186)
    source = (HERE / "Outcomes.lean").read_text(encoding="utf-8")
    suffix, results = ROUNDTRIP["stage"](source, REPORTS, CASES)
    module += suffix
    check_inventory(module, 359, 190)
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
