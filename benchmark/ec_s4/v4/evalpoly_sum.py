"""EC s4 reader v4, allowance A3 [base:evalpoly] [base:sum-static] (entry
benchmark/prereg/20261211T092454Z-ec-s4-v4-step1-entry-a3.md).

The v4 reader refuses every `evalpoly(...)` and `sum(...)` call ('external call'). A3 is a source rewrite that runs
FIRST, before the A1 pre-pass, the v4 reader and A2 (svector_ctor.check_key, unchanged; the reader tree
benchmark/ec_s4/v4/reader is not edited):

* inactive: no src/ file holds an application (an identifier `evalpoly` / `sum` immediately followed by `(`) -> the
  result of svector_ctor.check_key unchanged;
* refused: a source-wide condition fails ((i) a same-source method of the name, (ii) the name used other than as a
  callee or a field name, over src/ and ext/) -> nothing is rewritten, the source is read as written;
* rewritten: each in-scope application (entry, 3) is replaced, innermost first, by the arithmetic it denotes
  (entry, 4); the others stay as written and the reader refuses them with its frozen reason if it reaches them. Every
  newline is kept, so line numbers do not move.

Then: [base:evalpoly] / [base:sum-static] on a VERIFIED / REFUTED verdict whose reading read a function overlapping a
rewritten span of that kind; with claim "float" such a verdict becomes UNKNOWN, code G0. A3 writes no other reason.
Its record is certificate["a3"].

  rewrite(src, ext)                                                         -> {"state": ..., "files": ..., ...}
  check_key(files, path, system, claim="reals", ext=None, out_dir=None, **kw)   -> the reader's result shape
"""
from __future__ import annotations

import difflib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import svector_ctor as A2  # noqa: E402  (A1 pre-pass + v4 reader + A2)

P, C, J = A2.P, A2.C, A2.J
assert Path(J.__file__).resolve().parent == HERE / "reader", J.__file__

NAMES = ("evalpoly", "sum")
TAG = {"evalpoly": "base:evalpoly", "sum": "base:sum-static"}
CAP = 64
TOKEN_KINDS = {"id", "kw", "op", "num", "nl"}
BODY_KW = {"for", "let", "do", "function", "if", "while", "begin", "end", "try", "return", "local", "global", "const"}
INT = re.compile(r"^[0-9]+$")
G0_REASON = ("G0: the key's claim is about floating-point behaviour; A3 [base:evalpoly] / [base:sum-static] does not "
             "hold there")
MAX_PASSES = 100


def _op(t, *texts):
    return t is not None and t.kind == "op" and t.text in texts


def _at(toks, k):
    return toks[k] if 0 <= k < len(toks) else None


# ------------------------------------------------------------------------------------------------ source-wide

def source_conditions(src: dict, ext: dict) -> list:
    """(i) and (ii) over every src/ and ext/ file."""
    fails = []
    for p, text in sorted((dict(src) | dict(ext)).items()):
        try:
            toks = J.tokenize(text)
        except J.JuliaParseError as e:
            fails.append({"cond": "i", "where": p, "why": f"the file does not tokenize ({e}); not checkable"})
            continue
        for name, line, form in J.overload_definitions(text, set(NAMES)):
            fails.append({"cond": "i", "where": f"{p}:{line}", "why": f"a same-source method of {name} ({form})"})
        imports = P.import_tokens(toks)
        for k, t in enumerate(toks):
            if t.kind != "id" or t.text not in NAMES:
                continue
            where = f"{p}:{t.line}"
            if k in imports:
                fails.append({"cond": "ii", "where": where, "why": f"{t.text} named in a using / import"})
                continue
            if _op(_at(toks, k - 1), "."):
                continue                       # a field name, or Base.sum(...) / X.sum(...) (per application)
            nxt = _at(toks, k + 1)
            if _op(nxt, "(") and not nxt.ws:
                continue                       # a callee (definitions are (i))
            fails.append({"cond": "ii", "where": where, "why": f"{t.text} used other than as a callee"})
    return fails


# ------------------------------------------------------------------------------------------------ applications

def _split_top(toks, a, b, sep=","):
    """Index ranges [x, y) of toks[a:b] split at top-level `sep` (depth counted on () [] {})."""
    parts, d, start = [], 0, a
    for j in range(a, b):
        t = toks[j]
        if _op(t, "(", "[", "{"):
            d += 1
        elif _op(t, ")", "]", "}"):
            d -= 1
        elif d == 0 and _op(t, sep):
            parts.append((start, j))
            start = j + 1
    parts.append((start, b))
    return parts


def _top(toks, a, b, pred):
    d = 0
    for j in range(a, b):
        t = toks[j]
        if _op(t, "(", "[", "{"):
            d += 1
        elif _op(t, ")", "]", "}"):
            d -= 1
        elif d == 0 and pred(t):
            return j
    return None


