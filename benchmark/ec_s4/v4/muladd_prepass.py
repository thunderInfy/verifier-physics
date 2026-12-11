"""EC s4 reader v4, allowance A1 [macro:muladd]: the @muladd pre-pass (entry
benchmark/prereg/20261211T054301Z-ec-s4-v4-step1-entry-a1.md, under the O1 decision of entry 20261211T030746Z).

A pre-pass, not a reader rule: it never edits the v4 reader (benchmark/ec_s4/v4/reader, whose modules it imports
read-only for the tokeniser) and runs before it.

  prepass(src, ext)   -> {"state": "inactive" | "refused" | "rewritten", ...}
  check_key(files, path, system, ..., claim="reals", ext=None, out_dir=None)   -> the reader's result shape

* inactive: no src/ file holds a macro token `@muladd`. The reader reads the source as written; its result is
  returned unchanged (so nothing without @muladd can change).
* refused: one of the conditions (entry, 3) fails: (i) a same-source `macro muladd`, method of `muladd` /
  `Base.muladd`, or binding `muladd = ...` (src/ and ext/); (ii) no `using MuladdMacro` / `using|import
  MuladdMacro: @muladd`; (iii) a macro other than @muladd and the reader's annotations (ec_reader.ANNOT_MACROS)
  inside a @muladd scope; or syntax outside A1 (a qualified `X.@muladd`, an explicit muladd call in a scope without
  exactly three positional arguments, `@muladd` before module/struct/macro/quote or before nothing). The reader then
  reads the source as written: verdict and reason are its own; the refusal is recorded in certificate["a1"].
* rewritten: every `@muladd` token blanked; `begin` and its `end` blanked when `@muladd begin` starts a statement;
  inside a scope each `muladd(a, b, c)` -> `((a) * (b) + (c))` (the name blanked, `(` -> `((`, the first and
  second top-level commas -> `) * (` and `) + (`, the closing paren -> `))`). Every newline is kept, so line
  numbers do not move. The reader reads the rewritten src/; a verdict whose reading read a function overlapping a
  scope gets [macro:muladd]; with claim "float" such a verdict is UNKNOWN, reason code G0 (entry, 8).

The tripwire (tripwire_v4) is not run here; harnesses run it on the source as written and combine as before.
"""
from __future__ import annotations

import difflib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
READER = HERE / "reader"
if str(READER) not in sys.path:
    sys.path.insert(0, str(READER))
import ec_check as C  # noqa: E402
import ec_jl as J  # noqa: E402
import ec_reader as R  # noqa: E402

assert Path(J.__file__).resolve().parent == READER, J.__file__

TAG = "macro:muladd"
ALLOWED_NESTED = set(R.ANNOT_MACROS) | {"muladd"}
NOT_A1 = {"module", "baremodule", "struct", "mutable", "macro", "quote", "abstract", "primitive"}
G0_REASON = "G0: the key's claim is about floating-point behaviour; A1 [macro:muladd] does not hold there"


class AlignError(Exception):
    pass


def offsets(src: str, toks: list) -> list:
    """The character offset of every token (the tokeniser keeps only lines). Between tokens there are only blanks,
    comments and newlines the tokeniser dropped (inside brackets)."""
    pos, n, out = 0, len(src), []
    for t in toks:
        if t.kind == "eof":
            out.append(n)
            continue
        if t.kind == "hcat":
            out.append(pos)
            continue
        while pos < n:
            c = src[pos]
            if c in " \t\r":
                pos += 1
            elif src.startswith("#=", pos):
                d, pos = 1, pos + 2
                while pos < n and d:
                    if src.startswith("#=", pos):
                        d, pos = d + 1, pos + 2
                    elif src.startswith("=#", pos):
                        d, pos = d - 1, pos + 2
                    else:
                        pos += 1
            elif c == "#":
                while pos < n and src[pos] != "\n":
                    pos += 1
            elif c == "\n" and t.kind not in ("nl", "rowsep"):
                pos += 1
            else:
                break
        s = source_text(t)
        if not src.startswith(s, pos):
            raise AlignError(f"token {s!r} (line {t.line}) not at offset {pos}")
        out.append(pos)
        pos += len(s)
    return out


