"""v5 S2: Julia optimized typed IR (Julia 1.13.4, exported by ir_export.jl) -> the exact real-arithmetic values the v4
prover reads, or a refusal. Refuse by default: a statement not on the allowlist below stops the translation with that
statement named.

Values are v4's exact scalars (ec_reader.Sc: an ec_poly.RF and a node of a hash-consed trace), built with v4's Alg,
so the prover (prove.py) and v4's reading of a key (rebuilt from its certificate) are compared in one algebra.

The allowlist (fixed by the team, version-pinned to Julia 1.13.4; see ALLOW below):
  - Float64 add/sub/mul/div/neg_float, muladd_float (read as the real a*b + c: the fused and the unfused reading are
    the same real number), sqrt_llvm (the real square root), lt/le/eq/ne_float (the real comparison: rounding is
    outside the claim). Every operand must be a Float64 value or a Float64 literal.
  - getfield: SVector{N,Float64} `.data`; a Float64 tuple at a literal index the translator checks is in range, with
    no flag, a literal Bool flag (1.10) or a flag that is a `:boundscheck` statement (1.13); the immutable
    equations struct by field name. A read at an index that is not a literal, or out of range, is refused (an
    elided out-of-range read has no real-arithmetic meaning).
  - tuple(Float64...), `new SVector{N,Float64}(tuple)`; in the equations constructor's IR only, `new` of the
    immutable equations struct (the fields' real values are what the constructor computes from a symbolic gamma).
  - `===` of an Int64 value against an Int64 literal (the orientation tests).
  - GotoIfNot / GotoNode / PhiNode / return / `nothing`; no backward jump (no loop).
  - libm log, read as the exact real log of an argument shown positive: the llvmcall foreigncall `llvm.log.f64`
    (name a string or the 1.13 1-tuple) and an `:invoke` of `Base.Math._log`. With `base_log_113=True` (the
    default since S2b, prereg 20261212T120849Z part 1) also an `:invoke` of `Base.Math.log(::Float64)`, the 1.13
    spelling of Base's log (1.13 has no `_log` split: the DomainError check is inside that method), read as the
    real log ONLY when its argument is shown positive by the prover's positivity (the claim's hypotheses rho, p,
    G > 0), i.e. its DomainError guard is proved unreachable; otherwise refused. base_log_113=False refuses it
    always (S2's default, kept to reproduce S2's table).
  - an `:invoke` of anything else is translated only if its own exported IR translates (same rules).
  - Literals: the IR's Float64 constant as its exact binary value.
Refused (each gives the statement): any other intrinsic (incl. fma_float, *_fast, every Int/Float16/Float32
conversion), any other builtin, a dynamic call, a global read, a non-concrete type, a foreigncall other than
llvm.log.f64, a mutable struct (argument or `new`), `fma_emulated` and every other invoke whose IR does not translate.

Branches: a comparison decided by the prover's syntactic positivity (or exactly, for constants) takes one side only;
otherwise both sides are followed, each with the real predicate (true or false) added to the path's conditions.
Throw paths: a path that reaches a never-returning invoke, `throw` or `unreachable` is a throw path (the key is
UNKNOWN [throw path]). A branch decided statically whose dead side is a throw block is recorded as a pruned guard;
only a DomainError guard may be pruned (anything else is a throw path).
"""
from __future__ import annotations

import gzip
import json
import re
import struct
import sys
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v4" / "reader"))
from ec_poly import RF  # noqa: E402
from ec_reader import Alg, Sc, Trace  # noqa: E402

