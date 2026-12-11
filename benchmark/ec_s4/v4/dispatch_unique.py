"""EC s4 reader v4, allowance A6 [dispatch:unique] (entry benchmark/prereg/20261211T105456Z-ec-s4-v4-step1-entry-a6.md).

The v4 reader (tree 78c16a76, not edited) resolves a call of a same-source function with several methods by
ec_reader.resolve: same arity, bare declared types, then the unique most specific candidate. A6 replaces that function
while A6's check_key runs (ec_reader.resolve is looked up at call time by the scan and the evaluation) by `resolve`
below, which falls back to the frozen resolve outside A6's scope (entry, 2) and, in scope, reads a method only when it
is the ONLY one that can apply to the argument types the reading fixes (entry, 4): each method is yes / no / maybe;
exactly one yes and no maybe -> that method (if it has no keyword, default or vararg parameter); anything else is
refused. No specificity rule is implemented: two applicable methods refuse even when one is more specific.
Since entry 20261211T223154Z a function with ONE method is judged by the same rule: yes -> read as before (no
decision, no tag); no or maybe -> refused, 'A6: no applicable method shown' (single_method); and a bare declaration
`function f end` is read from the parser's own record, so the two-line form is not counted as a method.

  check_key(files, path, system, claim="reals", ext=None, out_dir=None, **kw)   -> the reader's result shape

Order: A6.check_key around evalpoly_sum.check_key (A3 rewrite, A1 pre-pass, v4 reader with A6's resolve, A2, A3 tags
and G0), then A6's tag [dispatch:unique] (VERIFIED / REFUTED with a pick only) and the text of a reason A6 caused
(code unchanged, 'external call'). Record: certificate["a6"].
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import evalpoly_sum as A3  # noqa: E402  (A3 rewrite + A1 pre-pass + v4 reader + A2)

P, C, J = A3.P, A3.C, A3.J
import ec_reader as R  # noqa: E402  (the v4 reader's module, as loaded by muladd_prepass)
import ec_pm as PM  # noqa: E402

assert Path(R.__file__).resolve().parent == HERE / "reader", R.__file__

TAG = "dispatch:unique"
FROZEN_RESOLVE = R.resolve
WHITELIST = {"inline", "noinline", "inbounds", "propagate_inbounds", "boundscheck", "muladd", "doc", "static"}
FLOAT_SPECIFIC = {"AbstractFloat", "Float64", "Float32", "Float16", "BigFloat"}
MAYBE_BARE = {"Union", "Vararg", "Type", "UnionAll", "DataType"}
_SIGNED = ["Signed", "Integer", "Real", "Number", "Any"]
_UNSIGNED = ["Unsigned", "Integer", "Real", "Number", "Any"]
_FLOAT = ["AbstractFloat", "Real", "Number", "Any"]
# Base / StaticArrays types whose supertype chain we state (entry, 4); a name outside this table and the source has an
# unknown chain, so it is never judged disjoint from anything
SUPERS = {
    "Any": [], "Number": ["Any"], "Real": ["Number", "Any"], "Integer": ["Real", "Number", "Any"],
    "Signed": ["Integer", "Real", "Number", "Any"], "Unsigned": ["Integer", "Real", "Number", "Any"],
    "Int": ["Int64"] + _SIGNED, "Int64": ["Int"] + _SIGNED, "Int8": _SIGNED, "Int16": _SIGNED, "Int32": _SIGNED,
    "Int128": _SIGNED, "BigInt": _SIGNED, "UInt": ["UInt64"] + _UNSIGNED, "UInt64": ["UInt"] + _UNSIGNED,
    "UInt8": _UNSIGNED, "UInt16": _UNSIGNED, "UInt32": _UNSIGNED, "UInt128": _UNSIGNED,
    "Bool": ["Integer", "Real", "Number", "Any"],
    "AbstractFloat": ["Real", "Number", "Any"], "Float64": _FLOAT, "Float32": _FLOAT, "Float16": _FLOAT,
    "BigFloat": _FLOAT, "Rational": ["Real", "Number", "Any"], "AbstractIrrational": ["Real", "Number", "Any"],
    "Complex": ["Number", "Any"],
    "AbstractArray": ["Any"], "AbstractVector": ["AbstractArray", "Any"], "AbstractMatrix": ["AbstractArray", "Any"],
    "DenseVector": ["AbstractVector", "AbstractArray", "Any"], "Vector": ["DenseVector", "AbstractVector",
                                                                          "AbstractArray", "Any"],
    "StaticArray": ["AbstractArray", "Any"], "StaticVector": ["StaticArray", "AbstractVector", "AbstractArray", "Any"],
    "SArray": ["StaticArray", "AbstractArray", "Any"],
    "SVector": ["SArray", "StaticVector", "StaticArray", "AbstractVector", "AbstractArray", "Any"],
    "Tuple": ["Any"], "NTuple": ["Tuple", "Any"], "NamedTuple": ["Any"], "Val": ["Any"], "Function": ["Any"],
    "Symbol": ["Any"], "AbstractString": ["Any"], "String": ["AbstractString", "Any"], "Nothing": ["Any"],
}
IDENT = re.compile(r"^([A-Za-z_][A-Za-z0-9_.!]*)\s*(\{(.*)\})?\s*$", re.S)


# ------------------------------------------------------------------------------------------------ the context

class Ctx:
    """One A6 check_key: the ext/ files and every decision made by `resolve`."""

    def __init__(self, ext: dict):
        self.ext = dict(ext)
        self.decisions = []
        self.deferred = []
        self.single_yes = []          # single-method calls judged yes (entry 20261211T223154Z): read as before
        self._info = {}

    def info(self, src, name):
        k = (id(src), name)
        if k not in self._info:
            self._info[k] = name_info(src, self.ext, name)
        return self._info[k]


_CTX: Ctx | None = None


def _toks(text):
    try:
        return J.tokenize(text)
    except J.JuliaParseError:
        return None


def bare_declaration(src, path, text, line, name) -> bool:
    """Amendment 20261211T110315Z: an unqualified `function f end` in a src/ file, recorded by index_file as a bare
    `function` (not a method). Read through the parser's own record (entry 20261211T223154Z, part 3): the line is in
    ec_jl.bare_declaration_lines (so the `end` may be on a later line), and every definition of f overload_definitions
    finds there is unqualified (bare_declaration_lines also matches `function M.f end`)."""
    fx = src.files.get(path)
    if fx is None or (line, "function") not in fx.other:
        return False
    if line not in J.bare_declaration_lines(text, name):
        return False
    return all(form == "unqualified" for nm, ln, form in J.overload_definitions(text, {name})
               if nm == name and ln == line)


def name_info(src, ext: dict, name: str) -> dict:
    """The methods of `name` (entry, 2) and the conditions c1-c5 (entry, 3)."""
    indexed = [fd for fd in src.funcs.get(name, []) if fd.owner_struct is None]
    fails, unindexed, ext_defs = [], [], []
    texts = [(p, t, False) for p, t in sorted(src.texts.items())] + [(p, t, True) for p, t in sorted(ext.items())]
    for p, text, is_ext in texts:
        for nm, line, form in J.overload_definitions(text, {name}):
            where = f"{p}:{line}"
            if nm in ("$", "?"):
                fails.append(("c2", f"a definition the reader cannot name ({form}) at {where}"))
                continue
            if nm != name:
                continue
            if is_ext:
                ext_defs.append(where)
                fails.append(("c2", f"a method of {name} in ext/ at {where} ({form})"))
                continue
            here = [fd for fd in indexed if fd.file == p and line in (fd.def_line, fd.line)]
            if not here and bare_declaration(src, p, text, line, name):
                continue                   # amendment 20261211T110315Z: `function f end` defines no method
            if not here:
                unindexed.append(where)
                fails.append(("c2", f"a definition of {name} the reader did not index at {where} ({form})"))
            elif form != "unqualified":
                fails.append(("c2", f"a {form} definition of {name} at {where}"))
        toks = _toks(text)
        if toks is None:
            continue
        imports = P.import_tokens(toks)
        for k, t in enumerate(toks):
            if k in imports and t.kind == "id" and t.text == name:
                fails.append(("c1", f"{name} named in a using / import at {p}:{t.line}"))
            if t.kind == "kw" and t.text == "macro":
                fails.append(("c3", f"a macro definition at {p}:{t.line}"))
            if (t.kind == "macro" and t.text == "eval") or (
                    t.kind == "id" and t.text == "eval" and k + 1 < len(toks) and toks[k + 1].text == "("):
                fails.append(("c4", f"eval at {p}:{t.line}"))
            if t.kind == "macro" and t.text not in WHITELIST and k not in imports:
                e = J.stmt_end(toks, k)
                if any(x.kind == "id" and x.text == name for x in toks[k + 1:e]):
                    fails.append(("c5", f"@{t.text} names {name} at {p}:{t.line}"))
    fails = list(dict.fromkeys(fails))
    return {"indexed": indexed, "unindexed": unindexed, "ext": ext_defs,
            "count": len(indexed) + len(unindexed) + len(ext_defs), "fails": fails}


# ------------------------------------------------------------------------------------------------ applicability

def _sig_tokens(fd):
    """Token range of fd's signature after the parameter list: (close paren index, signature end)."""
    toks = fd.toks
    a, b = fd.body_range
    end = a - 1 if fd.oneline else a          # one-line form: the body starts after `=`
    k = next((i for i in range(end - 1, -1, -1) if toks[i].line == fd.def_line and toks[i].text == fd.name), None)
    if k is None:
        return None
    while k < end and not (toks[k].kind == "op" and toks[k].text == "("):
        k += 1
    if k >= end:
        return None
    return J._close(toks, k), end