def source_text(t) -> str:
    """The token as written: a macro token keeps its name only, without the `@`."""
    return "@" + t.text if t.kind == "macro" else t.text


def _is_op(t, *texts):
    return t.kind == "op" and t.text in texts


def _close_paren(toks, k):
    """Index of the `)` matching the `(` at toks[k]."""
    d = 0
    for j in range(k, len(toks)):
        t = toks[j]
        if _is_op(t, "(", "[", "{"):
            d += 1
        elif _is_op(t, ")", "]", "}"):
            d -= 1
            if d == 0:
                return j
    raise J.JuliaParseError("unbalanced (", toks[k].line)


def _stmt_start(toks, i):
    return i == 0 or toks[i - 1].kind == "nl" or _is_op(toks[i - 1], ";")


def continued(toks, e):
    """Round-3 entry 20261211T083105Z, rule (b). J.stmt_end continues past a newline only when the token right before
    it is a continuing operator, so a blank line or a comment-only line after `a * b +` ends the statement there
    (two newline tokens in a row). Julia, and the reader's own expression parser (skip_newlines_only after a binary
    operator), continue it. Extend the end past such newlines; this only ever widens a scope."""
    while toks[e].kind == "nl":
        p = e - 1
        while toks[p].kind == "nl":
            p -= 1
        if not (_is_op(toks[p], *J.CONT_OPS) and toks[p].text != "'"):
            return e
        j = e
        while toks[j].kind == "nl":
            j += 1
        if toks[j].kind == "eof":
            return e
        e = J.stmt_end(toks, j)
    return e


def annotated_function_cut(toks, k, e):
    """Round-3 entry 20261211T083105Z, rule (a): `@muladd <annotation>... function ... end` (only macro tokens
    between @muladd and `function`) does not take the `function` branch; its scope [k, e) is the statement-end parse.
    That is the whole definition: J.stmt_end pushes a block for every opener (the same _is_opener as J.match_end),
    pops at every `end` outside [ ], and ends the statement only at a newline / `;` with the stack empty. `function`
    pushes, so nothing inside the body ends it; the stack is empty again exactly at the `end` J.match_end pairs with
    `function`; so e >= that index (the rest of the `end` line may follow). A guard for that invariant: a reason to
    refuse if the scope ever stops short of the matching `end`, else None."""
    f = k
    while toks[f].kind == "macro":
        f += 1
    if f == k or toks[f].kind != "kw" or toks[f].text != "function":
        return None
    if e < J.match_end(toks, f):
        return "the statement-end scope of an annotation-prefixed function stops before its matching `end`"
    return None


# ------------------------------------------------------------------------------------------------ conditions

def shadowing(path: str, text: str) -> list:
    """(i): same-source definitions or bindings of the name muladd."""
    out = []
    try:
        toks = J.tokenize(text)
    except J.JuliaParseError as e:
        return [{"cond": "i", "where": path, "why": f"file does not tokenize ({e}); shadowing not checked"}]
    for j, t in enumerate(toks):
        nxt = toks[j + 1] if j + 1 < len(toks) else None
        if t.kind == "kw" and t.text == "macro" and nxt is not None and nxt.text == "muladd":
            out.append({"cond": "i", "where": f"{path}:{t.line}", "why": "a same-source macro named muladd"})
        if t.kind == "id" and t.text == "muladd" and nxt is not None and _is_op(nxt, "=") \
                and not (j > 0 and _is_op(toks[j - 1], ".")):
            out.append({"cond": "i", "where": f"{path}:{t.line}", "why": "a binding muladd = ..."})
    funcs, _ = J.definition_names(text)
    for name in funcs:
        if name.split(".")[-1] == "muladd":
            out.append({"cond": "i", "where": path, "why": f"a same-source method of {name}"})
    return out


