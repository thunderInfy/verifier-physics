"""Round 4, s14 R4-(iii): the population gate (signature, not name), applied to the 13.2 candidates.

Usage (from the repository root, Python 3.12 as pinned by uv):
    uv run python benchmark/stepmap/population_r4.py dev-check --clones DIR --julia BIN --out DIR
    uv run python benchmark/stepmap/population_r4.py population --clones DIR --julia BIN --out DIR
`dev-check` gates the 392 maps of the round-3 harvest set (the ids of adapters/harvest/reasons.json) and writes
dev_check_r4.json / dev_check_r4.md; `population` gates every in-scope 13.2 candidate and writes population_r4.json /
population_r4.md. The gate is the same function in both.

INPUTS. Candidate discovery, scope and exclusions are those of 13.2: the candidates are read from the pinned
benchmark/stepmap/population.json (written by population.py; its sha256 must equal the value in PIN_POPULATION.md),
and the source trees are read with population.read_archive, which checks each repository's tree sha256 against
population_archives.json. population.py is imported, never edited. Python is parsed with the ast of the interpreter
(3.12); Julia with Julia's own parser (Meta.parseall, Julia 1.13.4) through population_r4_jl.jl, whose definition
walk is copied from population_jl.jl so the definition lines (and so the ids) are the same. No network: socket is
replaced before any input is read.

THE GATE (ARTIFACT_PREREG s14 R4-(iii) (1), with the 2026-12-05 R4-(iii) AMENDMENT one-level delegation). A candidate
is kept iff all of (a), (b), (c) hold, read statically first from its own signature and body (nested definitions inside
the body are part of the body), and then, for a condition that fails there, from the bodies of the functions it calls
directly (ONE LEVEL, below). The own-body reading is the first gate's, unchanged.
Both languages are first turned into one small tree (names, attributes, indexing, calls, + - * /, assignments), and
one function applies the rules below to it, so the rules are the same for Python and Julia.

  ENTERING VALUES. A value ENTERS if it is a parameter or an attribute chain of a parameter (p, p.a, p.a.b); self/cls
  are object parameters like any other. A local name bound only to such a chain is an alias of it (x = p.a; Julia
  `@unpack x = p`, `(; x) = p`); aliases are resolved, so a parameter and an attribute of an object parameter are
  treated the same way everywhere ("symmetrically"). An in-place mutation of a name (.=, .+=, @.) does not rebind it.
  STAGES. A local name is DERIVED from an entering value X if an assignment to it (or to an element of it, or an
  augmented assignment to it) reads X or a name derived from X. What an expression reads, for this purpose: indexing
  reads its base, not its positions (u[i] reads u, not i); an RHS-candidate call (below) is not read, nor is a
  product with one as a factor (b * dt * f(...) is an increment, not a stage of b or dt); in any other product, a
  factor that is an entering value or an element of one is a coefficient and is not read (a[i] * u[k] reads u only),
  and a product with a Python list/tuple literal reads only the literal ([0.0] * n: n is a size).
  RHS-CANDIDATE CALL. A call whose callee enters (f(...), p.f(...), integrator.f(...), an alias of one).
  IN-PLACE OUTPUT of an RHS-candidate call: in Julia its first argument when the callee name ends in '!' or the call
  has >= 4 positional arguments (the SciML in-place convention f(du, u, p, t)); in Python its `out=` argument.

  (b) RHS: some RHS-candidate call with callee chain C has an argument that reads an entering value X (directly or
      through a stage derived from X) with X not a prefix of C (so p.method(p) and u.dot(u) do not count). Such a call
      is an RHS CALL and each such X is a STATE CANDIDATE of it. The in-place output argument is not searched for X.
  RHS RESULTS. The value of an RHS call and its in-place output; then, to a fixpoint: the target of an assignment
      whose value reads an RHS result (here reading is plain: any name or chain in the expression), and the first
      argument of a Julia `name!(dst, ...)` call (or a Python call's `out=`) whose other arguments read one.
  (a) STATE: some state candidate X that is not used as a step size in (c) (as a step-like factor, or as a value a
      step-like local derives from) and not annotated with a scalar type, and (i) X or a stage derived from X is
      array-like by use: indexed, the target of a broadcast assignment (`.=`, `.+=`, `@.`), the first argument of a
      Julia `name!` call or a Python `out=`, an argument of an array function (ARRAY_FUNCS) or the base of an array
      attribute (ARRAY_ATTRS), or annotated with an array type; or (ii) X or a stage derived from X is updated by an
      RHS result: an operand of + or - whose other operand reads an RHS result, or the target of `+=` / `-=` whose
      value reads one.
  (c) STEP SIZE: some product (a * b, a .* b, muladd(a, b, c), x *= a) has one factor that is STEP-LIKE and another
      factor that reads an RHS result. Factors are found by flattening * (both sides), / (the dividend only), unary
      minus, and the scalar conversions float(x), Float64(x), Float32(x), convert(T, x). STEP-LIKE: an entering value
      that is not the callee of an RHS-candidate call, not an RHS result, not array-like by use (as in (a)(i)) and
      not annotated with an array type; or a local name assigned a product one of whose factors is step-like and
      none of whose factors reads an RHS result (e.g. b_dt = b[i] * dt).

  ONE LEVEL (the AMENDMENT). If (a), (b) and (c) all hold on the own body, the candidate passed on its OWN BODY and no
      callee is read. Otherwise, a call in the body is FOLLOWED iff (1) it passes an entering value: an argument
      reads a parameter, an attribute chain of one or a stage derived from one (in a static read the state, the RHS
      and an object carrying them cannot be told apart from other entering values before the gate is applied, so any
      entering value counts; this is the liberal direction), or, for a Python call obj.m(...) with obj entering, obj
      itself; (2) its callee is a NAMED function: a plain name or a module-qualified name, or in Python a method
      obj.m(...) (a Julia call through a parameter or a field of one, integrator.f(...), and a Python call of a
      parameter, f(...), are right-hand-side candidates, not named functions); and (3) the name resolves to a
      definition in the SAME REPOSITORY: every Python (or Julia) file of the repository read by population.read_archive
      at the pinned commit, matched by simple name and by arity (positional count, plus the receiver for a Python
      method call unless @staticmethod; Python keyword names; a splatted call matches on its name alone). Every
      matching definition is read (types and dispatch are not resolved). Each callee is gated on ITS OWN BODY with ITS
      OWN parameters entering, exactly as above; a condition that fails on the candidate's own body holds if it holds
      on one followed callee, and the row records which callee (definition path:line, call path:line). Callees of
      callees are never read (two levels of delegation are excluded), and a callee not defined in the repository is
      not followed. passed_on is 'own body' or 'one level'.

Every candidate records which of (a), (b), (c) hold with the evidence (repository path:line and the expression), the
own-body result ('own'), the callees followed and those used ('via'), and STEP_NAME (population.py) on its name as a
reported column, not a gate. A candidate whose definition cannot be found in the parsed source again is reported
'definition not found' and is not kept.

LIMITS (stated, not decided here). Types are not inferred: in Python "array-like" and "scalar" are read from use and
annotations only, so a scalar Euler step y + h*f(y) passes (a)(ii). Helpers are followed one level only: a stepper that
leaves every right-hand-side call to a helper of a helper fails (b) and (c). Callee resolution is by name and arity
only, so a common name (a Julia generic function with many methods) is read through every same-named definition of
the repository; conditions are combined per condition across the own body and the followed callees, not traced
through argument binding. An RHS called through a name that does not enter (a module-level function, a Julia generic
function given only a parameter) fails (b). In-place RHS conventions other than those above are not seen.
"""
import argparse
import ast
import hashlib
import json
import os
import re
import socket
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import population  # noqa: E402  (13.2, PIN 13.2; imported, never edited)

