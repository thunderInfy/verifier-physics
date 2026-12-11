"""EC s4 reader v4, allowance A4 [overload:package-math] with discharge, and the L1 label VERIFIED-UNDER (entry
benchmark/prereg/20261211T103408Z-ec-s4-v4-step1-entry-a4.md).

Two parts.

* A4's judgment of same-source methods (entry 4, 5). It wraps two functions of the v4 reader's ec_pm,
  `_helper_method` (ln_mean / inv_ln_mean) and `_reduce_method` (math names; only sqrt changes), for the duration of
  one call (`judgment()`, a context manager; never at import). The reader tree benchmark/ec_s4/v4/reader is not
  edited. Helpers: A3' M4 and M5-exact (an `x == y` branch) as before; every other body, including one M5 accepts by
  its series, is read by A4: one switch `q op thr` with q in a closed list, thr a positive literal or (amendment
  20261211T134848Z) a local name assigned exactly once before the switch to a float literal, convert(T, literal) or
  T(literal), read as the exact value of its rounding (`_nb_threshold`); amendment 20261211T165642Z: an inline
  literal too is read at the value the comparison executes with (`_inline_threshold`), the comparison's type is read
  from the argument types (`q_types`; another type refused) and recorded; amendment 20261211T201116Z: the body is
  read by an allowlist (`allowlist`, after every other rule: the definition, every statement and expression must be
  what the A4 reading models, anything else refused with its node kind; it replaced the series-side blocklist, the
  rebound-argument check and the threshold's scope scan); amendment 20261211T220131Z: a type with no rank in the
  comparison-type computation, and an inline threshold that is not a literal node, are refused, not a crash
  (`_rank`, `_inline_threshold`); the series side's value is
  not read; the log side must be the exact formula (hypothesis H_L) or is a "wrong log branch" (admitted for the
  reading only; A4 then never returns VERIFIED / VERIFIED-UNDER). sqrt: M2 and M3 acceptances carry H_S ">= 0"; a guard
  decided on x > 0 only (`x <= 0`, `x > 0`) is new and carries H_S "> 0". Refusals keep the A3' reason text.
* A4 on the result (entry 6, 7, 8): the hypotheses the reading relied on, discharged from the key's stated domain
  where possible; VERIFIED (discharged ones printed beside it) or VERIFIED-UNDER <label>; REFUTED kept or found by the
  L2 search (every helper call of the witnessed residual in its log branch, the code's own log branch evaluated);
  else UNKNOWN 'series branch'. G0 for float claims.

  check_key(files, path, system, claim="reals", ext=None, domain=None, out_dir=None, **kw)  -> result (+ "a4")
  judge_package(src, ext)                       -> the A3' tripwire under A4's judgment
  combine(tw, r)                                -> the counted verdict (tripwire_v4.combine + the label)
"""
from __future__ import annotations

import contextlib
import hashlib
import json
import re
from fractions import Fraction
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import svector_ctor as A2  # noqa: E402  (A1 pre-pass + v4 reader + A2, unchanged)
import tripwire_v4 as TW  # noqa: E402

P, C, J = A2.P, A2.C, A2.J
import ec_pm as PM  # noqa: E402  (the v4 reader's; svector_ctor asserts the directory)
import ec_interval as I  # noqa: E402
from ec_poly import RF, rf_equal  # noqa: E402
from ec_reader import read_literal, Scanner  # noqa: E402

assert Path(PM.__file__).resolve().parent == A2.HERE / "reader", PM.__file__   # A2.HERE: v4 (a mutant copy may live elsewhere)

TAG_SQRT = "overload:package-math:sqrt"
TAG_HELPER = {"ln_mean": "overload:package-math:ln_mean", "inv_ln_mean": "overload:package-math:inv_ln_mean"}
G0_REASON = ("G0: the key's claim is about floating-point behaviour; A4 reads a package method under a hypothesis "
             "over R")
SERIES_REASON = "series branch: no counterexample point where every helper call is in its log branch"
MARGIN = 1 + Fraction(1, 2 ** 50)         # entry 7: q strictly above thr (1 + 2^-50) at a witness
DEFAULT_POSITIVE = {"euler": {"rho", "p", "G"}, "swe": {"h", "g"}, "burgers": set(), "advection": set()}
READER_POSITIVE = {"rho", "p", "h", "G", "g"}
Q_TEXT = {"f2": "((x - y)/(x + y))^2", "ratio_xy": "|x/y - 1|", "ratio_yx": "|y/x - 1|", "diff": "|x - y|"}
CONSISTENCY_NOTE = ("consistency (i) is read at u_ll = u_rr, where a helper call whose two arguments are the same "
                    "expression of the L and R states is on the diagonal, in its series branch: not covered")


class Refuse(Exception):
    pass


# ================================================================================================ the judgment

LOG = []          # A4's own refusal reasons during one call (the reader keeps the A3' text)


def _tree(nd, env, x, y, tvars):
    """A small expression tree of a helper-body expression, names substituted (entry 4: read like an A3' body)."""
    nd = PM._unparen(nd)
    k, a = nd.kind, nd.args
    if k == "num":
        try:
            read_literal(a[0])
        except ValueError as e:
            raise Refuse(f"literal {a[0]} ({e})")
        return ["c", a[0]]
    if k == "id":
        if a[0] == x:
            return ["x"]
        if a[0] == y:
            return ["y"]
        if a[0] in env:
            if env[a[0]] is None:
                raise Refuse(f"name {a[0]} bound to an expression A4 does not read")
            return env[a[0]]
        raise Refuse(f"name {a[0]}")
    if k == "unop" and a[0] in ("-", "+"):
        t = _tree(a[1], env, x, y, tvars)
        return ["neg", t] if a[0] == "-" else t
    if k == "binop" and a[0] in ("+", "-", "*", "/"):
        return [a[0], _tree(a[1], env, x, y, tvars), _tree(a[2], env, x, y, tvars)]
    if k == "binop" and a[0] == "^":
        e = Scanner.int_literal(a[2])
        if e is None:
            raise Refuse("power with a non-integer-literal exponent")
        return ["^", _tree(a[1], env, x, y, tvars), e]
    if k == "call" and not a[2] and a[0].kind == "id":
        f, args = a[0].args[0], a[1]
        if f in ("log", "abs") and len(args) == 1:
            return [f, _tree(args[0], env, x, y, tvars)]
        if f == "convert" and len(args) == 2 and args[0].kind == "id" and (args[0].args[0] in tvars
                                                                          or args[0].args[0] == "Float64"):
            return _tree(args[1], env, x, y, tvars)
        if f == "oftype" and len(args) == 2:
            return _tree(args[1], env, x, y, tvars)
        if f in ("zero", "one") and len(args) == 1:
            return ["c", "0" if f == "zero" else "1"]
    raise Refuse(f"{PM._txt(nd)} in a helper")