# ------------------------------------------------------------------------------------------------ the allowlist
ARITH = {"add_float": 2, "sub_float": 2, "mul_float": 2, "div_float": 2, "neg_float": 1, "muladd_float": 3}
CMP = {"lt_float", "le_float", "eq_float", "ne_float"}
SQRT = "sqrt_llvm"
LOG_FOREIGN = "llvm.log.f64"
LOG_INVOKE = ("Base.Math", "_log")
LOG_INVOKE_113 = ("Base.Math", "log", "Tuple{typeof(log), Float64}")
DOMAIN_GUARDS = ("throw_complex_domainerror", "DomainError")
SVEC = re.compile(r"^SVector\{(\d+), Float64\}$")
MAX_PATHS = 64
MAX_DEPTH = 20
ALLOW = {
    "intrinsics": sorted(ARITH) + sorted(CMP) + [SQRT],
    "builtins": ["getfield (SVector .data; Float64 tuple at an in-range literal index, flag none / literal Bool / "
                 ":boundscheck statement; immutable equations struct by name)", "tuple(Float64...)",
                 "=== (Int64 value, Int64 literal)"],
    "new": ["SVector{N,Float64}(Float64 tuple)", "the immutable equations struct (constructor IR only)"],
    "libm": [f"foreigncall {LOG_FOREIGN} [llvmcall] (name a string or a 1-tuple)", "invoke Base.Math._log",
             "invoke Base.Math.log(::Float64) with base_log_113 (on by default), only on an argument shown "
             "positive (DomainError guard proved unreachable)"],
    "statements": ["GotoIfNot", "GotoNode", "PhiNode", "return", "nothing", ":boundscheck (as a tuple-read flag)"],
}


class Refuse(Exception):
    """A statement outside the allowlist: the translation stops here."""

    def __init__(self, cat: str, detail: str, where: str = ""):
        super().__init__(f"{cat}: {detail}" + (f" [{where}]" if where else ""))
        self.cat, self.detail, self.where = cat, detail, where


@dataclass
class Ctx:
    """One translation: the algebra, the IR, the options, and what was met on the way."""
    A: Alg
    ir: dict
    base_log_113: bool = True
    sc: dict = field(default_factory=dict)        # trace node -> Sc (the prover walks denominators through it)
    limits: list = field(default_factory=list)    # the prover's own limits met (ln / sqrt of a non-monomial, ...)
    pruned: list = field(default_factory=list)    # statically decided branches whose dead side throws
    targets: dict = field(default_factory=dict)   # name used in `where` -> the exported method key (call sites)
    stats: dict = field(default_factory=dict)     # allowlist entry -> count (what the translation used)


def new_ctx(ir: dict, base_log_113=True) -> Ctx:
    tr = Trace()
    lim = []
    A = Alg(tr, lambda code, detail, loc: lim.append(f"{code}: {detail} ({loc})" if detail else f"{code} ({loc})"))
    return Ctx(A=A, ir=ir, base_log_113=base_log_113, limits=lim)


def load_export(path) -> dict:
    p = Path(path)
    raw = gzip.decompress(p.read_bytes()) if p.suffix == ".gz" else p.read_bytes()
    return json.loads(raw)


# ------------------------------------------------------------------------------------------------ values
# Sc (a Float64), ("int", k), ("bool", b), ("cond", op, a, b) (a real comparison not decided), ("tuple", [Sc..]),
# ("svec", [Sc..]), ("eq", {field: Sc}), ("bc",) (a :boundscheck flag), ("self",), ("lit", repr) (a non-numeric
# literal, e.g. a Val or Symbol argument of _log).

def keep(ctx: Ctx, x: Sc) -> Sc:
    ctx.sc[x.node] = x
    return x


def count(ctx: Ctx, what: str):
    ctx.stats[what] = ctx.stats.get(what, 0) + 1


def f64_exact(hexs: str) -> Fraction:
    v = struct.unpack(">d", bytes.fromhex(hexs[2:]))[0]
    if v != v or v in (float("inf"), float("-inf")):
        raise Refuse("literal", f"non-finite Float64 literal {hexs}")
    return Fraction(v)        # the exact binary value, not the decimal it was written as


def operand(ctx: Ctx, env: dict, a, where: str):
    tag = a[0]
    if tag == "ssa":
        if a[1] not in env:
            raise Refuse("internal", f"%{a[1]} used before it is defined", where)
        return env[a[1]]
    if tag == "arg":
        return env[("arg", a[1])]
    if tag == "f64":
        return keep(ctx, ctx.A.const(f64_exact(a[1])))
    if tag == "int":
        return ("int", a[1])
    if tag == "bool":
        return ("bool", a[1])
    if tag in ("sym", "str", "nothing", "value"):
        return ("lit", json.dumps(a))
    if tag == "global":
        raise Refuse("global", f"read of the global {a[1]}", where)
    raise Refuse("operand", json.dumps(a)[:120], where)