def _text(toks, a, b):
    """The source of toks[a:b] rebuilt from its tokens (comments and newlines dropped, spacing kept)."""
    out = []
    for j in range(a, b):
        t = toks[j]
        if t.kind == "nl":
            continue
        out.append((" " if t.ws and out else "") + P.source_text(t))
    return "".join(out)


def _tuple(toks, a, b):
    """Elements (ranges) of a parenthesised tuple literal toks[a:b], or a reason it is not one."""
    if b - a < 2 or not _op(toks[a], "(") or P._close_paren(toks, a) != b - 1:
        return None, "not a parenthesised tuple literal"
    if _top(toks, a + 1, b - 1, lambda t: t.kind == "kw" and t.text == "for") is not None:
        return None, "a generator in parentheses, not a tuple"
    if _top(toks, a + 1, b - 1, lambda t: _op(t, ";")) is not None:
        return None, "`;` in the tuple"
    if b - a == 2:
        return None, "the empty tuple"
    parts = _split_top(toks, a + 1, b - 1)
    if len(parts) == 1:
        return None, "a parenthesised expression, not a tuple"
    if parts[-1][0] == parts[-1][1]:
        parts = parts[:-1]                      # a trailing comma: `(c0,)`
    if any(x == y for x, y in parts):
        return None, "an empty tuple element"
    return parts, None


def _int(toks, a, b):
    """An integer literal (digits, optionally after one unary minus) spanning toks[a:b], or None."""
    if b - a == 1 and toks[a].kind == "num" and INT.match(toks[a].text):
        return int(toks[a].text)
    if b - a == 2 and _op(toks[a], "-") and toks[a + 1].kind == "num" and INT.match(toks[a + 1].text):
        return -int(toks[a + 1].text)
    return None


def _generator(toks, a, b):
    """(body range, v, lo, hi) of `body for v in lo:hi`, or (None, reason)."""
    f = _top(toks, a, b, lambda t: t.kind == "kw" and t.text == "for")
    if f is None:
        return None, "neither a tuple literal nor a generator"
    if f == a:
        return None, "an empty generator body"
    v = _at(toks, f + 1)
    if v is None or v.kind != "id" or f + 2 >= b:
        return None, "the loop variable is not an identifier"
    how = toks[f + 2]
    if not ((how.kind == "kw" and how.text == "in") or _op(how, "=", "∈")):
        return None, "not `for v in a:b`"
    rest = (f + 3, b)
    if _top(toks, *rest, lambda t: t.kind == "kw" and t.text in ("for", "if")) is not None:
        return None, "a second `for` clause or an `if` filter"
    colons = [j for j in range(*rest) if _op(toks[j], ":")]
    if len(colons) != 1:
        return None, "the range is not `a:b` (a step range or not a range)"
    lo, hi = _int(toks, rest[0], colons[0]), _int(toks, colons[0] + 1, rest[1])
    if lo is None or hi is None:
        return None, "a bound that is not an integer literal"
    if lo > hi:
        return None, f"the empty range {lo}:{hi}"
    if hi - lo + 1 > CAP:
        return None, f"{hi - lo + 1} terms, over the cap of {CAP}"
    for j in range(a, f):
        t = toks[j]
        if t.kind == "kw" and t.text in BODY_KW:
            return None, f"`{t.text}` in the generator body"
        if _op(t, "->", "="):
            return None, f"`{t.text}` in the generator body"
        if t.kind == "id" and t.text == v.text and not _op(_at(toks, j - 1), "."):
            nxt = toks[j + 1] if j + 1 < f else None
            if nxt is not None and not nxt.ws and _op(nxt, "(", "[", "{", "."):
                return None, f"the loop variable followed by `{nxt.text}`"
    return ((a, f), v.text, lo, hi), None


def _substitute(toks, a, b, v, n):
    out = []
    for j in range(a, b):
        t = toks[j]
        if t.kind == "nl":
            continue
        s = P.source_text(t)
        if t.kind == "id" and t.text == v and not _op(_at(toks, j - 1), "."):
            prev = toks[j - 1] if j > a else None
            juxt = prev is not None and not t.ws and (prev.kind in ("num", "id") or _op(prev, ")", "]", "}"))
            s = f"({n})" if n < 0 or juxt else str(n)
        out.append((" " if t.ws and out else "") + s)
    return "".join(out)


