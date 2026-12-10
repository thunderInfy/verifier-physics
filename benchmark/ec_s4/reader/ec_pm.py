"""A3' (draft, not frozen): package methods of math names judged by what they compute (ADDENDUM_READER_3.md).

A same-source method that shadows or extends a math function the reader interprets (PM_NAMES) or a registered
log-mean helper (HELPERS) is accepted only when its body is READ and shown to compute the mathematical function on
the domain where the reader evaluates that function. What "shown" means is a short, closed list of reductions:

  M1 Base forward      `f(x) = Base.f(x)` (the parameters in order, nothing else): Base's own f.
  M2 LLVM intrinsic    `ccall("<intrinsic>", llvmcall, T, (T,), x)` with <intrinsic> in INTRINSICS mapped to f
                       (the trusted base; minimal: llvm.sqrt.* and llvm.log.*).
  M3 domain guard      `c ? a : b`, `if c a else b end`, or `if c return a end; return b`, where c compares the
                       parameter with zero (`x < zero(x)`, `x < 0`, `0 > x`, `x <= 0.0`, ...) and is decided on f's
                       domain (DOMAINS): only the branch taken there is read, and it must reduce.
  M4 promote forward   (helpers) `f(x, y) = f(promote(x, y)...)`: the call goes to another method of f after
                       promote, which is itself judged.
  M5 log-mean body     (helpers) the body, read with x, y positive atoms, is the log mean (resp. its reciprocal):
                       either `x == y ? x : <exact formula>` or a branch `f2 < K` with f2 formally ((x - y)/(x + y))^2
                       whose near branch is the truncated series (x + y) / sum_{k<=n} 2 f2^k / (2k + 1) (resp. its
                       reciprocal) with truncation error <= 2^-52 on f2 < K, and whose far branch is formally the
                       exact formula. A body with no branch at x = y (0/0 there) is not the log mean.

Number types (A3'-3): every method of the name whose positional arguments are all numeric or wider (R2's
classification) must reduce; a method with a non-number argument type (a vector type of the package, a SIMD type)
takes no number and is listed as excluded. If a number method does not reduce and it differs on a numeric argument
from another number method, the reason is R2's 'type-specialised dispatch'; otherwise 'operator overload'.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from fractions import Fraction

import ec_jl as J
from ec_poly import RF, as_monomial, rf_equal

PM_NAMES = frozenset({"sqrt", "log", "exp", "abs", "max", "min", "sign", "inv", "muladd", "fma", "^"})
HELPERS = frozenset({"ln_mean", "inv_ln_mean"})
# names whose call the reader refuses anyway (R0.8, the N3 non-smooth list): a module-local definition the reading
# never names cannot change a value read (A3'-1, unused)
UNUSED_OK = frozenset({"exp", "abs", "max", "min", "sign"})
# M2: the trusted base. Each maps an LLVM intrinsic name to the math function it computes (IEEE square root, natural
# logarithm), in the intrinsic's own float type.
INTRINSICS = {"llvm.sqrt.f64": "sqrt", "llvm.sqrt.f32": "sqrt", "llvm.sqrt.f16": "sqrt",
              "llvm.log.f64": "log", "llvm.log.f32": "log", "llvm.log.f16": "log"}
# M2 (C1): the intrinsic's suffix is its float type T; the ccall's return type, its argument tuple, the method's
# parameter type and a return-type annotation must all be that T
SUFFIX_TYPES = {"f64": "Float64", "f32": "Float32", "f16": "Float16"}
# M3: where the reader evaluates the function (N1/D3: a positive monomial, or a non-negative literal-only value for
# sqrt and the literal 1 for log): (lower bound, bound included)
DOMAINS = {"sqrt": (Fraction(0), True), "log": (Fraction(0), False)}
# M3-M5 read comparisons, zero, arithmetic, promote, convert, ... with Base's meaning: if the source defines a method
# of one of these names that a number can select, those reductions are not made
TRUSTED = frozenset({"<", "<=", ">", ">=", "==", "isless", "zero", "one", "oftype", "convert", "promote", "+", "-",
                     "*", "/", "^", "muladd", "fma"})
SERIES_TOL = Fraction(1, 2 ** 52)
SERIES_MAX_TERMS = 12
X, Y = "rho_L", "rho_R"          # positive atoms standing for a helper's two arguments (M5)


class NotReduced(Exception):
    pass


@dataclass
class Judgment:
    name: str
    ok: bool
    code: str | None = None          # 'operator overload' | 'type-specialised dispatch' | 'external call'
    detail: str = ""
    methods: list = field(default_factory=list)      # accepted number methods: {"loc", "signature", "how",
    #                                                  "assumes": [C2 records: M2 intrinsic, M5 series bound]}
    excluded: list = field(default_factory=list)     # methods taking no number: {"loc", "signature", "why"}
    failed: list = field(default_factory=list)       # {"loc", "signature", "why"}

    def as_json(self):
        return {"name": self.name, "ok": self.ok, "code": self.code, "detail": self.detail,
                "methods": self.methods, "excluded": self.excluded, "failed": self.failed}


def signature(fd) -> str:
    return f"{fd.name}({', '.join((p.type_text or 'unannotated') + ('...' if p.vararg else '') for p in fd.params)})"


# ------------------------------------------------------------------------------------------------ the judgment

def judge(src, name) -> Judgment:
    """A3'-1/3: is every same-source number method of `name` the math function (PM_NAMES) or the log mean
    (HELPERS)? Cached on the Source."""
    cache = src.__dict__.setdefault("_pm_cache", {})
    if name not in cache:
        cache[name] = None                      # a cycle (a helper whose log is judged...) does not reduce
        try:
            cache[name] = _judge(src, name)
        except NotReduced as e:
            cache[name] = Judgment(name, False, "operator overload", f"{name} ({e})")
    j = cache[name]
    if j is None:
        return Judgment(name, False, "operator overload", f"{name} (judged inside its own judgment)")
    return j


def _judge(src, name) -> Judgment:
    from ec_reader import _r2_type, _r2_numeric_or_wider     # noqa: PLC0415 (ec_reader imports this module)
    fds = [fd for fd in src.funcs.get(name, []) if fd.owner_struct is None]
    j = Judgment(name, True)
    hidden = src.hidden_why(name, helpers_too=True)
    if hidden:
        return Judgment(name, False, "operator overload", hidden)
    unindexed = src.unindexed_definitions(name)
    if unindexed:
        return Judgment(name, False, "operator overload",
                        f"{name} (a definition the judgment cannot read: {', '.join(unindexed)})")
    number, types = [], {}
    for fd in fds:
        ts = [_r2_type(fd, p) for p in fd.params]
        types[id(fd)] = ts
        if all(_r2_numeric_or_wider(src, t) for t in ts):
            number.append(fd)
        elif not src.module_local(fd):
            # a method added to Base's own function (qualified, or after `import Base: f`) for another type: D8's
            # refusal stands (A3' reads number methods; it does not argue that Base's other callers are unaffected)
            return Judgment(name, False, "operator overload",
                            f"{name} ({signature(fd)} at {fd.loc} extends Base.{name} for a type that is not a "
                            f"number: refused as under D8)")
        else:
            bad = [t for t in ts if not _r2_numeric_or_wider(src, t)]
            j.excluded.append({"loc": fd.loc, "signature": signature(fd),
                               "why": f"takes no number (argument type {', '.join(bad)}; R2's classification)"})
    if name in HELPERS and not fds:
        return Judgment(name, False, "external call",
                        f"{name} (no same-source definition: A3' reads the helper's body, there is none to read)")
    if not number:
        if src.shadows(name):        # also `function sqrt end`: a module-local sqrt with no method at all
            return Judgment(name, False, "operator overload",
                            f"{name} (a module-local {name} with no method for numbers: a call is a MethodError)",
                            excluded=j.excluded)
        return j                                # only methods for other types: Base's own methods answer numbers
    forwards = 0
    for fd in number:
        acc = []                                # C2: what the acceptance of this method assumes (M2, M5 series)
        try:
            if name in HELPERS:
                how = _helper_method(src, fd, name, acc)
                forwards += how.startswith("M4")
            else:
                how = _reduce_method(src, fd, name, acc)
            j.methods.append({"loc": fd.loc, "signature": signature(fd), "how": how, "assumes": acc})
        except NotReduced as e:
            j.failed.append({"loc": fd.loc, "signature": signature(fd), "why": str(e)})
    if not j.failed and name in HELPERS and forwards == len(number):
        j.failed.append({"loc": number[0].loc, "signature": signature(number[0]),
                         "why": "every number method forwards; none computes the value"})
    if not j.failed:
        return j
    j.ok = False
    r2 = []
    for f in j.failed:
        fd = next(x for x in number if x.loc == f["loc"])
        for g in number:
            if g is fd or len(g.params) != len(fd.params):
                continue
            if any(a != b and _r2_numeric_or_wider(src, a) and _r2_numeric_or_wider(src, b)
                   for a, b in zip(types[id(fd)], types[id(g)])):
                r2.append(f"{signature(fd)} at {fd.loc} vs {signature(g)} at {g.loc}")
    first = j.failed[0]
    if r2:
        j.code = "type-specialised dispatch"
        j.detail = (f"{name}: {first['signature']} at {first['loc']} is not {name} ({first['why']}), and a number "
                    f"type selects it over another method: " + "; ".join(dict.fromkeys(r2)))
    else:
        j.code = "operator overload"
        j.detail = f"{name} ({first['signature']} at {first['loc']} not reduced: {first['why']})"
    return j


# ------------------------------------------------------------------------------------------ M1-M3: one method

def _single_expr(fd):
    try:
        body = J.parse_body(fd)
    except J.JuliaParseError as e:
        raise NotReduced(f"body does not parse: {e}")
    stmts = body.args[0]
    if len(stmts) == 1:
        s = stmts[0]
        return s.args[0] if s.kind == "return" and s.args[0] is not None else s
    # `if c return a end; return b`
    if (len(stmts) == 2 and stmts[0].kind == "if" and not stmts[0].args[2] and stmts[0].args[3] is None
            and stmts[1].kind == "return" and stmts[1].args[0] is not None):
        then = stmts[0].args[1].args[0]
        if len(then) == 1 and then[0].kind == "return" and then[0].args[0] is not None:
            return J.N("if", stmts[0].args[0], J.N("block", [then[0].args[0]]), [],
                       J.N("block", [stmts[1].args[0]]), line=stmts[0].line)
    raise NotReduced("body is not one expression")


def _reduce_method(src, fd, name, acc=None):
    if any(p.vararg or p.default is not None for p in fd.params) or fd.kwparams:
        raise NotReduced("varargs, defaults or keywords")
    params = [p.name for p in fd.params]
    if None in params:
        raise NotReduced("an unnamed argument")
    return _reduce(_single_expr(fd), name, params, fd, src, acc)


def _is_param(nd, params):
    return nd.kind == "id" and nd.args[0] in params


def _unparen(nd):
    while nd.kind == "paren":
        nd = nd.args[0]
    return nd


def _untrusted(src, names):
    """M3-M5: the names in `names` of which the source defines a method a number can select (or a definition the
    index did not read)."""
    from ec_reader import _r2_type, _r2_numeric_or_wider     # noqa: PLC0415
    out = []
    for n in sorted(names & TRUSTED):
        fds = [fd for fd in src.funcs.get(n, []) if fd.owner_struct is None]
        if any(all(_r2_numeric_or_wider(src, _r2_type(fd, p)) for p in fd.params) for fd in fds) \
                or src.unindexed_definitions(n):
            out.append(n)
    return out


def _require_trusted(src, names, what):
    bad = _untrusted(src, set(names))
    if bad:
        raise NotReduced(f"{what} reads {', '.join(bad)} with Base's meaning, and the source defines a method of it "
                         f"for numbers")


def _reduce(e, name, params, fd, src=None, acc=None):
    e = _unparen(e)
    if e.kind == "block" and len(e.args[0]) == 1:
        return _reduce(e.args[0][0], name, params, fd, src, acc)
    if e.kind == "call" and not e.args[2]:
        f, args = e.args[0], e.args[1]
        # M1: Base.f(x...) with the parameters in order, in a method of a MODULE-LOCAL f (in a method added to
        # Base.f itself, Base.f(x) is a call of that very function: not a reduction)
        if (f.kind == "field" and f.args[0].kind == "id" and f.args[0].args[0] == "Base" and f.args[1] == name
                and len(args) == len(params) and all(_is_param(a, [p]) for a, p in zip(args, params))):
            if src is not None and not src.module_local(fd):
                raise NotReduced(f"Base.{name}(...) inside a method added to Base.{name} itself")
            return f"M1 forwards to Base.{name}({', '.join(params)})"
        # M2: ccall("llvm.<f>.<suffix>", llvmcall, T, (T,), x), T the suffix's float type
        if f.kind == "id" and f.args[0] == "ccall" and args and args[0].kind == "str":
            intr = args[0].args[0].strip('"')
            if INTRINSICS.get(intr) != name:
                raise NotReduced(f"ccall of {intr!r}, not an intrinsic for {name} in the A3' whitelist")
            if len(args) != 5:
                raise NotReduced(f"ccall of {intr} with {len(args)} arguments, not (name, llvmcall, T, (T,), x)")
            if not (args[1].kind == "id" and args[1].args[0] == "llvmcall"):
                raise NotReduced("ccall that is not an llvmcall")
            if len(params) != 1 or not _is_param(args[4], params):
                raise NotReduced("intrinsic not applied to the parameter")
            _check_intrinsic_types(intr, args[2], args[3], fd)
            if acc is not None:
                acc.append({"kind": "intrinsic", "intrinsic": intr, "function": name})
            return f"M2 LLVM intrinsic {intr} = {name} on {SUFFIX_TYPES[intr.rsplit('.', 1)[1]]} (A3' trusted base)"
    if e.kind == "if" and not e.args[2] and e.args[3] is not None:
        taken, why = _decide_guard(e.args[0], name, params)
        if src is not None:
            c = _unparen(e.args[0])
            _require_trusted(src, set(c.args[0]) | {"zero"} if c.kind == "compare" else {"zero"}, "the guard")
        branch = e.args[1] if taken else e.args[3]
        inner = _reduce(branch, name, params, fd, src, acc)
        return f"M3 {why}, so the value is the other side: {inner}" if not taken else f"M3 {why}: {inner}"
    raise NotReduced(f"{_txt(e)} is none of the A3' reductions")


def _check_intrinsic_types(intr, ret, argtypes, fd):
    """M2 (C1): the intrinsic's float suffix fixes T (f64 Float64, f32 Float32, f16 Float16); the ccall's return type
    and its one-element argument tuple must both be T, and so must the method's parameter type and its return-type
    annotation, if any. Otherwise ccall converts the argument or the result, and the method is not `the IEEE
    function in T` (refused, R0.6 text)."""
    t = SUFFIX_TYPES[intr.rsplit(".", 1)[1]]
    if not (ret.kind == "id" and ret.args[0] == t):
        raise NotReduced(f"{intr} returns {t}; the ccall's return type is {_txt(ret)}")
    tup = _unparen(argtypes) if argtypes.kind == "paren" else None
    if tup is None or tup.kind != "tuple" or len(tup.args[0]) != 1 \
            or not (tup.args[0][0].kind == "id" and tup.args[0][0].args[0] == t):
        raise NotReduced(f"{intr} takes ({t},); the ccall's argument types are {_txt(argtypes)}")
    p = fd.params[0]
    if p.type != t:
        raise NotReduced(f"{intr} is {t} in and out; the method's argument is {p.type_text or 'unannotated'}")
    if fd.rettype is not None and fd.rettype != t:
        raise NotReduced(f"{intr} returns {t}; the method's return type is {fd.rettype}")


def _zero_like(nd, params):
    nd = _unparen(nd)
    if nd.kind == "num":
        from ec_reader import read_literal                     # noqa: PLC0415
        try:
            return read_literal(nd.args[0])[0] == 0
        except ValueError:
            return False
    if nd.kind == "unop" and nd.args[0] == "-":
        return _zero_like(nd.args[1], params)
    return (nd.kind == "call" and nd.args[0].kind == "id" and nd.args[0].args[0] == "zero" and len(nd.args[1]) == 1
            and not nd.args[2])


def _decide_guard(c, name, params):
    """M3: (taken: bool, reason text) for a guard comparing the parameter with zero on the function's domain."""
    c = _unparen(c)
    if name not in DOMAINS or len(params) != 1:
        raise NotReduced(f"a branch in a method of {name} (no domain guard rule for it)")
    if c.kind != "compare" or len(c.args[0]) != 1:
        raise NotReduced(f"branch condition {_txt(c)} is not a comparison with zero")
    op, (a, b) = c.args[0][0], c.args[1]
    flip = {"<": ">", ">": "<", "<=": ">=", ">=": "<=", "≤": "≥", "≥": "≤"}
    if _is_param(_unparen(a), params) and _zero_like(b, params):
        pass
    elif _is_param(_unparen(b), params) and _zero_like(a, params):
        op = flip.get(op, op)
    else:
        raise NotReduced(f"branch condition {_txt(c)} is not the parameter against zero")
    op = {"≤": "<=", "≥": ">="}.get(op, op)
    lo, incl = DOMAINS[name]
    dom = f"x {'>=' if incl else '>'} {lo} ({name}'s domain)"
    # lo is 0 for both domains: x >= 0 or x > 0
    table = {("<", True): False, ("<", False): False, ("<=", False): False, (">=", True): True,
             (">=", False): True, (">", False): True}
    if (op, incl) not in table:
        raise NotReduced(f"`{_txt(c)}` is not decided on {dom}")
    v = table[(op, incl)]
    return v, f"`{_txt(c)}` is {'true' if v else 'false'} on {dom}"


