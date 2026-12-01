"""Usage:
    python3 tools/no_answer_sweep.py --pin <dir> --write <json>     # the sweep; <dir> holds physverify/ of the pin
    python3 tools/no_answer_sweep.py --pin <dir>                    # the sweep now against docs/no_answer_sweep.json
    python3 tools/no_answer_sweep.py --pin <dir> --write <json> --state <jsonl>   # resumable: probes done are kept

The no-answer sweep. `physverify.expr.parse` reads a number token with `Fraction(token)`, and the token
`70e7408073140154` makes it compute 10**7408073140154 exactly: it never returns. That is a different failure
from a wrong verdict: the checker gives NO verdict, and a caller without a time limit waits for ever. This
script looks for the family: SHORT inputs (an expression string of at most MAX_CHARS characters) that make the
checker give no answer within WALL seconds, or reach the memory limit, or die with an exception that is no
refusal.

An input is a string in which `x` stands for the variable of the place it is put in. CLASSES gives the inputs
by class; CARRIERS the places: `expr.parse` alone, and the same string in the flux and in the numerical flux of
the smallest scheme spec (schemes/advection-upwind.json), in a parameter value of it (there `x` is the number
3: a parameter is a number), in a law and in a dynamics law of a small theory file (judged as `python -m
physverify <theory> [<data>]` does), and in the Lagrangian and an equation of motion of a derivation claim
(claims/pendulum.json, as `python -m physverify.claims` does, without Lean). The carriers are the repository's
examples, read from the tree the script is in; nothing under benchmark/ is opened.

Every probe runs in its OWN subprocess, one at a time, in its own process group, with an address-space limit of
MEMORY bytes (`resource.setrlimit(RLIMIT_AS)` before exec). The child imports the checker, says so, and only
then starts the probe: the WALL seconds are counted from there, so the outcome does not depend on how long the
import takes. At the limit the driver kills the process group. Per probe the table records one of

    answer: <the verdict words, or what the parser gave>
    refusal: <a ValueError (the parser's; Malformed is a subclass) or poly.Undecided, with its message>
    no answer in <WALL> s
    memory limit
    exception: <any other exception, with its message; and the one ValueError that is no refusal, the
                language's on printing an integer of more than 4300 digits>

and, for the last three, `at`: the innermost frame of physverify/ in the traceback (for `no answer`, the stack
`faulthandler` dumps shortly before the limit). An `answer` of a scheme carrier is the verdict of each named
claim; of a theory or a claim carrier, the verdict word of the report (Lean is not built where the sweep runs
and no probe starts it: a certificate is planned and not checked). A carrier that gives a refusal or an
exception is `physverify.schemes.check`, `load_theory` + `judge` or `claims.check_claim` raising it: the command
lines above them catch `Malformed` only. The sweep runs on two trees: `physverify/` of the pin (PIN; the
directory given with --pin, e.g. `git archive dbcf669 physverify | tar -x -C <dir>`) and of the tree the script
is in. The child reports the file `physverify` was imported from and the driver checks that it is under the
tree (the check of benchmark/run_later.py, `at_pin`).

Not swept, noted: a literal with very many digits (10^4 characters and more) is not short. The parser reads a
literal of 4300 digits and gives the language's ValueError on one of 4301 (`sys.set_int_max_str_digits`: the
conversion of a decimal string to an integer), which is the exception of root cause 4 below at another place.

How to read `no answer`. It is "none within WALL seconds", not "none ever": with a limit of 150 s, on the
machine of the sweep, `(1+x)^300` as a flux answers after 20 s, `(1+x)^200*(1-x)^200` after 29 s and the parser
reads `1e10000000` after 47 s; `(1+x)^3000` gives none in 150 s, and a literal with an exponent of nine digits
or more gives none in any time we would wait. An input near a limit can fall on either side of it from one run
to the next, and near both limits on either of two: a process that reaches the address-space limit while its
stack grows dies of signal 11 and is recorded as `exception: the process ended with code -11`. The two trees
differ in physverify/cellaverage.py only, which no carrier reaches, so two columns that differ show such an
input and not a difference of the code (`counts` lists them).

The root causes we see in the table (tests/test_no_answer_sweep.py has one strict xfail for each):
1. a decimal literal is converted with Fraction(text), which computes 10**exponent exactly whatever the
   exponent: `expr._Parser.atom`, `expr._Parser._exponent`, and `schemes.undefined` / `expressions` for params;
2. an integer power is carried out whatever its exponent: `defined._pow`, `schemes.poly.power`,
   `tools.algebra` (`node`), `tools.eulerlagrange.qeval`;
3. an exact expansion has no budget of time or size: `schemes.poly.mul`, `defined._mul`;
4. a number of more than 4300 digits cannot be printed, and the ValueError of the language is not expected
   where numbers are printed: `schemes.poly.show`, `expr.to_str`, `expr._lean_rat`, `schemes.checks.consistency`;
5. min, max and minmod nested: `expr.piecewise` writes each argument several times, and the walks that do not
   share subtrees, and the sign cells of `schemes.poly`, grow as a power of the depth;
6. an OverflowError of the numeric library is not caught in `tools.eulerlagrange.neval`.

The table is docs/no_answer_sweep.json; tests/test_no_answer_sweep.py compares a small fixed subset with what
the sweep gives now. Test code, not trusted code: nothing under physverify/ imports it."""