def tree_rf(t):
    """The tree as an RF in the atoms X, Y (positive) and lam(X), lam(Y) (A3' M5's representation)."""
    op = t[0]
    if op == "x":
        return RF.atom(PM.X)
    if op == "y":
        return RF.atom(PM.Y)
    if op == "c":
        return RF.const(read_literal(t[1])[0])
    if op == "neg":
        return -tree_rf(t[1])
    if op in ("+", "-", "*", "/"):
        a, b = tree_rf(t[1]), tree_rf(t[2])
        if op == "/" and b.is_zero():
            raise Refuse("division by zero")
        return a + b if op == "+" else a - b if op == "-" else a * b if op == "*" else a / b
    if op == "^":
        b = tree_rf(t[1])
        if t[2] < 0 and b.is_zero():
            raise Refuse("division by zero")
        return b ** t[2]
    if op == "log":
        r = PM._log_rf(tree_rf(t[1]))
        if r is None:
            raise Refuse("log of a value that is not a positive monomial")
        return r
    raise Refuse(f"{op} where a smooth expression is needed")


def exact_rf(name):
    ax, ay = RF.atom(PM.X), RF.atom(PM.Y)
    lx, ly = RF.atom(f"lam({PM.X})"), RF.atom(f"lam({PM.Y})")
    return (ax - ay) / (lx - ly) if name == "ln_mean" else (lx - ly) / (ax - ay)


def _q_kind(t):
    """Entry 4(c): which closed-list quantity the switch compares, or Refuse."""
    ax, ay = RF.atom(PM.X), RF.atom(PM.Y)
    one = RF.const(1)
    if t[0] == "abs":
        e = tree_rf(t[1])
        if rf_equal(e, ax / ay - one):
            return "ratio_xy"
        if rf_equal(e, ay / ax - one):
            return "ratio_yx"
        if rf_equal(e, ax - ay) or rf_equal(e, ay - ax):
            return "diff"
        raise Refuse("abs(...) of something other than x/y - 1, y/x - 1 or x - y")
    if rf_equal(tree_rf(t), ((ax - ay) / (ax + ay)) ** 2):
        return "f2"
    raise Refuse("the switch quantity is not ((x - y)/(x + y))^2, |x/y - 1|, |y/x - 1| or |x - y|")


def _value(stmts, env, x, y, tvars):
    """A straight path: assignments, then a return or a final expression -> its tree."""
    env = dict(env)
    for i, s in enumerate(stmts):
        if s.kind == "assign" and PM._unparen(s.args[0]).kind == "id":
            env[PM._unparen(s.args[0]).args[0]] = _tree(s.args[1], env, x, y, tvars)
            continue
        if s.kind == "return":
            if s.args[0] is None:
                raise Refuse("bare return")
            return _tree(s.args[0], env, x, y, tvars)
        if i == len(stmts) - 1 and s.kind not in ("if", "for", "while"):
            return _tree(s, env, x, y, tvars)
        raise Refuse(f"statement {s.kind} on the log side")
    raise Refuse("no value returned")


def _ends_in_return(blk):
    st = blk.args[0]
    return bool(st) and st[-1].kind == "return"


# ------------------------------------------------------------------ amendment 20261211T134848Z: a name-bound thr

FLOAT_FORMATS = {"Float64": (53, -1022, 1023), "Float32": (24, -126, 127), "Float16": (11, -14, 15)}
FLOAT_TYPES = ("Float64", "Float32", "Float16", "BigFloat")
TYPES_PARAM = "Float64 or BigFloat (another T is not covered)"
NB_FIELDS = ("thr_name", "thr_assign", "thr_assign_where", "thr_exact", "thr_types")
# amendment 20261211T165642Z (the executed value): every H_L record carries these
EV_FIELDS = ("thr_value", "thr_exact", "thr_literal_type", "thr_q_types", "thr_cmp")
LIT_FORMAT = {"float64": "Float64", "float32": "Float32"}
UNANNOTATED_Q = ("Float16", "Float32", "Float64", "BigFloat")      # part 2(a): q of an unannotated / Real argument
READ_AS_UNANNOTATED = (None, "Any", "Number", "Real", "AbstractFloat")
RANK = {"Int64": 0, "Float16": 1, "Float32": 2, "Float64": 3, "BigFloat": 4}


def _rank(t):
    """Amendment 20261211T220131Z part 1(a): the rank of a type in the comparison-type computation; a type with no
    rank is refused (UNKNOWN, cause named), not a crash."""
    if t not in RANK:
        raise Refuse(f"the comparison type {t} has no rank: its promotion with the switch quantity is not read")
    return RANK[t]


def round_float(v: Fraction, fmt: str) -> Fraction:
    """v rounded to nearest, ties to even, in the binary format (normal range only; else Refuse)."""
    p, emin, emax = FLOAT_FORMATS[fmt]
    if v == 0:
        return Fraction(0)
    a = abs(v)
    e = a.numerator.bit_length() - a.denominator.bit_length()
    if Fraction(2) ** e > a:
        e -= 1
    elif Fraction(2) ** (e + 1) <= a:
        e += 1
    scaled = a * Fraction(2) ** (p - 1 - e)
    n = scaled.numerator // scaled.denominator
    rem = scaled - n
    if rem > Fraction(1, 2) or (rem == Fraction(1, 2) and n % 2 == 1):
        n += 1
    r = Fraction(n) * Fraction(2) ** (e - (p - 1))
    if e < emin or r >= Fraction(2) ** (emax + 1):
        raise Refuse(f"threshold value {v} is subnormal or not finite in {fmt}")
    return r if v > 0 else -r


def exact_text(v: Fraction) -> str:
    """An exact decimal and the hex float of a binary value."""
    import decimal  # noqa: PLC0415
    with decimal.localcontext() as ctx:
        ctx.prec = 2000
        d = decimal.Decimal(v.numerator) / decimal.Decimal(v.denominator)
        assert d.as_integer_ratio() == (v.numerator, v.denominator)        # exact (a power-of-2 denominator)
        s = format(d.normalize(), "E") if d else "0"
    return f"{s} = {float(v).hex()}"


def _ids(nd):
    return {z.args[0] for z in J.walk_nodes(nd) if z.kind == "id"}


