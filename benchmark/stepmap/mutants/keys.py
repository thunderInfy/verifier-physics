"""Static keys for s13.5 (iii) mutants: the exact (A, b, c) and y-coefficients a mutated step code computes, read from
its AST WITHOUT running it (no import, no exec of the mutant).

Values. A pure-constant subexpression is evaluated with Python's own numeric rules (int / int is a double, 1./6. is
the double nearest 1/6) and then taken as the exact rational of that number; this is what the interpreter hands the
probe. Every subexpression that involves the state, a stage value, t or h is exact rational arithmetic on polynomials
in the symbols y, t, h, F1, F2, ... (Fj = the value of the j-th right-hand-side call, in evaluation order), as the
probe's forms and ExactNum are exact. A stage argument must come out as gamma*y + sum_j h*a_ij*Fj and a time argument
as alpha*t + c*h. A term y*h^n (n >= 1) or Fj*h^n (n != 1) keys the mutant as REJECTED 'h-dependent coefficients'
(that is the recogniser's rule for it); anything else is reported as 'not RK-shaped' (no key).

pyGIMLi RungeKutta.step (straight-line branches of `if self.order == N`): self.u = y, self.dt = h, self.time = t,
self.solver.explicitRHS(u, time) a stage. A local name read before any assignment in the branch = use before
definition = INVALID.

moose SSPRK (table driven, Shu-Osher form): u_0 = y, u_{i+1} = sum_{k<=i} a[i][k] u_k + b[i] dt f(u_i, t + c[i] dt).
Converted to Butcher form with the y-coefficient carried (gamma_0 = 1, gamma_{i+1} = sum_k a[i][k] gamma_k; K the
incremental-form matrix as in physverify.schemes.ssp.shu_osher_K, which is called and must agree wherever every row
of alpha sums to 1). The tables are read from the SSPRK(...) calls; solveStep's body is checked statically against the
base shape: its time argument (t_old + self.c[i] * dt, or t_old alone after M2) and the two statements of the i loop
in either order (both only add into u[i+1], which neither reads, so the order does not change the key).

AMENDED Y-RULE (round 3 re-score, s13.3 amendment of 2026-12-04, added after run 1). Every coefficient also carries
the probe's floating-point metadata (forms.Meta: n roundings, S, fp), propagated by the probe's own rules over the
same expression tree (Poly), or, for moose, over solveStep's accumulation order (gamma_meta_moose). The key's verdict
and table_kind are the recogniser's y-rule (recognise._yrule) applied to the key's values and metadata."""
from __future__ import annotations

import ast
import os
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))

from physverify.schemes.ssp import Unsupported, shu_osher_K  # noqa: E402
from physverify.stepmap import forms as FM  # noqa: E402
from physverify.stepmap.recognise import CWB, INCONSISTENT, _yrule  # noqa: E402


def _const_meta(c):
    """The metadata of a pure-constant subexpression's value: a double enters with no op (float_meta); an int is
    exact."""
    return FM.float_meta(Fraction(c)) if isinstance(c, float) else FM.exact_meta(c)


class Invalid(Exception):
    """Use before definition (or another static reason the mutant cannot run)."""


class HDependent(Exception):
    """A stage or output term y*h^n (n >= 1) or Fj*h^n (n != 1): the coefficient divided by h depends on h, which the
    recogniser rejects as 'h-dependent coefficients'."""


class NoKey(Exception):
    """The mutant is outside what the static reader can key (reported, never scored)."""


def _mono(*syms):
    return tuple(sorted(syms, key=str))