from __future__ import annotations

import json
import os
import re
import signal
import subprocess
import sys
import sysconfig
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / "docs" / "no_answer_sweep.json"
PIN = "dbcf669"
WALL = 10                       # seconds for one probe, counted from the end of the child's imports
MEMORY = 2 << 30                # bytes of address space for one probe
IMPORT_WALL = 120               # seconds the child may take to import the checker (a loaded machine)
MAX_CHARS = 80

NO_ANSWER, MEMORY_LIMIT = f"no answer in {WALL} s", "memory limit"
OUTCOMES = ("answer", "refusal", NO_ANSWER, MEMORY_LIMIT, "exception")

CONTROL = "control"
CLASSES = {
    # what every carrier answers on an input of ordinary size: the sweep's own check of its carriers
    CONTROL: ("x", "2*x", "x^2/2", "1e3*x", "1/8"),
    "a literal with a huge exponent": (
        "1e1000", "1e100000", "1e10000000", "1e999999999", "70e7408073140154", "1.5E+999999999*x"),
    "a literal with a huge negative exponent": ("1e-1000", "1e-100000", "1e-999999999", "5e-7408073140154"),
    "an exponent written as a literal with an exponent": (
        "x^1e3", "x^1e9", "x^1e999999999", "x^(1/1e999999999)", "x^(-1e-999999999)"),
    "a power tower, an exponent that is no literal": ("9^9^9", "2^(2^64)", "x^(10^9)", "x^(x)", "2^x"),
    "a power with a huge integer exponent": (
        "x^1000", "x^100000", "x^1000000000", "2^1000000000", "(1+x)^300", "(1+x)^3000", "(1+x)^1000000",
        "x^(-1000000000)", "0^(-1000000000)", "(x-x)^(-1000000000)", "2^9999999999999999", "x^9999999999999999",
        "(2/3)^1000000000"),
    "a power with a huge rational exponent": (
        "x^(1/1000000000)", "x^(1000000001/1000000000)", "2^(1000000001/2)", "x^(-1000000001/2)"),
    "a product or a quotient whose expansion explodes": (
        "(1+x)^200*(1-x)^200", "(1+x)^2000*(1-x)^2000", "((1+x)^40)^40", "(1+x+x^2+x^3)^400",
        "1/(1+x)^100000", "((x+1)/(x-1))^1000", "(1+x)^99*(2+x)^99*(3+x)^99*(4+x)^99*(5+x)^99",
        "x^1000000000/x^1000000000"),
    "a function of a huge exact argument": (
        "sqrt(2^1000000000)", "sqrt(1e999999999)", "sqrt(x^1000000000)", "abs(x)^1000000000",
        "exp(1e999999999)", "exp(2^1000000000)", "exp(x^1000000000)", "log(1e-999999999)", "sin(9^999999999)",
        "cos(x)^1000000000", "min(x^1000000000, 1)", "exp(exp(exp(exp(exp(exp(exp(exp(1000))))))))",
        "exp(1000000000)", "log(0)"),
    "deep nesting": (
        "(" * 39 + "x" + ")" * 39, "-" * 79 + "x", "sqrt(" * 13 + "x" + ")" * 13, "abs(" * 15 + "x" + ")" * 15,
        "max(" * 11 + "x" + ",1)" * 11, "min(max(" * 5 + "x" + ",1),2)" * 5,
        "minmod(" * 7 + "x" + ",1)" * 7, "minmod(minmod(minmod(x,1),minmod(x,2)),minmod(minmod(x,3),minmod(x,4)))"),
}

