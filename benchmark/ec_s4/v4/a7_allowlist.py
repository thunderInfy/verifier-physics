"""EC s4 reader v4, amendment A7: refuse by default (entry benchmark/prereg/20261212T035122Z-ec-s4-v4-a7-refuse-by-default.md).

Three allowlists; anything a list does not admit is UNKNOWN with a named reason:

  A7a dispatch   at every method call the evaluation makes (the key, callees, constructors: Evaluator.call_function)
                 and every registered-helper call (Evaluator.builtin), Julia must be shown to dispatch to the method
                 read (for a helper: to one method, which must not call the helper's own name);
  A7b annotations  no return-type annotation and no `::` in any body the evaluation ran or helper body it relied on;
  A7c closure    every file of the package holds only allowlisted top-level forms, macros, tokens and definitions.

svector_ctor.check_key calls install() before the reader runs and apply() after (the reader tree is not edited:
the two Evaluator methods are wrapped for the duration of one check_key and restored). A result with no failure is
returned unchanged; otherwise certificate["a7"] records the failures and a VERIFIED / REFUTED becomes UNKNOWN with
the first failure's code and reason (A7c, then A7a, then A7b).
"""
from __future__ import annotations

import posixpath
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE / "reader") not in sys.path:
    sys.path.insert(0, str(HERE / "reader"))
import ec_jl as J  # noqa: E402
import ec_pm as PM  # noqa: E402
import ec_reader as R  # noqa: E402
from ec_poly import is_const  # noqa: E402

CODE = {"A7a": "external call", "A7b": "unparsed", "A7c": "package-level overload"}
# A7a: the declared types each argument description admits (besides untyped and Any)
FLOAT_OK = {"Number", "Real", "AbstractFloat", "Float64"}
CONST_OK = {"Number", "Real"}
INT_OK = {"Number", "Real", "Integer", "Signed", "Int", "Int64"}
BOOL_OK = {"Number", "Real", "Integer", "Bool"}
VEC_OK = {"AbstractArray", "AbstractVector", "StaticArray", "StaticVector", "SArray", "SVector"}
# the concrete types a description may be in Julia (a declared type disjoint from all of them is "no")
CONCRETE = {"Float64": ["Float64"], "const": ["Float64", "Int", "Rational"], "Int": ["Int"], "Bool": ["Bool"],
            "state": ["SVector"], "vec": ["SVector", "Vector", "Tuple"], "nt": ["NamedTuple"]}
# A7c
TOP_OK = {"using", "import", "export", "function", "@static if"}
WRAP_OK = {"muladd", "fastmath"}
DEF_MACROS = {"inline", "noinline", "inbounds", "propagate_inbounds", "boundscheck", "muladd", "fastmath",
              "generated", "doc"}
EXT_DEF_MACROS = {"device_override"}
IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_!]*$")
PARAM = re.compile(r"^([A-Za-z_][A-Za-z0-9_.]*)\s*(\{(.*)\})?\s*$", re.S)


def _a6():
    import dispatch_unique as A6  # noqa: PLC0415  (A6's supertype table, where-clause reader, macro check)
    return A6


# ================================================================================================ the records

def install() -> dict:
    """Wrap the evaluator's method call and builtin call for one check_key. Returns the record (undo with
    uninstall)."""
    rec = {"calls": [], "helpers": [], "states": set(), "pending_key": False,
           "orig": (R.Evaluator.call_function, R.Evaluator.builtin, R.KeyReader.evaluate)}
    call_function, builtin, evaluate = rec["orig"]

    def call_function_a7(self, fd, args):
        if rec["pending_key"]:
            rec["pending_key"] = False
            rec["states"] |= {id(a) for a in args if isinstance(a, R.Vec)}
        rec["calls"].append((self.src, fd, [describe(a, rec["states"]) for a in args]))
        return call_function(self, fd, args)

    def builtin_a7(self, name, vals, nd, env):
        if name in R.REGISTERED_HELPERS and len(vals) == 2:
            rec["helpers"].append((self.src, name, [describe(v, rec["states"]) for v in vals]))
        return builtin(self, name, vals, nd, env)

    def evaluate_a7(self, *a, **k):
        rec["pending_key"] = True
        return evaluate(self, *a, **k)

    R.Evaluator.call_function, R.Evaluator.builtin, R.KeyReader.evaluate = call_function_a7, builtin_a7, evaluate_a7
    return rec


