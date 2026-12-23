"""Expression language shared by the Python planner/judge and the Lean kernel.

The AST mirrors `PhysVerify.Expr` in `lean/PhysVerify/Expr.lean` node-for-node, so a
theory is translated to Lean by literal serialization (`to_lean`), never by
re-interpreting its meaning.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from fractions import Fraction

from . import limits

FUNCS = ("sin", "cos", "exp", "log")


@dataclass(frozen=True)
class E:
    kind: str  # var lit pi neg add sub mul div powi sqrt rpow app
    args: tuple = ()
    name: str = ""  # var name / function name
    q: Fraction | int | None = None  # literal value, integer or rational exponent

    def __repr__(self) -> str:
        return to_str(self)


def var(n: str) -> E: return E("var", name=n)
def lit(q) -> E: return E("lit", q=Fraction(q))
PI = E("pi")


# ---------------------------------------------------------------- parsing

_TOKEN = re.compile(r"\s*(?:(\d+\.?\d*(?:[eE][-+]?\d+)?|\.\d+(?:[eE][-+]?\d+)?)|([A-Za-z_][A-Za-z_0-9]*)|(\*\*|[-+*/^(),]))")


def _tokens(s: str) -> list[str]:
    out, pos = [], 0
    s = s.strip()
    while pos < len(s):
        m = _TOKEN.match(s, pos)
        if not m or m.end() == pos:
            raise ValueError(f"cannot parse {s[pos:]!r}")
        out.append(m.group(m.lastindex))
        pos = m.end()
    return [("^" if t == "**" else t) for t in out]


class _Parser:
    def __init__(self, s: str):
        self.t, self.i, self.depth, self.deepest = _tokens(s), 0, 0, 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def take(self, want=None):
        tok = self.peek()
        if tok is None or (want is not None and tok != want):
            raise ValueError(f"expected {want!r}, got {tok!r}")
        self.i += 1
        return tok

    def expr(self) -> E:
        node = self.term()
        while self.peek() in ("+", "-"):
            op = self.take()
            node = E("add" if op == "+" else "sub", (node, self.term()))
        return node

    def term(self) -> E:
        node = self.unary()
        while self.peek() in ("*", "/"):
            op = self.take()
            node = E("mul" if op == "*" else "div", (node, self.unary()))
        return node

    def unary(self) -> E:
        if self.peek() == "-":
            self.take()
            return E("neg", (self.unary(),))
        if self.peek() == "+":
            self.take()
            return self.unary()
        return self.power()

    def power(self) -> E:
        base = self.atom()
        if self.peek() == "^":
            self.take()
            q = self._exponent()
            if q.denominator == 1:
                return E("powi", (base,), q=int(q))
            return E("rpow", (base,), q=q)
        return base

    def _exponent(self, paren: bool = False) -> Fraction:
        # exponents are literal numbers: 2, -3, -2.1, (1/2), (-21/10)
        if self.peek() == "(":
            self.take()
            q = self._exponent(paren=True)
            self.take(")")
            return q
        neg = self.peek() == "-"
        if neg: self.take()
        q = limits.fraction(self.take())
        if paren and self.peek() == "/":
            self.take()
            if (d := limits.fraction(self.take())) == 0: raise ValueError("a zero denominator in an exponent")
            q /= d
        return -q if neg else q

    def atom(self) -> E:
        tok = self.take()
        if tok == "(":
            node = self.expr()
            self.take(")")
            return node
        if re.match(r"[\d.]", tok):
            return lit(limits.fraction(tok))
        if tok == "pi":
            return PI
        if tok in PIECEWISE and self.peek() == "(":
            self.take("(")
            self.depth += 1
            limits.depth_ok(self.depth, tok)
            args, reach, before = [], [], self.deepest
            while not args or self.peek() == ",":
                if args: self.take(",")
                self.deepest = self.depth
                args.append(self.expr())
                reach.append(self.deepest)
            self.take(")")
            self.depth -= 1
            if len(args) != PIECEWISE[tok] and not (tok in ("max", "min") and len(args) > 2):
                raise ValueError(f"{tok} takes {PIECEWISE[tok]} argument(s), got {len(args)}")
            # max(a, b, c) is max(max(a, b), c): the nesting is counted as if written so
            self.deepest = max(before, *(r + max(len(args) - 1, 1) - max(k, 1) for k, r in enumerate(reach)))
            limits.depth_ok(self.deepest, tok)
            node = piecewise(tok, *args[:2])
            for a in args[2:]: node = piecewise(tok, node, a)
            return node
        if tok in FUNCS or tok == "sqrt":
            self.take("(")
            arg = self.expr()
            self.take(")")
            return E("sqrt", (arg,)) if tok == "sqrt" else E("app", (arg,), name=tok)
        if not tok.isidentifier(): raise ValueError(f"expected a name, a number or '(', got {tok!r}")
        return var(tok)


PIECEWISE = {"abs": 1, "min": 2, "max": 2, "minmod": 2}


def piecewise(name: str, *a: E) -> E:
    """abs, min, max and minmod, written with |x| = sqrt(x^2) so the AST (and its Lean mirror) needs
    no new node: |x| = sqrt(x^2), max(a, b) = (a + b + |a - b|)/2, min(a, b) = (a + b - |a - b|)/2,
    minmod(a, b) = max(0, min(a, b)) + min(0, max(a, b)) (the argument of smaller magnitude if a and
    b have the same sign, else 0). Each |x| is later split into the closed cells x >= 0 and x <= 0
    (`schemes.checks.sign_cells`), where the expression is a polynomial."""
    if name == "abs":
        return E("sqrt", (E("powi", (a[0],), q=2),))
    if name == "minmod":
        zero = lit(0)
        return E("add", (piecewise("max", zero, piecewise("min", *a)), piecewise("min", zero, piecewise("max", *a))))
    s = E("add" if name == "max" else "sub", (E("add", a), piecewise("abs", E("sub", a))))
    return E("div", (s, lit(2)))


def parse(s: str) -> E:
    p = _Parser(s)
    node = p.expr()
    if p.peek() is not None:
        raise ValueError(f"trailing input in {s!r}: {p.t[p.i:]}")
    return node


# ---------------------------------------------------------------- utilities

def variables(e: E, _memo: dict | None = None) -> set[str]:
    """The variable names of e. Walks a subexpression that is one object once (piecewise functions write
    each argument several times as the same object, so a nested limiter is a small DAG and a large tree)."""
    memo = {} if _memo is None else _memo
    if e.kind == "var":
        return {e.name}
    if id(e) in memo:
        return memo[id(e)][1]
    out: set[str] = set()
    for a in e.args:
        out |= variables(a, memo)
    memo[id(e)] = (e, out)
    return out if _memo is not None else set(out)


def intern(e: E, table: dict | None = None) -> E:
    """The same expression with equal subtrees shared (hash-consing), so a walk memoized by node
    identity visits each distinct subexpression once (limiters nest min/max several levels deep)."""
    table = {} if table is None else table
    seen = table.setdefault(None, {})                    # id(node) -> (node, its shared copy)
    if id(e) in seen:
        return seen[id(e)][1]
    args = tuple(intern(x, table) for x in e.args)
    key = (e.kind, tuple(id(x) for x in args), e.name, e.q)
    if key not in table:
        table[key] = E(e.kind, args, e.name, e.q)
    seen[id(e)] = (e, table[key])
    return table[key]


def to_str(e: E, _memo: dict | None = None) -> str:
    """e as text (the text of a subexpression that is one object is built once; the text repeats it)."""
    if not e.args:
        return _to_str(e, to_str)
    memo = {} if _memo is None else _memo
    if id(e) not in memo:
        memo[id(e)] = (e, _to_str(e, lambda x: to_str(x, memo)))
    return memo[id(e)][1]


def _to_str(e: E, to_str) -> str:
    k, a = e.kind, e.args
    if k == "var": return e.name
    if k == "lit": return limits.printable(e.q)
    if k == "pi": return "pi"
    if k == "neg": return f"-({to_str(a[0])})"
    if k in ("add", "sub", "mul", "div"):
        op = {"add": "+", "sub": "-", "mul": "*", "div": "/"}[k]
        return f"({to_str(a[0])} {op} {to_str(a[1])})"
    if k in ("powi", "rpow"): return f"({to_str(a[0])})^({e.q})"
    if k == "sqrt": return f"sqrt({to_str(a[0])})"
    if k == "app": return f"{e.name}({to_str(a[0])})"
    raise ValueError(k)


def substitute(e: E, env: dict[str, E], _memo: dict | None = None) -> E:
    """e with variables replaced; a subexpression that is one object is replaced once and stays one object."""
    if e.kind == "var":
        return env.get(e.name, e)
    if not e.args:
        return e
    memo = {} if _memo is None else _memo
    if id(e) not in memo:
        memo[id(e)] = (e, E(e.kind, tuple(substitute(x, env, memo) for x in e.args), e.name, e.q))
    return memo[id(e)][1]


def _is(e: E, v) -> bool:
    return e.kind == "lit" and e.q == v


def simplify(e: E, _memo: dict | None = None) -> E:
    """Constant folding for 0 and 1 (keeps derivative expressions small). A subexpression that is one object
    is simplified once and stays one object."""
    if not e.args:
        return e
    memo = {} if _memo is None else _memo
    if id(e) not in memo:
        memo[id(e)] = (e, _simplify(e, memo))
    return memo[id(e)][1]


def _simplify(e: E, memo: dict) -> E:
    a = tuple(simplify(x, memo) for x in e.args)
    k = e.kind
    if k == "mul":
        if _is(a[0], 0) or _is(a[1], 0): return lit(0)
        if _is(a[0], 1): return a[1]
        if _is(a[1], 1): return a[0]
    if k == "add":
        if _is(a[0], 0): return a[1]
        if _is(a[1], 0): return a[0]
    if k == "sub" and _is(a[1], 0): return a[0]
    if k == "sub" and _is(a[0], 0): return simplify(E("neg", (a[1],)), memo)
    if k == "div" and _is(a[0], 0): return lit(0)
    if k == "neg":
        if _is(a[0], 0): return lit(0)
        if a[0].kind == "neg": return a[0].args[0]
    if k == "powi" and e.q == 1: return a[0]
    if k == "powi" and e.q == 0: return lit(1)
    if all(x.kind == "lit" for x in a) and k in ("add", "sub", "mul", "neg"):
        q = [x.q for x in a]
        return lit({"add": lambda: q[0] + q[1], "sub": lambda: q[0] - q[1],
                    "mul": lambda: q[0] * q[1], "neg": lambda: -q[0]}[k]())
    return E(k, a, e.name, e.q)


def diff(e: E, x: str) -> E:
    """Simplified symbolic derivative d e / d x (used by the validated integrator)."""
    return simplify(_diff(e, x, {}))


def _diff(e: E, x: str, memo: dict) -> E:
    """d e / d x unsimplified; a subexpression that is one object is differentiated once (its derivative is
    then one object too)."""
    if id(e) not in memo:
        memo[id(e)] = (e, _diff1(e, x, lambda y: _diff(y, x, memo)))
    return memo[id(e)][1]


def _diff1(e: E, x: str, _diff) -> E:
    k, a = e.kind, e.args
    zero, one = lit(0), lit(1)
    if k == "var": return one if e.name == x else zero
    if k in ("lit", "pi"): return zero
    if k == "neg": return E("neg", (_diff(a[0]),))
    if k in ("add", "sub"): return E(k, (_diff(a[0]), _diff(a[1])))
    if k == "mul":
        return E("add", (E("mul", (_diff(a[0]), a[1])), E("mul", (a[0], _diff(a[1])))))
    if k == "div":
        num = E("sub", (E("mul", (_diff(a[0]), a[1])), E("mul", (a[0], _diff(a[1])))))
        return E("div", (num, E("powi", (a[1],), q=2)))
    if k == "powi":
        return E("mul", (E("mul", (lit(e.q), E("powi", (a[0],), q=e.q - 1))), _diff(a[0])))
    if k == "rpow":
        return E("mul", (E("mul", (lit(e.q), E("rpow", (a[0],), q=e.q - 1))), _diff(a[0])))
    if k == "sqrt":
        return E("div", (_diff(a[0]), E("mul", (lit(2), e))))
    if k == "app":
        u, du = a[0], _diff(a[0])
        outer = {"sin": E("app", (u,), name="cos"),
                 "cos": E("neg", (E("app", (u,), name="sin"),)),
                 "exp": e,
                 "log": E("div", (one, u))}[e.name]
        return E("mul", (outer, du))
    raise ValueError(k)


# ---------------------------------------------------------------- Lean serialization

def _lean_rat(q: Fraction) -> str:
    q = Fraction(q)
    n, d = limits.printable(q.numerator), limits.printable(q.denominator)
    return f"({n} : ℚ)" if q.denominator == 1 else f"(({n} : ℚ) / {d})"


def to_lean(e: E, index: dict[str, int], _memo: dict | None = None) -> str:
    """Serialize to a `PhysVerify.Expr` literal; variables become `.var i`. The text of a subexpression that
    is one object is built once (the text itself is a tree: it repeats it). Refused (limits.OutsideBounds)
    past MAX_LEAN_TERM_CHARS characters."""
    k = e.kind
    if k == "var": return f"(.var {index[e.name]})"
    if k == "lit": return f"(.lit {_lean_rat(e.q)})"
    if k == "pi": return ".pi"
    memo = {} if _memo is None else _memo
    if id(e) not in memo:
        text = _to_lean(e, lambda x: to_lean(x, index, memo))
        if len(text) > limits.MAX_LEAN_TERM_CHARS:
            limits.lean_term_ok(len(text))
        memo[id(e)] = (e, text)
    return memo[id(e)][1]


def _to_lean(e: E, to_lean) -> str:
    k, a = e.kind, e.args
    if k == "neg": return f"(.neg {to_lean(a[0])})"
    if k in ("add", "sub", "mul", "div"):
        return f"(.{k} {to_lean(a[0])} {to_lean(a[1])})"
    if k == "powi": return f"(.powi {to_lean(a[0])} ({e.q}))"
    if k == "rpow": return f"(.rpow {to_lean(a[0])} {_lean_rat(e.q)})"
    if k == "sqrt": return f"(.sqrt {to_lean(a[0])})"
    if k == "app": return f"(.app .{e.name} {to_lean(a[0])})"
    raise ValueError(k)