def operand_text(a) -> str:
    """An IR operand as the IR prints it: %i, _n, a Float64 literal as its exact decimal value and hex bits."""
    if a[0] == "ssa":
        return f"%{a[1]}"
    if a[0] == "arg":
        return f"_{a[1]}"
    if a[0] == "f64":
        v = f64_exact(a[1])
        return f"{exact_decimal(v)} [{a[1]}]"
    return json.dumps(a)


def exact_decimal(v: Fraction) -> str:
    """The exact decimal expansion of a dyadic rational (every Float64 value is one)."""
    s = "-" if v < 0 else ""
    v = abs(v)
    k = 0
    while (v * 10 ** k).denominator != 1:
        k += 1
        if k > 1100:
            return s + str(v)
    n = str(int(v * 10 ** k)).rjust(k + 1, "0")
    return s + (n[:-k] + "." + n[-k:] if k else n)


def ir_text(name: str, args: list) -> str:
    return f"{name}({', '.join(operand_text(a) for a in args)})"


def is_f(x) -> bool:
    return isinstance(x, Sc)


# ------------------------------------------------------------------------------------------------ arithmetic
def f_div(ctx: Ctx, x: Sc, y: Sc, where: str) -> Sc:
    if y.rf.is_zero():
        raise Refuse("division", "division by a value that is exactly zero on this path", where)
    p = ctx.A.positive(y)
    return keep(ctx, Sc(x.rf / y.rf, ctx.A.t.add("div", x.node, y.node), None, (x,) if p else ()))


def f_ln(ctx: Ctx, x: Sc, where: str) -> Sc:
    if not ctx.A.positive(x):
        ctx.limits.append(f"log argument not shown positive ({where})")
    return keep(ctx, ctx.A.ln(x, where))


def arith(ctx: Ctx, name: str, xs: list, where: str) -> Sc:
    A = ctx.A
    if name == "add_float":
        return keep(ctx, A.add(*xs))
    if name == "sub_float":
        return keep(ctx, A.sub(*xs))
    if name == "mul_float":
        return keep(ctx, A.mul(*xs))
    if name == "div_float":
        return f_div(ctx, xs[0], xs[1], where)
    if name == "neg_float":
        return keep(ctx, A.neg(xs[0]))
    # muladd_float(a, b, c): fused (one rounding) and unfused (two) are both the real a*b + c
    return keep(ctx, A.add(keep(ctx, A.mul(xs[0], xs[1])), xs[2]))


def decide(ctx: Ctx, op: str, a: Sc, b: Sc):
    """True / False when the real comparison is decided (exactly for constants, else by syntactic positivity of a
    difference, the prover's own positivity), None otherwise."""
    A = ctx.A
    d = A.sub(b, a)          # b - a
    ca, cb = a.rf.const_value(), b.rf.const_value()
    if ca is not None and cb is not None:
        return {"lt_float": ca < cb, "le_float": ca <= cb, "eq_float": ca == cb, "ne_float": ca != cb}[op]
    zero = d.rf.is_zero()
    pos = (not zero) and A.positive(d)                    # b > a
    neg = (not zero) and A.positive(A.sub(a, b))          # a > b
    if op == "lt_float":
        return True if pos else (False if (neg or zero) else None)
    if op == "le_float":
        return True if (pos or zero) else (False if neg else None)
    eq = True if zero else (False if (pos or neg) else None)
    if eq is None:
        return None
    return eq if op == "eq_float" else (not eq)


# ------------------------------------------------------------------------------------------------ statements
def st_where(name: str, i: int) -> str:
    return f"{name} stmt {i}"


def check_type(st: dict, where: str):
    if st["op"] in ("call", "invoke", "new", "foreigncall", "phi", "pi", "copy", "literal", "boundscheck"):
        if not st["bottom"] and not st["concrete"]:
            raise Refuse("non-concrete", f"type {st['type']}", where)


