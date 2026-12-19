"""Check a supplied local Rusanov proposal and compact certificate as raw bytes."""

import os
from pathlib import Path
import re
import runpy
import subprocess
import sys

BASE = Path(__file__).resolve().parent.parent
MAX_ARGUMENT = 65
MAX_FILE = 4096

# Stop before the fixture proofs and the theorems that require the producer.
FRAGMENTS = (
    ("Canonical", "def halfWitness : Witness :="),
    ("Unpack", "theorem halfFile_unpacked :"),
    ("Proposal", None),
    ("Compact", "/-- The exact cutoff applies to acceptance of any compact file within the input policy. -/"),
    ("Roundtrip", "/-- The exported file decodes to the producer's prefix and witness and replays at its checker cost. -/"),
)
REPORTS = (
    b"'NumSpec.Edge.replayPair' depends on axioms: [propext, Classical.choice, Quot.sound]\n"
    b"'NumSpec.Edge.replayPair_sound' depends on axioms: [propext, Classical.choice, Quot.sound]\n"
)


def fragment(name, marker):
    path = BASE / f"rational-{name.lower()}" / f"{name}.lean"
    source = path.read_text(encoding="utf-8")
    end = "end NumSpec.Edge\n"
    if (not source.startswith("namespace NumSpec.Edge\n") or not source.endswith(end)
            or source.count(end) != 1):
        raise ValueError(f"unexpected namespace in {name}.lean")
    if marker is None:
        return source
    if source.count(marker) != 1 or "\n\n" + marker not in source:
        raise ValueError(f"unexpected source boundary in {name}.lean")
    return source.split(marker)[0] + end


def proof_context():
    checker = runpy.run_path(str(BASE / "rational-check/check.py"))
    source, expected = checker["proof_context"]()
    source += "\n" + "\n".join(fragment(*part) for part in FRAGMENTS)
    source += """
#print axioms NumSpec.Edge.replayPair
#print axioms NumSpec.Edge.replayPair_sound
"""
    if "#eval" in source or source.count("#print axioms ") != 114:
        raise ValueError("unexpected Lean commands")
    return source, expected + REPORTS, checker


def byte_list(data):
    # Keep both list nesting depths small even at the full file limit.
    chunks = [str(list(data[i:i + 64])) for i in range(0, len(data), 64)]
    return "(List.flatten [" + ", ".join(chunks) + "])"


def evaluation(argument, data):
    return f"""
#eval match NumSpec.Edge.replayPair {byte_list(argument)} {byte_list(data)} with
  | none => IO.println "none"
  | some (c, n, ok, calls) =>
    let d := (levels (n - 1)).dedup.length
    IO.println s!"some {{c.num}}/{{c.den}} {{n}} {{ok}} {{calls}} {{d}}"
"""


def decision(line, argument):
    if line == b"none\n":
        return None
    match = re.fullmatch(
        rb"some ([1-9][0-9]{0,31}/[1-9][0-9]{0,31}) ([1-9][0-9]?) "
        rb"(true|false) ([1-9][0-9]{0,3}) (0|[1-9][0-9]?)\n", line,
    )
    if not match or match[1] != argument:
        raise ValueError("unexpected Lean result")
    depth, calls, distinct = map(int, (match[2], match[4], match[5]))
    accepted = match[3] == b"true"
    if depth > 64 or distinct >= depth or (distinct == 0) != (depth == 1):
        raise ValueError("impossible prefix size")
    # checkFirstCenter_exact counts a full predecessor miss on acceptance.
    limit = 1 + distinct * (distinct - 1)
    if calls > limit or (accepted and calls != limit):
        raise ValueError("impossible checker count")
    return match[1].decode("ascii"), depth, accepted, calls


def replay(argument, data):
    source, reports, checker = proof_context()
    module = source + evaluation(argument, data)
    result = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"],
        cwd=checker["LEAN"], env=checker["lean_env"](), input=module.encode("utf-8"),
        capture_output=True, timeout=180, check=True,
    )
    if result.stderr or not result.stdout.startswith(reports):
        raise ValueError("unexpected Lean diagnostics or axiom reports")
    return decision(result.stdout[len(reports):], argument)


def main(args):
    if len(args) != 2:
        print("usage  check.py p/q certificate.json", file=sys.stderr)
        return 2
    try:
        argument = os.fsencode(args[0])
        if len(argument) > MAX_ARGUMENT:
            print("invalid input  proposal exceeds 65 bytes", file=sys.stderr)
            return 2
        with Path(args[1]).open("rb") as stream:
            data = stream.read(MAX_FILE + 1)
        if len(data) > MAX_FILE:
            print("invalid input  certificate exceeds 4096 bytes", file=sys.stderr)
            return 2
        result = replay(argument, data)
    except (ValueError, OSError, subprocess.SubprocessError, SystemExit) as exc:
        print(f"replay error  {exc}", file=sys.stderr)
        return 2
    if result is None:
        print("invalid input  malformed or out of policy", file=sys.stderr)
        return 2
    bound, depth, accepted, calls = result
    verdict = "accepted" if accepted else "rejected"
    print(f"{verdict} c={bound} N={depth} checker_calls={calls}")
    return 0 if accepted else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
