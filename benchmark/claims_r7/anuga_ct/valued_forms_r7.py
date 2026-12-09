"""Round 7 anuga COMPUTED-TRANSCRIBED, step 4: valued forms and the branch rules of the PREREG_R7.md entry
"2026-12-09 Round 7, anuga COMPUTED-TRANSCRIBED: how the exact-type run decides branches in the transcription"
(below: the branch-rule entry), items 1-4. physverify/stepmap is used as it stands; nothing in it is changed.

ITEM 1, VALUED FORMS. `ValuedForm` subclasses physverify.stepmap.forms.LinearForm and carries, next to the form, its
exact value (a Fraction) at the probed inputs. Every linear operation of the base class is kept (same coefficients,
same floating-point metadata); the subclass only computes the value alongside. The basis values are set when a form
enters: the state's y entries from the probed initial values, each k_j from the right-hand side evaluated on the
values of the stage it was called with (`valued_step`). `lockstep` re-evaluates every form from its coefficients and
the basis values and compares with the carried value. Doubles never decide anything: values are Fractions.

ITEM 2, COMPARISONS. Comparisons inside a transcription are routed through `cmp_hook` by a mechanical AST rewrite of
the transcription's source text (`instrument`; the text itself is not changed, and `fidelity` checks on doubles that
the rewritten function gives the original's bits and exceptions). A comparison is
  (a) constant-form if every operand is structurally constant (a number, or a form with no basis term): decided from
      the operands themselves, no value read;
  (b) value-decided otherwise: decided by the operands' exact values, and logged with its site.
A comparison on a form outside a transcription is not routed: the base class stops there as before (fail closed).

ITEM 3, ARM RULE. For a conditional expression `A if C else B` whose test made a value-decided comparison, both arms
are evaluated (they must be pure expressions: no call; otherwise the pair counts as not identical) and their results
normalised (a number or a basis-free form -> its constant; a form -> its coefficients; anything else, e.g. a nonlinear
value or a raise, is never identical). The pair is logged; the value-selected arm is returned. For an `if` statement
whose test made a value-decided comparison the arm rule cannot compute both arms (they are statements): the pair is
logged as not identical (fail closed). Constant-form comparisons evaluate only the arm they select.

ITEM 4, DIVISION. form / number is the base class's linear division (number zero: the base class stops). A numerator
that is structurally the constant 0 (the number 0 or a basis-free form) divided by a form that is not structurally zero
gives the number 0, and the division is logged; no value of the divisor is read. Any other division by a form is the
base class's nonlinear Opaque (NO GRADE when it reaches the state). Division by a structurally zero form stops.

SWITCHES (for the negative controls only, item 5): `rules={"arm_rule": False}` evaluates only the selected arm and
checks nothing; `rules={"structural_zero": False}` also reads a numerator whose VALUE is 0 as 0 (the silent zero the
entry forbids). The claim runs use the default (both on) and record the rules they ran with.
"""
from __future__ import annotations

import ast
import operator
from fractions import Fraction

import numpy as np

from physverify.stepmap.forms import BRANCH, OTHER, LinearForm, Opaque, ProbeArray

RULES_DEFAULT = {"arm_rule": True, "structural_zero": True}
OPS = {"Eq": operator.eq, "NotEq": operator.ne, "Lt": operator.lt, "LtE": operator.le, "Gt": operator.gt,
       "GtE": operator.ge}
OP_TEXT = {"Eq": "==", "NotEq": "!=", "Lt": "<", "LtE": "<=", "Gt": ">", "GtE": ">="}
_NUM = (bool, int, float, Fraction, np.integer, np.floating, np.bool_)


class Ctx:
    """One valued run (one probed call): rules, the comparison log, the divisions log, the basis values."""

    def __init__(self, run=None, rules=None):
        self.run = run
        self.rules = dict(RULES_DEFAULT, **(rules or {}))
        self.log = []          # one dict per comparison (kind a / b)
        self.divisions = []    # structural-zero (and, rule off, value-zero) divisions
        self.basis = {}        # basis -> Fraction
        self.sources = {}      # transcription name -> source text (for site lines)

    def stop(self, op, cls, detail=""):
        if self.run is not None:
            self.run.stop(op, cls, detail=detail)
        raise RuntimeError(f"{cls}: {op} ({detail})")