def getfield(ctx: Ctx, env: dict, st: dict, where: str):
    args = st["args"]
    if len(args) not in (2, 3):
        raise Refuse("builtin", f"getfield with {len(args)} arguments", where)
    obj = operand(ctx, env, args[0], where)
    fld = args[1]
    flag = args[2] if len(args) == 3 else None
    if isinstance(obj, tuple) and obj[0] == "svec":
        if fld != ["sym", "data"] or flag is not None:
            raise Refuse("builtin", f"getfield on SVector other than .data: {json.dumps(fld)}", where)
        count(ctx, "getfield SVector.data")
        return ("tuple", obj[1])
    if isinstance(obj, tuple) and obj[0] == "tuple":
        if fld[0] != "int":
            raise Refuse("tuple index", f"getfield on a Float64 tuple at a non-literal index {json.dumps(fld)}", where)
        n, i = len(obj[1]), fld[1]
        if not 1 <= i <= n:
            raise Refuse("tuple index", f"getfield at literal index {i} out of range for a {n}-tuple", where)
        if flag is not None:
            if flag[0] == "bool":
                count(ctx, "getfield tuple[literal] flag Bool literal")
            elif flag[0] == "ssa" and env.get(flag[1]) == ("bc",):
                count(ctx, "getfield tuple[literal] flag :boundscheck")
            else:
                raise Refuse("tuple index", f"getfield flag {json.dumps(flag)} is not a literal Bool or a "
                                            ":boundscheck statement", where)
        else:
            count(ctx, "getfield tuple[literal]")
        v = obj[1][i - 1]
        if not is_f(v):
            raise Refuse("builtin", "getfield on a tuple element that is not Float64", where)
        return v
    if isinstance(obj, tuple) and obj[0] == "eq":
        if fld[0] != "sym" or fld[1] not in obj[1] or flag is not None:
            raise Refuse("builtin", f"getfield on the equations struct: {json.dumps(fld)}", where)
        count(ctx, "getfield equations field")
        return obj[1][fld[1]]
    raise Refuse("builtin", f"getfield on {st_type_of(obj)}", where)


def st_type_of(v) -> str:
    if is_f(v):
        return "Float64"
    return v[0] if isinstance(v, tuple) else type(v).__name__


def call(ctx: Ctx, env: dict, st: dict, where: str, ctor_type: str | None):
    f = st["f"]
    if f[0] == "intrinsic":
        name = f[1]
        if name not in ARITH and name not in CMP and name != SQRT:
            raise Refuse("intrinsic", f"{name}({', '.join(json.dumps(a) for a in st['args'])})"[:200], where)
        xs = [operand(ctx, env, a, where) for a in st["args"]]
        if name in ARITH:
            if len(xs) != ARITH[name] or not all(is_f(x) for x in xs) or st["type"] != "Float64":
                raise Refuse("operand", f"{name} on {[st_type_of(x) for x in xs]} -> {st['type']}", where)
            count(ctx, name)
            return arith(ctx, name, xs, where)
        if name in CMP:
            if len(xs) != 2 or not all(is_f(x) for x in xs):
                raise Refuse("operand", f"{name} on {[st_type_of(x) for x in xs]}", where)
            count(ctx, name)
            return ("cond", name, xs[0], xs[1], {"cmp": where, "ir": ir_text(name, st["args"])})
        # sqrt_llvm
        if len(xs) != 1 or not is_f(xs[0]) or st["type"] != "Float64":
            raise Refuse("operand", f"{name} on {[st_type_of(x) for x in xs]}", where)
        count(ctx, name)
        if not ctx.A.positive(xs[0]) and not xs[0].rf.is_zero():
            ctx.limits.append(f"sqrt argument not shown non-negative ({where})")
        return keep(ctx, ctx.A.sqrt(xs[0], where))
    if f[0] == "builtin":
        name = f[1]
        if name == "getfield":
            return getfield(ctx, env, st, where)
        if name == "tuple":
            xs = [operand(ctx, env, a, where) for a in st["args"]]
            if not xs or not all(is_f(x) for x in xs):
                raise Refuse("builtin", f"tuple of {[st_type_of(x) for x in xs]}", where)
            count(ctx, "tuple(Float64...)")
            return ("tuple", xs)
        if name == "===":
            a, b = st["args"]
            xa, xb = operand(ctx, env, a, where), operand(ctx, env, b, where)
            lit = (a[0] == "int") or (b[0] == "int")
            if lit and xa[0] == "int" and xb[0] == "int":
                count(ctx, "=== Int64 literal")
                return ("bool", xa[1] == xb[1])
            raise Refuse("builtin", f"=== on {st_type_of(xa)}, {st_type_of(xb)}", where)
        if name == "throw":
            return ("throw", "throw")
        raise Refuse("builtin", f"{name}({', '.join(json.dumps(a) for a in st['args'])})"[:200], where)
    raise Refuse("dynamic call", f"call of {json.dumps(f)}"[:200], where)