def _nb_threshold(fd, body, lead, nd, tvars):
    """Amendment part 2: the record of a name-bound threshold `nd`, or Refuse(cause)."""
    if nd.kind != "id":
        raise Refuse(f"{PM._txt(nd)} is not an identifier")
    n = nd.args[0]
    if n in {p.name for p in fd.params} | {p.name for p in fd.kwparams}:
        raise Refuse(f"{n} is an argument or a keyword")
    if n in tvars:
        raise Refuse(f"{n} is a type parameter")
    admitted = [s for s in lead if s.kind == "assign" and PM._unparen(s.args[0]).kind == "id"
                and PM._unparen(s.args[0]).args[0] == n]
    # N1's scan: every other assignment / op-assignment of the name (its N4 scope scan, which looked for let, for,
    # local/global/const, macro, closure parameter, nested function and try, is deleted by amendment 20261211T201116Z:
    # the allowlist refuses every one of those kinds anywhere in the body)
    others = []
    for z in J.walk_nodes(body):
        k = z.kind
        if k == "assign" and n in _ids(z.args[0]) and not any(z is s for s in admitted):
            others.append(f"assignment at line {z.line}")
        elif k == "opassign" and n in _ids(z.args[1]):
            others.append(f"op-assignment at line {z.line}")
    if not admitted:
        if others:
            raise Refuse(f"{n} is not assigned before the switch ({'; '.join(others)})")
        raise Refuse(f"{n} is not assigned in the method body (a global or a const)")
    if len(admitted) > 1 or others:
        raise Refuse(f"{n} is bound more than once ({'; '.join(others) or 'two assignments before the switch'})")
    (a,) = admitted
    r = PM._unparen(a.args[1])
    conv = None
    if r.kind == "num":
        lit = r
    elif r.kind == "call" and not r.args[2] and r.args[0].kind == "id":
        f, args = r.args[0].args[0], [PM._unparen(z) for z in r.args[1]]
        if f == "convert" and len(args) == 2 and args[0].kind == "id":
            conv, lit = args[0].args[0], args[1]
        elif f != "convert" and len(args) == 1:
            conv, lit = f, args[0]
        else:
            raise Refuse(f"{n} is assigned from {PM._txt(r)}, not a literal, convert(T, literal) or T(literal)")
        if conv not in tvars and conv not in FLOAT_TYPES:
            raise Refuse(f"{n} = {PM._txt(r)}: {conv} is neither a type parameter nor a concrete float type")
        if lit.kind != "num":
            raise Refuse(f"{n} = {PM._txt(r)}: the converted value is not a literal")
    else:
        raise Refuse(f"{n} is assigned from {PM._txt(r)}, not a literal, convert(T, literal) or T(literal)")
    try:
        v, info = read_literal(lit.args[0])
    except ValueError as e:
        raise Refuse(f"{n} = {PM._txt(r)}: literal {lit.args[0]} ({e})")
    if info["kind"] not in ("float64", "float32"):
        raise Refuse(f"{n} = {PM._txt(r)}: {lit.args[0]} is not a float literal")
    val = round_float(v, "Float64" if info["kind"] == "float64" else "Float32")
    if conv in ("Float32", "Float16"):
        val = round_float(val, conv)
    types = "any" if conv is None else TYPES_PARAM if conv in tvars else conv
    return {"thr_name": n, "thr_text": lit.args[0], "value": val, "thr_assign": PM._txt(r),
            "thr_assign_where": f"{fd.file}:{a.line}", "thr_exact": exact_text(val), "thr_types": types,
            "thr_literal_type": LIT_FORMAT[info["kind"]], "stmt": a,
            "thr_types_set": ({LIT_FORMAT[info["kind"]]} if conv is None else {"Float64", "BigFloat"} if conv in tvars
                              else {conv})}


# ------------------------------------------------------------------ amendment 20261211T165642Z: the executed value

def _inline_threshold(tn):
    """Part 2(b): an inline literal threshold at the value the comparison executes with (a Float64 literal at its
    Float64 rounding, a Float32 one at its Float32 rounding, an integer exactly), and its type."""
    if tn.kind != "num":       # amendment 20261211T220131Z part 1(b): refused, not a crash (read_literal of a node)
        raise Refuse(f"threshold {PM._txt(tn)} is not a literal")
    try:
        v, info = read_literal(tn.args[0])
    except ValueError as e:
        raise Refuse(f"threshold literal {tn.args[0]} ({e})")
    kind = info["kind"]
    if kind == "int":
        return {"value": v, "ltype": "Int64"}
    val = round_float(v, LIT_FORMAT[kind])
    return {"value": val, "ltype": LIT_FORMAT[kind]}


def _consts(t):
    if t[0] == "c":
        yield t[1]
    for k in t[1:]:
        if isinstance(k, list):
            yield from _consts(k)


def q_types(fd, qtree):
    """Part 2(a): the possible types of the switch quantity, from the declared types of the two arguments (a type
    variable already read as its bound by the parser) and the float literals in q's own expression; Refuse when an
    argument's type has a promotion the rule cannot read."""
    per = []
    for p in fd.params:
        if p.type in READ_AS_UNANNOTATED:
            per.append(UNANNOTATED_Q)
        elif p.type in FLOAT_TYPES:
            per.append((p.type,))
        else:
            raise Refuse(f"the switch quantity's type cannot be read (argument {p.name}::{p.type_text}): its "
                         f"promotion and comparison are not read")
    lits = set()
    for c in _consts(qtree):
        k = read_literal(c)[1]["kind"]
        if k in LIT_FORMAT:
            lits.add(LIT_FORMAT[k])
    return {max((a, b, *lits), key=_rank) for a in per[0] for b in per[1]}


def types_text(ts):
    s = sorted(ts, key=_rank)
    return s[0] if len(s) == 1 else ", ".join(s[:-1]) + " or " + s[-1]


# ------------------------------------------------------------------ amendment 20261211T201116Z: the body allowlist

KNOWN_CALLS = ("log", "abs", "convert", "oftype", "zero", "one")
DEF_MACROS = ("inline", "noinline")
SCOPE_KINDS = ("let", "for", "while", "comprehension", "local", "global", "const", "macrocall", "lambda",
               "innerfunction", "try")
OUTSIDE = " is outside the A4 allowlist"


def _outside(nd, what):
    """Refuse a node the allowlist does not hold: the cause names its kind and line."""
    raise Refuse(f"{nd.kind} at line {nd.line or '?'} ({what}){OUTSIDE}")