class Poly(dict):
    """{monomial: Fraction}, with .meta {monomial: forms.Meta}: the floating-point metadata of each coefficient,
    propagated by the same rules as the probe's forms (s13.3 amendment; forms.meta_add / meta_mul / meta_div), so
    the key's y-coefficients carry the n and S the probe's trace gives. Equality ignores meta."""

    def __init__(self, d=None, meta=None):
        super().__init__({m: v for m, v in (d or {}).items() if v != 0})
        meta = meta or {}
        self.meta = {m: meta.get(m) or FM.exact_meta(v) for m, v in self.items()}

    @staticmethod
    def const(v, meta=None):
        v = Fraction(v)
        return Poly({(): v}, {(): meta}) if v else Poly()

    @staticmethod
    def sym(s):
        return Poly({(s,): Fraction(1)})

    def _addsub(self, o, sign):
        d, meta = dict(self), dict(self.meta)
        for m, v in o.items():
            if m in d:
                d[m] = d[m] + sign * v
                meta[m] = FM.meta_add(meta[m], o.meta[m], d[m])
            else:
                d[m], meta[m] = sign * v, o.meta[m]
        return Poly(d, meta)

    def __add__(self, o):
        return self._addsub(o, 1)

    def __neg__(self):
        return Poly({m: -v for m, v in self.items()}, self.meta)

    def __sub__(self, o):
        return self._addsub(o, -1)

    def __mul__(self, o):
        d, meta = {}, {}
        for m1, v1 in self.items():
            for m2, v2 in o.items():
                m = _mono(*m1, *m2)
                p = v1 * v2
                pm = FM.meta_mul(self.meta[m1], o.meta[m2], p)
                if m in d:
                    d[m] = d[m] + p
                    meta[m] = FM.meta_add(meta[m], pm, d[m])
                else:
                    d[m], meta[m] = p, pm
        return Poly(d, meta)

    def scale(self, s: Fraction, sm=None):
        sm = sm or FM.exact_meta(s)
        return Poly({m: v * s for m, v in self.items()},
                    {m: FM.meta_mul(self.meta[m], sm, v * s) for m, v in self.items()})

    def div(self, s: Fraction, sm=None):
        sm = sm or FM.exact_meta(s)
        return Poly({m: v / s for m, v in self.items()},
                    {m: FM.meta_div(self.meta[m], sm, s, v / s) for m, v in self.items()})


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _pyconst(node):
    """The Python number of a pure-constant expression (Python's rules), or None."""
    if isinstance(node, ast.Constant) and _num(node.value):
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        v = _pyconst(node.operand)
        return None if v is None else (-v if isinstance(node.op, ast.USub) else +v)
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)):
        a, b = _pyconst(node.left), _pyconst(node.right)
        if a is None or b is None:
            return None
        return {ast.Add: a + b, ast.Sub: a - b, ast.Mult: a * b}.get(type(node.op)) if not isinstance(
            node.op, ast.Div) else a / b
    return None


# ---------------------------------------------------------------- pyGIMLi

class _PyGimli:
    def __init__(self):
        self.env = {"self.u": Poly.sym("y"), "self.dt": Poly.sym("h"), "self.time": Poly.sym("t")}
        self.stages = []

    def ev(self, n) -> Poly:
        c = _pyconst(n)
        if c is not None:
            return Poly.const(Fraction(c), _const_meta(c))
        if isinstance(n, ast.Name):
            if n.id not in self.env:
                raise Invalid(f"{n.id} used before definition (line {n.lineno})")
            return self.env[n.id]
        if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == "self":
            k = f"self.{n.attr}"
            if k not in self.env:
                raise NoKey(f"attribute {k}")
            return self.env[k]
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
            v = self.ev(n.operand)
            return -v if isinstance(n.op, ast.USub) else v
        if isinstance(n, ast.BinOp):
            a, b = self.ev(n.left), self.ev(n.right)
            if isinstance(n.op, ast.Add):
                return a + b
            if isinstance(n.op, ast.Sub):
                return a - b
            if isinstance(n.op, ast.Mult):
                return a * b
            if isinstance(n.op, ast.Div):
                if set(b) - {()}:
                    raise NoKey("division by a non-constant")
                if not b:
                    raise NoKey("division by zero")
                return a.div(b[()], b.meta[()])
        if isinstance(n, ast.Call) and ast.unparse(n.func) == "self.solver.explicitRHS" and len(n.args) == 2:
            u, tt = self.ev(n.args[0]), self.ev(n.args[1])
            self.stages.append((u, tt))
            return Poly.sym(("F", len(self.stages)))
        raise NoKey(f"expression {ast.unparse(n)}")

    def run(self, body):
        for st in body:
            if isinstance(st, ast.Assign) and len(st.targets) == 1:
                v = self.ev(st.value)
                self.env[ast.unparse(st.targets[0])] = v
            elif isinstance(st, ast.AugAssign) and isinstance(st.op, (ast.Add, ast.Sub)):
                tgt = ast.unparse(st.target)
                if tgt not in self.env:
                    raise Invalid(f"{tgt} used before definition")
                v = self.ev(st.value)
                self.env[tgt] = self.env[tgt] + v if isinstance(st.op, ast.Add) else self.env[tgt] - v
            else:
                raise NoKey(f"statement {ast.unparse(st)[:60]}")
        return self