POPULATION_JSON = os.path.join(HERE, "population.json")
PIN_POPULATION = os.path.join(HERE, "PIN_POPULATION.md")
REASONS = os.path.join(HERE, "adapters", "harvest", "reasons.json")
JL_HELPER = os.path.join(HERE, "population_r4_jl.jl")
PRED_POP = (150, 450)

ARRAY_FUNCS = {"similar", "copy", "deepcopy", "zero", "size", "length", "eachindex", "axes", "copyto!", "fill!",
               "len", "zeros_like", "ones_like", "empty_like", "full_like", "copyto", "asarray", "array",
               "shape", "ndims", "vec", "reshape", "view"}
ARRAY_ATTRS = {"shape", "ndim", "size", "dtype", "copy", "fill", "flat", "reshape", "ravel", "flatten"}
SCALAR_CONV = {"float", "Float64", "Float32", "Float16", "BigFloat"}
JL_ARRAY_TYPE = r"(Array|Vector|Matrix|StridedArray)"
PY_ARRAY_TYPE = r"(ndarray|Array|\blist\b|\bList\b|Sequence|Tensor)"
JL_SCALAR_TYPE = r"^(Real|Number|AbstractFloat|Float\d+|Integer|Int\d*|UInt\d*|Rational(\{.*\})?|Bool|Signed)$"
PY_SCALAR_TYPE = r"^(float|int|complex|bool|Real|Number)$"


# ---------------------------------------------------------------- the common tree

class N:
    """kind in name, attr, index, call, bin, neg, assign, const, seq (a Python list/tuple/set literal), other."""
    __slots__ = ("kind", "line", "id", "base", "attr", "idx", "func", "args", "kw", "op", "l", "r", "x", "targets",
                 "value", "mode", "children", "star")

    def __init__(self, kind, line, **kw):
        self.kind, self.line = kind, line
        for s in self.__slots__[2:]:
            setattr(self, s, None)
        for k, v in kw.items():
            setattr(self, k, v)

    def kids(self):
        k = self.kind
        if k == "attr":
            return [self.base]
        if k == "index":
            return [self.base] + self.idx
        if k == "call":
            return [self.func] + self.args + list(self.kw.values())
        if k == "bin":
            return [self.l, self.r]
        if k == "neg":
            return [self.x]
        if k == "assign":
            return self.targets + [self.value]
        if k in ("other", "seq"):
            return self.children
        return []


def walk(n):
    st = [n]
    while st:
        x = st.pop()
        yield x
        st.extend(reversed(x.kids()))


def text(n):
    k = n.kind
    if k == "name":
        return n.id
    if k == "attr":
        return text(n.base) + "." + n.attr
    if k == "index":
        return text(n.base) + "[...]"
    if k == "call":
        return text(n.func) + "(...)"
    if k == "bin":
        return "(%s %s %s)" % (text(n.l), n.op, text(n.r))
    if k == "neg":
        return "-" + text(n.x)
    return "<%s>" % k


# ---------------------------------------------------------------- Python -> tree

PY_BIN = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/"}


def py_tree(node, line=0):
    ln = getattr(node, "lineno", line) or line
    c = lambda x: py_tree(x, ln)  # noqa: E731
    if isinstance(node, ast.Name):
        return N("name", ln, id=node.id)
    if isinstance(node, ast.Attribute):
        return N("attr", ln, base=c(node.value), attr=node.attr)
    if isinstance(node, ast.Subscript):
        return N("index", ln, base=c(node.value), idx=[c(node.slice)])
    if isinstance(node, ast.Starred):
        return c(node.value)
    if isinstance(node, ast.Call):
        return N("call", ln, func=c(node.func), args=[c(a) for a in node.args],
                 kw={(k.arg or "**%d" % i): c(k.value) for i, k in enumerate(node.keywords)},
                 star=any(isinstance(a, ast.Starred) for a in node.args) or any(k.arg is None for k in node.keywords))
    if isinstance(node, ast.BinOp) and type(node.op) in PY_BIN:
        return N("bin", ln, op=PY_BIN[type(node.op)], l=c(node.left), r=c(node.right))
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        return N("neg", ln, x=c(node.operand)) if isinstance(node.op, ast.USub) else c(node.operand)
    if isinstance(node, ast.Assign):
        return N("assign", ln, targets=[c(t) for t in node.targets], value=c(node.value), mode="set")
    if isinstance(node, ast.AnnAssign) and node.value is not None:
        return N("assign", ln, targets=[c(node.target)], value=c(node.value), mode="set")
    if isinstance(node, ast.NamedExpr):
        return N("assign", ln, targets=[c(node.target)], value=c(node.value), mode="set")
    if isinstance(node, ast.AugAssign):
        op = PY_BIN.get(type(node.op), "?")
        return N("assign", ln, targets=[c(node.target)], value=c(node.value), mode="aug" + op)
    if isinstance(node, (ast.For, ast.AsyncFor)):
        b = N("assign", ln, targets=[c(node.target)], value=c(node.iter), mode="bind")
        return N("other", ln, children=[b] + [c(s) for s in node.body + node.orelse])
    if isinstance(node, ast.comprehension):
        b = N("assign", ln, targets=[c(node.target)], value=c(node.iter), mode="bind")
        return N("other", ln, children=[b] + [c(x) for x in node.ifs])
    if isinstance(node, ast.withitem) and node.optional_vars is not None:
        return N("assign", ln, targets=[c(node.optional_vars)], value=c(node.context_expr), mode="bind")
    if isinstance(node, (ast.Tuple, ast.List, ast.Set)):
        return N("seq", ln, children=[c(e) for e in node.elts])
    if isinstance(node, ast.Constant):
        return N("const", ln)
    return N("other", ln, children=[c(x) for x in ast.iter_child_nodes(node)])


def py_function(fn):
    """ast FunctionDef -> (params [(name, annotation text)], body tree)."""
    a = fn.args
    ps = []
    for x in a.posonlyargs + a.args + a.kwonlyargs + ([a.vararg] if a.vararg else []) + ([a.kwarg] if a.kwarg else []):
        ps.append((x.arg, ast.unparse(x.annotation) if x.annotation is not None else ""))
    body = N("other", fn.lineno, children=[py_tree(s, fn.lineno) for s in fn.body])
    return ps, body


# ---------------------------------------------------------------- Julia -> tree

JL_ADD = {"+": "+", ".+": "+", "-": "-", ".-": "-"}
JL_MUL = {"*": "*", ".*": "*"}
JL_DIV = {"/": "/", "./": "/"}
JL_AUG = {"+=": "+", "-=": "-", "*=": "*", "/=": "/", ".+=": "+", ".-=": "-", ".*=": "*", "./=": "/"}