def _txt(nd):
    from ec_reader import _node_text                              # noqa: PLC0415
    return _node_text(nd)


# ------------------------------------------------------------------------------------------ M4, M5: helpers

def _helper_method(src, fd, name, acc=None):
    if len(fd.params) != 2 or any(p.vararg or p.default is not None or p.name is None for p in fd.params) \
            or fd.kwparams:
        raise NotReduced("not two plain positional arguments")
    x, y = (p.name for p in fd.params)
    try:
        body = J.parse_body(fd)
    except J.JuliaParseError as e:
        raise NotReduced(f"body does not parse: {e}")
    stmts = body.args[0]
    if len(stmts) == 1:
        e = stmts[0].args[0] if stmts[0].kind == "return" and stmts[0].args[0] is not None else stmts[0]
        e = _unparen(e)
        if (e.kind == "call" and e.args[0].kind == "id" and e.args[0].args[0] == name and not e.args[2]
                and len(e.args[1]) == 1 and e.args[1][0].kind == "splat"):
            inner = _unparen(e.args[1][0].args[0])
            if (inner.kind == "call" and inner.args[0].kind == "id" and inner.args[0].args[0] == "promote"
                    and not inner.args[2] and len(inner.args[1]) == 2
                    and _is_param(inner.args[1][0], [x]) and _is_param(inner.args[1][1], [y])):
                _require_trusted(src, {"promote", "convert"}, "the promote forward")
                return f"M4 forwards to {name}(promote({x}, {y})...): another method of {name}, judged itself"
    _require_trusted(src, TRUSTED, "the log-mean body")
    return _log_mean_body(src, fd, name, stmts, x, y, acc)


