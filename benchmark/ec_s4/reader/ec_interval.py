"""Exact rational interval arithmetic for the witness search (prereg EC s4, N5), reader side.

Intervals have Fraction endpoints. To keep numbers small, an endpoint whose denominator exceeds 2^GRID is rounded
outward to the grid 2^-GRID (lo down, hi up), so every interval still encloses the exact value.

ln of a positive rational x (`ln_point`): x = 2^k m with m in [2/3, 4/3]; ln x = k ln 2 + 2 atanh(t), t = (m - 1) /
(m + 1), |t| <= 1/5; ln 2 = 2 atanh(1/3). atanh(t) = sum_{j>=0} t^(2j+1)/(2j+1); after J terms the tail is bounded
by |t|^(2J+1) / ((2J+1)(1 - t^2)) (geometric series bound on sum_{j>=J} |t|^(2j+1)/(2j+1); proven, elementary).
Terms are summed until that bound is below 2^-(TAIL), each power and term rounded outward on the 2^-GRID grid. The
result is asserted to have width <= 2^-200 (N5), else an AssertionError (never silently wider).
"""
from __future__ import annotations

from fractions import Fraction
from math import floor, ceil, isqrt

from ec_poly import tick

GRID = 320
TAIL = 240
_S = 1 << GRID
WIDTH_MAX = Fraction(1, 1 << 200)


def rdown(x: Fraction) -> Fraction:
    if x.denominator <= _S:
        return x
    return Fraction(floor(x * _S), _S)


def rup(x: Fraction) -> Fraction:
    if x.denominator <= _S:
        return x
    return Fraction(ceil(x * _S), _S)


class Iv:
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi=None):
        lo = Fraction(lo)
        hi = lo if hi is None else Fraction(hi)
        assert lo <= hi
        self.lo, self.hi = rdown(lo), rup(hi)

    def is_point(self):
        return self.lo == self.hi

    def contains_zero(self):
        return self.lo <= 0 <= self.hi

    def width(self):
        return self.hi - self.lo

    def __add__(self, o):
        return Iv(self.lo + o.lo, self.hi + o.hi)

    def __sub__(self, o):
        return Iv(self.lo - o.hi, self.hi - o.lo)

    def __neg__(self):
        return Iv(-self.hi, -self.lo)

    def __mul__(self, o):
        p = (self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi)
        return Iv(min(p), max(p))

    def inv(self):
        if self.contains_zero():
            return None
        return Iv(1 / self.hi, 1 / self.lo)

    def __repr__(self):
        return f"[{float(self.lo)}, {float(self.hi)}]"


def div(a: Iv, b: Iv):
    bi = b.inv()
    return None if bi is None else a * bi


def ipow(a: Iv, k: int):
    if k < 0:
        a = a.inv()
        if a is None:
            return None
        k = -k
    r = Iv(1)
    for _ in range(k):
        r = r * a
    if k % 2 == 0 and k and a.contains_zero():
        return Iv(0, r.hi)
    return r


def _atanh(t: Fraction):
    """Enclosure (lo, hi) of atanh(t) for a rational |t| <= 1/3."""
    assert abs(t) <= Fraction(1, 3)
    if t == 0:
        return Fraction(0), Fraction(0)
    t2 = t * t
    t2l, t2h = rdown(t2), rup(t2)
    pl, ph = rdown(t), rup(t)            # t^(2j+1), j = 0
    sl, sh = Fraction(0), Fraction(0)
    j = 0
    bound_tail = Fraction(1, 1 << TAIL)
    while True:
        tick()
        d = 2 * j + 1
        sl += rdown(pl / d)
        sh += rup(ph / d)
        sl, sh = rdown(sl), rup(sh)
        # next power
        if pl >= 0:
            pl, ph = rdown(pl * t2l), rup(ph * t2h)
        else:
            pl, ph = rdown(pl * t2h), rup(ph * t2l)
        j += 1
        mag = max(abs(pl), abs(ph))
        tail = rup(mag / (2 * j + 1) / (1 - t2h))
        if tail <= bound_tail:
            return rdown(sl - tail), rup(sh + tail)


