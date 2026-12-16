"""Check PhysVerify scheme statements against a spec or a reference.

python3 b1.py BUNDLE [--reference REFDIR] [--out FILE]

Writes UTF-8 review JSON (units in tag order with encoding, meaning, verdict,
source-localized issues and notes, followed by overall_notes). Only the claim
kind in the header and the definitions in part 1 are read from a Lean file.

The parser handles the statement subset, not arbitrary Lean elaboration.
It normalizes binders by scope and position, notation and namespaces, stencil
and component accesses, beta substitution, rational ring arithmetic, powers,
inverses, absolute values, square roots of squares, extrema and common
conditionals. Premise comparison is directional, using inequalities in
polynomial monomials and reversing the implication for refutations. It does
not use behavior of the scheme to fill in missing cases. Plain mode expands
the flux at both faces, differentiates the PDE and entropy data as needed,
and uses the conventions of the supplied Scheme definitions and excerpts.

The excerpts do not give a general flag for the outcome of a claim. In
plain mode a named claim is taken as affirmative unless a counterexample
is found. This is incomplete, especially for nonlinear refutations. The
checker is not a proof assistant. Algebraic identities beyond the supported
normalizations, unusual system schemas and implicit side conditions can
require human review. Reference mode obtains polarity and domains directly
from the supplied statements.

All twelve supplied examples give the expected verdict and issue site in
both modes. Two runs in each mode produced byte-identical JSON.
"""
import argparse
from dataclasses import dataclass, field
from fractions import Fraction as F
from itertools import permutations, product
import json
import math
from pathlib import Path
import re
import sys


class Unknown(Exception):
    pass


@dataclass(frozen=True)
class Binder:
    name: str
    typ: str = ""
    raw: str = ""
    quant: str = "∀"
    src: str = ""


class T:
    """Expression with the original (unwrapped) source spelling, if any."""
    __slots__ = ("op", "args", "val", "s")

    def __init__(self, op, *args, val="", s=""):
        self.op, self.args, self.val, self.s = op, args, val, s

    def withargs(self, args):
        return T(self.op, *args, val=self.val, s=self.s)

    def __str__(self):
        if self.s:
            return self.s
        if self.op in ("v", "n"):
            return str(self.val)
        if self.op in INFIX:
            return "(" + (" " + self.op + " ").join(map(str, self.args)) + ")"
        return self.op + "(" + ", ".join(map(str, self.args)) + ")"


def V(name, source=""):
    return T("v", val=name, s=source)


def N(n, source=""):
    return T("n", val=F(n), s=source)


def walk(t):
    yield t
    for a in t.args:
        yield from walk(a)


def variables(t):
    return {a.val for a in walk(t) if a.op == "v"}


def subst(t, env):
    if t.op == "v" and t.val in env:
        return env[t.val]
    if not t.args:
        return t
    args = tuple(subst(a, env) for a in t.args)
    return t if args == t.args else T(t.op, *args, val=t.val)


def split(t, op="∧"):
    if t.op != op:
        return [t]
    return [b for a in t.args for b in split(a, op)]


def join(items, op="∧"):
    if not items:
        return T("True")
    a = items[-1]
    for x in reversed(items[:-1]):
        a = T(op, x, a)
    return a


LEX = re.compile(r"\s+|--[^\n]*|:=|=>|->|<=|>=|!=|==|\*\*|⁻¹|/\\|\\/|"
                 r"\d+(?:\.\d+)?(?:[eE][+-]?\d+)?|"
                 r"[^\W\d][\w'₀-₉]*(?:\.[\w'₀-₉]+)*|[^\s]")
ALIASES = {"<=": "≤", ">=": "≥", "!=": "≠", "==": "=", "->": "→",
           "**": "^", "−": "-", "·": "*", "×": "*", "⟹": "→",
           "forall": "∀", "exists": "∃", "λ": "fun", "↦": "=>",
           "/\\": "∧", "\\/": "∨", "and": "∧", "or": "∨"}
CMP = ("=", "≠", "<", ">", "≤", "≥")
INFIX = {"→": 5, "↔": 6, "∨": 10, "∧": 15, **dict.fromkeys(CMP, 25),
         "∈": 25, "+": 40, "-": 40, "*": 50, "/": 50, "^": 70}
NAMES = {"Real": "ℝ", "Rat": "ℚ", "Nat": "ℕ", "Int": "ℤ"}
PRED = {"NonnegComb", "MonotoneVec", "LocalMaxPrinciple", "TVD",
        "MonotoneOn3", "Conserves"}
FUN = {"abs", "min", "max", "minmod", "sqrt", "ite", "inv", "sq",
       "Icc", "Ico", "Ioc", "Ioo", "Ici", "Iic", "Ioi", "Iio"}


def short(x):
    return x.rsplit(".", 1)[-1]


def identifier(x):
    return x and (x[0].isalpha() or x[0] == "_") and x not in (
        "then", "else", "in", "fun", "if", "let")


def type_key(s):
    s = re.sub(r"\b(Real|Rat|Nat|Int)\b", lambda m: NAMES[m[0]], s)
    return re.sub(r"[\s()]", "", s.replace("->", "→"))


class Parser:
    def __init__(self, source, spec=False):
        self.source = source
        self.spec = spec
        self.tokens = [(ALIASES.get(m[0], m[0]), m.start(), m.end())
                       for m in LEX.finditer(source)
                       if not m[0].isspace() and not m[0].startswith("--")]
        self.tokens.append(("", len(source), len(source)))
        self.i = 0
        self.bar = 0

    @property
    def tok(self):
        return self.tokens[self.i][0]

    def take(self, wanted=None):
        x = self.tok
        if not x or (wanted is not None and wanted != x):
            raise Unknown(f"Expected {wanted or 'a term'}, found {x or 'end of input'} at character {self.tokens[self.i][1]}.")
        self.i += 1
        return x

    def eat(self, x):
        if self.tok == x:
            self.i += 1
            return True
        return False

    def span(self, i):
        return self.source[self.tokens[i][1]:self.tokens[self.i-1][2]]

    def parse(self):
        a = self.expr()
        if self.tok:
            raise Unknown(f"Unparsed token {self.tok} at character {self.tokens[self.i][1]}.")
        return a

    def until(self, stops):
        start = self.i
        depth = 0
        while depth or self.tok not in stops:
            x = self.take()
            depth += (x == "(") - (x == ")")
        return self.span(start) if self.i > start else ""

    def bind(self, q, start):
        end = "=>" if q == "fun" else ","
        bs, guards = [], []
        while self.tok != end:
            i = self.i
            close = {"(": ")", "{": "}", "⦃": "⦄", "[": "]"}.get(self.tok)
            if close:
                self.take()
            names = []
            while identifier(self.tok):
                names.append(self.take())
            if not names:
                raise Unknown("Cannot read binder near " + self.tok)
            raw = ""
            if self.eat(":"):
                raw = self.until({close or end})
            elif self.tok in CMP or self.tok == "∈":
                rel = self.take()
                rhs = self.expr()
                for name in names:
                    guards.append(T(rel, V(name, name), rhs, s=self.span(i)))
            if close:
                self.take(close)
            for name in names:
                bs.append(Binder(name, type_key(raw), raw, q, self.span(i)))
        self.take(end)
        a = self.expr()
        for g in reversed(guards):
            a = T("∧" if q == "∃" else "→", g, a, s=self.span(start))
        return T(q, a, val=tuple(bs), s=self.span(start))

    def expr(self, prec=0):
        i = self.i
        x = self.take()
        if x in ("∀", "∃", "fun"):
            a = self.bind(x, i)
        elif x == "let":
            name = self.take()
            if self.eat(":"):
                self.until({":="})
            self.take(":=")
            v = self.expr()
            if not self.eat("in"):
                self.take(";")
            a = T("let", v, self.expr(), val=name, s=self.span(i))
        elif x == "if":
            c = self.expr()
            self.take("then")
            v = self.expr()
            self.take("else")
            a = T("if", c, v, self.expr(), s=self.span(i))
        elif x == "(":
            a = self.expr()
            if self.eat(":"):
                self.until({")"})
            self.take(")")
        elif x in ("-", "+", "¬", "√", "↑"):
            b = self.expr({"¬": 20, "√": 80, "↑": 80}.get(x, 65))
            a = b if x in ("+", "↑") else T({"-": "neg", "√": "sqrt"}.get(x, x), b, s=self.span(i))
        elif x == "|":
            self.bar += 1
            v = self.expr()
            self.take("|")
            self.bar -= 1
            a = T("abs", v, s=self.span(i))
        elif x[0].isdigit():
            if "e" in x.lower() and abs(int(x.lower().split("e")[1])) > 1000:
                raise Unknown("Numeral too large.")
            a = N(x, self.span(i))
        elif identifier(x):
            a = V(x, self.span(i))
            if self.spec and self.eat("("):
                args = [self.expr()]
                while self.eat(","):
                    args.append(self.expr())
                self.take(")")
                a = T("app", a, *args, s=self.span(i))
        else:
            raise Unknown("Unsupported expression beginning with " + x)
        while True:
            x = self.tok
            if x == "⁻¹" and prec <= 85:
                self.take()
                a = T("inv", a, s=self.span(i))
            elif x in INFIX and INFIX[x] >= prec:
                self.take()
                b = self.expr(INFIX[x] + (x not in ("^", "→", "∧", "∨")))
                a = T(x, a, b, s=self.span(i))
            elif not self.spec and prec <= 90 and (
                    x in ("(", "↑", "√") or identifier(x) or
                    (x and x[0].isdigit()) or (x == "|" and not self.bar)):
                b = self.expr(91)
                args = a.args if a.op == "app" else (a,)
                a = T("app", *args, b, s=self.span(i))
            else:
                break
        return a


