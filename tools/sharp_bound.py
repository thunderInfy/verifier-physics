"""Usage: python -m physverify SPEC.json [SPEC.json ...] [--json] [--lean-packages=DIR]
       python tools/sharp_bound.py build [--lean-packages=DIR]

For scheme specs: the report of `python -m physverify.schemes`, unchanged, then a warning if the spec has keys that no
check reads or params that no expression uses (physverify/spec_keys.py; the warning changes no exit code), and
then, for Burgers' equation, who decided the sharp monotone CFL bound (the largest c with a monotone step for every
lam > 0 and all states with lam*|u| <= c):

  1. the Lean program of research/next-paper/spec-to-bound, run on the bytes of the file. Its answer is a theorem about
     the flux it reads there;
  2. else exact Python (physverify/schemes/checks.py), which can only put the sharp bound in an interval around the
     bound the spec claims;
  3. else nobody. The reason is printed. With a key under `pde` or `scheme` that no check reads (a source term, say) it
     is always nobody: neither route is asked, as neither knows the problem (physverify/schemes/step_keys.py).

A claimed bound is still checked by exact Python. If the two routes disagree the command stops with exit code 5 and
gives no bound. Other exit codes are those of `python -m physverify.schemes`, and 1 if Lean's bound is below the claim.

`build` compiles the three Lean modules once, into lean/.lake/build/spec-to-bound. DIR is a `.lake/packages` with a built
Mathlib (default: $PHYSVERIFY_LEAN_PACKAGES, else lean/.lake/packages); it is only read.

Trusted here, and tested in tests/test_sharp_bound.py: the copy of the bytes into the Lean file, the reading of Lean's
one-line answer, and the comparison of the two routes. This file is outside the package, and no verdict of the package
depends on it."""

import hashlib
import json
import os
import re
import runpy
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from physverify.schemes import poly as P  # noqa: E402
from physverify.schemes import check, checks, claims, failed, malformed, read_spec, refusal, render, step_keys  # noqa: E402
from physverify.spec_keys import show as show_unread, unread  # noqa: E402

LEAN = ROOT / "lean"
OUT = LEAN / ".lake/build/spec-to-bound"
FOLDER = ROOT / "research/next-paper/spec-to-bound"
READER = ROOT / "research/milestone-burgers/SpecReader.lean"
SOLVER = ROOT / "research/numspec-semantics/discover/replay.py"
AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
LIMIT = 300                                                       # seconds for one Lean call on spec files
STEP = Fraction(101, 100)                                         # where Python looks for a failure above the claim
ANSWER = re.compile(r"ANSWER SpecToBound\.Run\.checked(\d+) (.*) AXIOMS \[(.*)\]")
REASONS = {
    "json": "the file is not JSON the reader accepts", "field": "a key is missing or occurs twice:",
    "row": "no such row:", "extra-key": "a key the reader does not know:", "syntax": "a formula it cannot parse",
    "too-long": "a formula too long for the parser", "exponent-notation": "a number with an exponent, like 1e-3",
    "unknown-name": "a name other than the states:", "unknown-function": "a function it does not know:",
    "division-by-zero": "division by zero",
    "division-by-formula": "division by something that is not a constant it can evaluate",
    "bare-sqrt": "sqrt of something that is not written as a square", "power": "a power above 4:",
    "pde-undecided": "a PDE flux it cannot compare with u^2/2"}


class Disagreement(Exception):
    """The Lean program and exact Python say things that cannot both be true."""


# ---------------------------------------------------------------- Lean

def modules() -> dict[str, str]:
    return {"SpecReader": "import Mathlib.Data.Real.Sqrt\n" + READER.read_text(),
            "Solver": runpy.run_path(str(SOLVER))["source"](),
            "SpecToBound": (FOLDER / "SpecToBound.lean").read_text()}


def stamps() -> dict[str, str]:
    """What each compiled module was made from: the toolchain, its own text and the modules before it."""
    text = (LEAN / "lean-toolchain").read_text()
    own = {n: hashlib.sha256((text + s).encode()).hexdigest() for n, s in modules().items()}
    return own | {"SpecToBound": hashlib.sha256("".join(own.values()).encode()).hexdigest()}


