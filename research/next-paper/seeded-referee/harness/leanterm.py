"""A small parser, printer and exact evaluator for the Lean terms our scheme statements are written in.

The fragment: binders (`∀`, `∃`, `fun`/`λ`, with `(x y : T)`, `x : T`, `[inst]`, `{x}` groups and the binder
predicates `∀ x > 0,` / `∀ x ∈ S,`), the logical connectives, relations, real arithmetic (`+ - * / ^ ⁻¹`, unary
minus, `|x|`), application, `(t : T)` ascriptions, `![...]` vectors and `if c then a else b`. Precedences are
Lean 4's, a term at level p taking trailing operators of level >= p (`↔` 20, `→` 25, `∨` 30, `∧` 35, `¬` 40, relations 50, `+ -` 65, `* /` 70, prefix `-` and `^` 75,
application max). Anything else raises ParseError. No dependency beyond the standard library.

Terms are tuples:
  ("num", text) ("id", name) ("app", fn, (args...)) ("bin", op, l, r) ("neg", x) ("not", x) ("inv", x)
  ("abs", x) ("ite", c, a, b) ("asc", x, T) ("vec", (items...)) ("bind", kind, ((names, T, bracket), ...), body)
with kind in forall / exists / fun; binder predicates are desugared at parse time (`∀ x > 0, b` is
`∀ x, x > 0 → b`; `∃ x > 0, b` is `∃ x, x > 0 ∧ b`). `pr` prints a term back fully parenthesised; parse(pr(t)) == t.

`ev` evaluates a term exactly (fractions.Fraction) with Lean's junk values: x / 0 = 0, 0⁻¹ = 0, Real.sqrt x = 0 for
x < 0. Real.sqrt of a non-square rational, a quantifier, or an unknown name raises Undecidable: the caller treats
the point as unusable, never as a value.
"""

from __future__ import annotations

import re
from fractions import Fraction

# ---------------------------------------------------------------- tokens

SYMBOLS = ["=>", "↦", "→", "->", "↔", "<->", "≤", "<=", "≥", ">=", "≠", "!=", "∧", "/\\", "∨", "\\/", "¬", "∀",
           "∃", "⁻¹", "![", "(", ")", "[", "]", "{", "}", "⟨", "⟩", ",", ":", "+", "-", "*", "/", "^", "<", ">",
           "=", "∈", "∉", "|", "λ", "•"]
ASCII = {"->": "→", "<->": "↔", "<=": "≤", ">=": "≥", "!=": "≠", "/\\": "∧", "\\/": "∨", "λ": "fun", "↦": "=>"}
KEYWORDS = {"fun", "if", "then", "else"}
_TOK = re.compile(r"\s+|(?P<num>\d+(?:\.\d+)?)|(?P<id>[A-Za-z_Ͱ-κμ-Ͽ℀-⅏][\w'!?.₀-ₜ"
                  r"Ͱ-Ͽ℀-⅏]*)|(?P<sym>" + "|".join(re.escape(s) for s in sorted(SYMBOLS, key=len,
                                                                                                    reverse=True)) + ")")


class ParseError(Exception):
    pass


class Undecidable(Exception):
    """A value the exact evaluator cannot give (a non-square root, a quantifier, an unknown name)."""


def tokens(s: str) -> list[tuple[str, str]]:
    out, i = [], 0
    while i < len(s):
        m = _TOK.match(s, i)
        if not m or m.end() == i:
            raise ParseError(f"cannot read {s[i:i + 20]!r}")
        i = m.end()
        if m.group("num"):
            out.append(("num", m.group("num")))
        elif m.group("id"):
            t = m.group("id").rstrip(".")
            i -= len(m.group("id")) - len(t)
            out.append(("kw", t) if t in KEYWORDS else ("id", t))
        elif m.group("sym"):
            t = ASCII.get(m.group("sym"), m.group("sym"))
            out.append(("kw", t) if t == "fun" else ("sym", t))
    return out


# ---------------------------------------------------------------- parser

INFIX = {"↔": (20, "r"), "→": (25, "r"), "∨": (30, "r"), "∧": (35, "r"), "=": (50, "n"), "≠": (50, "n"),
         "<": (50, "n"), "≤": (50, "n"), ">": (50, "n"), "≥": (50, "n"), "∈": (50, "n"), "∉": (50, "n"),
         "+": (65, "l"), "-": (65, "l"), "*": (70, "l"), "/": (70, "l"), "•": (73, "r"), "^": (75, "r")}
