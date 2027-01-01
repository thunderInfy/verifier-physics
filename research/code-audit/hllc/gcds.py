"""The greatest common factor of two polynomials over the integers, for the field of `reals.py`: sympy's answer, sooner.

Sympy evaluates one letter after the other at an integer so large that the factor can be read off again. Every letter
makes the numbers longer by a multiple of their length, also a letter that the factor does not contain. With eight letters
one gcd took over 40 s. So such letters are taken out first:

- a letter that only one of the two has is not in a common factor h;
- neither is a letter x if, with numbers for all other letters, modulo the prime P, the two have a gcd of degree 0 in x,
  while their leading coefficients in x do not become 0. For the leading coefficient of h divides that of f, so it does not
  become 0 either: h keeps its degree in x, divides both images, and so has degree 0.

If h has none of the letters U, h divides f exactly if it divides every coefficient of f as a polynomial in U. So the gcd is
that of all these coefficients, which are small. The numbers for the letters are fixed: luck decides the time, never the
answer. If nothing can be taken out, sympy's method is used, on a ring that has only the letters at hand.

Why no result can change: the gcd is unique up to its sign, which is taken as sympy does (the leading coefficient is
positive), and so are the quotients, which are all that the field keeps (`cancel`). They are made by the same division, so
that even their terms come in the same order, unless sympy's first number was unlucky and it read a quotient off instead.
One thing can differ: where sympy's method gave up (HeuristicGCDFailed), there may be an answer now.

Importing this file replaces sympy's gcd over the integers for every user in the same process, not only for `reals.py`. They get
the same answers, and an answer where sympy gave up.
"""
import random

from sympy.polys.heuristicgcd import heugcd
from sympy.polys.rings import PolyElement

P = 2**31 - 1
_numbers = random.Random(1)
POWERS = []                     # for letter i: (x^0, x^1, ...), (x^0, x^-1, ...) modulo P


def powers(i, n):
    """The powers of the number for letter i up to n, and those of its inverse."""
    while len(POWERS) <= i:
        x = _numbers.randrange(2, P - 1)
        POWERS.append(([1, x], [1, pow(x, -1, P)]))
    for p in POWERS[i]:
        while len(p) <= n:
            p.append(p[-1] * p[1] % P)
    return POWERS[i]


def degrees(p):
    """{letter: its degree in p}, for the letters that p has."""
    top = [max(e) for e in zip(*p)]
    return {i: e for i, e in enumerate(top) if e}


def images(p, letters, has):
    """For each of the letters x: the coefficients of p in x modulo P, the highest power first, with numbers for the others."""
    at = [(i, *powers(i, n)) for i, n in has.items()]
    back = {i: q for i, _, q in at}
    out = {i: [0] * (has[i] + 1) for i in letters}
    for m, c in p.items():
        v = int(c) % P
        for i, q, _ in at:
            if m[i]:
                v = v * q[m[i]] % P
        for i, row in out.items():
            row[has[i] - m[i]] += v * back[i][m[i]] % P
    return {i: [c % P for c in row] for i, row in out.items()}


def degree(a, b):
    """The degree of the gcd modulo P. a, b: coefficients, the highest power first, the first one not 0."""
    while b:
        inverse, a = pow(b[0], -1, P), list(a)
        for k in range(len(a) - len(b) + 1):
            if q := a[k] * inverse % P:
                for j, c in enumerate(b):
                    a[k + j] = (a[k + j] - q * c) % P
        rest = a[max(0, len(a) - len(b) + 1):]
        a, b = b, rest[next((k for k, c in enumerate(rest) if c), len(rest)):]
    return len(a) - 1


def not_in(f, g, of_f, of_g):
    """Letters that are shown not to be in a common factor of f and g."""
    both = [i for i in of_f if i in of_g]
    a, b = images(f, both, of_f), images(g, both, of_g)
    return {i for i in (*of_f, *of_g) if i not in a or a[i][0] and b[i][0] and degree(a[i], b[i]) == 0}


def coefficients(p, letters):
    """The coefficients of p as a polynomial in these letters."""
    out = {}
    for m, c in p.items():
        u = tuple(m[i] for i in letters)
        out.setdefault(u, {})[tuple(0 if i in letters else e for i, e in enumerate(m))] = c
    return [p.ring.from_dict(x) for x in out.values()]


def common(f, g):
    """The gcd of f and g, up to a number. Neither is 0."""
    if len(f) == 1 or len(g) == 1:
        return f._gcd_monom(g)[0] if len(f) == 1 else g._gcd_monom(f)[0]
    of_f, of_g = degrees(f), degrees(g)
    out = not_in(f, g, of_f, of_g)
    if not out:
        return small(f, g, sorted(of_f))
    if len(out) == len({**of_f, **of_g}):
        return f.ring.one
    parts = sorted(coefficients(f, out) + coefficients(g, out), key=len)
    h = parts[0]
    for p in parts[1:]:
        if h.is_ground:
            break
        h = common(h, p)
    return h


def small(f, g, letters):
    """Sympy's method, on the ring of these letters."""
    ring = f.ring
    if len(letters) == ring.ngens:
        return heugcd(f, g)[0]
    less = ring.clone(symbols=[ring.symbols[i] for i in letters])
    h = heugcd(*(less.from_dict({tuple(m[i] for i in letters): c for m, c in p.items()}) for p in (f, g)))[0]
    out = {}
    for m, c in h.items():
        long = [0] * ring.ngens
        for i, e in zip(letters, m):
            long[i] = e
        out[tuple(long)] = c
    return ring.from_dict(out)


def cofactors(f, g):
    """(h, f/h, g/h) for two polynomials over the integers that are not 0, as `heugcd` gives it."""
    number, f, g = f.extract_ground(g)
    h = common(f, g).primitive()[1]
    if h.LC < 0:
        h = -h
    (a, r), (b, s) = f.div(h), g.div(h)
    if r or s:
        raise ArithmeticError("the common factor does not divide")
    return h.mul_ground(number), a, b


# For every user of sympy in this process. Where sympy gave up (HeuristicGCDFailed) there can now be an answer.
PolyElement._gcd_ZZ = cofactors