# ---------------------------------------------------------------- the carriers (built in the child)

SCHEME = "schemes/advection-upwind.json"
SCHEME_CLAIMS = ["consistent", "conservative", "positive_under_cfl", "monotone_under_cfl"]
THEORY, DATA = "theories/newton-gravity.json", "data/kepler-earth.json"
DYNAMICS = "theories/pendulum-linear.json"
CLAIM = "claims/pendulum.json"
# carrier -> (what `x` is written as there, the example file)
CARRIERS = {
    "expr.parse": ("x", None),
    "scheme, pde.flux": ("u", SCHEME),
    "scheme, scheme.numerical_flux": ("uL", SCHEME),
    "scheme, a value under params": ("3", SCHEME),
    "theory, the right side of a law (with data)": ("a", THEORY),
    "theory, a dynamics law": ("th", DYNAMICS),
    "claim, the Lagrangian": ("th", CLAIM),
    "claim, the right side of an equation of motion": ("th", CLAIM),
}


def placed(text: str, carrier: str) -> str:
    """The input as it is written on the carrier: `x` as a whole name becomes the carrier's variable."""
    return re.sub(r"(?<![A-Za-z_0-9])x(?![A-Za-z_0-9])", CARRIERS[carrier][0], text)


def _probe(carrier: str, text: str, root: Path, tmp: Path) -> str:
    """Runs in the child, after the imports: the answer of the carrier on the input, as one string."""
    from physverify import expr

    if carrier == "expr.parse":
        return f"parsed, a `{expr.parse(text).kind}` node"
    path = tmp / "input.json"
    doc = json.loads((root / CARRIERS[carrier][1]).read_text())
    if carrier.startswith("scheme"):
        from physverify.schemes import check

        doc.pop("test", None)                            # the float order study is not what is probed
        doc["named_claims"] = list(SCHEME_CLAIMS)
        if carrier.endswith("pde.flux"):
            doc["pde"]["flux"] = text
        elif carrier.endswith("numerical_flux"):
            doc["scheme"]["numerical_flux"] = text
        else:
            doc["params"]["a"] = text
        return " ".join(f"{v['claim']}={v['verdict']}" for v in check(doc)["claims"])
    if carrier.startswith("theory"):
        from physverify import registry
        from physverify.judge import judge
        from physverify.planner import plan
        from physverify.theory import load_theory

        if "dynamics" in carrier:
            doc["dynamics"]["state"]["w"] = text
        else:
            doc["laws"][0]["rhs"] = text
        path.write_text(json.dumps(doc))
        th = load_theory(str(path))                      # the steps of physverify/__main__.py
        evidence = registry.load([str(root / DATA)] if "data" in carrier else [], registry.DEFAULT_ALPHA)
        return judge(th, evidence, plan(th, evidence)).verdict
    from physverify import claims

    if "Lagrangian" in carrier:
        doc["lagrangian"] = text
    else:
        doc["eom"][0]["rhs"] = text
    path.write_text(json.dumps(doc))
    return claims.check_claim(path)[1].verdict