def invoke(ctx: Ctx, env: dict, st: dict, where: str, depth: int):
    """Returns a list of outcomes (see run): a libm log is one value; another target is its own translation."""
    mod, name = st["module"], st["name"]
    if st["bottom"]:
        return [("throw", f"invoke {mod}.{name}")]
    xs = [operand(ctx, env, a, where) for a in st["args"]]
    if (mod, name) == LOG_INVOKE:
        if not xs or not is_f(xs[0]) or any(is_f(x) for x in xs[1:]):
            raise Refuse("invoke", f"{mod}.{name} with arguments {[st_type_of(x) for x in xs]}", where)
        count(ctx, "invoke Base.Math._log")
        return [("value", f_ln(ctx, xs[0], where), [])]
    is_log_113 = (mod, name) == LOG_INVOKE_113[:2] and st["target"].endswith(LOG_INVOKE_113[2])
    if is_log_113 and not ctx.base_log_113:
        raise Refuse("invoke", "Base.Math.log(::Float64): Base's log as Julia 1.13 spells it (no Base.Math._log "
                               "split); not on the allowlist (see the base_log_113 option)", where)
    if is_log_113:
        if len(xs) != 1 or not is_f(xs[0]):
            raise Refuse("invoke", f"{mod}.{name} with arguments {[st_type_of(x) for x in xs]}", where)
        if not ctx.A.positive(xs[0]):
            # its DomainError check (x < 0 throws) is inside the method: read only when it is proved unreachable
            raise Refuse("invoke", f"{mod}.{name}(::Float64): DomainError guard not proved unreachable (argument "
                                   "not shown positive from the claim's hypotheses)", where)
        count(ctx, "invoke Base.Math.log(::Float64) [base_log_113]")
        return [("value", f_ln(ctx, xs[0], where), [])]
    m = ctx.ir["methods"].get(st["target"])
    if m is None or "code" not in m:
        why = (m or {}).get("error") or (m or {}).get("not_read") or "not exported"
        raise Refuse("invoke", f"{mod}.{name} ({why})", where)
    if depth + 1 > MAX_DEPTH:
        raise Refuse("invoke", f"{mod}.{name}: depth cap {MAX_DEPTH}", where)
    count(ctx, "invoke (translated body)")
    ctx.targets[f"{mod}.{name}"] = st["target"]
    args = {("arg", 1): ("self",)}
    for k, x in enumerate(xs, 2):
        args[("arg", k)] = x
    return run(ctx, m, args, f"{mod}.{name}", depth + 1, None)


def foreigncall(ctx: Ctx, env: dict, st: dict, where: str):
    nm = st["name"]
    if nm[0] in ("tuple", "tuple_expr") and len(nm) == 2:
        nm, spelling = nm[1], "1-tuple name"
    else:
        spelling = "string name"
    ok = nm[0] == "str" and nm[1] == LOG_FOREIGN and "llvmcall" in st["cc"] and len(st["args"]) == 1
    if not ok:
        raise Refuse("foreigncall", f"{json.dumps(st['name'])} [{st['cc']}]"[:200], where)
    x = operand(ctx, env, st["args"][0], where)
    if not is_f(x):
        raise Refuse("operand", f"{LOG_FOREIGN} on {st_type_of(x)}", where)
    count(ctx, f"foreigncall {LOG_FOREIGN} ({spelling})")
    return f_ln(ctx, x, where)


def new(ctx: Ctx, env: dict, st: dict, where: str, ctor_type: str | None):
    if st["mutable"]:
        raise Refuse("new", f"new of the mutable {st['type']}", where)
    xs = [operand(ctx, env, a, where) for a in st["args"]]
    m = SVEC.match(st["type"])
    if m and len(xs) == 1 and isinstance(xs[0], tuple) and xs[0][0] == "tuple" and len(xs[0][1]) == int(m.group(1)):
        count(ctx, "new SVector{N,Float64}")
        return ("svec", xs[0][1])
    if ctor_type is not None and st["type"] == ctor_type and all(is_f(x) for x in xs):
        count(ctx, "new equations struct (constructor)")
        return ("eqnew", xs)
    raise Refuse("new", f"new {st['type']}({', '.join(st_type_of(x) for x in xs)})"[:200], where)