def imported(path: str, text: str) -> bool:
    """(ii): `using MuladdMacro` (alone or in a list) or `using|import MuladdMacro: ..., @muladd, ...`."""
    try:
        toks = J.tokenize(text)
    except J.JuliaParseError:
        return False
    for j, t in enumerate(toks):
        if t.kind != "kw" or t.text not in ("using", "import") or not _stmt_start(toks, j):
            continue
        e = J.stmt_end(toks, j)
        st = toks[j + 1:e]
        colon = next((k for k, x in enumerate(st) if _is_op(x, ":")), None)
        if colon is not None:
            mod = st[:colon]
            names = st[colon + 1:]
            if [(x.kind, x.text) for x in mod] == [("id", "MuladdMacro")] and any(
                    x.kind == "macro" and x.text == "muladd" for x in names):
                return True
        elif t.text == "using":
            items = [x for x in st if not _is_op(x, ",")]
            if any(x.kind == "id" and x.text == "MuladdMacro" and (k == 0 or _is_op(st[k - 1], ","))
                   and (k + 1 == len(st) or _is_op(st[k + 1], ","))
                   for k, x in enumerate(st)) and all(x.kind == "id" for x in items):
                return True
    return False


def import_tokens(toks) -> set:
    """Indices of the tokens of `using` / `import` statements: `@muladd` there names the macro, it applies nothing."""
    out = set()
    for j, t in enumerate(toks):
        if t.kind == "kw" and t.text in ("using", "import") and _stmt_start(toks, j):
            out.update(range(j, J.stmt_end(toks, j)))
    return out


def applications(toks) -> list:
    """Indices of the `@muladd` tokens that apply the macro (not those in a using / import list)."""
    names = import_tokens(toks)
    return [i for i, t in enumerate(toks) if t.kind == "macro" and t.text == "muladd" and i not in names]


# ------------------------------------------------------------------------------------------------ one file

def scan_file(path: str, text: str):
    """(scopes, calls, edits, refusals) for one src/ file. edits: {offset: (old length, new text)}."""
    toks = J.tokenize(text)
    off = offsets(text, toks)
    scopes, calls, edits, refused = [], [], {}, []
    covered = []                                  # token ranges [a, b) inside some scope

    def blank(j):
        n = len(source_text(toks[j]))
        edits[off[j]] = (n, " " * n)

    names = import_tokens(toks)
    for i, t in enumerate(toks):
        if t.kind != "macro" or t.text != "muladd" or i in names:
            continue
        where = f"{path}:{t.line}"
        if i > 0 and _is_op(toks[i - 1], "."):
            refused.append({"cond": "syntax", "where": where, "why": "a qualified @muladd (X.@muladd)"})
            continue
        k = i + 1
        nxt = toks[k]
        if nxt.kind in ("nl", "eof") or _is_op(nxt, ";", ")", "]", "}", ","):
            refused.append({"cond": "syntax", "where": where, "why": "@muladd applied to nothing"})
            continue
        if nxt.kind == "kw" and nxt.text in NOT_A1:
            refused.append({"cond": "syntax", "where": where, "why": f"@muladd before `{nxt.text}`"})
            continue
        blank(i)
        if nxt.kind == "kw" and nxt.text == "begin":
            e = J.match_end(toks, k)
            if _stmt_start(toks, i):
                blank(k)
                blank(e - 1)
                rest = [x for x in toks[:i] + toks[e:] if x.kind not in ("nl", "eof")]
                form = "file" if not rest else "block"
            else:
                form = "expression begin"
        elif nxt.kind == "kw" and nxt.text == "function":
            e, form = J.match_end(toks, k), "function"
        elif _is_op(nxt, "(") and not nxt.ws:
            e, form = _close_paren(toks, k) + 1, "parenthesised"
        else:
            e = J.stmt_end(toks, k)
            form = "function" if any(x.kind == "kw" and x.text == "function" for x in toks[k:e]) else "expression"
            e = continued(toks, e)
            bad = annotated_function_cut(toks, k, e)
            if bad:
                refused.append({"cond": "syntax", "where": where, "why": bad})
                continue
        last = toks[e - 1]
        scopes.append({"file": path, "line": t.line, "last_line": last.line, "form": form})
        covered.append((k, e))

    inside = set()
    for a, b in covered:
        inside.update(range(a, b))
    for j in sorted(inside):
        t = toks[j]
        if t.kind == "macro" and t.text not in ALLOWED_NESTED:
            refused.append({"cond": "iii", "where": f"{path}:{t.line}", "why": f"@{t.text} inside a @muladd scope"})
        if t.kind == "id" and t.text == "muladd" and j + 1 < len(toks) and _is_op(toks[j + 1], "(") \
                and not toks[j + 1].ws and not (j > 0 and _is_op(toks[j - 1], ".")) \
                and not (j > 0 and toks[j - 1].kind == "kw" and toks[j - 1].text == "function"):
            c = _close_paren(toks, j + 1)
            commas, bad, d = [], None, 0
            for m in range(j + 2, c):
                x = toks[m]
                if _is_op(x, "(", "[", "{"):
                    d += 1
                elif _is_op(x, ")", "]", "}"):
                    d -= 1
                elif d == 0 and _is_op(x, ","):
                    commas.append(m)
                elif d == 0 and _is_op(x, ";", "..."):
                    bad = f"`{x.text}` in the arguments"
            args = len(commas) + 1 if c > j + 2 else 0
            if bad is None and (args != 3 or commas[-1] == c - 1):
                bad = f"{args} arguments"
            if bad is not None:
                refused.append({"cond": "syntax", "where": f"{path}:{t.line}",
                                "why": f"explicit muladd call with {bad} (A1 reads muladd(a, b, c))"})
                continue
            edits[off[j]] = (len("muladd"), " " * len("muladd"))
            edits[off[j + 1]] = (1, "((")
            edits[off[commas[0]]] = (1, ") * (")
            edits[off[commas[1]]] = (1, ") + (")
            edits[off[c]] = (1, "))")
            calls.append({"file": path, "line": t.line, "last_line": toks[c].line})
    return scopes, calls, edits, refused


