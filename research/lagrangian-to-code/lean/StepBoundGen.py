"""Propose the certificates of the rounding bound, and write StepBoundQ.lean, StepBoundS.lean and StepBoundWrong.lean.

    uv run python research/lagrangian-to-code/lean/StepBoundGen.py [--write]

Nothing here is trusted. The script repeats the integer arithmetic of `evalB` (StepBoundEval.lean) to find numbers that
pass; Lean then computes and compares again. A mistake here gives a file that does not compile, or a worse bound.

`propose` refuses (`Refused`) with the reason: a coefficient that is not a double, a D that is not the difference
quotient of the potential, no ball, no contraction, or more iterations needed than `MAX_J`.
"""
import argparse
import sys
from fractions import Fraction as F
from math import ceil, floor, frexp, isqrt, log, log1p, log2, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from physverify.expr import E as Node, parse, to_lean, to_str  # noqa: E402

INDEX = {"q": 0, "p": 1, "h": 2, "lam": 3, "w": 4, "m": 5, "y": 6}
J = 18           # the smallest number of iterations that `propose` chooses
MAX_J = 96       # the largest: the largest count measured in STEP_BOUND.md, "The number of iterations"
ONE = 1 << 80
U = F(1, 2**53)

# D, the coefficients of q^2, q^4 and q^6, and the parameters that they read.
Q = ("(q + y)*(0.5*(w*w) + (0.25*lam)*(q*q + y*y))", ("0.5*(w*w)", "0.25*lam", "0"))
S = ("(q + y)*(0.5 + (0.25*(q*q + y*y) + 0.125*((q*q)*(q*q) + (q*q)*(y*y) + (y*y)*(y*y))))", ("0.5", "0.25", "0.125"))
STIFF = ("(q + y)*(0.03125 + ((q*q)*(q*q) + (q*q)*(y*y) + (y*y)*(y*y)))", ("0.03125", "0", "1"))
H = (F(1, 8), F(1, 8))
POINT = {"h": H, "lam": (F(1), F(1)), "w": (F(1), F(1))}
BOX = {"h": H, "lam": (F(1), F(17, 16)), "w": (F(1), F(17, 16))}
ONLY_H = {"h": H}
CASES = {  # name in Lean: program, E, windows
    "q_E1": (Q, F(1), POINT), "q_E1024": (Q, F(1, 1024), POINT),
    "qbox_E1": (Q, F(1), BOX), "qbox_E1024": (Q, F(1, 1024), BOX),
    "s_E1": (S, F(1), ONLY_H), "s_E1024": (S, F(1, 1024), ONLY_H),
}


class Refused(Exception):
    """No certificate, and why."""


# --- the arithmetic of StepBoundEval.lean, in units of 2^-80 ---

def up(q: F) -> int:
    return q.numerator * ONE // q.denominator + 1


def mul_up(a: int, b: int) -> int:
    return a * b // ONE + 1


def finish(lo: int, hi: int, err: int) -> tuple:
    size = max(-lo, hi) + err
    if size > 10**9 * ONE:
        raise Refused("a value above 10^9")
    return lo, hi, err + size // 2**53 + 2