def uninstall(rec):
    R.Evaluator.call_function, R.Evaluator.builtin, R.KeyReader.evaluate = rec["orig"]


def describe(v, states):
    """The argument description of a reader value (entry, A7a)."""
    if isinstance(v, R.Sc):
        return ("const",) if is_const(v.rf.num) and not v.rf.den else ("Float64",)
    if isinstance(v, R.IntV):
        return ("Int",)
    if isinstance(v, R.BoolV):
        return ("Bool",)
    if isinstance(v, R.Vec):
        return ("state", len(v.items)) if id(v) in states else ("vec",)
    if isinstance(v, R.EqV):
        return ("eq", v.type)
    if isinstance(v, R.StructV):
        return ("struct", v.type)
    if isinstance(v, R.NTV):
        return ("nt",)
    return ("?",)


def dtext(d):
    return {"const": "a constant", "state": "SVector{%s, Float64}", "vec": "a vector", "eq": "%s",
            "struct": "%s", "nt": "NamedTuple", "?": "unknown"}.get(d[0], d[0]).replace("%s", str(d[-1])) \
        if len(d) > 1 or d[0] in ("const", "vec", "nt", "?") else d[0]


# ================================================================================================ A7a: types

def struct_params(src, S):
    """Number of type parameters in the header of struct S (None: not a source struct or not found)."""
    sd = src.structs.get(S)
    if sd is None:
        return None
    m = re.search(r"\bstruct\s+" + re.escape(S) + r"\s*(\{([^}]*)\})?", src.texts.get(sd.file, ""))
    if not m:
        return None
    return 0 if m.group(1) is None else len([x for x in m.group(2).split(",") if x.strip()])


def _bare(text):
    return text.split(".")[-1]


def _chain(src, t):
    return _a6().chain(src, t)


def _disjoint(src, bare, d):
    """A declared bare type disjoint from every concrete type the description may be."""
    cs = CONCRETE.get(d[0]) or ([d[1]] if d[0] in ("eq", "struct") else None)
    if not cs:
        return False
    cp, okp = _chain(src, bare)
    if not okp:
        return False
    for c in cs:
        cc, okc = _chain(src, c)
        if not okc or bare in cc or c in cp:
            return False
    return True


def ok_list(src, d):
    k = d[0]
    if k == "Float64":
        return FLOAT_OK
    if k == "const":
        return CONST_OK
    if k == "Int":
        return INT_OK
    if k == "Bool":
        return BOOL_OK
    if k == "state":
        return VEC_OK
    if k == "nt":
        return {"NamedTuple"}
    if k in ("eq", "struct"):
        ch, _ = _chain(src, d[1])
        return set(ch) - {"Any"}
    return set()


def _elem(x, bounds, occ, src):
    """A type parameter standing for Float64 (an element type, an equations parameter)."""
    x = x.strip()
    if x == "Float64":
        return "yes", "Float64"
    if x.startswith("<:"):
        b = _bare(x[2:].strip())
        return ("yes", x) if b in FLOAT_OK else ("unknown", f"{x} not on the list")
    if bounds is not None and x in bounds and occ.get(x, 0) == 1:
        b = bounds[x]
        if b is None or _bare(b.strip()) in FLOAT_OK:
            return "yes", f"free type variable {x}"
        return "unknown", f"type variable {x} <: {b}"
    if x in _a6().SUPERS:
        return "no", f"{x} is not Float64 (type parameters are invariant)"
    return "unknown", f"type parameter {x} not read"


