"""Exact normal forms for the extracted formulas, and a small positivity prover.

A value is a pair (num, den) of Laurent polynomials over atoms. An atom is a variable, a square root r with the rule
r*r = radicand, a power with a constant exponent (a free symbol, positive where it is defined), or a minimum. `fmax(a,b)` becomes a + b - fmin(a,b) and `fabs(a)` becomes a - 2 fmin(a,0). If the
numerator of a difference reduces to 0, the two sides are equal for all reals where the denominators are nonzero and
the radicands are not negative. If it does not reduce to 0 nothing follows: the normal form is not complete.
"""
from __future__ import annotations

from fractions import Fraction

from cvalues import SINGLE


class Unsupported(Exception):
    pass


class Ring:
    """Atoms with signs: 'pos', 'nonneg' or 'real'."""

    def __init__(self, signs: dict[str, str]):
        self.signs = signs
        self.atoms: list[tuple] = []  # ('var', name) | ('sqrt', frozen radicand) | ('pow', base, exponent) | ('min', a, b)
        self.rad: dict[int, dict] = {}
        self.sign: list[str] = []
        self.index: dict = {}
        self.unshown: list[str] = []  # side conditions the prover could not show

    def atom(self, key, sign) -> int:
        if key not in self.index:
            self.index[key] = len(self.atoms)
            self.atoms.append(key)
            self.sign.append(sign)
        return self.index[key]

    # polynomials: {monomial: coefficient}, monomial = sorted tuple of (atom, exponent)
    def const(self, c) -> dict:
        return {(): Fraction(c)} if c else {}

    def var(self, name) -> dict:
        return {((self.atom(("var", name), self.signs.get(name, "real")), 1),): Fraction(1)}

    def add(self, p, q, k=1) -> dict:
        out = dict(p)
        for m, c in q.items():
            s = out.get(m, 0) + k * c
            if s:
                out[m] = s
            else:
                out.pop(m, None)
        return out

    def scale(self, p, k) -> dict:
        return {m: c * k for m, c in p.items()} if k else {}

    def _mono(self, m, n) -> dict:
        e = dict(m)
        for a, k in n:
            e[a] = e.get(a, 0) + k
        extra = {(): Fraction(1)}
        for a in list(e):
            if a in self.rad and not 0 <= e[a] <= 1:
                k, e[a] = e[a] // 2, e[a] % 2
                extra = self.mul(extra, self.power(self.rad[a], k))
        key = tuple(sorted((a, k) for a, k in e.items() if k))
        return {key: Fraction(1)} if extra == {(): 1} else self.mul(extra, {key: Fraction(1)})

    def mul(self, p, q) -> dict:
        out: dict = {}
        if len(p) > len(q):
            p, q = q, p
        for m, c in p.items():
            for n, d in q.items():
                for k, e in self._mono(m, n).items():
                    s = out.get(k, 0) + c * d * e
                    if s:
                        out[k] = s
                    else:
                        out.pop(k, None)
        return out

    def power(self, p, k) -> dict:
        if k < 0:
            if len(p) != 1:
                raise Unsupported("a power of a sum in a denominator")
            (m, c), = p.items()
            p, k = {tuple((a, -e) for a, e in m): 1 / c}, -k
        out = {(): Fraction(1)}
        for _ in range(k):
            out = self.mul(out, p)
        return out

    # fractions -------------------------------------------------------------------------------------------------
    def fadd(self, x, y, k=1):
        if x[1] == y[1]:
            return self.add(x[0], y[0], k), x[1]
        return self.add(self.mul(x[0], y[1]), self.mul(y[0], x[1]), k), self.mul(x[1], y[1])

    def fmul(self, x, y):
        if x[0] == y[1]:
            return y[0], x[1]
        if y[0] == x[1]:
            return x[0], y[1]
        return self.mul(x[0], y[0]), self.mul(x[1], y[1])

    def fdiv(self, x, y):
        num, den = y
        if not num:
            raise Unsupported("division by an expression that is identically zero")
        if not self.positive(num) and not self.positive(self.scale(num, -1)):
            self.unshown.append("denominator " + self.show(num) + " is nonzero")
        if len(num) == 1:
            try:
                return self.fmul(x, (self.mul(den, self.power(num, -1)), {(): Fraction(1)}))
            except Unsupported:  # one over the root of a sum
                pass
        return self.fmul(x, (den, num))

    def plain(self, x) -> dict:
        if x[1] != {(): 1}:
            raise Unsupported("a general fraction inside sqrt, fmin, fmax or fabs")
        return x[0]

    def sqrt(self, x):
        p = self.plain(x)
        key = ("sqrt", frozenset(p.items()))
        if key not in self.index:
            pos = self.positive(p)
            if not pos and not self.nonneg(p):
                self.unshown.append("radicand " + self.show(p) + " is not negative")
            self.rad[self.atom(key, "pos" if pos else "nonneg")] = p
        return {((self.index[key], 1),): Fraction(1)}, {(): Fraction(1)}

    def pow(self, x, e: Fraction):
        """x^e for x > 0. Nothing is known about the atom but its sign: what is shown with it holds for the power too, but
        numbers that break a statement about it need not be a power and its base."""
        p = self.plain(x)
        key = ("pow", frozenset(p.items()), e)
        if key not in self.index and not self.positive(p):
            self.unshown.append("base " + self.show(p) + " is positive")
        return {((self.atom(key, "pos"), 1),): Fraction(1)}, {(): Fraction(1)}

    def fmin(self, x, y):
        p, q = self.plain(x), self.plain(y)
        if p == q or self.nonneg(self.add(q, p, -1)):
            return x
        if self.nonneg(self.add(p, q, -1)):
            return y
        a, b = sorted((tuple(sorted(p.items())), tuple(sorted(q.items()))))
        return {((self.atom(("min", a, b), "real"), 1),): Fraction(1)}, {(): Fraction(1)}

    def fmax(self, x, y):
        return self.fadd(self.fadd(x, y), self.fmin(x, y), -1)

    def of(self, table, roots, env=None) -> list:
        """Normal forms of table nodes; env gives normal forms for variables that are not plain symbols."""
        one, val = {(): Fraction(1)}, {}
        for i in table.reach(roots):
            op, *a = table.nodes[i]
            if op in ("num", "decimal"):
                val[i] = self.const(a[0]), one
            elif op == "var":
                val[i] = env[a[0]] if env and a[0] in env else (self.var(a[0]), one)
            elif op == "pow":
                val[i] = self.pow(val[a[0]], table.nodes[a[1]][1])
            elif op in SINGLE or op == "float":
                raise ValueError(f"{op} is not in the exact view")
            else:
                x = [val[j] for j in a]
                val[i] = (self.fadd(*x) if op == "+" else self.fadd(*x, -1) if op == "-" else self.fmul(*x) if op == "*"
                          else self.fdiv(*x) if op == "/" else (self.scale(x[0][0], -1), x[0][1]) if op == "neg"
                          else self.sqrt(*x) if op == "sqrt" else self.fmin(*x) if op == "fmin"
                          else self.fmax(*x) if op == "fmax"
                          else self.fmax(x[0], (self.scale(x[0][0], -1), x[0][1])))
        return [val[r] for r in roots]

    # signs -----------------------------------------------------------------------------------------------------
    def _msign(self, m, c) -> int:
        """2: positive, 1: not negative, 0: unknown."""
        if c < 0:
            return 0
        worst = 2
        for a, e in m:
            s = self.sign[a]
            if s == "pos":
                continue
            if s == "nonneg" or e % 2 == 0:
                worst = 1
            else:
                return 0
        return worst

    def positive(self, p, depth=2) -> bool:
        signs = [self._msign(m, c) for m, c in p.items()]
        if signs and all(signs) and 2 in signs:
            return True
        return depth > 0 and self._square(p, depth, True)

    def nonneg(self, p, depth=2) -> bool:
        if all(self._msign(m, c) for m, c in p.items()):
            return True
        return depth > 0 and self._square(p, depth, False)

    def _square(self, p, depth, strict) -> bool:
        """Three rules. Quadratic in t: A t^2 + B t + C with A > 0 and 4AC - B^2 >= 0. For a root r >= 0:
        X + c r with c^2 r^2 - X^2 >= 0, and X - c r with X >= 0 and X^2 - c^2 r^2 >= 0, where c >= 0."""
        test = self.positive if strict else self.nonneg
        for t in sorted({a for m in p for a, _ in m}, key=lambda a: a not in self.rad):
            part: dict[int, dict] = {}
            for m, c in p.items():
                e = dict(m).get(t, 0)
                part.setdefault(e, {})[tuple(x for x in m if x[0] != t)] = c
            if t in self.rad:
                if set(part) == {0, 1}:
                    X, c = part[0], part[1]
                    c2r = self.mul(self.mul(c, c), self.rad[t])
                    X2 = self.mul(X, X)
                    if self.nonneg(c, 0) and test(self.add(c2r, X2, -1), depth - 1):
                        return True
                    if self.nonneg(self.scale(c, -1), 0) and self.nonneg(X, depth - 1) \
                            and test(self.add(X2, c2r, -1), depth - 1):
                        return True
            elif set(part) <= {0, 1, 2} and {0, 2} <= set(part) and self.positive(part[2], 0):
                B = part.get(1, {})
                disc = self.add(self.scale(self.mul(part[2], part[0]), 4), self.mul(B, B), -1)
                if test(disc, depth - 1):
                    return True
        return False

    def show(self, p, limit=6) -> str:
        def one(m, c):
            f = [str(c)] if c != 1 or not m else []
            for a, e in m:
                key = self.atoms[a]
                name = key[1] if key[0] == "var" else f"sqrt({self.show(self.rad[a], 4)})" if key[0] == "sqrt" \
                    else f"({self.show(dict(key[1]), 4)})^({key[2]})" if key[0] == "pow" else f"min#{a}"
                f.append(name + (f"^{e}" if e != 1 else ""))
            return "*".join(f)
        terms = [one(m, c) for m, c in sorted(p.items())[:limit]]
        return " + ".join(terms) + (" + ..." if len(p) > limit else "") if p else "0"


