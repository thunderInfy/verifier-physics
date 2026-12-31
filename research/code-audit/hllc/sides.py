"""Proof over the reals that SL > c > SR is impossible where both speeds come from a guessed pressure (PROPERTIES.md, (ii-a),
"Speeds that cannot cross, shown side by side", 31 December 2026).

The two conditions add up to aL FL + aR FR > 0. The power base B of the guessed pressure, linear in D = uR - uL, is a letter Q > 0,
and that gives D. Then each F must depend on one number q = Q / pK^e only, and FL <= 0, FR <= 0 are shown for all q > 0 that the
other conditions allow. All of it is read from the code and exact, for the g of the file. False says nothing.

Letters: p_K = yK^N, rho_K = g p_K / a_K^2; w for the root of a sum. All of them are positive, D and the velocities are not.
"""
from fractions import Fraction as Q
from itertools import combinations
from math import lcm

from sympy import QQ, Poly, Symbol, field

from reading import inputs

FIELD, *GENS = field("aL aR yL yR q Q0 Q1 Q2 w0 w1 w2 w3 uL vL vR D", QQ)
aL, aR, yL, yR, q, *_ = GENS
NAMES = [str(x) for x in FIELD.symbols]
LETTER = dict(zip(NAMES, GENS))
QS, WS, X = NAMES[5:8], NAMES[8:12], Symbol("q")
POSITIVE = set(NAMES[:12])
LARGEST = 60                                                     # the largest N tried: the work grows with it, the proof does not change


class Refuse(Exception):
    pass


def const(x):
    x = Q(x)
    return FIELD(QQ(x.numerator, x.denominator))


def names(x):
    return {n for p in (x.numer, x.denom) for m in p.monoms() for n, k in zip(NAMES, m) if k}


def put(x, new):
    """x with these letters replaced: {name: element}."""
    def poly(p):
        out = FIELD(0)
        for m, c in p.terms():
            term = FIELD(c)
            for n, k in zip(NAMES, m):
                if k:
                    term *= new.get(n, LETTER[n]) ** k
            out += term
        return out
    below = poly(x.denom)
    if not below:
        raise Refuse("a divisor is 0")
    return poly(x.numer) / below


def one_sign(x):
    """1 or -1 if x has this sign for all positive letters, 0 if x is 0, None if not shown. A w may be 0: >= is meant with it."""
    if not x:
        return 0
    if names(x) - POSITIVE:
        return None
    signs = [{c > 0 for c in p.coeffs()} for p in (x.numer, x.denom)]
    return None if any(len(s) > 1 for s in signs) else 1 if signs[0] == signs[1] else -1


class Reading:
    """The values of the nodes in the letters. `bases`: {Q letter: (B, m)}, Q^m = B. `roots`: {w: (x, r)}, w^r = x."""
    def __init__(self, table, env):
        self.t, self.env, self.memo, self.bases, self.roots = table, env, {}, {}, {}

    def power_of(self, i):
        op, *a = self.t.nodes[i]
        if op == "sqrt":
            return a[0], Q(1, 2)
        if op == "pow":
            return a[0], Q(self.t.nodes[a[1]][1])
        if op == "*":
            (x, m), (y, n) = map(self.power_of, a)
            if x == y:
                return x, m + n
        return i, Q(1)

    def value(self, i):
        if i not in self.memo:
            self.memo[i] = self._value(i)
        return self.memo[i]

    def _value(self, i):
        op, *a = self.t.nodes[i]
        base, e = self.power_of(i)
        if e != 1:
            return self.power(self.value(base), e)
        if op == "num":
            return const(a[0])
        if op == "var":
            if self.env.get(a[0]) is None:
                raise Refuse(f"{a[0]} has no formula here")
            return self.env[a[0]]
        if op not in ("+", "-", "*", "/", "neg"):
            raise Refuse(op)
        x, y = self.value(a[0]), self.value(a[-1])
        if op == "/" and not y:
            raise Refuse("a divisor is 0")
        return -x if op == "neg" else x + y if op == "+" else x - y if op == "-" else x * y if op == "*" else x / y

    def letter(self, known, free, key):
        for n, k in known.items():
            if k == key:
                return LETTER[n]
        if len(known) == len(free):
            raise Refuse("too many roots")
        n = free[len(known)]
        known[n] = key
        return LETTER[n]

    def power(self, x, e):
        if "D" in names(x):
            return self.letter(self.bases, QS, (x, e.denominator)) ** e.numerator
        if e.denominator == 1:
            return x ** e.numerator
        if len(x.numer) == 1 and len(x.denom) == 1 and names(x) <= POSITIVE:
            try:
                return whole_power(x.numer, e) / whole_power(x.denom, e)
            except Refuse:
                pass
        return self.letter(self.roots, WS, (x, e.denominator)) ** e.numerator


