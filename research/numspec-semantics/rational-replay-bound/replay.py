"""Check the call bounds and the full raw-pair transcript in one offline Lean run."""

from pathlib import Path
import re
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROUNDTRIP = runpy.run_path(str(HERE.parent / "rational-roundtrip/replay.py"))
EXPORT = ROUNDTRIP["EXPORT"]
PRIVATE = ("NumSpec.Edge.countList_bound", "NumSpec.Edge.centerSteps_bound")
REPORTS = ROUNDTRIP["COMPACT"]["CENTER"]["PRODUCER"]["standard"]((
    *PRIVATE,
    "NumSpec.Edge.searchCenter_levels_bound",
    "NumSpec.Edge.checkFirstCenter_bound",
    "NumSpec.Edge.replayPair_bounds",
    "NumSpec.Edge.replayPair_calls_le",
), PRIVATE)

# Include the same distinct predecessor count that accompanies the verdict.
CASES = tuple(
    (
        f"(replayPair {arg} {file}).map fun (c, n, ok, calls) =>\n"
        "      (c, n, ok, calls, (levels (n - 1)).dedup.length)",
        expected,
    )
    for arg, file, expected in (
        ("[49, 47, 50]", "halfFileBytes", "some (1 / 2, 12, true, 31, 6)"),
        ("[49, 47, 51]", "halfFileBytes", "some (1 / 3, 12, false, 1, 6)"),
        (
            "[49, 47, 50]",
            "(certificateBytes 24 ⟨1/2, (2/3, -1, 2/3), (2/3, -2/3, 2/3)⟩)",
            "some (1 / 2, 24, false, 14, 12)",
        ),
        ("[49, 47, 50]", "(certificateBytes 1 halfWitness)", "some (1 / 2, 1, false, 1, 0)"),
    )
)


def replay() -> tuple[bytes, bytes]:
    module, expected = ROUNDTRIP["replay"]()
    suffix, results = ROUNDTRIP["stage"](
        (HERE / "ReplayBound.lean").read_text(encoding="utf-8"), REPORTS, CASES,
    )
    module += suffix
    expected += results
    for prefix, count in ((b"#print axioms ", 349), (b"#eval ", 182)):
        commands = re.findall(rb"^" + prefix + rb".*(?:\n[ \t]+.*)*", module, re.MULTILINE)
        if len(commands) != count or len({b" ".join(cmd.split()) for cmd in commands}) != count:
            sys.exit("Unexpected or duplicate replay check.")
    return module, expected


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
