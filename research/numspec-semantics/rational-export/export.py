"""Export a bounded first-prefix certificate from the local Rusanov center search."""

import json
import math
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys

BASE = Path(__file__).resolve().parent.parent
LEAN = BASE.parents[1] / "lean"
MAX_BYTES = 4096
MAX_N = 64
TIMEOUT = 600

LEAN_FORMAT = """
open NumSpec NumSpec.Edge

private def exportRat (x : ℚ) : String :=
  s!"[{x.num},{x.den}]"

private def exportTriple (t : Triple ℚ) : String :=
  s!"[{exportRat t.1},{exportRat t.2.1},{exportRat t.2.2}]"

private def exportCenter (c : ℚ) : String :=
  match localDirectCenter c with
  | none => "none"
  | some (n, _, w) =>
    s!"[{n},{exportRat w.lam},{exportTriple w.u},{exportTriple w.v}]"
"""


class ExportError(Exception):
    """A diagnostic safe to print without echoing input or tool output."""


def parse_proposal(arg):
    match = re.fullmatch(r"([1-9][0-9]*)/([1-9][0-9]*)", arg)
    if not match:
        raise ExportError("Expected positive ASCII p/q without leading zeros.")
    if any(len(part) > 32 for part in match.groups()):
        raise ExportError("Unsupported input beyond 32 digits per component.")
    p, q = map(int, match.groups())
    if math.gcd(p, q) != 1:
        raise ExportError("Expected a reduced fraction p/q.")
    return p, q


def bracket(p, q):
    if 3 * p <= q:
        return None
    if 23 * p <= 8 * q:
        raise ExportError("Unsupported prefix length beyond 64 for 1/3 < c <= 8/23.")
    r = (1 + math.isqrt(1 + 16 * p // (3 * p - q))) // 4
    if r >= 4:
        raise ExportError("Unsupported bracket guarantees a first prefix beyond 64.")
    return (2 * r) ** 2, (2 * r + 4) ** 2


def replay():
    try:
        producer = runpy.run_path(str(BASE / "rational-center-producer/replay.py"))
        fragments = [path.read_text(encoding="utf-8") for path in producer["sources"]()]
        reports = [item for axioms, _ in producer["checks"]() for item in axioms]
    except SystemExit as exc:
        raise ExportError("Unexpected center replay inventory.") from exc
    lines = [line for src in fragments for line in src.splitlines()]
    if sum(line.startswith("example ") for line in lines) != 61 or any(
        line.lstrip().startswith("#eval") for line in lines
    ):
        raise ExportError("Unexpected center replay sources.")
    # Checker.lean already prints the first three reports.
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *fragments,
        *(f"#print axioms {name}" for name, _ in reports[3:]),
        LEAN_FORMAT,
    ])
    expected = "".join(result + "\n" for _, result in reports).encode("utf-8")
    return module, expected


def lean_env():
    env = os.environ.copy()
    pin = (LEAN / "lean-toolchain").read_text(encoding="utf-8").strip()
    env["ELAN_TOOLCHAIN"] = pin
    # An Elan proxy can otherwise try to install a missing toolchain.
    lean = shutil.which("lean")
    if not lean:
        raise ExportError("Missing Lean executable.")
    proxy = Path(lean).with_name("elan")
    if proxy.is_file() and proxy.samefile(lean):
        home = Path(env.get("ELAN_HOME", Path.home() / ".elan"))
        name = pin.replace("/", "--").replace(":", "---")
        if not (home / "toolchains" / name / "bin/lean").is_file():
            raise ExportError("Missing pinned Lean toolchain for offline replay.")

    if env.get("LEAN_PATH"):
        paths = env["LEAN_PATH"].split(os.pathsep)
    else:
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
    if not paths or not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        raise ExportError("Set LEAN_PATH to absolute prebuilt package directories.")
    env["LEAN_PATH"] = os.pathsep.join(map(str, paths))
    return env


def run_lean(module):
    try:
        run = subprocess.run(
            ["lean", "-j1", "-DwarningAsError=true", "--stdin"],
            cwd=LEAN, env=lean_env(), input=module.encode("utf-8"),
            capture_output=True, timeout=TIMEOUT,
        )
    except subprocess.TimeoutExpired as exc:
        raise ExportError("Lean replay timed out.") from exc
    if run.returncode or run.stderr:
        raise ExportError("Lean replay failed or emitted diagnostics.")
    return run.stdout


def validate_rat(pair, max_digits):
    if not isinstance(pair, list) or len(pair) != 2 or any(type(i) is not int for i in pair):
        raise ExportError("Malformed rational from Lean.")
    num, den = pair
    if abs(num) >= 10**max_digits or abs(den) >= 10**max_digits:
        raise ExportError(f"Unsupported rational magnitude beyond {max_digits} digits.")
    if den <= 0 or math.gcd(num, den) != 1:
        raise ExportError("Expected a reduced rational with positive denominator from Lean.")


def certificate(output, expected, bounds):
    if not output.startswith(expected):
        raise ExportError("Unexpected Lean axiom reports.")
    line = output[len(expected):]
    if line == b"none\n":
        raise ExportError("Unexpected none from Lean above 1/3.")
    if len(line) > MAX_BYTES:
        raise ExportError("Unsupported Lean output beyond 4096 bytes.")
    # Exclude whitespace, diagnostics and non-integer JSON tokens before decoding.
    if not re.fullmatch(rb"[\[\]0-9,-]+\n", line):
        raise ExportError("Unexpected Lean output.")
    try:
        value = json.loads(line)
    except (ValueError, RecursionError) as exc:
        raise ExportError("Malformed JSON from Lean.") from exc
    if not isinstance(value, list) or len(value) != 4 or type(value[0]) is not int:
        raise ExportError("Malformed certificate from Lean.")
    n, lam, u, v = value
    if not 1 <= n <= MAX_N:
        raise ExportError("Unsupported prefix outside 1 to 64.")
    lo, hi = bounds
    if not lo < n - 1 < n < hi:
        raise ExportError("Lean prefix contradicts the strict bracket.")
    validate_rat(lam, 33)
    for triple in (u, v):
        if not isinstance(triple, list) or len(triple) != 3:
            raise ExportError("Malformed triple from Lean.")
        for pair in triple:
            validate_rat(pair, 32)
    canonical = json.dumps(value, separators=(",", ":")).encode("ascii") + b"\n"
    if canonical != line:
        raise ExportError("Noncanonical certificate from Lean.")
    return canonical


def main(args):
    try:
        if len(args) != 1:
            raise ExportError("Expected exactly one argument p/q.")
        p, q = parse_proposal(args[0])
        bounds = bracket(p, q)
        if bounds is None:
            print("No first-prefix certificate for c <= 1/3.", file=sys.stderr)
            return 1
        module, expected = replay()
        output = run_lean(module + f"#eval IO.println (exportCenter ({p:d}/{q:d}))\n")
        data = certificate(output, expected, bounds)
        sys.stdout.buffer.write(data)
        sys.stdout.buffer.flush()
        return 0
    except ExportError as exc:
        print(exc, file=sys.stderr)
    except (OSError, UnicodeError, subprocess.SubprocessError):
        print("I/O or tool failure during offline export.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