def _frame(tb) -> str:
    """The innermost frame of physverify/ of a traceback: `file:function` (no line: the pin's differ)."""
    at = ""
    while tb is not None:
        name = tb.tb_frame.f_code.co_filename.replace(os.sep, "/")
        if "/physverify/" in name:
            at = f"physverify/{name.split('/physverify/')[-1]}:{tb.tb_frame.f_code.co_name}"
        tb = tb.tb_next
    return at


# The ValueError of the language on printing an integer of more than 4300 digits. It is raised by the interpreter
# in whatever frame formats the number, far from the input, and says nothing of the input: no refusal
_DIGITS = "Exceeds the limit ("


def child(carrier: str, root: str) -> None:
    """One probe: the input is read from stdin. Prints `ready <file of physverify>` after the imports, then one
    JSON line {"outcome", "at"}; near the limit the stack goes to stderr (faulthandler), for the driver."""
    import faulthandler

    import physverify
    from physverify import claims, expr, judge, planner, registry, schemes, theory  # noqa: F401: before the clock
    from physverify.schemes import poly

    text = sys.stdin.read()
    print("ready " + physverify.__file__, flush=True)
    faulthandler.enable(file=sys.stderr)                 # a fatal signal (a stack that cannot grow) leaves its stack
    faulthandler.dump_traceback_later(WALL - 1, exit=False, file=sys.stderr)
    with tempfile.TemporaryDirectory(prefix="no-answer-") as tmp:
        try:
            out = {"outcome": "answer: " + _probe(carrier, text, Path(root), Path(tmp)), "at": ""}
        except MemoryError as ex:
            out = {"outcome": MEMORY_LIMIT, "at": _frame(ex.__traceback__)}
        except (ValueError, poly.Undecided) as ex:
            if _DIGITS not in str(ex):
                out = {"outcome": f"refusal: {type(ex).__name__}: {str(ex)[:120]}", "at": ""}
            else:                                        # the language's, on a number too long to print
                out = {"outcome": f"exception: {type(ex).__name__}: {str(ex)[:120]}", "at": _frame(ex.__traceback__)}
        except Exception as ex:  # noqa: BLE001: the exception is the record
            out = {"outcome": f"exception: {type(ex).__name__}: {str(ex)[:120]}", "at": _frame(ex.__traceback__)}
    faulthandler.cancel_dump_traceback_later()
    print("result " + json.dumps(out), flush=True)


# ---------------------------------------------------------------- the driver

def _limits() -> None:
    import resource

    resource.setrlimit(resource.RLIMIT_AS, (MEMORY, MEMORY))


def _dumped_frame(stderr: str) -> str:
    """The innermost frame of physverify/ in a faulthandler dump (most recent call first)."""
    for m in re.finditer(r'File "([^"]+)", line \d+ in (\S+)', stderr):
        name = m[1].replace(os.sep, "/")
        if "/physverify/" in name:
            return f"physverify/{name.split('/physverify/')[-1]}:{m[2]}"
    return ""