def parse_application(toks, k):
    """The application whose callee name is toks[k]: {"start", "close", "kind", "form", "new" | "why"}."""
    name = toks[k].text
    start, form = k, name
    if _op(_at(toks, k - 1), "."):
        q = _at(toks, k - 2)
        if q is not None and q.kind == "id" and q.text == "Base" and not _op(_at(toks, k - 3), "."):
            start, form = k - 2, f"Base.{name}"
        else:
            return {"start": k, "close": P._close_paren(toks, k + 1), "kind": name, "form": f"X.{name}",
                    "why": f"a qualified X.{name}(...) other than Base.{name}"}
    o = k + 1
    c = P._close_paren(toks, o)
    app = {"start": start, "close": c, "kind": name, "form": form}
    bad = next((t for t in toks[o:c + 1] if t.kind not in TOKEN_KINDS), None)
    if bad is not None:
        return app | {"why": f"a {bad.kind} token in the call"}
    if any(_op(t, "...") for t in toks[o:c]):
        return app | {"why": "a splat in the call"}
    if _top(toks, o + 1, c, lambda t: _op(t, ";")) is not None:
        return app | {"why": "keyword arguments (`;`)"}
    args = _split_top(toks, o + 1, c) if c > o + 1 else []
    if any(x == y for x, y in args):
        return app | {"why": "an empty argument"}
    if any(_top(toks, x, y, lambda t: _op(t, "=")) is not None and
           _top(toks, x, y, lambda t: t.kind == "kw" and t.text == "for") is None for x, y in args):
        return app | {"why": "a keyword argument (`=`)"}
    if name == "evalpoly":
        if len(args) != 2:
            return app | {"why": f"evalpoly with {len(args)} arguments"}
        parts, why = _tuple(toks, *args[1])
        if parts is None:
            return app | {"why": f"coefficients: {why}"}
        if any(_top(toks, x, y, lambda t: _op(t, "=")) is not None for x, y in parts):
            return app | {"why": "`=` in a coefficient"}
        x = _text(toks, *args[0])
        terms = []
        for i, (pa, pb) in enumerate(parts):
            ci = f"({_text(toks, pa, pb)})"
            terms.append(ci if i == 0 else f"{ci} * ({x})" if i == 1 else f"{ci} * ({x})^{i}")
        return app | {"new": " + ".join(terms), "terms": len(parts), "shape": "tuple"}
    if len(args) != 1:
        return app | {"why": f"sum with {len(args)} arguments (sum(f, itr) is out of scope)"}
    a, b = args[0]
    if _op(toks[a], "(") and P._close_paren(toks, a) == b - 1:
        parts, why = _tuple(toks, a, b)
        if parts is None:
            return app | {"why": why}
        if any(_top(toks, x, y, lambda t: _op(t, "=")) is not None for x, y in parts):
            return app | {"why": "`=` in a tuple element (a named tuple)"}
        return app | {"new": " + ".join(f"({_text(toks, x, y)})" for x, y in parts), "terms": len(parts),
                      "shape": "tuple"}
    g, why = _generator(toks, a, b)
    if g is None:
        return app | {"why": why}
    (ba, bb), v, lo, hi = g
    return app | {"new": " + ".join(f"({_substitute(toks, ba, bb, v, n)})" for n in range(lo, hi + 1)),
                  "terms": hi - lo + 1, "shape": f"generator {v} in {lo}:{hi}"}


def candidates(toks):
    return [k for k, t in enumerate(toks)
            if t.kind == "id" and t.text in NAMES and _op(_at(toks, k + 1), "(") and not toks[k + 1].ws]


def rewrite_file(path: str, text: str):
    """(new text, rewritten, left): repeated passes, each rewriting the innermost in-scope applications."""
    rewritten = []
    for _ in range(MAX_PASSES):
        toks = J.tokenize(text)
        off = P.offsets(text, toks)
        apps = [parse_application(toks, k) for k in candidates(toks)]
        ok = [x for x in apps if "new" in x]
        if not ok:
            left = [{"where": f"{path}:{toks[x['start']].line}", "kind": x["kind"], "form": x["form"],
                     "why": x["why"]} for x in apps]
            return text, rewritten, left
        inner = [x for x in ok if not any(y is not x and x["start"] <= y["start"] and y["close"] <= x["close"]
                                          for y in ok)]
        edits = {}
        for x in inner:
            a, b = off[x["start"]], off[x["close"]] + 1
            nl = text[a:b].count("\n")
            edits[a] = (b - a, "(" + x["new"] + "\n" * nl + ")")
            rewritten.append({"file": path, "line": toks[x["start"]].line, "last_line": toks[x["close"]].line,
                              "kind": x["kind"], "form": x["form"], "shape": x["shape"], "terms": x["terms"]})
        new = P.apply(text, edits)
        assert new.count("\n") == text.count("\n")
        text = new
    raise RuntimeError(f"{path}: more than {MAX_PASSES} rewrite passes")


# ------------------------------------------------------------------------------------------------ the rewrite