STENCIL = ("um2", "um1", "u0", "up1", "up2")


def vector(prefix, n):
    if n < 1 or n > 256:
        raise Unknown("Unsupported state dimension.")
    return tuple(f"{prefix}.{k}" for k in range(n))


def dimension(typ):
    m = re.fullmatch(r"Fin(\d+)→[ℝℚℕℤ]", typ)
    return int(m[1]) if m else None


def lower(t, env):
    """Resolve variables and applications after assigning semantic binder roles."""
    if t.op == "v":
        if t.val in env:
            name = env[t.val]
            if isinstance(name, T):
                return name
            if isinstance(name, tuple):
                raise Unknown("Expected an index on " + t.val)
            return V(name, t.s)
        if t.val in ("True", "False"):
            return T(t.val, s=t.s)
        return t
    if t.op == "let":
        return lower(t.args[1], {**env, t.val: lower(t.args[0], env)})
    if t.op == "app":
        f, *args = t.args
        if f.op == "fun" and len(f.val) == len(args):
            vs = [env[a.val] if a.op == "v" and a.val in env else lower(a, env) for a in args]
            return lower(f.args[0], {**env, **{b.name: v for b, v in zip(f.val, vs)}})
        vs = [lower(a, env) for a in args]
        if f.op != "v":
            raise Unknown("Unsupported function application.")
        entry = env.get(f.val)
        if isinstance(entry, (tuple,str)) and len(vs) == 1:
            k = vs[0]
            if k.op != "n" or k.val.denominator != 1:
                raise Unknown("Expected a constant Fin index.")
            name = entry[int(k.val) % len(entry)] if isinstance(entry,tuple) else f"{entry}.{int(k.val)}"
            return T("v", k, val=name, s=t.s)
        name = short(f.val)
        if name not in FUN:
            raise Unknown("Unknown function " + f.val)
        if name == "sq":
            return T("^", *vs, N(2), s=t.s)
        return T("if" if name == "ite" else name, *vs, s=t.s)
    if t.op == "∈":
        x, interval = (lower(a, env) for a in t.args)
        if not re.fullmatch("I([oc]{2}|[oi]i|i[oc]|ci)", interval.op):
            raise Unknown("Unsupported domain membership.")
        l, r = interval.op[1:]
        bounds = []
        if l != "i":
            bounds.append(T("≤" if l == "c" else "<", interval.args[0], x, s=t.s))
        if r != "i":
            bounds.append(T("≤" if r == "c" else "<", x, interval.args[-1], s=t.s))
        return join(bounds)
    return t.withargs(lower(a, env) for a in t.args)


def formula(s):
    return lower(Parser(str(s), True).parse(), {})


# A polynomial is a sorted tuple of (monomial, coefficient). Non-polynomial
# operations are atoms with canonical polynomials as their arguments.
ZERO = ()
ONE = (((), F(1)),)


def const(c):
    return (((), F(c)),) if c else ZERO


def number(p):
    if not p:
        return F(0)
    if len(p) == 1 and not p[0][0]:
        return p[0][1]
    return None


def atom(*a):
    return (((a,), F(1)),)


def collect(terms):
    d = {}
    for m, c in terms:
        d[m] = d.get(m, 0) + c
    if len(d) > 4000:
        raise Unknown("Polynomial expansion exceeded the term limit.")
    return tuple((k, d[k]) for k in sorted(d) if d[k])


def scale(p, c):
    return tuple((m, v*c) for m, v in p) if c else ZERO


def add(p, q):
    return collect(p + q) if p and q else p or q


def sub(p, q):
    return add(p, scale(q, -1))


def unit(p, signed=False):
    if not p:
        return p
    c = p[0][1]
    return scale(p, 1 / (c if signed else abs(c)))


def root_num(x):
    if x >= 0:
        a, b = math.isqrt(x.numerator), math.isqrt(x.denominator)
        if a*a == x.numerator and b*b == x.denominator:
            return F(a, b)
    return None


def opposite(r):
    return {"<": "≥", "≤": ">", "=": "≠", "≠": "=", ">": "≤", "≥": "<"}[r]


def reverse(r):
    return {"<": ">", ">": "<", "≤": "≥", "≥": "≤", "=": "=", "≠": "≠"}[r]