def dead_side_throws(code: list, start: int):
    """The throw at the end of the block starting at statement `start` (1-based), or None if it does not throw."""
    for i in range(start, len(code) + 1):
        st = code[i - 1]
        if st["op"] == "invoke" and st["bottom"]:
            return f"{st['module']}.{st['name']}"
        if st["op"] == "call" and st.get("f") == ["builtin", "throw"]:
            return "throw"
        if st["op"] == "unreachable":
            return "unreachable"
        if st["op"] in ("return", "goto", "gotoifnot"):
            return None
    return None


# ------------------------------------------------------------------------------------------------ execution
def run(ctx: Ctx, ci: dict, args: dict, name: str, depth: int, ctor_type: str | None) -> list:
    """All paths of one CodeInfo from its entry. Each outcome is ("value", v, conds) or ("throw", why[, conds]);
    conds = [(op, a, b, truth)] real predicates the path assumes."""
    code = ci["code"]
    for k, (t, conc) in enumerate(zip(ci["argtypes"], ci["argconcrete"]), 1):
        if k > 1 and ("arg", k) in args and not conc:
            raise Refuse("non-concrete", f"argument {k} :: {t}", name)
        if k > 1 and ci["argmutable"][k - 1]:
            raise Refuse("mutable", f"argument {k} :: {t} is a mutable struct", name)
    if ci["rettype"] == "Union{}":
        return [("throw", f"{name} never returns (inferred Union{{}})", [])]
    out = []
    stack = [(1, dict(args), 0, [])]
    while stack:
        pc, env, prev, conds = stack.pop()
        while True:
            if len(out) + len(stack) > MAX_PATHS:
                raise Refuse("paths", f"more than {MAX_PATHS} paths", name)
            st = code[pc - 1]
            where = st_where(name, pc)
            check_type(st, where)
            op = st["op"]
            if op == "nop":
                prev, pc = pc, pc + 1
                continue
            if op == "goto":
                if st["dest"] <= pc:
                    raise Refuse("loop", f"backward jump to {st['dest']}", where)
                prev, pc = pc, st["dest"]
                continue
            if op == "gotoifnot":
                c = operand(ctx, env, st["cond"], where)
                if st["dest"] <= pc:
                    raise Refuse("loop", f"backward jump to {st['dest']}", where)
                if isinstance(c, tuple) and c[0] == "bool":
                    count(ctx, "GotoIfNot (decided: Bool value)")
                    prev, pc = pc, (pc + 1 if c[1] else st["dest"])
                    continue
                if not (isinstance(c, tuple) and c[0] == "cond"):
                    raise Refuse("branch", f"GotoIfNot on {st_type_of(c)}", where)
                truth = decide(ctx, c[1], c[2], c[3])
                if truth is not None:
                    count(ctx, "GotoIfNot (decided: real comparison)")
                    dead = st["dest"] if truth else pc + 1
                    thr = dead_side_throws(code, dead)
                    if thr is not None:
                        if not any(g in thr for g in DOMAIN_GUARDS):
                            out.append(("throw", f"{thr}: a guard decided statically that is not a DomainError "
                                                 f"guard ({where})", conds))
                            break
                        ctx.pruned.append(f"{thr} ({where}): {c[1]} decided {truth}")
                    prev, pc = pc, (pc + 1 if truth else st["dest"])
                    continue
                count(ctx, "GotoIfNot (both sides)")
                loc = dict(c[4], branch=where, method=name)
                stack.append((st["dest"], dict(env), pc, conds + [(c[1], c[2], c[3], False, loc)]))
                prev, pc, conds = pc, pc + 1, conds + [(c[1], c[2], c[3], True, loc)]
                continue
            if op == "return":
                out.append(("value", operand(ctx, env, st["val"], where), conds))
                break
            if op == "unreachable":
                out.append(("throw", f"unreachable ({where})", conds))
                break
            if op == "phi":
                if prev not in st["edges"]:
                    raise Refuse("internal", f"phi without the incoming edge {prev}", where)
                v = st["values"][st["edges"].index(prev)]
                if v is None:
                    raise Refuse("phi", "phi value undefined on the incoming edge", where)
                count(ctx, "PhiNode")
                env[pc] = operand(ctx, env, v, where)
                pc += 1                      # prev stays: consecutive phis read the same edge
                continue
            if op == "boundscheck":
                env[pc] = ("bc",)
            elif op == "call":
                v = call(ctx, env, st, where, ctor_type)
                if isinstance(v, tuple) and v[0] == "throw":
                    out.append(("throw", f"throw ({where})", conds))
                    break
                env[pc] = v
            elif op == "invoke":
                res = invoke(ctx, env, st, where, depth)
                for r in res:
                    if r[0] == "throw":
                        out.append(("throw", f"{r[1]} ({where})", conds + (r[2] if len(r) > 2 else [])))
                vals = [r for r in res if r[0] == "value"]
                if not vals:
                    break
                for _, v, c2 in vals[1:]:
                    e2 = dict(env)
                    e2[pc] = v
                    stack.append((pc + 1, e2, pc, conds + c2))
                env[pc] = vals[0][1]
                conds = conds + vals[0][2]
            elif op == "foreigncall":
                env[pc] = foreigncall(ctx, env, st, where)
            elif op == "new":
                env[pc] = new(ctx, env, st, where, ctor_type)
            elif op == "copy":
                env[pc] = operand(ctx, env, st["val"], where)
            elif op == "literal":
                env[pc] = operand(ctx, env, st["val"], where)
            elif op == "global":
                raise Refuse("global", f"read of the global {st['name']}", where)
            elif op == "pi":
                raise Refuse("statement", "PiNode", where)
            elif op == "expr":
                raise Refuse("statement", f"Expr:{st['head']}", where)
            else:
                raise Refuse("statement", f"{op} {st.get('kind', '')}".strip(), where)
            prev, pc = pc, pc + 1
    return out