def order_branch(tree, order):
    """The body of `if self.order == order` in RungeKutta.step."""
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "RungeKutta")
    step = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "step")
    node = next(n for n in step.body if isinstance(n, ast.If) and "self.order" in ast.unparse(n.test))
    while node is not None:
        if ast.unparse(node.test) == f"self.order == {order}":
            return node.body
        node = node.orelse[0] if node.orelse and isinstance(node.orelse[0], ast.If) else None
    raise NoKey(f"no branch for order {order}")


def _linear(p: Poly, s, what):
    """(gamma, [h-coefficient of F1..Fs]) of gamma*y + sum h*a_j*Fj, else NoKey."""
    g, a = Fraction(0), [Fraction(0)] * s
    for m, v in p.items():
        if m == ("y",):
            g = v
        elif len(m) == 2 and "h" in m and any(isinstance(x, tuple) for x in m):
            a[next(x for x in m if isinstance(x, tuple))[1] - 1] = v
        elif all(x in ("y", "h") or isinstance(x, tuple) for x in m) and \
                sum(isinstance(x, tuple) or x == "y" for x in m) == 1:
            raise HDependent(f"{what}: term {m} (a coefficient of y or Fj that is not h^0 resp. h^1)")
        else:
            raise NoKey(f"{what}: term {m} is not y or h*Fj (not RK-shaped)")
    return g, a


def _time(p: Poly, what):
    alpha, c = Fraction(0), Fraction(0)
    for m, v in p.items():
        if m == ("t",):
            alpha = v
        elif m == ("h",):
            c = v
        else:
            raise NoKey(f"{what}: time term {m} (not alpha t + c h)")
    return alpha, c


def key_pygimli(src: str, order: int) -> dict:
    tree = ast.parse(src)
    ev = _PyGimli().run(order_branch(tree, order))
    s = len(ev.stages)
    rows = [_linear(u, s, f"stage {i + 1}") for i, (u, _) in enumerate(ev.stages)]
    times = [_time(tt, f"stage {i + 1}") for i, (_, tt) in enumerate(ev.stages)]
    g_out, b = _linear(ev.env["self.u"], s, "output")
    return _key([r[1] for r in rows], b, [t[1] for t in times], [r[0] for r in rows], g_out, [t[0] for t in times],
                [ymeta(u) for u, _ in ev.stages], ymeta(ev.env["self.u"]))


def ymeta(p: Poly):
    """The metadata of the y-coefficient of a stage or output polynomial (exact if absent)."""
    return p.meta.get(("y",)) or FM.exact_meta(0)


# ---------------------------------------------------------------- moose

def _table_call(tree, name):
    for n in tree.body:
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) \
                and n.targets[0].id == name:
            return n.value
    raise NoKey(f"no table {name}")


def _lit(node):
    v = _pyconst(node)
    if v is None:
        raise NoKey(f"table entry {ast.unparse(node)} is not a constant")
    return Fraction(v)


def _solve_step_shape(tree):
    """'c' or 'zero' (the time argument), after checking solveStep is the base shape up to the i-loop order."""
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "SSPRK")
    fn = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "solveStep")
    top = [ast.unparse(s) for s in fn.body]
    if len(top) != 4 or top[0] != "u = [0.0] * (self.s + 1)" or top[1] != "u[0] = u_old" or \
            not top[2].startswith("for i in range(self.s):") or top[3] != "return u[self.s]":
        raise NoKey("solveStep top-level shape differs from the base")
    body = [ast.unparse(s) for s in fn.body[2].body]
    acc = "for k in range(i + 1):\n    u[i + 1] += self.a[i][k] * u[k]"
    f_c = "u[i + 1] += self.b[i] * dt * f(u[i], t_old + self.c[i] * dt)"
    f_0 = "u[i + 1] += self.b[i] * dt * f(u[i], t_old)"
    if sorted(body) == sorted([acc, f_c]):
        return "c"
    if sorted(body) == sorted([acc, f_0]):
        return "zero"
    raise NoKey("solveStep i-loop body differs from the base")