class JlConv:
    def __init__(self, line):
        self.line = line

    def sym(self, t):
        return t[1] if t[0] == "S" else None

    def conv(self, t, dot=False):
        tag = t[0]
        if tag == "L":
            self.line = t[1]
            return N("const", self.line)
        if tag == "S":
            return N("name", self.line, id=t[1])
        if tag != "E":
            return N("const", self.line)
        head, args = t[1], t[2]
        ln = self.line
        c = lambda x: self.conv(x, dot)  # noqa: E731
        if head == "." and len(args) == 2:
            if args[1][0] == "Q" and args[1][1][0] == "S":
                return N("attr", ln, base=c(args[0]), attr=args[1][1][1])
            if args[1][0] == "E" and args[1][1] == "tuple":
                pa, kw = self.callargs(args[1][2], dot)
                return N("call", ln, func=c(args[0]), args=pa, kw=kw, star=self.splat(args[1][2]))
        if head == "ref" and args:
            return N("index", ln, base=c(args[0]), idx=[c(a) for a in args[1:]])
        if head == "call" and args:
            f = self.sym(args[0])
            rest = args[1:]
            plain = [a for a in rest if not (a[0] == "E" and a[1] in ("parameters", "kw"))]
            if f in JL_ADD and len(plain) == len(rest):
                if len(rest) == 1:
                    x = c(rest[0])
                    return N("neg", ln, x=x) if f in ("-", ".-") else x
                acc = c(rest[0])
                for a in rest[1:]:
                    acc = N("bin", ln, op=JL_ADD[f], l=acc, r=c(a))
                return acc
            if f in JL_MUL and len(rest) >= 2 and len(plain) == len(rest):
                acc = c(rest[0])
                for a in rest[1:]:
                    acc = N("bin", ln, op="*", l=acc, r=c(a))
                return acc
            if f in JL_DIV and len(rest) == 2:
                return N("bin", ln, op="/", l=c(rest[0]), r=c(rest[1]))
            if f == "muladd" and len(rest) == 3 and len(plain) == 3:
                return N("bin", ln, op="+", l=N("bin", ln, op="*", l=c(rest[0]), r=c(rest[1])), r=c(rest[2]))
            pa, kw = self.callargs(rest, dot)
            return N("call", ln, func=c(args[0]), args=pa, kw=kw, star=self.splat(rest))
        if head == "=" and len(args) == 2:
            lhs, rhs = args
            if self.is_sig(lhs):  # a short function definition inside the body
                return N("other", ln, children=[c(rhs)])
            dest = self.destructure(lhs)
            if dest is not None:
                v = c(rhs)
                return N("other", ln, children=[N("assign", ln, targets=[N("name", ln, id=nm)],
                                                    value=N("attr", ln, base=v, attr=nm), mode="set")
                                                  for nm in dest] + [v])
            tg = lhs[2] if (lhs[0] == "E" and lhs[1] == "tuple") else [lhs]
            return N("assign", ln, targets=[c(x) for x in tg], value=c(rhs), mode="bcast" if dot else "set")
        if head == ".=" and len(args) == 2:
            return N("assign", ln, targets=[c(args[0])], value=c(args[1]), mode="bcast")
        if head in JL_AUG and len(args) == 2:
            mode = "aug" + JL_AUG[head] + ("." if (head.startswith(".") or dot) else "")
            return N("assign", ln, targets=[c(args[0])], value=c(args[1]), mode=mode)
        if head == "macrocall" and args:
            m = self.sym(args[0]) or ""
            inner = [a for a in args[1:] if a[0] != "L"]
            for a in args[1:]:
                if a[0] == "L":
                    self.line = a[1]
            if m == "@unpack" and len(inner) == 1 and inner[0][0] == "E" and inner[0][1] == "=":
                lhs, rhs = inner[0][2]
                names = [self.sym(x) for x in (lhs[2] if lhs[0] == "E" and lhs[1] == "tuple" else [lhs])]
                v = self.conv(rhs, dot)
                return N("other", self.line, children=[N("assign", self.line, targets=[N("name", self.line, id=nm)],
                                                         value=N("attr", self.line, base=v, attr=nm), mode="set")
                                                       for nm in names if nm] + [v])
            d = dot or m in ("@__dot__", "@..")
            return N("other", self.line, children=[self.conv(a, d) for a in inner])
        if head == "for" and len(args) == 2:
            it = args[0]
            its = it[2] if (it[0] == "E" and it[1] == "block") else [it]
            kids = []
            for x in its:
                if x[0] == "E" and x[1] in ("=", "in") and len(x[2]) == 2:
                    lt = x[2][0]
                    tg = lt[2] if (lt[0] == "E" and lt[1] == "tuple") else [lt]
                    kids.append(N("assign", ln, targets=[c(y) for y in tg], value=c(x[2][1]), mode="bind"))
            return N("other", ln, children=kids + [c(args[1])])
        if head == "::" and len(args) == 2:
            return c(args[0])
        if head == "kw":
            return N("other", ln, children=[c(a) for a in args[1:]])
        return N("other", ln, children=[c(a) for a in args])

    def callargs(self, rest, dot):
        pa, kw = [], {}
        for a in rest:
            if a[0] == "E" and a[1] == "parameters":
                for p in a[2]:
                    if p[0] == "E" and p[1] == "kw" and len(p[2]) == 2 and p[2][0][0] == "S":
                        kw[p[2][0][1]] = self.conv(p[2][1], dot)
                    elif p[0] == "E" and p[1] == "...":
                        kw["...%d" % len(kw)] = self.conv(p[2][0], dot)
                    elif p[0] == "S":
                        kw[p[1]] = self.conv(p, dot)
                continue
            if a[0] == "E" and a[1] == "kw" and len(a[2]) == 2 and a[2][0][0] == "S":
                kw[a[2][0][1]] = self.conv(a[2][1], dot)
                continue
            if a[0] == "E" and a[1] == "..." and a[2]:
                a = a[2][0]
            pa.append(self.conv(a, dot))
        return pa, kw

    @staticmethod
    def splat(rest):
        """A positional argument splatted (x...): the number of positional arguments is unknown."""
        return any(a[0] == "E" and a[1] == "..." for a in rest)

    @staticmethod
    def is_sig(t):
        while t[0] == "E" and (t[1] == "where" or (t[1] == "::" and len(t[2]) == 2 and t[2][0][0] == "E")):
            t = t[2][0]
        return t[0] == "E" and t[1] == "call"

    def destructure(self, lhs):
        """(; a, b) = obj -> ['a', 'b']; else None."""
        if lhs[0] == "E" and lhs[1] == "tuple" and len(lhs[2]) == 1 and lhs[2][0][0] == "E" \
                and lhs[2][0][1] == "parameters":
            return [self.sym(x) for x in lhs[2][0][2] if self.sym(x)]
        return None


def jl_function(rec):
    ps = [(a["name"], a["type"]) for a in rec["args"] if a["name"]]
    body = JlConv(rec["line"]).conv(rec["body"]) if rec["body"] else N("other", rec["line"], children=[])
    return ps, body


# ---------------------------------------------------------------- the gate

def chain(n):
    if n.kind == "name":
        return (n.id,)
    if n.kind == "attr":
        b = chain(n.base)
        return b + (n.attr,) if b else None
    return None


def last_callee_name(n):
    c = chain(n.func)
    return c[-1] if c else None