def packages(argv: list[str]) -> Path:
    given = next((a.split("=", 1)[1] for a in argv if a.startswith("--lean-packages=")), None)
    return Path(given or os.environ.get("PHYSVERIFY_LEAN_PACKAGES") or LEAN / ".lake/packages").resolve()


def lean(pkgs: Path, name: str, text: str, *args: str, limit: int = 1200) -> dict:
    """One Lean process on `text`. The time is wall time around the process, imports included."""
    path = OUT / f"{name}.lean"
    path.write_text(text)
    env = os.environ | {"LEAN_PATH": os.pathsep.join(map(str, [OUT, *sorted(pkgs.glob("*/.lake/build/lib/lean"))]))}
    start = time.monotonic()
    try:
        p = subprocess.run(["lean", *args, str(path)], cwd=LEAN, env=env, capture_output=True, text=True, timeout=limit)
        code, out = p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        code, out = None, f"stopped after {limit} s"
    return {"exit": code, "wall_s": round(time.monotonic() - start, 2), "output": out.replace(f"{path}", path.name)}


def not_ready(pkgs: Path) -> str | None:
    """Why the Lean program cannot be asked on this machine, or None."""
    if not shutil.which("lean"):
        return "Lean is not installed"
    if not any(pkgs.glob("*/.lake/build/lib/lean")):
        return f"no built Mathlib in {pkgs}"
    stamp = OUT / "stamps.json"
    if not stamp.exists() or json.loads(stamp.read_text()) != stamps():
        return "its Lean modules are not compiled for these sources (python tools/sharp_bound.py build)"
    return None


def allowed(axioms: str) -> bool:
    return {a.strip() for a in axioms.split(",")} - {""} <= AXIOMS


def build(pkgs: Path) -> dict:
    """Compile what changed: the two modules that need only Mathlib at the same time, then ours. A module with an error,
    a warning, or an axiom outside AXIOMS is not stamped."""
    OUT.mkdir(parents=True, exist_ok=True)
    stamp, want, text, runs = OUT / "stamps.json", stamps(), modules(), {}
    have = json.loads(stamp.read_text()) if stamp.exists() else {}
    have = {n: s for n, s in have.items() if want.get(n) == s}
    stamp.write_text(json.dumps(have))

    def one(name: str) -> tuple[str, dict]:
        return name, lean(pkgs, name, text[name], "-DwarningAsError=true", "-o", str(OUT / f"{name}.olean"))

    for step in (["SpecReader", "Solver"], ["SpecToBound"]):
        with ThreadPoolExecutor(2) as pool:
            for name, r in pool.map(one, [n for n in step if n not in have]):
                runs[name] = r
                used = re.findall(r"depends on axioms: \[(.*?)\]", r["output"], re.S)
                if r["exit"] == 0 and all(allowed(" ".join(u.split())) for u in used):
                    have[name] = want[name]
        stamp.write_text(json.dumps(have))
        if not have.keys() >= set(step):
            break
    return runs


def question(files: list[tuple[str | None, bytes]]) -> str:
    """The Lean file that asks about each (row, bytes): the bytes, the theorem with the answer, the report."""
    out = ["import SpecToBound", "namespace SpecToBound.Run", "open BurgersGodunov.Spec SpecToBound"]
    for i, (row, raw) in enumerate(files):
        assert row is None or re.fullmatch(r"[A-Za-z0-9_-]+", row), row
        r = "none" if row is None else f'(some "{row}")'
        cells = ",\n".join(f"  ({len(c)}, 0x{c.hex()})" for c in (raw[k:k + 64] for k in range(0, len(raw), 64)))
        out += [f"def bytes{i} : Bytes := unpackAll [\n{cells}]",
                f"theorem checked{i} : run {r} bytes{i} = snapshot% (run {r} bytes{i}) := by decide +kernel",
                f"#answer checked{i}"]
    return "\n".join([*out, "end SpecToBound.Run"]) + "\n"