_LN2 = None


def ln2():
    global _LN2
    if _LN2 is None:
        lo, hi = _atanh(Fraction(1, 3))
        _LN2 = (2 * lo, 2 * hi)
    return _LN2


def ln_point(x: Fraction):
    """Enclosure (lo, hi) of ln x, x a positive rational, width <= 2^-200."""
    x = Fraction(x)
    assert x > 0
    if x == 1:
        return Fraction(0), Fraction(0)
    k = x.numerator.bit_length() - x.denominator.bit_length()
    m = x / Fraction(2) ** k
    while m > Fraction(4, 3):
        m /= 2
        k += 1
    while m < Fraction(2, 3):
        m *= 2
        k -= 1
    t = (m - 1) / (m + 1)
    al, ah = _atanh(t)
    l2l, l2h = ln2()
    if k >= 0:
        lo, hi = k * l2l + 2 * al, k * l2h + 2 * ah
    else:
        lo, hi = k * l2h + 2 * al, k * l2l + 2 * ah
    lo, hi = rdown(lo), rup(hi)
    assert hi - lo <= WIDTH_MAX, "ln enclosure wider than 2^-200"
    return lo, hi


def iln(a: Iv):
    if a.lo <= 0:
        return None
    lo, _ = ln_point(a.lo)
    _, hi = ln_point(a.hi)
    return Iv(lo, hi)


def _sqrt_lo(x: Fraction):
    n = isqrt(floor(x * _S * _S))
    return Fraction(n, _S)


def isqrt_iv(a: Iv):
    if a.lo < 0:
        return None
    lo = _sqrt_lo(a.lo)
    hi = _sqrt_lo(a.hi) + Fraction(1, _S)
    return Iv(lo, hi)


def ln_mean(x: Iv, y: Iv, inverse=False):
    """N5: by N4's formula when x != y; the extension value when x = y (both exact and equal)."""
    if x.is_point() and y.is_point() and x.lo == y.lo:
        return x if not inverse else x.inv()
    lx, ly = iln(x), iln(y)
    if lx is None or ly is None:
        return None
    num, den = x - y, lx - ly
    return div(num, den) if not inverse else div(den, num)


def eval_trace(nodes, point: dict, want):
    """Interval values of trace nodes `want` (ids) at `point` (atom -> Fraction). None where an operation fails
    (division by an interval containing 0, ln of a non-positive interval, an opaque node)."""
    memo = {}

    def val(i):
        if i in memo:
            return memo[i]
        n = nodes[i]
        op = n[0]
        tick()
        if op == "atom":
            r = Iv(point[n[1]]) if n[1] in point else None
        elif op == "const":
            r = Iv(Fraction(n[1]))
        elif op in ("add", "sub", "mul", "div"):
            a, b = val(n[1]), val(n[2])
            if a is None or b is None:
                r = None
            elif op == "add":
                r = a + b
            elif op == "sub":
                r = a - b
            elif op == "mul":
                r = a * b
            else:
                r = div(a, b)
        elif op == "neg":
            a = val(n[1])
            r = None if a is None else -a
        elif op == "pow":
            a = val(n[1])
            r = None if a is None else ipow(a, n[2])
        elif op == "ln":
            a = val(n[1])
            r = None if a is None else iln(a)
        elif op == "sqrt":
            a = val(n[1])
            r = None if a is None else isqrt_iv(a)
        elif op in ("ln_mean", "inv_ln_mean"):
            a, b = val(n[1]), val(n[2])
            r = None if a is None or b is None else ln_mean(a, b, op == "inv_ln_mean")
        else:
            r = None
        memo[i] = r
        return r

    # iterative warm-up in id order avoids deep recursion (ids are topologically ordered)
    top = max(want) if want else -1
    for i in range(top + 1):
        val(i)
    return [memo.get(i) for i in want]