def factors(n):
    """Factors of a product: * (both sides), / (dividend only), unary minus, scalar conversions."""
    if n.kind == "bin" and n.op == "*":
        return factors(n.l) + factors(n.r)
    if n.kind == "bin" and n.op == "/":
        return factors(n.l)
    if n.kind == "neg":
        return factors(n.x)
    if n.kind == "call":
        nm = last_callee_name(n)
        if nm in SCALAR_CONV and len(n.args) == 1:
            return factors(n.args[0])
        if nm == "convert" and len(n.args) == 2:
            return factors(n.args[1])
    return [n]


def gate(params, body, language, path):
    """-> dict: a, b, c (bool) and evidence. params: [(name, type text)]."""
    pnames = {p for p, _ in params}
    ptypes = {p: t for p, t in params}
    nodes = list(walk(body))
    assigns = [n for n in nodes if n.kind == "assign"]
    calls = [n for n in nodes if n.kind == "call"]
    cite = lambda n: "%s:%d" % (path, n.line)  # noqa: E731

    # aliases: a local bound only to entering chains, all the same
    alias = {}
    changed, rounds = True, 0
    while changed and rounds < 50:
        changed, rounds = False, rounds + 1
        seen = {}
        for a in assigns:
            for t in a.targets:
                if t.kind != "name" or t.id in pnames or a.mode == "bcast" or a.mode.endswith("."):
                    continue  # an in-place mutation (.=, .+=, @.) does not rebind the name
                r = resolve_with(a.value, pnames, alias) if (a.mode == "set" and len(a.targets) == 1) else None
                seen.setdefault(t.id, set()).add(r)
        for nm, rs in seen.items():
            if len(rs) == 1 and None not in rs:
                r = next(iter(rs))
                if alias.get(nm) != r and r[0] != nm:
                    alias[nm] = r
                    changed = True
            elif nm in alias:
                del alias[nm]
                changed = True

    def resolve(n):
        return resolve_with(n, pnames, alias)

    def local_root(n):
        """target/expression -> local name at its root (not a parameter, not an alias) or None."""
        while n.kind in ("attr", "index"):
            n = n.base
        if n.kind == "name" and n.id not in pnames and n.id not in alias:
            return n.id
        return None

    def entering_root(n):
        """target -> resolved entering chain at its root (index stripped) or None."""
        while n.kind == "index":
            n = n.base
        return resolve(n)

    cand_calls = [c for c in calls if resolve(c.func) is not None]
    cand_ids = {id(c) for c in cand_calls}
    callee_chains = {resolve(c.func) for c in cand_calls}

    # stages: local name -> entering chains it derives from
    deriv = {}

    def coefficient(f):
        """An entering chain, or an element of one, as a factor of a product."""
        while f.kind == "index":
            f = f.base
        return f.kind in ("name", "attr") and resolve(f) is not None

    def inplace_out(c, C):
        """The output argument of an RHS-candidate call under the in-place conventions, or None."""
        if language == "julia" and c.args and (C[-1].endswith("!") or len(c.args) >= 4):
            return c.args[0]
        return c.kw.get("out")

    def origins(e):
        out = set()
        st = [e]
        while st:
            x = st.pop()
            if id(x) in cand_ids:
                continue
            if x.kind == "bin" and x.op == "*":
                fs = factors(x)
                if any(id(f) in cand_ids for f in fs):
                    continue  # an increment term b * dt * f(...) is not a stage of b or dt
                if any(f.kind == "seq" for f in fs):
                    st.extend(f for f in fs if f.kind == "seq")  # [0.0] * n: n is a size, not a stage
                    continue
                st.extend(f for f in fs if not coefficient(f))  # a[i] * u[k]: a[i] is a coefficient
                continue
            if x.kind == "index":
                st.append(x.base)  # u[i] is a stage of u; the position i is not
                continue
            if x.kind in ("name", "attr"):
                r = resolve(x)
                if r is not None:
                    out.add(r)
                    continue
                if x.kind == "name":
                    out |= deriv.get(x.id, set())
                    continue
            st.extend(x.kids())
        return out

    changed = True
    while changed:
        changed = False
        for a in assigns:
            o = origins(a.value)
            if a.mode.startswith("aug"):
                for t in a.targets:
                    o = o | origins(t)
            for t in a.targets:
                for tt in (t.children if t.kind == "other" else [t]):
                    lr = local_root(tt)
                    if lr is not None and not o <= deriv.get(lr, set()):
                        deriv[lr] = deriv.get(lr, set()) | o
                        changed = True

    # (b) RHS calls and their state candidates
    rhs_calls = []
    for c in cand_calls:
        C = resolve(c.func)
        st = set()
        out = inplace_out(c, C)
        for arg in c.args + list(c.kw.values()):
            if arg is not out:
                st |= {x for x in origins(arg) if C[:len(x)] != x}
        if st:
            rhs_calls.append((c, C, st))
    rhs_ids = {id(c) for c, _, _ in rhs_calls}

    # RHS results
    r_chains, r_locals = set(), set()

    def reads_r(e):
        for x in walk(e):
            if id(x) in rhs_ids:
                return True
            if x.kind in ("name", "attr"):
                r = resolve(x)
                if r is not None and any(r[:k] in r_chains for k in range(1, len(r) + 1)):
                    return True
                if x.kind == "name" and x.id in r_locals:
                    return True
        return False

    def mark_r(t):
        lr = local_root(t)
        if lr is not None:
            if lr not in r_locals:
                r_locals.add(lr)
                return True
            return False
        er = entering_root(t)
        if er is not None and er not in r_chains:
            r_chains.add(er)
            return True
        return False

    for c, C, st in rhs_calls:
        if inplace_out(c, C) is not None:
            mark_r(inplace_out(c, C))
    changed = True
    while changed:
        changed = False
        for a in assigns:
            if reads_r(a.value):
                for t in a.targets:
                    for tt in (t.children if t.kind == "other" else [t]):
                        changed |= mark_r(tt)
        for c in calls:
            nm = last_callee_name(c)
            if language == "julia" and nm and nm.endswith("!") and c.args and \
                    any(reads_r(x) for x in c.args[1:]):
                changed |= mark_r(c.args[0])
            if "out" in c.kw and any(reads_r(x) for x in c.args):
                changed |= mark_r(c.kw["out"])

    # array-like by use
    arr_chains, arr_locals = {}, {}

    def mark_arr(n, why, at):
        lr = local_root(n)
        if lr is not None:
            arr_locals.setdefault(lr, (why, cite(at)))
            return
        er = entering_root(n)
        if er is not None:
            arr_chains.setdefault(er, (why, cite(at)))

    for n in nodes:
        if n.kind == "index":
            mark_arr(n.base, "indexed", n)
        elif n.kind == "assign" and (n.mode == "bcast" or n.mode.endswith(".")):
            for t in n.targets:
                mark_arr(t, "broadcast assignment target", n)
        elif n.kind == "call":
            nm = last_callee_name(n)
            if language == "julia" and nm and nm.endswith("!") and n.args and id(n) not in rhs_ids:
                mark_arr(n.args[0], "first argument of %s" % nm, n)
            if "out" in n.kw:
                mark_arr(n.kw["out"], "out= argument", n)
            if nm in ARRAY_FUNCS and n.args:
                mark_arr(n.args[0], "argument of %s" % nm, n)
            if n.func.kind == "attr" and n.func.attr in ARRAY_ATTRS:
                mark_arr(n.func.base, "method .%s" % n.func.attr, n)
        elif n.kind == "attr" and n.attr in ARRAY_ATTRS:
            mark_arr(n.base, "attribute .%s" % n.attr, n)
    arr_type = re.compile(JL_ARRAY_TYPE if language == "julia" else PY_ARRAY_TYPE)
    scal_type = re.compile(JL_SCALAR_TYPE if language == "julia" else PY_SCALAR_TYPE)
    for p, t in params:
        if t and arr_type.search(t):
            arr_chains.setdefault((p,), ("annotated %s" % t, "signature"))

    def array_evidence(X):
        if X in arr_chains:
            return "%s %s at %s" % (".".join(X), arr_chains[X][0], arr_chains[X][1])
        for nm, ch in sorted(deriv.items()):
            if X in ch and nm in arr_locals:
                return "stage %s (from %s) %s at %s" % (nm, ".".join(X), arr_locals[nm][0], arr_locals[nm][1])
        return None

    def reads_state(e, X):
        return X in origins(e)

    # (c)
    def is_step_chain(r):
        return r is not None and r not in callee_chains and r not in arr_chains and \
            not any(r[:k] in r_chains for k in range(1, len(r) + 1)) and \
            not (len(r) == 1 and arr_type.search(ptypes.get(r[0], "") or ""))

    step_locals = set()

    def step_like(n):
        if n.kind in ("name", "attr"):
            r = resolve(n)
            if r is not None:
                return is_step_chain(r)
            if n.kind == "name" and n.id in step_locals:
                return True
        return False

    changed = True
    while changed:
        changed = False
        for a in assigns:
            if a.mode != "set" or len(a.targets) != 1 or a.targets[0].kind != "name":
                continue
            nm = a.targets[0].id
            if nm in step_locals or nm in pnames or nm in alias or nm in r_locals:
                continue
            fs = factors(a.value)
            if any(step_like(f) for f in fs) and not any(reads_r(f) for f in fs):
                step_locals.add(nm)
                changed = True

    c_ev, step_name, step_used = None, None, set()
    for n in nodes:
        fs = None
        if n.kind == "bin" and n.op == "*":
            fs = factors(n)
        elif n.kind == "assign" and n.mode.startswith("aug*") and len(n.targets) == 1:
            fs = [n.targets[0]] + factors(n.value)
        if not fs:
            continue
        for i, f in enumerate(fs):
            if step_like(f) and any(j != i and reads_r(g) for j, g in enumerate(fs)):
                if c_ev is None:
                    c_ev = "step size %s multiplies an RHS result at %s" % (text(f), cite(n))
                    step_name = text(f)
                r = resolve(f)
                step_used |= {r} if r is not None else deriv.get(f.id, set())
    # (a)
    a_ev = None
    states = sorted({x for _, _, st in rhs_calls for x in st})
    for X in states:
        if X in step_used:
            continue  # a value used as the step size in (c) is not taken as the state
        if len(X) == 1 and scal_type.match(ptypes.get(X[0], "") or ""):
            continue
        ev = array_evidence(X)
        if ev is None:
            for n in nodes:
                if n.kind == "bin" and n.op in "+-" and (
                        (reads_state(n.l, X) and reads_r(n.r)) or (reads_state(n.r, X) and reads_r(n.l))):
                    ev = "%s updated by an RHS result at %s" % (".".join(X), cite(n))
                    break
                if n.kind == "assign" and n.mode[:4] in ("aug+", "aug-") and reads_r(n.value) and \
                        any(reads_state(t, X) for t in n.targets):
                    ev = "%s updated in place by an RHS result at %s" % (".".join(X), cite(n))
                    break
        if ev is not None:
            a_ev = ev
            break

    b_ev = None
    if rhs_calls:
        c, C, st = rhs_calls[0]
        b_ev = "%s called with %s at %s" % (".".join(C), ", ".join(".".join(x) for x in sorted(st)), cite(c))

    # calls that one-level reading (R4-(iii) AMENDMENT) may follow; read only by gate_one_level, never by (a)-(c)
    calls_out = []
    for c in calls:
        ch = chain(c.func)
        if ch is None:
            continue
        r = resolve(c.func)
        method = False
        passes = set()
        if r is not None:
            if language == "julia" or len(r) == 1:
                continue  # a parameter, or a field of one, called: not a named function of the repository
            method = True  # Python obj.m(...) with obj entering: obj is passed as the first parameter
            passes.add(r[:-1])
            name = r[-1]
        else:
            name = ch[-1]
        for arg in c.args + list(c.kw.values()):
            passes |= origins(arg)
        if passes:
            calls_out.append({"name": name, "method": method, "npos": len(c.args), "line": c.line,
                              "kw": sorted(k for k in c.kw if not k.startswith(("**", "..."))),
                              "star": bool(c.star) or any(k.startswith(("**", "...")) for k in c.kw),
                              "passes": sorted(".".join(x) for x in passes)})
    return {"a": a_ev is not None, "b": b_ev is not None, "c": c_ev is not None,
            "a_evidence": a_ev, "b_evidence": b_ev, "c_evidence": c_ev,
            "step_size": step_name if c_ev else None, "calls_out": calls_out}