def ev(e: Node, bounds: dict) -> tuple:
    """`evalB`: (lo, hi, err) of an expression."""
    k = e.kind
    if k == "var":
        if e.name not in bounds:
            raise Refused(f"the expression reads {e.name}, which has no window")
        return bounds[e.name]
    if k == "lit":
        n = e.q.numerator * (ONE // e.q.denominator)
        return n, n, 0
    a = ev(e.args[0], bounds)
    if k == "neg":
        return -a[1], -a[0], a[2]
    b = ev(e.args[1], bounds)
    if k == "sub":
        b, k = (-b[1], -b[0], b[2]), "add"
    if k == "add":
        return finish(a[0] + b[0], a[1] + b[1], a[2] + b[2])
    pairs = [(x, y) for x in a[:2] for y in b[:2]]
    size_a, size_b = max(-a[0], a[1]), max(-b[0], b[1])
    return finish(min(x * y // ONE for x, y in pairs), max(mul_up(x, y) for x, y in pairs),
                  mul_up(size_a, b[2]) + mul_up(size_b, a[2]) + mul_up(a[2], b[2]))


# --- what is refused before any calculation ---

def not_a_double(q: F) -> str:
    return (f"the coefficient {q} is not a double: the program would use its rounded value and conserve another energy. "
            "Write the potential with the coefficient that the program really uses")


def check_text(e: Node) -> None:
    """Only + - * and literals that are short dyadic rationals."""
    if e.kind == "lit" and (ONE % e.q.denominator or abs(e.q.numerator) > 10**9):
        raise Refused(not_a_double(e.q))
    if e.kind == "div" and all(a.kind == "lit" for a in e.args):
        value = e.args[0].q / e.args[1].q
        if ONE % value.denominator:
            raise Refused(not_a_double(value))
        raise Refused(f"write the quotient {to_str(e)} as one literal")
    if e.kind not in ("var", "lit", "neg", "add", "sub", "mul"):
        raise Refused(f"the operation {e.kind} is not supported")
    for a in e.args:
        check_text(a)


def exact(e: Node, env: dict) -> F:
    if e.kind == "var":
        return env[e.name]
    if e.kind == "lit":
        return e.q
    a = [exact(x, env) for x in e.args]
    return -a[0] if e.kind == "neg" else {"add": F.__add__, "sub": F.__sub__, "mul": F.__mul__}[e.kind](*a)


def fam_v(a, q):
    return a[0] * q**2 + a[1] * q**4 + a[2] * q**6


def fam_d(a, q, y):
    return (q + y) * (a[0] + a[1] * (q * q + y * y) + a[2] * (q**4 + q * q * y * y + y**4))


def fam_k(a, q, y):
    """The bound of dD/dy at |q| <= q, |y| <= y."""
    return (a[0] + a[1] * (q * q + 2 * q * y + 3 * y * y)
            + a[2] * (q**4 + 2 * q**3 * y + 3 * q * q * y * y + 4 * q * y**3 + 5 * y**4))


def check_quotient(d: Node, coefs: list) -> None:
    """D against the family at some rational points. Lean proves it for all points (`Pot.hD`)."""
    for i in range(1, 25):
        env = {n: F(i * k % 17 - 8, 1 + (i + k) % 5) for n, k in (("q", 3), ("y", 5), ("lam", 7), ("w", 11))}
        if exact(d, env) != fam_d([exact(c, env) for c in coefs], env["q"], env["y"]):
            raise Refused("D is not the difference quotient of the potential with these coefficients")


# --- the proposal ---

def grid(x: F, bits: int = 14) -> F:
    """x > 0, rounded up to a dyadic rational with `bits` significant bits."""
    scale = F(2) ** (bits - frexp(float(x))[1])
    return F(ceil(x * scale)) / scale


def root_up(x: F) -> F:
    return F(isqrt(x.numerator * 2**80 // x.denominator) + 1, 2**40)


def smallest_count(contraction: F, first: F, goal: F) -> int:
    """The smallest j >= J with contraction^j * first <= goal. The logarithm is a guess, the comparisons are exact.
    Above 10000 the guess is the answer: it is far above the cap, and the exact powers would be too long."""
    per_step = log(contraction) if 2 * contraction < 1 else log1p(float(contraction - 1))  # not 0, however near 1 it is
    j = max(J, ceil(log(goal / first) / per_step))
    if j > 10000:
        return j
    while contraction**j * first > goal:
        j += 1
    while j > J and contraction**(j - 1) * first <= goal:
        j -= 1
    return j


def propose(program: tuple, energy: F, box: dict, count: int | None = None) -> dict:
    """The numbers of a certificate, with the number J of iterations: the smallest from 18 on that leaves a residual of at
    most 1/16 of the rounding part S0. A given `count` is taken as it is, also if it is not enough (a wrong certificate)."""
    d, coefs = parse(program[0]), [parse(c) for c in program[1]]
    for e in (d, *coefs):
        check_text(e)
    check_quotient(d, coefs)
    windows = {k: (int(lo * ONE), int(hi * ONE), 0) for k, (lo, hi) in box.items()}
    a = [ev(c, windows) for c in coefs]
    lo, hi = [F(x[0], ONE) for x in a], [F(x[1], ONE) for x in a]
    if min(lo) < 0:
        raise Refused("a coefficient of the potential can be negative")
    h = box["h"][1]
    h_max = 2 * energy * (1 + F(1, 1024))
    hb = h_max * (1 + F(1, 2**30))
    if fam_v(lo, F(1024)) <= hb:
        raise Refused("no ball: the energy does not bound q")
    below, qb = F(0), F(1024)
    while qb - below > F(1, 2**18):
        middle = (below + qb) / 2
        below, qb = (below, middle) if fam_v(lo, middle) > hb else (middle, qb)
    pb = grid(root_up(2 * hb), 16)
    y_text, m_text = parse("q + h*m"), parse(f"p - (0.5*h)*({program[0]})")

    def iterate(r: F) -> tuple:
        ball = windows | {k: (-up(v), up(v), 0) for k, v in (("q", qb), ("p", pb), ("m", r))}
        y = ev(y_text, ball)
        return y, ev(m_text, ball | {"y": y})

    unit = F(1, 2**14)
    r = ceil(pb / unit) * unit
    while True:
        y, m = iterate(r)
        need = F(max(-m[0], m[1]) + m[2], ONE)
        if need <= r:
            break
        r = ceil(need / unit) * unit
        if r > 1000:
            raise Refused("no ball: the bound of |m| grows without limit")
    eta = grid(F(m[2], ONE))
    contraction = grid(h * h / 2 * fam_k(hi, qb, qb + h * r), 12)
    if contraction >= 1:
        raise Refused(f"no contraction: L = {float(contraction):.3f}")
    s0 = grid((1 + contraction) * eta / (1 - contraction))
    first = h / 2 * fam_d(hi, qb, qb + h * r)
    j = count or smallest_count(contraction, first, s0 / 16)
    if count is None and j > MAX_J:
        raise Refused(f"too many iterations: L = {float(contraction):.3f}, so {j} are needed, and the cap is {MAX_J}")
    rho = grid(contraction**j * first + s0)
    dq, dp = grid(F(y[2], ONE)), grid(pb * U + F(1, ONE))
    parts = 2 * r * rho, dq * fam_d(hi, qb, qb + dq), dp * (pb + dp / 2)
    c = F(ceil(sum(parts) / (U * energy) * 16), 16)
    return {"h": box["h"], "lam": box.get("lam"), "w": box.get("w"), "E": energy, "Hb": hb, "Qb": qb, "Pb": pb, "R": r,
            "eta": eta, "L": contraction, "S0": s0, "rho": rho, "dq": dq, "dp": dp, "c": c,
            "J": j, "N": floor(F(1, 2**9) / (c * U))}


def in_units(cert: dict) -> dict:
    """The numbers of the table in STEP_BOUND.md."""
    s = sqrt(2 * cert["E"])
    parts = 2 * cert["R"] * cert["rho"] / (U * cert["E"])
    return {"L": float(cert["L"]), "R": float(cert["R"]) / (s * sqrt(2 * (1 + 2**-10))), "iterate": float(cert["eta"] / U) / s,
            "c": float(cert["c"]), "c_iteration": float(parts), "log2N": log2(cert["N"])}


# --- the Lean files ---

def rat(q: F) -> str:
    """A rational for Lean, with a large power of two written as a power."""
    k = q.denominator.bit_length() - 1
    if k > 10 and q.denominator == 1 << k:
        return f"{q.numerator} / 2 ^ {k}"
    return str(q.numerator) if q.denominator == 1 else f"{q.numerator} / {q.denominator}"


def units(window) -> str:
    def one(x: F) -> str:
        n = int(x * ONE)
        k = (n & -n).bit_length() - 1
        return f"2 ^ {k}" if n == 1 << k else f"{n >> k} * 2 ^ {k}"
    return f"({one(window[0])}, {one(window[1])})"


def lean_cert(name: str, cert: dict) -> str:
    def field(k: str) -> str:
        v = cert[k]
        if k in ("lam", "w"):
            return "none" if v is None else f"some {units(v)}"
        return units(v) if k == "h" else str(v) if k == "N" else rat(v)
    rows = (("h", "lam", "w"), ("E", "Hb", "Qb", "Pb"), ("R", "eta", "L"), ("S0", "rho", "dq", "dp"), ("c", "N"))
    body = "\n    ".join(", ".join(f"{k} := {field(k)}" for k in row) + ("," if row != rows[-1] else " }") for row in rows)
    return f"def {name} : Cert :=\n  {{ {body}\n"


def lean_pot(name: str, program: tuple) -> str:
    texts = [to_lean(parse(t), INDEX) for t in (program[0], *program[1])]
    fields = "\n".join(f"  {f} := {t}" for f, t in zip(("D", "a₁", "a₂", "a₃"), texts))
    return f"def {name} : Pot where\n{fields}\n  hD := by intro env; simp only [Expr.eval, famD]; push_cast; ring\n"


NAMES = {"h": ("hh", "env 2"), "lam": ("hl", "env 3"), "w": ("hw", "env 4")}


def lean_case(name: str, cert: dict, pot: str, program: str, energy: str, energy_eq: str, energy_def: str,
              coefs: str, same_program: str = "") -> str:
    windows = {k: cert[k] for k in NAMES if cert[k] is not None}
    hyps, steps = [], []
    for k, (hyp, var) in NAMES.items():
        w = cert[k]
        intro = "" if k == "h" else "intro r hr; "
        if w is None:
            steps.append(f"  · {intro}simp [{name}] at hr")
            continue
        point = w[0] == w[1]
        hyps.append(f"({hyp} : {var} = {rat(w[0])})" if point else f"({hyp} : {rat(w[0])} ≤ {var} ∧ {var} ≤ {rat(w[1])})")
        take = "" if k == "h" else "obtain rfl := Option.some.inj hr; "
        steps.append(f"  · {intro}{take}" + (f"norm_num [{name}, val, {hyp}]" if point else
                                             f"constructor <;> norm_num [val] <;> linarith [{hyp}.1, {hyp}.2]"))
    hyp = " ".join(hyps)
    uses = " ".join(NAMES[k][0] for k in windows)
    e, eta = rat(cert["E"]), rat(cert["eta"] / U)
    cast = lambda k, v: f"(show ({name}.{k} : ℝ) = {v} by norm_num [{name}])"  # noqa: E731
    of = lambda env: energy.format(q=f"({env} 0)", p=f"({env} 1)")  # noqa: E731
    at = lambda n: of("env").replace("env", f"z {n}")  # noqa: E731
    p0 = F(3, 2) * F(isqrt(cert["E"].numerator), isqrt(cert["E"].denominator))
    start_in = " ∧ ".join(f"({x[1:-1].split(' : ')[1]})" for x in hyps).replace("env", "z 0")
    log_n = cert["N"].bit_length() - 1
    run_hyps = f"""{{z : ℕ → ℕ → ℝ}} {{tr : ℕ → List Check}} {{N : ℕ}} (hN : N ≤ {cert['N']})
    {hyp.replace("env", "z 0")} (hH : {at(0)} ≤ 2 * ({e}))
    (r : ∀ n < N, RExec {program} (z n) (z (n + 1)) (tr n))"""
    run_args = f"""{name}_checkIter {name}_checkStep hN ({name}_box {uses})
    (by rw [{energy_eq}, {cast('E', f'({e})')}]; exact hH) r"""
    return f"""/-! #### {name} -/

{lean_cert(name, cert)}
theorem {name}_checkIter : {name}.checkIter {pot} = true := by decide +kernel

theorem {name}_checkStep : {name}.checkStep {pot} {J} = true := by decide +kernel

lemma {name}_box {{env : ℕ → ℝ}} {hyp} : {name}.InBox env := by
  refine ⟨?_, ?_, ?_⟩
{chr(10).join(steps)}

/-- One rounded iterate: the ball is kept, and the error is at most {float(cert['eta'] / U):.3f} u. -/
theorem {name}_iterate {{env env' : ℕ → ℝ}} {{t : List Check}} {hyp}
    (h0 : |env 0| ≤ {rat(cert['Qb'])}) (h1 : |env 1| ≤ {rat(cert['Pb'])}) (h5 : |env 5| ≤ {rat(cert['R'])})
    (r : RExec (iter {pot}.D) env env' t) :
    |env' 5| ≤ {rat(cert['R'])} ∧
      |env' 5 - famG {coefs} (env 2) (env 0) (env 1) (env 5)| ≤ {eta} * u ∧ AllOk t := by
  have k := iterate_of_step {name}_checkIter {name}_checkStep ({name}_box {uses})
    (by rw [{cast('Qb', rat(cert['Qb']))}]; exact h0) (by rw [{cast('Pb', rat(cert['Pb']))}]; exact h1)
    (by rw [{cast('R', rat(cert['R']))}]; exact h5) r
  rw [{cast('R', rat(cert['R']))}, show ({name}.eta : ℝ) = {eta} * u by rw [u_eq]; norm_num [{name}],
    {pot}_a₁, {pot}_a₂, {pot}_a₃] at k
  exact k

/-- **One rounded step** changes the energy by at most {rat(cert['c'])} u E, E = {e}, and every check holds. -/
theorem {name}_step {{env env' : ℕ → ℝ}} {{t : List Check}} {hyp}
    (hH : {of('env')} ≤ 2 * ({e}) * (1 + 1 / 2 ^ 10))
    (r : RExec {program} env env' t) :
    |{of("env'")} - {of('env')}|
      ≤ {rat(cert['c'])} * u * ({e}) ∧ AllOk t := by
{same_program}  have k := step_sound {name}_checkIter {name}_checkStep ({name}_box {uses})
    (by rw [{energy_eq}, {cast('E', f'({e})')}]; exact hH) r
  rw [{energy_eq}, {energy_eq}, k.2.2.2.1, k.2.2.2.2, {cast('E', f'({e})')},
    {cast('c', rat(cert['c']))}] at k
  exact ⟨k.1, k.2.1⟩

/-- The margin: {cert['N']} changes of c u E stay below the gap between 2 E and 2 E (1 + 2^-10). -/
theorem {name}_margin : ({cert['N']} : ℝ) * ({rat(cert['c'])} * u * ({e})) ≤ 2 * ({e}) * (1 / 2 ^ 10) := by
  have k := steps_margin {name}_checkStep
  rw [{cast('E', f'({e})')}, {cast('c', rat(cert['c']))},
    show ({name}.N : ℝ) = {cert['N']} by norm_num [{name}]] at k
  exact k

/-- **N rounded steps** from a start with H <= 2 E, E = {e}, for N <= {cert['N']} (more than 2^{log_n}): after n <= N steps
the energy has changed by at most n times {rat(cert['c'])} u E, and every check of the N steps holds. -/
theorem {name}_run {run_hyps} :
    (∀ n ≤ N, |{at("n")} - {at(0)}|
        ≤ n * ({rat(cert['c'])} * u * ({e})) ∧
      {at("n")} ≤ 2 * ({e}) * (1 + 1 / 2 ^ 10) ∧
      z n 2 = z 0 2 ∧ z n 3 = z 0 3 ∧ z n 4 = z 0 4) ∧
    ∀ n < N, AllOk (tr n) := by
{same_program}  have k := run_sound {run_args}
  simp only [{energy_eq}, {cast('E', f'({e})')}, {cast('c', rat(cert['c']))}] at k
  exact ⟨fun n hn => ⟨(k.1 n hn).1, (k.1 n hn).2.1, (k.1 n hn).2.2.2⟩, k.2⟩

/-- The same, relative to 2 E: the change after n <= N steps is at most 2^-10 of it. -/
theorem {name}_relative {run_hyps} :
    ∀ n ≤ N, |{at("n")} - {at(0)}| ≤ 1 / 2 ^ 10 * (2 * ({e})) := by
{same_program}  have k := run_relative {run_args}
  simp only [{energy_eq}, {cast('E', f'({e})')}] at k
  exact k

/-- **The hypotheses of `{name}_run` can be met**, for any N: a run from q = 0, p = {rat(p0)}, h = 1/8. -/
theorem {name}_exists : ∃ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check), z 0 = startAt ({rat(p0)}) ∧
    {start_in} ∧
    0 < {at(0)} ∧ {at(0)} ≤ 2 * ({e}) ∧
    ∀ n, RExec {program} (z n) (z (n + 1)) (tr n) := by
  obtain ⟨z, tr, h, r⟩ := {pot}_run_exists {J} (startAt ({rat(p0)}))
  refine ⟨z, tr, h, {'?_, ' * len(windows)}?_, ?_, r⟩ <;> rw [h] <;> norm_num [startAt, {energy_def}]
"""


HEAD = """/-
{title}
Written by StepBoundGen.py; do not edit. The numbers are proposals: `decide +kernel` checks them.
This file has no `import` lines: check_step_bound.py puts them in front of it.
-/
namespace PhysVerify.LagrangianToCode.StepBound

open PhysVerify PhysVerify.Expr PhysVerify.MidpointRounding

"""
TAIL = "\nend PhysVerify.LagrangianToCode.StepBound\n"


def lean_coefs(pot: str, coefs: tuple) -> str:
    return "".join(f"lemma {pot}_{a} (env : ℕ → ℝ) : {pot}.{a}.eval env = {c} := by simp [{pot}, Expr.eval]\n"
                   for a, c in zip(("a₁", "a₂", "a₃"), coefs))


RUNS = """/-- Runs of {what} exist, from every start. -/
theorem {pot}_run_exists (J : ℕ) (env : ℕ → ℝ) : ∃ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check),
    z 0 = env ∧ ∀ n, RExec ({program}) (z n) (z (n + 1)) (tr n) :=
  run_exists (D := {pot}.D) (by
    repeat' first | exact trivial | exact roundable_lit (by decide +kernel) | refine ⟨?_, ?_⟩) J env

"""


def lean_q() -> str:
    coefs = ("1 / 2 * (env 4 * env 4)", "1 / 4 * env 3", "0")
    text = HEAD.format(title="Program Q, V = w^2 q^2/2 + lam q^4/4: the certificates, for four windows.")
    text += lean_pot("potQ", Q) + "\n" + lean_coefs("potQ", tuple(c.replace("1 / 2", "2⁻¹").replace("1 / 4", "4⁻¹")
                                                                  for c in coefs))
    text += """
/-- This is the pinned program of QuarticStep.lean. -/
theorem progQ (J : ℕ) : prog potQ.D J = Quartic.quarticProg J := rfl

lemma potQ_H (env : ℕ → ℝ) : potQ.H env = Quartic.quarticH (env 3) (env 4) (env 0) (env 1) := by
  rw [Pot.H, potQ_a₁, potQ_a₂, potQ_a₃]; unfold famH famV Quartic.quarticH; ring

""" + RUNS.format(pot="potQ", what="the pinned program", program="Quartic.quarticProg J")
    cases = [lean_case(n, propose(*CASES[n]), "potQ", f"(Quartic.quarticProg {J})",
                       "Quartic.quarticH (env 3) (env 4) {q} {p}", "potQ_H", "Quartic.quarticH",
                       "(2⁻¹ * (env 4 * env 4)) (4⁻¹ * env 3) 0", "  simp only [← progQ] at r\n") for n in CASES if n.startswith("q")]
    return text + "\n".join(cases) + TAIL


def lean_s() -> str:
    text = HEAD.format(title="Program S, V = q^2/2 + q^4/4 + q^6/8: the certificates, for two windows.")
    text += lean_pot("potS", S) + "\n" + lean_coefs("potS", ("2⁻¹", "4⁻¹", "8⁻¹"))
    text += """
/-- The energy of S. -/
noncomputable def sexticH (q p : ℝ) : ℝ := p ^ 2 / 2 + q ^ 2 / 2 + q ^ 4 / 4 + q ^ 6 / 8

lemma potS_H (env : ℕ → ℝ) : potS.H env = sexticH (env 0) (env 1) := by
  rw [Pot.H, potS_a₁, potS_a₂, potS_a₃]; unfold famH famV sexticH; ring

""" + RUNS.format(pot="potS", what="S", program="prog potS.D J")
    cases = [lean_case(n, propose(*CASES[n]), "potS", f"(prog potS.D {J})", "sexticH {q} {p}", "potS_H", "sexticH",
                       "2⁻¹ 4⁻¹ 8⁻¹")
             for n in CASES if n.startswith("s")]
    return text + "\n".join(cases) + TAIL


def step_below(q: F, bits: int = 14) -> F:
    """The next smaller number of the grid that `grid` rounds to."""
    return q - F(2) ** (frexp(float(q))[1] - bits)


# name: (certificate, field, new value, the check that must fail). Each changes one number by one unit of its last place.
def wrong_numbers() -> dict:
    out = {}
    for n in CASES:
        cert = propose(*CASES[n])
        out[f"{n}_N_large"] = (n, "N", cert["N"] + 1, "checkStep")
        if n not in ("q_E1", "s_E1"):
            continue
        out |= {f"{n}_R_small": (n, "R", cert["R"] - F(1, 2**14), "checkIter"),
                f"{n}_eta_small": (n, "eta", step_below(cert["eta"]), "checkIter"),
                f"{n}_L_small": (n, "L", step_below(cert["L"], 12), "checkStep"),
                f"{n}_c_small": (n, "c", cert["c"] - F(1, 16), "checkStep")}
    return out


def lean_wrong() -> str:
    text = HEAD.format(title="Wrong certificates and programs. The checks return `false`, by `decide +kernel`.")
    for name, (n, field, value, check) in wrong_numbers().items():
        pot = "potQ" if n.startswith("q") else "potS"
        text += (f"theorem {name} : ({{ {n} with {field} := {value if field == 'N' else rat(value)} }} : Cert).{check} {pot}"
                 f"{f' {J}' if check == 'checkStep' else ''} = false := by\n  decide +kernel\n\n")
    text += """/-! A start with H just above 2 E, p = 2 + 2^-51 in place of 2: the hypothesis of the N-step theorem is false. -/

theorem q_E1_start_limit : Quartic.quarticH (startAt 2 3) (startAt 2 4) (startAt 2 0) (startAt 2 1) = 2 * (1) := by
  norm_num [startAt, Quartic.quarticH]

theorem q_E1_start_high : ¬ Quartic.quarticH (startAt (2 + 1 / 2 ^ 51) 3) (startAt (2 + 1 / 2 ^ 51) 4)
    (startAt (2 + 1 / 2 ^ 51) 0) (startAt (2 + 1 / 2 ^ 51) 1) ≤ 2 * (1) := by
  norm_num [startAt, Quartic.quarticH]

theorem s_E1_start_limit : sexticH (startAt 2 0) (startAt 2 1) = 2 * (1) := by
  norm_num [startAt, sexticH]

theorem s_E1_start_high : ¬ sexticH (startAt (2 + 1 / 2 ^ 51) 0) (startAt (2 + 1 / 2 ^ 51) 1) ≤ 2 * (1) := by
  norm_num [startAt, sexticH]

/-- One iteration instead of 18, with the same final bound. -/
theorem q_E1_one : q_E1.checkStep potQ 1 = false := by decide +kernel

theorem s_E1_one : s_E1.checkStep potS 1 = false := by decide +kernel

/-! V = q^2/32 + q^6. There is a ball and L < 1, but 18 iterations do not reach rounding level. -/

"""
    text += lean_pot("potStiff", STIFF) + "\n" + lean_cert("stiff_E1", propose(STIFF, F(1), ONLY_H, count=J))
    text += """
theorem stiff_E1_step : stiff_E1.checkStep potStiff 18 = false := by decide +kernel

/-! The coefficient 1/6, for V = q^2/2 + q^4/4 + q^6/6: no certificate passes, and 1/6 is not a double. -/

"""
    sixth = S[0].replace("0.125", "(1/6)")
    d = to_lean(parse(sixth), INDEX).replace("(.div (.lit (1 : ℚ)) (.lit (6 : ℚ)))", "(.lit ((1 : ℚ) / 6))")
    text += f"""def potSixth : Pot where
  D := {d}
  a₁ := (.lit ((1 : ℚ) / 2))
  a₂ := (.lit ((1 : ℚ) / 4))
  a₃ := (.lit ((1 : ℚ) / 6))
  hD := by intro env; simp only [Expr.eval, famD]; push_cast; ring

theorem sixth_refused (c : Cert) (J : ℕ) : c.checkStep potSixth J = false := by
  unfold Cert.checkStep
  rw [show evalB c.box potSixth.a₃ = none from evalB_sixth _]
  split
  · next h _ => simp at h
  · rfl

theorem sixth_no_double : (1 / 6 : ℝ) ∉ F64 := sixth_not_mem_F64

/-! One sign of D changed, q*q - y*y instead of q*q + y*y: it is not the D of the potential of Q, so there is no `Pot`. -/

"""
    flipped = to_lean(parse(Q[0].replace("q*q + y*y", "q*q - y*y")), INDEX)
    text += f"""def flippedD : Expr := {flipped}

theorem flipped_no_pot :
    ¬ ∀ env : ℕ → ℝ, flippedD.eval env
      = famD (potQ.a₁.eval env) (potQ.a₂.eval env) (potQ.a₃.eval env) (env 0) (env 6) := by
  intro h
  have := h fun _ => 1
  rw [potQ_a₁, potQ_a₂, potQ_a₃] at this
  norm_num [flippedD, Expr.eval, famD] at this
"""
    return text + TAIL


FILES = {"StepBoundQ": lean_q, "StepBoundS": lean_s, "StepBoundWrong": lean_wrong}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--write", action="store_true", help="write the Lean files")
    if ap.parse_args().write:
        for name, text in FILES.items():
            (HERE / f"{name}.lean").write_text(text())
    for name, case in (CASES | {"stiff": (STIFF, F(1), ONLY_H)}).items():
        cert = propose(*case)
        n = in_units(cert)
        print(f"{name:11} J {cert['J']}  L {n['L']:.4f}  R/sqrt(2 Hmax) {n['R']:.3f}  "
              f"iterate {n['iterate']:.2f} u sqrt(2E)  c {n['c']} (iteration {n['c_iteration']:.1f})  log2 N {n['log2N']:.1f}")


if __name__ == "__main__":
    main()
