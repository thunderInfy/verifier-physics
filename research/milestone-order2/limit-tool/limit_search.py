"""From a limiter in the input format to its exact step limit, or a refusal. Exact arithmetic only, no Lean here.

On a piece phi = n/d with d > 0 let A = n(1 + 2r) - 2 r^2 d and D = 8 r d n (1 + r)(1 + 2r). With p = phi/r and
q = r/(1 + 2r), p > 2q means A > 0, and then the loss (p - 2q)^2/(8p(1 - q)) is A^2/D. The limit is
C* = 1 - L, L the supremum of the loss over all r with A > 0, or 0 if there are none.
"""
import json
from dataclasses import dataclass, field
from fractions import Fraction as Fr

from limit_poly import (Root, add, deriv, ev, exact_quo, factor, mul, poly_gcd, primitive, rational, roots, scale,
                        simplest_between, sub, trim, value_at)


class Refused(Exception):
    """The input is not a limiter this tool handles. `kind` is one of the words listed in the README."""

    def __init__(self, kind, why):
        super().__init__(f"{kind}: {why}")
        self.kind, self.why = kind, why


@dataclass
class Piece:
    a: Fr
    b: Fr | None  # None is infinity
    a_closed: bool
    b_closed: bool
    num: list  # as given
    den: list
    n: list = field(default_factory=list)  # integers, coprime to d
    d: list = field(default_factory=list)  # integers, positive on [a, b]
    top: list = field(default_factory=list)  # integers: phi = top/bottom as given, bottom positive on the piece
    bottom: list = field(default_factory=list)
    common: list = field(default_factory=list)  # integers: top = common n, bottom = common d

    def __str__(self):
        end = "inf" if self.b is None else self.b
        return f"{'[' if self.a_closed else '('}{self.a}, {end}{']' if self.b_closed else ')'}"

    @property
    def point(self):
        return self.a == self.b

    def inner(self):
        """A rational point of the piece, not an end unless the piece is a point."""
        return self.a if self.point else simplest_between(self.a, self.b)


# --------------------------------------------------------------------------------------------------------- the input

def _no_duplicates(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"the key {k!r} occurs twice")
        out[k] = v
    return out


def read_file(text):
    data = json.loads(text, object_pairs_hook=_no_duplicates)
    if not isinstance(data, dict):
        raise ValueError("the input is not an object {name: [piece, ...]}")
    return data


def fraction(x):
    if isinstance(x, bool) or not isinstance(x, (str, int)):
        raise Refused("unsupported", f"{x!r} is not a fraction string")
    try:
        return Fr(x)
    except (ValueError, ZeroDivisionError):
        raise Refused("unsupported", f"{x!r} is not a fraction") from None


def read_pieces(raw):
    """The pieces in order. They must cover (0, inf) once."""
    if not isinstance(raw, list) or not raw:
        raise Refused("unsupported", "no list of pieces")
    pieces, keys = [], {"from", "to", "from_closed", "to_closed", "num", "den"}
    for p in raw:
        if not isinstance(p, dict) or set(p) != keys:
            raise Refused("unsupported", f"a piece needs exactly the keys {sorted(keys)}")
        if not isinstance(p["from_closed"], bool) or not isinstance(p["to_closed"], bool):
            raise Refused("unsupported", "from_closed and to_closed must be true or false")
        if not isinstance(p["num"], list) or not isinstance(p["den"], list):
            raise Refused("unsupported", "num and den must be lists of coefficients")
        a, b = fraction(p["from"]), None if p["to"] == "inf" else fraction(p["to"])
        num, den = trim(map(fraction, p["num"])), trim(map(fraction, p["den"]))
        q = Piece(a, b, p["from_closed"], p["to_closed"], num, den)
        if not den:
            raise Refused("pole", f"the denominator on {q} is 0")
        if a < 0:
            raise Refused("overlap", f"the piece {q} reaches below 0, where phi = 0 is implied")
        if b is None and q.b_closed:
            raise Refused("unsupported", f"the piece {q} is closed at infinity")
        if b is not None and (b < a or (a == b and not (q.a_closed and q.b_closed))):
            raise Refused("unsupported", f"the piece {q} is empty")
        pieces.append(q)
    pieces.sort(key=lambda q: (q.a, q.b is None, q.b or 0))
    first = pieces[0]
    if first.a > 0:
        raise Refused("gap", f"nothing is given on (0, {first.a}{')' if first.a_closed else ']'}")
    if first.a_closed:
        if first.b == 0 or ev(first.den, 0) == 0 or ev(first.num, 0) != 0:
            raise Refused("overlap", f"the piece {first} contains 0 and does not give the implied phi(0) = 0 there")
        first.a_closed = False  # the same function
    for p, q in zip(pieces, pieces[1:]):
        if p.b is None or q.a < p.b or (q.a == p.b and p.b_closed and q.a_closed):
            raise Refused("overlap", f"the pieces {p} and {q} overlap")
        if q.a > p.b or not (p.b_closed or q.a_closed):
            raise Refused("gap", f"nothing is given between the pieces {p} and {q}")
    if pieces[-1].b is not None:
        raise Refused("gap", f"nothing is given above {pieces[-1]}")
    return pieces


