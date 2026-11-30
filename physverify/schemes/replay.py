"""The replay of a refuting witness: the spec's own expressions, evaluated at the witness in exact rationals.

A search (and the polynomial normal form it works in) proposes a witness: a point, a pair of states, a periodic
state with a step ratio. Before a REFUTED row is built, the check hands the witness to one of the functions
here, together with the expressions as the spec writes them (`expr.E` trees, parameters substituted) and the
claim's region. The function evaluates the expressions at the witness with `fractions.Fraction` only, tests that
the witness lies in the region, tests the violated relation itself, and returns the exact numbers compared. A
witness that does not pass raises `Failed` with the reason, and the check then answers UNKNOWN ("witness not
confirmed by replay: ..."), never REFUTED. A symbol without a value, a division by zero, an irrational square
root and a node outside the exact fragment are failed replays, never passes. One witness is a complex point (a
stated amplification factor on the unit circle): `complex_value` evaluates at it in pairs of Fractions, with
sums, products, quotients and integer powers only.

Tested, not proven. What is replayed is the witness: that it is a state of the claim and that it breaks the
claim's relation. What is not: the reading of the spec into expressions (`checks.update`, `systems.read`), the
meaning of the claim (which region, which relation; the caller passes them), and every universal part of a
refutation ("at every dt/dx", "for all small nu"), which stays with the normal form.

This module imports nothing of the package: not the normal form (poly.py), not a search, not numpy
(tests/test_replay.py reads the imports).
"""

from __future__ import annotations

import operator
from fractions import Fraction
from math import isqrt

SLOTS = {"m2": -2, "m1": -1, "0": 0, "p1": 1, "p2": 2}      # the stencil copy c + slot of a component c: um1, hp1
RELS = {"<": operator.lt, "<=": operator.le, "!=": operator.ne, "==": operator.eq}


class Failed(Exception):
    """The witness is not confirmed; the message says why."""


class OutsideFragment(Exception):
    """A node that exact rational evaluation does not cover (sin, a rational power, ...)."""


def evaluate(e, env: dict, memo=None) -> Fraction | None:
    """e at a rational point in Fraction arithmetic, straight from the expression (subexpressions that are
    one object are evaluated once); None if a square root is irrational or a division is by 0."""
    memo = {} if memo is None else memo
    if id(e) in memo:
        return memo[id(e)][1]
    k, a = e.kind, e.args
    if k == "var": return Fraction(env[e.name])
    if k == "lit": return Fraction(e.q)
    vals = [evaluate(x, env, memo) for x in a]
    memo[id(e)] = (e, _apply(e, vals))
    return memo[id(e)][1]


def _apply(e, vals: list) -> Fraction | None:
    k = e.kind
    if None in vals:
        return None
    if k == "neg": return -vals[0]
    if k == "add": return vals[0] + vals[1]
    if k == "sub": return vals[0] - vals[1]
    if k == "mul": return vals[0] * vals[1]
    if k == "div": return vals[0] / vals[1] if vals[1] else None
    if k == "powi": return vals[0] ** e.q if vals[0] or e.q >= 0 else None
    if k == "sqrt":
        if vals[0] < 0:
            return None
        n, d = isqrt(vals[0].numerator), isqrt(vals[0].denominator)
        return Fraction(n, d) if n * n == vals[0].numerator and d * d == vals[0].denominator else None
    raise OutsideFragment(f"{k} is outside the exact fragment")


def value(e, env: dict) -> Fraction:
    """The value of e (an expression, or a number as it is) at the point; Failed if it has none there."""
    if not hasattr(e, "kind"):
        return Fraction(e)
    try:
        v = evaluate(e, env)
    except (KeyError, OutsideFragment) as ex:
        raise Failed(f"no value at the point: {ex}") from None
    if v is None:
        raise Failed("no value at the point: a division by zero or an irrational square root")
    return v


def require(what: str, a, rel: str, b) -> None:
    if not RELS[rel](a, b):
        raise Failed(f"{what}: {a} {rel} {b} does not hold")


def in_range(what: str, x, lo, hi) -> None:
    if not lo <= x <= hi:
        raise Failed(f"{what} = {x} is outside the claimed range [{lo}, {hi}]")