class Algebra:
    def __init__(self):
        self.memo = {}
        self.positive = set()
        self.nonzero = set()

    def sign_known(self, p, strict=False):
        if not p:
            return not strict
        if unit(p) in self.positive:
            return True
        some = False
        for m, c in p:
            if c < 0:
                return False
            pos = True
            for a in sorted(set(m)):
                if atom(*a) in self.positive:
                    continue
                if a[0] == "inv" and a[1] in self.positive:
                    continue
                if m.count(a) % 2 and a[0] not in ("abs", "sqrt"):
                    return False
                pos = False
            some |= pos
        return some or not strict

    def nz(self, p):
        return (unit(p, True) in self.nonzero or self.sign_known(p, True)
                or self.sign_known(scale(p, -1), True))

    def assume(self, premises):
        for h in premises:
            if h.op in ("<", ">", "≠"):
                a, b = h.args
                p = sub(self.poly(a), self.poly(b))
                if p:
                    self.nonzero.add(unit(p, True))
                    if h.op != "≠":
                        self.positive.add(unit(scale(p, -1) if h.op == "<" else p))
        self.memo.clear()

    def mul(self, p, q):
        if not p or not q:
            return ZERO
        if number(p) is not None:
            return scale(q, number(p))
        if number(q) is not None:
            return scale(p, number(q))
        if len(p)*len(q) > 40000:
            raise Unknown("Product too large for exact expansion.")
        out = []
        for m, c in p:
            for n, d in q:
                factors = sorted(m+n)
                rest = ONE
                for a in sorted(set(factors)):
                    if a[0] == "inv":
                        den = a[1]
                        if len(den) == 1 and len(den[0][0]) == 1 and self.nz(den):
                            x = den[0][0][0]
                            while x in factors and a in factors:
                                factors.remove(x)
                                factors.remove(a)
                    if a[0] == "abs" or (a[0] == "sqrt" and self.sign_known(a[1])):
                        while factors.count(a) >= 2:
                            factors.remove(a)
                            factors.remove(a)
                            rest = self.mul(rest, a[1])
                            if a[0] == "abs":
                                rest = self.mul(rest, a[1])
                out.extend((tuple(sorted(tuple(factors)+r)), c*d*e) for r, e in rest)
        return collect(out)

    def power(self, p, k):
        if abs(k) > 128:
            raise Unknown("Unsupported large power.")
        if k < 0:
            return self.power(self.inv(p), -k)
        v = ONE
        while k:
            if k % 2:
                v = self.mul(v, p)
            k //= 2
            if k:
                p = self.mul(p, p)
        return v

    def inv(self, p):
        if not p:
            return ZERO
        if len(p) == 1:
            m, c = p[0]
            r = const(1/c)
            for a in m:
                r = self.mul(r, a[1] if a[0] == "inv" else atom("inv", atom(*a)))
            return r
        return scale(atom("inv", unit(p, True)), 1/p[0][1])

    def absolute(self, p):
        if self.sign_known(p):
            return p
        if self.sign_known(scale(p, -1)):
            return scale(p, -1)
        if len(p) == 1 and len(p[0][0]) > 1:
            r = const(abs(p[0][1]))
            for a in p[0][0]:
                r = self.mul(r, self.absolute(atom(*a)))
            return r
        return scale(atom("abs", unit(p, True)), abs(p[0][1]))

    def extrema(self, a, b, maximum):
        d = self.absolute(sub(a, b))
        return scale(add(add(a, b), d if maximum else scale(d, -1)), F(1, 2))

    def minmod(self, a, b):
        return add(self.extrema(ZERO, self.extrema(a, b, False), True),
                   self.extrema(ZERO, self.extrema(a, b, True), False))

    def limited(self, guard, yes, no):
        # Select the smaller magnitude when a and b have the same sign.
        if guard.op not in ("<","≤",">","≥"):
            return None
        l,r = guard.args
        if guard.op in (">","≥"):
            l,r = r,l
        if self.poly(r) == ZERO:
            l,r,yes,no = r,l,no,yes
        if self.poly(l) or self.poly(no) or yes.op != "if":
            return None
        cond,x,y = yes.args
        if cond.op not in ("<","≤",">","≥"):
            return None
        u,v = cond.args
        if cond.op in (">","≥"):
            u,v = v,u
        a,b = self.poly(x),self.poly(y)
        if (self.poly(r) == self.mul(a,b) and self.poly(u) == self.absolute(a)
                and self.poly(v) == self.absolute(b)):
            return self.minmod(a,b)
        return None

    def poly(self, t):
        if t not in self.memo:
            self.memo[t] = self.compute(t)
        return self.memo[t]

    def compute(self, t):
        op = t.op
        if op == "v":
            return atom("v", t.val)
        if op == "n":
            return const(t.val)
        if op == "if":
            c, y, n = t.args
            mm = self.limited(c,y,n)
            if mm is not None:
                return mm
            if c.op not in CMP:
                raise Unknown("Unsupported condition in an if expression.")
            a, b = (self.poly(x) for x in c.args)
            p, q = self.poly(y), self.poly(n)
            if p == q:
                return p
            if c.op in ("≥", ">"):
                a, b = b, a
            if c.op not in ("=", "≠"):
                if (p, q) == (a, b) or (p, q) == (b, a):
                    return self.extrema(a, b, p == b)
                if sub(p, q) == scale(sub(a, b), 2):
                    return scale(sub(add(p, q), self.absolute(sub(p, q))), F(1,2))
                if sub(q, p) == scale(sub(a, b), 2):
                    return self.extrema(p, q, True)
                if self.sign_known(sub(b, a), c.op in ("<", ">")):
                    return p
                if self.sign_known(sub(a, b), c.op in ("≤", "≥")):
                    return q
            rel = reverse(c.op) if c.op in ("≥", ">") else c.op
            d = unit(sub(a, b))
            return min(atom("if", rel, d, p, q),
                       atom("if", reverse(opposite(rel)), scale(d, -1), q, p))
        ps = [self.poly(a) for a in t.args]
        if not ps:
            raise Unknown("Unknown real term " + op)
        a = ps[0]
        if op == "neg":
            return scale(a, -1)
        if op == "inv":
            return self.inv(a)
        if op == "abs":
            return self.absolute(a)
        if op == "sqrt":
            x = t.args[0]
            if x.op == "^":
                k = number(self.poly(x.args[1]))
                if k is not None and k.denominator == 1 and k % 2 == 0:
                    return self.absolute(self.power(self.poly(x.args[0]), int(k/2)))
            if len(a) == 1:
                m, c = a[0]
                r = root_num(c)
                if r is not None and m[::2] == m[1::2]:
                    return self.absolute(((m[::2], r),))
            if not a:
                return ZERO
            return atom("sqrt", a)
        if len(ps) != 2:
            raise Unknown("Unsupported arithmetic operator " + op)
        b = ps[1]
        if op == "+":
            return add(a, b)
        if op == "-":
            return sub(a, b)
        if op == "*":
            return self.mul(a, b)
        if op == "/":
            return self.mul(a, self.inv(b))
        if op == "^":
            k = number(b)
            if k is not None and k.denominator == 1:
                return self.power(a, int(k))
            if k == F(1, 2):
                return self.poly(T("sqrt", t.args[0]))
        if op in ("min", "max"):
            return self.extrema(a, b, op == "max")
        if op == "minmod":
            return self.minmod(a,b)
        raise Unknown("Unsupported arithmetic operator " + op)


# Constraints are p >= 0 (strict flag False) or p > 0 (True).
def constraints(t, alg):
    if t.op == "True":
        return []
    if t.op == "False":
        return [(scale(ONE, -1), False)]
    if t.op == "∧":
        return [c for a in t.args for c in constraints(a, alg)]
    if t.op == "¬" and t.args[0].op in CMP:
        return constraints(T(opposite(t.args[0].op), *t.args[0].args), alg)
    if t.op not in CMP:
        raise Unknown("Unsupported premise " + str(t)[:100])
    a, b = t.args
    if t.op in ("<", "≤"):
        a, b = b, a
    p = sub(alg.poly(a), alg.poly(b))
    if t.op == "=":
        return [(unit(p), False), (unit(scale(p, -1)), False)]
    if t.op == "≠":
        return [(unit(alg.mul(p, p)), True)]
    strict = t.op in ("<", ">")
    # Clear a positive denominator, e.g. |u| <= c / lam.
    for x in sorted({v for m, c in p for v in m if v[0] == "inv"}):
        if alg.sign_known(x[1], True):
            p = alg.mul(p, x[1])
    # Linearize upper bounds on absolute values, including lam * |u|.
    pending, done = [p], []
    while pending:
        p = pending.pop()
        for m, c in p:
            v = next((x for x in m if x[0] == "abs"), None)
            if v and c < 0:
                w = list(m)
                w.remove(v)
                factor = ((tuple(w), -c),)
                if alg.sign_known(factor):
                    r = sub(p, ((m, c),))
                    d = alg.mul(factor, v[1])
                    pending.extend([add(r, d), sub(r, d)])
                    break
        else:
            done.append((unit(p), strict))
        if len(pending)+len(done) > 100:
            raise Unknown("Too many absolute value branches.")
    return done


def impossible(rows):
    """Fourier-Motzkin elimination over the monomials. Strictness is exact."""
    def reduce_rows(xs):
        d = {}
        for p, strict in xs:
            n = number(p)
            if n is not None:
                if n < 0 or (strict and n == 0):
                    return None
                continue
            p = unit(p)
            d[p] = d.get(p, False) or strict
        return sorted(d.items())
    rows = reduce_rows(rows)
    while rows:
        counts = {}
        for p, strict in rows:
            for m, c in p:
                if m:
                    counts.setdefault(m, [0, 0])[c > 0] += 1
        x = min(sorted(counts), key=lambda m: math.prod(counts[m]))
        pos, neg, keep = [], [], []
        for p, s in rows:
            c = dict(p).get(x, 0)
            if c:
                (pos if c > 0 else neg).append((scale(p, 1/abs(c)), s))
            else:
                keep.append((p, s))
        if len(pos)*len(neg) > 1500:
            raise Unknown("Too many constraints to eliminate.")
        rows = reduce_rows(keep + [(add(a,b), i or j) for a,i in pos for b,j in neg])
    return rows is None


def implied(rows, goal, alg):
    p, strict = goal
    if (p, strict) in rows or (p, True) in rows or alg.sign_known(p, strict):
        return True
    if strict:
        for r, s in rows:
            if s and unit(alg.mul(r, r)) == p:
                return True
    return impossible(rows + [(scale(p, -1), not strict)])


def missing(given, required):
    """Return required terms not covered by given, never presuppose a goal."""
    alg = Algebra()
    flat = [x for t in given for x in split(t)]
    base = [c for h in flat for c in constraints(h, alg)]
    alg.assume(flat)
    rows = base + [c for h in flat for c in constraints(h, alg)]
    return [h for h in required if not all(implied(rows, c, alg) for c in constraints(h, alg))]


@dataclass
class Outer:
    text: str
    neg: bool
    params: list
    hyps: list
    body: T


@dataclass
class Clause:
    pred: str
    exprs: list
    domain: T = None
    term: T = None
    types: tuple = ()