_ACTIVE: list[Ctx] = []


def active() -> Ctx:
    if not _ACTIVE:
        _ACTIVE.append(Ctx())
    return _ACTIVE[-1]


# ---------------------------------------------------------------- item 1: the valued form


def is_const(x) -> bool:
    """Structurally a constant form: a number, or a form with no basis term."""
    if isinstance(x, LinearForm):
        return not x.coef
    return isinstance(x, _NUM)


def const_of(x):
    """The constant of a structurally constant operand (a basis-free form is the number 0)."""
    return 0 if isinstance(x, LinearForm) else x


def value_of(x, ctx: Ctx | None = None) -> Fraction:
    if isinstance(x, ValuedForm):
        return x.value
    if isinstance(x, LinearForm):
        if not x.coef:
            return Fraction(0)
        (ctx or active()).stop("a form without a value", OTHER, detail="unvalued form in a valued run")
    if isinstance(x, Opaque):
        (ctx or active()).stop("the value of a nonlinear value", BRANCH)
    if isinstance(x, _NUM):
        return Fraction(x.item() if isinstance(x, np.generic) else x)
    (ctx or active()).stop(f"the value of a {type(x).__name__}", OTHER)


class ValuedForm(LinearForm):
    """A LinearForm with its exact value at the probed inputs (module docstring, item 1)."""
    __slots__ = ("value", "ctx")

    def __init__(self, coef, run, meta=None, value=Fraction(0), ctx=None):
        super().__init__(coef, run, meta)
        self.value = Fraction(value)
        self.ctx = ctx

    @classmethod
    def of(cls, f: LinearForm, value, ctx):
        return cls(f.coef, f.run, f.meta, value, ctx)

    def _lin(self, o, sign):
        r = LinearForm._lin(self, o, sign)
        if r is self or not isinstance(r, LinearForm) or isinstance(r, ValuedForm):
            return r
        return ValuedForm.of(r, self.value + sign * value_of(o, self.ctx), self.ctx)

    def _scale(self, s, sm, div=False):
        r = LinearForm._scale(self, s, sm, div)
        return ValuedForm.of(r, self.value / s if div else self.value * s, self.ctx)

    def __neg__(self):
        return ValuedForm(dict((b, -v) for b, v in self.coef.items()), self.run, self.meta, -self.value, self.ctx)

    def __truediv__(self, o):
        if isinstance(o, LinearForm):
            if not o.coef:
                self.ctx.stop("divide by the zero form", OTHER, detail="structurally zero divisor")
            return _form_division(self, o, self.ctx)
        return LinearForm.__truediv__(self, o)

    def __rtruediv__(self, o):
        if not self.coef:
            self.ctx.stop("divide by the zero form", OTHER, detail="structurally zero divisor")
        return _form_division(o, self, self.ctx)

    def __repr__(self):
        return f"ValuedForm({form_text(self)} = {self.value})"


def _form_division(num, den, ctx: Ctx):
    """num / den, den a form that is not structurally zero (item 4)."""
    site = _site_here()
    if is_const(num) and const_of(num) == 0:
        ctx.divisions.append({"site": site, "numerator": "structural 0", "divisor": form_text(den), "result": "0"})
        return 0
    if not ctx.rules["structural_zero"] and not isinstance(num, Opaque) and value_of(num, ctx) == 0:
        # RULE OFF (negative control only): a numerator whose value is 0 is read as 0
        ctx.divisions.append({"site": site, "numerator": f"value 0 ({form_text(num)})", "divisor": form_text(den),
                              "result": "0 (value-zero read: rule off)"})
        return 0
    if isinstance(num, LinearForm):
        return LinearForm.__truediv__(LinearForm(num.coef, num.run, num.meta), LinearForm(den.coef, den.run, den.meta))
    return LinearForm.__rtruediv__(LinearForm(den.coef, den.run, den.meta), num)