class _Cond:
    def __init__(self, op, left, right, text):
        self.op, self.left, self.right, self.text = op, left, right, text


def _log_mean_body(src, fd, name, stmts, x, y, acc=None):
    paths = _paths(src, stmts, {x: RF.atom(X), y: RF.atom(Y)}, [], set(fd.where))
    ax, ay = RF.atom(X), RF.atom(Y)
    lx, ly = RF.atom(f"lam({X})"), RF.atom(f"lam({Y})")
    exact = (ax - ay) / (lx - ly) if name == "ln_mean" else (lx - ly) / (ax - ay)
    if len(paths) == 1:
        if rf_equal(paths[0][1], exact):
            raise NotReduced("the exact formula with no branch at x = y: 0/0 there, not the log mean")
        raise NotReduced("not the log mean (one path, not the formula)")
    if len(paths) != 2 or any(len(c) != 1 for c, _ in paths) or paths[0][0][0][0] is not paths[1][0][0][0]:
        raise NotReduced(f"{len(paths)} paths: not one branch on one condition")
    cond = paths[0][0][0][0]
    near = next(v for c, v in paths if c[0][1])
    far = next(v for c, v in paths if not c[0][1])
    if not rf_equal(far, exact):
        raise NotReduced(f"the branch where `{cond.text}` is false is not the exact "
                         f"{'log mean' if name == 'ln_mean' else 'reciprocal log mean'}")
    s = ax + ay
    f2 = ((ax - ay) / s) ** 2
    # x == y (either order): the branch taken there must be x, y or (x + y)/2 (resp. their reciprocals), each the
    # extension x at x = y
    if cond.op == "==" and ((rf_equal(cond.left, ax) and rf_equal(cond.right, ay))
                            or (rf_equal(cond.left, ay) and rf_equal(cond.right, ax))):
        means = [ax, ay, s / RF.const(2)]
        if name == "inv_ln_mean":
            means = [RF.const(1) / m for m in means]
        if not any(rf_equal(near, m) for m in means):
            raise NotReduced(f"at x == y the value is not {'x' if name == 'ln_mean' else '1/x'}")
        return f"M5 exact: `{cond.text}` gives the extension at x = y, the exact formula elsewhere"
    op, e, k = cond.op, None, None
    if op in ("<", "<=") and rf_equal(cond.left, f2):
        e, k = cond.left, cond.right.const_value()
    elif op in (">", ">=") and rf_equal(cond.right, f2):
        e, k = cond.right, cond.left.const_value()
    if e is None or k is None or not 0 < k < 1:
        raise NotReduced(f"the branch condition `{cond.text}` is neither x == y nor ((x - y)/(x + y))^2 < K "
                         f"with a constant 0 < K < 1")
    for n in range(1, SERIES_MAX_TERMS + 1):
        p = RF.const(0)
        for i in range(n + 1):
            p = p + RF.const(Fraction(2, 2 * i + 1)) * f2 ** i
        target = s / p if name == "ln_mean" else p / s
        if rf_equal(near, target):
            kk = k * (1 + Fraction(1, 2 ** 50))     # margin for the Float64 rounding of the threshold literal
            bound = kk ** (n + 1) / ((2 * n + 3) * (1 - kk))
            if bound > SERIES_TOL:
                raise NotReduced(f"series with {n + 1} terms for f^2 < {k}: truncation bound {float(bound):.3g} "
                                 f"> 2^-52")
            if acc is not None:
                acc.append({"kind": "series", "helper": name, "terms": n + 1, "K": str(k),
                            "bound": float(bound)})
            return (f"M5 series: exact formula where `{cond.text}` is false; the {n + 1}-term series of the log "
                    f"mean in f^2 = ((x - y)/(x + y))^2 for f^2 < {k} (relative truncation <= {float(bound):.3g} "
                    f"<= 2^-52, [helper:math] M5)")
    raise NotReduced(f"the branch where `{cond.text}` is true is not a truncated series of the "
                     f"{'log mean' if name == 'ln_mean' else 'reciprocal log mean'}")