def agree(what: str, reported, replayed) -> None:
    """The number the search reported is the number the replay computes."""
    if Fraction(reported) != replayed:
        raise Failed(f"{what}: the search reported {reported}, the replay computes {replayed}")


def inside(region, pt: dict) -> None:
    """Every condition (what, x, rel, y) of the region holds at the point; x, y are expressions or numbers."""
    for what, x, rel, y in region:
        require(what, value(x, pt), rel, value(y, pt))


def compare(lhs, rel: str, rhs, pt: dict, region=(), nonzero: bool = False) -> tuple[Fraction, Fraction]:
    """A point witness: pt lies in the region (and, if `nonzero`, has no zero coordinate) and
    lhs(pt) rel rhs(pt). Returns the two values."""
    inside(region, pt)
    for k, v in pt.items() if nonzero else ():
        require(f"coordinate {k} of the point is non-zero", Fraction(v), "!=", 0)
    a, b = value(lhs, pt), value(rhs, pt)
    require("the violated relation", a, rel, b)
    return a, b


def decrease(H, s: dict, x: str, h, region) -> tuple[Fraction, Fraction]:
    """A monotonicity witness: s and s' = s with s[x] raised by h > 0 both lie in the region, and
    H(s') < H(s). Returns (H(s), H(s'))."""
    require("the increment is positive", 0, "<", Fraction(h))
    if x not in s:
        raise Failed(f"the state has no argument {x}")
    s2 = {**s, x: s[x] + h}
    inside(region, s)
    inside(region, s2)
    a, b = value(H, s), value(H, s2)
    require("H decreases", b, "<", a)
    return a, b


def step(updates: dict, state: list, env: dict) -> list:
    """One step on a periodic grid: state[i] maps each component c to its value in cell i, updates[c] is the new
    value of c in the stencil copies c + slot (SLOTS), env holds lam and the parameters."""
    n = len(state)
    at = lambda i: {**env, **{c + s: state[(i + k) % n][c] for c in state[i] for s, k in SLOTS.items()}}
    return [{c: value(e, at(i)) for c, e in updates.items()} for i in range(n)]


def scalar_step(H, u: list, lam) -> list:
    return [cell["u"] for cell in step({"u": H}, [{"u": Fraction(x)} for x in u], {"lam": Fraction(lam)})]


def total_variation(u: list) -> Fraction:
    return sum((abs(u[(i + 1) % len(u)] - u[i]) for i in range(len(u))), Fraction(0))


def rk_step(H, K: list, u: list, lam) -> list:
    """u^{n+1} of one explicit Runge-Kutta step with the matrix K (row i: the weights of stage i on
    G(Y_0), ..., G(Y_{i-1})), where the update is u + lam*G(u), so G(v) = H(v, lam = 1) - v."""
    G, y = [], list(u)
    for i in range(len(K)):
        y = [x + lam * sum((K[i][k] * G[k][j] for k in range(i)), Fraction(0)) for j, x in enumerate(u)]
        if i < len(K) - 1:
            G.append([a - b for a, b in zip(scalar_step(H, y, 1), y)])
    return y


def sum_change(updates: dict, state: list, env: dict) -> dict:
    """Per component, sum_i (q_i^{n+1} - q_i^n) on the periodic state."""
    new = step(updates, state, env)
    return {c: sum((v[c] - s[c] for v, s in zip(new, state)), Fraction(0)) for c in updates}


def speed(f) -> Fraction:
    """a of a flux read as f = a*u (that f is linear is the caller's reading): f(1) - f(0), non-zero."""
    a = value(f, {"u": Fraction(1)}) - value(f, {"u": Fraction(0)})
    require("the advection speed is non-zero", a, "!=", 0)
    return a


def advection_step(H, f, u: list, nu, lo, hi) -> tuple[Fraction, list]:
    """A periodic-state witness of a claim "for every nu = a*dt/dx in [lo, hi]": nu lies in the range,
    lam = nu/a is positive, and u^{n+1} is one step of H. Returns (lam, u^{n+1})."""
    in_range("nu", nu, lo, hi)
    lam = nu / speed(f)
    require("dt/dx = nu/a is positive", 0, "<", lam)
    return lam, scalar_step(H, u, lam)