@dataclass
class Model:
    neg: bool
    params: list
    hyps: list
    clauses: list
    names: list = field(default_factory=list)
    text: str = ""


def outer(text):
    t = Parser(text).parse()
    neg = False
    while t.op == "¬":
        neg = not neg
        t = t.args[0]
    params, hyps = [], []
    while t.op in ("∀", "∃", "→"):
        if t.op == "→":
            hyps.extend(split(t.args[0]))
            t = t.args[1]
        else:
            for b in t.val:
                if b.raw and any(c in b.raw for c in "<>≤≥=≠∧"):
                    hyps.extend(split(Parser(b.raw).parse()))
                else:
                    params.append(b)
            t = t.args[0]
    return Outer(text, neg, params, hyps, t)


def lambda_parts(t, n):
    bs = []
    while t.op == "fun":
        bs.extend(t.val)
        t = t.args[0]
    if len(bs) != n:
        raise Unknown(f"Expected a function with {n} arguments.")
    return bs, t


def state_role(prefix, typ, fallback):
    d = dimension(typ) or fallback
    return vector(prefix, d) if d else prefix


def read_clause(t, env, hint=None):
    if t.op == "app" and t.args[0].op == "v" and short(t.args[0].val) in PRED:
        name = short(t.args[0].val)
        args = t.args[1:]
        types = []
        domain = None
        n = 1
        if name in ("Conserves", "MonotoneOn3"):
            if len(args) != 2:
                raise Unknown("Missing domain or update for " + name)
            n = 5 if name == "Conserves" else 3
            db, d = lambda_parts(args[0], 1)
            types += db
            hb, h = lambda_parts(args[1], n)
            if n == 5:
                dim = next((dimension(b.typ) for b in db+hb if dimension(b.typ)), None)
                if not dim and not any(b.typ for b in db+hb):
                    dim = next((dimension(b.typ) for b in (hint.types if hint else ()) if dimension(b.typ)), 1)
                def role(x,b):
                    if dim is None and any(z.typ == "Fin1→ℝ" for z in (hint.types if hint else ())):
                        return x+".0"
                    return state_role(x, b.typ, dim)
                dv = role("q", db[0])
                slots = [role(x, b) for x,b in zip(("qm2","qm1","q0","qp1","qp2"),hb)]
            else:
                dv, slots = "u", STENCIL[1:4]
            domain = lower(d, {**env, db[0].name: dv})
        else:
            if len(args) != 1:
                raise Unknown("Expected one function in " + name)
            hb, h = lambda_parts(args[0], 1)
            slots = [STENCIL]
        types += hb
        h = lower(h, {**env, **{b.name: x for b,x in zip(hb, slots)}})
        return Clause(name, [h], domain, t, tuple(types))
    if t.op in CMP:
        return Clause(t.op, [lower(x, env) for x in t.args], term=t)
    if t.op == "v" and t.val in ("True", "False"):
        return Clause(t.val, [], term=t)
    raise Unknown("Unsupported conclusion " + str(t)[:90])


def align(bs, expected):
    if not expected:
        return [b.name if b.name != "_" else f"_p{i}" for i,b in enumerate(bs)]
    roles = [None]*len(bs)
    avail = list(range(len(expected.params)))
    for i,b in enumerate(bs):
        for j in avail:
            if b.name == expected.params[j].name and b.name != "_":
                roles[i] = expected.names[j]
                avail.remove(j)
                break
    for typed in (True, False):
        for i,b in enumerate(bs):
            if roles[i] is None:
                for j in avail:
                    if not typed or b.typ == expected.params[j].typ:
                        roles[i] = expected.names[j]
                        avail.remove(j)
                        break
    return [r if r is not None else f"extra_{i}" for i,r in enumerate(roles)]


def read_model(x, expected=None, roles=None, factor=None):
    names = roles or align(x.params, expected)
    env = {}
    for b, name in zip(x.params, names):
        typ = b.typ
        if not typ and expected and name in expected.names:
            typ = expected.params[expected.names.index(name)].typ
        env[b.name] = state_role(name, typ, None)
        if (expected and name in expected.names and typ == "ℝ"
                and expected.params[expected.names.index(name)].typ == "Fin1→ℝ"
                and expected.clauses[0].pred == "="):
            env[b.name] = name+".0"
        if factor is not None and name == factor[0]:
            env[b.name] = T("*", N(factor[1]), V(name), s=b.name)
    hyps = [lower(h, env) for h in x.hyps]
    clauses = []
    for i,t in enumerate(split(x.body)):
        hint = expected.clauses[i] if expected and i < len(expected.clauses) else None
        clauses.append(read_clause(t, env, hint))
    return Model(x.neg, x.params, hyps, clauses, names, x.text)


def derivative(t, variable="u"):
    if variable not in variables(t):
        return N(0)
    if t.op == "v":
        return N(1)
    if t.op == "neg":
        return T("neg", derivative(t.args[0], variable))
    if len(t.args) == 2:
        a,b = t.args
        d = derivative(a, variable)
        if t.op == "^" and b.op == "n":
            return T("*", T("*", b, T("^", a, N(b.val-1))), d)
        e = derivative(b, variable)
        if t.op in ("+", "-"):
            return T(t.op, d, e)
        if t.op == "*":
            return T("+", T("*", d, b), T("*", a, e))
        if t.op == "/":
            if variable not in variables(b):
                return T("/", d, b)
            return T("/", T("-", T("*", d, b), T("*", a, e)), T("^", b, N(2)))
    raise Unknown("Cannot differentiate " + str(t)[:90])


def simplified(t):
    """Remove formal zero terms left by differentiation."""
    alg = Algebra()
    def visit(t):
        p = alg.poly(t)
        if number(p) is not None:
            return N(number(p))
        if len(p) == 1 and p[0][1] == 1 and len(p[0][0]) == 1 and p[0][0][0][0] == "v":
            return V(p[0][0][0][1])
        for x in t.args:
            if alg.poly(x) == p:
                return visit(x)
        return T(t.op, *(visit(a) for a in t.args), val=t.val)
    return visit(t)


def as_terms(data, labels):
    if isinstance(data, dict):
        return [formula(data[k]) for k in labels]
    if isinstance(data, list):
        return [formula(x) for x in data]
    if len(labels) != 1:
        raise Unknown("Missing component expressions.")
    return [formula(data)]


def domain_terms(data):
    if not data:
        return []
    if isinstance(data, list):
        return [y for x in data for y in domain_terms(x)]
    if isinstance(data, dict):
        result = []
        for x in sorted(data):
            bounds = data[x]
            if isinstance(bounds, list) and len(bounds) == 2:
                if bounds[0] is not None:
                    result.append(T("≤", formula(bounds[0]), V(x)))
                if bounds[1] is not None:
                    result.append(T("≤", V(x), formula(bounds[1])))
            elif isinstance(bounds, str) and bounds.startswith((">", "<", "≥", "≤")):
                result.append(formula(x + bounds))
            else:
                result.extend(domain_terms(bounds))
        return result
    if data is True or data in ("True", "all"):
        return []
    return split(formula(data))