def resolve_with(n, pnames, alias):
    c = chain(n)
    if c is None:
        return None
    if c[0] in alias:
        return alias[c[0]] + c[1:]
    if c[0] in pnames:
        return c
    return None


# ---------------------------------------------------------------- reading the candidates

def file_sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def pinned_population():
    """population.json, after checking its sha256 against PIN_POPULATION.md."""
    pin = open(PIN_POPULATION).read()
    m = re.search(r"`benchmark/stepmap/population\.json` sha256 `([0-9a-f]{64})`", pin)
    h = file_sha(POPULATION_JSON)
    if m is None or m.group(1) != h:
        raise SystemExit("population.json does not match PIN_POPULATION.md")
    return json.load(open(POPULATION_JSON)), h


def run_julia(julia, frames):
    data = b"".join(b"FILE %s %s %d\n" % (r.encode(), p.encode(), len(b)) + b for r, p, b in frames) + b"END\n"
    env = {"PATH": "/usr/bin:/bin", "HOME": "/nonexistent", "JULIA_DEPOT_PATH": "/nonexistent-depot",
           "JULIA_NUM_THREADS": "1", "JULIA_PKG_OFFLINE": "true"}
    p = subprocess.run([julia, "--startup-file=no", "--history-file=no", "-O0", JL_HELPER], input=data,
                       capture_output=True, env=env)
    if p.returncode != 0:
        raise RuntimeError("population_r4_jl.jl failed: " + p.stderr.decode(errors="replace")[-2000:])
    return [json.loads(x) for x in p.stdout.decode("utf-8").split("\n") if x.strip()]


def run_julia_raw(julia, frames):
    """As run_julia, but -> (records without their body, the JSON line of each), to keep memory small when every
    Julia file of a repository is read for one-level callees."""
    data = b"".join(b"FILE %s %s %d\n" % (r.encode(), p.encode(), len(b)) + b for r, p, b in frames) + b"END\n"
    env = {"PATH": "/usr/bin:/bin", "HOME": "/nonexistent", "JULIA_DEPOT_PATH": "/nonexistent-depot",
           "JULIA_NUM_THREADS": "1", "JULIA_PKG_OFFLINE": "true"}
    p = subprocess.run([julia, "--startup-file=no", "--history-file=no", "-O0", JL_HELPER], input=data,
                       capture_output=True, env=env)
    if p.returncode != 0:
        raise RuntimeError("population_r4_jl.jl failed: " + p.stderr.decode(errors="replace")[-2000:])
    recs, raw = [], []
    for s in p.stdout.decode("utf-8").split("\n"):
        if s.strip():
            x = json.loads(s)
            x.pop("body", None)
            recs.append(x)
            raw.append(s)
    return recs, raw