def apply(text: str, edits: dict) -> str:
    out, pos = [], 0
    for o in sorted(edits):
        n, new = edits[o]
        assert o >= pos, "overlapping edits"
        out.append(text[pos:o])
        out.append(new)
        pos = o + n
    out.append(text[pos:])
    return "".join(out)


# ------------------------------------------------------------------------------------------------ the pre-pass

def prepass(src: dict, ext: dict | None = None) -> dict:
    ext = ext or {}
    active = []
    for p, text in sorted(src.items()):
        try:
            if applications(J.tokenize(text)):
                active.append(p)
        except J.JuliaParseError:
            continue
    if not active:
        return {"state": "inactive"}
    refused = []
    for p, text in sorted((dict(src) | dict(ext)).items()):
        refused += shadowing(p, text)
    if not any(imported(p, text) for p, text in src.items()):
        refused.append({"cond": "ii", "where": None,
                        "why": "no `using MuladdMacro` or `using|import MuladdMacro: @muladd` in src/"})
    scopes, calls, files, changed = [], [], dict(src), []
    for p in active:
        try:
            s, c, e, r = scan_file(p, src[p])
        except (J.JuliaParseError, AlignError) as ex:
            refused.append({"cond": "syntax", "where": p, "why": f"not read by the pre-pass ({ex})"})
            continue
        scopes += s
        calls += c
        refused += r
        if e:
            new = apply(src[p], e)
            assert new.count("\n") == src[p].count("\n")
            files[p] = new
            changed.append(p)
    if refused:
        return {"state": "refused", "refused": refused, "scopes": scopes, "calls": calls}
    return {"state": "rewritten", "files": files, "changed": changed, "scopes": scopes, "calls": calls}


def record(pp: dict) -> dict:
    return {k: v for k, v in pp.items() if k != "files"}