def answers(run: dict, count: int) -> list[str] | None:
    """The answers in Lean's output, or None unless Lean accepted the file and gave one good line per question."""
    got = ANSWER.findall(" ".join(run["output"].split()).replace(" ANSWER", "\nANSWER"))
    if run["exit"] != 0 or [int(i) for i, *_ in got] != list(range(count)) or not all(allowed(a) for *_, a in got):
        return None
    return [a for _, a, _ in got]


def ask(pkgs: Path, files: list[tuple[str | None, bytes]], name: str = "Question") -> tuple[list[str] | None, dict]:
    run = lean(pkgs, f"{name}{os.getpid()}", question(files), limit=LIMIT)
    (OUT / f"{name}{os.getpid()}.lean").unlink()
    return answers(run, len(files)), run


# ---------------------------------------------------------------- the decision

def is_burgers(spec: dict) -> bool:
    flux = spec["pde"].get("flux") if isinstance(spec.get("pde"), dict) else None
    try:
        return isinstance(flux, str) and P.from_expr(checks.pde_flux(spec)) == P.from_expr(checks.parse("u^2/2"))
    except (P.Undecided, ValueError, KeyError):
        return False


def status(report: dict, name: str) -> str | None:
    return next((r["status"] for r in report["checks"] if r["check"] == name), None)


def explain(answer: str) -> str:
    """A refusal of the Lean program in words."""
    kind, _, rest = answer.partition(" ")
    if kind == "unsupported":
        return "the Lean program read the file, but its solver does not support this form of the flux"
    if kind == "inconsistent":
        return "the Lean program proved that the numerical flux is not consistent, F(u, u) = u^2/2 fails"
    code, _, what = rest.partition(" ")
    lead = {"not-readable": "the Lean program could not read the file", "outside": "outside what the Lean program handles"}
    return f"{lead[kind]}: {REASONS[code]} {what}".rstrip()


def python_side(spec: dict, report: dict) -> tuple[str, str]:
    """(who, what) from exact Python alone. The set of good c has no gaps (a smaller c has fewer states), so a bound
    that holds and a larger one that fails enclose the sharp bound."""
    said = status(report, "monotonicity")
    claim = spec.get("claims", {}).get("monotone_cfl")
    if said == checks.VERIFIED:
        c = Fraction(claim)
        above = c * STEP or STEP - 1
        next_one = checks.monotonicity(spec | {"claims": spec["claims"] | {"monotone_cfl": str(above)}})["status"]
        if next_one == checks.REFUTED:
            return "exact Python", f"{c} <= sharp bound < {above} (holds at {c}, fails at {above}); its exact value is open"
        return "nobody", f"exact Python: the claimed bound {c} holds; whether a larger one does is open"
    if said == checks.REFUTED:
        return "nobody", f"exact Python: the claimed bound {claim} fails, so the sharp bound is below it"
    return "nobody", ("the spec claims no monotone CFL bound for exact Python to check" if claim is None else
                      f"exact Python did not decide the claimed bound {claim}")


def decide(spec: dict, report: dict, answer: str | None, why_not: str | None) -> dict:
    """Who decided the sharp bound. `answer` is Lean's, or None with the reason in `why_not`."""
    said, claim = status(report, "monotonicity"), spec.get("claims", {}).get("monotone_cfl")
    if answer == "pde-not-burgers":
        raise Disagreement("exact Python reads the PDE flux as u^2/2, the Lean program proved that it is not")
    if answer == "inconsistent" and status(report, "consistency") == checks.VERIFIED:
        raise Disagreement("exact Python says that the numerical flux is consistent, the Lean program that it is not")
    if answer is None or not answer.startswith("certified "):
        who, what = python_side(spec, report)
        return {"decided_by": who, "result": what, "lean": why_not or explain(answer)}
    if status(report, "consistency") == checks.REFUTED:
        raise Disagreement("exact Python says that the numerical flux is not consistent, the Lean program that it is")
    R = Fraction(answer.split(" ")[1])
    out = {"decided_by": "the verified Lean program", "sharp_bound": str(R),
           "result": f"sharp bound {R}, certified: " + (
               f"monotone at the CFL number c exactly when c <= {R}" if R else "monotone at no positive CFL number"),
           "lean": "read from the bytes of the file"}
    if said in (checks.VERIFIED, checks.REFUTED):
        c = Fraction(claim)
        if (said == checks.VERIFIED) != (c <= R):
            raise Disagreement(f"the claimed bound {c} is {said} by exact Python, and the Lean program proved the sharp "
                               f"bound {R}")
        out["claim"] = f"claimed bound {c}: {said} by exact Python, in agreement" + (
            "" if said == checks.REFUTED else "; it is sharp" if c == R else "; it is not sharp")
    elif claim is not None:
        try:
            c = Fraction(claim)
        except (ValueError, ZeroDivisionError, TypeError):
            return out
        if c >= 0:
            out["claim"] = f"claimed bound {c}: exact Python did not decide it; by the sharp bound it " + (
                "holds" if c <= R else "FAILS")
            out["claim_fails"] = c > R
    return out