def where_bounds(fd) -> dict | None:
    """Type variable -> the text of its upper bound (None: unbounded). None if the signature is not found."""
    rng = _sig_tokens(fd)
    if rng is None:
        return None
    toks = fd.toks
    k, end = rng
    out = {}
    while k < end:
        t = toks[k]
        if t.kind == "kw" and t.text == "where":
            k += 1
            if toks[k].kind == "op" and toks[k].text == "{":
                c = J._close(toks, k)
                for s, e in J._split_commas(toks, k + 1, c - 1)[0]:
                    up = s + 1 < e and toks[s + 1].text == "<:"
                    out[toks[s].text] = J._text(toks, s + 2, e).strip() if up else None
                k = c
                continue
            var = toks[k].text
            out[var] = None
            k += 1
            if k < end and toks[k].text == "<:":
                s = k + 1
                k = s
                depth = 0
                while k < end:
                    x = toks[k]
                    if x.text in ("(", "[", "{"):
                        depth += 1
                    elif x.text in (")", "]", "}"):
                        depth -= 1
                    elif depth == 0 and (x.text in ("where", "::", "=") or x.kind == "nl"):
                        break
                    k += 1
                out[var] = J._text(toks, s, k).strip()
            continue
        k += 1
    return out


def chain(src, t):
    """(t and its supertypes, complete): complete when every link is known (entry, 4)."""
    out, seen, cur = [t], {t}, t
    while True:
        if cur in SUPERS:
            out += [x for x in SUPERS[cur] if x not in seen]
            return out, True
        if cur in src.structs:
            nxt = src.structs[cur].supertype
        elif cur in src.abstract:
            nxt = src.abstract[cur]
        else:
            return out, False
        if nxt is None:
            out.append("Any")
            return out, True
        if nxt in seen:
            return out, False
        out.append(nxt)
        seen.add(nxt)
        cur = nxt