def probe(tree: Path, carrier: str, text: str) -> dict:
    """One probe in its own subprocess and process group, with both limits: {"outcome", "at"}. `tree` holds the
    `physverify/` that is imported; the carriers' example files are read from this script's tree."""
    site = {sysconfig.get_paths()[k] for k in ("purelib", "platlib")}
    env = {**os.environ, "PYTHONPATH": os.pathsep.join([str(tree), *sorted(site)]), "PYTHONHASHSEED": "0",
           "PYTHONDONTWRITEBYTECODE": "1"}
    with tempfile.TemporaryDirectory(prefix="no-answer-probe-") as tmp:
        err = open(Path(tmp) / "stderr", "w+")
        p = subprocess.Popen([sys.executable, "-S", str(Path(__file__).resolve()), "--child", carrier, str(ROOT)],
                             cwd=tmp, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=err, text=True,
                             start_new_session=True, preexec_fn=_limits)
        try:
            p.stdin.write(placed(text, carrier))
            p.stdin.close()
            ready = _line(p, IMPORT_WALL)
            if not ready.startswith("ready "):
                err.seek(0)
                raise RuntimeError(f"the child did not start: {ready!r} {err.read()[-2000:]}")
            if not Path(ready[6:].strip()).resolve().is_relative_to(tree.resolve()):
                raise RuntimeError(f"physverify was imported from {ready[6:].strip()}, not from {tree}")
            end = time.monotonic() + WALL
            line = _line(p, WALL)
            while line and not line.startswith("result "):   # a carrier that prints: not the result
                line = _line(p, end - time.monotonic())
        finally:
            try:
                os.killpg(p.pid, signal.SIGKILL)         # the whole group, also after an answer
            except ProcessLookupError:
                pass
            code = p.wait()
            p.stdout.close()
        err.seek(0)
        dumped = err.read()
        err.close()
    if line is None:
        return {"outcome": NO_ANSWER, "at": _dumped_frame(dumped)}
    if not line:                                         # the child ended without its line
        if "MemoryError" in dumped:
            return {"outcome": MEMORY_LIMIT, "at": _dumped_frame(dumped)}
        # a death by signal 11 here is, as far as we saw, the stack failing to grow at the address-space limit
        return {"outcome": f"exception: the process ended with code {code}", "at": _dumped_frame(dumped)}
    return json.loads(line[7:])


def _line(p, seconds: float):
    """The next line of the child's output; "" if it ended without one; None if none came in time."""
    import select

    end = time.monotonic() + seconds
    while True:
        left = end - time.monotonic()
        if left <= 0:
            return None
        if select.select([p.stdout], [], [], left)[0]:
            return p.stdout.readline()


def inputs() -> list[tuple[str, str]]:
    return [(cls, text) for cls, texts in CLASSES.items() for text in texts]


def kind(outcome: str) -> str:
    """Which of OUTCOMES an outcome string is."""
    return next(k for k in OUTCOMES if outcome == k or outcome.startswith(k + ":"))


def sweep(pin: Path, state: Path | None = None, only=None, say=None) -> dict:
    """The table. `only`: a list of (class, input, carrier) to probe instead of all (the test). `state`: a
    JSON-lines file of probes done, read first and appended to, so that a sweep that was stopped goes on."""
    done = {}
    if state and state.is_file():
        for row in map(json.loads, state.read_text().splitlines()):
            done[row["tree"], row["carrier"], row["input"]] = row["result"]
    rows = []
    for cls, text in inputs():
        assert len(text) <= MAX_CHARS, (len(text), text)
        for carrier in CARRIERS:
            if only is not None and (cls, text, carrier) not in only:
                continue
            got = {}
            for name, tree in (("at_pin", pin), ("on_main", ROOT)):
                key = (name, carrier, text)
                if key not in done:
                    done[key] = probe(tree, carrier, text)
                    if state:
                        with state.open("a") as f:
                            f.write(json.dumps({"tree": name, "carrier": carrier, "input": text, "result": done[key]}) + "\n")
                    if say:
                        say(f"{name} | {carrier} | {text[:50]} | {done[key]['outcome'][:90]} | {done[key]['at']}")
                got[name] = done[key]
            rows.append({"class": cls, "input": text, "carrier": carrier, "written": placed(text, carrier),
                         "at_pin": got["at_pin"]["outcome"], "on_main": got["on_main"]["outcome"],
                         "at": {k: v["at"] for k, v in got.items()}})
    return {"about": "The no-answer sweep (tools/no_answer_sweep.py --pin <dir> --write <this file>; never edited by "
                     "hand): short expression strings, by class, put on each carrier, each probe in its own "
                     "subprocess with a time limit and an address-space limit. `at_pin`: the outcome on physverify/ "
                     f"of {PIN}; `on_main`: on the tree the table was written from. An outcome is `answer: ...`, "
                     f"`refusal: ...`, `{NO_ANSWER}`, `{MEMORY_LIMIT}` or `exception: ...`. `at`: for the last "
                     "three, the innermost function of physverify/ on the stack (file:function). `written`: the "
                     "input as the carrier holds it (`x` is the carrier's variable).",
            "pin": PIN, "limits": {"wall_seconds": WALL, "address_space_bytes": MEMORY, "max_chars": MAX_CHARS},
            "classes": {c: list(t) for c, t in CLASSES.items()},
            "carriers": {c: {"x": x, "example": f} for c, (x, f) in CARRIERS.items()},
            "probes": rows}