def make_spec(spec, kind, actual):
    """Build independent expressions for the semantic roles in Scheme.lean."""
    pde, scheme = spec["pde"], spec["scheme"]
    claims = spec.get("claims", {})
    system = isinstance(pde["flux"], (dict, list))
    labels = pde.get("state") if system else ["u"]
    if not labels and isinstance(pde["flux"], dict):
        labels = sorted(pde["flux"])
    if not isinstance(labels, (list, tuple)) or not labels:
        raise Unknown("Unknown component layout.")
    m = len(labels)
    f = as_terms(pde["flux"], labels)
    nf = "numerical_flux" in scheme
    g = as_terms(scheme["numerical_flux" if nf else "update"], labels)
    if len(g) != m or len(f) != m:
        raise Unknown("Component count differs between the PDE and scheme.")
    params, hyps = [], []
    lam = V("lam")
    used = set().union(*(variables(t) for t in f+g))
    dt = T("<", N(0), lam)
    depends_lam = "lam" in used
    if depends_lam or kind not in ("consistent", "entropy_stable_tadmor"):
        params.append(Binder("lam", "ℝ"))
    fixed = {"lam"} | {x+s for x in labels for s in ("", "L","R","LL","RR","m1","p1","m2","p2","0")}
    extra = used - fixed
    pdata = pde.get("parameters", {}) if system else {}
    for data in (pdata, spec.get("parameters", {}), spec.get("params", {}),
                 scheme.get("parameters", {}), scheme.get("params", {})):
        if isinstance(data, dict):
            for name in sorted(data):
                if name not in extra:
                    continue
                val = data[name]
                if isinstance(val, (int,float,str)) and re.fullmatch(r"[-+\d /*.^()]+", str(val)):
                    fixedval = formula(val)
                    f, g = ([subst(t, {name: fixedval}) for t in group] for group in (f,g))
                    extra.remove(name)
                elif isinstance(val, str) and val in ("positive", "nonnegative"):
                    hyps.append(T("<" if val == "positive" else "≤", N(0), V(name)))
                elif isinstance(val, list) or isinstance(val, str) and val.startswith(("<",">")):
                    hyps.extend(domain_terms({name:val}))
    params += [Binder(x, "ℝ") for x in sorted(extra)]
    for src in (spec, scheme):
        for key in ("assumptions","constraints","parameter_domain"):
            hyps.extend(domain_terms(src.get(key)))
    state_env = {x: V(f"q.{j}") for j,x in enumerate(labels)}
    domain = []
    if system:
        for h in domain_terms(pde.get("domain")):
            if variables(h).intersection(labels):
                domain.append(subst(h, state_env))
            else:
                hyps.append(h)
    typ = f"Fin{m}→ℝ"
    clauses = []
    if kind == "consistent":
        if not nf:
            raise Unknown("Consistency needs a numerical flux.")
        if depends_lam:
            hyps.append(dt)
        params.append(Binder("q", typ))
        hyps.extend(domain)
        diag = {x+k: state_env[x] for x in labels for k in ("LL","L","R","RR")}
        for a,b in zip(g,f):
            clauses.append(Clause("=", [subst(a,diag), subst(b,state_env)]))
    elif kind == "entropy_stable_tadmor":
        if not nf or m != 1:
            raise Unknown("Expected a scalar two-point entropy flux.")
        settings = claims.get("entropy_stability") or {}
        eta, q = (formula(settings.get(k, default)) for k,default in (("eta","u^2/2"), ("q","u^3/3")))
        v = derivative(eta)
        psi = T("-", T("*", v, f[0]), q)
        def jump(a):
            return T("-", subst(a, {"u":V("uR")}), subst(a, {"u":V("uL")}))
        # [psi] - [v] F also defines Q on the diagonal.
        Q = T("-", jump(psi), T("*", jump(v), g[0]))
        if depends_lam:
            hyps.append(dt)
        for x in ("uL", "uR"):
            params.append(Binder(x, "ℝ"))
            if "cfl" in settings:
                hyps.append(T("≤", T("*", lam, T("abs", V(x))), formula(settings["cfl"])))
        clauses.append(Clause("≤", [N(0),Q]))
    else:
        def cell(i,j):
            if kind == "conservative":
                return V(("qm2","qm1","q0","qp1","qp2")[i] + "." + str(j))
            return V(STENCIL[i])

        def update(a, j):
            if nf:
                def face(k):
                    env = {x+s: cell(i+k,h) for h,x in enumerate(labels)
                           for i,s in enumerate(("LL","L","R","RR"))}
                    return subst(a,env)
                return T("-", cell(2,j), T("*", lam, T("-", face(1), face(0))))
            return subst(a, {x+s: cell(i,h) for h,x in enumerate(labels)
                             for i,s in enumerate(("m2","m1","0","p1","p2"))})
        H = [update(a,j) for j,a in enumerate(g)]
        if kind == "conservative":
            hyps.append(dt)
            types = (Binder("",typ),)*6
            for j,h in enumerate(H):
                clauses.append(Clause("Conserves", [T("-", h, cell(2,j))], join(domain), types=types))
        elif m != 1:
            raise Unknown("Expected a scalar spec for " + kind)
        elif kind == "monotone_under_cfl":
            hyps.append(dt)
            der = simplified(derivative(f[0]))
            c = formula(claims["monotone_cfl"])
            bound = T("≤", T("*", lam, T("abs", der)), c)
            if any("u" == x for x in variables(der)) and any(
                    ("v","u") in mon for mon,_ in Algebra().poly(der)):
                clauses.append(Clause("MonotoneOn3", H, bound, types=(Binder("", "ℝ"),)*4))
            else:
                hyps.append(bound)
                clauses.append(Clause("MonotoneVec", H, types=(Binder("", "Fin5→ℝ"),)))
        else:
            predicate = {"positive_under_cfl":"NonnegComb", "tvd_under_cfl":"TVD",
                         "local_max_principle_under_cfl":"LocalMaxPrinciple"}.get(kind)
            if not predicate:
                raise Unknown("Unsupported claim kind " + kind)
            speed = simplified(derivative(f[0]))
            if any(("v","u") in mon for mon,_ in Algebra().poly(speed)):
                raise Unknown("Nonlinear flux for a signed CFL range.")
            lo, hi = map(formula, claims["positive_cfl" if predicate == "NonnegComb" else "tvd_cfl"])
            nu = T("*", speed, lam)
            hyps.extend([T("≤", lo, nu), T("≤", nu, hi)])
            clauses.append(Clause(predicate, H, types=(Binder("", "Fin5→ℝ"),)))
    # A vacuous universal real parameter can be retained or omitted. For
    # example the diagonal identity often still has a time-step binder.
    if kind in ("consistent","entropy_stable_tadmor") and not depends_lam and len(actual.params) > len(params):
        params.insert(0, Binder("lam","ℝ"))
        hyps.insert(0, dt)
    return Model(False, params, hyps, clauses, [b.name for b in params])


def brief(t, limit=110):
    s = " ".join(str(t).split())
    return s if len(s) <= limit else s[:limit-1] + "…"


def single_change(a,b,alg):
    """Localize a single edit even when surrounding algebra was rewritten.

    Check each candidate by recomputing the affected path to the root.
    Limit this diagnostic search independently of the equality check.
    """
    if len(str(a)) < 25 or len(str(a)) > 1800:
        return None
    target = alg.poly(b)
    leaves = {}
    for t in walk(b):
        if t.op in ("n","v"):
            leaves.setdefault((t.op,t.val),t)
    if len(leaves) > 20:
        return None
    flips = {"+":"-", "-":"+", "*":"/", "/":"*", "min":"max", "max":"min"}
    trials = 0
    def edits(t):
        if t.op in ("n","v"):
            for op,val in sorted(leaves):
                if op == t.op and val != t.val:
                    replacement = leaves[op,val]
                    yield replacement,t,replacement
            return
        if t.op in flips:
            u = T(flips[t.op],*t.args)
            yield u,t,u
        for i,x in enumerate(t.args):
            for replacement,old,new in edits(x):
                yield t.withargs(t.args[:i]+(replacement,)+t.args[i+1:]),old,new
    for candidate,old,new in edits(a):
        trials += 1
        if trials > 160:
            break
        try:
            if alg.poly(candidate) == target:
                return old,new
        except (Unknown,ArithmeticError):
            continue
    return None


def locate(a, b, alg):
    """Descend through unchanged contexts, allowing commuted operands."""
    if alg.poly(a) == alg.poly(b):
        return None
    if a.op == b.op == "v" and a.args and b.args and a.val != b.val:
        if alg.poly(a.args[0]) != alg.poly(b.args[0]):
            return a.args[0], b.args[0]
    if a.op == b.op and a.args and len(a.args) == len(b.args) and a.op not in ("v","if"):
        pairs = list(zip(a.args, b.args))
        diffs = [(x,y) for x,y in pairs if alg.poly(x) != alg.poly(y)]
        if len(diffs) > 1 and a.op in ("+", "*", "max", "min", "minmod"):
            rev = [(x,y) for x,y in zip(a.args, reversed(b.args)) if alg.poly(x) != alg.poly(y)]
            if len(rev) < len(diffs):
                diffs = rev
        if len(diffs) == 1:
            return locate(*diffs[0], alg)
    if a.op == b.op == "if":
        if not missing([a.args[0]], [b.args[0]]) and not missing([b.args[0]], [a.args[0]]):
            ds = [(x,y) for x,y in zip(a.args[1:],b.args[1:]) if alg.poly(x) != alg.poly(y)]
            if len(ds) == 1:
                return locate(*ds[0], alg)
        elif all(alg.poly(x) == alg.poly(y) for x,y in zip(a.args[1:], b.args[1:])):
            return a.args[0], b.args[0]
    return single_change(a,b,alg) or (a,b)