def bare_rel(src, t, bare):
    if t is None:
        return "maybe", f"argument type unknown, parameter {bare}"
    if bare == "Any":
        return "yes", "Any"
    if t == "Float64" and bare in FLOAT_SPECIFIC:
        return "maybe", f"{bare}: the key does not fix the float type"
    ct, okt = chain(src, t)
    if bare in ct:
        return "yes", f"{t} <: {bare}"
    cp, okp = chain(src, bare)
    if t in cp:
        return "maybe", f"{bare} is below {t}"
    if okt and okp:
        return "no", f"{t} and {bare} are disjoint"
    return "maybe", f"{t} vs {bare}: a supertype chain is not known"


def type_rel(src, t, ttext, bounds, occ):
    """yes / no / maybe for an argument of reader type `t` against a parameter type text."""
    if ttext is None:
        return "yes", "untyped"
    s = ttext.strip()
    if "$" in s:
        return "maybe", "interpolated type"
    if bounds is not None and s in bounds:
        if occ.get(s, 0) > 1:
            return "maybe", f"type variable {s} occurs {occ[s]} times"
        if bounds[s] is None:
            return "yes", f"unbounded type variable {s}"
        return type_rel(src, t, bounds[s], bounds, occ)
    m = IDENT.match(s)
    if not m:
        return "maybe", f"type form {s!r} not read"
    bare = m.group(1).split(".")[-1]
    if bare in MAYBE_BARE:
        return "maybe", f"{bare} type"
    rel, why = bare_rel(src, t, bare)
    if m.group(2) is None or rel == "no":
        return rel, why
    inner = [x.strip() for x in _split_top(m.group(3))]
    free = bounds is not None and all(x in bounds and bounds[x] is None and occ.get(x, 0) == 1 for x in inner)
    if free:
        return rel, why + " (free type parameters)"
    return "maybe", f"{s}: matches only for some type parameters"


def _split_top(text):
    out, cur, d = [], "", 0
    for ch in text:
        if ch in "({[":
            d += 1
        elif ch in ")}]":
            d -= 1
        if ch == "," and d == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    return out