RELATIONS = ("=", "≠", "<", "≤", ">", "≥", "∈", "∉")
MAX = 1024


class Parser:
    def __init__(self, text: str):
        self.t = tokens(text)
        self.i = 0

    def peek(self, k: int = 0):
        return self.t[self.i + k] if self.i + k < len(self.t) else ("eof", "")

    def take(self, kind=None, val=None):
        tok = self.peek()
        if (kind and tok[0] != kind) or (val and tok[1] != val):
            raise ParseError(f"expected {val or kind} at token {self.i}, got {tok[1]!r}")
        self.i += 1
        return tok

    def at(self, val: str) -> bool:
        return self.peek()[1] == val and self.peek()[0] in ("sym", "kw")

    def term(self, rbp: int = 0):
        left = self.prefix()
        while True:
            tok = self.peek()
            if tok[0] == "sym" and tok[1] == "⁻¹":
                self.i += 1
                left = ("inv", left)
                continue
            if tok[0] == "sym" and tok[1] in INFIX:
                lbp, assoc = INFIX[tok[1]]
                if lbp < rbp:
                    break
                self.i += 1
                right = self.term(lbp if assoc == "r" else lbp + 1)
                left = ("bin", tok[1], left, right)
                continue
            if rbp < MAX and self.starts_arg():
                args = []
                while self.starts_arg():
                    args.append(self.arg())
                left = ("app", left, tuple(args)) if left[0] != "app" else ("app", left[1], left[2] + tuple(args))
                continue
            break
        return left

    def starts_arg(self) -> bool:
        k, v = self.peek()
        return k in ("num", "id") or (k == "sym" and v in ("(", "![")) or (k == "kw" and v == "fun")

    def arg(self):
        if self.at("fun"):
            return self.binder("fun")
        return self.atom()

    def prefix(self):
        k, v = self.peek()
        if k == "sym" and v == "¬":
            self.i += 1
            return ("not", self.term(40))
        if k == "sym" and v == "-":
            self.i += 1
            return ("neg", self.term(75))
        if k == "sym" and v in ("∀", "∃"):
            self.i += 1
            return self.binder("forall" if v == "∀" else "exists")
        if k == "kw" and v == "fun":
            return self.binder("fun")
        if k == "kw" and v == "if":
            self.i += 1
            c = self.term()
            self.take("kw", "then")
            a = self.term()
            self.take("kw", "else")
            return ("ite", c, a, self.term())
        if k == "sym" and v == "|":
            self.i += 1
            x = self.term()
            self.take("sym", "|")
            return ("abs", x)
        return self.atom()

    def atom(self):
        k, v = self.peek()
        if k == "num":
            self.i += 1
            return ("num", v)
        if k == "id":
            self.i += 1
            return ("id", v)
        if k == "sym" and v == "(":
            self.i += 1
            x = self.term()
            if self.at(":"):
                self.i += 1
                x = ("asc", x, self.term())
            self.take("sym", ")")
            return x
        if k == "sym" and v == "![":
            self.i += 1
            items = []
            while not self.at("]"):
                items.append(self.term())
                if not self.at("]"):
                    self.take("sym", ",")
            self.i += 1
            return ("vec", tuple(items))
        raise ParseError(f"unexpected {v!r} at token {self.i}")

    def binder(self, kind: str):
        if kind == "fun":
            self.take("kw", "fun")
        groups, pred = [], None
        while not (self.at(",") or self.at("=>")):
            if self.at("(") or self.at("[") or self.at("{"):
                br = self.peek()[1]
                close = {"(": ")", "[": "]", "{": "}"}[br]
                self.i += 1
                if br == "[":
                    t = self.term()
                    self.take("sym", close)
                    groups.append(((), t, "["))
                    continue
                names = []
                while self.peek()[0] == "id":
                    names.append(self.take("id")[1])
                t = None
                if self.at(":"):
                    self.i += 1
                    t = self.term()
                self.take("sym", close)
                groups.append((tuple(names), t, br))
            elif self.peek()[0] == "id":
                names = []
                while self.peek()[0] == "id":
                    names.append(self.take("id")[1])
                if self.at(":"):
                    self.i += 1
                    groups.append((tuple(names), self.term(), "("))
                    break
                if self.peek()[0] == "sym" and self.peek()[1] in RELATIONS and kind != "fun":
                    op = self.take("sym")[1]
                    bound = self.term()
                    groups.append((tuple(names), None, None))
                    pred = [("bin", op, ("id", n), bound) for n in names]
                    break
                groups.append((tuple(names), None, None))
            else:
                raise ParseError(f"bad binder at token {self.i}: {self.peek()[1]!r}")
        self.take("sym", "=>" if kind == "fun" else ",")
        body = self.term()
        if pred:
            for p in reversed(pred):
                body = ("bin", "→" if kind == "forall" else "∧", p, body)
        return ("bind", kind, tuple(groups), body)