# ------------------------------------------------------------------------------------------------ keys
def equations_value(ctx: Ctx, exp: dict):
    """The equations struct as real values: the constructor's IR run on a symbolic gamma (= G + 1, v4's P1)."""
    eq = exp["equations"]
    if eq.get("mutable"):
        raise Refuse("mutable", f"equations struct {eq['type']} is mutable", "equations")
    names = [f.split("::")[0] for f in eq["fields"]]
    ctor = exp["ir"].get("ctor")
    if ctor is None:                       # Burgers: built with no argument, no field
        if names:
            raise Refuse("equations", f"no constructor IR for {eq['type']} with fields {names}", "equations")
        return ("eq", {})
    if "code" not in ctor:
        raise Refuse("equations", f"constructor IR: {ctor.get('error')}", "equations")
    if ctor["argtypes"][1:] != ["Float64"]:
        raise Refuse("equations", f"constructor arguments {ctor['argtypes'][1:]}", "equations")
    gamma = keep(ctx, ctx.A.gamma())
    res = run(ctx, ctor, {("arg", 1): ("self",), ("arg", 2): gamma}, "constructor", 0, eq["type"])
    if len(res) != 1 or res[0][0] != "value" or res[0][2]:
        raise Refuse("equations", "the constructor has a throw path or a branch", "equations")
    v = res[0][1]
    if not (isinstance(v, tuple) and v[0] == "eqnew" and len(v[1]) == len(names)):
        raise Refuse("equations", "the constructor does not return the equations struct", "equations")
    return ("eq", dict(zip(names, v[1])))


def translate_call(ctx: Ctx, exp: dict, uL: list, uR: list, direction, eqv) -> list:
    """The key's flux on these inputs: [("value", [Sc..], conds) | ("throw", why, conds)]."""
    ir = exp["ir"]
    root = ir["root"]
    nd = ("int", direction) if isinstance(direction, int) else ("svec", list(direction))
    args = {("arg", 1): ("self",), ("arg", 2): ("svec", list(uL)), ("arg", 3): ("svec", list(uR)),
            ("arg", 4): nd, ("arg", 5): eqv}
    want = [exp["argtypes"][0], exp["argtypes"][1]]
    if not all(SVEC.match(t) for t in want):
        raise Refuse("arguments", f"states are {want}, not SVector{{N,Float64}}", "ROOT")
    out = []
    for o in run(ctx, root, args, "ROOT", 0, None):
        if o[0] == "throw":
            out.append(o if len(o) > 2 else (o[0], o[1], []))
            continue
        v = o[1]
        if not (isinstance(v, tuple) and v[0] == "svec" and all(is_f(x) for x in v[1])):
            raise Refuse("result", f"the flux returns {st_type_of(v)}, not SVector{{N,Float64}}", "ROOT")
        out.append(("value", v[1], o[2]))
    return out
