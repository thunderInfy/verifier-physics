"""EC s4 reader v4, allowance A2 [ctor:SVector] (entry benchmark/prereg/20261211T073958Z-ec-s4-v4-step1-entry-a2.md,
tag rule of 20261211T074234Z-ec-s4-v4-a2-clarify-tag.md).

The v4 reader already reads SVector (READER_RULES C2: a vector of its arguments; F3: n and T skipped) with no import
check. A2 does not change that reading: it runs after the A1 pre-pass and the v4 reader (muladd_prepass.check_key,
unchanged; the reader tree benchmark/ec_s4/v4/reader is not edited) and

* inactive: no function the reading read applies SVector -> the result unchanged, except for the reader-wide index
  rule IX (entry 20261212T012511Z, index_allowlist.py): a failure turns a VERIFIED / REFUTED into UNKNOWN "unparsed",
  recorded in certificate["ix"];
* refused: some condition (i)-(viii) of the entries fails ((viii): the rule IX, which replaced amendment
  20261211T212426Z's rebound-index denylist) -> a VERIFIED / REFUTED becomes UNKNOWN with the code of the
  first failure ("external call" or "unparsed"); an UNKNOWN keeps the reader's verdict and reason;
* admitted: every condition holds -> [ctor:SVector] (and [ctor:SVector:fragment] under the fragment rule) on a
  VERIFIED / REFUTED verdict; with claim "float" and an element type T in {Float32, Float16, BigFloat}, UNKNOWN "G0".

So A2 can add tags or turn a decided verdict into UNKNOWN; it never decides anything. Its record is certificate["a2"].

Amendment A7 (entry 20261212T035122Z, a7_allowlist.py) runs around all of it: the evaluator's method calls and helper
calls are recorded while the reader runs, then A7a (dispatch), A7b (annotations) and A7c (package closure) judge them;
a failure turns a VERIFIED / REFUTED into UNKNOWN, recorded in certificate["a7"].

  check_key(files, path, system, claim="reals", ext=None, out_dir=None, **kw)   -> the reader's result shape
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import muladd_prepass as P  # noqa: E402  (A1 pre-pass + the v4 reader)
import index_allowlist as IX  # noqa: E402  (the index rule IX: A2's (viii) and reader-wide)
import a7_allowlist as A7  # noqa: E402  (A7: dispatch, annotations, package closure; entry 20261212T035122Z)

C, J = P.C, P.J
assert Path(J.__file__).resolve().parent == HERE / "reader", J.__file__

TAG = "ctor:SVector"
FRAGMENT_TAG = "ctor:SVector:fragment"
NAME = "SVector"
PACKAGE = "StaticArrays"
FLOAT_T = {"Float64", "Float32", "Float16", "BigFloat"}
G0_T = {"Float32", "Float16", "BigFloat"}
G0_REASON = ("G0: the key's claim is about floating-point behaviour; A2 [ctor:SVector] with element type T converts "
             "there")
SHADOW, IMPORT, QUALIFIED, CURLY, ARGS, INDEX, VALUE = "i", "ii", "iii", "iv", "v", "vi", "vii"
REBOUND = "viii"      # amendment 20261211T212426Z: a rebound index name
CODE = {SHADOW: "external call", IMPORT: "external call", QUALIFIED: "external call", CURLY: "unparsed",
        ARGS: "unparsed", INDEX: "unparsed", VALUE: "unparsed", REBOUND: "unparsed"}
ORDER = [SHADOW, IMPORT, QUALIFIED, CURLY, ARGS, INDEX, VALUE, REBOUND]
INT_LITERAL = re.compile(r"^[0-9]+$")


def _fail(cond, why, where=None):
    return {"cond": cond, "code": CODE[cond], "why": why, "where": where}


def _op(t, *texts):
    return t.kind == "op" and t.text in texts


# ------------------------------------------------------------------------------------------------ source-wide

def _statements(toks, i):
    """Tokens of the statement starting after toks[i] (a `using` / `import`), to a newline, `;` or eof."""
    out = []
    for t in toks[i + 1:]:
        if t.kind in ("nl", "eof") or _op(t, ";"):
            break
        out.append(t)
    return out


def _split(items, sep=","):
    parts, cur = [], []
    for t in items:
        if _op(t, sep):
            parts.append(cur)
            cur = []
        else:
            cur.append(t)
    parts.append(cur)
    return [p for p in parts if p]


def _path_alias(part):
    """`A.b.c as d` -> (['A', 'b', 'c'], 'd' or None)."""
    alias = None
    if len(part) >= 2 and part[-2].kind == "id" and part[-2].text == "as":
        alias = part[-1].text
        part = part[:-2]
    return [t.text for t in part if not _op(t, ".")], alias


def import_records(path, toks):
    """Every `using` / `import` statement: what it binds of SVector. Returns (ok, shadows): ok lists the statements
    that bring StaticArrays' SVector into scope as SVector ((ii)); shadows the ones binding SVector to something else."""
    ok, shadows = [], []
    for i, t in enumerate(toks):
        if not (t.kind == "kw" and t.text in ("using", "import")):
            continue
        st = _statements(toks, i)
        where = f"{path}:{t.line}"
        colon = next((k for k, x in enumerate(st) if _op(x, ":")), None)
        if colon is not None:
            mod = [x.text for x in st[:colon] if not _op(x, ".")]
            for part in _split(st[colon + 1:]):
                name, alias = _path_alias(part)
                bound = alias or (name[-1] if name else None)
                orig = name[-1] if name else None
                if mod == [PACKAGE] and orig == NAME and bound == NAME:
                    ok.append(where)
                elif bound == NAME:
                    shadows.append(_fail(SHADOW, f"`{t.text} {'.'.join(mod)}: ...` binds SVector to "
                                                 f"{'.'.join(mod)}.{orig}", where))
        else:
            for part in _split(st):
                name, alias = _path_alias(part)
                if t.text == "using" and name == [PACKAGE] and alias is None:
                    ok.append(where)
                elif t.text == "import" and len(name) >= 2 and (alias or name[-1]) == NAME and name[:-1] != [PACKAGE]:
                    shadows.append(_fail(SHADOW, f"`import {'.'.join(name)}` binds SVector", where))
                elif alias == NAME:
                    shadows.append(_fail(SHADOW, f"`{t.text} {'.'.join(name)} as SVector`", where))
    return ok, shadows