def macro_made(fd) -> str | None:
    bad = [m for m, _, _ in fd.macros if m not in WHITELIST]
    if bad:
        return "macro " + ", ".join("@" + m for m in bad)
    if any("$" in (p.type_text or "") for p in fd.params + fd.kwparams):
        return "interpolated signature"
    return None


def applicable(src, fd, types):
    """(status, why) of method fd for a call with positional argument types `types` (entry, 4)."""
    n = len(types)
    pos = list(fd.params)
    va = pos[-1] if pos and pos[-1].vararg else None
    fixed = pos[:-1] if va else pos
    required = sum(1 for p in fixed if p.default is None)
    if n < required or (va is None and n > len(fixed)):
        return "no", f"arity {n} not in {required}..{'*' if va else len(fixed)}"
    bounds = where_bounds(fd)
    if bounds is None:
        bounds = {w: None for w in fd.where} if fd.where else {}
        sig_unknown = bool(fd.where)
    else:
        sig_unknown = False
    occ = {}
    for p in pos:
        for v in bounds:
            occ[v] = occ.get(v, 0) + len(re.findall(r"(?<![\w.])" + re.escape(v) + r"(?![\w])", p.type_text or ""))
    rels = []
    for i, t in enumerate(types):
        p = fixed[i] if i < len(fixed) else va
        ttext = p.type_text
        if p is va and ttext and ttext.strip().startswith("Vararg"):
            rels.append(("maybe", "Vararg type"))
            continue
        rels.append(type_rel(src, t, ttext, bounds, occ))
    if any(r == "no" for r, _ in rels):
        why = next(w for r, w in rels if r == "no")
        mm = macro_made(fd)
        if mm:
            return "maybe", f"{mm} (its parsed signature says no: {why})"
        return "no", why
    mm = macro_made(fd)
    if mm:
        return "maybe", mm
    if sig_unknown:
        return "maybe", "where clause not found"
    if any(r == "maybe" for r, _ in rels):
        return "maybe", "; ".join(w for r, w in rels if r == "maybe")
    return "yes", "; ".join(w for _, w in rels)


def plain(fd, n):
    return (not fd.kwparams and len(fd.params) == n
            and not any(p.default is not None or p.vararg for p in fd.params))


def _sig(fd):
    return f"{fd.name}({', '.join((p.name or '') + ('::' + p.type_text if p.type_text else '') for p in fd.params)})" \
           f" at {fd.loc}"


def _phase():
    f = sys._getframe(2)
    return "scan" if isinstance(f.f_locals.get("self"), R.Scanner) else "evaluation"


def single_method(ctx, src, name, info, types, frozen, phase):
    """A function with one method (entry 20261211T223154Z, part 2): the frozen answer when the frozen resolve read the
    only indexed method and A6's rule judges it yes (recorded in ctx.single_yes, not as a decision); a refusal with the
    cause 'no applicable method shown' when the rule judges it no or maybe. Anything else (no frozen pick, no indexed
    method, a pick that is not that method): the frozen answer, A6 does not act."""
    fd = info["indexed"][0] if len(info["indexed"]) == 1 else None
    if frozen[0] is None or info["count"] != 1 or fd is None or frozen[0] is not fd:
        return frozen
    s, why = applicable(src, fd, types)
    if s == "yes":
        ctx.single_yes.append({"f": name, "phase": phase, "types": types, "method": fd.loc, "why": why})
        return frozen
    ctx.decisions.append({"f": name, "phase": phase, "types": types,
                          "frozen": {"method": fd.loc, "count": frozen[1]},
                          "methods": [{"method": _sig(fd), "loc": fd.loc, "status": s, "why": why}],
                          "outcome": "refused", "kind": "single", "count": 0,
                          "detail": f"A6: no applicable method shown: the only method {_sig(fd)} is {s}: {why}"})
    return None, 0