def allowlist(src, fd, lead, qn, near, far, x, y, tvars, nb):
    """Part 2 of the amendment: refuse the method unless its definition, every statement of the Lead and of both
    sides, and the switch quantity lie in what the A4 reading models (the series side: what ec_pm._ev models and
    what has no effect). Runs after every earlier rule of read_helper has admitted the body."""
    if fd.rettype is not None:
        raise Refuse(f"return type ::{fd.rettype} at line {fd.line} (the conversion of the value is not modelled)"
                     f"{OUTSIDE}")
    for m in fd.macros:
        if m[0] not in DEF_MACROS:
            raise Refuse(f"macro @{m[0]} on the definition at line {m[2]}{OUTSIDE}")
    reserved = set(tvars) | set(FLOAT_TYPES) | set(KNOWN_CALLS)

    def target(s, names):
        t = PM._unparen(s.args[0])
        if t.kind != "id":
            _outside(s, f"assignment to {PM._txt(t)}, not a plain name")
        n = t.args[0]
        if n in (x, y):
            raise Refuse(f"argument {n} is rebound in the body (assignment at line {s.line}){OUTSIDE}")
        if n in reserved:
            raise Refuse(f"assignment to {n} at line {s.line}, a name the reading calls or a type{OUTSIDE}")
        if n in names:
            raise Refuse(f"{n} assigned twice (line {s.line}; single assignment){OUTSIDE}")
        return n

    def expr(nd, names, series):
        k, a = nd.kind, nd.args
        if k == "paren":
            return expr(a[0], names, series)
        if k == "num":
            try:
                read_literal(a[0])
            except ValueError as e:
                return _outside(nd, f"literal {a[0]}: {e}")
            return None
        if k == "id":
            if a[0] not in names and a[0] not in (x, y):
                raise Refuse(f"id at line {nd.line or '?'} (name {a[0]} is not bound before line {nd.line or '?'})"
                             f"{OUTSIDE}")
            return None
        if k == "unop" and a[0] in ("-", "+"):
            return expr(a[1], names, series)
        if k == "binop" and a[0] in ("+", "-", "*", "/"):
            expr(a[1], names, series)
            return expr(a[2], names, series)
        if k == "binop" and a[0] == "^" and Scanner.int_literal(a[2]) is not None:
            return expr(a[1], names, series)
        if k == "binop" and a[0] == "//" and series and Scanner.int_literal(a[1]) is not None \
                and Scanner.int_literal(a[2]) is not None:
            if src.funcs.get("//"):
                raise Refuse(f"// at line {nd.line or '?'}: the source defines a method of //{OUTSIDE}")
            return None
        if k == "macrocall" and series and a[0] == "evalpoly" and len(a[1]) >= 2:
            if any(re.search(r"\bmacro\s+evalpoly\b", t) for t in src.texts.values()):
                raise Refuse(f"@evalpoly at line {nd.line or '?'}: the source defines a macro evalpoly{OUTSIDE}")
            for z in a[1]:
                expr(z, names, series)
            return None
        if k == "call" and a[0].kind == "id" and not a[2] and not any(z.kind == "splat" for z in a[1]):
            f, args = a[0].args[0], [PM._unparen(z) for z in a[1]]
            if f not in KNOWN_CALLS:
                raise Refuse(f"call to {f} at line {nd.line or '?'} (not in the A4 known-function list){OUTSIDE}")
            if f == "abs" and (src.funcs.get("abs") or src.hidden_why("abs", helpers_too=True)):
                j = PM.judge(src, "abs")
                if not j.ok:
                    raise Refuse(f"its abs is the package's abs, which is not abs: {j.detail}")
            if f in ("log", "abs") and len(args) == 1:
                return expr(args[0], names, series)
            if f == "convert" and len(args) == 2 and args[0].kind == "id" and (args[0].args[0] in tvars
                                                                              or args[0].args[0] == "Float64"):
                return expr(args[1], names, series)
            if f == "oftype" and len(args) == 2 and args[0].kind == "id" and (args[0].args[0] in names
                                                                             or args[0].args[0] in (x, y)):
                return expr(args[1], names, series)
            if f in ("zero", "one") and len(args) == 1 and args[0].kind == "id" and (
                    args[0].args[0] in names or args[0].args[0] in (x, y) or args[0].args[0] in tvars
                    or args[0].args[0] in FLOAT_TYPES):
                return None
            return _outside(nd, f"{f} with these arguments")
        return _outside(nd, PM._txt(nd) if k not in SCOPE_KINDS else "a scope, binding or effect")

    lead_names = set()
    for s in lead:
        n = target(s, lead_names)
        if nb is None or s is not nb["stmt"]:       # the threshold's own assignment: the threshold rule models it
            expr(s.args[1], lead_names, False)
        lead_names.add(n)
    expr(qn, lead_names, False)
    for side, series in ((near, True), (far, False)):
        names = set(lead_names)
        for k, s in enumerate(side):
            if s.kind == "assign":
                n = target(s, names)
                expr(s.args[1], names, series)
                names.add(n)
            elif s.kind == "return" and s.args[0] is not None:
                expr(s.args[0], names, series)
                if k != len(side) - 1:
                    raise Refuse(f"statement after a return at line {side[k + 1].line}{OUTSIDE}")
            elif k == len(side) - 1 and s.kind not in ("return", "opassign"):
                expr(s, names, series)
            else:
                _outside(s, "a statement" if s.kind not in SCOPE_KINDS else "a scope, binding or effect")