def parse(text: str):
    p = Parser(text)
    t = p.term()
    if p.peek()[0] != "eof":
        raise ParseError(f"trailing text at token {p.i}: {p.peek()[1]!r}")
    return t


# ---------------------------------------------------------------- printer

def pr(t) -> str:
    k = t[0]
    if k in ("num", "id"):
        return t[1]
    if k == "app":
        return "(" + " ".join([pr(t[1])] + [pr(a) for a in t[2]]) + ")"
    if k == "bin":
        return f"({pr(t[2])} {t[1]} {pr(t[3])})"
    if k == "neg":
        return f"(-{pr(t[1])})"
    if k == "not":
        return f"(¬ {pr(t[1])})"
    if k == "inv":
        return f"({pr(t[1])}⁻¹)"
    if k == "abs":
        return f"|{pr(t[1])}|"
    if k == "ite":
        return f"(if {pr(t[1])} then {pr(t[2])} else {pr(t[3])})"
    if k == "asc":
        return f"({pr(t[1])} : {pr(t[2])})"
    if k == "vec":
        return "![" + ", ".join(pr(x) for x in t[1]) + "]"
    if k == "bind":
        gs = []
        for names, T, br in t[2]:
            if br == "[":
                gs.append(f"[{pr(T)}]")
            elif br is None and T is None:
                gs.append(" ".join(names))
            else:
                o, c = ("{", "}") if br == "{" else ("(", ")")
                gs.append(f"{o}{' '.join(names)}{'' if T is None else ' : ' + pr(T)}{c}")
        head = {"forall": "∀", "exists": "∃", "fun": "fun"}[t[1]]
        sep = " =>" if t[1] == "fun" else ","
        return f"({head} {' '.join(gs)}{sep} {pr(t[3])})"
    raise ValueError(k)


# ---------------------------------------------------------------- traversal

def bound_names(t) -> list[str]:
    return [n for names, _, br in t[2] if br != "[" for n in names]


def free(t) -> set[str]:
    k = t[0]
    if k == "id":
        return {t[1]}
    if k == "num":
        return set()
    if k == "bind":
        out, bound = set(), set()
        for names, T, br in t[2]:
            if T is not None:
                out |= free(T) - bound
            if br != "[":
                bound |= set(names)
        return out | (free(t[3]) - bound)
    out = set()
    for x in t[1:]:
        if isinstance(x, tuple) and x and isinstance(x[0], str):
            out |= free(x)
        elif isinstance(x, tuple):
            for y in x:
                out |= free(y)
    return out


def subst(t, m: dict):
    """Replace free identifiers by terms (capture is not handled: the callers substitute closed numerals or names
    that no binder of the term rebinds)."""
    k = t[0]
    if k == "id":
        return m.get(t[1], t)
    if k == "num":
        return t
    if k == "bind":
        bound = set(bound_names(t))
        inner = {a: b for a, b in m.items() if a not in bound}
        groups = tuple((names, None if T is None else subst(T, inner), br) for names, T, br in t[2])
        return ("bind", t[1], groups, subst(t[3], inner))
    if k == "app":
        return ("app", subst(t[1], m), tuple(subst(a, m) for a in t[2]))
    if k == "vec":
        return ("vec", tuple(subst(a, m) for a in t[1]))
    if k == "bin":
        return ("bin", t[1], subst(t[2], m), subst(t[3], m))
    return (k,) + tuple(subst(x, m) for x in t[1:])


