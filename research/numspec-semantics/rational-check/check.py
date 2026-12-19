"""Replay one supplied local Rusanov first-prefix certificate offline."""

import json
from math import gcd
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
MAX_DEPTH = 64
MAX_DIGITS = 32
MAX_RATIO_DIGITS = 33

THEOREM = """
open NumSpec NumSpec.Edge

theorem replay_sound (c : ℚ) (N : ℕ) (w : Witness)
    (ok : (checkFirstCenter c N w).1 = true) :
    let s : Claim := ⟨Paper.localFlux, c⟩
    ¬ s.holds ∧ IsLeast {B | ¬ HoldsOn s (levels B)} N := by
  rw [checkFirstCenter_fst] at ok
  obtain ⟨valid, _, _, least⟩ := (checkFirstPrefix_iff _ N w).mp ok
  exact ⟨sound _ w valid, least⟩

#print axioms replay_sound
"""


def parse_bound(text):
    component = rf"[1-9][0-9]{{0,{MAX_DIGITS - 1}}}"
    if not re.fullmatch(f"{component}/{component}", text):
        raise ValueError("expected positive ASCII p/q with at most 32 digits per component")
    p, q = map(int, text.split("/"))
    if gcd(p, q) != 1:
        raise ValueError("expected a reduced bound")
    return p, q


def parse_integer(token):
    if token == "-0" or len(token.removeprefix("-")) > MAX_RATIO_DIGITS:
        raise ValueError(f"expected canonical integers of at most {MAX_RATIO_DIGITS} digits")
    return int(token)


def reject_number(token):
    raise ValueError("only integer JSON numbers are supported")


def array(value, size):
    if type(value) is not list or len(value) != size:
        raise ValueError(f"expected an array of length {size}")
    return value


def pair(value, max_digits):
    p, q = array(value, 2)
    if type(p) is not int or type(q) is not int or q <= 0 or gcd(p, q) != 1:
        raise ValueError("expected a reduced integer pair with positive denominator")
    if abs(p) >= 10**max_digits or q >= 10**max_digits:
        raise ValueError(f"expected at most {max_digits} digits per component")
    return p, q


def triple(value):
    return tuple(pair(x, MAX_DIGITS) for x in array(value, 3))


def read_certificate(path):
    with path.open("rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("certificate exceeds 4096 bytes")
    try:
        value = json.loads(data.decode("utf-8"), parse_int=parse_integer,
                           parse_float=reject_number, parse_constant=reject_number)
    except (UnicodeError, json.JSONDecodeError, RecursionError) as exc:
        raise ValueError("invalid or too deeply nested UTF-8 JSON") from exc
    depth, lam, u, v = array(value, 4)
    if type(depth) is not int or not 1 <= depth <= MAX_DEPTH:
        raise ValueError("expected integer depth between 1 and 64")
    return depth, pair(lam, MAX_RATIO_DIGITS), triple(u), triple(v)


def evaluation(bound, depth, lam, u, v):
    def rat(x):
        return f"({x[0]:d}/{x[1]:d})"

    def states(xs):
        return "(" + ", ".join(map(rat, xs)) + ")"

    witness = f"⟨{rat(lam)}, {states(u)}, {states(v)}⟩"
    return f"#eval checkFirstCenter {rat(bound)} {depth:d} {witness}\n"


def proof_context():
    # Reuse the validation inventory without invoking its example driver.
    here = BASE / "rational-center-validation"
    driver = runpy.run_path(str(here / "replay.py"))
    replay = driver["REPLAY"]
    fragments = replay["VALIDATION"]["COUNTED"]["FRAGMENTS"] + (
        "Miss", "Runs", "Levels", "Encoding", "Certificate", "Validation",
    )
    files = [BASE / "Checker.lean"] + [
        BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in fragments
    ] + [
        replay["COST"]["HERE"] / "RunCost.lean",
        replay["HERE"] / "ReplayCost.lean",
        driver["STRICT"]["HERE"] / "Strict.lean",
        driver["CENTER"]["HERE"] / "Center.lean",
        here / "CenterValidation.lean",
    ]
    reports = driver["reports"]()
    if len(files) != 21 or len(set(files)) != 21 or len(reports) != 111:
        raise ValueError("unexpected validation inventory")
    source = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in files),
        # Checker.lean prints the first three reports.
        *(f"#print axioms {name}" for name, _ in reports[3:]),
        THEOREM,
    ])
    if "#eval" in source:
        raise ValueError("unexpected inherited evaluation")
    expected = []
    for name, report in reports + (("replay_sound", driver["STANDARD"]),):
        prefix = "_private._stdin.0." if name.split(".")[-1] in driver["PRIVATE"] else ""
        expected.append(f"'{prefix}{name}' {report}\n")
    return source, "".join(expected).encode()


def lean_env():
    env = os.environ.copy()
    pin = (LEAN / "lean-toolchain").read_text().strip()
    env["ELAN_TOOLCHAIN"] = pin
    # An Elan proxy can otherwise try to install a missing toolchain.
    lean = shutil.which("lean")
    if not lean:
        raise ValueError("missing Lean executable")
    proxy = Path(lean).with_name("elan")
    if proxy.is_file() and proxy.samefile(lean):
        home = Path(env.get("ELAN_HOME", Path.home() / ".elan"))
        name = pin.replace("/", "--").replace(":", "---")
        if not (home / "toolchains" / name / "bin/lean").is_file():
            raise ValueError("missing pinned Lean toolchain for offline replay")

    if env.get("LEAN_PATH"):
        paths = [Path(p) for p in env["LEAN_PATH"].split(os.pathsep)]
    else:
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
    if not paths or not all(p.is_absolute() and p.is_dir() for p in paths):
        raise ValueError("set LEAN_PATH to absolute prebuilt package directories")
    env["LEAN_PATH"] = os.pathsep.join(map(str, paths))
    return env


def replay(bound, certificate):
    source, expected = proof_context()
    module = source + evaluation(bound, *certificate)
    result = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=lean_env(),
        input=module.encode(), capture_output=True, timeout=180, check=True,
    )
    if result.stderr or not result.stdout.startswith(expected):
        raise ValueError("unexpected Lean diagnostics or axiom reports")
    match = re.fullmatch(rb"\((true|false), ([1-9][0-9]{0,3})\)\n", result.stdout[len(expected):])
    if not match:
        raise ValueError("unexpected Lean result")
    calls = int(match[2])
    # At most N - 1 distinct predecessor states and one supplied check.
    depth = certificate[0]
    if calls > 1 + (depth - 1) * (depth - 2):
        raise ValueError("impossible checker count")
    return match[1] == b"true", calls


def main(args):
    if len(args) != 2:
        print("usage  check.py p/q certificate.json", file=sys.stderr)
        return 2
    try:
        bound = parse_bound(args[0])
        certificate = read_certificate(Path(args[1]))
        accepted, calls = replay(bound, certificate)
    except (ValueError, OSError, subprocess.SubprocessError, SystemExit) as exc:
        print(f"replay error  {exc}", file=sys.stderr)
        return 2
    verdict = "accepted" if accepted else "rejected"
    print(f"{verdict} c={bound[0]}/{bound[1]} N={certificate[0]} checker_calls={calls}")
    return 0 if accepted else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