def show(d: dict) -> str:
    return "\n".join([f"sharp monotone CFL bound: decided by {d['decided_by']}", f"    {d['result']}",
                      f"    Lean: {d['lean']}", *([f"    {d['claim']}"] if "claim" in d else [])])


def main(argv: list[str]) -> int | None:
    """None if the first file is no scheme spec: then the caller answers."""
    paths = [a for a in argv if not a.startswith("--")]
    try:
        first = json.loads(Path(paths[0]).read_text())
    except (ValueError, OSError):
        return None
    if isinstance(first, dict) and "schemes" in first and "system" in first:
        print(f"{paths[0]} has several schemes; give a file with one (specs/generated has one per row)")
        return 2
    if not (isinstance(first, dict) and "pde" in first and "scheme" in first):
        return None
    pkgs, code = packages(argv), 0
    for path in paths:
        try:
            raw, spec, sharp = Path(path).read_bytes(), read_spec(path), None
            report = check(spec)
        except ValueError as ex:
            print(refusal(path, ex, "--json" in argv, f"{path}: "))
            return 3
        inconsistent = any(v["verdict"] == claims.INCONSISTENT for v in report["claims"])
        now = 3 if inconsistent or malformed(report) else 1 if failed(report) else 0
        if is_burgers(spec) and (left := step_keys.unread_step(spec)):
            sharp = {"decided_by": "nobody", "result": step_keys.why(left), "lean": "not asked"}
        elif is_burgers(spec):
            why, answer = not_ready(pkgs), None
            if why is None:
                got, run = ask(pkgs, [(None, raw)])
                answer = got[0] if got else None
                why = None if got else f"Lean gave no usable answer ({run['output'].strip()[:300]})"
            try:
                sharp = decide(spec, report, answer, why)
                now = now or int(sharp.get("claim_fails", False))
            except Disagreement as ex:
                sharp, now = {"error": f"THE TWO ROUTES DISAGREE, no bound is given: {ex}"}, 5
        extra = unread(spec)                                          # {} for a clean spec: the report as it was
        if "--json" in argv:
            sharp_part = {"sharp_cfl_bound": sharp} if sharp else {}
            print(json.dumps({"scheme": spec["name"], **report, **extra, **sharp_part}, indent=1))
        else:
            print(render(spec, report))
            if extra:
                print(show_unread(extra))
            if not sharp:
                print("sharp monotone CFL bound: not asked for, the PDE is not u_t + (u^2/2)_x = 0")
            else:
                print(sharp["error"] if "error" in sharp else show(sharp))
        if now == 5:
            return 5
        code = max(code, now)
    return code


if __name__ == "__main__":
    if sys.argv[1:2] == ["build"]:
        done = build(packages(sys.argv))
        for name, r in done.items():
            print(f"{name}: exit {r['exit']}, {r['wall_s']} s\n{r['output']}")
        problem = not_ready(packages(sys.argv))
        print(problem or "ready")
        sys.exit(1 if problem else 0)
    if not [a for a in sys.argv[1:] if not a.startswith("--")]:
        print(__doc__)
        sys.exit(2)
    result = main(sys.argv[1:])
    if result is None:
        print("not a scheme spec")
    sys.exit(3 if result is None else result)