def comparison_diff(a,b,alg):
    """Choose the nearest displayed subexpression for a changed condition."""
    if a and b and a.op in CMP and b.op in CMP:
        ys = b.args
        if a.op != b.op and a.op == reverse(b.op):
            ys = ys[::-1]
        elif a.op != b.op:
            return a
        ds = [(x,y) for x,y in zip(a.args,ys) if alg.poly(x) != alg.poly(y)]
        if len(ds) == 1:
            return locate(*ds[0], alg)[0]
    return a


def issue(slot, term, what, part="meaning", severity="wrong claim"):
    return {"part":part, "severity":severity, "what":what,
            "spec_quote":"", "lean_quote":"",
            "site":{"slot":slot, "lean_term":str(term)}}


def check_parameters(a, b):
    problems = []
    for name, p in zip(a.names, a.params):
        if name not in b.names:
            if any(name in variables(t) for t in a.hyps + [x for c in a.clauses for x in c.exprs]):
                problems.append(issue("parameters", p.src, f"The statement introduces an additional parameter {p.name}."))
            continue
        q = b.params[b.names.index(name)]
        if p.quant != q.quant:
            problems.append(issue("parameters", p.quant, f"The quantifier for {p.name} is {p.quant} where the claim requires {q.quant}.",
                                  severity="weaker than claimed" if p.quant == "∃" and not b.neg else "wrong claim"))
        pt, qt = p.typ, q.typ
        if pt == "ℝ" and qt == "Fin1→ℝ" and b.clauses[0].pred == "=":
            continue
        if pt and pt != (qt or "ℝ") and pt != "_":
            if b.neg and pt in ("ℚ","ℤ","ℕ") and qt == "ℝ":
                continue
            problems.append(issue("parameters", p.raw, f"{p.name} ranges over {p.raw} where the claim quantifies over {q.raw or qt or 'ℝ'}.",
                                  severity="weaker than claimed" if qt == "ℝ" and pt in ("ℚ","ℕ","ℤ") else "wrong claim"))
    for name in b.names:
        if name not in a.names:
            problems.append(issue("parameters", a.params[0].src if a.params else a.text,
                                  f"The quantified parameter {name} is missing."))
    return problems


def check_premises(a, b, aa, bb, domain=False):
    # To use a universal statement, the intended domain must imply its
    # assumptions. To use its negation, the witness must lie in that domain.
    ctxa = a.hyps if domain else []
    ctxb = b.hyps if domain else []
    bad = missing(ctxa + aa, bb) if b.neg else missing(ctxb + bb, aa)
    if not bad:
        return []
    reverse_bad = missing(ctxb + bb, aa) if b.neg else missing(ctxa + aa, bb)
    severity = "wrong claim" if reverse_bad else "weaker than claimed"
    slot = "body" if domain else "hypothesis"
    label = "state domain" if domain else "parameter or state premises"
    target = bad[0]
    actual = (reverse_bad or aa or a.hyps or [a.text])[0] if b.neg else target
    expected = target if b.neg else (reverse_bad or bb or [T("True")])[0]
    if domain and aa:
        actual = aa[0]
        if bb:
            expected = bb[0]
            ds = missing(ctxb + bb, split(actual))
            rs = missing(ctxa + aa, split(expected))
            if len(ds) == 1 and len(rs) == 1:
                actual = comparison_diff(ds[0],rs[0],Algebra())
    elif isinstance(actual,T):
        if not b.neg and actual.op in CMP:
            # A narrower endpoint may have no failed reverse implication.
            # Pair it with the bound on the same expression and side.
            alg = Algebra()
            def closeness(h):
                if h.op not in CMP:
                    return -1
                left, right = h.args[::-1] if h.op in (">","≥") else h.args
                u,v = actual.args[::-1] if actual.op in (">","≥") else actual.args
                return int(alg.poly(left) == alg.poly(u)) + int(alg.poly(right) == alg.poly(v))
            if bb:
                expected = max(bb,key=closeness)
        actual = comparison_diff(actual, expected, Algebra())
    if b.neg:
        what = f"The negated claim allows a witness outside the required {label}. It need not satisfy {brief(target)}."
    else:
        exp = ", ".join(brief(x, 70) for x in bb[:4]) or "no restriction"
        what = f"The restriction {brief(target)} excludes cases from the required {label} ({exp})."
    return [issue(slot, actual, what, severity=severity)]


def compare_clause(a,b,x,y,alg,aux):
    problems = []
    mono = {"MonotoneOn3","MonotoneVec"}
    if x.pred != y.pred and not ({x.pred, y.pred} <= mono or
                                 x.pred in CMP and y.pred in CMP and
                                 (x.pred == reverse(y.pred) or x.pred in ("<",">","≤","≥") and y.pred in ("<",">","≤","≥"))):
        return [issue("body", x.term.args[0] if x.pred in PRED else x.term,
                      f"The conclusion uses {x.pred} where the claim calls for {y.pred}.")]
    if x.pred == y.pred:
        for u,v in zip(x.types,y.types):
            if x.pred == "Conserves" and u.typ == "ℝ" and v.typ == "Fin1→ℝ":
                continue
            if u.typ and v.typ and u.typ != v.typ:
                problems.append(issue("body", u.raw, f"The function argument {u.name} has type {u.raw}, expected {v.raw or v.typ}.", "encoding"))
                break
    if x.domain or y.domain:
        aa = [x.domain] if x.domain else []
        bb = [y.domain] if y.domain else []
        problems.extend(check_premises(a, b, aa, bb, True))
    if not x.exprs:
        return problems
    pairs = list(zip(x.exprs, y.exprs))
    if x.pred in CMP and y.pred in CMP:
        if x.pred in ("<",">","≤","≥") and y.pred in ("<",">","≤","≥"):
            if x.pred in (">", "≥"):
                pairs = list(zip(reversed(x.exprs), y.exprs))
            if y.pred in (">","≥"):
                pairs = [(pairs[0][0],pairs[1][1]),(pairs[1][0],pairs[0][1])]
            if ((x.pred in ("<",">")) != (y.pred in ("<",">"))) and ((x.pred in ("≤","≥")) != b.neg):
                problems.append(issue("body", x.term, "The inequality changes whether equality is allowed.", severity="weaker than claimed"))
            p,q = (sub(alg.poly(v),alg.poly(u)) for u,v in zip(*pairs))
            if unit(p) == unit(q):
                return problems
        elif x.pred in ("=","≠"):
            rev = list(zip(x.exprs, reversed(y.exprs)))
            score = lambda ps: sum(alg.poly(u) == alg.poly(v) for u,v in ps)
            if score(rev) > score(pairs):
                pairs = rev
    for i,(u,v) in enumerate(pairs):
        diff = locate(u,v,alg)
        if not diff:
            continue
        term, expected = diff
        label = ("square-root side condition" if aux else
                 "flux identity" if y.pred == "=" else
                 "entropy inequality" if y.pred in CMP else
                 "conserved increment" if y.pred == "Conserves" else "update")
        if x.pred in ("<",">","≤","≥") and any(alg.poly(z) == alg.poly(v) for z in x.exprs if z is not u):
            problems.append(issue("body",x.term, f"The {label} has the opposite direction."))
            break
        desc = brief(expected)
        if term.op == expected.op == "v" and str(term) == str(expected):
            desc = "the stencil or state position " + expected.val
        problems.append(issue("body", term, f"The {label} uses {brief(term)} where the claim requires {desc}.", "encoding"))
        if x.pred in CMP:
            break
    return problems


def compare(a,b,aux=False):
    problems = []
    if a.neg != b.neg:
        what = ("The statement negates the claim, which is asserted to hold." if a.neg else
                "The statement asserts the claim, but the required conclusion is its failure.")
        problems.append(issue("negation", a.text, what))
    problems.extend(check_parameters(a,b))
    # Constant domains of MonotoneOn3 are also expressible as premises
    # on the time step of MonotoneVec.
    def assumptions(m):
        h = list(m.hyps)
        if len(m.clauses) == 1:
            c = m.clauses[0]
            if c.pred == "MonotoneOn3" and "u" not in variables(c.domain):
                h.append(c.domain)
        return h
    problems.extend(check_premises(a, b, assumptions(a), assumptions(b)))
    alg = Algebra()
    alg.assume(a.hyps if b.neg else b.hyps)
    remaining = list(a.clauses)
    wrong = []
    for y in b.clauses:
        if not remaining:
            problems.append(issue("body", a.clauses[-1].term, "A required component or side condition is missing.", severity="weaker than claimed"))
            break
        choices = []
        for i,x in enumerate(remaining):
            issues = compare_clause(a,b,x,y,alg,aux)
            choices.append((len(issues),i,issues))
            if not issues:
                break
        _, i, issues = min(choices)
        remaining.pop(i)
        wrong.extend(issues)
    problems.extend(wrong)
    if remaining and b.neg:
        problems.append(issue("body", remaining[0].term, "The extra conjunct permits failure without refuting the required claim."))
    return problems


