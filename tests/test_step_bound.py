"""The calculated rounding bound of one step and of N steps (research/lagrangian-to-code/STEP_BOUND.md), without Lean.

The bound is proved in Lean; check_step_bound.json records the run. Here: the record belongs to the files, the generated
files are what the script writes, the script refuses what it must refuse, and the TESTs at the end compare the bounds with
binary64 steps from random starts and with runs of 3000 steps."""
from __future__ import annotations

import json
import random
import re
import subprocess
import sys
from fractions import Fraction as Fr
from math import sqrt
from pathlib import Path

import pytest

from physverify.expr import parse, to_lean
from physverify.kernel import run_float

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "research/lagrangian-to-code/lean"
RECORD = json.loads((DIR / "check_step_bound.json").read_text())
NOTE = (ROOT / "research/lagrangian-to-code/STEP_BOUND.md").read_text()
U = Fr(1, 2 ** 53)
CASES = ("q_E1", "q_E1024", "qbox_E1", "qbox_E1024", "s_E1", "s_E1024")


def ask(body: str):
    """Run statements about the checker `c` and its generator `g` in a process of their own; they set `out`."""
    code = (f"import sys, json\nsys.dont_write_bytecode = True\nsys.path.insert(0, {str(DIR)!r})\n"
            f"import check_step_bound as c\nfrom fractions import Fraction as F\ng = c.gen\n{body}\nprint(json.dumps(out))\n")
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=ROOT, timeout=120)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def certificates() -> dict:
    out = ask("out = {n: [case[0][0], case[0][1], {k: str(v) if not isinstance(v, tuple) else list(map(str, v))"
              " for k, v in g.propose(*case).items() if v is not None}, g.in_units(g.propose(*case))]"
              " for n, case in g.CASES.items()}")
    number = lambda v: [Fr(x) for x in v] if isinstance(v, list) else Fr(v)  # noqa: E731
    return {n: (d, coefs, {k: number(v) for k, v in cert.items()}, table) for n, (d, coefs, cert, table) in out.items()}


@pytest.fixture(scope="module")
def certs() -> dict:
    return certificates()


def test_the_record_belongs_to_the_files():
    now = ask("from pathlib import Path\nout = [c.hashes(), c.sha256(Path(c.__file__)), c.HEADERS, c.theorems(),"
              " c.sha256(c.LEAN / 'lake-manifest.json'), (c.LEAN / 'lean-toolchain').read_text().strip(),"
              " [p for p in c.hashes() if p.endswith('.lean') and c.FORBIDDEN.search((c.ROOT / p).read_text())]]")
    sources, checker, headers, theorems, manifest, toolchain, forbidden = now
    assert sources == RECORD["sources"] and checker == RECORD["check_py_sha256"] and headers == RECORD["headers"]
    assert manifest == RECORD["lake_manifest_sha256"] and toolchain == RECORD["toolchain"]
    assert not forbidden
    assert list(RECORD["axioms"]) == [t for ts in theorems.values() for t in ts]


def test_axioms_and_limits_of_the_recorded_run():
    assert set().union(*RECORD["axioms"].values()) == {"propext", "Classical.choice", "Quot.sound"}
    assert all(r["exit"] == 0 and r["peak_kb"] < 6 * 1024 ** 2 for r in RECORD["runs"].values())
    assert max(RECORD["runs"][m]["wall_s"] for m in ("StepBoundQ", "StepBoundS")) < 300
    for name in ("evalB_sound", "iterate_sound", "step_sound", "q_E1_step", "qbox_E1024_step", "s_E1_step",
                 "energy_nonneg", "run_sound", "run_relative", "run_exists", "potQ_run_exists", "potS_run_exists"):
        assert name in RECORD["axioms"]


def test_the_generated_files_are_what_the_script_writes():
    assert ask("out = [m for m, text in g.FILES.items() if text() != c.text_of(m)]") == []


def test_every_wrong_certificate_has_a_lean_theorem():
    """They compiled in the recorded run, so Lean refuses each of these."""
    wrong = (DIR / "StepBoundWrong.lean").read_text()
    names = [f"{p}_{x}" for p in ("q_E1", "s_E1") for x in ("R_small", "eta_small", "L_small", "c_small", "one")]
    names += [f"{p}_N_large" for p in CASES]
    for name in names + ["stiff_E1_step"]:
        assert re.search(rf"theorem {name} : [^\n]* = false := by\s+decide \+kernel", wrong), name
        assert name in RECORD["axioms"]
    for name in ("sixth_refused", "sixth_no_double", "flipped_no_pot", "q_E1_start_high", "s_E1_start_high"):
        assert re.search(rf"^theorem {name}\b", wrong, re.M) and name in RECORD["axioms"], name