# ---------------------------------------------------------------- one level of delegation (R4-(iii) AMENDMENT)

class Index:
    """The function definitions of ONE repository, by simple name, for one-level reading. Each entry: lang, path,
    line, qualname, lo/hi (positional arity; hi -1 = unbounded), posnames/kwnames/varkw (Python), static (Python
    @staticmethod), load() -> (params, body). The own-body gate of an entry is computed once and cached."""

    def __init__(self):
        self.by_name = {}
        self.cache = {}

    def add(self, name, entry):
        self.by_name.setdefault(name, []).append(entry)

    def finish(self):
        for v in self.by_name.values():
            v.sort(key=lambda d: (d["path"], d["line"], d["qualname"]))
        return self

    def own(self, d):
        k = (d["path"], d["line"], d["qualname"])
        if k not in self.cache:
            ps, body = d["load"]()
            r = gate(ps, body, d["lang"], d["path"])
            r.pop("calls_out")
            self.cache[k] = r
        return self.cache[k]


def index_python(sources):
    """{path: source text} of one repository -> Index of its Python definitions (files that do not parse: none)."""
    idx = Index()
    for path in sorted(sources):
        pf = population.PyFile("", path, sources[path])
        if pf.tree is None:
            continue
        for fn, cls_chain, _nested in pf.defs():
            a = fn.args
            pos = a.posonlyargs + a.args
            static = any(isinstance(x, ast.Name) and x.id == "staticmethod" for x in fn.decorator_list)
            idx.add(fn.name, {"lang": "python", "path": path, "line": fn.lineno,
                              "qualname": ".".join(cls_chain + [fn.name]),
                              "lo": len(pos) - len(a.defaults), "hi": -1 if a.vararg else len(pos),
                              "posnames": {x.arg for x in a.args}, "kwnames": {x.arg for x in a.args + a.kwonlyargs},
                              "varkw": a.kwarg is not None, "static": static,
                              "load": (lambda fn=fn: py_function(fn))})
    return idx.finish()


def jl_simple_name(name):
    return None if name.startswith("(") else name.split(".")[-1]


def index_julia(recs, raw=None):
    """def records of ONE repository (parsed dicts; or with raw, the JSON line of each, parsed again on demand)."""
    idx = Index()
    for i, r in enumerate(recs):
        if r.get("kind") != "def":
            continue
        nm = jl_simple_name(r["name"])
        if nm is None:
            continue
        load = (lambda s=raw[i]: jl_function(json.loads(s))) if raw is not None else (lambda r=r: jl_function(r))
        idx.add(nm, {"lang": "julia", "path": r["path"], "line": r["line"], "qualname": r["name"],
                     "lo": r["npos_min"], "hi": r["npos_max"], "posnames": set(), "kwnames": set(), "varkw": True,
                     "static": False, "load": load})
    return idx.finish()


def arity_ok(oc, d):
    """Can the definition d accept the call oc? Positional count (plus the receiver of a Python method call) and,
    in Python, keyword names. A splatted call is accepted on its name alone."""
    if oc["star"]:
        return True
    n = oc["npos"] + (1 if oc["method"] and not d["static"] else 0)
    if d["hi"] >= 0 and n > d["hi"]:
        return False
    if n + sum(1 for k in oc["kw"] if k in d["posnames"]) < d["lo"]:
        return False
    if d["lang"] == "python" and not d["varkw"] and any(k not in d["kwnames"] for k in oc["kw"]):
        return False
    return True


def gate_one_level(params, body, language, path, index, self_key=None):
    """The gate of R4-(iii) with the one-level reading of its AMENDMENT.

    Own body first, exactly as gate(). If (a), (b) and (c) all hold there, the candidate passed on its OWN BODY and no
    callee is read. Otherwise every call of the body that passes an entering value (a parameter, an attribute chain of
    one, or a stage derived from one; for a Python obj.m(...) call with obj entering, obj itself) to a named function
    is resolved in `index` (the same repository only) by simple name and arity, and each resolved definition's OWN body
    is gated (its own parameters entering); a condition that fails on the candidate's own body holds if it holds on
    one such callee body. Callees of callees are never read. A Julia call through a parameter or a field of one
    (integrator.f(...)) is not a named function and is not followed; neither is a Python call of a parameter (f(...)).
    """
    own = gate(params, body, language, path)
    calls_out = own.pop("calls_out")
    res = dict(own)
    res["own"] = {k: own[k] for k in "abc"}
    res["via"] = {}
    res["followed"] = []
    if all(own[k] for k in "abc"):
        res["passed_on"] = "own body"
        return res
    seen = set()
    for oc in calls_out:
        for d in (index.by_name.get(oc["name"], []) if index is not None else []):
            key = (d["path"], d["line"], d["qualname"])
            if key == self_key or not arity_ok(oc, d):
                continue
            if key not in seen:
                seen.add(key)
                res["followed"].append("%s at %s:%d" % (d["qualname"], d["path"], d["line"]))
            cr = index.own(d)
            for k in "abc":
                if not res[k] and cr[k]:
                    res[k] = True
                    res["via"][k] = {"callee": d["qualname"], "definition": "%s:%d" % (d["path"], d["line"]),
                                     "call": "%s:%d" % (path, oc["line"]), "passes": oc["passes"]}
                    res[k + "_evidence"] = "one level: %s (%s:%d), called at %s:%d: %s" % (
                        d["qualname"], d["path"], d["line"], path, oc["line"], cr[k + "_evidence"])
                    if k == "c":
                        res["step_size"] = cr["step_size"]
    res["passed_on"] = "one level" if all(res[k] for k in "abc") else None
    return res


def gate_python_source(src, path, line, qualname, index=None):
    """Gate the Python definition at (line, qualname) of a source text; None if not found. One-level callees are
    resolved in `index` (the definitions of the same repository); without one, in this source alone."""
    pf = population.PyFile("", path, src)
    if index is None:
        index = index_python({path: src})
    for fn, cls_chain, _nested in pf.defs():
        qn = ".".join(cls_chain + [fn.name])
        if fn.lineno == line and qn == qualname:
            ps, body = py_function(fn)
            return gate_one_level(ps, body, "python", path, index, (path, line, qn))
    return None


def gate_julia_records(recs, path, line, name, index=None):
    """As gate_python_source, for Julia def records (population_r4_jl.jl); without `index`, callees come from recs."""
    if index is None:
        index = index_julia(recs)
    for r in recs:
        if r.get("kind") == "def" and r["path"] == path and r["line"] == line and r["name"] == name:
            ps, body = jl_function(r)
            return gate_one_level(ps, body, "julia", path, index, (path, line, name))
    return None


def simple_name(e):
    if e["language"] == "julia":
        q = e["qualname"]
        return population.strip_type(q[3:-1]) if q.startswith("(::") else population.last_name(q)
    return e["qualname"].split(".")[-1]