def write_output(pp: dict, src: dict, out_dir: Path):
    """The rewritten files, their unified diff against the source and the JSON record, next to the run output."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "A1.json").write_text(json.dumps(record(pp), indent=1) + "\n")
    if pp["state"] != "rewritten":
        return
    diff = []
    for p in pp["changed"]:
        q = out_dir / "rewritten" / p
        q.parent.mkdir(parents=True, exist_ok=True)
        q.write_text(pp["files"][p])
        diff += difflib.unified_diff(src[p].splitlines(keepends=True), pp["files"][p].splitlines(keepends=True),
                                     fromfile=f"a/{p}", tofile=f"b/{p}")
    (out_dir / "A1.diff").write_text("".join(diff))


# ------------------------------------------------------------------------------------------------ touched functions

def _ranges(files: dict) -> dict:
    """loc -> (file, first line, last line) of every indexed function in the given files."""
    out = {}
    for p, text in files.items():
        try:
            fx = J.index_file(p, text)
        except J.JuliaParseError:
            continue
        for fd in fx.functions:
            b = fd.body_range[1]
            last = fd.toks[min(b, len(fd.toks) - 1)].line
            out.setdefault(fd.loc, (fd.file, fd.line, max(last, fd.line)))
    return out


def read_locs(cert: dict) -> list | None:
    st = cert.get("static")
    if st is None:
        return None
    locs = [x["loc"] for x in st.get("reachable") or []]
    for h in st.get("helpers") or []:
        locs += [s["loc"] for s in (h.get("source") or [])]
    locs += list((st.get("constructors") or {}).values())
    m = (cert.get("key") or {}).get("method") or {}
    if m.get("loc"):
        locs.append(m["loc"])
    return sorted(set(locs))


def touched(pp: dict, cert: dict) -> bool:
    spans = pp["scopes"] + pp["calls"]
    if not spans:
        return False
    locs = read_locs(cert)
    if locs is None:
        return True                       # nothing recorded about what was read: tag (over-tagging is safe)
    rng = _ranges(pp["files"])
    for loc in locs:
        if loc in rng:
            f, a, b = rng[loc]
        else:
            f, line = loc.rsplit(":", 1)
            a = b = int(line)
        if any(s["file"] == f and s["line"] <= b and a <= s["last_line"] for s in spans):
            return True
    return False


# ------------------------------------------------------------------------------------------------ the key

def check_key(files: dict, path: str, system: str, claim: str = "reals", ext: dict | None = None,
              out_dir=None, **kw) -> dict:
    """The v4 reading of one key behind the A1 pre-pass. `files` are the src/ files the reader reads (as for
    ec_check.check_key); `ext` the package's ext/ files (only the shadowing check looks at them)."""
    if claim not in ("reals", "float"):
        raise ValueError(f"claim must be 'reals' or 'float', not {claim!r}")
    pp = prepass(files, ext)
    if out_dir is not None and pp["state"] != "inactive":
        write_output(pp, files, out_dir)
    if pp["state"] == "inactive":
        r = C.check_key(files, path, system, **kw)
        return r | {"a1": {"state": "inactive"}}
    if pp["state"] == "refused":
        r = C.check_key(files, path, system, **kw)
        return _with(r, record(pp))
    r = C.check_key(pp["files"], path, system, **kw)
    rec = record(pp)
    rec["touched"] = touched(pp, r["certificate"])
    tags = sorted(set(r["tags"]) | ({TAG} if rec["touched"] else set()))
    if claim == "float" and rec["touched"]:
        rec["g0"] = True
        return _with(r, rec, tags=tags, verdict="UNKNOWN", reason=G0_REASON, code="G0")
    return _with(r, rec, tags=tags)


def _with(r, rec, tags=None, verdict=None, reason=None, code=None):
    """The reader's result with the A1 record in a copy of its certificate (the reader's own hash kept in the record,
    the result's hash recomputed)."""
    cert = dict(r["certificate"])
    rec = dict(rec, reader_sha256=r["sha256"])
    cert["a1"] = rec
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
    out["a1"] = {"state": rec["state"], "touched": rec.get("touched", False)}
    return out