def read_helper(src, fd, name):
    """Entry 4 for one number method: the A4 record, or Refuse."""
    if len(fd.params) != 2 or any(p.vararg or p.default is not None or p.name is None for p in fd.params) \
            or fd.kwparams:
        raise Refuse("not two plain positional arguments")
    x, y = (p.name for p in fd.params)
    try:
        body = J.parse_body(fd)
    except J.JuliaParseError as e:
        raise Refuse(f"body does not parse: {e}")
    PM._require_trusted(src, PM.TRUSTED, "the log-mean body")
    if src.funcs.get("log") or src.hidden_why("log", helpers_too=True):
        j = PM.judge(src, "log")
        if not j.ok:
            raise Refuse(f"its log is the package's log, which is not log: {j.detail}")
    tvars = set(fd.where)
    stmts = list(body.args[0])
    env, i = {}, 0
    while i < len(stmts) and stmts[i].kind == "assign" and PM._unparen(stmts[i].args[0]).kind == "id":
        try:
            env[PM._unparen(stmts[i].args[0]).args[0]] = _tree(stmts[i].args[1], env, x, y, tvars)
        except Refuse:
            env[PM._unparen(stmts[i].args[0]).args[0]] = None
        i += 1
    if i >= len(stmts):
        raise Refuse("no branch")
    s = stmts[i]
    if s.kind == "return" and s.args[0] is not None and PM._unparen(s.args[0]).kind == "if":
        s = PM._unparen(s.args[0])
        if i != len(stmts) - 1:
            raise Refuse("statements after the returned branch")
        then_s, else_s = list(s.args[1].args[0]), (list(s.args[3].args[0]) if s.args[3] is not None else None)
        if else_s is None:
            raise Refuse("a branch with no else")
    elif s.kind == "if":
        then_s = list(s.args[1].args[0])
        if s.args[3] is not None:
            if i != len(stmts) - 1:
                raise Refuse("statements after an if ... else ... end")
            else_s = list(s.args[3].args[0])
        else:
            if not _ends_in_return(s.args[1]):
                raise Refuse("the branch does not return")
            else_s = list(stmts[i + 1:])
    else:
        raise Refuse("no branch (one path)")
    if s.args[2]:
        raise Refuse("elseif in a helper")
    for blk in (then_s, else_s):
        if any(nd.kind == "if" for st in blk for nd in J.walk_nodes(st)):
            raise Refuse("a second branch")
    c = PM._unparen(s.args[0])
    if c.kind != "compare" or len(c.args[0]) != 1:
        raise Refuse(f"branch condition {PM._txt(c)} is not one comparison")
    op = {"≤": "<=", "≥": ">="}.get(c.args[0][0], c.args[0][0])
    if op not in ("<", "<=", ">", ">="):
        raise Refuse(f"comparison {op}")
    lhs, rhs = (PM._unparen(z) for z in c.args[1])
    nb = None
    if rhs.kind == "num" and lhs.kind != "num":
        qn, tn = lhs, rhs
    elif lhs.kind == "num" and rhs.kind != "num":
        qn, tn = rhs, lhs
        op = {"<": ">", ">": "<", "<=": ">=", ">=": "<="}[op]
    else:
        # amendment 20261211T134848Z: a local name assigned once, before the switch, to a float literal
        found, why = [], []
        for side, z in (("rhs", rhs), ("lhs", lhs)):
            try:
                found.append((side, _nb_threshold(fd, body, stmts[:i], z, tvars)))
            except Refuse as e:
                why.append(str(e))
        if len(found) != 1:
            raise Refuse("threshold not a literal" + (": threshold ambiguous (both sides)" if found else
                                                      ": " + "; ".join(why)))
        side, nb = found[0]
        if side == "rhs":
            qn, tn = lhs, rhs
        else:
            qn, tn = rhs, lhs
            op = {"<": ">", ">": "<", "<=": ">=", ">=": "<="}[op]
    thr_text = tn.args[0] if nb is None else nb["thr_text"]
    lit = _inline_threshold(tn) if nb is None else None     # amendment 20261211T165642Z: the executed value
    thr = lit["value"] if nb is None else nb["value"]
    if thr <= 0:
        raise Refuse(f"threshold {thr_text} is not > 0")
    qtree = _tree(qn, env, x, y, tvars)
    qk = _q_kind(qtree)
    qtypes = q_types(fd, qtree)
    ttypes = {lit["ltype"]} if nb is None else nb["thr_types_set"]
    cmp_text = types_text({max(a, b, key=_rank) for a in qtypes for b in ttypes})
    ev = {"thr_exact": exact_text(thr), "thr_literal_type": lit["ltype"] if nb is None else nb["thr_literal_type"],
          "thr_q_types": types_text(qtypes), "thr_cmp": cmp_text}
    if qk == "f2" and thr >= 1:
        raise Refuse(f"((x - y)/(x + y))^2 < 1 for positive x, y: threshold {thr_text} >= 1, the log branch is "
                     f"never taken")
    # q op thr; the side where q is small (it holds the diagonal) is the series side
    if op in ("<", "<="):
        near, far, hyp_op = then_s, else_s, (">=" if op == "<" else ">")
    else:
        near, far, hyp_op = else_s, then_s, (">" if op == ">" else ">=")
    exact = exact_rf(name)
    try:
        nv = _value(near, env, x, y, tvars)
        if rf_equal(tree_rf(nv), exact):
            raise Refuse("the exact formula is on the side that holds the diagonal (a reversed switch)")
    except Refuse as e:
        if "reversed switch" in str(e):
            raise
    ft = _value(far, env, x, y, tvars)
    is_exact = rf_equal(tree_rf(ft), exact)
    hyp = (f"{Q_TEXT[qk]} {hyp_op} {tn.args[0]} ({ev['thr_literal_type']} literal; exactly {ev['thr_exact']}; "
           f"compared in {cmp_text})")
    extra = {}
    if nb is not None:
        n = nb["thr_name"]
        hyp = (f"{Q_TEXT[qk]} {hyp_op} {n} ({n} = {nb['thr_assign']} at {nb['thr_assign_where']}; exactly "
               f"{nb['thr_exact']}, for T = {nb['thr_types']}; compared in {cmp_text})")
        extra = {k: nb[k] for k in NB_FIELDS}
    # amendment 20261211T201116Z: the allowlist, after every rule above (it replaces the blocklist checks of entry
    # 4(a), amendment 20261211T165642Z part 3 and amendment 20261211T134848Z N4)
    allowlist(src, fd, stmts[:i], qn, near, far, x, y, tvars, nb)
    return {"kind": "a4_helper", "helper": name, "loc": fd.loc, "file": fd.file, "q": qk, "op": hyp_op,
            "thr": thr_text, "thr_value": str(thr), "thr_where": f"{fd.file}:{c.line or s.line}",
            "hypothesis": hyp, "exact": is_exact, "far": ft} | ev | extra


def _decide_gt0(c, params):
    """Entry 5: a guard comparing the parameter with zero that A3' leaves undecided on x >= 0 but that is decided on
    x > 0: (taken, text)."""
    c = PM._unparen(c)
    if c.kind != "compare" or len(c.args[0]) != 1 or len(params) != 1:
        raise Refuse("not one comparison")
    op, (a, b) = c.args[0][0], c.args[1]
    op = {"≤": "<=", "≥": ">="}.get(op, op)
    if PM._is_param(PM._unparen(a), params) and PM._zero_like(b, params):
        pass
    elif PM._is_param(PM._unparen(b), params) and PM._zero_like(a, params):
        op = {"<": ">", ">": "<", "<=": ">=", ">=": "<="}.get(op, op)
    else:
        raise Refuse("not the parameter against zero")
    if op == "<=":
        return False, f"`{PM._txt(c)}` is false on x > 0"
    if op == ">":
        return True, f"`{PM._txt(c)}` is true on x > 0"
    raise Refuse(f"`{PM._txt(c)}` is not one of the x > 0 guards")


@contextlib.contextmanager
def judgment():
    """A4's judgment of helper and sqrt methods in place of A3''s, for the duration of the block."""
    orig_h, orig_r = PM._helper_method, PM._reduce_method

    def helper(src, fd, name, acc=None):
        scratch, how, err = [], None, None
        try:
            how = orig_h(src, fd, name, scratch)
        except PM.NotReduced as e:
            err = e
        if how is not None and not any(a.get("kind") == "series" for a in scratch):
            if acc is not None:
                acc.extend(scratch)
            return how                                 # M4 promote forward, M5 exact (x == y): A4 not used
        try:
            rec = read_helper(src, fd, name)
        except (Refuse, PM.NotReduced) as e:
            LOG.append({"name": name, "loc": fd.loc, "a4": str(e)})
            if err is not None:
                raise err                               # the A3' reason text stands
            raise PM.NotReduced(f"A4: {e} (the series is no longer read as the log mean)")
        if acc is not None:
            acc.append(rec)
        return (f"A4 log branch `{rec['hypothesis']}` (thr {rec['thr']} at {rec['thr_where']}): "
                + ("the exact formula; series branch UNKNOWN" if rec["exact"] else
                   "NOT the exact formula (admitted for the reading only; never VERIFIED)"))

    def reduce_method(src, fd, name, acc=None):
        if name != "sqrt":
            return orig_r(src, fd, name, acc)
        scratch = []
        try:
            how = orig_r(src, fd, name, scratch)
        except PM.NotReduced as e:
            try:
                return _sqrt_gt0(src, fd, acc)
            except (Refuse, PM.NotReduced) as e2:
                LOG.append({"name": name, "loc": fd.loc, "a4": str(e2)})
                raise e
        if acc is not None:
            acc.extend(scratch)
            if how.startswith(("M2", "M3")):
                acc.append({"kind": "a4_sqrt", "op": ">=", "loc": fd.loc, "file": fd.file, "how": how})
        return how

    PM._helper_method, PM._reduce_method = helper, reduce_method
    try:
        yield
    finally:
        PM._helper_method, PM._reduce_method = orig_h, orig_r