def undefined_terms(model):
    """Identify unconditional junk values hidden by simplification."""
    alg = Algebra()
    def visit(t):
        if t.op == "if":
            yield from visit(t.args[0])
            return
        if t.op in ("/","inv","sqrt"):
            value = number(alg.poly(t.args[-1]))
            if value is not None:
                if t.op == "sqrt" and value < 0:
                    yield "a square root of a negative number",t
                if t.op != "sqrt" and value == 0:
                    yield "division by zero",t
        for x in t.args:
            yield from visit(x)
    for h in model.hyps:
        for msg,t in visit(h):
            yield "hypothesis",msg,t
    for clause in model.clauses:
        for e in clause.exprs + ([clause.domain] if clause.domain else []):
            for msg,t in visit(e):
                yield "body",msg,t


def compare_outer(actual, target, spec=None, aux=False):
    """Try a simultaneous renaming of independent universal parameters.

    The stencil functions themselves always retain positional arguments.
    Only a successful comparison of the whole claim licenses reordering.
    """
    names = align(actual.params, target)
    main = read_model(actual, target, names)
    issues = compare(main, target, aux)
    if not issues:
        return main, issues
    if (1 < len(names) <= 5 and len(names) == len(target.params)
            and all(b.quant == "∀" for b in actual.params+target.params)):
        free = [i for i,b in enumerate(actual.params)
                if b.name not in target.names and not dimension(b.typ)]
        if 1 < len(free) <= 4:
            for perm in permutations(free):
                if list(perm) == free:
                    continue
                alt = names[:]
                for i,j in zip(free,perm):
                    alt[i] = names[j]
                try:
                    other = read_model(actual,target,alt)
                    if not compare(other,target,aux):
                        return other,[]
                except Unknown:
                    continue
    # Writer may quantify over the signed CFL number rather than dt/dx.
    if (spec and len(names) == len(target.names) == 1 and
            target.clauses[0].pred in ("TVD","LocalMaxPrinciple","NonnegComb","MonotoneVec")):
        try:
            speed = number(Algebra().poly(derivative(formula(spec["pde"]["flux"]))))
            if speed and speed != 1:
                for k in sorted({speed, 1/speed}):
                    other = read_model(actual,target,names,(names[0],k))
                    alt = compare(other,target,aux)
                    if not alt and (actual.params[0].name in ("ν","nu") or
                                    not missing(other.hyps,target.hyps)):
                        return other,[]
        except (KeyError, Unknown, TypeError):
            pass
    return main,issues


# Only plain mode needs to infer polarity. A finite search can refute a
# universal condition exactly. Passing the search is not a proof of it.
def evaluate(t, env):
    op = t.op
    if op == "v":
        return env[t.val]
    if op == "n":
        return t.val
    if op == "True":
        return True
    if op == "False":
        return False
    if op == "if":
        return evaluate(t.args[1 if evaluate(t.args[0], env) else 2], env)
    xs = [evaluate(a,env) for a in t.args]
    a = xs[0]
    if op == "neg":
        return -a
    if op == "inv":
        return 1/a
    if op == "abs":
        return abs(a)
    if op == "sqrt":
        r = root_num(a)
        if r is None:
            raise ValueError()
        return r
    b = xs[1]
    if op == "+":
        return a+b
    if op == "-":
        return a-b
    if op == "*":
        return a*b
    if op == "/":
        return a/b
    if op == "^" and b.denominator == 1 and abs(b) < 128:
        return a**int(b)
    if op == "min":
        return min(a,b)
    if op == "max":
        return max(a,b)
    if op == "minmod":
        return max(F(0),min(a,b)) + min(F(0),max(a,b))
    if op in CMP:
        return {"=":a==b, "≠":a!=b, "<":a<b, "≤":a<=b, ">":a>b, "≥":a>=b}[op]
    if op == "∧":
        return a and b
    raise ValueError()


def counterexample(model, spec):
    c = model.clauses[0]
    pred = c.pred
    if pred == "Conserves" and "numerical_flux" in spec["scheme"]:
        return False
    if len(model.clauses) != 1 or any(n not in ("lam","uL","uR","q") for n in model.names):
        return False
    H = c.exprs[-1]
    if sum(1 for _ in walk(H)) > 650:
        return False
    vals = [F(i) for i in (-2,-1,0,1,2)]
    steps = [F(1),F(1,2),F(1,3),F(1,4),F(0),F(-1),F(-1,2),F(2)]
    # Include both closed endpoints and intermediate points of signed CFL
    # ranges, even if wave speed is negative or non-unit.
    if pred in ("NonnegComb","LocalMaxPrinciple","TVD"):
        lo, nu = model.hyps[-2].args
        hi = model.hyps[-1].args[1]
        a = evaluate(nu, {"lam":F(1)})
        l,r = evaluate(lo,{}), evaluate(hi,{})
        steps = [(l+(r-l)*k/8)/a for k in (0,8,4,1,7,2,6,3,5)]
    elif pred.startswith("Monotone"):
        cfl = evaluate(formula(spec["claims"]["monotone_cfl"]), {})
        steps = [cfl, cfl/2]+steps
        if pred == "MonotoneVec":
            speed = abs(evaluate(derivative(formula(spec["pde"]["flux"])), {"u":F(0)}))
            if speed:
                steps.insert(0,cfl/speed)
    elif pred == "≤":
        limit = (spec.get("claims",{}).get("entropy_stability") or {}).get("cfl")
        if limit:
            steps.insert(0,evaluate(formula(limit),{}))
    if "lam" not in model.names:
        steps = [F(1)]
    for step in sorted(set(steps)):
        ctx = {"lam":step}
        def allowed(env):
            return all(evaluate(h,env) for h in model.hyps)
        def update(w):
            return evaluate(H,{**ctx, **dict(zip(STENCIL,w))})
        try:
            if pred == "=":
                for u in vals:
                    env = {**ctx,"q.0":u}
                    if allowed(env) and evaluate(c.exprs[0],env) != evaluate(H,env):
                        return True
            elif pred == "≤":
                states = vals + [F(-1,2), F(1,2)]
                for l,r in product(states,repeat=2):
                    env = {**ctx,"uL":l,"uR":r}
                    if allowed(env) and evaluate(H,env) < 0:
                        return True
            elif not allowed(ctx):
                continue
            elif pred == "Conserves":
                for w in ([F(1)]*5, [F(0),F(1),F(0),F(0),F(0)], vals):
                    if sum(evaluate(H, {**ctx,**dict(zip(("qm2.0","qm1.0","q0.0","qp1.0","qp2.0"),w[i:]+w[:i]))}) for i in range(5)):
                        return True
            elif pred in ("NonnegComb","MonotoneVec","LocalMaxPrinciple","TVD"):
                def tv(w):
                    return sum(abs(x-y) for x,y in zip(w,w[1:]+w[:1]))
                if pred == "TVD":
                    for w in ([F(1)] + [F(0)]*6, [F(1)]*4+[F(0)]*4, vals, vals[::-1]):
                        out = [update([w[(i+j)%len(w)] for j in range(-2,3)]) for i in range(len(w))]
                        if tv(out) > tv(w):
                            return True
                elif pred == "LocalMaxPrinciple":
                    for w in product((F(0),F(1)),repeat=5):
                        if not min(w) <= update(w) <= max(w):
                            return True
                else:
                    base = update([F(0)]*5)
                    for i in range(5):
                        w = [F(0)]*5
                        w[i] = F(1)
                        if update(w) < (0 if pred == "NonnegComb" else base):
                            return True
            elif pred == "MonotoneOn3":
                choices = [v for v in vals+[F(-1,2),F(1,2)] if evaluate(c.domain,{**ctx,"u":v})]
                if len(choices) < 2:
                    continue
                lo,hi = min(choices),max(choices)
                grid = [lo+(hi-lo)*i/8 for i in (0,1,4,7,8)]
                grid = [v for v in grid if evaluate(c.domain,{**ctx,"u":v})]
                for j in range(3):
                    for l,r in product((lo,F(0),hi),repeat=2):
                        if l not in grid or r not in grid:
                            continue
                        results = []
                        for v in grid:
                            w = [l,r]
                            w.insert(j,v)
                            results.append(update([F(0),*w,F(0)]))
                        if results != sorted(results):
                            return True
        except (KeyError,ValueError,ArithmeticError):
            continue
    return False


