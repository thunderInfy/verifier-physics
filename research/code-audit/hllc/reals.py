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
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
if os.path.dirname(HERE) not in sys.path:
    sys.path.insert(0, os.path.dirname(HERE))

from sympy import QQ  # noqa: E402
from sympy.polys.fields import field  # noqa: E402

import clock  # noqa: E402
import gcds  # noqa: E402, F401  (the gcds of the field)
import surfaces  # noqa: E402
from algebra import Ring  # noqa: E402

POS, REAL = ["rL", "aL", "rR", "aR", "dL", "dR", "kk", "ss"], ["uL", "vL", "uR", "vR", "Ss", "sh"]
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


def context(terms=0):
    return {"letters": {}, "used": {"t": 0, "n": 0, "c": 0}, "relation": {}, "raw": {}, "scale": {}, "terms": terms}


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
    p = x.numer * s if s else x.numer * x.denom
    if not p:
        return p
    low = [min(m[i] for m in p.monoms()) if SIGNS[n] == "pos" else 0 for i, n in enumerate(NAMES)]  # positive factors
    return p.ring.from_dict({tuple(a - b for a, b in zip(m, low)): c for m, c in p.terms()}) if any(low) else p


def letters(p):
    return {NAMES[i] for m in p.monoms() for i, e in enumerate(m) if e}


MEMO = {}
clock.DROP.append(MEMO.clear)


def impossible(ctx, facts, extra=()) -> bool:
    """True only if no real values of the letters satisfy all facts. False says nothing."""
    ps = list({(polynomial(x), rel): None for x, rel in (*facts, *extra)})
    for p, rel in ps:  # the quick ones
        if p.is_ground:
            c = p.coeff(1) if p else 0
            if not {">": c > 0, ">=": c >= 0, "=": c == 0, "!=": c != 0}[rel]:
                return True
    ps = [(p, rel) for p, rel in ps if not p.is_ground]
    if any(rel == ">" and (-p, r) in ps for p, rel in ps for r in (">", ">=", "=")):
        return True
    seen, todo = {}, set().union(*[letters(p) for p, _ in ps]) if ps else set()
    while todo:
        n = todo.pop()
        if n in ctx["relation"] and n not in seen:
            seen[n] = ctx["relation"][n], tuple(ctx["scale"][n])
            B, _ = ctx["relation"][n]
            todo |= letters(B.numer) | letters(B.denom)
    key = frozenset(ps), frozenset(seen.items())
    if key not in MEMO:
        if len(MEMO) > 200000:
            MEMO.clear()
        about = set().union(*(letters(polynomial(x)) for x, _ in extra))
        near = [(p, rel) for p, rel in ps if letters(p) <= about]  # fewer facts are enough, and quicker
        MEMO[key] = bool(0 < len(near) < len(ps) and surfaces.infeasible(RING, [(to_ring(p), rel) for p, rel in near])
                         or _impossible([(to_ring(p), rel) for p, rel in ps], seen))
    return MEMO[key]


def _impossible(base, seen):
    if surfaces.infeasible(RING, base):
        return True
    parts = [_split(n, B, q, m) for n, ((B, q), scales) in sorted(seen.items()) for m in scales]
    square = [x for _, two in parts for x in two]
    if square and surfaces.infeasible(RING, base + square):
        return True
    return any(all(surfaces.infeasible(RING, base + c) for c in two) for two, _ in parts)


@lru_cache(None)
def _split(n, B, q, m):
    """The letter n with n^q = B, against 1/m: [[facts if not below], [facts if not above]], and n^2 = B if q = 2."""
    x, y = m * G[n] - 1, m**q * B - 1
    both = [[(x, ">="), (y, ">=")], [(-x, ">="), (-y, ">=")]]
    return ([[(to_ring(polynomial(p)), rel) for p, rel in part] for part in both],
            [(to_ring(polynomial(G[n]**2 - B)), "=")] if q == 2 and m == 1 else [])


clock.DROP.append(_split.cache_clear)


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
        # k^q >= 2^q > n for k > 1 and q >= n.bit_length(): such a power is not computed, q may have 17 digits
        r = next((k for k in (r - 1, r, r + 1) if k >= 0 and (k < 2 or q < n.bit_length()) and k**q == n), None)
        if r is None:
            return None
        out.append(r)
    return Q(*out)


def without(p, low):
    """The polynomial divided by the monomial with these exponents."""
    return p.ring.from_dict({tuple(a - b for a, b in zip(m, low)): c for m, c in p.terms()})


def may_be_zero(ctx, x, low, facts):
    """The factors n >= 0 of x's numerator that must stay inside a root of x. Where n = 0, x is 0 whatever the sign of the
    rest, so the rest gets no root of its own unless n > 0 or the rest is proved >= 0."""
    zero = [i for i, k in enumerate(low) if k and SIGNS[NAMES[i]] == "nonneg"
            and not impossible(ctx, facts, [(-G[NAMES[i]], ">=")])]
    if not zero:
        return []
    rest = F(without(x.numer, [k if i in zero else 0 for i, k in enumerate(low)])) / F(x.denom)
    return [] if impossible(ctx, facts, [(-rest, ">")]) else zero