def _sqrt_gt0(src, fd, acc):
    if any(p.vararg or p.default is not None for p in fd.params) or fd.kwparams:
        raise Refuse("varargs, defaults or keywords")
    params = [p.name for p in fd.params]
    e = PM._unparen(PM._single_expr(fd))
    if not (e.kind == "if" and not e.args[2] and e.args[3] is not None):
        raise Refuse("not a guard")
    taken, why = _decide_gt0(e.args[0], params)
    c = PM._unparen(e.args[0])
    PM._require_trusted(src, set(c.args[0]) | {"zero"}, "the guard")
    scratch = []
    inner = PM._reduce(e.args[1] if taken else e.args[3], "sqrt", params, fd, src, scratch)
    if acc is not None:
        acc.extend(scratch)
        acc.append({"kind": "a4_sqrt", "op": ">", "loc": fd.loc, "file": fd.file, "how": f"A4 {why}: {inner}"})
    return f"A4 {why} (hypothesis: argument > 0): {inner}"


# ================================================================================================ the trace

KIDS = {"add": (1, 2), "sub": (1, 2), "mul": (1, 2), "div": (1, 2), "neg": (1,), "ln": (1,), "sqrt": (1,),
        "pow": (1,), "ln_mean": (1, 2), "inv_ln_mean": (1, 2)}


def subtree(nodes, i):
    seen, stack = set(), [i]
    while stack:
        k = stack.pop()
        if k in seen:
            continue
        seen.add(k)
        stack.extend(nodes[k][j] for j in KIDS.get(nodes[k][0], ()))
    return seen


def render(nodes, i, memo=None):
    memo = {} if memo is None else memo
    if i in memo:
        return memo[i]
    n = nodes[i]
    op = n[0]
    r = lambda j: render(nodes, n[j], memo)  # noqa: E731
    if op == "atom":
        s = str(n[1])
    elif op == "const":
        s = str(n[1])
    elif op in ("add", "sub", "mul", "div"):
        s = f"({r(1)} {dict(add='+', sub='-', mul='*', div='/')[op]} {r(2)})"
    elif op == "neg":
        s = f"(-{r(1)})"
    elif op == "pow":
        s = f"{r(1)}^{n[2]}"
    elif op in ("ln", "sqrt"):
        s = f"{'log' if op == 'ln' else 'sqrt'}({r(1)})"
    elif op in ("ln_mean", "inv_ln_mean"):
        s = f"{op}({r(1)}, {r(2)})"
    else:
        s = f"<{op}>"
    if len(s) > 240:
        s = s[:237] + "..."
    memo[i] = s
    return s


def atom_base(a):
    return a if a in ("G", "g", "a") else a.split("_")[0]


# ================================================================================================ L2 search

def _iabs(iv):
    if iv.lo >= 0:
        return iv
    if iv.hi <= 0:
        return -iv
    return I.Iv(0, max(-iv.lo, iv.hi))


def q_interval(qk, a, b):
    if qk == "f2":
        return I.ipow(I.div(a - b, a + b), 2)
    if qk == "ratio_xy":
        return _iabs(I.div(a, b) - I.Iv(1))
    if qk == "ratio_yx":
        return _iabs(I.div(b, a) - I.Iv(1))
    return _iabs(a - b)


def tree_iv(t, a, b):
    op = t[0]
    if op == "x":
        return a
    if op == "y":
        return b
    if op == "c":
        return I.Iv(read_literal(t[1])[0])
    if op == "neg":
        v = tree_iv(t[1], a, b)
        return None if v is None else -v
    if op in ("+", "-", "*", "/"):
        u, v = tree_iv(t[1], a, b), tree_iv(t[2], a, b)
        if u is None or v is None:
            return None
        return u + v if op == "+" else u - v if op == "-" else u * v if op == "*" else I.div(u, v)
    if op == "^":
        v = tree_iv(t[1], a, b)
        return None if v is None else I.ipow(v, t[2])
    if op == "log":
        v = tree_iv(t[1], a, b)
        return None if v is None else I.iln(v)
    if op == "abs":
        v = tree_iv(t[1], a, b)
        return None if v is None else _iabs(v)
    return None


def eval_nodes(nodes, point, want, helpers):
    """ec_interval.eval_trace with each helper node evaluated by the code's own log branch (helpers: name -> record
    list; an exact branch uses the reader's exact log mean). Returns (values, {helper node: (a, b)})."""
    memo, hargs = {}, {}

    def val(i):
        if i in memo:
            return memo[i]
        n = nodes[i]
        op = n[0]
        if op in ("ln_mean", "inv_ln_mean"):
            a, b = val(n[1]), val(n[2])
            hargs[i] = (a, b)
            recs = helpers.get(op) or []
            if a is None or b is None:
                r = None
            elif not recs or all(x["exact"] for x in recs):
                r = I.ln_mean(a, b, op == "inv_ln_mean")
            elif len(recs) == 1:
                r = tree_iv(recs[0]["far"], a, b)
            else:
                r = None                    # several methods, one wrong: which runs is not decided here
        elif op == "atom":
            r = I.Iv(point[n[1]]) if n[1] in point else None
        elif op == "const":
            r = I.Iv(Fraction(n[1]))
        elif op in ("add", "sub", "mul", "div"):
            u, v = val(n[1]), val(n[2])
            if u is None or v is None:
                r = None
            else:
                r = u + v if op == "add" else u - v if op == "sub" else u * v if op == "mul" else I.div(u, v)
        elif op == "neg":
            u = val(n[1])
            r = None if u is None else -u
        elif op == "pow":
            u = val(n[1])
            r = None if u is None else I.ipow(u, n[2])
        elif op == "ln":
            u = val(n[1])
            r = None if u is None else I.iln(u)
        elif op == "sqrt":
            u = val(n[1])
            r = None if u is None else I.isqrt_iv(u)
        else:
            r = None
        memo[i] = r
        return r

    return [val(w) for w in want], hargs


def in_log_branch(nodes, rnode, hargs, helpers):
    """Every helper call under the residual node is in its log branch (q strictly above thr (1 + 2^-50) for every
    A4 method of that helper): (ok, records)."""
    recs = []
    for k in sorted(subtree(nodes, rnode)):
        op = nodes[k][0]
        if op not in ("ln_mean", "inv_ln_mean") or not helpers.get(op):
            continue
        a, b = hargs.get(k, (None, None))
        if a is None or b is None:
            return False, recs
        for h in helpers[op]:
            q = q_interval(h["q"], a, b)
            lim = Fraction(h["thr_value"]) * MARGIN
            ok = q.lo > lim
            recs.append({"call": k, "helper": op, "method": h["loc"], "q": h["q"], "q_lo": str(q.lo),
                         "q_hi": str(q.hi), "thr": h["thr"], "in_log_branch": ok})
            if not ok:
                return False, recs
    return True, recs


