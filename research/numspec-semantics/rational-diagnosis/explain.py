"""Explain the witness and first-prefix verdicts for two independent byte strings."""

from math import gcd
import os
from pathlib import Path
import runpy
import subprocess
import sys

BASE = Path(__file__).resolve().parent.parent
ROUNDTRIP = runpy.run_path(str(BASE / "rational-roundtrip/check.py"))
MAX_ARGUMENT = ROUNDTRIP["MAX_ARGUMENT"]
MAX_FILE = ROUNDTRIP["MAX_FILE"]
byte_list = ROUNDTRIP["byte_list"]
REPORT_NAMES = (
    "diagnosePair", "diagnosePair_projection", "diagnosePair_sound", "diagnosePair_refutes",
)


def proof_context():
    source, reports, checker = ROUNDTRIP["proof_context"]()
    source += "\n" + ROUNDTRIP["fragment"]("Diagnosis", None)
    for name in REPORT_NAMES:
        source += f"#print axioms NumSpec.Edge.{name}\n"
        reports += (f"'NumSpec.Edge.{name}' depends on axioms: "
                    "[propext, Classical.choice, Quot.sound]\n").encode("ascii")
    if "#eval" in source or source.count("#print axioms ") != 118:
        raise ValueError("unexpected Lean commands")
    return source, reports, checker


def evaluation(argument, data):
    return f"""
#eval match NumSpec.Edge.diagnosePair {byte_list(argument)} {byte_list(data)} with
  | none => IO.println "none"
  | some (c, n, diagnosis, calls) =>
    let tag := match diagnosis with
      | .accepted => "accepted"
      | .nonminimal => "nonminimal"
      | .wrongDepth => "wrongDepth"
      | .invalidWitness => "invalidWitness"
    let d := (levels (n - 1)).dedup.length
    IO.println s!"some {{c.num}}/{{c.den}} {{n}} {{tag}} {{calls}} {{d}}"
"""


def decision(line, argument):
    if line == b"none\n":
        return None
    fields = line.split(b" ")
    if len(fields) != 6 or fields[3] not in (
        b"accepted", b"nonminimal", b"wrongDepth", b"invalidWitness",
    ):
        raise ValueError("unexpected Lean diagnosis")
    tag = fields[3].decode("ascii")
    # Validate the projection with the same byte, depth and cost checks as replayPair.
    fields[3] = b"true" if tag == "accepted" else b"false"
    bound, depth, _, calls = ROUNDTRIP["decision"](b" ".join(fields), argument)
    if gcd(*map(int, bound.split("/"))) != 1:
        raise ValueError("noncanonical Lean fraction")
    if tag == "nonminimal" and calls <= 1:
        raise ValueError("missing predecessor search")
    if tag in ("wrongDepth", "invalidWitness") and calls != 1:
        raise ValueError("unexpected predecessor search")
    return bound, depth, tag, calls


def run_lean(module, reports, checker):
    result = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"],
        cwd=checker["LEAN"], env=checker["lean_env"](), input=module.encode("utf-8"),
        capture_output=True, timeout=180, check=True,
    )
    if result.stderr or not result.stdout.startswith(reports):
        raise ValueError("unexpected Lean diagnostics or axiom reports")
    return result.stdout[len(reports):]


def diagnose(argument, data):
    source, reports, checker = proof_context()
    line = run_lean(source + evaluation(argument, data), reports, checker)
    return decision(line, argument)


def main(args):
    if len(args) != 2:
        print("usage  explain.py p/q certificate.json", file=sys.stderr)
        return 2
    try:
        argument = os.fsencode(args[0])
        if len(argument) > MAX_ARGUMENT:
            print(f"invalid input  proposal exceeds {MAX_ARGUMENT} bytes", file=sys.stderr)
            return 2
        with Path(args[1]).open("rb") as stream:
            data = stream.read(MAX_FILE + 1)
        if len(data) > MAX_FILE:
            print(f"invalid input  certificate exceeds {MAX_FILE} bytes", file=sys.stderr)
            return 2
        result = diagnose(argument, data)
    except (ValueError, OSError, subprocess.SubprocessError, SystemExit) as exc:
        print(f"execution error  {exc}", file=sys.stderr)
        return 2
    if result is None:
        print("invalid input  malformed or out of policy", file=sys.stderr)
        return 2
    bound, depth, tag, calls = result
    witness = "no_refutation" if tag == "invalidWitness" else "refutes"
    print(f"witness={witness} certificate={tag} c={bound} N={depth} checker_calls={calls}")
    return 0 if tag == "accepted" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