def counts(table: dict) -> dict:
    """The integers a reader wants, from the table, the control class apart. `no verdict` is any of the three
    outcomes that are neither an answer nor a refusal (no answer in the time, the memory limit, an exception).
    Per tree: the probes of each kind, the inputs with a probe of each kind on some carrier, the inputs with no
    verdict on some carrier and those with no answer in the time on some carrier, and the functions on the
    stack. `by class and carrier`: for each class, the inputs of it, and per carrier how many of them have no
    verdict there ([at the pin, on main]). `the two trees differ in kind`: the (input, carrier) pairs whose two
    columns are of different kinds."""
    rows = [r for r in table["probes"] if r["class"] != CONTROL]
    texts = list(dict.fromkeys(r["input"] for r in rows))
    bad = OUTCOMES[2:]
    out = {"inputs": len(texts), "classes": len({r["class"] for r in rows}), "carriers": len(table["carriers"]),
           "probes per tree": len(rows)}
    for col in ("at_pin", "on_main"):
        for k in OUTCOMES:
            hit = [r for r in rows if kind(r[col]) == k]
            out[f"{col}: probes, {k}"] = len(hit)
            out[f"{col}: inputs with a probe, {k}"] = len({r["input"] for r in hit})
        none = [r for r in rows if kind(r[col]) in bad]
        out[f"{col}: probes with no verdict"] = len(none)
        out[f"{col}: inputs with no verdict on some carrier"] = len({r["input"] for r in none})
        out[f"{col}: functions on the stack"] = sorted({r["at"][col] for r in none} - {""})
    out["by class and carrier"] = {
        cls: {"inputs": len(table["classes"][cls]),
              **{c: [sum(kind(r[col]) in bad for r in rows if (r["class"], r["carrier"]) == (cls, c))
                     for col in ("at_pin", "on_main")] for c in table["carriers"]}}
        for cls in table["classes"] if cls != CONTROL}
    out["the two trees differ in kind"] = [[r["input"], r["carrier"]] for r in rows
                                           if kind(r["at_pin"]) != kind(r["on_main"])]
    return out


def text_of(table: dict) -> str:
    return json.dumps(table, indent=1, ensure_ascii=False) + "\n"


def main(argv: list[str]) -> int:
    if "--child" in argv:
        i = argv.index("--child")
        child(argv[i + 1], argv[i + 2])
        return 0
    if "--pin" not in argv:
        print(__doc__)
        return 2
    pin = Path(argv[argv.index("--pin") + 1])
    # physverify/judge.py imports the Lean backend, which makes lean/build_certs beside physverify/ at import
    # (no Lean runs in a probe): a pin directory that holds only physverify/ gets an empty lean/
    (pin / "lean").mkdir(exist_ok=True)
    state = Path(argv[argv.index("--state") + 1]) if "--state" in argv else None
    table = sweep(pin, state, say=lambda s: print(s, flush=True))
    if "--write" in argv:
        Path(argv[argv.index("--write") + 1]).write_text(text_of(table))
        print(json.dumps(counts(table), indent=1))
        return 0
    same = TABLE.is_file() and TABLE.read_text() == text_of(table)
    print(f"{TABLE.relative_to(ROOT)}: " + ("is what the sweep gives" if same else "NOT what the sweep gives"))
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
