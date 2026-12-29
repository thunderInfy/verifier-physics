"""Exact algebra for the proofs of `judge.py`: formulas of the exact view as fractions of polynomials.

The two states are written with the sound speed instead of the pressure, p = rho a^2 / g, so that sqrt(g p / rho) = a.
Every other root or power of a formula B becomes a new letter t >= 0 with t^q = B. A formula is an element of the field
of fractions over the rationals, so two formulas are equal as soon as they are the same element. The converse can fail
(an identity between roots may be missed): then something is not proved, never wrongly proved.

A fact is (x, rel) with rel one of > >= = !=, meaning x rel 0. `impossible(ctx, facts)` is True only if no admissible
state satisfies all facts. fmin, fmax and fabs are split into their cases (`cases`).
"""
import os
import sys
from fractions import Fraction as Q
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
if os.path.dirname(HERE) not in sys.path:
    sys.path.insert(0, os.path.dirname(HERE))

from sympy import QQ  # noqa: E402
from sympy.polys.fields import field  # noqa: E402

import surfaces  # noqa: E402
from algebra import Ring  # noqa: E402

POS, REAL = ["rL", "aL", "rR", "aR", "dL", "dR"], ["uL", "vL", "uR", "vR", "Ss", "sh"]
SPARE = 24
NAMES = POS + REAL + [f"{k}{i}" for k in "tnc" for i in range(SPARE)]  # t > 0, n >= 0, c any sign
SIGNS = {n: "pos" if n in POS or n[0] == "t" else "nonneg" if n[0] == "n" else "real" for n in NAMES}
F, *_gens = field(NAMES, QQ)
G = dict(zip(NAMES, _gens))
INDEX = {n: i for i, n in enumerate(NAMES)}
RING = Ring(SIGNS)
LETTER = [next(iter(RING.var(n)))[0][0] for n in NAMES]
OPS = {">": (1, ">"), ">=": (1, ">="), "<": (-1, ">"), "<=": (-1, ">="), "==": (1, "="), "!=": (1, "!=")}
NOT = {">": "<=", ">=": "<", "<": ">=", "<=": ">", "==": "!=", "!=": "=="}


class Undefined(Exception):
    """The formula divides by something that is 0 at all these states."""


class Unproved(Exception):
    """This algebra cannot express or decide it."""


class Split(Exception):
    def __init__(self, facts):
        super().__init__("cases")
        self.facts = facts


def num(q):
    q = Q(q)
    return F(QQ(q.numerator, q.denominator))


def context():
    return {"letters": {}, "used": {"t": 0, "n": 0, "c": 0}, "relation": {}, "cut": {}}


def fresh(ctx, kind):
    i = ctx["used"][kind]
    if i == SPARE:
        raise Unproved("too many different roots")
    ctx["used"][kind] += 1
    return f"{kind}{i}"


# ---------------------------------------------------------------- signs

def one_sign(p):
    """+1 or -1 if every term of the polynomial has that sign, else 0. Terms are never 0 if their letters are positive."""
    out = 0
    for m, c in p.terms():
        if any(e % 2 if SIGNS[NAMES[i]] == "real" else SIGNS[NAMES[i]] == "nonneg" for i, e in enumerate(m) if e):
            return 0
        if any(e and SIGNS[NAMES[i]] == "real" for i, e in enumerate(m)):
            return 0
        s = 1 if c > 0 else -1
        if out and s != out:
            return 0
        out = s
    return out


def to_ring(p):
    return {tuple(sorted((LETTER[i], e) for i, e in enumerate(m) if e)): Q(int(c.numerator), int(c.denominator))
            for m, c in p.terms()}


def polynomial(x):
    """A polynomial with the sign of x wherever x is defined."""
    s = one_sign(x.denom)
    return x.numer * s if s else x.numer * x.denom


def letters(p):
    return {NAMES[i] for m in p.monoms() for i, e in enumerate(m) if e}


def impossible(ctx, facts, extra=()) -> bool:
    ps = [(polynomial(x), rel) for x, rel in (*facts, *extra)]
    for p, rel in ps:  # the quick ones
        if p.is_ground:
            c = p.coeff(1) if p else 0
            if not {">": c > 0, ">=": c >= 0, "=": c == 0, "!=": c != 0}[rel]:
                return True
    ps = [(p, rel) for p, rel in ps if not p.is_ground]
    ps = list({(p, rel): None for p, rel in ps})
    base = [(to_ring(p), rel) for p, rel in ps]
    if surfaces.infeasible(RING, base):
        return True
    seen, todo = [], set().union(*[letters(p) for p, _ in ps]) if ps else set()
    while todo:
        n = todo.pop()
        if n in ctx["relation"] and n not in seen:
            seen.append(n)
            B, _ = ctx["relation"][n]
            todo |= letters(B.numer) | letters(B.denom)
    if not seen or len(seen) > 4:
        return False
    choices = []
    for n in seen:
        B, q = ctx["relation"][n]
        t = G[n]
        same = [(polynomial(t**q - B), "=")] if q == 2 else []
        choices.append([[(polynomial(t - 1), ">="), (polynomial(B - 1), ">="), *same],
                        [(polynomial(1 - t), ">="), (polynomial(1 - B), ">="), *same]])
    return all(surfaces.infeasible(RING, base + [(to_ring(p), rel) for part in c for p, rel in part])
               for c in product(*choices))


# ---------------------------------------------------------------- roots and powers

def reduced(ctx, x):
    """t^q -> B in numerator and denominator."""
    for n, (B, q) in ctx["relation"].items():
        i = INDEX[n]
        for _ in range(8):
            if max((m[i] for m in (*x.numer.monoms(), *x.denom.monoms())), default=0) < q:
                break
            x = part(x.numer, i, q, B) / part(x.denom, i, q, B)
    return x