def mp_residual(nodes, point, rnode, helpers, dps=60):
    """The residual at the point with mpmath (an independent second evaluation for a wrong log branch)."""
    import mpmath as mp
    mp.mp.dps = dps
    memo = {}

    def tv(t, a, b):
        op = t[0]
        if op == "x":
            return a
        if op == "y":
            return b
        if op == "c":
            v = read_literal(t[1])[0]
            return mp.mpf(v.numerator) / v.denominator
        if op == "neg":
            return -tv(t[1], a, b)
        if op in ("+", "-", "*", "/"):
            u, v = tv(t[1], a, b), tv(t[2], a, b)
            return u + v if op == "+" else u - v if op == "-" else u * v if op == "*" else u / v
        if op == "^":
            return tv(t[1], a, b) ** t[2]
        if op == "log":
            return mp.log(tv(t[1], a, b))
        if op == "abs":
            return abs(tv(t[1], a, b))
        raise ValueError(op)

    def val(i):
        if i in memo:
            return memo[i]
        n = nodes[i]
        op = n[0]
        if op == "atom":
            v = Fraction(point[n[1]])
            r = mp.mpf(v.numerator) / v.denominator
        elif op == "const":
            v = Fraction(n[1])
            r = mp.mpf(v.numerator) / v.denominator
        elif op in ("add", "sub", "mul", "div"):
            u, w = val(n[1]), val(n[2])
            r = u + w if op == "add" else u - w if op == "sub" else u * w if op == "mul" else u / w
        elif op == "neg":
            r = -val(n[1])
        elif op == "pow":
            r = val(n[1]) ** n[2]
        elif op == "ln":
            r = mp.log(val(n[1]))
        elif op == "sqrt":
            r = mp.sqrt(val(n[1]))
        elif op in ("ln_mean", "inv_ln_mean"):
            a, b = val(n[1]), val(n[2])
            recs = helpers.get(op) or []
            if recs and not all(x["exact"] for x in recs):
                r = tv(recs[0]["far"], a, b)
            else:
                r = (a - b) / (mp.log(a) - mp.log(b))
                r = 1 / r if op == "inv_ln_mean" else r
        else:
            raise ValueError(op)
        memo[i] = r
        return r

    return val(rnode)


def l2_search(cert, kind, d, helpers):
    """Entry 7: the first candidate point (the reader's witness first, then ec_check.all_candidates in order) and
    recorded residual whose enclosure, with every helper evaluated by its code's log branch, excludes 0 while every
    helper call under it is in its log branch."""
    nodes = cert["trace"]
    residuals = cert["residuals"]
    cands = []
    w = cert.get("witness")
    if w:
        cands.append(("reader", None, Fraction(w["gamma"]), {k: Fraction(v) for k, v in w["point"].items()}))
    cands += C.all_candidates(kind, d, cert.get("direction") == "normal")
    for pas, i, gamma, pt in cands:
        vals, hargs = eval_nodes(nodes, pt, [r["node"] for r in residuals], helpers)
        for r, iv in zip(residuals, vals):
            if iv is None or iv.contains_zero():
                continue
            ok, recs = in_log_branch(nodes, r["node"], hargs, helpers)
            if not ok:
                continue
            return {"pass": pas, "index": i, "gamma": str(gamma), "point": {k: str(v) for k, v in sorted(pt.items())},
                    "residual": {"check": r["check"], "direction": r["direction"], "component": r["component"]},
                    "node": r["node"], "enclosure": [str(iv.lo), str(iv.hi)], "calls": recs}
    return None


# ================================================================================================ A4 on the result

def stated_positive(kind, domain):
    if domain is None:
        return set(DEFAULT_POSITIVE[kind])
    return set(domain.get("positive") or [])


def a4_records(cert):
    helpers, sqrts = {}, []
    for j in (cert.get("static") or {}).get("package_math") or []:
        for m in j.get("methods") or []:
            for a in m.get("assumes") or []:
                if a.get("kind") == "a4_helper":
                    helpers.setdefault(a["helper"], []).append(a)
                elif a.get("kind") == "a4_sqrt":
                    sqrts.append(a)
    return helpers, sqrts


def _sha(read, f):
    t = read.get(f)
    return None if t is None else hashlib.sha256(t.encode("utf-8")).hexdigest()


def hypotheses(cert, read, kind, domain, helpers, sqrts):
    """(label, discharged): the hypotheses of a decided reading, entry 6 and 8."""
    nodes = cert.get("trace") or []
    stated = stated_positive(kind, domain)
    label, discharged = [], []
    for name, recs in sorted(helpers.items()):
        calls = []
        for k, n in enumerate(nodes):
            if n[0] == name:
                calls.append(render(nodes, k) + ("  [on the diagonal: series branch, not covered]"
                                                 if n[1] == n[2] else ""))
        for h in recs:
            label.append({"kind": name, "function": name, "file": h["file"], "file_sha256": _sha(read, h["file"]),
                          "where": h["loc"], "hypothesis": f"{h['hypothesis']} at every call {name}(x, y) of the "
                                                           f"reading (x, y its two arguments); the series branch "
                                                           f"(the other side) is UNKNOWN 'series branch'",
                          "thr": h["thr"], "thr_where": h["thr_where"], "calls": calls}
                         | {k: h[k] for k in NB_FIELDS + ("thr_value",) if k in h and "thr_name" in h}
                         | {k: h[k] for k in EV_FIELDS if k in h})
    if sqrts:
        op = ">" if any(s["op"] == ">" for s in sqrts) else ">="
        files = sorted({s["file"] for s in sqrts})
        und, dis = [], []
        for k, n in enumerate(nodes):
            if n[0] != "sqrt":
                continue
            atoms = {atom_base(nodes[j][1]) for j in subtree(nodes, n[1]) if nodes[j][0] == "atom"}
            pos = atoms & READER_POSITIVE
            (dis if pos <= stated else und).append(f"sqrt({render(nodes, n[1])})")
        rec = {"kind": "sqrt", "function": "sqrt", "file": ", ".join(files),
               "file_sha256": ", ".join(str(_sha(read, f)) for f in files),
               "where": ", ".join(s["loc"] for s in sqrts),
               "hypothesis": f"every sqrt argument {op} 0 (the package sqrt equals Base.sqrt there: "
                             + "; ".join(s["how"] for s in sqrts) + ")"}
        if und:
            label.append(rec | {"calls": und, "discharged_calls": dis})
        else:
            discharged.append(rec | {"calls": dis, "why": "every atom of each argument is stated positive by the "
                                                          "key's domain; the reader evaluates sqrt only at c > 0 "
                                                          "times a monomial in those atoms"})
    used = {atom_base(n[1]) for n in nodes if n[0] == "atom"} & READER_POSITIVE
    for b in sorted(used - stated):
        txt = f"{b} > 0" if b in ("G", "g") else f"{b}_L > 0 and {b}_R > 0"
        label.append({"kind": "domain", "function": None, "file": None, "file_sha256": None, "where": None,
                      "hypothesis": f"{txt} (the reading treats {b} as a positive atom: ln, sqrt, denominators, "
                                    f"helper arguments; the key's stated domain does not give it)"})
    return label, discharged