def shu_osher_general(alpha, beta_diag):
    """u_{i+1} = sum_{k<=i} alpha[i][k] u_k + h beta_diag[i] F(u_i): (gamma of u_0..u_s, K rows of u_0..u_s over
    F_1..F_s)."""
    s = len(beta_diag)
    gamma = [Fraction(1)]
    K = [[Fraction(0)] * s]
    for i in range(s):
        gamma.append(sum((alpha[i][k] * gamma[k] for k in range(i + 1)), Fraction(0)))
        row = [sum((alpha[i][k] * K[k][j] for k in range(i + 1)), Fraction(0)) for j in range(s)]
        row[i] += beta_diag[i]
        K.append(row)
    return gamma, K


def gamma_meta_moose(alpha):
    """The floating-point metadata of gamma_1..gamma_s as solveStep's trace produces them: u[i+1] starts at 0.0 (the
    identity for a form), then u[i+1] += a[i][k] * u[k] for k = 0..i (a an np.array of doubles: every entry enters
    as a double, float_meta); a zero product is dropped (as a form drops a zero coefficient). The b term adds no y."""
    vals, metas = [Fraction(1)], [FM.exact_meta(1)]
    for i in range(len(alpha)):
        acc = None
        for k in range(i + 1):
            a = alpha[i][k]
            v = a * vals[k]
            if v == 0:
                continue
            m = FM.meta_mul(metas[k], FM.float_meta(a), v)
            if acc is None:
                acc = (v, m)
            else:
                nv = acc[0] + v
                acc = None if nv == 0 else (nv, FM.meta_add(acc[1], m, nv))
        vals.append(acc[0] if acc else Fraction(0))
        metas.append(acc[1] if acc else FM.exact_meta(0))
    return vals, metas


def key_moose(src: str, table: str) -> dict:
    tree = ast.parse(src)
    shape = _solve_step_shape(tree)
    call = _table_call(tree, table)
    arr, b, c = call.args[1], call.args[2], call.args[3]
    if not (isinstance(arr, ast.Call) and ast.unparse(arr.func) == "np.array"):
        raise NoKey("a is not np.array([...])")
    a = [[_lit(x) for x in row.elts] for row in arr.args[0].elts]
    b = [_lit(x) for x in b.elts]
    c = [_lit(x) for x in c.elts]
    s = len(b)
    alpha = [[a[i][k] for k in range(i + 1)] for i in range(s)]
    gamma, K = shu_osher_general(alpha, b)
    if all(sum(r) == 1 for r in alpha):         # physverify's incremental-form code must agree
        beta = [[b[i] if k == i else Fraction(0) for k in range(i + 1)] for i in range(s)]
        try:
            Kp = shu_osher_K(alpha, beta)
        except Unsupported as e:
            raise NoKey(f"shu_osher_K refused: {e}")
        assert [row[:s] for row in Kp] == K, "general Shu-Osher conversion disagrees with physverify's"
    A = [K[j] for j in range(s)]                 # stage j+1 is evaluated at u_j
    cc = [ci if shape == "c" else Fraction(0) for ci in c]
    gv, gm = gamma_meta_moose(alpha)
    assert gv == gamma
    return _key(A, K[s], cc, gamma[:s], gamma[s], [Fraction(1)] * s, gm[:s], gm[s])


def _key(A, b, c, gamma, gamma_out, alpha, gamma_meta=None, gout_meta=None):
    """The key under the amended y-rule (recognise._yrule, the recogniser's own decision on the key's values and
    metadata); 'state' contract (every keyed map returns the new state)."""
    s = len(b)
    gamma_meta = gamma_meta or [FM.exact_meta(g) for g in gamma]
    gout_meta = gout_meta or FM.exact_meta(gamma_out)
    yr = [_yrule(f"stage {i + 1}", g, Fraction(1), m) for i, (g, m) in enumerate(zip(gamma, gamma_meta))]
    yr.append(_yrule("output", gamma_out, Fraction(1), gout_meta))
    bad = any(r["status"] == INCONSISTENT for r in yr) or any(A[i][j] for i in range(s) for j in range(i, s))
    verdict = "AFFINE-BUT-INCONSISTENT" if bad else "RK-FORM"
    return {"verdict": verdict, "A": [[str(x) for x in r] for r in A], "b": [str(x) for x in b],
            "c": None if any(a != 1 for a in alpha) else [str(x) for x in c],
            "gamma": [str(g) for g in gamma], "gamma_out": str(gamma_out),
            "table_kind": None if bad else (CWB if any(r["kind"] == "FLOATING" for r in yr) else "COMPUTED"),
            "y_rule": yr}
