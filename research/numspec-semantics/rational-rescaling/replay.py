"""Extend the offline pair replay with Rusanov rescaling and the literal late file."""

from pathlib import Path
import re
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROUNDTRIP = runpy.run_path(str(HERE.parent / "rational-roundtrip/replay.py"))
EXPORT = ROUNDTRIP["EXPORT"]
CANONICAL = ROUNDTRIP["PROPOSAL"]["CANONICAL"]
FIXTURE = ROUNDTRIP["HERE"] / "late.json"
REPORTS = ROUNDTRIP["COMPACT"]["CENTER"]["PRODUCER"]["reports"](
    (f"NumSpec.Edge.{name}", CANONICAL["PURE" if name == "lateFileBytes" else "STANDARD"])
    for name in (
        "lateFileBytes",
        "rescaleTriple",
        "rescaleWitness",
        "localFlux_rescale",
        "H_rescale",
        "drop_rescale",
        "check_rescale",
        "checkFirstCenter_of_valid",
        "checkFirstCenter_eq_of_valid",
        "lateWitness",
        "halfWitness_check",
        "lateWitness_check",
        "lateWitness_depth",
        "lateWitness_values",
        "lateWitness_drop",
        "lateFile_bytes",
        "lateFile_replayPair",
        "latePredecessor_cost",
        "lateFile_replayPair_exact",
        "rescaling_file_comparison",
    )
)
CASES = (
    ("(searchCenter (1/2) (levels 23)).2", "13"),
    ("replayPair [49, 47, 50] lateFileBytes", "some (1 / 2, 24, false, 14)"),
    ("replayPair [49, 47, 50] lateFileBytes.dropLast", "none"),
    ("let w := rescaleWitness 3 halfWitness\n"
     "  (check Paper.spec w, H Paper.localFlux w.lam w.u - H Paper.localFlux w.lam w.v)",
     "(true, 1 / 12)"),
)


def replay() -> tuple[bytes, bytes]:
    module, expected = ROUNDTRIP["replay"]()
    data = FIXTURE.read_bytes()
    if len(data) != 53:
        sys.exit("Expected a 53-byte late certificate.")
    literal = ", ".join(f"{byte:d}" for byte in data)
    source = f"def NumSpec.Edge.lateFileBytes : List ℕ := [{literal}]\n"
    source += (HERE / "Rescaling.lean").read_text(encoding="utf-8")
    suffix, results = ROUNDTRIP["stage"](source, REPORTS, CASES)
    module += suffix
    for prefix, count in ((b"#print axioms ", 363), (b"#eval ", 182)):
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
