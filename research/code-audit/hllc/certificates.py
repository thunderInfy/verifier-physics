"""A contradiction between polynomial inequalities in positive letters, for the cases that `empties` leaves open.

Two steps, each true for all positive numbers:

1. A letter x is eliminated. If A x + B > 0 and D - C x > 0 where A and C are polynomials with positive terms only, then
   A D + B C > 0, which has no x. An equation gives both signs. (`surfaces.infeasible` does this only for a constant A and C.)
2. One fact T > 0 is refuted: numbers c >= 0 and monomials m with

       T + c1 m1 F1 + c2 m2 F2 + ... = a polynomial with no positive term,

   where every F is a fact or a square, F >= 0. The left side is positive and the right side is not. The c are found by the
   simplex method on fractions, but this is not trusted: `refuted` adds the sum up again and looks at every term.

What it is for: gases that collide so fast that uL - aL y > 0 > uR + aR, with a shock factor y. Then uL - uR > aL y + aR, and
this drives the guessed pressure up. That no linear argument sees it is due to terms such as aL y / aR + aR / (aL y) >= 2, a
square. "Not found" says nothing, and the search is given up after WORK operations.
"""
import math
from fractions import Fraction as Q
from itertools import combinations

import reals as R

MOST = 500                                         # columns of one search
TERMS = 80                                         # a longer polynomial is not used
B = -1                                             # the right side of a row, among its unknowns
WORK = 6 * 10**6                                   # number operations of all searches for one case: counted, so that the machine does not matter


def without_letter(facts, name):
    """The facts [(polynomial, rel)] that follow without this letter, or None if it cannot be eliminated. rel is ">", ">=" or "="."""
    i, out, up, down = R.INDEX[name], [], [], []
    ring, one = R.G[name].numer.ring, (0,) * len(R.NAMES)
    for p, rel in facts:
        parts = {}
        for m, c in p.terms():
            parts.setdefault(m[i], {})[(*m[:i], 0, *m[i + 1:])] = c
        if set(parts) <= {0}:
            out.append((p, rel))
            continue
        if not set(parts) <= {0, 1}:
            continue                                # a fact left out: what follows from the others still follows
        A, B = (p.ring.from_dict(parts.get(k, {})) for k in (1, 0))
        sign = R.one_sign(A)                        # never 0 for positive letters; the sign of other letters is not known
        if not sign or not letters_positive(A):
            continue
        if sign > 0 or rel == "=":
            up.append((A * sign, B * sign, rel))    # A x + B, with A > 0
        if sign < 0 or rel == "=":
            down.append((A * sign, B * -sign if rel == "=" else B, rel))    # D - C x, with C = |A| > 0
    if R.SIGNS[name] == "pos":
        up.append((ring.from_dict({one: 1}), ring.from_dict({}), ">"))    # x > 0 itself
    for A, B, r in up:
        for C, D, s in down:
            if (r, s) == ("=", "=") and (A, B) == (C, -D):
                continue
            x = A * D + B * C
            if x and len(x) <= TERMS:
                out.append((R.polynomial(R.F(x)), ">" if ">" in (r, s) else "=" if r == s == "=" else ">="))
    return list(dict.fromkeys(out))


def letters_positive(p):
    return all(R.SIGNS[n] == "pos" for n in R.letters(p))


def fits(p, others):
    """[(monomial, fact)]: the products of the other facts that share a monomial with p, at most MOST, those with more of them first."""
    want, out = set(p.monoms()), {}
    for q, rel in others:
        for a in q.monoms():
            for b in p.monoms():
                m = tuple(x - y for x, y in zip(b, a))
                if min(m) >= 0:
                    out[m, q] = sum(tuple(x + y for x, y in zip(m, c)) in want for c in q.monoms())
    return [k for k, _ in sorted(out.items(), key=lambda x: -x[1])][:MOST]


def times(p, m):
    return {tuple(x + y for x, y in zip(m, a)): Q(int(c.numerator), int(c.denominator)) for a, c in p.terms()}