def form_text(x) -> str:
    if isinstance(x, LinearForm):
        if not x.coef:
            return "0"
        return " + ".join(f"{v}*{_btext(b)}" for b, v in sorted(x.coef.items(), key=lambda kv: str(kv[0])))
    if isinstance(x, Opaque):
        return f"Opaque({x.origin['op']})"
    if isinstance(x, _NUM):
        return str(Fraction(x.item() if isinstance(x, np.generic) else x))
    return type(x).__name__


def _btext(b):
    return b if isinstance(b, str) else b[0] + "[" + ",".join(map(str, b[1:])) + "]"


def normal(x):
    """The arm-rule normal form: ('const', c), ('form', coefficients) or ('other', text) (never identical)."""
    if isinstance(x, LinearForm) and x.coef:
        return ("form", tuple(sorted(((str(b), v) for b, v in x.coef.items()))))
    if is_const(x):
        return ("const", Fraction(const_of(x)))
    return ("other", form_text(x))


def identical(a, b) -> bool:
    na, nb = normal(a), normal(b)
    return na[0] != "other" and na == nb


# ---------------------------------------------------------------- item 2 and 3: the hooks


_SITE = [None]   # (transcription name, line) of the innermost hook call


def _site_here():
    return None if _SITE[0] is None else dict(_SITE[0])


def _site(name, line):
    ctx = active()
    src = ctx.sources.get(name, "").splitlines()
    text = src[line - 1] if 0 < line <= len(src) else ""
    cite = text.split("# ", 1)[1].split(" ", 1)[0] if "# " in text else None
    return {"transcription": name, "line": line, "statement": text.split("  #", 1)[0].strip(), "mirrors": cite}


def cmp_hook(name, line, op, left, right):
    ctx = active()
    site = _site(name, line)
    _SITE[0] = site
    if isinstance(left, Opaque) or isinstance(right, Opaque):
        ctx.stop(f"compare {OP_TEXT[op]} on a nonlinear value", BRANCH)
    if is_const(left) and is_const(right):
        res = bool(OPS[op](const_of(left), const_of(right)))
        rec = {"site": site, "kind": "a", "op": OP_TEXT[op], "operands": [form_text(left), form_text(right)],
               "branch": res}
    else:
        res = bool(OPS[op](value_of(left, ctx), value_of(right, ctx)))
        rec = {"site": site, "kind": "b", "op": OP_TEXT[op], "operands": [form_text(left), form_text(right)],
               "branch": res, "arms_identical": None, "arm_true": None, "arm_false": None, "arm_note": None}
    ctx.log.append(rec)
    return res


def _eval_arm(ctx, thunk):
    """(result, exception) of one arm; a probe raise inside a non-selected arm is taken back off the run."""
    n = len(ctx.run.raises) if ctx.run is not None else 0
    try:
        return thunk(), None
    except BaseException as e:  # noqa: BLE001 - the arm's outcome is what the rule compares
        if ctx.run is not None:
            del ctx.run.raises[n:]
        return None, e


def ifexp_hook(name, line, test, body, orelse, pure):
    ctx = active()
    mark = len(ctx.log)
    t = bool(test())
    bs = [r for r in ctx.log[mark:] if r["kind"] == "b"]
    if not bs or not ctx.rules["arm_rule"]:
        for r in bs:
            r["arm_note"] = "arm rule off (negative control)"
        return body() if t else orelse()
    if not pure:
        for r in bs:
            r.update(arms_identical=False, arm_note="an arm has a call: not evaluated twice (fail closed)")
        return body() if t else orelse()
    first, second = (body, orelse) if t else (orelse, body)
    chosen = first()                    # the selected arm, as the original runs it (a raise propagates)
    other, exc = _eval_arm(ctx, second)
    a_true, a_false = (chosen, other) if t else (other, chosen)
    same = exc is None and identical(a_true, a_false)
    for r in bs:
        r.update(arms_identical=same,
                 arm_true=form_text(a_true) if (t or exc is None) else f"raises {type(exc).__name__}",
                 arm_false=form_text(a_false) if (not t or exc is None) else f"raises {type(exc).__name__}")
    return chosen