def unit_response(H, k: int, lam) -> Fraction:
    """c_k of a linear update: H on the stencil that is 1 at offset k and 0 elsewhere."""
    return value(H, {"lam": Fraction(lam), **{"u" + s: Fraction(int(j == k)) for s, j in SLOTS.items()}})


def amplification_squared(H, lam, z) -> Fraction:
    """|g|^2 of the Fourier mode with cos(theta) = z under the linear update H:
    sum_k c_k^2 + 2 sum_{k<l} c_k c_l cos((l - k) theta), the cosines by the Chebyshev recurrence."""
    c = {k: unit_response(H, k, lam) for k in SLOTS.values()}
    cos = [Fraction(1), Fraction(z)]
    for _ in range(len(c)):
        cos.append(2 * z * cos[-1] - cos[-2])
    return sum((c[k] * c[l] * cos[abs(l - k)] for k in c for l in c), Fraction(0))


def recovered_diagonal(H, f, c: str, q: dict, base: dict, env: dict, slots: list) -> Fraction:
    """F_c(q, q) for the numerical flux that a flux-form update H of component c telescopes to, fixed by
    F(q*, q*) = f(q*) at the base state q*: f_c(q*) - (1/lam) sum_s (H - centre) on the windows
    (q* (s + 1 times), q (the rest)), s = 0 .. len(slots) - 2. Failed if H does not keep the constant q*."""
    def change(cells):
        centre = cells[slots.index("0")][c]
        return value(H, {**env, **{k + s: cell[k] for s, cell in zip(slots, cells) for k in cell}}) - centre
    m, lam = len(slots) - 1, Fraction(env.get("lam", 0))
    require("lam = dt/dx is non-zero", lam, "!=", 0)
    require("the update keeps the constant base state", change([base] * (m + 1)), "==", 0)
    total = sum((change([base] * (s + 1) + [q] * (m - s)) for s in range(m)), Fraction(0))
    return value(f, {**env, **base}) - total / lam


def _cmul(a, b) -> tuple[Fraction, Fraction]:
    return a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0]


def cpow(z, k: int) -> tuple[Fraction, Fraction]:
    """z^k of a complex rational z = (re, im), k any integer; Failed for a negative power of 0."""
    if k < 0:
        n = z[0] * z[0] + z[1] * z[1]
        if not n:
            raise Failed("no value at the point: a division by zero")
        z, k = (z[0] / n, -z[1] / n), -k
    out = (Fraction(1), Fraction(0))
    for _ in range(k):
        out = _cmul(out, z)
    return out


def complex_value(e, env: dict) -> tuple[Fraction, Fraction]:
    """e at a point whose coordinates are rationals or complex rationals (re, im), as (re, im): sums,
    differences, products, quotients, negation and integer powers only. A square root, every other node, a
    symbol without a value and a division by zero are Failed."""
    k = e.kind
    if k == "lit": return Fraction(e.q), Fraction(0)
    if k == "var":
        if e.name not in env:
            raise Failed(f"no value at the point: {e.name!r}")
        v = env[e.name]
        return (Fraction(v[0]), Fraction(v[1])) if isinstance(v, tuple) else (Fraction(v), Fraction(0))
    if k not in ("neg", "add", "sub", "mul", "div", "powi"):
        raise Failed(f"no complex value at the point: {k} is outside the exact fragment")
    v = [complex_value(x, env) for x in e.args]
    if k == "neg": return -v[0][0], -v[0][1]
    if k == "add": return v[0][0] + v[1][0], v[0][1] + v[1][1]
    if k == "sub": return v[0][0] - v[1][0], v[0][1] - v[1][1]
    if k == "mul": return _cmul(v[0], v[1])
    if k == "div": return _cmul(v[0], cpow(v[1], -1))
    return cpow(v[0], e.q)


def symbol(H, lam, z) -> tuple[Fraction, Fraction]:
    """sum_k c_k z^k of a linear update H at the complex rational z, the c_k from its response to unit data."""
    terms = [(unit_response(H, k, lam), cpow(z, k)) for k in SLOTS.values()]
    return sum((c * p[0] for c, p in terms), Fraction(0)), sum((c * p[1] for c, p in terms), Fraction(0))