def shadowing(path, text, toks):
    """(i) over one src/ or ext/ file: definitions, bindings and type-call methods of SVector."""
    out = []
    for name, line, form in J.overload_definitions(text, {NAME}):
        out.append(_fail(SHADOW, f"a same-source method of SVector ({form})", f"{path}:{line}"))
    for k, t in enumerate(toks):
        if not (t.kind == "id" and t.text == NAME):
            continue
        prev = toks[k - 1] if k > 0 else None
        nxt = toks[k + 1] if k + 1 < len(toks) else None
        where = f"{path}:{t.line}"
        if prev is not None and prev.text in ("struct", "type"):
            out.append(_fail(SHADOW, "a same-source type named SVector", where))
        if nxt is not None and _op(nxt, "="):
            out.append(_fail(SHADOW, "a binding `SVector = ...`", where))
        if (k >= 4 and _op(toks[k - 1], "{") and toks[k - 2].text == "Type" and _op(toks[k - 3], "::")
                and _op(toks[k - 4], "(") and k + 2 < len(toks) and _op(toks[k + 1], "}")
                and _op(toks[k + 2], ")")):
            out.append(_fail(SHADOW, "a `(::Type{SVector})(...)` method", where))
    return out


def source_conditions(src: dict, ext: dict) -> dict:
    """(i) over src/ and ext/, (ii) over src/, and the fragment rule."""
    fails, ok, fragment, tokens = [], [], True, {}
    for p, text in sorted((dict(src) | dict(ext)).items()):
        try:
            toks = J.tokenize(text)
        except J.JuliaParseError as e:
            fails.append(_fail(SHADOW, f"the file does not tokenize ({e}); shadowing not checkable", p))
            fragment = False if p in src else fragment
            continue
        tokens[p] = toks
        fails += shadowing(p, text, toks)
        o, s = import_records(p, toks)
        fails += s
        if p in src:
            ok += o
            if any(t.kind == "kw" and t.text in ("module", "baremodule", "using", "import") for t in toks):
                fragment = False
    if not ok and not fragment:
        fails.append(_fail(IMPORT, "no `using StaticArrays` or `using|import StaticArrays: SVector` in src/"))
    return {"fails": fails, "import": ok, "fragment": fragment and not ok}


# ------------------------------------------------------------------------------------------------ applications