def judge(src, d, text, bounds, occ):
    """yes / no / unknown for an argument described by d against a declared parameter type text (entry, A7a)."""
    if text is None:
        return "yes", "untyped"
    s = text.strip()
    if "$" in s:
        return "unknown", "interpolated type"
    if bounds is not None and s in bounds:
        if occ.get(s, 0) > 1:
            return "diag", s
        if bounds[s] is None:
            return "yes", f"unbounded type variable {s}"
        return judge(src, d, bounds[s], bounds, occ)
    m = PARAM.match(s)
    if not m:
        return "unknown", f"type form {s!r} not read"
    bare = _bare(m.group(1))
    if bare == "Any" and m.group(2) is None:
        return "yes", "Any"
    allowed = ok_list(src, d)
    if bare not in allowed:
        if _disjoint(src, bare, d):
            return "no", f"{dtext(d)} is not a {bare}"
        return "unknown", f"{bare} is not on the list for {dtext(d)}"
    if m.group(2) is None:
        return "yes", f"{dtext(d)} <: {bare}"
    ps = [x.strip() for x in _a6()._split_top(m.group(3))]
    if d[0] == "state":
        n = str(d[1])
        if bare in ("SVector", "StaticVector") and len(ps) in (1, 2):
            rels = [("yes", "") if ps[0] == n or (bounds and ps[0] in bounds and occ.get(ps[0], 0) == 1)
                    else (("no", f"length {ps[0]} is not {n}") if ps[0].isdigit() else ("unknown", ps[0]))]
            rels += [_elem(p, bounds, occ, src) for p in ps[1:]]
        elif bare in ("AbstractVector",) and len(ps) == 1:
            rels = [_elem(ps[0], bounds, occ, src)]
        elif bare == "AbstractArray" and len(ps) == 2:
            rels = [_elem(ps[0], bounds, occ, src),
                    ("yes", "") if ps[1] == "1" or (bounds and ps[1] in bounds and occ.get(ps[1], 0) == 1)
                    else (("no", f"dimension {ps[1]}") if ps[1].isdigit() else ("unknown", ps[1]))]
        else:
            return "unknown", f"{s}: parameters not read"
    elif d[0] == "eq" and bare == d[1] and struct_params(src, bare) == 1 and len(ps) == 1:
        rels = [_elem(ps[0], bounds, occ, src)]
    else:
        return "unknown", f"{s}: parameters not read for {dtext(d)}"
    for r, why in rels:
        if r != "yes":
            return r, f"{s}: {why}"
    return "yes", s


def status(src, fd, descs):
    """(yes / no / unknown, why) of method fd for a call with argument descriptions descs."""
    A6 = _a6()
    n = len(descs)
    pos = list(fd.params)
    va = pos[-1] if pos and pos[-1].vararg else None
    fixed = pos[:-1] if va else pos
    required = sum(1 for p in fixed if p.default is None)
    if n < required or (va is None and n > len(fixed)):
        return "no", f"arity {n} not in {required}..{'*' if va else len(fixed)}"
    if fd.kwparams or va is not None or any(p.default is not None for p in fixed):
        return "unknown", "keyword, default or vararg parameters"
    mm = A6.macro_made(fd)
    if mm:
        return "unknown", mm
    bounds = A6.where_bounds(fd)
    if bounds is None:
        if fd.where:
            return "unknown", "where clause not found"
        bounds = {}
    occ = {v: sum(len(re.findall(r"(?<![\w.])" + re.escape(v) + r"(?![\w])", p.type_text or "")) for p in pos)
           for v in bounds}
    rels = []
    diag = {}
    for p, d in zip(fixed, descs):
        r, why = judge(src, d, p.type_text, bounds, occ)
        if r == "diag":
            diag.setdefault(why, []).append(d)
            continue
        rels.append((r, f"{p.name or '_'}::{p.type_text}: {why}" if p.type_text else why))
    for v, ds in diag.items():
        whole = sum(1 for p in fixed if (p.type_text or "").strip() == v)
        if whole != occ[v] or len(set(ds)) != 1 or ds[0][0] not in ("Float64", "Int"):
            rels.append(("unknown", f"type variable {v} in several parameters ({', '.join(map(dtext, ds))})"))
        else:
            r, why = judge(src, ds[0], bounds[v], bounds, {}) if bounds[v] else ("yes", "unbounded")
            rels.append((r, f"diagonal {v} = {dtext(ds[0])}: {why}"))
    for want in ("no", "unknown"):
        if any(r == want for r, _ in rels):
            return want, "; ".join(w for r, w in rels if r == want)
    return "yes", "; ".join(w for _, w in rels)


