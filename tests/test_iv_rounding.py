"""Last-bit tests of what `physverify/tools/enclosure.py` assumes of mpmath's interval arithmetic
(the line it prints with every verdict, `enclosure.ASSUMED`), for the operations the module performs.

Ran against mpmath 1.4.1 (the version pinned in `uv.lock`), pure-Python backend. Nothing here
says anything about another version. These are tests, not a proof.

RESULT. For +, -, *, /, integer powers, sqrt, pi, sin, cos, the conversions and the module's
helpers, no endpoint was found on the wrong side. For `iv.exp` and `iv.log` the assumption is
FALSE as stated: the upper endpoint can lie below the true value (by 2.2e-4 ulp at most in the
cases found; the lower endpoint was never found wrong). The rational power the module builds
from them, `iv.exp(q * iv.log(x))`, inherits it.

WHAT THE MODULE DOES ABOUT IT (a stopgap, not a proof). `enclosure.ieval` multiplies every exp and
log result by `enclosure._pad()` = [1 - 2**(4 - prec), 1 + 2**(4 - prec)]: 8 to 16 ulp outward at
both ends. So every exp, log and rational-power argument below is checked twice: the raw mpmath
call, where the lower endpoint must be sound and the upper endpoint may be short by less than
KNOWN_UPPER_SHORTFALL_ULP (each such case is counted), and the padded call through `ieval`, which
must contain the true value with NO allowance. The reduced cases of the fault are at the end:
`test_raw_exp_and_log_fault_is_still_in_mpmath` asserts the raw fault itself (so that another
mpmath is noticed), and the `test_padded_*` tests check the same arguments through `ieval`.
That the raw error never exceeds the pad is tested here, not proven.

The reference never uses mpmath's floating point. It is Python `int` and `Fraction` only:

* An mpmath endpoint is a dyadic rational man * 2**exp. `_frac` converts it exactly and checks
  the conversion by rebuilding (sign, mantissa, exponent, bit count) from the Fraction.
* Field operations, integer powers, sqrt and rational powers are checked by EXACT containment:
  the exact rational range of the operation over the input box must lie inside the result.
  (sqrt and x**(p/r) have irrational values, but "L <= x**(p/r)" is the rational statement
  "L**r <= x**p", which is decided exactly.)
* exp, log, sin, cos and pi have no rational value. They are checked against a rigorous rational
  enclosure [lo, hi] of the true value that is computed here from series with remainder bounds
  (see `_exp_ref`, `_log_ref`, `_sin_ref`, `_pi_ref`). The reference is at most 2**-300 wide
  relative to the value, far below one unit in the last place at 53, 64 or 113 bits, and the
  assertion is that the mpmath interval CONTAINS the reference enclosure. So an error in the
  wrong direction of one ulp, or of 1e-5 ulp, is detected. What it cannot decide is a true
  value that lies within the reference width of a floating-point number; `_Undecided` is
  raised then, never a pass. The references are the trusted part of this file; they are
  cross-checked only by `test_references_are_narrow_and_consistent`.

Width ("tightness") is recorded, not asserted. `excess` is how far an endpoint lies outside the
exact value, in units in the last place of that value: below 1 means the endpoint is the nearest
floating-point number on the outer side. Set IV_ROUNDING_STATS=<path> to write the table as JSON.

Tested argument ranges for the transcendental functions (endpoints are binary floating-point
numbers of at most `prec` bits; prec is 53, 64 and 113, the module uses 64):
  exp   |x| <= 64, and |x| down to 2**-5000
  log   x in [2**-5000, 2**5000], including the neighbours of 1
  sin, cos   |x| <= 2**200 (argument reduction of the reference with a 1400-bit enclosure of
        pi), including the floating-point numbers nearest to k*pi/2 for k = 1..24
  x**(p/r)   x in [2**-41, 2**41], |p| <= 9, 1 <= r <= 9 (exact, no series)
"""

from __future__ import annotations

import json
import os
import random
from fractions import Fraction as F

import mpmath
import pytest
from mpmath import iv, mpf

from physverify.expr import E, parse
from physverify.tools import enclosure

MODULE_PREC = 64
PRECS = (53, 64, 113)

# The module sets its precision at import; the tests below must leave it as they found it.
assert iv.prec == MODULE_PREC, "enclosure.py is expected to set iv.prec = 64 at import"


@pytest.fixture(autouse=True)
def _restore_prec():
    before = iv.prec
    yield
    iv.prec = before
    assert iv.prec == MODULE_PREC


@pytest.fixture(params=PRECS)
def prec(request):
    iv.prec = request.param
    return request.param


# ------------------------------------------------------------------ exact conversion

def _frac(t) -> F:
    """Exact value of an mpmath raw float (sign, man, exp, bc), with a round-trip check."""
    sign, man, exp, bc = t
    man, exp = int(man), int(exp)
    if man == 0:
        assert exp == 0, f"not a finite number: {t!r}"       # inf / nan have man = 0, exp != 0
        return F(0)
    f = F(man) * F(2) ** exp
    f = -f if sign else f
    # round trip: rebuild the normalised fields from the Fraction alone
    num, den = abs(f.numerator), f.denominator
    k = den.bit_length() - 1
    assert den == 1 << k, "endpoint is not dyadic"
    tz = (num & -num).bit_length() - 1
    assert (num >> tz, tz - k, (num >> tz).bit_length(), f < 0) == (man, exp, int(bc), bool(sign)), t
    return f


def lo(x) -> F:
    return _frac(x._mpi_[0])


def hi(x) -> F:
    return _frac(x._mpi_[1])


def _flog2(v: F) -> int:
    """floor(log2 |v|), exactly."""
    n, d = abs(v.numerator), v.denominator
    e = n.bit_length() - d.bit_length()
    ge = n >= (d << e) if e >= 0 else (n << -e) >= d
    return e if ge else e - 1


def _is_pow2(v: F) -> bool:
    n, d = abs(v.numerator), v.denominator
    return n & (n - 1) == 0 and d & (d - 1) == 0