def rename_bound(t, m: dict):
    """Rename binder names (and their occurrences) by m, everywhere in t."""
    k = t[0]
    if k == "id":
        return ("id", m.get(t[1], t[1]))
    if k == "num":
        return t
    if k == "bind":
        groups = tuple((tuple(m.get(n, n) for n in names), None if T is None else rename_bound(T, m), br)
                       for names, T, br in t[2])
        return ("bind", t[1], groups, rename_bound(t[3], m))
    if k == "app":
        return ("app", rename_bound(t[1], m), tuple(rename_bound(a, m) for a in t[2]))
    if k == "vec":
        return ("vec", tuple(rename_bound(a, m) for a in t[1]))
    if k == "bin":
        return ("bin", t[1], rename_bound(t[2], m), rename_bound(t[3], m))
    return (k,) + tuple(rename_bound(x, m) for x in t[1:])


ARITH = ("num", "neg", "inv", "abs")
ARITH_OPS = ("+", "-", "*", "/", "^", "•")


def is_arith(t) -> bool:
    """A real-valued expression node (as opposed to a proposition, a binder or a predicate application)."""
    if t[0] in ARITH:
        return True
    if t[0] == "bin":
        return t[1] in ARITH_OPS
    if t[0] == "asc":
        return is_arith(t[1]) or t[1][0] == "id"
    if t[0] == "app":
        return t[1][0] == "id" and head(t) not in PREDICATES
    return t[0] == "ite" and is_arith(t[2])


PREDICATES = ("NonnegComb", "TVD", "LocalMaxPrinciple", "Conserves", "MonotoneOn3", "MonotoneVec", "Set.Icc",
              "Set.Ioo", "Set.Ico", "Set.Ioc", "Set.Ici", "Set.Iic", "Set.Ioi", "Set.Iio")


def head(t) -> str:
    """The short name of an application's head (`PhysVerify.Scheme.TVD` -> `TVD`), or ''."""
    if t[0] != "app" or t[1][0] != "id":
        return ""
    name = t[1][1]
    for pre in ("PhysVerify.Scheme.", "Scheme.", "PhysVerify."):
        name = name.removeprefix(pre)
    return name


def normalize(t):
    """Relations turned around to `<`, `≤` (a > b is b < a), `∉` as `¬ ∈`, and a lambda applied to arguments
    beta-reduced (`(fun q => True) q` is `True`). Used before comparing structure; the printed obligations use the normalized term, which
    Lean reads as the same proposition by definition (`GT.gt a b := LT.lt b a`)."""
    k = t[0]
    if k == "bin":
        l, r = normalize(t[2]), normalize(t[3])
        if t[1] == ">":
            return ("bin", "<", r, l)
        if t[1] == "≥":
            return ("bin", "≤", r, l)
        if t[1] == "∉":
            return ("not", ("bin", "∈", l, r))
        return ("bin", t[1], l, r)
    if k in ("num", "id"):
        return t
    if k == "bind":
        return ("bind", t[1], tuple((n, None if T is None else normalize(T), br) for n, T, br in t[2]),
                normalize(t[3]))
    if k == "app":
        fn, args = normalize(t[1]), tuple(normalize(a) for a in t[2])
        if fn[0] == "bind" and fn[1] == "fun" and len(args) >= len(bound_names(fn)):
            names = bound_names(fn)                 # beta: (fun x => b) a is b[x := a]
            body = subst(fn[3], dict(zip(names, args)))
            rest = args[len(names):]
            return normalize(("app", body, rest)) if rest else body
        return ("app", fn, args)
    if k == "vec":
        return ("vec", tuple(normalize(a) for a in t[1]))
    return (k,) + tuple(normalize(x) for x in t[1:])


def conjuncts(t) -> list:
    """`a ∧ (b ∧ c)` as [a, b, c]; `True` as []."""
    if t[0] == "bin" and t[1] == "∧":
        return conjuncts(t[2]) + conjuncts(t[3])
    if t == ("id", "True"):
        return []
    return [t]


def conj(ts: list):
    """The conjunction of ts, `True` for none."""
    if not ts:
        return ("id", "True")
    out = ts[-1]
    for x in reversed(ts[:-1]):
        out = ("bin", "∧", x, out)
    return out


def num(q: Fraction):
    """A real numeral term `(p : ℝ)` or `((p : ℝ) / q)`, negative ones as Lean's serializer writes them."""
    q = Fraction(q)
    n = ("asc", ("num", str(abs(q.numerator))) if q.numerator >= 0 else ("neg", ("num", str(-q.numerator))),
         ("id", "ℝ"))
    return n if q.denominator == 1 else ("bin", "/", n, ("num", str(q.denominator)))