def ctor_form(f):
    """(qualified, curly params or None) if the callee node f is SVector, else None."""
    base, params = f, None
    if f.kind == "curly":
        base, params = f.args[0], f.args[1]
    if base.kind == "id" and base.args[0] == NAME:
        return False, params, base
    if base.kind == "field" and base.args[1] == NAME:
        return True, params, base
    return None


def _int_literal(nd):
    return nd.kind == "num" and bool(INT_LITERAL.match(nd.args[0]))


def is_app(nd):
    return nd.kind == "call" and ctor_form(nd.args[0]) is not None


def rebound_indexes(fd, body):
    """(viii), since entry 20261212T012511Z the reader-wide index allowlist IX (index_allowlist.py): every
    non-literal index name only read in the body, in the positions the rule lists. Replaces the denylist of binding
    forms of amendment 20261211T212426Z; same code ("unparsed") and place in ORDER."""
    return [dict(_fail(REBOUND, f["why"], f["where"]), cls=f["cls"]) for f in IX.failures(J, fd, body)]


def analyse(fd):
    """The SVector applications in one read function and the per-application failures (iii)-(vii)."""
    where0 = fd.loc
    try:
        body = J.parse_body(fd)
    except J.JuliaParseError as e:
        return [{"where": where0, "form": "?"}], [_fail(VALUE, f"the function does not parse ({e})", where0)]
    nodes = list(J.walk_nodes(body))
    apps, fails, seen = [], [], set()
    ctor_locals = {nd.args[0].args[0] for nd in nodes
                   if nd.kind == "assign" and nd.args[0].kind == "id" and is_app(nd.args[1])}
    for nd in nodes:
        where = f"{fd.file}:{nd.line or fd.line}"
        if nd.kind == "call":
            cf = ctor_form(nd.args[0])
            if cf is None:
                continue
            qualified, params, base = cf
            seen.update({id(nd.args[0]), id(base)})
            _, args, kws = nd.args
            n = T = None
            if qualified:
                fails.append(_fail(QUALIFIED, "a qualified X.SVector(...)", where))
            if params is not None:
                if len(params) in (1, 2) and _int_literal(params[0]):
                    n = int(params[0].args[0])
                    if n != len(args):
                        fails.append(_fail(CURLY, f"SVector{{{n}}} with {len(args)} arguments", where))
                else:
                    fails.append(_fail(CURLY, "SVector{...} with a size that is not an integer literal", where))
                if len(params) == 2:
                    T = params[1].args[0] if params[1].kind == "id" else "?"
                    if T not in FLOAT_T:
                        fails.append(_fail(CURLY, f"SVector{{n,T}} with T = {T}", where))
            if any(a.kind == "splat" for a in args) or kws:
                fails.append(_fail(ARGS, "a splat or keyword argument", where))
            apps.append({"where": where, "form": ("X.SVector" if qualified else "SVector")
                         + ("" if params is None else "{...}"), "n": n, "T": T, "nargs": len(args)})
        elif nd.kind == "typeassert":
            seen.update(id(x) for x in J.walk_nodes(nd.args[1]))
        elif nd.kind == "compare" and "isa" in nd.args[0]:
            for x in nd.args[1][1:]:
                seen.update(id(y) for y in J.walk_nodes(x))
        elif nd.kind == "index":
            obj = nd.args[0]
            if is_app(obj) or (obj.kind == "id" and obj.args[0] in ctor_locals):
                if not all(_int_literal(ix) for ix in nd.args[1]):
                    fails.append(_fail(INDEX, "an SVector indexed by a non-literal", where))
    for nd in nodes:
        if id(nd) in seen:
            continue
        if (nd.kind == "id" and nd.args[0] == NAME) or (nd.kind == "field" and nd.args[1] == NAME):
            fails.append(_fail(VALUE, "SVector named other than as a constructor call", f"{fd.file}:{nd.line}"))
    fails += rebound_indexes(fd, body)
    return apps, fails


def read_functions(files: dict, cert: dict) -> list:
    """The indexed functions the reading read (A1 entry, 7); every function when the certificate records none."""
    fds = []
    for p, text in files.items():
        try:
            fds += J.index_file(p, text).functions
        except J.JuliaParseError:
            continue
    locs = P.read_locs(cert)
    if locs is None:
        return fds
    out = []
    for fd in fds:
        b = fd.body_range[1]
        last = fd.toks[min(b, len(fd.toks) - 1)].line
        for loc in locs:
            f, line = loc.rsplit(":", 1)
            if fd.loc == loc or (f == fd.file and fd.line <= int(line) <= max(last, fd.line)):
                out.append(fd)
                break
    return out