def rewrite(src: dict, ext: dict | None = None) -> dict:
    ext = ext or {}
    active = []
    for p, text in sorted(src.items()):
        try:
            if candidates(J.tokenize(text)):
                active.append(p)
        except J.JuliaParseError:
            continue
    if not active:
        return {"state": "inactive"}
    fails = source_conditions(src, ext)
    if fails:
        return {"state": "refused", "failures": fails}
    files, rewritten, left, changed, errors = dict(src), [], [], [], []
    for p in active:
        try:
            new, rw, lf = rewrite_file(p, src[p])
        except (J.JuliaParseError, P.AlignError) as e:
            errors.append({"where": p, "why": f"not read by A3 ({e}); left as written"})
            continue
        rewritten += rw
        left += lf
        if rw:
            files[p] = new
            changed.append(p)
    return {"state": "rewritten", "files": files, "changed": changed, "rewritten": rewritten, "left": left,
            "errors": errors}


def record(rw: dict) -> dict:
    return {k: v for k, v in rw.items() if k != "files"}


def write_output(rw: dict, src: dict, out_dir: Path):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "A3.json").write_text(json.dumps(record(rw), indent=1) + "\n")
    if rw["state"] != "rewritten":
        return
    diff = []
    for p in rw["changed"]:
        q = out_dir / "rewritten_a3" / p
        q.parent.mkdir(parents=True, exist_ok=True)
        q.write_text(rw["files"][p])
        diff += difflib.unified_diff(src[p].splitlines(keepends=True), rw["files"][p].splitlines(keepends=True),
                                     fromfile=f"a/{p}", tofile=f"b/{p}")
    (out_dir / "A3.diff").write_text("".join(diff))


def touched(rw: dict, cert: dict) -> dict:
    """kind -> whether a rewritten span of that kind overlaps a function the reading read."""
    locs = P.read_locs(cert)
    rng = P._ranges(rw["files"])
    out = {}
    for kind in NAMES:
        spans = [s for s in rw["rewritten"] if s["kind"] == kind]
        hit = False
        if spans and locs is None:
            hit = True
        elif spans:
            for loc in locs:
                if loc in rng:
                    f, a, b = rng[loc]
                else:
                    f, line = loc.rsplit(":", 1)
                    a = b = int(line)
                if any(s["file"] == f and s["line"] <= b and a <= s["last_line"] for s in spans):
                    hit = True
                    break
        out[kind] = hit
    return out


# ------------------------------------------------------------------------------------------------ the key

def check_key(files: dict, path: str, system: str, claim: str = "reals", ext: dict | None = None,
              out_dir=None, **kw) -> dict:
    """v4 with A3: the A3 rewrite, then svector_ctor.check_key (A1 pre-pass, v4 reader, A2) on its output, then A3's
    tag and G0 rule."""
    ext = ext or {}
    rw = rewrite(files, ext)
    read = rw["files"] if rw["state"] == "rewritten" else files
    r = A2.check_key(read, path, system, claim=claim, ext=ext, out_dir=out_dir, **kw)
    if out_dir is not None and rw["state"] != "inactive":
        write_output(rw, files, out_dir)
    if rw["state"] == "inactive":
        return r | {"a3": {"state": "inactive"}}
    rec = record(rw)
    if rw["state"] == "refused":
        return _with(r, rec)
    rec["touched"] = touched(rw, r["certificate"])
    used = sorted(TAG[k] for k in NAMES if rec["touched"][k])
    if used and r["verdict"] in ("VERIFIED", "REFUTED"):
        if claim == "float":
            rec["g0"] = True
            return _with(r, rec, verdict="UNKNOWN", code="G0", reason=G0_REASON)
        return _with(r, rec, tags=sorted(set(r["tags"]) | set(used)))
    return _with(r, rec)


def _with(r, rec, tags=None, verdict=None, reason=None, code=None):
    """The result with the A3 record in a copy of its certificate (the incoming hash kept in the record, the result's
    hash recomputed)."""
    cert = dict(r["certificate"])
    rec = dict(rec, incoming_sha256=r["sha256"])
    cert["a3"] = rec
    if tags is not None:
        cert["tags"] = tags
    out = dict(r)
    if verdict is not None:
        cert["reason"], cert["reason_code"] = reason, code
        out["verdict"], out["reason"] = verdict, reason
        out["recheck"] = None
        # an UNKNOWN never carries an allowance tag of A2 or A3 (A2 clarify rule; entry, 5)
        cert["tags"] = [t for t in cert["tags"] if not t.startswith(("ctor:SVector", "base:"))]
    out["tags"] = cert["tags"]
    out["certificate"] = cert
    out["sha256"] = C.sha256(cert)
    out["a3"] = {"state": rec["state"], "g0": rec.get("g0", False),
                 "touched": rec.get("touched") or {k: False for k in NAMES}}
    return out