def _iroot(n: int, r: int) -> int:
    """floor(n ** (1/r)) for integers, by bisection."""
    a, b = 0, 1 << (n.bit_length() // r + 1)
    while b - a > 1:
        m = (a + b) // 2
        a, b = (m, b) if m ** r <= n else (a, m)
    return a


def _ulp(v: F, p: int) -> F:
    """One unit in the last place of a p-bit float in the binade of v (v != 0)."""
    return F(2) ** (_flog2(v) - p + 1)


def _down(v: F, p: int) -> F:
    """Largest p-bit float <= v (our own rounding, integers only)."""
    if v == 0:
        return v
    u = _ulp(v, p)
    return (v / u).__floor__() * u


def _up(v: F, p: int) -> F:
    return -_down(-v, p)


def _mk(a: F, b: F):
    """The interval the module would build for [a, b]; for p-bit dyadics it is exactly [a, b]."""
    return enclosure._box(a, b)


_EXACT: dict = {}


def _exact(a: F, b: F):
    """The interval [a, b] at the current precision, built as the module builds it and read
    back to make sure it is exactly [a, b]. Cached (intervals are immutable)."""
    key = (iv.prec, a, b)
    x = _EXACT.get(key)
    if x is None:
        x = _EXACT[key] = _mk(a, b)
        assert (lo(x), hi(x)) == (a, b), "input was not representable at this precision"
    return x


# ------------------------------------------------------------------ containment helpers + stats

STATS: dict[str, dict] = {}


def _record(op: str, how: str, p: int, *excesses: F):
    s = STATS.setdefault(f"{op}@{p}", {"op": op, "prec": p, "how": how, "cases": 0, "max_excess_ulp": 0.0,
                                       "hist": {"0": 0, "(0,1)": 0, "[1,2)": 0, "[2,4)": 0, ">=4": 0}})
    s["cases"] += 1
    for x in excesses:
        s["max_excess_ulp"] = max(s["max_excess_ulp"], float(x))
        key = "0" if x == 0 else "(0,1)" if x < 1 else "[1,2)" if x < 2 else "[2,4)" if x < 4 else ">=4"
        s["hist"][key] += 1


def _excess(L: F, U: F, ex_lo: F, ex_hi: F, p: int) -> tuple[F, ...]:
    out = []
    for gap, ref in ((ex_lo - L, ex_lo), (U - ex_hi, ex_hi)):
        if ref != 0:
            out.append(gap / _ulp(ref, p))
        elif gap != 0:
            out.append(F(10**9))        # exact endpoint 0 but the interval went past it
        else:
            out.append(F(0))
    return tuple(out)


def encloses(L: F, U: F, ex_lo: F, ex_hi: F) -> bool:
    """Exact containment of the exact range [ex_lo, ex_hi] in [L, U]."""
    return L <= ex_lo and ex_hi <= U


def sqrt_encloses(L: F, U: F, a: F, b: F) -> bool:
    """[L, U] contains sqrt of every point of [a, b] (a >= 0): decided by squaring."""
    return L >= 0 and L * L <= a and U >= 0 and U * U >= b


def root_encloses(L: F, U: F, v_lo: F, v_hi: F, r: int) -> bool:
    """[L, U] contains the positive r-th roots of every point of [v_lo, v_hi] (v_lo > 0)."""
    return L > 0 and L ** r <= v_lo and U ** r >= v_hi


class _Undecided(AssertionError):
    """The reference enclosure is too wide to tell: a failure of the test, not of mpmath."""


def ref_encloses(L: F, U: F, inf_ref: tuple[F, F], sup_ref: tuple[F, F]) -> bool:
    """[L, U] against rigorous enclosures of the infimum and of the supremum of the true range
    (for a point value both are the same enclosure).

    True: L <= inf_ref[0] and U >= sup_ref[1], so [L, U] certainly contains the true range.
    False: L > inf_ref[1] or U < sup_ref[0], certainly a wrong-direction endpoint.
    Anything in between raises `_Undecided` (the reference would have to be narrower).
    """
    assert inf_ref[0] <= inf_ref[1] and sup_ref[0] <= sup_ref[1]
    if L > inf_ref[1] or U < sup_ref[0]:
        return False
    if L <= inf_ref[0] and sup_ref[1] <= U:
        return True
    raise _Undecided(f"endpoint inside a reference enclosure: [{L}, {U}] vs {inf_ref}, {sup_ref}")


def _check(op, p, x, ex_lo, ex_hi, what=""):
    """Exact containment of [ex_lo, ex_hi] in the interval x, and the excess in ulps."""
    L, U = lo(x), hi(x)
    assert encloses(L, U, ex_lo, ex_hi), f"{op} at prec {p}: [{L}, {U}] does not contain [{ex_lo}, {ex_hi}] {what}"
    _record(op, "exact", p, *_excess(L, U, ex_lo, ex_hi, p))


# FOUND BY THESE TESTS in mpmath 1.4.1 (the reduced examples are at the end of the
# file): the UPPER endpoint of iv.exp and iv.log can lie BELOW the true value. In every case
# seen the shortfall is under 2.2e-4 ulp (about 2**-12); the lower endpoint was never found on
# the wrong side.
# So for exp, log and the rational power built from them the broad tests assert what holds:
# the lower endpoint is a true lower bound, and the upper endpoint is short by less than this
# bound. Every shortfall is counted in STATS ("wrong_direction"), not hidden.
KNOWN_UPPER_SHORTFALL_ULP = F(1, 2**10)


def _record_shortfall(op: str, p: int, miss: F):
    s = STATS.setdefault(f"{op}@{p}", {"op": op, "prec": p, "how": "enclosure", "cases": 0, "max_excess_ulp": 0.0,
                                       "hist": {"0": 0, "(0,1)": 0, "[1,2)": 0, "[2,4)": 0, ">=4": 0}})
    s["cases"] += 1
    s["wrong_direction"] = s.get("wrong_direction", 0) + 1
    s["max_shortfall_ulp"] = max(s.get("max_shortfall_ulp", 0.0), float(miss))


PADDED = {"exp": 0, "log": 0}     # exp / log evaluations checked through `enclosure.ieval`, all precisions
DONE: set = set()                 # the tests that add to PADDED and ran to the end, as (name, prec)
_X = E("var", name="x")


def _check_padded(fn: str, tag: str, p: int, x, inf_ref, sup_ref, what=""):
    """exp or log as the module evaluates it (`ieval`, padded): contains the reference, no allowance."""
    assert iv.prec == p
    r = enclosure.ieval(E("app", (_X,), fn), {"x": x})
    assert ref_encloses(lo(r), hi(r), inf_ref, sup_ref), f"padded {fn} at prec {p}: [{lo(r)}, {hi(r)}] {what}"
    _record(f"{fn}{tag} (padded)", "enclosure", p, *_excess(lo(r), hi(r), inf_ref[0], sup_ref[1], p))
    PADDED[fn] += 1


def _check_ref(op, p, x, inf_ref, sup_ref, what="", known_shortfall=False):
    """Containment of the reference enclosures (see `ref_encloses`), and the excess in ulps.

    With `known_shortfall` (exp and log only) an upper endpoint certainly below the true
    supremum is counted instead of failing, provided the lower endpoint is certainly sound and
    the shortfall is certainly below KNOWN_UPPER_SHORTFALL_ULP."""
    L, U = lo(x), hi(x)
    if known_shortfall and L <= inf_ref[0] and U < sup_ref[0]:
        miss = (sup_ref[1] - U) / _ulp(sup_ref[1], p)
        assert miss < KNOWN_UPPER_SHORTFALL_ULP, f"{op} at prec {p}: upper endpoint short by {float(miss)} ulp {what}"
        _record_shortfall(op, p, miss)
        return
    assert ref_encloses(L, U, inf_ref, sup_ref), f"{op} at prec {p}: [{L}, {U}] vs {inf_ref}, {sup_ref} {what}"
    _record(op, "enclosure", p, *_excess(L, U, inf_ref[0], sup_ref[1], p))


@pytest.fixture(scope="module", autouse=True)
def _dump_stats():
    yield
    path = os.environ.get("IV_ROUNDING_STATS")
    if path:
        with open(path, "w") as f:
            json.dump({"mpmath": mpmath.__version__, "backend": mpmath.libmp.BACKEND,
                       "rows": sorted(STATS.values(), key=lambda s: (s["op"], s["prec"])),
                       "search": SEARCH}, f, indent=1)


SEARCH: dict[str, dict] = {}


# ------------------------------------------------------------------ inputs

def _dyadic(rng: random.Random, p: int, emax: int = 80) -> F:
    """A nonzero float of at most p bits; the mantissa length and the exponent vary."""
    bits = rng.choice((1, 2, 3, p // 2, p - 1, p, p, p, p))
    man = rng.getrandbits(bits) | 1 | (1 << (bits - 1))
    e = rng.choice((0, 0, rng.randint(-8, 8), rng.randint(-emax, emax)))
    v = F(man) * F(2) ** (e - bits + 1)
    return -v if rng.random() < 0.5 else v


def _interval(rng: random.Random, p: int, emax: int = 80) -> tuple[F, F]:
    """A point, a one-ulp box, a narrow box or a wide (often mixed-sign) box."""
    a = _dyadic(rng, p, emax)
    kind = rng.randrange(5)
    if kind == 0:
        return a, a
    if kind == 1:
        return a, _up(a + _ulp(a, p) / 4, p)
    if kind == 2:
        b = a + abs(a) * F(rng.randint(1, 1000), 10**6)
        return a, _up(b, p)
    b = _dyadic(rng, p, emax)
    if kind == 3:
        b = b * F(2) ** (_flog2(a) - _flog2(b))          # same binade, any signs
    return min(a, b), max(a, b)


def _hard_points(p: int) -> list[F]:
    """Operands whose sums, products and quotients hit the rounding corner cases at precision p."""
    one = F(1)
    pts = [
        one, F(2), F(3), F(1, 2), F(3, 2),                           # exact results
        F(2**p - 1), F(2**(p - 1) + 1), F(2**(p - 1)),                # full mantissas, power of two
        F(2**p), F(2**p - 1, 2**p), F(2**p - 1, 2**(p - 1)),          # 1 - ulp/2, 2 - ulp
        F(2**(p - 1) + 1, 2**(p - 1)),                                # 1 + ulp
        F(2) ** -p, F(2) ** -(p + 1), F(2) ** (-p - 1) * 3,           # half an ulp of 1 and around it
        F(2) ** -2000, F(2) ** 2000, F(2**p - 1) * F(2) ** -2000,     # tiny and huge exponents
        F(2**p - 1) * F(2) ** 1500,
    ]
    return pts + [-v for v in pts]


def _field_range(op: str, a: F, b: F, c: F, d: F) -> tuple[F, F]:
    """Exact range of x op y over [a, b] x [c, d] (for '/', 0 is not in [c, d])."""
    if op == "+":
        return a + c, b + d
    if op == "-":
        return a - d, b - c
    if op == "*":
        c4 = (a * c, a * d, b * c, b * d)
    else:
        assert c > 0 or d < 0
        c4 = (a / c, a / d, b / c, b / d)
    return min(c4), max(c4)


_OPS = {"+": lambda x, y: x + y, "-": lambda x, y: x - y, "*": lambda x, y: x * y, "/": lambda x, y: x / y}


def _field_case(p: int, X: tuple[F, F], Y: tuple[F, F], tag: str = ""):
    x, y = _exact(*X), _exact(*Y)
    for op, f in _OPS.items():
        if op == "/" and Y[0] <= 0 <= Y[1]:
            continue                              # the module raises Unsafe before dividing
        _check(op + tag, p, f(x, y), *_field_range(op, *X, *Y), what=(X, op, Y))


# ------------------------------------------------------------------ 1, 2, 6: field operations

def test_endpoint_conversion_round_trip():
    """`_frac` is exact: it reproduces hand-computed values and rejects non-finite endpoints."""
    assert _frac(mpf(0.1)._mpf_) == F(3602879701896397, 36028797018963968)
    assert _frac((1, 5, -3, 3)) == F(-5, 8)
    assert _frac((0, 0, 0, 0)) == 0
    with pytest.raises(AssertionError):
        _frac(mpmath.inf._mpf_)
    with pytest.raises(AssertionError):
        _frac((0, 6, 0, 3))                       # an unnormalised mantissa is not accepted


def test_field_ops_seeded(prec):
    """+, -, *, / on 800 seeded pairs of boxes (points, one-ulp, narrow, wide, mixed sign).

    Both endpoints are checked separately against the exact rational range (for * and / the
    exact min and max over the four endpoint products or quotients). Detects any endpoint on
    the wrong side of the exact range, by any amount.
    """
    rng = random.Random(20261129 + prec)
    for _ in range(800):
        _field_case(prec, _interval(rng, prec), _interval(rng, prec))


def test_field_ops_hard_cases(prec):
    """Every pair of the corner operands, as points and as the box between them: results that
    are exactly representable, exactly half-way between two floats (2**p - 1 + 1/2,
    (2**(p-1) + 1) * 3), one unit from a power of two (2**p + 1, 2**p - 1/2), sums whose small
    term is far below the last place (1 + 2**-2000, sticky), exponents +-2000, all sign
    patterns, products of boxes containing zero, division by boxes next to zero."""
    pts = _hard_points(prec)
    for a in pts:
        for b in pts:
            _field_case(prec, (a, a), (b, b), tag=" (hard)")
    rng = random.Random(7 + prec)
    for _ in range(200):
        a, b, c, d = (rng.choice(pts) for _ in range(4))
        _field_case(prec, (min(a, b), max(a, b)), (min(c, d), max(c, d)), tag=" (hard)")
    zero = F(0)
    for a in pts:                                  # boxes with an endpoint exactly zero
        X = (min(a, zero), max(a, zero))
        for b in pts[::5]:
            _field_case(prec, X, (b, b), tag=" (hard)")
            _field_case(prec, X, (min(b, -b), max(b, -b)), tag=" (hard)")


def test_neg_abs_mid_and_int_operands(prec):
    """Unary minus, abs, .mid and the mixed forms the module writes: `H * H / 2` (interval by a
    Python int) and `iv.mpf([0, 1]) * H`. -x and abs(x) must contain the exact range; .mid must
    lie in the box (it is rounded to nearest, so it is NOT the exact midpoint in general; the
    module only uses it in the untrusted planner)."""
    rng = random.Random(99 + prec)
    not_exact_mid = 0
    for _ in range(400):
        a, b = _interval(rng, prec)
        x = _exact(a, b)
        _check("neg", prec, -x, -b, -a)
        ex_abs = (min(abs(a), abs(b)) if a * b > 0 else F(0), max(abs(a), abs(b)))
        _check("abs", prec, abs(x), *ex_abs)
        m = x.mid
        assert lo(m) == hi(m) and a <= lo(m) <= b, f".mid outside the box: {a}, {b}"
        not_exact_mid += lo(m) != (a + b) / 2
        n = rng.choice((2, 3, 7, -5, 10**30 + 1))
        _check("iv / int", prec, x / n, *sorted((a / n, b / n)))
        _check("iv * int", prec, x * n, *sorted((a * n, b * n)))
        _check("[0,1] * iv", prec,iv.mpf([0, 1]) * x, min(a, F(0)), max(b, F(0)))
    assert not_exact_mid > 0        # documents that .mid rounds; nothing may rely on it being exact


def test_integer_powers(prec):
    """x ** n for n in -7..9 through `enclosure.ieval` (kind powi). Exact range: monotone in |x|,
    [0, max] for even n on a box containing zero, the reciprocal range for n < 0 (the module
    refuses n < 0 on a box containing zero)."""
    rng = random.Random(4242 + prec)
    for _ in range(400):
        a, b = _interval(rng, prec, emax=40)
        n = rng.randint(-7, 9)
        if n < 0 and a <= 0 <= b:
            continue
        m = abs(n)
        ends = sorted((a ** m, b ** m))
        if m == 0:
            ends = [F(1), F(1)]
        elif m % 2 == 0 and a <= 0 <= b:
            ends = [F(0), ends[1]]
        if n < 0:
            ends = [1 / ends[1], 1 / ends[0]]
        r = enclosure.ieval(E("powi", (E("var", name="x"),), q=n), {"x": _exact(a, b)})
        _check("x ** int", prec, r, *ends, what=("box", a, b, "power", n))


# ------------------------------------------------------------------ 3: sqrt

def _sqrt_case(p, a: F, b: F, tag=""):
    r = iv.sqrt(_exact(a, b))
    L, U = lo(r), hi(r)
    assert sqrt_encloses(L, U, a, b), f"sqrt at prec {p}: [{L}, {U}] for [{a}, {b}]"
    # tightness, recorded as 0 (endpoint is the exact root), 1/2 (the nearest float on the outer
    # side) or 1 (not the nearest); decided by squaring the neighbouring float
    if L * L == a:
        eL = F(0)
    else:
        eL = F(1, 2) if (L + _ulp(L, p)) ** 2 > a else F(1)
    if U * U == b:
        eU = F(0)
    else:
        prev = U - (_ulp(U, p) / 2 if _is_pow2(U) else _ulp(U, p))
        eU = F(1, 2) if prev * prev < b else F(1)
    _record("sqrt" + tag, "exact", p, eL, eU)
    return L, U


def test_sqrt_seeded(prec):
    """sqrt on 800 seeded positive boxes: L*L <= a and U*U >= b, exactly. Any endpoint on the
    wrong side of the true root is detected. (Recorded for tightness: 0 = the exact root, 1/2 = the
    nearest float on the outer side, 1 = further out; the amount is not measured for sqrt.)"""
    rng = random.Random(31337 + prec)
    for _ in range(800):
        a, b = _interval(rng, prec)
        a, b = sorted((abs(a), abs(b)))
        _sqrt_case(prec, a, b)


def test_sqrt_perfect_squares_and_neighbours(prec):
    """The enclosure of the root of a perfect square must contain the exact root (whether it is
    the point itself is recorded as tightness, not asserted); the float neighbours of a perfect
    square, whose roots are irrational and very close to a float, must still be enclosed."""
    rng = random.Random(555 + prec)
    roots = [F(1), F(2), F(3), F(2**(prec // 2) - 1), F(2**(prec // 2 - 1) + 1, 2**7), F(3, 2**4000),
             F(5) * F(2) ** 3000] + [abs(_dyadic(rng, prec // 2)) for _ in range(150)]
    for s in roots:
        sq = s * s
        L, U = _sqrt_case(prec, sq, sq, tag=" (squares)")
        assert L <= s <= U
        u = _ulp(sq, prec)
        for a, b in ((sq - u, sq - u), (sq + u, sq + u), (_down(sq - u / 2, prec), sq), (sq, sq + u)):
            if (a, b) == (_down(a, prec), _up(b, prec)):
                _sqrt_case(prec, a, b, tag=" (squares)")


# ------------------------------------------------------------------ 4: rigorous references

def _fl(n: int, d: int) -> int:
    return n // d


def _ce(n: int, d: int) -> int:
    return -((-n) // d)


_PI_BITS = 1400


def _atan_inv(n: int, terms: int) -> tuple[F, F]:
    """atan(1/n) = sum (-1)**k / ((2k+1) n**(2k+1)): alternating with decreasing terms, so an
    even number of terms is a lower bound and one more term an upper bound."""
    assert terms % 2 == 0
    s = F(0)
    for k in range(terms):
        s += F((-1) ** k, (2 * k + 1) * n ** (2 * k + 1))
    return s, s + F(1, (2 * terms + 1) * n ** (2 * terms + 1))


_PI = None


def _pi_ref() -> tuple[F, F]:
    """Machin: pi = 16 atan(1/5) - 4 atan(1/239), then widened outward to a 2**-1400 grid."""
    global _PI
    if _PI is None:
        a5, a239 = _atan_inv(5, 304), _atan_inv(239, 90)        # 5**-609 and 239**-181 < 2**-1410
        p_lo, p_hi = 16 * a5[0] - 4 * a239[1], 16 * a5[1] - 4 * a239[0]
        g = 1 << _PI_BITS
        _PI = (F(_fl(p_lo.numerator * g, p_lo.denominator), g), F(_ce(p_hi.numerator * g, p_hi.denominator), g))
        assert 0 < _PI[1] - _PI[0] <= F(4, g) and F(314159, 100000) < _PI[0] < _PI[1] < F(314160, 100000)
    return _PI


def _exp_ref(x: F) -> tuple[F, F]:
    """Enclosure of exp(x), x rational, |x| <= 64.

    For y = |x|: exp(y) = S_N + R with S_N = sum_{k<N} y**k / k! and, once N + 1 > 2y,
    0 < R <= y**N / N! * 1 / (1 - y / (N + 1)) <= 2 y**N / N!. Each term is rounded down and up
    on a 2**-G grid in integers. exp(-y) is the reciprocal enclosure. Relative width < 2**-400.
    """
    y = abs(x)
    assert y <= 64
    if x == 0:
        return F(1), F(1)
    G = 460
    n, d = y.numerator, y.denominator
    s_lo = s_hi = 0
    num, den, k = 1 << G, 1, 0           # term k = num / den / 2**G, exactly
    while True:
        t_hi = _ce(num, den)
        if k + 1 > 2 * y and t_hi <= 2:  # remainder <= 2 * (term k) <= 4 grid units
            break
        s_lo += _fl(num, den)
        s_hi += t_hi
        k += 1
        num *= n
        den *= d * k
    e_lo, e_hi = F(s_lo, 1 << G), F(s_hi + 2 * t_hi, 1 << G)
    assert 1 <= e_lo < e_hi
    return (e_lo, e_hi) if x > 0 else (1 / e_hi, 1 / e_lo)


def _atanh2(z: F, G: int) -> tuple[F, F]:
    """Enclosure of 2 atanh(z) for 0 < z <= 1/3: 2 sum_{k<N} z**(2k+1)/(2k+1) plus a remainder
    in (0, 2 z**(2N+1) / ((2N+1)(1 - z*z))] <= 9/4 * z**(2N+1) / (2N+1)."""
    assert 0 < z <= F(1, 3)
    n, d = z.numerator, z.denominator
    s_lo = s_hi = 0
    num, den, k = 2 * n << G, d, 0       # 2 z**(2k+1) * 2**G = num / den
    while True:
        t_hi = _ce(num, den * (2 * k + 1))
        if t_hi <= 1:
            break
        s_lo += _fl(num, den * (2 * k + 1))
        s_hi += t_hi
        k += 1
        num *= n * n
        den *= d * d
    return F(s_lo, 1 << G), F(s_hi + 2, 1 << G)      # remainder <= 9/8 * (next term) < 2 grid units


_LN2 = None


def _log_ref(x: F) -> tuple[F, F]:
    """Enclosure of log(x), x > 0 rational: x = m * 2**e with m in [3/4, 3/2),
    log x = 2 atanh((m - 1) / (m + 1)) + e * log 2, log 2 = 2 atanh(1/3); |z| <= 1/5.
    With e = 0 (x near 1) the grid is scaled by |z|, so the width is relative to the value."""
    global _LN2
    assert x > 0
    if x == 1:
        return F(0), F(0)
    if _LN2 is None:
        _LN2 = _atanh2(F(1, 3), 460)
    e = _flog2(x)
    m = x / F(2) ** e
    if m >= F(3, 2):
        m, e = m / 2, e + 1
    z = (m - 1) / (m + 1)
    if z == 0:
        l_lo = l_hi = F(0)
    else:
        a_lo, a_hi = _atanh2(abs(z), 460 + max(0, -_flog2(z)))
        l_lo, l_hi = (a_lo, a_hi) if z > 0 else (-a_hi, -a_lo)
    k_lo, k_hi = sorted((e * _LN2[0], e * _LN2[1]))
    return l_lo + k_lo, l_hi + k_hi


def _sin_small(r_lo: F, r_hi: F) -> tuple[F, F]:
    """Enclosure of sin over [r_lo, r_hi] with 0 < r_lo <= r_hi <= 8/5.

    Terms t_j(r) = r**(2j+1) / (2j+1)! increase with r and, as r*r < 6, decrease with j, so for
    every r in the box the partial sums with an even number of terms are below sin r and those
    with an odd number above (alternating series). Each term is kept as an integer enclosure on
    a 2**-G grid, G scaled by r_lo so that the width is relative to the value.
    """
    assert 0 < r_lo <= r_hi <= F(8, 5)
    G = 470 + max(0, -_flog2(r_lo))
    g = 1 << G
    t_lo, t_hi = _fl(r_lo.numerator * g, r_lo.denominator), _ce(r_hi.numerator * g, r_hi.denominator)
    q_lo, q_hi = _fl(t_lo * t_lo, g), _ce(t_hi * t_hi, g)
    lo_s = hi_s = 0
    j = 0                                 # (t_lo, t_hi) encloses term j, j even
    while True:
        lo_s += t_lo
        hi_s += t_hi
        upper = hi_s                      # an odd number of terms: above sin r
        c = (2 * j + 2) * (2 * j + 3)
        t_lo, t_hi = _fl(t_lo * q_lo, g * c), _ce(t_hi * q_hi, g * c)       # term j + 1
        lo_s -= t_hi
        hi_s -= t_lo
        lower = lo_s                      # an even number of terms: below sin r
        if t_hi <= 1:
            return F(lower, g), F(upper, g)
        c = (2 * j + 4) * (2 * j + 5)
        t_lo, t_hi = _fl(t_lo * q_lo, g * c), _ce(t_hi * q_hi, g * c)       # term j + 2
        j += 2


def _sin_ref(t_lo: F, t_hi: F) -> tuple[F, F]:
    """Enclosure of sin over the (tiny) rational box [t_lo, t_hi], any magnitude up to 2**200.

    k = nearest integer to t / pi; r = t - k pi is enclosed with the Machin enclosure of pi and
    sin t = (-1)**k sin r, |r| <= 8/5. The result is clipped to [-1, 1].
    """
    p_lo, p_hi = _pi_ref()
    assert abs(t_lo) <= F(2) ** 201 and abs(t_hi) <= F(2) ** 201
    k = (t_lo / p_lo + F(1, 2)).__floor__()
    r_lo = t_lo - k * (p_hi if k >= 0 else p_lo)
    r_hi = t_hi - k * (p_lo if k >= 0 else p_hi)
    if r_lo == 0 == r_hi:
        return F(0), F(0)
    if r_lo > 0:
        s_lo, s_hi = _sin_small(r_lo, r_hi)
    elif r_hi < 0:
        s_hi, s_lo = (-v for v in _sin_small(-r_hi, -r_lo))
    else:
        raise _Undecided(f"argument within the pi enclosure of a multiple of pi: {t_lo}")
    if k % 2:
        s_lo, s_hi = -s_hi, -s_lo
    return max(s_lo, F(-1)), min(s_hi, F(1))


def _cos_ref(t: F) -> tuple[F, F]:
    """cos t = sin(t + pi/2), with pi/2 enclosed. cos 0 = 1 exactly."""
    if t == 0:
        return F(1), F(1)
    p_lo, p_hi = _pi_ref()
    return _sin_ref(t + p_lo / 2, t + p_hi / 2)


def _has_point(a: F, b: F, c_num: int) -> bool:
    """Does [a, b] contain a point c_num * pi/2 + 2 k pi (k integer)? Decided with the pi
    enclosure; `_Undecided` if an endpoint is within the enclosure of such a point."""
    p_lo, p_hi = _pi_ref()
    k0 = ((a - c_num * p_lo / 2) / (2 * p_lo)).__floor__()
    for k in (k0 - 1, k0, k0 + 1, k0 + 2):
        m = c_num + 4 * k                                  # the point is m * pi / 2
        pt_lo, pt_hi = sorted((m * p_lo / 2, m * p_hi / 2))
        if a <= pt_lo and pt_hi <= b:
            return True
        if not (pt_hi < a or pt_lo > b):
            raise _Undecided("box endpoint within the pi enclosure of an extremum")
    return False


def _trig_range(fn: str, a: F, b: F) -> tuple[tuple[F, F], tuple[F, F]]:
    """Rigorous enclosures of the infimum and the supremum of sin or cos over [a, b]: from the
    endpoint values, or exactly -1 / +1 when a minimum / maximum lies inside."""
    ref = (lambda t: _sin_ref(t, t)) if fn == "sin" else _cos_ref
    ra, rb = ref(a), ref(b)
    top, bottom = (1, -1) if fn == "sin" else (0, 2)       # in units of pi/2
    sup = (F(1), F(1)) if _has_point(a, b, top) else (max(ra[0], rb[0]), max(ra[1], rb[1]))
    inf = (F(-1), F(-1)) if _has_point(a, b, bottom) else (min(ra[0], rb[0]), min(ra[1], rb[1]))
    return inf, sup


_REF = {"exp": _exp_ref, "log": _log_ref}


def _mono_case(fn: str, p: int, a: F, b: F, tag=""):
    """exp or log (increasing) on [a, b]: lower endpoint against the reference at a, upper at b.
    Raw mpmath: the upper endpoint may show the known shortfall (see KNOWN_UPPER_SHORTFALL_ULP).
    Through `ieval` (padded): both endpoints, no allowance."""
    x, ra, rb = _exact(a, b), _REF[fn](a), _REF[fn](b)
    _check_ref(fn + tag, p, getattr(iv, fn)(x), ra, rb, what=("on", a, b), known_shortfall=True)
    _check_padded(fn, tag, p, x, ra, rb, what=("on", a, b))


def _trig_case(fn: str, p: int, a: F, b: F, tag=""):
    r = getattr(iv, fn)(_exact(a, b))
    _check_ref(fn + tag, p, r, *_trig_range(fn, a, b), what=("on", a, b))


def test_references_are_narrow_and_consistent():
    """The references themselves, checked only with exact arithmetic: widths far below an ulp at
    113 bits, and identities between independently computed enclosures (exp(a) exp(b) vs
    exp(a + b); log(xy) vs log x + log y; sin**2 + cos**2 = 1; sin(pi/6) = 1/2 through the pi
    enclosure; exp(log-enclosure of 2) around 2; x - x**3/6 <= sin x <= x). A mistake in a
    series or a remainder bound would show up here as disjoint enclosures. It is a consistency
    check, not a proof."""
    def overlap(u, v):
        return u[0] <= v[1] and v[0] <= u[1]

    def rel_width(u):
        return (u[1] - u[0]) / max(abs(u[0]), abs(u[1]))

    def sq(u):
        return (min(u[0] ** 2, u[1] ** 2) if u[0] * u[1] > 0 else F(0), max(u[0] ** 2, u[1] ** 2))

    rng = random.Random(2718)
    tiny = F(2) ** -300
    for _ in range(40):
        a, b = (F(rng.randint(-2**40, 2**40), 2**36) for _ in range(2))
        ea, eb, eab = _exp_ref(a), _exp_ref(b), _exp_ref(a + b)
        assert overlap((ea[0] * eb[0], ea[1] * eb[1]), eab) and max(map(rel_width, (ea, eb, eab))) < tiny
        x, y = (F(rng.randint(1, 2**64), rng.randint(1, 2**64)) for _ in range(2))
        lx, ly, lxy = _log_ref(x), _log_ref(y), _log_ref(x * y)
        assert overlap((lx[0] + ly[0], lx[1] + ly[1]), lxy) and rel_width(lx) < tiny
        t = F(rng.randint(-2**70, 2**70), 2**rng.randint(0, 66))
        s, c = _sin_ref(t, t), _cos_ref(t)
        (s2l, s2h), (c2l, c2h) = sq(s), sq(c)
        assert s2l + c2l <= 1 <= s2h + c2h and s2h + c2h - s2l - c2l < tiny
        assert rel_width(s) < tiny and rel_width(c) < tiny
    p_lo, p_hi = _pi_ref()
    s = _sin_ref(p_lo / 6, p_hi / 6)
    assert s[0] <= F(1, 2) <= s[1] and s[1] - s[0] < tiny
    l2 = _log_ref(F(2))
    assert _exp_ref(l2[0])[0] <= 2 <= _exp_ref(l2[1])[1]
    assert _log_ref(F(1)) == (0, 0) and _exp_ref(F(0)) == (1, 1) and _sin_ref(F(0), F(0)) == (0, 0)
    # small arguments keep a relative width (no absolute grid)
    for x in (F(2) ** -5000, F(3) * F(2) ** -700):
        sx = _sin_ref(x, x)
        assert rel_width(sx) < tiny and rel_width(_log_ref(1 + x)) < tiny
        assert x - x ** 3 / 6 <= sx[1] and sx[0] <= x


def test_pi(prec):
    """iv.pi against the Machin enclosure (alternating-series bounds, exact Fractions; width at
    most 2**-1398). Contains it, and is one ulp wide: the two floats adjacent to pi. Also as the
    module uses it, through `enclosure.ieval`: the constant inside arithmetic (`pi * x`,
    `x + (-pi)`), against the range computed with the same enclosure of pi."""
    ref = _pi_ref()
    p_lo, p_hi = ref
    x = +iv.pi
    _check_ref("pi", prec, x, ref, ref)
    assert hi(x) - lo(x) == _ulp(p_lo, prec)
    rng = random.Random(314 + prec)
    var, pi = E("var", name="x"), E("pi")
    for _ in range(100):
        a, b = _interval(rng, prec)
        env = {"x": _exact(a, b)}
        r = enclosure.ieval(E("mul", (pi, var)), env)
        _check_ref("pi * x", prec, r, tuple(sorted((a * p_lo, a * p_hi))), tuple(sorted((b * p_lo, b * p_hi))))
        r = enclosure.ieval(E("add", (var, E("neg", (pi,)))), env)
        _check_ref("x + (-pi)", prec, r, (a - p_hi, a - p_lo), (b - p_hi, b - p_lo))


def test_exp_log(prec):
    """exp on |x| <= 64 and log on [2**-81, 2**81], 150 seeded boxes each plus corner arguments
    (0 and 1 exactly, the float neighbours of 0 and 1, 2**-5000, powers of two, 2**+-5000 for
    log). The reference is narrower than 2**-300 relative, so a wrong-direction endpoint of any
    size above that is detected.

    Asserted of the raw mpmath call: the lower endpoint is <= the reference lower bound of f(a),
    with no allowance. For the upper endpoint see KNOWN_UPPER_SHORTFALL_ULP: mpmath 1.4.1 does
    return upper endpoints below the true value, so here an upper endpoint may be short by less
    than 2**-10 ulp, and each such case is counted.
    Asserted of the padded call through `enclosure.ieval`, on the same arguments: it contains the
    reference at both endpoints, with no allowance (see `_mono_case`)."""
    rng = random.Random(1618 + prec)
    for _ in range(150):
        a, b = (max(min(v, F(64)), F(-64)) for v in _interval(rng, prec, emax=5))
        _mono_case("exp", prec, a, b)
        a, b = _interval(rng, prec)
        a, b = sorted((abs(a), abs(b)))
        _mono_case("log", prec, a, b)
    u = F(2) ** -prec
    for a, b in ((F(0), F(0)), (-u, u), (F(2) ** -5000, F(2) ** -5000), (-F(2) ** -5000, F(0)),
                 (F(1), F(1)), (F(-1), F(1)), (F(64), F(64)), (F(-64), F(-64)), (F(-64), F(64))):
        _mono_case("exp", prec, a, b, tag=" (corner)")
    for a, b in ((F(1), F(1)), (1 - u, 1 + 2 * u), (1 - u, 1 - u), (1 + 2 * u, 1 + 2 * u), (F(2), F(2)),
                 (F(1, 2), F(4)), (F(2) ** -5000, F(2) ** 5000), (F(3) * F(2) ** -5000, F(3) * F(2) ** -5000),
                 (F(2**prec - 1), F(2**prec - 1))):
        _mono_case("log", prec, a, b, tag=" (corner)")
    for fn, a in (("exp", F(0)), ("log", F(1))):          # the two exact values
        r = getattr(iv, fn)(_exact(a, a))
        assert lo(r) <= (fn == "exp") <= hi(r)
    DONE.add(("test_exp_log", prec))


def test_exp_log_short_arguments(prec):
    """exp(+-m / 2**k) and log(1 +- m / 2**k) for m in (1, 3, 255) and every k from 8 to
    prec + 7 for which the argument is representable: arguments with few significant bits.
    This is where the wrong-direction upper endpoints of mpmath 1.4.1 are dense: the function is
    evaluated with about 14 to 20 guard bits and no error bound, and for such arguments the
    truncated value is often exactly a float, which directed rounding then leaves in place
    although the true value is slightly larger. Same assertions as `test_exp_log`, raw and
    padded; the count of wrong-direction upper endpoints of the raw call is recorded and must be
    nonzero (if it is zero, mpmath has changed, and
    `test_raw_exp_and_log_fault_is_still_in_mpmath` will say so too)."""
    for k in range(8, prec + 8):
        for m in (1, 3, 255):
            x = F(m, 2**k)
            for fn, a in (("exp", x), ("exp", -x), ("log", 1 + x), ("log", 1 - x)):
                if a == _down(a, prec):
                    _mono_case(fn, prec, a, a, tag=" (short argument)")
    for fn in ("exp", "log"):
        assert STATS[f"{fn} (short argument)@{prec}"].get("wrong_direction", 0) > 0
    DONE.add(("test_exp_log_short_arguments", prec))


def test_sin_cos(prec):
    """sin and cos on seeded boxes: 120 with |x| < 2**7 (points, one-ulp and narrow boxes, and
    wide ones that contain maxima and minima), 50 points up to 2**81, short arguments
    m / 2**k as in `test_exp_log_short_arguments`, corner arguments (0, 2**-5000, 2**200, the
    boxes [-1, 1], [1, 2], [0, 7], [-7, 100]), and the floats just below and above k * pi/2 for
    k = 1..24, where one of the two functions is as small as 2**-prec.
    The reference (see `_trig_range`) is rigorous and narrower than 2**-300 relative, so the
    containment assertion detects a wrong-direction endpoint of any size above that. No
    allowance is made here: both endpoints must be on the right side."""
    rng = random.Random(1414 + prec)
    for _ in range(120):
        a, b = _interval(rng, prec, emax=6)
        for fn in ("sin", "cos"):
            _trig_case(fn, prec, a, b)
    for _ in range(50):
        a = _dyadic(rng, prec, emax=80)
        for fn in ("sin", "cos"):
            _trig_case(fn, prec, a, a, tag=" (large)")
    for k in range(1, prec + 8, 3):
        for m in (1, 3, 255):
            for fn in ("sin", "cos"):
                _trig_case(fn, prec, F(m, 2**k), F(m, 2**k), tag=" (short argument)")
    one = F(1)
    for a, b in ((F(0), F(0)), (F(2) ** -5000, F(2) ** -5000), (-F(2) ** -5000, F(2) ** -5000),
                 (F(2) ** 200, F(2) ** 200), (-one, one), (one, F(2)), (F(0), F(7)), (F(-7), F(100))):
        for fn in ("sin", "cos"):
            _trig_case(fn, prec, a, b, tag=" (corner)")
    p_lo, p_hi = _pi_ref()
    for k in range(1, 25):
        below, above = _down(k * p_lo / 2, prec), _up(k * p_hi / 2, prec)
        for fn in ("sin", "cos"):
            for a, b in ((below, below), (above, above), (below, above), (-above, -above)):
                _trig_case(fn, prec, a, b, tag=" (near k pi/2)")


# A seeded search, run once outside the suite with this file's references (exact arithmetic
# only): for each function, N arguments x = m / 2**63 with m a random 64-bit integer (x in
# [1, 2)) at 64 bits; every argument was checked, and those whose value lies nearest to a 64-bit
# float were kept (the hard case for directed rounding: a tiny error puts the endpoint on the
# wrong side). SEARCHED gives N per function, NEAR_FLOAT_CASES the kept mantissas m, and
# WRONG_DIRECTION_FOUND the mantissas for which the search found the upper endpoint below the
# true value (all of them, per function).
SEARCH_SEED = 20261129
SEARCHED = {"exp": 100000, "log": 100000, "sin": 100000, "cos": 100000}
NEAR_FLOAT_CASES: dict[str, list[int]] = {
    "exp": [16304866735898895548, 15048755649370827185, 10113473097719678185, 10135636954465599370, 9543376786311012499, 10044226949017688781, 17432294601785085736, 11846601668984457508],
    "log": [9894266814069556773, 13116938467549546651, 18062885812807801865, 11206905696687642153, 13525916583462476645, 16128389874592938741, 10572545554745145313, 13090238340834449431],
    "sin": [14976352426473083464, 14224707061788766275, 14265377431607611440, 13567028530066069106, 9231886011860531285, 15887721641755301386, 12880327699466782650, 17362124268217543632],
    "cos": [10926215380976679098, 14048283558202383105, 10296989728558249739, 11072207871845403016, 14468968215635614195, 9562799160189814789, 11023726378080228602, 9754843794776698043],
}
WRONG_DIRECTION_FOUND: dict[str, list[int]] = {
    "exp": [10032076653226688266, 10131846892041203687, 12730271858412056123, 10759679061436817734, 11960985363304568201, 11432925893854118556, 13232357368114600548, 18015980690047969346, 11846601668984457508, 17432294601785085736, 10044226949017688781, 10113473097719678185],
    "log": [],
    "sin": [],
    "cos": [],
}


def _dist_to_float(ref: tuple[F, F], p: int) -> F:
    """Distance from the true value to the nearest p-bit float, in ulps (an upper bound)."""
    u = _ulp(ref[0], p)
    return min(ref[1] - _down(ref[0], p), _up(ref[1], p) - ref[0]) / u


def _point_ref(fn: str, x: F) -> tuple[F, F]:
    return {"exp": _exp_ref, "log": _log_ref, "sin": lambda t: _sin_ref(t, t), "cos": _cos_ref}[fn](x)


def test_near_float_hard_cases():
    """At 64 bits: the arguments kept from the seeded search (see above), whose function value is
    within 2**-13 ulp of a 64-bit float. Each is checked against the rational reference, and its
    distance to the nearest float is recomputed here exactly. Assertions as in the broad tests:
    strict for sin and cos; for exp and log the lower endpoint strictly and the upper endpoint
    up to the known shortfall, and the padded call through `ieval` strictly."""
    iv.prec = 64
    for fn, mans in NEAR_FLOAT_CASES.items():
        assert len(mans) >= 5
        worst = F(1)
        for m in mans:
            x = F(m, 2**63)
            ref = _point_ref(fn, x)
            d = _dist_to_float(ref, 64)
            assert d < F(1, 2**13), (fn, m, float(d))
            worst = min(worst, d)
            r = getattr(iv, fn)(_exact(x, x))
            _check_ref(fn + " (near a float)", 64, r, ref, ref, what=("at x =", x), known_shortfall=fn in _REF)
            if fn in _REF:
                _check_padded(fn, " (near a float)", 64, _exact(x, x), ref, ref, what=("at x =", x))
        SEARCH[fn] = {"seed": SEARCH_SEED, "searched": SEARCHED[fn], "kept": len(mans), "nearest_ulp": float(worst),
                      "wrong_direction_found": len(WRONG_DIRECTION_FOUND[fn])}
    DONE.add(("test_near_float_hard_cases", 64))


def test_near_float_search():
    """A smaller search inside the test run: 150 seeded 64-bit arguments per function in
    [1, 2); every one is checked, and the distance of the true value from the nearest float is
    recorded (the closest of 150 is about 1/150 ulp, so this run is unlikely to meet a
    wrong-direction endpoint; the large search above did). exp and log also through `ieval`
    (padded), with no allowance."""
    iv.prec = 64
    rng = random.Random(SEARCH_SEED)
    for fn in ("exp", "log", "sin", "cos"):
        worst = F(1)
        for _ in range(150):
            x = F(rng.getrandbits(64) | (1 << 63), 2**63)        # in [1, 2)
            ref = _point_ref(fn, x)
            worst = min(worst, _dist_to_float(ref, 64))
            r = getattr(iv, fn)(_exact(x, x))
            _check_ref(fn + " (searched)", 64, r, ref, ref, what=("at x =", x), known_shortfall=fn in _REF)
            if fn in _REF:
                _check_padded(fn, " (searched)", 64, _exact(x, x), ref, ref, what=("at x =", x))
        assert worst < F(1, 20)
        SEARCH[fn + " (in-test)"] = {"searched": 150, "nearest_ulp": float(worst)}
    DONE.add(("test_near_float_search", 64))


def _root_shortfall(U: F, v_hi: F, r: int, p: int) -> F:
    """An upper bound, in ulps of U, on how far U lies below the r-th root of v_hi (0 if it
    does not): the smallest 2**-j, j <= 40, with (U + 2**-j ulp)**r >= v_hi, decided exactly."""
    if U ** r >= v_hi:
        return F(0)
    u = _ulp(U, p)
    for j in range(40, -8, -1):
        if (U + u / 2**j) ** r >= v_hi:
            return F(1, 2**j) if j >= 0 else F(2**-j)
    return F(2**8)


def test_rational_powers(prec):
    """x ** (p/r) on 300 seeded positive boxes in [2**-40, 2**40] with |p| <= 9, 2 <= r <= 9.
    EXACT, no series: L <= x**(p/r) is L**r <= x**p in Fractions.

    As the module computes it, through `enclosure.ieval` (kind rpow, exp and log padded): both
    endpoints, no allowance. The pad is applied twice (to the log and to the result), so the
    interval is tens of ulp wide or more; the width is recorded, not asserted.
    Unpadded, `iv.exp(_ivq(p/r) * iv.log(x))`, on the same boxes: the lower endpoint exactly; the
    upper endpoint up to the known shortfall of exp and log (KNOWN_UPPER_SHORTFALL_ULP), each
    shortfall counted. Reduced case: `test_padded_rational_power_contains_the_true_value`."""
    rng = random.Random(1729 + prec)
    for _ in range(300):
        a, b = _interval(rng, prec, emax=40)
        a, b = sorted((abs(a), abs(b)))
        q = F(rng.choice([n for n in range(-9, 10) if n]), rng.randint(2, 9))
        v_lo, v_hi = sorted((a ** q.numerator, b ** q.numerator))
        op = "x ** (p/r)" + ("" if a == b else " (box)")
        r = enclosure.ieval(E("rpow", (_X,), q=q), {"x": _exact(a, b)})
        L, U = lo(r), hi(r)
        assert root_encloses(L, U, v_lo, v_hi, q.denominator), f"padded [{a}, {b}] ** {q} at prec {prec}: [{L}, {U}]"
        _record(op + " (padded)", "exact", prec, *(((U - L) / _ulp(L, prec),) if a == b else ()))
        r = iv.exp(enclosure._ivq(q) * iv.log(_exact(a, b)))
        L, U = lo(r), hi(r)
        what = f"[{a}, {b}] ** {q} at prec {prec}: [{L}, {U}]"
        assert L > 0 and L ** q.denominator <= v_lo, what
        miss = _root_shortfall(U, v_hi, q.denominator, prec)
        if miss:
            assert miss < KNOWN_UPPER_SHORTFALL_ULP, what
            _record_shortfall(op, prec, miss)
        else:
            assert root_encloses(L, U, v_lo, v_hi, q.denominator)
            # for a point argument: the width in ulps (an upper bound on both excesses together)
            _record(op, "exact", prec, *(((U - L) / _ulp(L, prec),) if a == b else ()))


def test_ieval_dispatch_matches_direct_calls():
    """`enclosure.ieval` calls exactly the mpmath operations tested above: for each expression
    kind the result is identical (same endpoints) to the direct call. For exp, log and the
    rational power it is the direct call times `enclosure._pad()`; sin and cos are not padded."""
    rng = random.Random(8)
    v, w = E("var", name="x"), E("var", name="y")
    for _ in range(100):
        a, b = sorted(abs(t) for t in _interval(rng, 64, emax=6))
        c, d = _interval(rng, 64, emax=6)
        x, y = _exact(a, b), _exact(c, d)
        env = {"x": x, "y": y}
        same = lambda e, r: enclosure.ieval(e, env)._mpi_ == r._mpi_
        assert same(E("add", (v, w)), x + y) and same(E("sub", (v, w)), x - y)
        assert same(E("mul", (v, w)), x * y) and same(E("neg", (v,)), -x)
        assert same(E("div", (w, v)), y / x) and same(E("sqrt", (v,)), iv.sqrt(x))
        pad = enclosure._pad()
        for fn in ("sin", "cos"):
            assert same(E("app", (v,), fn), getattr(iv, fn)(x))
        for fn in ("exp", "log"):
            assert same(E("app", (v,), fn), getattr(iv, fn)(x) * pad)
        q = F(rng.randint(-9, 9) or 1, rng.randint(2, 9))
        assert same(E("rpow", (v,), q=q), iv.exp(enclosure._ivq(q) * (iv.log(x) * pad)) * pad)
        assert same(E("lit", q=F(7, 3)), iv.mpf(7) / iv.mpf(3)) and same(E("pi"), +iv.pi)
    with pytest.raises(enclosure.Unsafe):
        enclosure.ieval(E("div", (v, w)), {"x": iv.mpf(1), "y": iv.mpf([0, 1])})
    with pytest.raises(enclosure.Unsafe):
        enclosure.ieval(E("sqrt", (v,)), {"x": iv.mpf([0, 1])})


def test_mercury_replay_first_steps_meet_no_wrong_direction_endpoint(monkeypatch):
    """Does the committed refutation (power-law gravity against Mercury, the README example) meet
    the exp/log fault? Here: the first 5 of its 200 steps. Every `iv.exp`, `iv.log` and
    `iv.sqrt` call the checker (`enclosure.replay`) makes is recorded and each result is tested
    with NO allowance: sqrt exactly, exp and log against the rational references, both endpoints.
    (All 200 steps were checked the same way once, outside the suite: 5400 exp and 5400 log
    calls, no endpoint on the wrong side. That is a statement about this certificate, not about
    the next one.)"""
    from pathlib import Path

    from physverify.theory import load_evidence, load_theory

    root = Path(__file__).resolve().parent.parent
    th = load_theory(root / "theories" / "power-law-2.1.json")
    ev = load_evidence(root / "data" / "trajectory-mercury-10d.json")
    sys_, P, X0, _obs, t_obs = enclosure._setup(th, ev)
    h = t_obs / 200
    boxes = enclosure._search(sys_, X0, P, h, 5, th.regime)
    assert boxes is not None and len(boxes) == 5
    calls = []
    for fn in ("exp", "log", "sqrt"):
        orig = getattr(iv, fn)
        monkeypatch.setattr(iv, fn, (lambda fn, orig: lambda x: calls.append((fn, x, orig(x))) or calls[-1][2])(fn, orig))
    enclosure.replay(sys_, X0, P, h, boxes, th.regime)
    monkeypatch.undo()
    count = {"exp": 0, "log": 0, "sqrt": 0}
    refs: dict = {}
    for fn, x, r in calls:
        count[fn] += 1
        a, b, L, U = lo(x), hi(x), lo(r), hi(r)
        if fn == "sqrt":
            assert sqrt_encloses(L, U, a, b)
            continue
        ra = refs.setdefault((fn, a), _REF[fn](a))
        rb = refs.setdefault((fn, b), _REF[fn](b))
        assert ref_encloses(L, U, ra, rb), (fn, a, b)
        _record(fn + " (Mercury replay, 5 steps)", "enclosure", 64, *_excess(L, U, ra[0], rb[1], 64))
    assert count["exp"] >= 100 and count["log"] >= 100 and count["sqrt"] >= 300, count


# ------------------------------------------------------------------ 5: the module's helpers

def _rational(rng: random.Random) -> F:
    bits = rng.choice((3, 20, 64, 65, 130, 400))
    q = F(rng.getrandbits(bits) + 1, rng.getrandbits(rng.choice((1, 20, 64, 65, 130, 400))) + 1)
    return -q if rng.random() < 0.5 else q


def test_ivq_and_box(prec):
    """`_ivq(q)` contains the rational q, and `_box(lo, hi)` is an outer bound of [lo, hi], for
    500 seeded rationals with numerators and denominators of 3 to 400 bits (above `prec` bits
    the integer is itself rounded on conversion, then the quotient: two more places where the
    direction matters), plus decimals as the data files give them. `_box` keeps the endpoints
    of `_ivq` unchanged."""
    rng = random.Random(606 + prec)
    qs = [_rational(rng) for _ in range(500)]
    qs += [F(s) for s in ("0", "1", "-1", "0.1", "9.805", "864000", "1e-300", "1.32712440041279419e20",
                          "-5.89517e10", "1/3", "-2/3")]
    qs += [F(2**prec + 1), F(2**(2 * prec) - 1), F(1, 2**prec + 1), F(2**prec - 1, 2**prec + 1)]
    for q in qs:
        x = enclosure._ivq(q)
        big = max(abs(q.numerator).bit_length(), q.denominator.bit_length()) > prec
        _check("_ivq" + (" (ints > prec bits)" if big else ""), prec, x, q, q)
    for q1, q2 in zip(qs[::2], qs[1::2]):
        a, b = min(q1, q2), max(q1, q2)
        x = enclosure._box(a, b)
        _check("_box", prec, x, a, b)
        assert lo(x) == lo(enclosure._ivq(a)) and hi(x) == hi(enclosure._ivq(b))
    for n in (2**prec + 1, -(2**prec + 1), 2**(prec + 1) - 1, 10**40 + 1, 2**5000 + 1, -(2**5000) - 1):
        _check("iv.mpf(int > prec bits)", prec, iv.mpf(n), F(n), F(n))


def test_hull_subset_and_comparisons(prec):
    """`_hull`, `_subset` and the comparisons the module writes (`x.a <= 0`, `0 in y`,
    `X.b < o.a`, `o.b < X.a`) agree with the same comparison on exact Fractions, on 800 seeded
    pairs that include equal endpoints and endpoints one ulp apart, and tiny and huge
    exponents. No rounding may occur: the hull's endpoints are the exact min and max."""
    rng = random.Random(909 + prec)
    for i in range(800):
        a, b = _interval(rng, prec, emax=1500 if i % 5 == 0 else 8)
        mode = rng.randrange(4)
        if mode == 0:
            c, d = a, b
        elif mode == 1:
            c, d = a, _up(b + _ulp(b, prec) / 4, prec)
        elif mode == 2:
            c, d = _down(a - _ulp(a, prec) / 4, prec), b
        else:
            c, d = _interval(rng, prec, emax=8)
        x, y = _exact(a, b), _exact(c, d)
        h = enclosure._hull(x, y)
        assert (lo(h), hi(h)) == (min(a, c), max(b, d))
        assert enclosure._subset(x, y) is (c <= a and b <= d)
        assert enclosure._subset(y, x) is (a <= c and d <= b)
        assert enclosure._subset(x, h) and enclosure._subset(y, h)
        assert (x.a <= 0) is (a <= 0) and (0 in x) is (a <= 0 <= b)
        assert (x.b < y.a) is (b < c) and (y.b < x.a) is (d < a)
    z = _exact(F(0), F(2) ** -9000)
    assert 0 in z and (z.a <= 0) is True and 0 not in _exact(F(2) ** -9000, F(1))


def test_endpoints_strings_are_exact(prec):
    """`_endpoints` prints each endpoint as an exact rational "p/q" (not a rounded decimal), so
    the printed box equals the interval; an outer bound with nothing lost. Parsed back and
    passed through `_box`, as `replay` does with a certificate, it gives the same interval.
    The claim is about `_endpoints` only: the human-readable `{float(...):.6g}` text in the
    checker's message is rounded to nearest and is not an outer bound (it decides nothing)."""
    rng = random.Random(1001 + prec)
    for i in range(500):
        a, b = _interval(rng, prec, emax=1500 if i % 4 == 0 else 60)
        x = _exact(a, b)
        s_lo, s_hi = enclosure._endpoints(x)
        assert (F(s_lo), F(s_hi)) == (a, b)
        back = enclosure._box(F(s_lo), F(s_hi))
        assert back._mpi_ == x._mpi_


def test_message_floats_are_not_outer_bounds():
    """Two cases for the remark above. The checker's message prints `{float(X.a):.6g}`:
    `float()` of an mpmath endpoint truncates toward zero (so a negative lower endpoint moves
    inward), and `.6g` then rounds to nearest. For X = [1 - 2**-60, 2] the text reads 1, above
    the lower endpoint; for X = [-1 - 2**-60, 2] the float is already -1.0, above it too.
    The printed digits are a display; the verdict compares the exact endpoints (`X.b < o.a`),
    which `test_hull_subset_and_comparisons` covers."""
    iv.prec = 64
    x = _exact(1 - F(2) ** -60, F(2))
    assert F(float(x.a)) <= lo(x) < F(f"{float(x.a):.6g}") == 1
    y = _exact(-1 - F(2) ** -60, F(2))
    assert F(float(y.a)) == -1 > lo(y)


def test_inflation_line_mixed_arithmetic(prec):
    """The planner's inflation line mixes intervals with `mp` floats:
    `B + (B - B.mid) * mpf("0.05") + iv.mpf([-1, 1]) * (abs(B.mid) * mpf("1e-15") + mpf("1e-300"))`.
    Checked: `iv * mpf` and `iv + mpf` contain the exact product and sum with the exact value of
    the mpf (a 53-bit float; also a 200-bit one, which must be rounded outward when it enters a
    64-bit interval), and the whole line contains the exact rational result and contains B.
    (The planner is untrusted: the checker replays its boxes with `_box` and `ieval` only. The
    line is tested because the printed assumption does not single out the checker.)"""
    rng = random.Random(505 + prec)
    c05, c15, c300 = mpf("0.05"), mpf("1e-15"), mpf("1e-300")
    f05, f15, f300 = (_frac(c._mpf_) for c in (c05, c15, c300))
    assert f05 != F(1, 20) and abs(f05 - F(1, 20)) < F(1, 2**56)       # the literal itself is rounded
    with mpmath.workprec(200):
        long = mpf(1) / 3
    flong = _frac(long._mpf_)
    assert flong.numerator.bit_length() > 150
    for _ in range(300):
        a, b = _interval(rng, prec, emax=30)
        x = _exact(a, b)
        for c, fc, tag in ((c05, f05, ""), (c15, f15, ""), (long, flong, " (200-bit mpf)")):
            _check("iv * mpf" + tag, prec, x * c, a * fc, b * fc)
            _check("iv + mpf" + tag, prec, x + c, a + fc, b + fc)
        B = x
        mid = B.mid
        m = lo(mid)
        new = B + (B - mid) * c05 + iv.mpf([-1, 1]) * (abs(mid) * c15 + c300)
        eps = abs(m) * f15 + f300
        ex_lo = a + min((a - m) * f05, (b - m) * f05) - eps
        ex_hi = b + max((a - m) * f05, (b - m) * f05) + eps
        # exact set of the expression read as interval arithmetic: B + (B - m) * c is evaluated
        # with the two occurrences of B independent, which is what both sides do here
        _check("inflation line", prec, new, ex_lo, ex_hi)
        assert lo(new) < a and b < hi(new), "inflation did not widen the box"


# ------------------------------------------------------------------ 7: the tests can fail

def test_control_inward_rounded_fakes_are_rejected(prec):
    """Each containment helper rejects an interval that is one ulp too narrow on either side.

    The fakes are built here from the exact value with our own rounding (`_down`, `_up`): the
    tight outward interval is accepted, the same interval with the lower endpoint moved up one
    ulp, or the upper moved down one ulp, is rejected. Values: 1/3, sqrt 2, 2**(1/3), exp(1),
    log 3, sin 1, cos 1, pi, and for the range helpers a box."""
    p = prec
    third = F(1, 3)
    cases = []
    L, U = _down(third, p), _up(third, p)
    cases.append(("encloses", lambda l, u: encloses(l, u, third, third), L, U))
    s2 = _iroot(2 << (2 * (p - 1)), 2)             # floor(sqrt 2 * 2**(p-1)): a p-bit integer
    L, U = F(s2, 1 << (p - 1)), F(s2 + 1, 1 << (p - 1))
    cases.append(("sqrt_encloses", lambda l, u: sqrt_encloses(l, u, F(2), F(2)), L, U))
    c3 = _iroot(2 << (3 * (p - 1)), 3)             # floor(2**(1/3) * 2**(p-1)): a p-bit integer
    L, U = F(c3, 1 << (p - 1)), F(c3 + 1, 1 << (p - 1))
    cases.append(("root_encloses", lambda l, u: root_encloses(l, u, F(2), F(2), 3), L, U))
    refs = [("exp 1", _exp_ref(F(1))), ("log 3", _log_ref(F(3))), ("sin 1", _sin_ref(F(1), F(1))),
            ("cos 1", _cos_ref(F(1))), ("pi", _pi_ref())]
    ranges = [(name, r, r) for name, r in refs]
    ranges.append(("sin [1, 2]", *_trig_range("sin", F(1), F(2))))
    ranges.append(("exp [-1, 1]", _exp_ref(F(-1)), _exp_ref(F(1))))
    for name, inf, sup in ranges:
        L, U = _down(inf[0], p), _up(sup[1], p)
        ok = (lambda i_, s_: lambda l, u: ref_encloses(l, u, i_, s_))(inf, sup)
        cases.append((f"ref_encloses {name}", ok, L, U))
    for name, ok, L, U in cases:
        assert L < U
        assert ok(L, U), f"{name}: the tight interval was rejected"
        assert not ok(L + _ulp(L, p), U), f"{name}: lower endpoint one ulp too high was accepted"
        assert not ok(L, U - _ulp(U, p)), f"{name}: upper endpoint one ulp too low was accepted"
        assert not ok(U, U) and not ok(L, L)
    # the same through the path the tests use (`_check` on an interval object)
    bad = _exact(_up(third, p), _up(third, p) + _ulp(third, p))
    with pytest.raises(AssertionError):
        _check("control", p, bad, third, third)
    with pytest.raises(AssertionError):
        _check_ref("control", p, bad, (third, third), (third, third))
    assert f"control@{p}" not in STATS
    with pytest.raises(_Undecided):               # an endpoint inside the reference is never a pass
        ref_encloses(F(1), F(3), (F(0), F(2)), (F(0), F(2)))


# ------------------------------------------------------------------ the violations found, and the pad
#
# mpmath 1.4.1, pure-Python backend. `mpi_exp` and `mpi_log` take the lower endpoint from
# `mpf_exp` / `mpf_ln` rounded down and the upper endpoint rounded up, but those functions
# compute a truncated fixed-point value with 14 to 20 guard bits and round THAT in the asked
# direction, without an error bound. When a float lies between the computed and the true
# value (or equals the computed value), the "rounded up" result is that float, which is
# below the true value.
#
# `enclosure.ieval` therefore multiplies every exp and log result by `enclosure._pad()`. The first
# test below asserts the raw fault itself (plainly: if another mpmath changes it, this fails and
# the pad and the printed assumption are to be looked at again). The `test_padded_*` tests state,
# for each reduced case, the property the raw call fails, and check it through `ieval` with no
# allowance.

def _app(fn: str, x):
    return enclosure.ieval(E("app", (_X,), fn), {"x": x})


def test_raw_exp_and_log_fault_is_still_in_mpmath():
    """The fault the pad is there for, as mpmath 1.4.1 has it at 64 bits. Needs no reference:
    exp(x) > 1 + x for x != 0, and iv.exp(2**-63) is the point 1 + 2**-63; log(1 + t) > t - t*t/2
    for t > 0, and the upper endpoint of iv.log(1 + 2**-63) is exactly 2**-63 - 2**-127. And at an
    ordinary full-mantissa argument (the first one the seeded search found): the upper endpoint
    of iv.exp is below the rational reference."""
    assert mpmath.__version__ == "1.4.1", "the printed assumption names mpmath 1.4.1; re-run the tests and re-read it"
    iv.prec = 64
    x = F(1, 2**63)
    r = iv.exp(_exact(x, x))
    assert lo(r) <= 1 + x and hi(r) == 1 + x                 # the upper endpoint is below exp(x)
    r = iv.log(_exact(1 + x, 1 + x))
    assert lo(r) <= x - x * x / 2 and hi(r) == x - x * x / 2    # the upper endpoint is below log(1 + x)
    x = F(WRONG_DIRECTION_FOUND["exp"][0], 2**63)
    r = iv.exp(_exact(x, x))
    assert lo(r) <= _exp_ref(x)[0] and hi(r) < _exp_ref(x)[0]


def test_pad_is_exact_and_moves_both_endpoints_outward(prec):
    """`enclosure._pad()` is exactly [1 - 2**(4 - prec), 1 + 2**(4 - prec)] at the working precision
    (also when the precision changes after a first call). A product with it contains the exact
    product range and moves BOTH endpoints outward by 8 to 18 ulp, for positive, negative and
    mixed-sign boxes, 300 seeded; an endpoint that is exactly 0 stays 0."""
    e = F(2) ** (4 - prec)
    P = enclosure._pad()
    assert (lo(P), hi(P)) == (1 - e, 1 + e)
    rng = random.Random(77 + prec)
    for _ in range(300):
        a, b = _interval(rng, prec, emax=40)
        y = _exact(a, b) * P
        _check("x * pad", prec, y, a - e * abs(a), b + e * abs(b))
        assert 8 * _ulp(a, prec) <= a - lo(y) <= 18 * _ulp(a, prec), (a, b)
        assert 8 * _ulp(b, prec) <= hi(y) - b <= 18 * _ulp(b, prec), (a, b)
    z = _exact(F(0), F(0)) * P
    assert (lo(z), hi(z)) == (0, 0)
    z = _exact(F(0), F(1)) * P
    assert lo(z) == 0 and hi(z) == 1 + e


def test_padded_log_of_arguments_below_one_and_the_two_exact_values(prec):
    """A relative pad on a negative result: for 100 seeded boxes inside (0, 1) the raw log is
    negative at both ends, and the padded one (through `ieval`) is strictly wider at BOTH ends,
    still negative, and contains the reference. For a box around 1 (log from negative to
    positive) both ends move outward too. The two exact values: log(1) is the point 0 before and
    after padding (the pad is relative, 0 stays 0, and 0 is the true value); exp(0) is the point
    1 before and [1 - 2**(4 - prec), 1 + 2**(4 - prec)] after, which contains 1."""
    rng = random.Random(99 + prec)
    for _ in range(100):
        a, b = sorted(abs(v) for v in _interval(rng, prec, emax=30))
        k = _flog2(b) + 1
        a, b = a / F(2) ** max(k, 1), b / F(2) ** max(k, 1)          # now 0 < a <= b < 1
        assert 0 < a <= b < 1
        x = _exact(a, b)
        raw, pad = iv.log(x), _app("log", x)
        assert lo(pad) < lo(raw) < 0 and hi(raw) < hi(pad) < 0, (a, b)
        assert ref_encloses(lo(pad), hi(pad), _log_ref(a), _log_ref(b))
    x = _exact(F(1, 2), F(4))
    raw, pad = iv.log(x), _app("log", x)
    assert lo(pad) < lo(raw) < 0 < hi(raw) < hi(pad)
    one = _app("log", _exact(F(1), F(1)))
    assert (lo(one), hi(one)) == (0, 0)
    e = F(2) ** (4 - prec)
    zero = _app("exp", _exact(F(0), F(0)))
    assert (lo(zero), hi(zero)) == (1 - e, 1 + e)


def test_padded_exp_contains_the_true_value():
    """Was an expected failure of the raw call. 1 + x < exp(x) < 1 + x + x*x for 0 < x < 1, so
    the interval for exp(2**-63) must reach from 1 + x or below to 1 + x + x*x or above."""
    iv.prec = 64
    x = F(1, 2**63)
    r = _app("exp", _exact(x, x))
    assert lo(r) <= 1 + x and hi(r) >= 1 + x + x * x


def test_padded_log_contains_the_true_value():
    """Was an expected failure of the raw call. t - t*t/2 < log(1 + t) < t for t > 0."""
    iv.prec = 64
    t = F(1, 2**63)
    r = _app("log", _exact(1 + t, 1 + t))
    assert lo(r) <= t - t * t / 2 and hi(r) >= t


def test_padded_rational_power_contains_the_true_value():
    """Was an expected failure. The module's own path (`ieval`, kind rpow, as `parse("x^(-1/2)")`
    gives it), decided exactly: for the box [a, 1] with a = 1 - 2**-62 the lower endpoint L must
    satisfy L**2 <= 1 and the upper endpoint U must satisfy U**2 >= 1 / a. (Unpadded, U was
    1 + 2**-63, and U*U < 1 / a.)"""
    iv.prec = 64
    a = 1 - F(1, 2**62)
    x = _exact(a, F(1))
    raw = iv.exp(enclosure._ivq(F(-1, 2)) * iv.log(x))
    assert hi(raw) == 1 + F(1, 2**63) and hi(raw) ** 2 < 1 / a          # the raw fault, still there
    r = enclosure.ieval(parse("x^(-1/2)"), {"x": x})
    assert 0 < lo(r) and lo(r) ** 2 <= 1 and hi(r) ** 2 >= 1 / a


def test_padded_exp_at_the_arguments_the_search_found_wrong():
    """Was an expected failure of the raw call. Not only short arguments: full 64-bit mantissas
    too. The seeded search (seed 20261129, arguments x = m / 2**63 in [1, 2), 64 bits) found the
    upper endpoint of iv.exp below the true value at 12 of the 100000 arguments it tried, and at
    0 of 100000 for each of log, sin and cos (so the known cases of log are the short
    arguments). Here: through `ieval`, the padded interval strictly contains the rational
    reference at all 12."""
    assert (SEARCH_SEED, SEARCHED, {fn: len(m) for fn, m in WRONG_DIRECTION_FOUND.items()}) == \
        (20261129, dict.fromkeys(("exp", "log", "sin", "cos"), 100000), {"exp": 12, "log": 0, "sin": 0, "cos": 0})
    iv.prec = 64
    for m in WRONG_DIRECTION_FOUND["exp"]:
        x = F(m, 2**63)
        ref = _exp_ref(x)
        _check_padded("exp", " (found by search)", 64, _exact(x, x), ref, ref, what=("at x =", x))
    DONE.add(("test_padded_exp_at_the_arguments_the_search_found_wrong", 64))


def test_known_wrong_direction_list_is_as_recorded():
    """Every argument the search recorded as a wrong-direction case is one here too for the raw
    call (certainly below the reference at the upper endpoint, lower endpoint sound, shortfall
    below the stated bound), and log, sin and cos have none recorded. Keeps the list honest."""
    iv.prec = 64
    for fn, mans in WRONG_DIRECTION_FOUND.items():
        for m in mans:
            x = F(m, 2**63)
            ref = _point_ref(fn, x)
            r = getattr(iv, fn)(_exact(x, x))
            assert lo(r) <= ref[0] and hi(r) < ref[0]
            miss = (ref[1] - hi(r)) / _ulp(ref[1], 64)
            assert miss < KNOWN_UPPER_SHORTFALL_ULP
            _record_shortfall(fn + " (found by search)", 64, miss)
    assert len(WRONG_DIRECTION_FOUND["exp"]) >= 5
    assert not WRONG_DIRECTION_FOUND["log"] and not WRONG_DIRECTION_FOUND["sin"] and not WRONG_DIRECTION_FOUND["cos"]


# ------------------------------------------------------------------ the printed assumption

_COUNTED = ({(name, p) for name in ("test_exp_log", "test_exp_log_short_arguments") for p in PRECS}
            | {(name, 64) for name in ("test_near_float_hard_cases", "test_near_float_search",
                                       "test_padded_exp_at_the_arguments_the_search_found_wrong")})


def test_assumption_line_says_what_is_assumed():
    """The line printed with every verdict of the tool: it names the version, the operations taken
    to enclose, exp and log as padded and not enclosing, and claims no proof."""
    s = enclosure.ASSUMED
    assert s.startswith("mpmath 1.4.1 interval arithmetic: + - * / integer powers sqrt sin cos pi enclose the true result;")
    assert "exp and log do not always" in s and "padded" in s and s.endswith("not proven)")
    assert not any(w in s.lower() for w in ("proved", "rigorous", "correctly"))


def test_assumption_line_counts_what_the_tests_check():
    """The number in the printed line is the number of exp and log evaluations this file checks
    through `enclosure.ieval` against the rational references with no allowance: one per function,
    argument (a point or a box) and precision, counted by `_check_padded` as the tests above run.
    Not counted: the rational powers, the reduced cases that need no reference, and the raw
    exp/log calls of the Mercury replay. Needs the whole file to have run (skipped otherwise)."""
    if DONE != _COUNTED:
        pytest.skip("counts the cases of the whole file; run the file without deselecting tests")
    n = sum(PADDED.values())
    assert n == enclosure.IV_TESTED, PADDED
    assert f"tested at the last bit on {n} arguments in tests/test_iv_rounding.py" in enclosure.ASSUMED