def gate_candidates(cands, clones, julia):
    """Gate each candidate record (population.json format) -> {id: row}."""
    sl_b, gr_b, repos, exts, max_bytes, tpat = population.load_pins()
    pins = json.load(open(population.ARCHIVES))["archives"]
    by_repo = {}
    for e in cands:
        by_repo.setdefault(e["repo"], []).append(e)
    rows = {}
    frames, jl_wanted = [], []
    for r in repos:
        fn = r["full_name"]
        if fn not in by_repo:
            continue
        h, files, _skipped, _n = population.read_archive(clones, fn, r["commit"], exts, max_bytes)
        pin = pins.get(fn)
        if pin is None or pin["commit"] != r["commit"] or pin["tree_sha256"] != h:
            raise SystemExit("tree of %s does not match population_archives.json" % fn)
        py_c = [e for e in by_repo[fn] if e["language"] == "python"]
        if py_c:
            # one level: every Python file of this repository read by population.read_archive is a callee source
            pidx = index_python({p: population.decode(b) for p, b in files.items() if p.endswith(".py")})
            for e in py_c:
                res = gate_python_source(population.decode(files[e["path"]]), e["path"], e["line"], e["qualname"],
                                         index=pidx)
                rows[e["id"]] = make_row(e, res)
            del pidx
        jl_c = [e for e in by_repo[fn] if e["language"] != "python"]
        if jl_c:
            jl_wanted.extend(jl_c)
            for p in sorted(p for p in files if p.endswith(".jl")):
                frames.append((population.repo_dir(fn), p, files[p]))
    recs, raw = run_julia_raw(julia, frames) if frames else ([], [])
    cand_rec, per_repo = {}, {}
    for x, s in zip(recs, raw):
        if x.get("kind") == "def":
            cand_rec.setdefault((x["repo"], x["path"], x["line"], x["name"]), s)
        per_repo.setdefault(x["repo"], ([], []))
        per_repo[x["repo"]][0].append(x)
        per_repo[x["repo"]][1].append(s)
    jidx = {rd: index_julia(xs, ss) for rd, (xs, ss) in per_repo.items()}
    for e in jl_wanted:
        rd = population.repo_dir(e["repo"])
        s = cand_rec.get((rd, e["path"], e["line"], e["qualname"]))
        res = None
        if s is not None:
            ps, body = jl_function(json.loads(s))
            res = gate_one_level(ps, body, "julia", e["path"], jidx.get(rd), (e["path"], e["line"], e["qualname"]))
        rows[e["id"]] = make_row(e, res)
    return rows


def make_row(e, res):
    row = {"id": e["id"], "repo": e["repo"], "path": e["path"], "line": e["line"], "qualname": e["qualname"],
           "language": e["language"], "adapter_kind": e["adapter_kind"],
           "stratum": "DELEGATE" if e["adapter_kind"] == "delegate" else "DIRECT",
           "step_name_match": bool(re.search(population.STEP_NAME, simple_name(e)))}
    if res is None:
        row.update({"found": False, "a": False, "b": False, "c": False, "a_evidence": None, "b_evidence": None,
                    "c_evidence": None, "step_size": None, "kept": False, "note": "definition not found",
                    "own": {"a": False, "b": False, "c": False}, "via": {}, "followed": [], "passed_on": None})
    else:
        row.update(res)
        row["found"] = True
        row["kept"] = res["a"] and res["b"] and res["c"]
    return row


# ---------------------------------------------------------------- outputs

def dumps(doc):
    return json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=True) + "\n"


GROUPS = [("adapter", "got an adapter (R0 or R2')"), ("not a step map", "not a step map"),
          ("needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0)", "needs mesh/solver set-up"),
          ("f is not a right-hand side of y", "f not a RHS")]


def group_of(v):
    return "adapter" if v["decision"] in ("R0", "adapter") else v["reason"]


def inputs_block(pop_sha):
    return {"population_r4_py_sha256": file_sha(os.path.abspath(__file__)),
            "population_r4_jl_sha256": file_sha(JL_HELPER),
            "population_py_sha256": file_sha(os.path.join(HERE, "population.py")),
            "population_json_sha256": pop_sha,
            "population_archives_sha256": file_sha(population.ARCHIVES),
            "python": "%d.%d" % sys.version_info[:2]}


def dev_check(clones, julia, out):
    doc, pop_sha = pinned_population()
    reasons = json.load(open(REASONS))["maps"]
    cands = {e["id"]: e for e in doc["candidates"]}
    missing = sorted(i for i in reasons if i not in cands)
    if missing:
        raise SystemExit("harvest ids not in population.json: %r" % missing[:5])
    rows = gate_candidates([cands[i] for i in sorted(reasons)], clones, julia)
    table = {}
    for i, v in reasons.items():
        g = group_of(v)
        t = table.setdefault(g, {"total": 0, "kept": 0, "excluded": 0, "fails": {"a": 0, "b": 0, "c": 0},
                                 "kept_own_body": 0, "kept_one_level": 0})
        t["total"] += 1
        t["kept" if rows[i]["kept"] else "excluded"] += 1
        if rows[i]["kept"]:
            t["kept_own_body" if rows[i]["passed_on"] == "own body" else "kept_one_level"] += 1
        for k in "abc":
            t["fails"][k] += not rows[i][k]
        rows[i]["round3_group"] = g
    ad = table.get("adapter", {"total": 0, "kept": 0})
    nsm = table.get("not a step map", {"excluded": 0, "total": 0})
    mesh = table.get(GROUPS[2][0], {"kept": 0, "total": 0})
    lost = sorted(i for i in reasons if group_of(reasons[i]) == "adapter" and not rows[i]["kept"])
    res = {"hard_requirement_all_7_adapter_maps_kept": not lost and ad["total"] == 7,
           "adapter_maps_excluded": lost,
           "prediction_ge_250_of_346_not_a_step_map_excluded": nsm["excluded"] >= 250,
           "prediction_most_of_33_needs_mesh_kept": 2 * mesh["kept"] > mesh["total"]}
    res["kept_own_body"] = sum(t["kept_own_body"] for t in table.values())
    res["kept_one_level"] = sum(t["kept_one_level"] for t in table.values())
    d = {"what": "R4-(iii) development check (ARTIFACT_PREREG s14, with the R4-(iii) AMENDMENT one-level delegation): "
                 "the frozen gate of population_r4.py on the 392 round-3 harvest maps, grouped by their round-3 "
                 "'no adapter' reason (adapters/harvest/reasons.json). Run once. Agreement with the round-3 labels is "
                 "descriptive only; the 7/7 keep is a consistency check only (the amendment was written after reading "
                 "the source of those 7 maps).",
         "inputs": dict(inputs_block(pop_sha), reasons_json_sha256=file_sha(REASONS)),
         "table": table, "result": res, "maps": [rows[i] for i in sorted(rows)]}
    text_ = dumps(d)
    with open(os.path.join(out, "dev_check_r4.json"), "w") as f:
        f.write(text_)
    with open(os.path.join(out, "dev_check_r4.md"), "w") as f:
        f.write(render_dev(d, hashlib.sha256(text_.encode()).hexdigest()))
    return d