def charpoly(ring: Ring, A: list) -> list:
    """Coefficients of det(x I - A), constant first. Expansion by rows, one value per set of columns left."""
    n, memo = len(A), {}

    def padd(p, q, k=1):
        out = [dict(c) for c in p] + [{} for _ in range(len(q) - len(p))]
        for i, c in enumerate(q):
            out[i] = ring.add(out[i], c, k)
        return out

    # rows with few entries first; the same reordering is applied to the columns, so the determinant is unchanged
    order = sorted(range(n), key=lambda i: sum(bool(e) for e in A[i]))

    def minor(k, cols):
        if k == n:
            return [{(): Fraction(1)}]
        if cols not in memo:
            i, total = order[k], []
            for s, j in enumerate(cols):
                if not A[i][j] and i != j:
                    continue
                sub = minor(k + 1, cols[:s] + cols[s + 1:])
                term = [ring.scale(ring.mul(A[i][j], c), -1) for c in sub]
                if i == j:
                    term = padd(term, [{}] + sub)
                total = padd(total, term, -1 if s % 2 else 1)
            memo[cols] = total
        return memo[cols]

    out = minor(0, tuple(order))
    return out + [{} for _ in range(n + 1 - len(out))]


def deflate(ring: Ring, p: list, r: dict):
    """(quotient, remainder) of p by (x - r)."""
    q, carry = [], {}
    for c in reversed(p):
        carry = ring.add(c, ring.mul(carry, r))
        q.append(carry)
    rem = q.pop()
    return q[::-1], rem