def refuted(p, strict, others, left=None):
    """p > 0 (strict) or p >= 0 contradicts the other facts (polynomial, rel) with rel ">=" or ">", all letters positive."""
    zero = (0,) * len(R.NAMES)
    columns = fits(p, others)
    rows = {}
    for j, (m, q) in enumerate(columns):
        for a, c in times(q, m).items():
            rows.setdefault(a, {})[j] = c
    start = times(p, zero)
    for a in start:
        rows.setdefault(a, {})
    c = simplex([(row, -start.get(a, Q(0))) for a, row in rows.items()], len(columns), left)
    if c is None:
        return False
    total, sure = dict(start), strict
    kinds = dict(others)
    for j, x in c.items():
        if x < 0:
            return False
        m, q = columns[j]
        sure |= x > 0 and kinds[q] == ">"
        for a, y in times(q, m).items():
            total[a] = total.get(a, Q(0)) + x * y
    rest = [x for x in total.values() if x]
    return all(x < 0 for x in rest) and (bool(rest) or sure)


def simplex(rows, n, left=None):
    """{j: x} with x >= 0 and sum of row[j] x_j <= b for every (row, b), or None. One extra unknown is subtracted from every row
    and made 0, by the smallest-index rule. left: [the operations left], counted down; None after the last.
    A row is an equation in whole numbers, {unknown: number, B: right side}; only positive factors are divided out."""
    left = [WORK] if left is None else left
    k = len(rows)
    # unknowns: 0..n-1, the slacks n..n+k-1, the extra one n+k
    T = []
    for i, (row, b) in enumerate(rows):
        d = math.lcm(*(Q(c).denominator for c in (*row.values(), b)))
        T.append({**{j: int(c * d) for j, c in row.items() if c}, n + i: d, n + k: -d, B: int(b * d)})
    base = [n + i for i in range(k)]
    worst = min(range(k), key=lambda i: rows[i][1]) if k else None
    if worst is None or rows[worst][1] >= 0:
        return {}
    goal = {n + k: 1}                               # to be made small

    def pivot(i, j):
        nonlocal goal
        if T[i][j] < 0:
            T[i] = {x: -c for x, c in T[i].items()}
        base[i], row = j, T[i]
        size = len(row) * (1 + max(c.bit_length() for c in row.values()) // 64)
        for h in range(k):
            if h != i and T[h].get(j):
                T[h] = less(T[h], row, j)
                left[0] -= size
        if goal.get(j):
            goal = less(goal, row, j)

    def solution():
        return {j: Q(row[B], row[j]) for j, row in zip(base, T) if j < n and row.get(B)}
    pivot(worst, n + k)
    while left[0] > 0:
        if n + k not in base:
            return solution()
        j = min((x for x, c in goal.items() if c < 0 and x != B), default=None)
        if j is None:
            return None if T[base.index(n + k)].get(B) else solution()
        ratios = [(Q(T[i].get(B, 0), c), base[i] != n + k, base[i], i) for i in range(k) if (c := T[i].get(j, 0)) > 0]
        if not ratios:
            return None
        pivot(min(ratios)[3], j)
    return None


def less(a, b, j):
    """The row a without the unknown j, which b has with a positive number: a positive multiple of a, less a multiple of b."""
    f, d = a[j], b[j]
    g = math.gcd(f, d)
    f, d = f // g, d // g
    out = {x: c * d for x, c in a.items()}
    for x, c in b.items():
        v = out.get(x, 0) - f * c
        if v:
            out[x] = v
        else:
            out.pop(x, None)
    g = math.gcd(*out.values())
    return {x: c // g for x, c in out.items()} if g > 1 else out


def contradiction(facts, relation, names):
    """facts: [(x, rel)] of `reals`; relation: {letter: (B, q)}, letter^q = B; names: the letters to eliminate, in order."""
    known = [(R.polynomial(x), rel) for x, rel in facts if rel in (">", ">=", "=")]
    for n, (B, q) in relation.items():
        x = R.G[n] ** q - B
        known.append((x.numer, "="))
    for name in names:
        known = without_letter(known, name)
    known = [(p, rel) for p, rel in known if p and letters_positive(p)]
    both = [(p, rel) for p, rel in known if rel != "="] + [(p * s, ">=") for p, rel in known if rel == "=" for s in (1, -1)]
    if any(R.one_sign(p) < 0 for p, _ in both):
        return True
    both = [(p, rel) for p, rel in dict(both).items() if R.one_sign(p) <= 0]
    squares = {}
    for p, _ in both:                               # of the difference of two terms of a short fact, such as aL y and aR
        if len(p) <= 4:
            for a, b in combinations(p.monoms(), 2):
                squares[R.polynomial((R.F(p.ring.from_dict({a: 1})) - R.F(p.ring.from_dict({b: 1})))**2)] = ">="
    left = [WORK]
    return any(refuted(p, rel == ">", [(q, r) for q, r in (*both, *squares.items()) if q != p], left) for p, rel in both)
