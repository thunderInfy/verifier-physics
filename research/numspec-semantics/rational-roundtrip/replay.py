"""Replay the two raw inputs and the Lean exporter in one offline module."""

from pathlib import Path
import re
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
COMPACT = runpy.run_path(str(BASE / "rational-compact/replay.py"))
FORMATTER = runpy.run_path(str(BASE / "rational-formatter/replay.py"))
PROPOSAL = runpy.run_path(str(BASE / "rational-proposal/replay.py"))
EXPORT = FORMATTER["EXPORT"]
REPORTS = COMPACT["CENTER"]["PRODUCER"]["reports"]((
    (f"NumSpec.Edge.{name}", COMPACT["STANDARD"]) for name in (
        "replayPair",
        "replayPair_eq_some",
        "replayPair_iff",
        "replayPair_sound",
        "replayPair_exportCodes",
        "replayPair_exists_iff",
        "replayPair_exportCodes_iff",
        "replayPair_roundtrip_iff",
        "halfFile_replayPair",
        "halfFile_pair_refutation",
    )
))
CASES = (
    ("replayPair [49, 47, 50] halfFileBytes", "some (1 / 2, 12, true, 31)"),
    ("replayPair [49, 47, 50, 10] halfFileBytes", "none"),
    ("replayPair [50, 47, 52] halfFileBytes", "none"),
    ("replayPair [49, 47, 50] halfFileBytes.dropLast", "none"),
    ("replayPair [49, 47, 51] halfFileBytes", "some (1 / 3, 12, false, 1)"),
    ("replayPair [49, 53, 47, 52, 51] (exportCodes (15/43))", "some (15 / 43, 62, true, 1191)"),
    ("(unpackCertificate (exportCodes (8/23))).map Prod.fst", "some 80"),
    ("replayPair [56, 47, 50, 51] (exportCodes (8/23))", "none"),
)


def stage(source, reports, cases):
    parts = [source]
    parts.extend(f"#print axioms {name}" for name, _ in reports)
    parts.extend(f"#eval {expr}" for expr, _ in cases)
    results = "".join(line + "\n" for _, line in reports + cases)
    return ("\n" + "\n".join(parts)).encode("utf-8"), results.encode("utf-8")


def replay() -> tuple[bytes, bytes]:
    module, expected = COMPACT["replay"]()
    formatted, output = FORMATTER["replay"]()
    formatter = EXPORT["LEAN_FORMAT"]
    # Strip just the formatter stage to compare the entire shared prefix on both streams.
    suffix, results = stage(
        formatter + "\n" + (FORMATTER["HERE"] / "Formatter.lean").read_text(encoding="utf-8"),
        FORMATTER["REPORTS"], FORMATTER["CASES"],
    )
    compact, checks = stage(
        (COMPACT["HERE"] / "Compact.lean").read_text(encoding="utf-8"),
        COMPACT["REPORTS"], COMPACT["CASES"],
    )
    if (not formatted.endswith(suffix) or not output.endswith(results)
            or module != formatted[:-len(suffix)] + compact
            or expected != output[:-len(results)] + checks):
        sys.exit("Inconsistent shared module or expected output.")
    module += suffix
    expected += results

    for path, reports, cases in (
        (PROPOSAL["HERE"] / "Proposal.lean", PROPOSAL["REPORTS"], PROPOSAL["CASES"]),
        (HERE / "Roundtrip.lean", REPORTS, CASES),
    ):
        suffix, results = stage(path.read_text(encoding="utf-8"), reports, cases)
        module += suffix
        expected += results

    canonical = PROPOSAL["CANONICAL"]
    fixture = canonical["file_proofs"](canonical["FIXTURE"].read_bytes())
    if (module.count(fixture.encode("utf-8")) != 1
            or module.count(formatter.encode("utf-8")) != 1
            or sum(line.startswith(b"example ") for line in module.splitlines()) != 62):
        sys.exit("Unexpected fixture, formatter or kernel example inventory.")
    for prefix, count in ((b"#print axioms ", 343), (b"#eval ", 178)):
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