def check_key(files: dict, path: str, system: str, claim: str = "reals", ext: dict | None = None,
              domain: dict | None = None, out_dir=None, **kw) -> dict:
    """v4 with A4: svector_ctor.check_key (A1 pre-pass, v4 reader, A2) under A4's judgment, then A4 on its result."""
    ext = ext or {}
    LOG.clear()
    with judgment():
        r = A2.check_key(files, path, system, claim=claim, ext=ext, out_dir=out_dir, **kw)
    refusals = list(LOG)
    kind, d = C.SYSTEMS[system]
    cert = r["certificate"]
    helpers, sqrts = a4_records(cert)
    narrow = domain is not None and stated_positive(kind, domain) != set(DEFAULT_POSITIVE[kind])
    rec = {"state": "inactive", "refusals": refusals, "domain": domain,
           "stated_positive": sorted(stated_positive(kind, domain)),
           "helpers": {k: [{x: v for x, v in h.items() if x != "far"} | {"far": json.dumps(h["far"])} for h in hs]
                       for k, hs in helpers.items()},
           "sqrt": sqrts}
    if r["verdict"] not in ("VERIFIED", "REFUTED"):
        return _with(r, rec | {"state": "undecided"})
    if not (helpers or sqrts or narrow):
        return _with(r, rec)
    if claim == "float" and (helpers or sqrts):
        return _with(r, rec | {"state": "G0", "g0": True}, verdict="UNKNOWN", code="G0", reason=G0_REASON)
    pp = P.prepass(files, ext)
    read = pp["files"] if pp["state"] == "rewritten" else files
    tags = set(r["tags"]) | ({TAG_SQRT} if sqrts else set()) | {TAG_HELPER[h] for h in helpers}
    wrong = sorted(h for h, hs in helpers.items() if not all(x["exact"] for x in hs))
    if helpers and (r["verdict"] == "REFUTED" or wrong):
        w = l2_search(cert, kind, d, helpers)
        if w is None:
            if wrong:
                hs = helpers[wrong[0]]
                why = next(x for x in hs if not x["exact"])
                return _with(r, rec | {"state": "refused", "wrong_log_branch": wrong}, verdict="UNKNOWN",
                             code="operator overload",
                             reason=f"A4: {wrong[0]} log branch at {why['loc']} is not the log mean; no "
                                    f"counterexample point found where every call is in its log branch")
            return _with(r, rec | {"state": "refused"}, verdict="UNKNOWN", code="series branch", reason=SERIES_REASON)
        rec["witness"] = w
        same = cert.get("witness") and w["pass"] == "reader"
        if not wrong and not same:
            c2 = json.loads(C.canonical(dict(cert, witness={k: v for k, v in w.items()
                                                            if k not in ("node", "calls")})))
            import ec_recheck  # noqa: PLC0415
            rc = ec_recheck.recheck(c2)
            rec["recheck"] = rc
            if not rc.get("ok"):
                return _with(r, rec | {"state": "refused"}, verdict="UNKNOWN", code="re-check failed",
                             reason="re-check failed")
        if wrong:
            v = mp_residual(cert["trace"], {k: Fraction(x) for k, x in w["point"].items()}, w["node"], helpers)
            lo, hi = Fraction(w["enclosure"][0]), Fraction(w["enclosure"][1])
            ok = (v > 0) == (lo > 0) and float(lo) - 1e-30 <= float(v) <= float(hi) + 1e-30
            rec["mpmath"] = {"value": str(v), "agrees": ok}
            if not ok:
                return _with(r, rec | {"state": "refused"}, verdict="UNKNOWN", code="re-check failed",
                             reason="re-check failed (A4 witness: mpmath disagrees)")
        return _with(r, rec | {"state": "refuted"}, verdict="REFUTED", tags=sorted(tags),
                     reason=None, code=None)
    if r["verdict"] == "REFUTED":
        return _with(r, rec | {"state": "refuted"}, tags=sorted(tags))
    label, discharged = hypotheses(cert, read, kind, domain, helpers, sqrts)
    rec["label"], rec["discharged"] = label, discharged
    if any(h["kind"] in TAG_HELPER for h in label):
        rec["note"] = CONSISTENCY_NOTE
    if label:
        return _with(r, rec | {"state": "verified-under"}, verdict="VERIFIED-UNDER", tags=sorted(tags))
    return _with(r, rec | {"state": "verified"}, tags=sorted(tags))


def _with(r, rec, tags=None, verdict=None, reason=None, code=None):
    cert = dict(r["certificate"])
    rec = dict(rec, incoming_sha256=r["sha256"])
    cert["a4"] = rec
    if tags is not None:
        cert["tags"] = tags
    out = dict(r)
    if verdict is not None:
        cert["reason"], cert["reason_code"] = reason, code
        if verdict != r["verdict"] and verdict != "VERIFIED-UNDER":
            out["recheck"] = None           # A4's own checks are in certificate["a4"] (witness, recheck, mpmath)
        out["verdict"], out["reason"] = verdict, reason
    out["tags"] = cert["tags"]
    out["certificate"] = cert
    out["sha256"] = C.sha256(cert)
    out["a4"] = {"state": rec["state"], "label": rec.get("label") or [], "discharged": rec.get("discharged") or []}
    return out


# ================================================================================================ counted verdict

def judge_package(src_files: dict, ext_files: dict | None = None) -> dict:
    with judgment():
        return TW.judge_package(src_files, ext_files)


def label_text(items):
    out = []
    for h in items:
        s = h["hypothesis"]
        if h.get("function"):
            s = f"{h['function']} ({h['file']} sha256 {h['file_sha256']}, {h['where']}"
            if h.get("thr") is not None:
                s += f"; thr {h['thr']} at {h['thr_where']}"
                if h.get("thr_name"):
                    s += (f", bound to {h['thr_name']} = {h['thr_assign']} at {h['thr_assign_where']}, exactly "
                          f"{h['thr_exact']} for T = {h['thr_types']}")
                elif h.get("thr_exact"):
                    s += f", exactly {h['thr_exact']}" + (f" ({h['thr_literal_type']} literal)"
                                                          if h.get("thr_literal_type") else "")
                if h.get("thr_cmp"):
                    s += f", compared in {h['thr_cmp']}"
            s += f"): {h['hypothesis']}"
        if h.get("calls"):
            s += " [calls: " + ", ".join(h["calls"]) + "]"
        out.append(s)
    return out


def combine(tw: dict, r: dict) -> dict:
    """tripwire_v4.combine, then the label (VERIFIED-UNDER) or the discharged hypotheses (VERIFIED) in the text."""
    with judgment():
        got = TW.combine(tw, r)
    a4 = r.get("a4") or {}
    got["label"] = a4.get("label") if got["verdict"] == "VERIFIED-UNDER" else []
    got["discharged"] = a4.get("discharged") if got["verdict"] in ("VERIFIED", "VERIFIED-UNDER") else []
    if got["verdict"] == "VERIFIED-UNDER":
        got["verdict_text"] += "; under: " + "; ".join(label_text(got["label"]))
        note = (r.get("certificate") or {}).get("a4", {}).get("note")
        if note:
            got["verdict_text"] += f"; {note}"
    if got["discharged"]:
        got["verdict_text"] += "; discharged: " + "; ".join(label_text(got["discharged"]))
    return got