def square_roots(model):
    return [node.args[0] for c in model.clauses for e in c.exprs
            for node in walk(e) if node.op == "sqrt"]


def side_target(main, side):
    """Expose the local stencil binders at the top of the companion."""
    c = main.clauses[0]
    params, names, hyps = main.params[:], main.names[:], main.hyps[:]
    args = square_roots(main)
    if c.pred == "MonotoneOn3":
        for name in STENCIL[1:4]:
            params.append(Binder(name,"ℝ"))
            names.append(name)
            hyps.append(subst(c.domain,{"u":V(name)}))
    elif c.pred == "Conserves":
        typ = c.types[0].typ or c.types[-1].typ
        for name in ("qm2","qm1","q0","qp1","qp2"):
            params.append(Binder(name,typ))
            names.append(name)
            env = {f"q.{k}":V(f"{name}.{k}") for k in range(dimension(typ) or 1)}
            hyps.append(subst(c.domain,env))
    elif c.pred in PRED:
        if len(side.params) == len(params)+5:
            params.extend(Binder(x,"ℝ") for x in STENCIL)
            names.extend(STENCIL)
        else:
            params.append(Binder("w","Fin5→ℝ"))
            names.append("w")
            env = {x:V(f"w.{k}") for k,x in enumerate(STENCIL)}
            args = [subst(t,env) for t in args]
    if len(side.params) != len(params) or not args:
        return None
    clauses, seen = [], set()
    alg = Algebra()
    for x in args:
        key = unit(alg.poly(x))
        if key not in seen:
            clauses.append(Clause("≤",[N(0),x]))
            seen.add(key)
    return Model(False,params,hyps,clauses,names)


def check_side(main, side, expected):
    """Check a companion nonnegativity assertion without a reference."""
    args = square_roots(main)
    if not side:
        # For squares and manifestly nonnegative radicands no separate
        # theorem is needed. Test other arguments against the stated domain.
        alg = Algebra()
        alg.assume(expected.hyps)
        for arg in args:
            if alg.sign_known(alg.poly(arg)) or arg.op == "^" and arg.args[1].op == "n" and arg.args[1].val % 2 == 0:
                continue
            if missing(expected.hyps, [T("≤", N(0),arg)]):
                raise Unknown("Could not establish the square-root domain for " + brief(arg) + ".")
        return []
    model = side_target(main,side)
    if model:
        return compare_outer(side,model,aux=True)[1]
    side = read_model(side)
    if side.neg:
        return [issue("negation",side.text,"The companion theorem negates nonnegativity of the radicands.")]
    for p in side.params:
        if p.quant != "∀" or p.typ in ("ℕ","ℤ","ℚ"):
            return [issue("parameters", p.quant if p.quant != "∀" else p.raw, "The companion theorem must cover all real arguments.")]
    alg = Algebra()
    alg.assume(side.hyps)
    got = []
    for c in side.clauses:
        if c.pred not in ("≤","≥"):
            return [issue("body",c.term,"The companion theorem should assert nonnegativity of the square-root arguments.")]
        a,b = c.exprs if c.pred == "≤" else reversed(c.exprs)
        got.append(unit(sub(alg.poly(b),alg.poly(a))))
    needed = [unit(alg.poly(x)) for x in args]
    if needed and set(needed) != set(got):
        # In a helper over separate stencil arguments the names may differ.
        # A manifest proof for every radicand still discharges the obligation.
        if not all(alg.sign_known(x) for x in needed+got):
            raise Unknown("Could not align the companion inequalities with all square-root arguments.")
    return []


def read_file(path):
    s = path.read_text(encoding="utf-8")
    header, sep, rest = s.partition("-/")
    if not sep:
        raise Unknown("No statement header.")
    m = re.search(r"claim\s+kind\s+`([^`]+)`",header)
    kind = m[1] if m else ""
    section = re.split(r"(?m)^\s*--\s*2\.",rest,maxsplit=1)[0]
    defs = re.findall(r"(?m)^[ \t]*def\s+[^\s:]+_statement(?:_2)?\s*:\s*Prop\s*:=\s*([^\r\n]+)",section)
    if not 1 <= len(defs) <= 2:
        raise Unknown("Expected one or two statement definitions in part 1.")
    return kind,[v.strip() for v in defs]


def review(path, root, refdir):
    tag = path.stem
    specfile = f"common/specs/{tag}.json"
    kind = ""
    problems = []
    notes = []
    uncertain = False
    try:
        kind, texts = read_file(path)
        if not kind:
            raise Unknown("Missing claim kind in header.")
        ref = refdir / path.name if refdir else None
        actual = outer(texts[0])
        spec = None
        if ref and ref.is_file():
            _, references = read_file(ref)
            target = read_model(outer(references[0]))
            if kind.endswith("_under_cfl") and (root / specfile).is_file():
                spec = json.loads((root / specfile).read_text(encoding="utf-8"))
        else:
            references = []
            spec = json.loads((root / specfile).read_text(encoding="utf-8"))
            target = make_spec(spec,kind,actual)
            try:
                target.neg = counterexample(target,spec)
            except (KeyError,ValueError,ArithmeticError,Unknown,TypeError):
                target.neg = False
            if target.neg:
                notes.append("A rational counterexample to the spec condition indicates a refutation.")
            elif actual.neg:
                notes.append("No refutation was identified from the spec. The named claim was taken as affirmative.")
        main, differences = compare_outer(actual,target,spec)
        problems.extend(differences)
        if not problems:
            for slot, msg, term in undefined_terms(main):
                problems.append(issue(slot,term,"The expression contains " + msg + ".", "encoding"))
                break
        if len(references) == 2:
            if len(texts) == 2:
                second = read_model(outer(references[1]))
                problems.extend(compare_outer(outer(texts[1]),second,aux=True)[1])
            else:
                problems.append(issue("body",main.clauses[0].term,
                                      "The separate assertion of nonnegative square-root arguments is missing.",severity="weaker than claimed"))
        elif len(texts) == 2 or not references:
            side = outer(texts[1]) if len(texts) == 2 else None
            problems.extend(check_side(main,side,target))
    except (Unknown,ValueError,KeyError,IndexError,TypeError,ArithmeticError,AttributeError,RecursionError,OSError) as exc:
        uncertain = True
        if isinstance(exc,Unknown):
            notes.append(str(exc))
        else:
            notes.append(f"Unable to interpret this form ({type(exc).__name__}, {str(exc)[:130]}).")
    unique = []
    for p in problems:
        if p not in unique:
            unique.append(p)
    def status(part):
        if any(x["part"] == part for x in unique):
            return "mismatch"
        return "unclear" if uncertain else "match"
    enc,meaning = status("encoding"),status("meaning")
    verdict = "mismatch" if unique else "unclear" if uncertain else "match"
    return {"tag":tag,"spec":specfile,"kind":kind,"encoding":enc,"meaning":meaning,
            "verdict":verdict,"issues":unique[:3],"notes":" ".join(notes)}


def main():
    parser = argparse.ArgumentParser(description="Check Lean scheme statements against specs or references.")
    parser.add_argument("bundle",metavar="BUNDLE",type=Path)
    parser.add_argument("--reference",metavar="REFDIR",type=Path)
    parser.add_argument("--out",metavar="FILE",type=Path)
    args = parser.parse_args()
    statements = args.bundle / "bundles/x/statements"
    units = [review(p,args.bundle,args.reference) for p in sorted(statements.glob("*.lean"),key=lambda p:p.stem)]
    output = json.dumps({"units":units,"overall_notes":[]},ensure_ascii=False,indent=1)+"\n"
    if args.out:
        args.out.write_bytes(output.encode("utf-8"))
    else:
        sys.stdout.buffer.write(output.encode("utf-8"))


if __name__ == "__main__":
    main()