def test_n_steps_of_every_certificate(certs):
    """The N-step theorem of each case has the N and the energy of its certificate, a start with H <= 2 E and nothing
    more, and a run that meets its hypotheses. One step more is refused in StepBoundWrong.lean and by the arithmetic."""
    wrong = (DIR / "StepBoundWrong.lean").read_text()
    for name in CASES:
        _, _, cert, _ = certs[name]
        n, e, text = int(cert["N"]), cert["E"], (DIR / f"StepBound{name[0].upper()}.lean").read_text()
        for kind in ("run", "relative"):
            statement = re.search(rf"^theorem {name}_{kind} (.*?) := by", text, re.M | re.S)[1]
            assert f"(hN : N ≤ {n})" in statement
            assert re.search(rf"\(hH : [^≤]* ≤ 2 \* \({str(e).replace('/', ' / ')}\)\)\n", statement)
            assert "(r : ∀ n < N, RExec" in statement and f"{name}_{kind}" in RECORD["axioms"]
        assert re.search(rf"^theorem {name}_exists : ∃", text, re.M) and f"{name}_exists" in RECORD["axioms"]
        assert f"theorem {name}_N_large : ({{ {name} with N := {n + 1} }} : Cert)" in wrong
        assert n * cert["c"] * U * e <= 2 * e / 1024 < (n + 1) * cert["c"] * U * e


@pytest.mark.parametrize("program, reason", [
    ("(S[0].replace('0.125', '(1/6)'), ('0.5', '0.25', '1/6'))", "the coefficient 1/6 is not a double"),
    ("(S[0].replace('0.125', '0.1'), ('0.5', '0.25', '0.1'))", "the coefficient 1/10 is not a double"),
    ("(S[0].replace('0.5 +', '0.5 -'), S[1])", "D is not the difference quotient"),
    ("(S[0].replace('0.25*(q*q + y*y)', '0.25*(q*q - y*y)'), S[1])", "D is not the difference quotient"),
    ("STIFF", "18 iterations do not reach rounding level"),
    ("('(q + y)*200', ('200', '0', '0'))", "no ball"),
    ("('(q + y)*(0.5 + (-0.25)*(q*q + y*y))', ('0.5', '-0.25', '0'))", "can be negative"),
    ("('(q + y)/2', ('0.5', '0', '0'))", "not supported"),
    ("(Q[0], Q[1])", "reads w, which has no window"),
])
def test_the_script_refuses(program, reason):
    why = ask(f"Q, S, STIFF = g.Q, g.S, g.STIFF\ntry:\n    g.propose({program}, F(1), g.ONLY_H)\n    out = 'accepted'\n"
              "except g.Refused as e:\n    out = str(e)")
    assert reason in why


# --- TEST: binary64 steps against the certificates ---

def program(d: str, iterations: int = 18) -> list:
    y, m = parse("q + h*m"), parse(f"p - (0.5*h)*({d})")
    return [("m", parse("p")), *[("y", y), ("m", m)] * iterations, ("q", y), ("p", parse("2*m - p"))]


def test_the_program_that_runs_is_the_lean_program(certs):
    """`program` above against yE, mE, iter, initStep, finalStep and prog; and each D against potQ.D, potS.D."""
    text = {m: (DIR / f"StepBound{m}.lean").read_text() for m in ("Iterate", "Family", "Q", "S")}
    index = {"q": 0, "p": 1, "h": 2, "lam": 3, "w": 4, "m": 5, "y": 6}
    lean = lambda e: to_lean(e, index)[1:-1]  # noqa: E731
    d = parse(certs["s_E1"][0])
    first, y, m, *_, q, p = program(certs["s_E1"][0])
    assert f"def yE : Expr := {lean(y[1])}\n" in text["Iterate"] and q[1] == y[1]
    assert f"def mE (D : Expr) : Expr := {lean(m[1]).replace(to_lean(d, index), 'D')}\n" in text["Iterate"]
    assert "def iter (D : Expr) : Prog := [(6, yE), (5, mE D)]\n" in text["Iterate"]
    assert f"def initStep : Prog := [(5, {to_lean(first[1], index)[1:-1]})]\n" in text["Family"]
    assert f"def finalStep : Prog := [(0, yE), (1, {lean(p[1])})]\n" in text["Family"]
    assert ("def prog (D : Expr) (J : ℕ) : Prog := initStep ++ (List.replicate J (iter D)).flatten ++ finalStep\n"
            in text["Family"])
    for name, module in (("q_E1", "Q"), ("s_E1", "S")):
        assert f"def pot{module} : Pot where\n  D := {to_lean(parse(certs[name][0]), index)}\n" in text[module]


def exact(text: str, env: dict) -> Fr:
    return Fr(eval(re.sub(r"\d+\.\d+|\d+", lambda x: f"Fr('{x[0]}')", text), {"Fr": Fr}, env))  # our own short texts


def hamiltonian(coefs: list, env: dict) -> Fr:
    e = {k: Fr(v) for k, v in env.items()}
    a = [exact(c, e) for c in coefs]
    return e["p"] ** 2 / 2 + a[0] * e["q"] ** 2 + a[1] * e["q"] ** 4 + a[2] * e["q"] ** 6