def _paths(src, stmts, env, conds, tvars):
    """Straight-line reading of a helper body with every data branch split in two: [(conds, value)], conds a list
    of (_Cond, truth). Raises NotReduced on anything outside this small surface."""
    out = []
    env = dict(env)
    for i, s in enumerate(stmts):
        k = s.kind
        if k == "return":
            if s.args[0] is None:
                raise NotReduced("bare return")
            e = _unparen(s.args[0])
            if e.kind == "if":                   # `return c ? a : b`: each branch returns
                br = lambda blk: [J.N("return", x) for x in blk.args[0][-1:]] if blk is not None else []  # noqa
                s = J.N("if", e.args[0], J.N("block", br(e.args[1])), e.args[2],
                        J.N("block", br(e.args[3])) if e.args[3] is not None else None)
                k = "if"
            else:
                return out + [(conds, _ev(src, e, env, tvars))]
        if k == "assign":
            lhs = _unparen(s.args[0])
            if lhs.kind != "id":
                raise NotReduced("assignment target")
            env[lhs.args[0]] = _ev(src, s.args[1], env, tvars)
            continue
        if k == "if":
            if s.args[2]:
                raise NotReduced("elseif in a helper")
            if len(conds) >= 2:
                raise NotReduced("nested branches in a helper")
            c = _cond(src, s.args[0], env, tvars)
            rest = list(stmts[i + 1:])
            out += _paths(src, list(s.args[1].args[0]) + rest, env, conds + [(c, True)], tvars)
            els = list(s.args[3].args[0]) if s.args[3] is not None else []
            out += _paths(src, els + rest, env, conds + [(c, False)], tvars)
            return out
        if i == len(stmts) - 1:
            return out + [(conds, _ev(src, s, env, tvars))]
        raise NotReduced(f"statement {k} in a helper")
    raise NotReduced("no value returned")


