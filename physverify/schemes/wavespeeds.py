"""Stated wave speeds of a 1D system q_t + f(q)_x = 0 against its own flux Jacobian, at given rational states.

Input: a system spec (schemes/systems.py) with two more fields, and exact states.

    "wave_speeds": ["u - c", "u", "u + c"]      the stated speeds, with multiplicity, in the state variables and
                                                parameters; each must have a rational value at the state
    "fan_speeds":  ["u - c", "u + c"]           optional: the speeds the HLL fan is built from (default: all stated)

Definitions. sL = min(0, smallest fan speed), sR = max(0, largest). The two-wave HLL flux (Harten, Lax, van Leer 1983)

    F(qL, qR) = (sR f(qL) - sL f(qR) + sL sR (qR - qL)) / (sR - sL)

is, on an eigenvector of A = df/dq with eigenvalue lam, F = lam (qL + qR)/2 - Q(lam) (qR - qL)/2 with

    Q(lam) = ((sL + sR) lam - 2 sL sR) / (sR - sL).

That Q must not be negative is a known condition (B. Einfeldt, On Godunov-type methods for gas dynamics, SIAM J.
Numer. Anal. 25, 1988). Since sR - sL > 0, Q(lam) < 0 iff (sL + sR) lam < 2 sL sR, a rational threshold.

Forward Euler on one wave, r = dt/dx: q_i' = q_i - r (F_{i+1/2} - F_{i-1/2}). For the mode exp(i j theta) the
factor is R = 1 - r Q (1 - cos theta) - i r lam sin theta. With s = 1 - cos theta in [0, 2], sin^2 theta = s (2 - s):

    |R|^2 - 1 = s [ -2 r Q + r^2 Q^2 s + r^2 lam^2 (2 - s) ].

The bracket is linear in s, so it is <= 0 on [0, 2] iff it is at both ends: r^2 lam^2 <= r Q at s = 0, and
r^2 Q^2 <= r Q at s = 2. For r > 0 this is r lam^2 <= Q and r Q <= 1 (the first gives Q >= 0, and if Q = 0 the second
bound holds as well).

SSP-RK3 on one wave: R(z) = 1 + z + z^2/2 + z^3/6 at z = -r Q (1 - cos theta) - i r lam sin theta. For rational lam,
1 - |R|^2 is a polynomial in cos theta over Q, decided on [-1, 1] by univariate.nonneg_on. For irrational lam: UNKNOWN.

Method: the characteristic polynomial of A at the state (Fractions), its square-free factors, Sturm counts. A real
root is kept as a rational number or as (square-free factor, isolating interval); the sign of a polynomial at it is
decided by a gcd (zero) or by refining the interval until that polynomial has no root in it. No float is used.

A pass holds at the states given and nowhere else, so it is TESTED, never VERIFIED. A bracket violation is a WARNING.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from math import lcm

from .. import limits
from ..expr import variables as expr_variables
from . import checks, poly as P, replay, systems, univariate as U
from .checks import NOT_APPLICABLE, REFUTED, UNKNOWN, result

TESTED, WARNING = "TESTED", "WARNING"
FORWARD_EULER, SSP_RK3 = "forward-euler", "ssp-rk3"
WIDTH = Fraction(1, 1000)          # isolating intervals are reported at most this wide
SCOPE = ("two-wave HLL flux only (local Lax-Friedrichs has Q >= 0 always; Roe and other fluxes: NOT CHECKED)",
         "linear analysis with frozen coefficients about a steady constant state",
         "at the given state only: a pass is TESTED, not VERIFIED")


class Refused(Exception):
    """The input cannot be decided here; the message says why."""


# ---------------------------------------------------------------- the characteristic polynomial and its real roots

def matmul(A: list, B: list) -> list:
    return [[sum((a * b for a, b in zip(row, col)), Fraction(0)) for col in zip(*B)] for row in A]


def characteristic(A: list) -> list:
    """det(x I - A), constant term first (Faddeev-LeVerrier; the last matrix must be 0, by Cayley-Hamilton)."""
    n = len(A)
    c = [Fraction(0)] * n + [Fraction(1)]
    M = [[Fraction(0)] * n for _ in range(n)]
    for k in range(1, n + 1):
        M = matmul(A, M)
        for i in range(n):
            M[i][i] += c[n - k + 1]
        c[n - k] = -sum(x[i] for i, x in enumerate(matmul(A, M))) / k
    last = matmul(A, M)
    assert all(last[i][j] == (-c[0] if i == j else 0) for i in range(n) for j in range(n)), "Cayley-Hamilton fails"
    return c


def diagonalizable(A: list, factors: list) -> bool:
    """Over the complex numbers: iff the product of the distinct square-free factors vanishes at A."""
    s = [Fraction(1)]
    for _, f in factors:
        s = U.mul(s, f)
    n = len(A)
    M = [[Fraction(0)] * n for _ in range(n)]
    for a in reversed(s):
        M = matmul(M, A)
        for i in range(n):
            M[i][i] += a
    return not any(x for row in M for x in row)


@dataclass
class Root:
    """A real root of the monic square-free f: `value` if it is rational, else the only root of f in (lo, hi)."""
    f: list
    seq: list
    multiplicity: int
    lo: Fraction
    hi: Fraction
    value: Fraction | None = None

    def halve(self):
        m = (self.lo + self.hi) / 2
        if U.roots_open(self.seq, self.lo, m):
            self.hi = m
        else:
            self.lo = m

    def show(self) -> dict:
        at = {"value": str(self.value)} if self.value is not None else {"root of": U.show(self.f, "x"),
                                                                       "in the open interval": [str(self.lo), str(self.hi)]}
        return {**at, "multiplicity": self.multiplicity}


def _rational(f: list, seq: list, lo: Fraction, hi: Fraction) -> tuple:
    """(lo, hi, value or None) for the only root of f in (lo, hi). With L the common denominator of the monic f, L f
    has integer coefficients and leading coefficient L, so L x is an integer for every rational root x: once
    L (hi - lo) < 1 there is at most one candidate."""
    L = lcm(*(a.denominator for a in f))
    while L * (hi - lo) >= 1 or hi - lo > WIDTH:
        m = (lo + hi) / 2
        if U.ev(f, m) == 0:
            return m, m, m
        lo, hi = (lo, m) if U.roots_open(seq, lo, m) else (m, hi)
    x = Fraction((L * hi).__ceil__() - 1, L)               # the largest multiple of 1/L below hi
    return (x, x, x) if x > lo and U.ev(f, x) == 0 else (lo, hi, None)


def real_roots(factors: list) -> list[Root]:
    out = []
    for mult, f in factors:
        seq = U.sturm_sequence(f)
        B = 2 + max(abs(a) for a in f)                     # Cauchy: every root has |x| < B
        todo = [(-B, B)]
        while todo:
            lo, hi = todo.pop()
            k = U.roots_open(seq, lo, hi)
            if k == 1:
                lo, hi, x = _rational(f, seq, lo, hi)
                out.append(Root(f, seq, mult, lo, hi, x))
            elif k:
                m, j = (lo + hi) / 2, 3
                while U.ev(f, m) == 0:                     # split beside a root, never at one
                    m, j = lo + (hi - lo) / j, j + 1
                todo += [(lo, m), (m, hi)]
    return sorted(out, key=lambda r: r.lo)


def sign_at(root: Root, g: list) -> int:
    """The sign of the polynomial g at the root, exactly."""
    g = U.trim(g)
    if root.value is not None or U.deg(g) < 1:
        v = U.ev(g, root.value or Fraction(0))
        return (v > 0) - (v < 0)
    h = U.gcd(root.f, g)
    if U.deg(h) > 0 and U.roots_open(U.sturm_sequence(h), root.lo, root.hi):
        return 0
    s = [Fraction(1)]
    for _, f in U.squarefree(g)[1]:
        s = U.mul(s, f)
    seq = U.sturm_sequence(s)
    while U.roots_open(seq, root.lo, root.hi):
        root.halve()
    return 1 if U.ev(g, (root.lo + root.hi) / 2) > 0 else -1


# ---------------------------------------------------------------- the input at a state

def _speeds(spec: dict, field: str, names: set, state: dict) -> list:
    out = []
    for s in spec[field]:
        e = checks._expr(spec, s)
        if stray := expr_variables(e) - names:
            raise Refused(f"{field}: {s!r} uses unbound inputs {sorted(stray)}")
        try:
            out.append(replay.value(e, state))
        except replay.Failed as ex:
            raise Refused(f"{field}: {s!r} has no rational value at the state, and only rational stated speeds are "
                          f"decided ({ex})") from None
    return out


def frozen(spec: dict, state: dict) -> dict:
    """{A, p, factors, roots, stated, sL, sR} at the state."""
    sys = systems._algebraic_system(spec, pde_only=True)
    names = set(sys["state"]) | sys["params"]
    if set(state) != names:
        raise Refused(f"the state must give exactly {sorted(names)}, got {sorted(state)}")
    for f in sys["flux"]:                                  # before cancellation can hide a division by zero
        replay.value(f, state)
    A = [[P.evaluate(x, state) for x in row] for row in systems.jacobian(sys)]
    if any(x is None for row in A for x in row):
        raise Refused("an entry of df/dq is irrational at the state")
    stated = _speeds(spec, "wave_speeds", names, state)
    fan = _speeds(spec, "fan_speeds", names, state) if "fan_speeds" in spec else stated
    p = characteristic(A)
    factors = U.squarefree(p)[1]
    return {"A": A, "p": p, "factors": factors, "roots": real_roots(factors), "stated": stated,
            "sL": min([Fraction(0), *fan]), "sR": max([Fraction(0), *fan])}


# ---------------------------------------------------------------- the results

def _row(check, status, claim, detail, state, witness=None):
    return result(check, status, claim, detail, {"state": checks._fmt(state), **(witness or {})}, SCOPE)


def _hyperbolic(fr: dict, state: dict) -> dict:
    n, real = len(fr["A"]), sum(r.multiplicity for r in fr["roots"])
    claim = "every eigenvalue of df/dq is real at the state"
    wit = {"characteristic polynomial": U.show(fr["p"], "x"), "true speeds": [r.show() for r in fr["roots"]]}
    if real < n:
        return _row("real_speeds", REFUTED, claim, f"not hyperbolic: {n - real} of {n} eigenvalues are not real", state, wit)
    if not fr["diagonalizable"]:
        return _row("real_speeds", TESTED, claim, "all real, but df/dq has no full set of eigenvectors (defective): "
                    "only weakly hyperbolic", state, wit)
    return _row("real_speeds", TESTED, claim, "all real, with a full set of eigenvectors", state, wit)


def _spectrum(fr: dict, state: dict) -> dict:
    claim = "the stated speeds, with multiplicity, are all the eigenvalues of df/dq at the state"
    p, stated = fr["p"], fr["stated"]
    q = [Fraction(1)]
    for s in stated:
        q = U.mul(q, [-s, Fraction(1)])
    wit = {"stated": [str(s) for s in stated], "characteristic polynomial": U.show(p, "x"),
           "product over the stated speeds": U.show(q, "x")}
    if q == p:
        return _row("wave_spectrum", TESTED, claim, "the two polynomials are equal", state, wit)
    true = {r.value: r.multiplicity for r in fr["roots"] if r.value is not None}
    count = {s: stated.count(s) for s in sorted(set(stated))}
    wrong = [str(s) for s in count if s not in true]
    surplus = [f"{s} (stated {k} times, multiplicity {true[s]})" for s, k in count.items() if s in true and k > true[s]]
    missing = sum(r.multiplicity for r in fr["roots"]) - sum(min(k, true.get(s, 0)) for s, k in count.items())
    wit.update({"not eigenvalues": wrong, "stated too often": surplus, "real eigenvalues missing": missing})
    said = [f"not eigenvalues: {', '.join(wrong)}"] * bool(wrong) + [f"stated too often: {', '.join(surplus)}"] * bool(surplus)
    return _row("wave_spectrum", REFUTED, claim, "; ".join(said + [f"{missing} real eigenvalues (with multiplicity) are "
                                                                   "not in the list"]), state, wit)


def _fan(fr: dict) -> dict:
    return {"sL": str(fr["sL"]), "sR": str(fr["sR"])}


def _bracket(fr: dict, state: dict) -> dict:
    claim = "every real eigenvalue of df/dq lies in [sL, sR] at the state"
    out = [r for r in fr["roots"] if sign_at(r, [-fr["sL"], Fraction(1)]) < 0 or sign_at(r, [fr["sR"], Fraction(-1)]) < 0]
    wit = {**_fan(fr), "outside": [r.show() for r in out]}
    if out:
        return _row("wave_bracket", WARNING, claim, f"{sum(r.multiplicity for r in out)} true speeds lie outside "
                    f"[{fr['sL']}, {fr['sR']}]; this alone refutes nothing", state, wit)
    return _row("wave_bracket", TESTED, claim, "all inside", state, wit)


def viscosity(sL: Fraction, sR: Fraction) -> list:
    """Q as a polynomial in lam; sL <= 0 <= sR, not both 0."""
    return [-2 * sL * sR / (sR - sL), (sL + sR) / (sR - sL)]


def _negative_wave(r: Root, Q: list, p: list) -> dict:
    """The witness of Q(lam) < 0, tested again from its numbers: the factor divides the characteristic polynomial and
    changes sign across the interval (or vanishes at the value), and Q < 0 at both ends, so on all of it."""
    while r.value is None and not (U.ev(Q, r.lo) < 0 and U.ev(Q, r.hi) < 0):
        r.halve()
    ends = [U.ev(Q, r.lo), U.ev(Q, r.hi)]
    at = [U.ev(r.f, r.lo), U.ev(r.f, r.hi)]
    assert not U.divmod_(p, r.f)[1] and max(ends) < 0 and (at[0] * at[1] < 0 or r.value is not None and at == [0, 0])
    return {**r.show(), "sign of Q": "negative",
            **({"Q": str(ends[0])} if r.value is not None else {"Q between": [str(min(ends)), str(max(ends))]})}


def _viscosity(fr: dict, state: dict) -> dict:
    claim = "the two-wave HLL viscosity Q(lam) is >= 0 on every real eigenvalue of df/dq at the state"
    sL, sR = fr["sL"], fr["sR"]
    if sL == sR:
        return _row("hll_viscosity", NOT_APPLICABLE, claim, "sL = sR = 0: Q is undefined (0/0)", state, _fan(fr))
    Q = viscosity(sL, sR)
    wit = {**_fan(fr), "Q(lam)": U.show(Q, "lam")}
    if bad := [r for r in fr["roots"] if sign_at(r, Q) < 0]:
        wit["negative"] = [_negative_wave(r, Q, fr["p"]) for r in bad]
        return _row("hll_viscosity", REFUTED, claim, f"Q < 0 on {sum(r.multiplicity for r in bad)} true waves (with "
                    "multiplicity)", state, wit)
    if not fr["diagonalizable"]:
        return _row("hll_viscosity", UNKNOWN, claim, "no refutation from Q; df/dq is defective here, so Q >= 0 settles "
                    "nothing", state, wit)
    if sum(r.multiplicity for r in fr["roots"]) < len(fr["A"]):
        return _row("hll_viscosity", UNKNOWN, claim, "no refutation from Q on the real eigenvalues; the others are not "
                    "real, so Q >= 0 settles nothing", state, wit)
    return _row("hll_viscosity", TESTED, claim, "no refutation from Q (this is not a stability statement)", state, wit)


# ---------------------------------------------------------------- the time step

def euler_conditions(Q: list, r: Fraction) -> list:
    """[Q - r lam^2, 1 - r Q] as polynomials in lam: forward Euler is stable on the wave iff both are >= 0."""
    return [U.add(Q, [0, 0, r], -1), U.add([1], [r * a for a in Q], -1)]


def growth_squared(stepper: str, lam: Fraction, q: Fraction, r: Fraction) -> list:
    """|R|^2 as a polynomial in c = cos theta, for rational lam and q = Q(lam). A complex number is kept as
    (a, b) = a + i b sin theta with a, b in Q[c]; sin^2 theta = 1 - c^2."""
    S = [Fraction(1), Fraction(0), Fraction(-1)]
    times = lambda x, y: (U.add(U.mul(x[0], y[0]), U.mul(S, U.mul(x[1], y[1])), -1),
                          U.add(U.mul(x[0], y[1]), U.mul(x[1], y[0])))
    z = (U.trim([-r * q, r * q]), U.trim([-r * lam]))
    R, term = (U.add([1], z[0]), z[1]), z
    for k in (2, 3) if stepper == SSP_RK3 else ():
        term = tuple([a / k for a in x] for x in times(term, z))
        R = tuple(U.add(a, b) for a, b in zip(R, term))
    return U.add(U.mul(R[0], R[0]), U.mul(S, U.mul(R[1], R[1])))


def _step(fr: dict, state: dict, stepper: str, r: Fraction) -> dict:
    claim = f"{stepper} with the two-wave HLL flux at dt/dx = {r}: no Fourier mode of the frozen linear system grows"
    sL, sR = fr["sL"], fr["sR"]
    if sL == sR:
        return _row("hll_step", NOT_APPLICABLE, claim, "sL = sR = 0: the HLL flux is undefined (0/0)", state, _fan(fr))
    if sum(x.multiplicity for x in fr["roots"]) < len(fr["A"]):
        return _row("hll_step", NOT_APPLICABLE, claim, "not hyperbolic at the state", state, _fan(fr))
    Q = viscosity(sL, sR)
    wit, bad, open_ = {**_fan(fr), "stepper": stepper, "dt/dx": str(r)}, [], 0
    for root in fr["roots"]:
        if root.value is not None:
            g2 = growth_squared(stepper, root.value, U.ev(Q, root.value), r)
            got = U.nonneg_on(U.add([1], g2, -1), -1, 1)
            if not got["nonneg"]:
                c = got["counterexample"]["x"]
                bad.append({**root.show(), "cos theta": str(c), "|R|^2": str(U.ev(g2, c))})
        elif stepper == SSP_RK3:
            open_ += 1
        elif fails := [t for t, g in zip(("dt/dx lam^2 <= Q", "dt/dx Q <= 1"), euler_conditions(Q, r)) if sign_at(root, g) < 0]:
            bad.append({**root.show(), "fails": fails})
    if bad:
        return _row("hll_step", REFUTED, claim, f"a mode grows on {len(bad)} distinct true speeds", state, {**wit, "growing": bad})
    if open_:
        return _row("hll_step", UNKNOWN, claim, f"{open_} true speeds are irrational: {stepper} is decided for rational "
                    "speeds only", state, wit)
    if not fr["diagonalizable"]:
        return _row("hll_step", UNKNOWN, claim, "|R| <= 1 on every true speed, but df/dq is defective here, so modes may "
                    "still grow", state, wit)
    return _row("hll_step", TESTED, claim, "|R| <= 1 for every wave number, on every true speed", state, wit)


# ---------------------------------------------------------------- entry

def at_state(spec: dict, state: dict, stepper: str | None = None, r=None) -> list[dict]:
    """The rows at one state: real_speeds, wave_spectrum, wave_bracket, hll_viscosity, and hll_step if a stepper is
    given. Input that is refused gives one row, `wave_speeds`, with the reason."""
    claim = "the stated wave speeds match df/dq at the state"
    if any(isinstance(v, float) for v in (r, *state.values())):
        raise ValueError("give states and dt/dx as integers, Fractions or text: a float is rounded before it gets here")
    state = {k: limits.fraction(v) for k, v in state.items()}
    if (stepper is None) != (r is None) or stepper not in (None, FORWARD_EULER, SSP_RK3):
        raise ValueError(f"give both a stepper ({FORWARD_EULER} or {SSP_RK3}) and r = dt/dx, or neither")
    if r is not None and (r := limits.fraction(r)) <= 0:
        return [checks.ill_posed("wave_speeds", claim, f"dt/dx = {r} is not positive", assumptions=SCOPE)]
    if not systems.is_system(spec) or not spec.get("wave_speeds") or spec.get("fan_speeds") == []:
        return [checks.ill_posed("wave_speeds", claim, "a system spec with a nonempty wave_speeds list is needed (and a "
                                 "nonempty fan_speeds list, if given)", assumptions=SCOPE)]
    positive = set(spec["pde"].get("domain", {})) | set(spec["pde"].get("parameters", {}))
    if out := sorted(k for k in positive if k in state and state[k] <= 0):
        return [checks.ill_posed("wave_speeds", claim, f"the state is outside the stated domain: {out} must be positive",
                                 {"state": checks._fmt(state)}, SCOPE)]
    try:
        fr = frozen(spec, state)
    except (Refused, P.Undecided, replay.Failed, ZeroDivisionError) as ex:
        return [_row("wave_speeds", UNKNOWN, claim, f"refused: {ex}", state)]
    fr["diagonalizable"] = diagonalizable(fr["A"], fr["factors"])
    rows = [_hyperbolic(fr, state), _spectrum(fr, state), _bracket(fr, state), _viscosity(fr, state)]
    return rows + ([_step(fr, state, stepper, r)] if stepper else [])


def render(rows: list[dict]) -> str:
    """Text of the rows, the scope under each."""
    return "\n".join(f"{x['check']}: {x['status']}: {x['claim']}\n    {x['detail']}\n    scope: {'; '.join(x['assumptions'])}"
                     for x in rows)