def random_start(rng, coefs: list, cert: dict, low: Fr = Fr(0)) -> dict:
    """A start with low <= H <= 2 E (1 + 2^-10), and parameters in the windows, often at their ends."""
    top = 2 * cert["E"] * (1 + Fr(1, 1024))
    while True:
        env = {"q": rng.uniform(-1, 1) * float(cert["Qb"]), "p": rng.uniform(-1, 1) * float(cert["Pb"])}
        for k in ("h", "lam", "w"):
            lo, hi = map(float, cert.get(k, (1, 1)))
            env[k] = rng.choice((lo, hi, rng.uniform(lo, hi)))
        if low <= hamiltonian(coefs, env) <= top:
            return env


def change(d: str, coefs: list, cert: dict, env: dict, iterations: int = 18) -> Fr:
    """|H after - H before| in units of u E, exactly."""
    after = run_float(program(d, iterations), env)
    return abs(hamiltonian(coefs, env | {k: after[k] for k in "qp"}) - hamiltonian(coefs, env)) / (U * cert["E"])


def largest(d: str, coefs: list, cert: dict, starts: int) -> Fr:
    rng = random.Random(2738)
    return max(change(d, coefs, cert, random_start(rng, coefs, cert)) for _ in range(starts))


@pytest.mark.parametrize("name", CASES)
def test_steps_from_random_starts_are_below_the_certificate(certs, name):
    d, coefs, cert, _ = certs[name]
    assert Fr(1, 2) < largest(d, coefs, cert, 1000) < cert["c"]


def drift(d: str, coefs: list, cert: dict, steps: int) -> tuple[Fr, Fr, Fr]:
    """A run from the start of `<name>_exists`. The largest of |H_n - H_0| / (u E) and of |H_n - H_0| / (n c u E), and the
    largest H_n; all exact."""
    env = {"q": 0.0, "p": 1.5 * sqrt(cert["E"]), "h": 0.125, "lam": 1.0, "w": 1.0}
    text, start = program(d), hamiltonian(coefs, env)
    assert 0 < start <= 2 * cert["E"]
    far = share = high = Fr(0)
    for n in range(1, steps + 1):
        after = run_float(text, env)
        env |= {k: after[k] for k in "qp"}
        energy = hamiltonian(coefs, env)
        off = abs(energy - start) / (U * cert["E"])
        far, share, high = max(far, off), max(share, off / (n * cert["c"])), max(high, energy)
    return far, share, high


@pytest.mark.parametrize("name", ["q_E1", "q_E1024", "s_E1", "s_E1024"])
def test_a_run_of_3000_steps_is_below_n_times_the_bound(certs, name):
    d, coefs, cert, _ = certs[name]
    far, share, high = drift(d, coefs, cert, 3000)
    assert far > 1 and 0 < share < 1 and high <= 2 * cert["E"] * (1 + Fr(1, 1024))


@pytest.mark.parametrize("name", ["q_E1", "s_E1"])
def test_one_iteration_breaks_the_bound(certs, name):
    """So the refusal of J = 1 in StepBoundWrong.lean is not only a weakness of the calculation."""
    d, coefs, cert, _ = certs[name]
    assert change(d, coefs, cert, random_start(random.Random(1), coefs, cert, cert["E"]), 1) > 1000 * cert["c"]


# --- the note ---

def test_the_table_of_the_note(certs):
    """The proved numbers of the note are those of the certificates, and at most 4 times their targets."""
    rows = {m[1]: [float(x) for x in re.findall(r"[\d.]+", m[2])]
            for m in re.finditer(r"^\| `(\w+)` \|[^|]*\| (.*) \|$", NOTE, re.M)}
    assert set(rows) == set(certs)
    for name, (l_target, l, r_target, r, i_target, i, c_target, c, n_target, n, measured) in rows.items():
        table = certs[name][3]
        for shown, value, digits in ((l, table["L"], 3), (r, table["R"], 3), (i, table["iterate"], 2), (c, table["c"], 1),
                                     (n, table["log2N"], 1)):
            assert abs(shown - value) <= 0.51 * 10 ** -digits, name
        assert i <= 4 * i_target and c <= 4 * c_target and measured < c


def test_the_note_quotes_the_theorem():
    quotes = re.findall(r"```lean\n(.*?)```", NOTE, re.S)
    assert quotes
    text = "".join("".join((DIR / f"StepBound{m}.lean").read_text() for m in ("Family", "Run", "Q", "S")).split())
    for q in quotes:
        assert "".join(q.split()) + ":=by" in text


if __name__ == "__main__":      # the measured columns: uv run python tests/test_step_bound.py [step|run] [case] [starts|steps]
    kind, case, count = sys.argv[1], sys.argv[2], int(sys.argv[3])
    d, coefs, cert, _ = certificates()[case]
    if kind == "step":
        print(case, count, float(largest(d, coefs, cert, count)), "of", float(cert["c"]), "u E")
    else:
        far, share, _ = drift(d, coefs, cert, count)
        print(case, count, "steps: drift", float(far), "u E, n c =", float(count * cert["c"]), "; largest share", float(share))