def _cond(src, c, env, tvars):
    c = _unparen(c)
    if c.kind != "compare" or len(c.args[0]) != 1:
        raise NotReduced(f"branch condition {_txt(c)} is not one comparison")
    op = {"≤": "<=", "≥": ">="}.get(c.args[0][0], c.args[0][0])
    if op not in ("<", "<=", ">", ">=", "=="):
        raise NotReduced(f"comparison {op}")
    return _Cond(op, _ev(src, c.args[1][0], env, tvars), _ev(src, c.args[1][1], env, tvars), _txt(c))


def _ev(src, e, env, tvars) -> RF:
    from ec_reader import read_literal                            # noqa: PLC0415
    e = _unparen(e)
    k, a = e.kind, e.args
    if k == "num":
        try:
            return RF.const(read_literal(a[0])[0])
        except ValueError as err:
            raise NotReduced(f"literal {a[0]} ({err})")
    if k == "id":
        if a[0] not in env:
            raise NotReduced(f"name {a[0]}")
        return env[a[0]]
    if k == "unop" and a[0] == "-":
        return -_ev(src, a[1], env, tvars)
    if k == "binop" and a[0] in ("+", "-", "*", "/", "^", "//"):
        if a[0] in ("^", "//"):
            from ec_reader import Scanner                             # noqa: PLC0415
            ka, kb = Scanner.int_literal(a[1]), Scanner.int_literal(a[2])
            if a[0] == "//":
                if ka is None or kb is None or kb == 0:
                    raise NotReduced("// of non-literals")
                return RF.const(Fraction(ka, kb))
            if kb is None:
                raise NotReduced("power with a non-integer-literal exponent")
            base = _ev(src, a[1], env, tvars)
            if kb < 0 and base.is_zero():
                raise NotReduced("division by zero")
            return base ** kb
        l, r = _ev(src, a[1], env, tvars), _ev(src, a[2], env, tvars)
        if a[0] == "+":
            return l + r
        if a[0] == "-":
            return l - r
        if a[0] == "*":
            return l * r
        if r.is_zero():
            raise NotReduced("division by zero")
        return l / r
    if k == "macrocall" and a[0] == "evalpoly" and len(a[1]) >= 2:
        z = _ev(src, a[1][0], env, tvars)
        acc = RF.const(0)
        for i, c in enumerate(a[1][1:]):
            acc = acc + _ev(src, c, env, tvars) * z ** i
        return acc
    if k == "call" and not a[2] and a[0].kind == "id":
        f, args = a[0].args[0], a[1]
        if f == "log" and len(args) == 1:
            if src.funcs.get("log") or src.hidden_why("log", helpers_too=True):
                j = judge(src, "log")
                if not j.ok:
                    raise NotReduced(f"its log is the package's log, which is not log: {j.detail}")
            v = _ev(src, args[0], env, tvars)
            r = _log_rf(v)
            if r is None:
                raise NotReduced("log of a value that is not a positive monomial")
            return r
        if f == "convert" and len(args) == 2 and args[0].kind == "id" and (args[0].args[0] in tvars
                                                                          or args[0].args[0] == "Float64"):
            return _ev(src, args[1], env, tvars)
        if f == "oftype" and len(args) == 2:
            return _ev(src, args[1], env, tvars)
        if f in ("zero", "one") and len(args) == 1:
            return RF.const(0 if f == "zero" else 1)
    raise NotReduced(f"{_txt(e)} in a helper")