# ------------------------------------------------------------------------------------------------ the key

def a2_record(files: dict, ext: dict, cert: dict) -> dict:
    apps, fails = [], []
    for fd in read_functions(files, cert):
        a, f = analyse(fd)
        apps += a
        fails += f
    if not apps:
        return {"state": "inactive"}
    sc = source_conditions(files, ext)
    fails = sc["fails"] + fails
    fails.sort(key=lambda x: ORDER.index(x["cond"]))
    return {"state": "refused" if fails else "admitted", "applications": apps, "import": sc["import"],
            "fragment": sc["fragment"], "failures": fails}


def check_key(files: dict, path: str, system: str, claim: str = "reals", ext: dict | None = None,
              out_dir=None, **kw) -> dict:
    """v4 with A2 and A7: the A1 pre-pass and the v4 reader (muladd_prepass.check_key), then A2 and IX on its result,
    then A7 (entry 20261212T035122Z, a7_allowlist.py) on theirs, from the evaluation records taken while it ran."""
    ext = ext or {}
    rec = A7.install()
    try:
        r = _check_key_a2(files, path, system, claim=claim, ext=ext, out_dir=out_dir, **kw)
    finally:
        A7.uninstall(rec)
    return A7.apply(r, files, ext, rec, C)


def _check_key_a2(files: dict, path: str, system: str, claim: str = "reals", ext: dict | None = None,
                  out_dir=None, **kw) -> dict:
    r = P.check_key(files, path, system, claim=claim, ext=ext, out_dir=out_dir, **kw)
    pp = P.prepass(files, ext)
    read = pp["files"] if pp["state"] == "rewritten" else files
    rec = a2_record(read, ext, r["certificate"])
    decided = r["verdict"] in ("VERIFIED", "REFUTED")
    if rec["state"] == "inactive":
        return index_rule(r | {"a2": {"state": "inactive"}}, read, decided)
    if rec["state"] == "refused":
        if decided:
            f = rec["failures"][0]
            return _with(r, rec, verdict="UNKNOWN", code=f["code"], reason=f"{f['code']}: SVector (A2: {f['why']})")
        return _with(r, rec)
    if claim == "float" and any(a["T"] in G0_T for a in rec["applications"]):
        rec["g0"] = True
        return _with(r, rec, verdict="UNKNOWN", code="G0", reason=G0_REASON)
    if decided:
        tags = {TAG} | ({FRAGMENT_TAG} if rec["fragment"] else set())
        return _with(r, rec, tags=sorted(set(r["tags"]) | tags))
    return _with(r, rec)


def index_rule(r, files: dict, decided: bool) -> dict:
    """The index rule IX reader-wide (entry 20261212T012511Z), where A2 is inactive (where A2 is active it is A2's
    (viii)): over the read functions, any failure turns a VERIFIED / REFUTED into UNKNOWN "unparsed"; an UNKNOWN keeps
    the reader's verdict and reason. The record certificate["ix"] is added only when there is a failure, so a clean
    result is returned unchanged."""
    fails = []
    for fd in read_functions(files, r["certificate"]):
        fails += IX.failures(J, fd)
    if not fails:
        return r
    cert = dict(r["certificate"])
    cert["ix"] = {"state": "refused", "failures": fails, "incoming_sha256": r["sha256"]}
    out = dict(r)
    if decided:
        f = fails[0]
        reason = f"unparsed: index (IX: {f['why']})"
        cert["reason"], cert["reason_code"] = reason, "unparsed"
        out["verdict"], out["reason"], out["recheck"] = "UNKNOWN", reason, None
    out["certificate"] = cert
    out["sha256"] = C.sha256(cert)
    return out


def _with(r, rec, tags=None, verdict=None, reason=None, code=None):
    """The result with the A2 record in a copy of its certificate (the incoming hash kept in the record, the result's
    hash recomputed)."""
    cert = dict(r["certificate"])
    rec = dict(rec, incoming_sha256=r["sha256"])
    cert["a2"] = rec
    if tags is not None:
        cert["tags"] = tags
    out = dict(r)
    if verdict is not None:
        cert["reason"], cert["reason_code"] = reason, code
        out["verdict"], out["reason"] = verdict, reason
        out["recheck"] = None
    out["tags"] = cert["tags"]
    out["certificate"] = cert
    out["sha256"] = C.sha256(cert)
    out["a2"] = {"state": rec["state"], "g0": rec.get("g0", False)}
    return out
