"""The estimates of `textbook.py`, run on formulas instead of numbers, for the proofs of `judge_join.py`.

`X` is a number whose value is an element of the field of `reals.py`. A comparison of two of them is decided by the facts
of the path at hand. If the facts leave it open, both answers are followed, each with its own new fact (`leaves`).
So one run of the textbook's own Python function gives its value on every part of the set of states.
"""
from contextlib import contextmanager
from fractions import Fraction as Q

import clock
import reals as R
import textbook

LIMIT = 256                   # parts of one path


class TooMany(R.Unproved):
    pass


NOW = []                      # the run in progress: {"ctx", "facts", "given", "made", "open"}


# Every part of a path runs the same function from its start, so most roots and comparisons come again. What they give
# depends on nothing but what is in the key, so the remembered answer is the one that would be computed. An error is not
# remembered: it comes again where it came before. Equal polynomials may differ in the order of their terms; nothing that
# is computed from them asks for that order (`terms` sorts).
MEMO, NEW = clock.Cache(), object()


def once(what, f, *k):
    got = MEMO.get((what, *k), NEW)
    if got is NEW:
        got = MEMO[(what, *k)] = f()
    return got


def state(ctx):
    """All of the context that a root or the answer to a comparison can depend on."""
    return (tuple(ctx["relation"].items()), tuple(ctx["letters"].items()), tuple(ctx["used"].items()),
            tuple((n, tuple(x)) for n, x in ctx["scale"].items()))


def key(x):
    """The polynomial with the sign of x, scaled so that its first coefficient is 1 or -1, and that sign."""
    p = R.polynomial(x)
    if not p:
        return p, 0
    c = p.LC
    return p * (1 / c), 1 if c > 0 else -1


def known(ctx, facts, x):
    """What the facts say about the sign of x, by looking them up: a set of the signs still possible.
    x times a positive root has the sign of x, and may be the form a fact is written in."""
    left = {-1, 0, 1}
    table = {}
    for y, rel in facts:
        h, t = key(y)
        table.setdefault(h, []).append((t, rel))
    for y in (x, *(R.reduced(ctx, x * R.G[n]) for n in ctx["relation"] if n[0] == "t")):
        k, s = key(y)
        if not s:
            return {0}
        if k.is_ground:
            return {s}
        for t, rel in table.get(k, ()):
            left &= {v * s * t for v in {">": (1,), ">=": (0, 1), "=": (0,), "!=": (-1, 1)}[rel]}
    return left


def empty(ctx, facts, extra=()):
    """True only if no state satisfies all facts. Also tried: the sum of two of them, as they are written, is negative."""
    if R.impossible(ctx, facts, extra):
        return True
    new = extra or facts[-1:]
    for x, rel in new:
        for y, other in facts:
            if rel in (">", ">=") and other in (">", ">="):
                s = R.reduced(ctx, x + y)
                if s != 0 and R.one_sign(s.numer) * R.one_sign(s.denom) < 0:
                    return True
    return False


def holds(ctx, facts, x, rel):
    """True, False, or None if the facts do not decide it. rel: > or >=, for x rel 0."""
    return once("holds", lambda: _holds(ctx, facts, x, rel), x, rel, tuple(facts), state(ctx))


def _holds(ctx, facts, x, rel):
    left = known(ctx, facts, x)
    yes = {1} if rel == ">" else {0, 1}
    if left <= yes:
        return True
    if not left & yes:
        return False
    if empty(ctx, facts, [(-x, ">=" if rel == ">" else ">")]):
        return True
    if empty(ctx, facts, [(x, rel)]):
        return False
    return None


def decide(x, rel):
    now = NOW[-1]
    k = len(now["answers"])
    if k < len(now["forced"]):
        answer = now["forced"][k]
    else:
        answer = holds(now["ctx"], now["facts"], x, rel)
    if answer is None:
        i = len(now["made"])
        answer = now["given"][i] if i < len(now["given"]) else True
        now["made"].append(answer)
        now["open"].append((k, x))
        now["facts"].append((x, rel) if answer else (-x, ">=" if rel == ">" else ">"))
    now["answers"].append(answer)
    return answer


def field(x):
    return x.v if isinstance(x, X) else R.num(x)


class X:
    def __init__(self, v):
        self.v = v

    def __add__(self, o): return X(self.v + field(o))
    def __sub__(self, o): return X(self.v - field(o))
    def __rsub__(self, o): return X(field(o) - self.v)
    def __mul__(self, o): return X(R.reduced(NOW[-1]["ctx"], self.v * field(o)))
    def __neg__(self): return X(-self.v)
    def __truediv__(self, o): return over(self.v, field(o))
    def __rtruediv__(self, o): return over(field(o), self.v)
    def __pow__(self, n): return X(R.reduced(NOW[-1]["ctx"], self.v**n))
    def __abs__(self): return self if self >= 0 else -self
    def __lt__(self, o): return decide(field(o) - self.v, ">")
    def __le__(self, o): return decide(field(o) - self.v, ">=")
    def __gt__(self, o): return decide(self.v - field(o), ">")
    def __ge__(self, o): return decide(self.v - field(o), ">=")
    __radd__, __rmul__ = __add__, __mul__