def part(p, i, q, B):
    out, high = F(0), {}
    for m, c in p.terms():
        high.setdefault(m[i] // q, {})[(*m[:i], m[i] % q, *m[i + 1:])] = c
    for k, terms in high.items():
        out += F(p.ring.from_dict(terms)) * B**k
    return out


def rational_root(c, q):
    """The q-th root of a positive rational if it is rational."""
    out = []
    for n in (int(c.numerator), int(c.denominator)):
        r = round(n ** (1 / q)) if n < 2**1000 else 0
        r = next((k for k in (r - 1, r, r + 1) if k >= 0 and k**q == n), None)
        if r is None:
            return None
        out.append(r)
    return Q(*out)


def power(ctx, x, e):
    """x^e for x >= 0 (x > 0 if e < 0): that x has this sign is checked with the other needs of the path."""
    e = Q(e)
    if x == 0:
        if e > 0:
            return F(0)
        raise Undefined("0 to a negative power")
    if e.denominator == 1:
        return reduced(ctx, x ** int(e))
    q, out, rest = e.denominator, F(1), F(1)
    for p, sign in ((x.numer, 1), (x.denom, -1)):
        low = [min(m[i] for m in p.monoms()) for i in range(len(NAMES))]
        for i, k in enumerate(low):
            n = NAMES[i]
            if not k or SIGNS[n] == "real":
                low[i] = 0
            elif n in ctx["relation"]:
                B, r = ctx["relation"][n]
                out *= power(ctx, B, Q(k * sign, r) * e)
            elif (k * e).denominator == 1:
                out *= G[n] ** int(k * e * sign)
            else:
                rest *= G[n] ** (k * sign)
        if any(low):
            p = p.ring.from_dict({tuple(a - b for a, b in zip(m, low)): c for m, c in p.terms()})
        c = abs(p.LC)
        root = rational_root(c, q)
        if root is not None:
            out *= num(root) ** int(e * q * sign)
            p = p * (1 / c)
        rest *= F(p) ** sign
    if rest == 1:
        return out
    if rest.is_ground if hasattr(rest, "is_ground") else False:
        pass
    key = (rest, q)
    if key not in ctx["letters"]:
        n = fresh(ctx, "t" if one_sign(rest.numer) * one_sign(rest.denom) > 0 else "n")
        ctx["letters"][key] = G[n]
        ctx["relation"][n] = (rest, q)
    return reduced(ctx, out * ctx["letters"][key] ** int(e * q))


# ---------------------------------------------------------------- formulas

def evaluate(ctx, table, roots, env, facts=(), given=None, same=()):
    """Values of the nodes. given: {node: value} used instead of the node's own formula. same: (value, letter) pairs, a
    node with that value is replaced by the letter. Raises Split when an fmin, fmax or fabs is not decided by the facts."""
    val = dict(given or {})
    facts = list(facts)
    stack = [(r, False) for r in reversed(roots)]
    while stack:
        i, ready = stack.pop()
        if i in val:
            continue
        op, *a = table.nodes[i]
        args = [] if op in ("num", "var") else [a[0]] if op == "pow" else a
        if not ready:
            stack.append((i, True))
            stack += [(j, False) for j in args if j not in val]
            continue
        x = [val[j] for j in args]
        if op == "num":
            v = num(a[0])
        elif op == "var":
            if a[0] not in env:
                raise Unproved(f"{a[0]} has no role")
            v = env[a[0]]
        elif op == "+":
            v = x[0] + x[1]
        elif op == "-":
            v = x[0] - x[1]
        elif op == "*":
            v = x[0] * x[1]
        elif op == "/":
            if x[1] == 0:
                raise Undefined("division by 0")
            v = x[0] / x[1]
        elif op == "neg":
            v = -x[0]
        elif op == "sqrt":
            v = power(ctx, x[0], Q(1, 2))
        elif op == "pow":
            v = power(ctx, x[0], table.nodes[a[1]][1])
        elif op in ("fmin", "fmax", "fabs"):
            y = x[1] if op != "fabs" else -x[0]
            d = x[0] - y  # fmax and fabs: the first if d >= 0
            if d == 0 or impossible(ctx, facts, [(d, ">")]):
                v = y if op != "fmin" else x[0]
            elif impossible(ctx, facts, [(-d, ">")]):
                v = x[0] if op != "fmin" else y
            else:
                raise Split([(d, ">="), (-d, ">")])
        else:
            raise Unproved(f"operation {op}")
        if ctx["relation"] and op in "*/":
            v = reduced(ctx, v)
        for w, letter in same:
            if v == w:
                v = letter
        val[i] = v
    return val


def cases(ctx, table, roots, env, facts=(), given=None, same=(), limit=128):
    """[(values, facts)] over the cases of the kinks, those with no state left out."""
    stack, out = [list(facts)], []
    while stack:
        f = stack.pop()
        try:
            out.append((evaluate(ctx, table, roots, env, f, given, same), f))
        except Split as s:
            stack += [f + [x] for x in s.facts if not impossible(ctx, f, [x])]
        if len(stack) + len(out) > limit:
            raise Unproved(f"more than {limit} cases of fmin, fmax and fabs")
    return out


def fact(c, taken, val):
    sign, rel = OPS[c.op if taken else NOT[c.op]]
    d = val[c.left] - val[c.right]
    return (d if sign > 0 else -d), rel


def closed(f):
    x, rel = f
    return (x, ">=") if rel == ">" else (F(0), "=") if rel == "!=" else f