def _point(fd, i):
    """(bare declared type of position i, its text, diagonal?) for the specificity order."""
    p = fd.params[i]
    t = (p.type_text or "").strip()
    bounds = _a6().where_bounds(fd) or {}
    if t in bounds:
        n = sum(1 for q in fd.params if (q.type_text or "").strip() == t)
        b = bounds[t]
        return (_bare(PARAM.match(b.strip()).group(1)) if b and PARAM.match(b.strip()) else "Any"), \
            (b or "Any").strip(), n > 1
    if not t:
        return "Any", "Any", False
    m = PARAM.match(t)
    return (_bare(m.group(1)) if m else None), t, False


def more_specific(src, a, b):
    """a strictly more specific than b (both applicable), by the entry's two clauses; False when not shown."""
    strict, diag_a, diag_b = False, False, False
    for i in range(len(a.params)):
        ba, ta, da = _point(a, i)
        bb, tb, db = _point(b, i)
        diag_a |= da
        diag_b |= db
        if ba is None or bb is None:
            return False
        if ba == bb:
            if ta != tb and ("{" in ta or "{" in tb):
                return False
            continue
        if bb != "Any" and bb not in _chain(src, ba)[0]:
            return False
        strict = True
    if diag_b:
        return False
    if diag_a:
        return not strict
    return strict


def _sig(fd):
    return f"{fd.name}({', '.join((p.name or '') + ('::' + p.type_text if p.type_text else '') for p in fd.params)})" \
           f" at {fd.loc}"


def methods(src, ext, name):
    """(the methods of `name` A7a compares, a failure cause or None)."""
    A6 = _a6()
    ctor = name in src.structs
    ms = [fd for fd in src.funcs.get(name, []) if ctor or fd.owner_struct is None]
    allfd = src.funcs.get(name, [])
    texts = [(p, t, False) for p, t in sorted(src.texts.items())] + [(p, t, True) for p, t in sorted(ext.items())]
    for p, text, is_ext in texts:
        for nm, line, form in J.overload_definitions(text, {name}):
            where = f"{p}:{line}"
            if nm in ("$", "?"):
                return ms, f"a definition the reader cannot name ({form}) at {where}"
            if nm != name:
                continue
            if is_ext:
                return ms, f"a definition of {name} in ext/ at {where}"
            here = [fd for fd in allfd if fd.file == p and line in (fd.def_line, fd.line)]
            if not here and A6.bare_declaration(src, p, text, line, name):
                continue
            if not here:
                return ms, f"a definition of {name} the reader did not index at {where}"
            if form != "unqualified":
                return ms, f"a {form} definition of {name} at {where}"
    return ms, None


def dispatch(src, ext, name, descs, read):
    """None when A7a shows Julia dispatches to `read` (a helper: read None, to one method that does not call `name`);
    else the cause."""
    ms, why = methods(src, ext, name)
    if why:
        return why
    st = [(fd, *status(src, fd, descs)) for fd in ms]
    if name in src.structs and not any(fd.owner_struct == name for fd in src.funcs.get(name, [])):
        if len(descs) == len(src.structs[name].fields):
            return f"Julia's default constructor {name}({len(descs)} fields) may apply"
    unknown = [(fd, w) for fd, s, w in st if s == "unknown" and fd is not read]
    if unknown:
        fd, w = unknown[0]
        return f"another method may apply: {_sig(fd)} ({w})"
    yes = [fd for fd, s, _ in st if s == "yes"]
    if read is None:
        if not yes:
            return "no method shown to apply" + "".join(f"; {_sig(fd)}: {s}: {w}" for fd, s, w in st)
        best = [fd for fd in yes if all(g is fd or more_specific(src, fd, g) for g in yes)]
        if len(best) != 1:
            return "several methods may apply: " + "; ".join(_sig(fd) for fd in yes)
        pick = best[0]
        a, b = pick.body_range
        toks = pick.toks
        if any(t.kind == "id" and t.text == name and k + 1 < b and toks[k + 1].text == "("
               for k, t in enumerate(toks[a:b], a)):
            return f"the helper method picked calls {name} (a forward picked for these types): {_sig(pick)}"
        return None
    s, w = next(((s, w) for fd, s, w in st if fd is read), ("unknown", "the method read is not a method of the name"))
    if s != "yes":
        return f"the method read is {s}: {_sig(read)}: {w}"
    if read.kwparams or any(p.default is not None or p.vararg for p in read.params):
        return f"keyword, default or vararg parameters: {_sig(read)}"
    for fd in yes:
        if fd is not read and not more_specific(src, read, fd):
            return f"another method may apply: {_sig(fd)} (not shown less specific than {_sig(read)})"
    return None