def _log_rf(v: RF):
    m = as_monomial(v)
    if m is None:
        return None
    c, mono, j = m
    if j:
        return None
    r = RF.const(0)
    if c != 1:
        r = r + RF.atom(f"lam[{c}]")
    for a, e in mono:
        r = r + RF.const(e) * RF.atom(f"lam({a})")
    return r


# ------------------------------------------------------------------------------------- C2: scope in the verdict

_HELPER_VALUE = {"ln_mean": "the exact log mean", "inv_ln_mean": "the exact reciprocal log mean"}


def scope_lines(judgments, settings) -> list:
    """Condition C2: the assumptions that limit what a verdict covers, as lines for the verdict text.

    judgments: accepted ec_pm judgments (as_json) the verdict relied on; settings: preference settings
    ({"setting", "value", ...}) that decided a `@static if`. Lines, in this order:
      - per helper read with an M5 series branch: '<helper> read as the exact log mean; the source's series differs
        by <= <bound> (relative)', the bound K'^(n+1)/((2n+3)(1-K')) (the largest over its methods). A helper whose
        branch is x == y gets no line: it is exact off the diagonal and equal on it.
      - per M2 intrinsic used: 'trusts LLVM intrinsic <name> = IEEE <f>';
      - once, if a preference decided a @static if: 'under the package default preferences: <setting=value, ...>'.
    """
    series, intr = {}, {}
    for j in judgments or []:
        for m in j.get("methods") or []:
            for a in m.get("assumes") or []:
                if a["kind"] == "series":
                    series[a["helper"]] = max(series.get(a["helper"], 0.0), a["bound"])
                elif a["kind"] == "intrinsic":
                    intr[a["intrinsic"]] = a["function"]
    out = [f"{h} read as {_HELPER_VALUE[h]}; the source's series differs by <= {b:.3g} (relative)"
           for h, b in sorted(series.items())]
    out += [f"trusts LLVM intrinsic {i} = IEEE {f}" for i, f in sorted(intr.items())]
    pairs = []
    for s in settings or []:
        v = s["value"]
        p = f"{s['setting']}={str(v).lower() if isinstance(v, bool) else v}"
        if p not in pairs:
            pairs.append(p)
    if pairs:
        out.append("under the package default preferences: " + ", ".join(sorted(pairs)))
    return out


# ------------------------------------------------------------------------------------------ imports, shadowing

_IMPORT_RE = re.compile(r"^[ \t]*import[ \t]+Base[ \t]*(?::(?P<list>[^\n]*)|\.(?P<one>[^\s,]+))", re.M)


def base_imports(texts: dict) -> set:
    """Names imported from Base for extension anywhere in the source (`import Base: a, b`, `import Base.a`)."""
    out = set()
    for t in texts.values():
        for m in _IMPORT_RE.finditer(t):
            if m.group("one"):
                out.add(m.group("one").strip().lstrip(":").strip("()"))
            else:
                for part in m.group("list").split(","):
                    w = part.strip().split()[0] if part.strip() else ""
                    out.add(w.lstrip(":").strip("()"))
    return out