def power(ctx, x, e, facts=()):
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
        for i in may_be_zero(ctx, x, low, facts) if sign > 0 and e > 0 else ():  # elsewhere x > 0: no factor is 0
            low[i] = 0
        for i, k in enumerate(low):
            n = NAMES[i]
            if not k or SIGNS[n] == "real":
                low[i] = 0
            elif n in ctx["relation"]:
                B, r = ctx["relation"][n]
                out *= power(ctx, B, Q(k * sign, r) * e, facts)
            elif (k * e).denominator == 1:
                out *= G[n] ** int(k * e * sign)
            else:
                rest *= G[n] ** (k * sign)
        if any(low):
            p = without(p, low)
        c = abs(p.LC)
        root = rational_root(c, q)
        if root is not None:
            out *= num(root) ** int(e * q * sign)
            p = p * (1 / c)
        rest *= F(p) ** sign
    if rest == 1:
        return out
    positive = one_sign(rest.numer) * one_sign(rest.denom) > 0 or facts and impossible(ctx, facts, [(-rest, ">=")])
    key = (rest, q, bool(positive))
    if key not in ctx["letters"]:
        n = fresh(ctx, "t" if positive else "n")
        ctx["letters"][key] = G[n]
        ctx["relation"][n], ctx["scale"][n] = (rest, q), [F(1)]
    n = next(iter(letters(ctx["letters"][key].numer)))
    if e == Q(1, q) and out not in ctx["scale"][n] and len(ctx["scale"][n]) < 3:
        ctx["scale"][n] = [*ctx["scale"][n], out]
    return reduced(ctx, out * ctx["letters"][key] ** int(e * q))


# ---------------------------------------------------------------- formulas

def evaluate(ctx, table, roots, env, facts=(), given=None, same=(), twin=None):
    """Values of the nodes. given: {node: value} used instead of the node's own formula. same: (value, letter) pairs, a
    node with that value is replaced by the letter. Raises Split when an fmin, fmax or fabs is not decided by the facts.
    With ctx["terms"] a longer value is replaced by a free letter (positive if the value is): this only makes a claim more
    general. twin: values of the same nodes at other states; where such a value got a letter and the value here is a
    constant times it, the same constant times the letter is used."""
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
            v = power(ctx, x[0], Q(1, 2), facts)
        elif op == "pow":
            v = power(ctx, x[0], table.nodes[a[1]][1], facts)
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
        if twin and i in ctx["raw"]:
            c = v / ctx["raw"][i]
            if letters(c.numer) | letters(c.denom) <= {"kk", "ss"}:
                v = c * twin[i]
        elif ctx["terms"] and op not in ("num", "var") and len(v.numer) + len(v.denom) > ctx["terms"]:
            key = (v, "value")
            if key not in ctx["letters"]:
                ctx["letters"][key] = G[fresh(ctx, "t" if one_sign(v.numer) * one_sign(v.denom) > 0 else "c")]
            ctx["raw"][i], v = v, ctx["letters"][key]
        val[i] = v
    return val


def walk(ctx, table, conds, roots, env, facts=(), given=None, same=(), close=False, cache=None, limit=128):
    """[(ctx, values, facts)] of a path, its conditions taken in order; a case that no state reaches ends at once.
    close: the conditions hold in the limit (> becomes >=). cache: shared by paths that begin with the same conditions,
    with everything else equal."""
    cache = {} if cache is None else cache

    def go(states, roots, cond=None):
        out, stack = [], list(states)
        while stack:
            c, val, f = stack.pop()
            c = {k: dict(x) if isinstance(x, dict) else x for k, x in c.items()}
            try:
                val = evaluate(c, table, roots, env, f, val, same)
            except Split as s:
                stack += [(c, val, f + [x]) for x in s.facts if not impossible(c, f, [x])]
            else:
                if cond:
                    x = compare(cond[0], val[cond[1]] - val[cond[2]])
                    f = f + [closed(x) if close else x]
                    if impossible(c, f):
                        continue
                out.append((c, val, f))
            if len(stack) + len(out) > limit:
                raise Unproved(f"more than {limit} cases of fmin, fmax and fabs")
        return out

    states = [(ctx, dict(given or {}), list(facts))]
    for k, cond in enumerate(conds):
        key = tuple(c[:3] for c in conds[:k + 1])
        if key not in cache:
            cache[key] = go(states, list(cond[1:3]), cond)
        states = cache[key]
        if not states:
            return []
    return [x for x in go(states, roots) if conds or not impossible(x[0], x[2])]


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


def compare(op, d):
    """The fact "left op right", where d = left - right."""
    sign, rel = OPS[op]
    return (d if sign > 0 else -d), rel


def closed(f):
    x, rel = f
    return (x, ">=") if rel == ">" else (F(0), "=") if rel == "!=" else f