def iftest_hook(name, line, test):
    ctx = active()
    mark = len(ctx.log)
    t = bool(test())
    for r in ctx.log[mark:]:
        if r["kind"] == "b":
            if ctx.rules["arm_rule"]:
                r.update(arms_identical=False, arm_note="if-statement arms: both arms cannot be computed (fail closed)")
            else:
                r["arm_note"] = "arm rule off (negative control)"
    return t


class _Rewrite(ast.NodeTransformer):
    def __init__(self, name):
        self.name = name

    def _lit(self, v, node):
        return ast.copy_location(ast.Constant(v), node)

    def _call(self, fn, args, node):
        return ast.copy_location(ast.Call(ast.Name(fn, ast.Load()), args, []), node)

    def _thunk(self, expr):
        return ast.copy_location(ast.Lambda(ast.arguments([], [], None, [], [], None, []), expr), expr)

    def visit_Compare(self, node):
        self.generic_visit(node)
        if len(node.ops) != 1:
            raise ValueError(f"chained comparison at line {node.lineno}: not supported")
        return self._call("__vf_cmp__", [self._lit(self.name, node), self._lit(node.lineno, node),
                                         self._lit(type(node.ops[0]).__name__, node), node.left,
                                         node.comparators[0]], node)

    def visit_IfExp(self, node):
        pure = not any(isinstance(n, (ast.Call, ast.NamedExpr, ast.Await, ast.Yield, ast.YieldFrom))
                       for arm in (node.body, node.orelse) for n in ast.walk(arm))
        self.generic_visit(node)
        return self._call("__vf_ifexp__", [self._lit(self.name, node), self._lit(node.lineno, node),
                                           self._thunk(node.test), self._thunk(node.body), self._thunk(node.orelse),
                                           self._lit(pure, node)], node)

    def _test(self, node):
        self.generic_visit(node)
        node.test = self._call("__vf_iftest__", [self._lit(self.name, node), self._lit(node.lineno, node),
                                                 self._thunk(node.test)], node)
        return node

    visit_If = visit_While = _test


def instrument(name: str, source: str):
    """The function `name` of `source`, every comparison, conditional expression and if/while test routed through
    the hooks; line numbers are the source's."""
    tree = _Rewrite(name).visit(ast.parse(source))
    ast.fix_missing_locations(tree)
    ns = {"__vf_cmp__": cmp_hook, "__vf_ifexp__": ifexp_hook, "__vf_iftest__": iftest_hook}
    exec(compile(tree, f"<transcription {name}>", "exec"), ns)  # noqa: S102 - our own source
    fn = ns[name]
    fn.vf_source = (name, source)
    return fn


class use:
    """Context manager: make `ctx` the active one and register the instrumented functions' sources."""

    def __init__(self, ctx: Ctx, *fns):
        self.ctx = ctx
        for f in fns:
            n, s = f.vf_source
            ctx.sources[n] = s

    def __enter__(self):
        _ACTIVE.append(self.ctx)
        return self.ctx

    def __exit__(self, *exc):
        _ACTIVE.pop()
        _SITE[0] = None
        return False


# ---------------------------------------------------------------- the valued step (wraps a probe step map)


def _objs(x):
    return x.a if isinstance(x, ProbeArray) else x


def valued_step(inner, y_value, rhs_value, fns=(), rules=None, ctxs=None):
    """A step map for physverify.stepmap.recognise.collect: step(t, y, h, f) that turns the probe's fresh forms into
    ValuedForms (y entry idx -> y_value(idx); each k_j -> rhs_value(t, values of its stage argument) elementwise),
    runs inner(t, y, h, f) under a fresh Ctx (appended to `ctxs`), and checks the lockstep on every stage argument
    and on the output."""

    def step(t, y, h, f):
        ya = _objs(y)
        run = next(e.run for e in np.asarray(ya, dtype=object).flat if isinstance(e, LinearForm))
        ctx = Ctx(run, rules)
        if ctxs is not None:
            ctxs.append(ctx)
        Y = np.empty(np.shape(ya), dtype=object)
        for idx in np.ndindex(*Y.shape):
            e = ya[idx]
            (b,) = e.coef
            v = Fraction(y_value(idx))
            ctx.basis[b] = v
            Y[idx] = ValuedForm.of(e, v, ctx)
        stages = []

        def fv(tt, YY):
            k = _objs(f(tt, YY))
            yy = np.asarray(_objs(YY), dtype=object)
            vals = np.empty(yy.shape, dtype=object)
            for idx in np.ndindex(*yy.shape):
                vals[idx] = value_of(yy[idx], ctx)
            kv = rhs_value(Fraction(tt), vals)
            K = np.empty(np.shape(k), dtype=object)
            for idx in np.ndindex(*K.shape):
                (b,) = k[idx].coef
                ctx.basis[b] = Fraction(kv[idx])
                K[idx] = ValuedForm.of(k[idx], kv[idx], ctx)
            stages.append(yy)
            return ProbeArray(K)

        with use(ctx, *fns):
            out = inner(t, ProbeArray(Y), h, fv)
        ctx.lockstep = lockstep(ctx, stages + [np.asarray(_objs(out), dtype=object)])
        return out
    return step