def product(ring: Ring, roots: list) -> list:
    p = [{(): Fraction(1)}]
    for r in roots:
        q = [{}] + p
        for i, c in enumerate(p):
            q[i] = ring.add(q[i], ring.mul(c, r), -1)
        p = q
    return p


def derivative(table, root: int, name: str) -> int:
    """d root / d name as a node. Refuses kinks."""
    d: dict[int, int] = {}
    zero, one = table.num(0), table.num(1)

    def add(op, a, b):
        if op == "*" and zero in (a, b):
            return zero
        if op == "*" and a == one:
            return b
        if op == "*" and b == one:
            return a
        if op in "+-" and b == zero:
            return a
        if op == "+" and a == zero:
            return b
        return table.add(op, a, b)

    for i in table.reach([root]):
        op, *a = table.nodes[i]
        if op in ("num", "decimal"):
            d[i] = zero
        elif op == "var":
            d[i] = one if a[0] == name else zero
        elif all(d[j] == zero for j in a):
            d[i] = zero
        elif op in "+-":
            d[i] = add(op, d[a[0]], d[a[1]])
        elif op == "*":
            d[i] = add("+", add("*", d[a[0]], a[1]), add("*", a[0], d[a[1]]))
        elif op == "/":
            top = add("-", d[a[0]], add("*", i, d[a[1]]))
            d[i] = table.add("/", top, a[1])
        elif op == "neg":
            d[i] = table.add("neg", d[a[0]])
        elif op == "sqrt":
            d[i] = table.add("/", d[a[0]], table.add("*", table.num(2), i))
        elif op == "pow":  # e x^e / x, where x > 0
            d[i] = table.add("/", add("*", table.add("*", a[1], i), d[a[0]]), a[0])
        else:
            raise Unsupported(f"the flux contains {op}, which has a kink")
    return d[root]