def a7a(rec, ext) -> list:
    out, seen = [], set()
    for src, fd, descs in rec["calls"]:
        k = (id(fd), tuple(descs))
        if k in seen:
            continue
        seen.add(k)
        why = dispatch(src, ext, fd.name, descs, fd)
        if why:
            out.append(fail("A7a", f"{fd.name}({', '.join(map(dtext, descs))}) {why}", fd.loc))
    for src, name, descs in rec["helpers"]:
        k = (name, tuple(descs))
        if k in seen:
            continue
        seen.add(k)
        why = dispatch(src, ext, name, descs, None)
        if why:
            out.append(fail("A7a", f"{name}({', '.join(map(dtext, descs))}) {why}", None))
    return out


# ================================================================================================ A7b

def read_bodies(rec) -> list:
    out = []
    for src, fd, _ in rec["calls"]:
        if fd not in out:
            out.append(fd)
    for src, name, _ in rec["helpers"]:
        for fd in src.funcs.get(name, []):
            if fd.owner_struct is None and fd not in out:
                out.append(fd)
    return out


def a7b(rec) -> list:
    out = []
    for fd in read_bodies(rec):
        if fd.rettype is not None:
            out.append(fail("A7b", f"type annotation ::{fd.rettype} (return type of {fd.name})", fd.loc))
            continue
        a, b = fd.body_range
        t = next((t for t in fd.toks[a:b] if t.kind == "op" and t.text == "::"), None)
        if t is not None:
            out.append(fail("A7b", f"type annotation :: in the body of {fd.name}", f"{fd.file}:{t.line}"))
    return out


# ================================================================================================ A7c

def _imports(toks) -> set:
    """Names brought in by `import M: a, b` / `import M.a` (extensible by an unqualified definition)."""
    out = set()
    for k, t in enumerate(toks):
        if not (t.kind == "kw" and t.text == "import"):
            continue
        e = J.stmt_end(toks, k)
        seg = toks[k + 1:e]
        colon = next((i for i, x in enumerate(seg) if x.kind == "op" and x.text == ":"), None)
        if colon is not None:
            items = seg[colon + 1:]
            i = 0
            while i < len(items):
                x = items[i]
                if x.kind in ("id", "op") and x.text not in (",", "(", ")"):
                    name = x.text
                    if i + 2 < len(items) and items[i + 1].kind == "id" and items[i + 1].text == "as":
                        name = items[i + 2].text
                        i += 2
                    out.add(name)
                i += 1
        else:
            for i, x in enumerate(seg):
                if x.kind == "op" and x.text == "." and i + 1 < len(seg) and seg[i + 1].kind in ("id", "op"):
                    out.add(seg[i + 1].text)
    return out


def _const_name(toks, line):
    for k, t in enumerate(toks):
        if t.line == line and t.kind == "kw" and t.text == "const":
            return next((x.text for x in toks[k + 1:J.stmt_end(toks, k)] if x.kind == "id"), None)
    return None