def lockstep(ctx: Ctx, arrays) -> dict:
    """Every ValuedForm in `arrays`: its carried value equals its coefficients applied to the basis values."""
    n, bad = 0, []
    for a in arrays:
        for e in np.asarray(a, dtype=object).flat:
            if isinstance(e, ValuedForm):
                n += 1
                v = sum((c * ctx.basis[b] for b, c in e.coef.items()), Fraction(0))
                if v != e.value:
                    bad.append(f"{form_text(e)}: carried {e.value}, from the form {v}")
    return {"forms_checked": n, "mismatches": bad, "ok": not bad}


# ---------------------------------------------------------------- summary of one run's logs


def summary(ctxs) -> dict:
    """Comparison log over the runs: counts per kind, per site, every value-decided comparison with its arms."""
    recs = [r for c in ctxs for r in c.log]
    per_site = {}
    for r in recs:
        s = r["site"]
        key = f"{s['transcription']} line {s['line']} ({s['mirrors']}) {r['op']} kind {r['kind']}"
        d = per_site.setdefault(key, {"count": 0, "branches": {}})
        d["count"] += 1
        d["branches"][str(r["branch"])] = d["branches"].get(str(r["branch"]), 0) + 1
    b = [r for r in recs if r["kind"] == "b"]
    return {"rules": ctxs[0].rules if ctxs else dict(RULES_DEFAULT),
            "counts": {"a": sum(r["kind"] == "a" for r in recs), "b": len(b)},
            "per_site": per_site,
            "value_decided": [{k: r[k] for k in ("site", "op", "operands", "branch", "arms_identical", "arm_true",
                                                 "arm_false", "arm_note")} for r in b],
            "all_b_arms_identical": all(r["arms_identical"] is True for r in b),
            "divisions": [d for c in ctxs for d in c.divisions],
            "lockstep": {"forms_checked": sum(c.lockstep["forms_checked"] for c in ctxs if hasattr(c, "lockstep")),
                         "ok": all(c.lockstep["ok"] for c in ctxs if hasattr(c, "lockstep")),
                         "mismatches": [m for c in ctxs if hasattr(c, "lockstep") for m in c.lockstep["mismatches"]]}}


def gradable(res: dict, summ: dict) -> tuple[bool, str]:
    """Item 3: a table is graded only if the reused probe read one (RK-FORM) and, with the arm rule on, both arms
    were identical at every value-decided comparison; the lockstep must hold."""
    if res.get("verdict") != "RK-FORM":
        return False, f"the reused probe returned {res.get('verdict')}" + (
            f" ({res.get('class')}: {res.get('op')})" if res.get("class") else "")
    if not summ["lockstep"]["ok"]:
        return False, "lockstep check failed (a carried value differs from its form)"
    if summ["rules"]["arm_rule"] and not summ["all_b_arms_identical"]:
        n = sum(1 for r in summ["value_decided"] if r["arms_identical"] is not True)
        return False, f"arm rule: {n} value-decided comparison(s) with arms not identical"
    if not summ["value_decided"]:
        return True, "no value-decided comparison"
    return True, ("both arms identical at every value-decided comparison" if summ["rules"]["arm_rule"] else
                  "arm rule OFF: arms not checked")