def resolve(src, name, arg_types, constructors=False):
    """ec_reader.resolve while A6 runs: the frozen resolve outside A6's scope, A6's unique applicable method in it."""
    ctx = _CTX
    frozen = FROZEN_RESOLVE(src, name, arg_types, constructors)
    if ctx is None or constructors or name in R.BUILTINS or name in PM.PM_NAMES or name in R.REGISTERED_HELPERS:
        return frozen
    info = ctx.info(src, name)
    if info["count"] < 2:
        return single_method(ctx, src, name, info, list(arg_types), frozen, _phase())
    types = list(arg_types)
    fz = {"method": frozen[0].loc if frozen[0] is not None else None, "count": frozen[1]}
    if R.type_specialised(src, name, len(types)):
        ctx.deferred.append({"f": name, "types": types, "why": "R2 fires (type-specialised dispatch)", "frozen": fz})
        return frozen
    d = {"f": name, "phase": _phase(), "types": types, "frozen": fz, "methods": []}
    if info["fails"]:
        d.update(outcome="refused", kind="not determined",
                 detail="A6: methods not determined: " + "; ".join(f"({c}) {w}" for c, w in info["fails"]),
                 count=max(1, info["count"]))
        ctx.decisions.append(d)
        return None, d["count"]
    st = []
    for fd in info["indexed"]:
        s, why = applicable(src, fd, types)
        st.append((fd, s))
        d["methods"].append({"method": _sig(fd), "loc": fd.loc, "status": s, "why": why})
    yes = [fd for fd, s in st if s == "yes"]
    maybe = [fd for fd, s in st if s == "maybe"]
    if len(yes) == 1 and not maybe:
        fd = yes[0]
        if plain(fd, len(types)):
            d.update(outcome="picked", method=fd.loc, def_line=fd.def_line, file=fd.file)
            ctx.decisions.append(d)
            return fd, 1
        d.update(outcome="refused", kind="not read",
                 detail="A6: method not read: the one applicable method has keyword, default or vararg parameters: "
                        + _sig(fd), count=1)
        ctx.decisions.append(d)
        return None, 1
    k = len(yes) + len(maybe)
    if k:
        d.update(outcome="refused", kind="ambiguous",
                 detail=f"ambiguous dispatch: {k} method{'s' if k > 1 else ''} may apply: "
                        + "; ".join(_sig(fd) for fd in yes + maybe), count=k)
        ctx.decisions.append(d)
        return None, k
    d.update(outcome="refused", kind="none", detail="A6: no method applies", count=0)
    ctx.decisions.append(d)
    return None, 0


# ------------------------------------------------------------------------------------------------ the key

def state(ctx: Ctx) -> str:
    if not ctx.decisions:
        return "inactive"
    return "refused" if any(d["outcome"] == "refused" for d in ctx.decisions) else "picked"


def _rewritten_reason(reason, decisions):
    """The text of a reason A6 caused (entry, 5): 'external call: f (dispatch: n methods match)' or 'external call: f'
    for a call A6 refused; None otherwise."""
    if not reason:
        return None
    for d in decisions:
        if d["outcome"] != "refused":
            continue
        head = f"external call: {d['f']}"
        if reason == head or re.fullmatch(re.escape(head) + r" \(dispatch: \d+ methods match\)", reason):
            return f"{head} ({d['detail']})"
    return None


def check_key(files: dict, path: str, system: str, claim: str = "reals", ext: dict | None = None,
              out_dir=None, **kw) -> dict:
    """v4 with A6: evalpoly_sum.check_key with A6's resolve in place of the frozen one, then A6's tag and reason
    text."""
    global _CTX
    ext = ext or {}
    ctx = Ctx(ext)
    prev, prev_fn = _CTX, R.resolve
    _CTX, R.resolve = ctx, resolve
    try:
        r = A3.check_key(files, path, system, claim=claim, ext=ext, out_dir=out_dir, **kw)
    finally:
        _CTX, R.resolve = prev, prev_fn
    rec = {"state": state(ctx), "decisions": ctx.decisions, "deferred": ctx.deferred}
    picked = any(d["outcome"] == "picked" for d in ctx.decisions)
    cert = dict(r["certificate"])
    rec["incoming_sha256"] = r["sha256"]
    out = dict(r)
    if r["verdict"] in ("VERIFIED", "REFUTED") and picked:
        cert["tags"] = sorted(set(cert["tags"]) | {TAG})
        rec["tagged"] = True
    elif r["verdict"] == "UNKNOWN" and cert.get("reason_code") == "external call":
        new = _rewritten_reason(r["reason"], ctx.decisions)
        if new:
            rec["reason_from"] = r["reason"]
            cert["reason"] = out["reason"] = new
    cert["a6"] = rec
    out["tags"] = cert["tags"]
    out["certificate"] = cert
    out["sha256"] = C.sha256(cert)
    out["a6"] = {"state": rec["state"], "tagged": rec.get("tagged", False),
                 "picked": sorted({d["method"] for d in ctx.decisions if d["outcome"] == "picked"}),
                 "refused": sorted({d["f"] for d in ctx.decisions if d["outcome"] == "refused"}),
                 "single_yes": ctx.single_yes}
    return out