def whole_power(p, e):
    """The power of a polynomial with one term, if it is one too."""
    (m, c), = p.terms()
    c, out = Q(int(c.numerator), int(c.denominator)), FIELD(1)
    parts = []
    for n in (c.numerator, c.denominator):
        r = round(abs(n) ** (1 / e.denominator)) if n < 2**52 else 0
        if n <= 0 or r ** e.denominator != n:
            raise Refuse("no rational root")
        parts.append(r ** e.numerator)
    for n, k in zip(NAMES, m):
        if (k * e).denominator != 1:
            raise Refuse("no whole power")
        out *= LETTER[n] ** int(k * e)
    return out * const(Q(*parts))


def solved(B, m, letter, g):
    """D from B = letter^m, if B > 0 is shown for all states without vacuum; else None."""
    if names(B) - {"D"} - POSITIVE or names(B) & set(QS) or "D" in names(FIELD(B.denom)):
        return None
    c0 = put(B, {"D": FIELD(0)})
    c1 = put(B, {"D": FIELD(1)}) - c0
    if "D" in names(c1) or put(B, {"D": FIELD(2)}) != c0 + 2 * c1:
        return None
    border = c0 + c1 * (2 * (aL + aR) / (g - 1))
    if names(c1) & set(WS) or one_sign(c1) != -1 or one_sign(border) not in (0, 1):
        return None
    return (LETTER[letter] ** m - c0) / c1


def by_side(x):
    """(FL, FR) with x = aL FL + aR FR, or None."""
    if {"aL", "aR"} & names(FIELD(x.denom)):
        return None
    out = [FIELD(0), FIELD(0)]
    for m, c in x.numer.terms():
        if sorted(m[:2]) != [0, 1]:
            return None
        term = FIELD(c)
        for n, k in zip(NAMES[2:], m[2:]):
            term *= LETTER[n] ** k
        out[m[1]] += term / FIELD(x.denom)
    return out


def bare(x):
    """x times a positive power of the letters yL, yR, so that they are gone if they can be."""
    low = [[min(m[k] for m in p.monoms()) for k in (2, 3)] for p in (x.numer, x.denom)]
    return x * yL ** low[1][0] * yR ** low[1][1] / (yL ** low[0][0] * yR ** low[0][1]) if x else x


def polynomial(x):
    """Numerator times denominator, which has the sign of x: x must have the letter q only."""
    if names(x) - {"q"}:
        raise Refuse("more than one number")
    out = Poly(0, X, domain=QQ)
    k = NAMES.index("q")
    for p in (x.numer, x.denom):
        now = Poly({(m[k],): c for m, c in p.terms()} or 0, X, domain=QQ)
        out = now if p is x.numer else out * now
    return out