# ---------------------------------------------------------------- exact evaluation

def _sqrt(x: Fraction) -> Fraction:
    if x <= 0:
        return Fraction(0)
    a, b = _isqrt(x.numerator), _isqrt(x.denominator)
    if a * a != x.numerator or b * b != x.denominator:
        raise Undecidable(f"sqrt of {x}")
    return Fraction(a, b)


def _isqrt(n: int) -> int:
    import math
    return math.isqrt(n)


INTERVALS = {"Set.Icc": (False, False), "Set.Ioo": (True, True), "Set.Ico": (False, True), "Set.Ioc": (True, False)}
HALF = {"Set.Ici": (">=",), "Set.Iic": ("<=",), "Set.Ioi": (">",), "Set.Iio": ("<",)}
BUILTIN = {"Real.sqrt": _sqrt, "abs": abs, "max": lambda a: lambda b: max(a, b), "min": lambda a: lambda b: min(a, b),
           "True": True, "False": False}


def ev(t, env: dict):
    k = t[0]
    if k == "num":
        return Fraction(t[1])
    if k == "id":
        if t[1] in env:
            return env[t[1]]
        if t[1] in BUILTIN:
            return BUILTIN[t[1]]
        if t[1] in INTERVALS or t[1] in HALF:
            return ("interval", t[1])
        raise Undecidable(f"unknown name {t[1]}")
    if k == "asc":
        if t[2] != ("id", "ℝ") and "/" in pr(t[1]):
            raise Undecidable(f"division at type {pr(t[2])}")
        return ev(t[1], env)
    if k == "neg":
        return -ev(t[1], env)
    if k == "inv":
        x = ev(t[1], env)
        return Fraction(0) if x == 0 else 1 / x
    if k == "abs":
        return abs(ev(t[1], env))
    if k == "not":
        return not ev(t[1], env)
    if k == "ite":
        return ev(t[2], env) if ev(t[1], env) else ev(t[3], env)
    if k == "vec":
        items = [ev(x, env) for x in t[1]]
        return lambda i: items[int(i) % len(items)]
    if k == "app":
        f = ev(t[1], env)
        args = [ev(a, env) for a in t[2]]
        if isinstance(f, tuple) and f[0] == "interval":
            return ("set", f[1], args)
        for a in args:
            if not callable(f):
                raise Undecidable(f"applying a non-function in {pr(t)[:60]}")
            f = f(a)
        return f
    if k == "bin":
        op = t[1]
        if op == "→":
            return (not ev(t[2], env)) or ev(t[3], env)
        if op == "∧":
            return ev(t[2], env) and ev(t[3], env)
        if op == "∨":
            return ev(t[2], env) or ev(t[3], env)
        if op == "↔":
            return ev(t[2], env) == ev(t[3], env)
        a, b = ev(t[2], env), ev(t[3], env)
        if op in ("∈", "∉"):
            inside = _member(a, b)
            return inside if op == "∈" else not inside
        if op == "+":
            return a + b
        if op == "-":
            return a - b
        if op in ("*", "•"):
            return a * b
        if op == "/":
            return Fraction(0) if b == 0 else Fraction(a) / b
        if op == "^":
            if Fraction(b).denominator != 1 or b < 0:
                raise Undecidable("a power that is not a natural number")
            return Fraction(a) ** int(b)
        return {"=": a == b, "≠": a != b, "<": a < b, "≤": a <= b, ">": a > b, "≥": a >= b}[op]
    if k == "bind":
        if t[1] != "fun":
            raise Undecidable("a quantifier")
        names = bound_names(t)

        def make(i, env2):
            if i == len(names):
                return ev(t[3], env2)
            return lambda v: make(i + 1, {**env2, names[i]: v})
        return make(0, dict(env))
    raise Undecidable(k)


def _member(x, s) -> bool:
    if not (isinstance(s, tuple) and s[0] == "set"):
        raise Undecidable("membership in something other than an interval")
    name, args = s[1], s[2]
    if name in INTERVALS:
        lo_open, hi_open = INTERVALS[name]
        lo, hi = args
        return (x > lo if lo_open else x >= lo) and (x < hi if hi_open else x <= hi)
    (rel,), (c,) = HALF[name], args
    return {">=": x >= c, "<=": x <= c, ">": x > c, "<": x < c}[rel]