def a7c(files: dict, ext: dict) -> list:
    allf = dict(files) | dict(ext)
    out, toks_of, idx = [], {}, {}
    for p, text in sorted(allf.items()):
        try:
            toks_of[p] = J.tokenize(text)
            idx[p] = J.index_file(p, text)
        except J.JuliaParseError as e:
            out.append(fail("A7c", f"the file does not parse ({e})", p))
    defined, imported = set(), set()
    for p, fx in idx.items():
        defined |= {fd.name for fd in fx.functions} | {s.name for s in fx.structs} | set(fx.abstract)
    for p, toks in toks_of.items():
        imported |= _imports(toks)
        defined |= {nm for nm, _, _ in J.overload_definitions(allf[p], {t.text for t in toks if t.kind == "id"})}
    judged = {}

    def accepted(p, name):
        k = (p if p.startswith("ext/") else "src", name)
        if k not in judged:
            fs = dict(files) | ({p: allf[p]} if p.startswith("ext/") else {})
            judged[k] = PM.judge(R.Source(fs), name).ok
        return judged[k]

    for p in sorted(idx):
        toks, fx, text = toks_of[p], idx[p], allf[p]
        is_ext = p.startswith("ext/")
        for k, t in enumerate(toks):
            nxt = toks[k + 1] if k + 1 < len(toks) else None
            call = nxt is not None and nxt.kind == "op" and nxt.text == "("
            if t.kind == "id" and t.text in ("eval", "include_string") and call:
                out.append(fail("A7c", f"{t.text}(...)", f"{p}:{t.line}"))
            elif t.kind == "macro" and t.text == "eval":
                out.append(fail("A7c", "@eval", f"{p}:{t.line}"))
            elif t.kind == "id" and t.text == "Meta" and nxt is not None and nxt.text == ".":
                out.append(fail("A7c", "Meta.", f"{p}:{t.line}"))
            elif t.kind == "id" and t.text == "include" and call:
                arg = toks[k + 2] if k + 2 < len(toks) else None
                close = toks[k + 3] if k + 3 < len(toks) else None
                if arg is None or arg.kind != "str" or close is None or close.text != ")" or \
                        not arg.text.startswith('"') or "$" in arg.text:
                    out.append(fail("A7c", "include of a path that is not one string literal", f"{p}:{t.line}"))
                    continue
                path = arg.text.strip('"')
                if not path.endswith(".jl"):
                    out.append(fail("A7c", f"include of a non-.jl path {path!r}", f"{p}:{t.line}"))
                elif posixpath.normpath(posixpath.join(posixpath.dirname(p), path)) not in allf:
                    out.append(fail("A7c", f"include of a file not in the tree {path!r}", f"{p}:{t.line}"))
        for line, word in fx.other:
            if word in TOP_OK:
                continue
            if word == "const":
                name = _const_name(toks, line)
                if name is None or name in defined or name in R.BUILTINS | PM.PM_NAMES | PM.HELPERS:
                    out.append(fail("A7c", f"const {name} over a function, type or builtin name", f"{p}:{line}"))
                continue
            out.append(fail("A7c", f"top-level {word} statement", f"{p}:{line}"))
        for m, line in ([fx.wrapper] if fx.wrapper else []) + list(fx.block_macros):
            if m not in WRAP_OK:
                out.append(fail("A7c", f"top-level @{m} block", f"{p}:{line}"))
        for fd in fx.functions:
            bad = [m for m, _, _ in fd.macros if m not in DEF_MACROS and not (is_ext and m in EXT_DEF_MACROS)]
            if bad:
                out.append(fail("A7c", f"macro @{bad[0]} on the definition of {fd.name}", fd.loc))
        for name, line, form in J.overload_definitions(text, {t.text for t in toks if t.kind in ("id", "op")}):
            is_op = not IDENT.match(name)
            if form == "unqualified" and not is_op and name not in imported:
                continue
            if is_ext and _device_override(text, line):
                continue
            if not is_op and form in ("unqualified", "qualified") and name in PM.PM_NAMES | PM.HELPERS \
                    and accepted(p, name):
                continue
            what = ("the operator " + name if is_op else
                    f"the imported name {name}" if form == "unqualified" else f"{name} ({form})")
            out.append(fail("A7c", f"a definition of {what}", f"{p}:{line}"))
    return out


def _device_override(text, line):
    import tripwire_v4 as TW  # noqa: PLC0415
    return TW._is_device_override(text, line)


# ================================================================================================ the result

def fail(rule, why, where):
    return {"rule": rule, "code": CODE[rule], "why": why + (f" at {where}" if where else ""), "where": where}


def failures(rec, files, ext) -> list:
    return a7c(files, ext) + a7a(rec, ext) + a7b(rec)


def apply(r: dict, files: dict, ext: dict, rec: dict, C) -> dict:
    fails = failures(rec, files, ext)
    if not fails:
        return r
    cert = dict(r["certificate"])
    cert["a7"] = {"state": "refused", "failures": fails, "incoming_sha256": r["sha256"]}
    out = dict(r)
    if r["verdict"] in ("VERIFIED", "REFUTED"):
        f = fails[0]
        reason = f"{f['code']}: {f['rule']}: {f['why']}"
        cert["reason"], cert["reason_code"] = reason, f["code"]
        out["verdict"], out["reason"], out["recheck"] = "UNKNOWN", reason, None
    out["certificate"] = cert
    out["sha256"] = C.sha256(cert)
    return out