def over(a, b):
    if b == 0:
        raise R.Undefined("division by 0")
    return X(R.reduced(NOW[-1]["ctx"], a / b))


def root(x, m=1, k=2):
    """x^(m/k), in place of the textbook's root of a rational number."""
    now, x = NOW[-1], field(x)
    y = same_root(now["ctx"], x, k) if x != 0 else None
    return X(R.reduced(now["ctx"], y**m) if y is not None else R.power(now["ctx"], x, Q(m, k), now["facts"]))


def same_root(ctx, x, k):
    """The k-th root of x in the roots that are already there, or None: a letter t with t^k = x, or t (or t/s) times a
    root that needs no new letter. All are >= 0, so equal k-th powers mean equal roots."""
    return once("root", lambda: _same_root(ctx, x, k), x, k, state(ctx))


def _same_root(ctx, x, k):
    old = [(R.G[n], B) for n, (B, q) in ctx["relation"].items() if q == k]
    for t, B in old:
        if R.reduced(ctx, x - B) == 0:
            return t
    for t, B in [*old, *((t / s, B / C) for t, B in old for s, C in old if s != t)]:
        new = copy(ctx)
        try:
            y = R.power(new, R.reduced(ctx, x / B), Q(1, k))
        except (R.Undefined, R.Unproved):
            continue
        if len(new["relation"]) == len(ctx["relation"]):
            return y * t
    return None


ACROSS = [0]                  # vR - vL, for the Roe average


def _roe(rL, uL, pL, aL, rR, uR, pR, aR, g):
    """The textbook's Roe average (u, a) with the transverse velocities, which it takes equal. Only vR - vL enters:
    the mean of v^2/2 minus half the square of the mean of v is wL wR (vR - vL)^2/2."""
    x = textbook.root(rL / rR)
    wL, wR = x / (1 + x), 1 / (1 + x)
    u = wL * uL + wR * uR
    H = wL * (aL * aL / (g - 1) + uL * uL / 2) + wR * (aR * aR / (g - 1) + uR * uR / 2)
    return u, textbook.root((g - 1) * (H - u * u / 2 + wL * wR * (ACROSS[-1] * ACROSS[-1]) / 2))


@contextmanager
def across(dv):
    """The estimates of the textbook for states whose transverse velocities differ by dv."""
    old, textbook._roe = textbook._roe, _roe
    ACROSS.append(dv)
    try:
        yield
    finally:
        ACROSS.pop()
        textbook._roe = old


def symbolic(f):
    """f() with the textbook's roots replaced."""
    old, plain = textbook.root, textbook.Estimate.__dict__["root"]
    textbook.root, textbook.Estimate.root = root, staticmethod(root)
    try:
        return f()
    finally:
        textbook.root, textbook.Estimate.root = old, plain


def copy(ctx):
    return {k: dict(x) if isinstance(x, dict) else x for k, x in ctx.items()}


def run(ctx, facts, f, given=(), forced=()):
    """One run: (result, the finished run). Decisions the facts leave open are answered by `given`, then with yes.
    forced: the answers to the first comparisons, whatever the facts say."""
    now = {"ctx": copy(ctx), "facts": list(facts), "given": list(given), "forced": list(forced),
           "answers": [], "made": [], "open": []}
    NOW.append(now)
    try:
        return symbolic(f), now
    finally:
        NOW.pop()


def leaves(ctx, facts, f, forced=()):
    """[(result, run)] over all parts of the set of states. Parts that no state reaches are left out where that is seen."""
    todo, out = [[]], []
    while todo:
        given = todo.pop()
        try:
            r, now = run(ctx, facts, f, given, forced)
        except R.Undefined:
            raise R.Unproved("the accepted formula divides by 0 on a part of the path") from None
        todo += [now["made"][:k] + [not now["made"][k]] for k in range(len(given), len(now["made"]))]
        if not (now["open"] and empty(now["ctx"], now["facts"])):
            out.append((r, now))
        if len(out) + len(todo) > LIMIT:
            raise TooMany(f"more than {LIMIT} parts")
    return out


def same_values(ctx, facts, f, want):
    """None if f() gives the values `want` at every state with these facts, else the first run that is not shown equal.
    At a tie of a comparison of f either answer is accepted, as the property list says."""
    for got, now in leaves(ctx, facts, f):
        if equal(now, got, want):
            continue
        for k, x in now["open"]:
            if not empty(now["ctx"], now["facts"], [(x, "!=")]):
                continue
            tie = [*now["facts"], (x, "=")]
            forced = [*now["answers"][:k], not now["answers"][k]]
            if all(equal(then, other, want) for other, then in leaves(now["ctx"], tie, f, forced)):
                break
        else:
            return got, now
    return None


def equal(now, got, want):
    """Equal as formulas, or equal wherever the facts hold."""
    for a, b in zip(got, want, strict=True):
        d = R.reduced(now["ctx"], field(a) - b)
        if d != 0 and known(now["ctx"], now["facts"], d) != {0}:
            return False
    return True
