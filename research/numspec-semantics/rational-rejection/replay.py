"""Replay the rejection proofs and controls after the complete round-trip transcript."""

from pathlib import Path
import re
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROUNDTRIP = runpy.run_path(str(HERE.parent / "rational-roundtrip/replay.py"))
EXPORT = ROUNDTRIP["EXPORT"]
PRODUCER = ROUNDTRIP["COMPACT"]["CENTER"]["PRODUCER"]
REPORTS = PRODUCER["standard"](f"NumSpec.Edge.{name}" for name in (
    "checkFirstCenter_reject_of_valid",
    "checkFirstCenter_reject_one_iff",
    "checkFirstCenter_reject_many_iff",
    "replayPair_reject_many",
))
WITNESS = "⟨1/2, (2/3, -1, 2/3), (2/3, -2/3, 2/3)⟩"
CASES = (
    (f"replayPair [49, 47, 50] (certificateBytes 24 {WITNESS})", "some (1 / 2, 24, false, 14)"),
    ("replayPair [49, 47, 50] (exportCodes (1/2))", "some (1 / 2, 12, true, 31)"),
    (f"replayPair [49, 47, 50] (certificateBytes 23 {WITNESS})", "some (1 / 2, 23, false, 1)"),
    (f"let w : Witness := {WITNESS}\n"
     "      replayPair [49, 47, 50] (certificateBytes 24 { w with lam := 0 })",
     "some (1 / 2, 24, false, 1)"),
)


def replay() -> tuple[bytes, bytes]:
    module, expected = ROUNDTRIP["replay"]()
    suffix, results = ROUNDTRIP["stage"](
        (HERE / "Rejection.lean").read_text(encoding="utf-8"), REPORTS, CASES,
    )
    module += suffix
    for prefix, count in ((b"#print axioms ", 347), (b"#eval ", 182)):
        commands = re.findall(rb"^" + prefix + rb".*(?:\n[ \t]+.*)*", module, re.MULTILINE)
        if len(commands) != count or len({b" ".join(cmd.split()) for cmd in commands}) != count:
            sys.exit("Unexpected or duplicate replay check.")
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