# --------------------------------------------------------------------------------------------------------- the class

def show_root(x):
    return str(x.lo) if x.rational else f"an irrational number in ({x.lo}, {x.hi})"


def negative_at(f, p):
    """A rational point of the piece p where f < 0, or None if f >= 0 on all of p."""
    if p.point:
        return p.a if ev(f, p.a) < 0 else None
    if not f:
        return None
    cuts = roots(f, p.a, p.b)
    ends = [p.a, *(x.hi for x in cuts)], [*(x.lo for x in cuts), p.b]
    for lo, hi in zip(*ends):
        x = simplest_between(lo, hi) if lo != hi else lo
        if ev(f, x) < 0:
            return x
    return None


def reduce_piece(p):
    """Fill n, d, top, bottom, common, and refuse poles."""
    at = [rational(x) for x, closed in ((p.a, p.a_closed), (p.b, p.b_closed)) if closed and ev(p.den, x) == 0]
    if at or (not p.point and (at := roots(p.den, p.a, p.b))):
        raise Refused("pole", f"the denominator on {p} vanishes at r = {show_root(at[0])}")
    sign = 1 if ev(p.den, p.inner()) > 0 else -1
    both = primitive([*p.num, *p.den])  # one positive factor for all coefficients
    p.top, p.bottom = trim(both[:len(p.num)]), both[len(p.num):]
    p.top, p.bottom = scale(sign, p.top), scale(sign, p.bottom)
    g = poly_gcd(p.top, p.bottom)
    n, d = exact_quo(p.top, g), exact_quo(p.bottom, g)
    if ev(d, p.inner()) < 0:
        n, d = scale(-1, n), scale(-1, d)
    both = primitive([*n, *d])
    p.n, p.d = trim(both[:len(n)]), both[len(n):]
    p.common = exact_quo(p.bottom, p.d)
    if any(Fr(c).denominator != 1 for c in p.common):  # not possible, by Gauss: the factor is primitive
        raise ArithmeticError("the common factor is not integral")
    p.common = [int(c) for c in p.common]
    for x, side in ((p.a, "above"), (p.b, "below")):
        if x is not None and ev(p.d, x) == 0:
            raise Refused("out of class", f"phi is unbounded just {side} r = {x}")


def class_polys(n, d, P):
    """phi is in the class with P if these are >= 0 on every piece."""
    P = Fr(P)
    return {"phi >= 0": n, "phi <= 2": sub(scale(2, d), n),
            f"phi <= {P} r": sub(scale(P.numerator, mul([0, 1], d)), scale(P.denominator, n))}


def check_class(pieces):
    """The smaller of P = 1 and P = 2 that works. Refuse if neither: the class asks for P <= 2."""
    for p in pieces:
        reduce_piece(p)
    for p in pieces:
        for what, f in class_polys(p.n, p.d, 2).items():
            x = negative_at(f, p)
            if x is not None:
                raise Refused("out of class", f"{what} fails at r = {x}: phi = {ev(p.n, x) / Fr(ev(p.d, x))}")
    ok = all(negative_at(class_polys(p.n, p.d, 1)["phi <= 1 r"], p) is None for p in pieces)
    return Fr(1) if ok else Fr(2)


# --------------------------------------------------------------------------------------------------------- the limit

def poly_a(n, d):
    return sub(mul(n, [1, 2]), mul([0, 0, 2], d))


def poly_d(n, d):
    return mul([0, 8], d, n, [1, 3, 2])


@dataclass
class Candidate:
    value: Root  # of the loss
    piece: int
    where: Root
    kind: str  # "inside", "breakpoint", "limit from the left", "limit from the right", "limit at 0"

    @property
    def attained(self):
        return self.kind in ("inside", "breakpoint")

    def order(self):
        """Among equal values: attained first, then at a rational point."""
        return (not self.attained, not self.where.rational)