def render_dev(d, sha):
    L = ["# R4-(iii) development check: the gate on the 392 round-3 harvest maps", "",
         "Generated by `benchmark/stepmap/population_r4.py dev-check` with `dev_check_r4.json` (sha256 %s). Run once, "
         "after the R4-(iii) line, its AMENDMENT (one-level delegation) and the gate code were committed. Agreement "
         "with the round-3 labels is descriptive only (the gate was designed against them); the 7/7 keep is a "
         "consistency check only (the amendment was written after reading the source of those 7 maps). Fail counts "
         "are after one-level reading." % sha, "",
         "| round-3 group | maps | kept | own body | one level | excluded | fail (a) | fail (b) | fail (c) |",
         "|---|---|---|---|---|---|---|---|---|"]
    for g, label in GROUPS:
        t = d["table"].get(g)
        if t:
            L.append("| %s | %d | %d | %d | %d | %d | %d | %d | %d |" % (
                label, t["total"], t["kept"], t["kept_own_body"], t["kept_one_level"], t["excluded"],
                t["fails"]["a"], t["fails"]["b"], t["fails"]["c"]))
    r = d["result"]
    L += ["", "Kept on the own body: %d; kept through one level of delegation: %d." % (
        r["kept_own_body"], r["kept_one_level"])]
    for m in d["maps"]:
        if m.get("round3_group") == "adapter":
            L.append("- adapter map %s (%s:%d): %s%s" % (
                m["qualname"], m["path"], m["line"], "kept, " + m["passed_on"] if m["kept"] else "EXCLUDED",
                "" if m["passed_on"] != "one level" else " (" + "; ".join(
                    "%s via %s at %s" % (k, v["callee"], v["definition"]) for k, v in sorted(m["via"].items())) + ")"))
    L += ["", "- HARD: all 7 adapter maps kept: %s%s" % (
        "yes" if r["hard_requirement_all_7_adapter_maps_kept"] else "NO (STOP)",
        "" if not r["adapter_maps_excluded"] else "; excluded: " + ", ".join(r["adapter_maps_excluded"])),
        "- Prediction, at least 250 of the 346 'not a step map' excluded: %s" % (
            "met" if r["prediction_ge_250_of_346_not_a_step_map_excluded"] else "missed"),
        "- Prediction, most of the 33 'needs mesh/solver set-up' kept: %s" % (
            "met" if r["prediction_most_of_33_needs_mesh_kept"] else "missed"), ""]
    return "\n".join(L)


def population_run(clones, julia, out):
    doc, pop_sha = pinned_population()
    reasons = json.load(open(REASONS))["maps"]
    cands = [e for e in doc["candidates"] if e["in_scope"]]
    rows = gate_candidates(cands, clones, julia)
    for i, r in rows.items():
        r["seen_in_round3"] = i in reasons
        r["stratum_seen"] = "%s, %s" % (r["stratum"], "seen in round 3" if r["seen_in_round3"] else "new")
    rs = [rows[i] for i in sorted(rows)]
    kept = [r for r in rs if r["kept"]]

    def tally(key):
        t = {}
        for r in rs:
            k = r[key]
            x = t.setdefault(k if isinstance(k, str) else ("seen" if k else "new"),
                             {"in_scope": 0, "kept": 0, "kept_own_body": 0, "kept_one_level": 0})
            x["in_scope"] += 1
            x["kept"] += r["kept"]
            if r["kept"]:
                x["kept_own_body" if r["passed_on"] == "own body" else "kept_one_level"] += 1
        return dict(sorted(t.items()))
    counts = {"in_scope": len(rs), "kept": len(kept), "not_found": sum(not r["found"] for r in rs),
              "kept_own_body": sum(r["passed_on"] == "own body" for r in kept),
              "kept_one_level": sum(r["passed_on"] == "one level" for r in kept),
              "by_stratum_and_seen": tally("stratum_seen"),
              "by_repository": tally("repo"), "by_language": tally("language"), "by_stratum": tally("stratum"),
              "seen_vs_new": tally("seen_in_round3"),
              "step_name_match_among_kept": sum(r["step_name_match"] for r in kept),
              "fails": {k: sum(not r[k] for r in rs) for k in "abc"}}
    counts["prediction_150_to_450_met"] = PRED_POP[0] <= len(kept) <= PRED_POP[1]
    d = {"what": "Round-4 population (ARTIFACT_PREREG s14 R4-(iii) with its AMENDMENT one-level delegation): the "
                 "frozen gate of population_r4.py applied to every in-scope 13.2 candidate of population.json. kept = "
                 "in the round-4 population; passed_on = 'own body' or 'one level'.",
         "inputs": dict(inputs_block(pop_sha), reasons_json_sha256=file_sha(REASONS)),
         "counts": counts, "candidates": rs}
    text_ = dumps(d)
    with open(os.path.join(out, "population_r4.json"), "w") as f:
        f.write(text_)
    with open(os.path.join(out, "population_r4.md"), "w") as f:
        f.write(render_pop(d, hashlib.sha256(text_.encode()).hexdigest()))
    return d


def render_pop(d, sha):
    c = d["counts"]
    L = ["# Round-4 population (s14 R4-(iii)): summary", "",
         "Generated by `benchmark/stepmap/population_r4.py population` with `population_r4.json` (sha256 %s)." % sha,
         "", "In scope (13.2): %d. Kept by the gate: %d. Definition not found: %d. Prediction 1365 -> roughly 150 to "
         "450: %s." % (c["in_scope"], c["kept"], c["not_found"], "met" if c["prediction_150_to_450_met"] else
                       "missed"),
         "Kept on the own body: %d; kept through one level of delegation: %d." % (c["kept_own_body"],
                                                                                   c["kept_one_level"]),
         "Fail counts over the in-scope candidates (after one-level reading): (a) %d, (b) %d, (c) %d. Kept with a "
         "STEP_NAME match: %d of %d."
         % (c["fails"]["a"], c["fails"]["b"], c["fails"]["c"], c["step_name_match_among_kept"], c["kept"]), ""]
    for title, key in (("Stratum (13.2 adapter_kind rule)", "by_stratum"), ("Seen in round 3 vs new", "seen_vs_new"),
                       ("Stratum and seen/new", "by_stratum_and_seen"),
                       ("Language", "by_language"), ("Repository", "by_repository")):
        L += ["## " + title, "", "| | in scope | kept | own body | one level |", "|---|---|---|---|---|"]
        L += ["| %s | %d | %d | %d | %d |" % (k, v["in_scope"], v["kept"], v["kept_own_body"], v["kept_one_level"])
              for k, v in c[key].items()]
        L.append("")
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["dev-check", "population"])
    ap.add_argument("--clones", required=True)
    ap.add_argument("--julia", required=True)
    ap.add_argument("--out", default=HERE)
    a = ap.parse_args(argv)
    socket.socket = population._no_network
    socket.create_connection = population._no_network
    if sys.version_info[:2] != population.PYTHON_VERSION:
        raise SystemExit("population_r4.py needs Python %d.%d (pinned ast)" % population.PYTHON_VERSION)
    jv = subprocess.run([a.julia, "--version"], capture_output=True, text=True).stdout.strip()
    if jv != population.JULIA_VERSION:
        raise SystemExit("Julia is %r, pinned %r" % (jv, population.JULIA_VERSION))
    (dev_check if a.mode == "dev-check" else population_run)(a.clones, a.julia, a.out)


if __name__ == "__main__":
    main()