def linear(F, roots):
    """(alpha, beta, r, R) with the sign of F = that of alpha + beta R^(1/r), all in q; beta = 0 if there is no root."""
    ws = names(F) & set(WS)
    if not ws:
        return polynomial(F), None, 1, None
    if len(ws) > 1 or ws & names(FIELD(F.denom)):
        raise Refuse("two roots in one side")
    (w,), (x, r) = ws, roots[min(ws)]
    if names(x) - {"q"}:
        raise Refuse("a root of more than one number")
    k, parts = NAMES.index(w), [FIELD(0), FIELD(0)]
    for m, c in F.numer.terms():
        rest = FIELD(c)
        for n, j in zip(NAMES, m):
            if n != w:
                rest *= LETTER[n] ** j
        if m[k] % r > 1:
            raise Refuse("two powers of a root")
        parts[m[k] % r] += rest * x ** (m[k] // r) / FIELD(F.denom)
    # both times the square of a common denominator, which is positive
    common = FIELD(parts[0].denom) * FIELD(parts[1].denom)
    alpha, beta = (polynomial(FIELD((p * common ** 2).numer)) * Poly(1 / (p * common ** 2).denom.LC, X, domain=QQ) for p in parts)
    return alpha, beta, r, x


def sign(x):
    return int(bool(x > 0)) - int(bool(x < 0))


def never_positive(F, roots, premises):
    """"<" or "<=" if F < 0 or F <= 0 for all q > 0 at which the premises [(polynomial, strict)] hold; None if not shown."""
    if not F:
        return "<="
    alpha, beta, r, R = linear(F, roots)
    if R is None:
        n = d = Poly(1, X, domain=QQ)
        beta, zero = Poly(0, X, domain=QQ), alpha
    else:
        n, d = (Poly({(m[NAMES.index("q")],): c for m, c in p.terms()}, X, domain=QQ) for p in (R.numer, R.denom))
        zero = (-alpha) ** r * d - beta ** r * n
    if zero.is_zero:
        return None
    every = Poly(X, X, domain=QQ)
    for p in (zero, alpha, beta, n, d, *(p for p, _ in premises)):
        if not p.is_zero:
            every *= p
    points, eps = None, QQ(1, 16)
    while points is None:                                        # intervals with one root each, apart from each other
        points = [(a, b) for (a, b), _ in every.sqf_part().intervals(eps=eps) if a >= 0]
        eps /= 16
        if any(b >= c for (_, b), (c, _) in zip(points, points[1:])) or not points or points[0] != (0, 0):
            points = None
    between = [(b + c) / 2 for (_, b), (c, _) in zip(points, points[1:])] + [points[-1][1] + 1]

    def value(s):
        """The sign of F at s, or None where its root has no value."""
        if d.eval(s) == 0 or sign(n.eval(s)) * sign(d.eval(s)) < 0:
            return None
        a, b = alpha.eval(s), beta.eval(s)
        root = n.eval(s) / d.eval(s)
        if sign(b) * sign(root) in (0, sign(a)):
            return sign(a) or sign(b) * sign(root)
        return sign(abs(a) ** r - abs(b) ** r * root) * sign(a) if a else sign(b)

    def allowed(s, interval=None):
        for p, strict in premises:
            at = 0 if interval and (p.is_zero or p.count_roots(*interval) > 0) else sign(p.eval(s))
            if at < 0 or strict and not at:
                return False
        return True
    signs, out = [value(s) for s in between], "<"
    if any(v is not None and v >= 0 and allowed(s) for s, v in zip(between, signs)):
        return None
    for i, point in enumerate(points[1:]):                       # points[0] is q = 0; the neighbours of the others are i, i + 1
        if allowed(between[i], point):
            if -1 not in signs[i:i + 2]:
                return None
            if zero.count_roots(*point):
                out = "<="
    return out


def contradiction(facts, bases, roots, g, N):
    """facts: [(x, strict)], x > 0 or x >= 0. Do two of them, or one alone, contradict each other as described above?"""
    for some in [*((f,) for f in facts), *combinations(facts, 2)]:
        total, strict = sum((x for x, _ in some), FIELD(0)), any(s for _, s in some)
        if {"uL", "vL", "vR"} & names(total) or "D" not in names(total):
            continue
        for letter, (B, m) in bases.items():
            D = solved(B, m, letter, g)
            if D is None:
                continue
            try:
                F = by_side(put(total, {"D": D}))
                got = F and [side(f, letter, y, facts, roots, N) for f, y in zip(F, ("yL", "yR"))]
            except Refuse:
                continue
            if got and all(got) and (strict or "<" in got):
                return True
    return False


def side(F, letter, y, facts, roots, N):
    """`never_positive` for the side with the pressure y^N."""
    if not F:
        return "<="
    for e in range(1, N + 1):
        new = {letter: q * LETTER[y] ** e}
        x = put(F, new)
        now = {w: (bare(put(b, new)), r) for w, (b, r) in roots.items() if bare(put(b, new)) == put(b, new)}
        if names(x) - {"q", *now}:
            continue
        premises = []
        for f, strict in facts:
            f = bare(put(f, new))
            if f and names(f) == {"q"}:
                premises.append((polynomial(f), strict))
        try:
            return never_positive(x, now, premises)
        except Refuse:
            continue
    return None


def no_state(S, conds):
    """True if no state without vacuum satisfies these conditions [(op, a, b, ...)] of the exact view."""
    t, g = S["table"], const(S["g"])
    powers = [t.nodes[t.nodes[i][2]] for i in t.reach([x for c in conds for x in c[1:3]]) if t.nodes[i][0] == "pow"]
    if any(e[0] != "num" for e in powers) or (N := lcm(*(Q(e[1]).denominator for e in powers))) > LARGEST:
        return False
    W = [(g * y ** N / a ** 2, u, v, y ** N) for y, a, u, v in
         ((yL, aL, LETTER["uL"], LETTER["vL"]), (yR, aR, LETTER["uL"] + LETTER["D"], LETTER["vR"]))]
    read, facts = Reading(t, inputs(S["map"]["entry"], *W, S["axis"], g, None)), []
    for op, a, b, *_ in conds:
        try:
            x = read.value(a) - read.value(b)
        except Refuse:                                           # one premise less
            continue
        facts += {">": [(x, True)], ">=": [(x, False)], "<": [(-x, True)], "<=": [(-x, False)], "==": [(x, False), (-x, False)]}.get(op, [])
    return contradiction(facts, read.bases, read.roots, g, N)