def candidates(k, p):
    A, D = poly_a(p.n, p.d), poly_d(p.n, p.d)
    out = []
    if p.a == 0 and p.n and p.n[0] == 0 and len(p.n) > 1 and p.n[1]:
        out.append(Candidate(rational(Fr(p.n[1], 8 * p.d[0])), k, rational(0), "limit at 0"))
    for x, closed, side in ((p.a, p.a_closed, "right"), (p.b, p.b_closed, "left")):
        if x and ev(A, x) > 0 and not (p.point and side == "left"):
            kind = "breakpoint" if closed else f"limit from the {side}"
            out.append(Candidate(rational(Fr(ev(A, x)) ** 2 / ev(D, x)), k, rational(x), kind))
    if p.point or not D:
        return out
    slope = sub(scale(2, mul(deriv(A), D)), mul(A, deriv(D)))
    if slope:
        inside = [x for x in roots(slope, p.a, p.b) if x.sign_of(A) > 0]
    else:  # the loss is constant between the roots of A
        cuts = roots(A, p.a, p.b)
        mids = [simplest_between(lo, hi) for lo, hi in zip([p.a, *(x.hi for x in cuts)],
                                                           [*(x.lo for x in cuts), p.b])]
        inside = [rational(x) for x in mids if ev(A, x) > 0]
    return out + [Candidate(value_at(mul(A, A), D, x), k, x, "inside") for x in inside]


@dataclass
class Found:
    pieces: list
    P: Fr
    L: Root  # C* = 1 - L
    best: list  # the candidates with loss L, the most convenient first; empty if L = 0

    @property
    def C(self):
        """C* as a Root."""
        if self.L.rational:
            return rational(1 - self.L.lo)
        m, x = [], [1]
        for c in self.L.poly:
            m, x = add(m, scale(c, x)), mul(x, [1, -1])
        m = scale(-1, m) if m[-1] < 0 else m
        return Root(m, 1 - self.L.hi, 1 - self.L.lo)


def search(raw):
    """The exact limit of a limiter in the input format. Raises Refused."""
    pieces = read_pieces(raw)
    P = check_class(pieces)
    best = []
    for k, p in enumerate(pieces):
        for c in candidates(k, p):
            if not best or best[0].value < c.value:
                best = [c]
            elif best[0].value == c.value:
                best.append(c)
    best.sort(key=Candidate.order)
    return Found(pieces, P, best[0].value if best else rational(0), best)


def show_poly(p, x="C"):
    """An integer polynomial as text, highest power first."""
    out = ""
    for i in range(len(p) - 1, -1, -1):
        c = p[i]
        if c:
            power = "" if i == 0 else x if i == 1 else f"{x}^{i}"
            size = str(abs(c)) if not power else power if abs(c) == 1 else f"{abs(c)} {power}"
            out += (" - " if c < 0 else " + ") + size if out else ("-" if c < 0 else "") + size
    return out or "0"


def small_interval(x, width=Fr(1, 1000)):
    """A short interval with simple rational ends around an irrational number."""
    x = x.copy().refine(width / 8)
    return simplest_between(x.lo - width / 2, x.lo), simplest_between(x.hi, x.hi + width / 2)


def limit_interval(C):
    """The interval that says which root an irrational limit is: 7/8 is not inside, and the polynomial is monotone on
    it, so it has no other root there."""
    slope, width = deriv(C.poly), Fr(1, 1000)
    while True:
        a, b = small_interval(C, width)
        if not a < Fr(7, 8) < b and ev(slope, a) and ev(slope, b) and not roots(slope, a, b):
            return a, b
        width /= 2


def decimal(x, digits=10):
    """The first decimals of a positive irrational number, cut off."""
    x = x.copy()
    while x.lo * 10 ** digits // 1 != x.hi * 10 ** digits // 1:
        x.refine()
    whole = str(x.lo * 10 ** digits // 1).rjust(digits + 1, "0")
    return f"{whole[:-digits]}.{whole[-digits:]}..."


def describe(found):
    """The limit and the place of the supremum, as JSON values."""
    C = found.C
    if C.rational:
        limit = {"value": str(C.lo)}
    else:
        a, b = limit_interval(C)
        limit = {"minimal_polynomial": C.poly, "interval": [str(a), str(b)],
                 "text": f"the root of {show_poly(C.poly)} in ({a}, {b})", "decimal": decimal(C)}
    places = []
    for c in found.best:
        w = c.where
        if w.rational:
            r = {"r": str(w.lo)}
        else:
            a, b = small_interval(w, Fr(1, 10 ** 6))
            r = {"r_minimal_polynomial": w.poly, "r_interval": [str(a), str(b)]}
        places.append({"kind": c.kind, "attained": c.attained, "piece": str(found.pieces[c.piece]), **r})
    return {"limit": limit, "P": str(found.P), "supremum_attained": any(c.attained for c in found.best) if places
            else None, "supremum_at": places}


__all__ = ["Refused", "Piece", "Found", "search", "describe", "read_file", "factor"]
