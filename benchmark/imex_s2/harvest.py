"""IMEX stage 2, step (d) part 1: harvest the coefficient tables of the in-scope claims from the SHIPPED source.

    uv run python benchmark/imex_s2/harvest.py --write [--clones DIR]   # build out/HARVEST.json and out/HARVEST.md
    uv run python benchmark/imex_s2/harvest.py --check [--clones DIR]   # re-extract and compare with the committed files

The stage 2 entry (benchmark/prereg/20261209T105719Z-imex-stage2.md, (d)) says: "Coefficients are harvested by an
adapter from the shipped source, never from docs". This script is that harvest and nothing more: it computes no order,
stability or other verdict, calls nothing in physverify, and never turns a decimal literal into a float (every entry is
kept as the source's expression text).

INPUTS. The in-scope keys of benchmark/imex_s2/triage/out/RECONCILED.json (status reconciled, class not OUT, not in its
LIMIT list); the scheme name of each key from the triage items (TRIAGE_ITEMS_w1.json and _w2.json, which must agree) via
ID_MAP.json. Each repository is a plain clone in --clones/<owner>__<repo>, read ONLY at its record commit of
benchmark/stepmap/population_archives.json, through benchmark/stepmap/population.py read_archive (every tracked blob of
the commit; never the working tree). The tree sha256 (rule R1) must equal population_archives.json or the run stops.

LOCATE. Per repository, a fixed locator (LOCATORS):
  CliMA/ClimaTimeSteppers.jl: the method definition `function IMEXTableau(...::<scheme>)` in the .jl files under src/.
    Exactly one definition is required; none or several -> UNRESOLVED with the candidates. Its body is read as written:
    local bindings `name = expr` (resolved in order, by textual substitution in parentheses), then one call of
    IMEXTableau(; a_exp, [b_exp], a_imp, [b_imp], [c_exp], [c_imp]) or IMKGTableau(alpha, alpha_hat, delta_hat, [beta]).
    A binding written as a ternary `cond ? x : y` gives one candidate table per branch, and the key is UNRESOLVED with
    both candidates harvested (we do not pick a branch).
  mberto79/XCALibre.jl: the scheme's struct and every line naming its type in src/ are recorded as evidence; the source
    has no coefficient table for it, so the key is UNRESOLVED (reason in NO_TABLE_REASON).

DEFAULTS. The keyword constructor IMEXTableau(; ...) defaults b_exp = a_exp[end, :] and b_imp = a_imp[end, :] (the
  lines are recorded under "constructor" and re-checked). A b taken from that default is the copy of the last row's
  expressions, origin "default". c is harvested only where the source passes c_exp / c_imp; otherwise the table has
  no c (the constructor's default is row sums, which we do not compute).
IMKG BUILDER. IMKGTableau builds both matrices from the tuples by imkg_exp / imkg_imp (lines recorded and re-checked):
  s = length(alpha_hat) + 1; a_exp[i, j] = alpha[j] if i == j + 1, beta[i - 2] if i > 2 and j == 1, else 0;
  a_imp[i, j] = alpha_hat[j] if i == j + 1, beta[i - 2] if i > 2 and j == 1, delta_hat[i - 1] if 1 < i <= length(
  alpha_hat) and i == j, else 0; beta defaults to (0, ..., 0) of length(delta_hat). BUILDER below is a transcription of
  that rule; the `0` it writes is the builder's literal, origin "builder".

CLASSES (per entry, on the resolved expression):
  X: an identifier we could not resolve, or a token outside the syntax below (reason given);
  D: any decimal literal (digits with '.' or an exponent), kept digit for digit in "decimals";
  S: no decimal, a square root (prefix √ or sqrt), the closed form kept with a sympy-parsable form beside it;
  R: only integer literals and + - * / // ^ ( ). In Julia, Int / Int is Float64 division, so an R entry written with
     '/' is evaluated to the nearest double at run time: such entries carry "julia_float_division": true. The text
     is an exact rational; the value the program uses is its double.
  Per table: X if any X; else D if any D; else S if any S; else R. The key's class is the same rule over its tables.

CHECK. --check re-reads the archives (tree sha256, every recorded file's sha256 and blob id), re-reads the text of
every recorded line range (whitespace-normalised) and compares it with the stored text, then reruns the whole harvest
and requires HARVEST.json and HARVEST.md to be byte-identical to the committed ones.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RECONCILED = HERE / "triage/out/RECONCILED.json"
ITEMS = (HERE / "triage/TRIAGE_ITEMS_w1.json", HERE / "triage/TRIAGE_ITEMS_w2.json")
ID_MAP = HERE / "triage/ID_MAP.json"
PREDICTIONS = ROOT / "benchmark/prereg/20261209T141930Z-prereg-imex-s2-predictions.md"
ARCHIVES = ROOT / "benchmark/stepmap/population_archives.json"
POPULATION_PY = ROOT / "benchmark/stepmap/population.py"
OUT_JSON = HERE / "out/HARVEST.json"
OUT_MD = HERE / "out/HARVEST.md"
DEFAULT_CLONES = os.environ.get("IMEX_S2_CLONES", "/home/quetictech/office-persist/imex_s2_clones")
SCHEMA = "imex_s2/harvest v1"
TABLE_ORDER = ("A_E", "b_E", "c_E", "A_I", "b_I", "c_I")
KWARG_TABLE = {"a_exp": "A_E", "b_exp": "b_E", "c_exp": "c_E", "a_imp": "A_I", "b_imp": "b_I", "c_imp": "c_I"}
NO_TABLE_REASON = {
    ("mberto79/XCALibre.jl", "Euler"): (
        "no coefficient table in the source: `Euler` is an empty marker type (struct Euler <: AbstractScheme) and its "
        "time term is assembled directly as rho*V/dt on the diagonal and rho_prev*prev*V/dt in the source vector "
        "(scheme_source! methods dispatched on Time{Euler}); there is no Butcher array, weight vector or abscissa to "
        "harvest, so no table and no class"),
}
# Things in the shipped source near a harvested table that look like a different table from the one the claim names.
# Each rests on the source lines given (comments in the source file at the record commit), re-checked by --check.
# They are findings to report; nothing here changes a harvested entry.
SOURCE_NOTES = {
    "IMKG243a": [(475, "a comment after the method says the paper uses √3/6 for alpha_hat[3]; the source uses -√3 / 6")],
    "IMKG253a": [(521, "a comment says the paper uses the decimal 0.08931639747704086 for alpha_hat[3]; the source "
                       "uses a closed form in √3")],
    "IMKG253b": [(537, "a comment says the paper uses the decimal 1.2440169358562922 for alpha_hat[3]; the source "
                       "uses a closed form in √3")],
    "IMKG342a": [(599, "a comment says the paper's IMKG342a and the HOMME version 'completely disagree' and that the "
                       "HOMME version is the one shipped (the paper's table is quoted in a comment, lines 602-607): "
                       "the shipped table is not the paper's Table 4 entry")],
    "ARK2GKC": [(881, "a32 depends on the keyword paper_version (default false, line 878): the default table uses "
                      "a32 = 1 / 2, the paper's uses 1 / 2 + √2 / 3; the docstring says the default is 'more stable "
                      "but less accurate'")],
}


# ----------------------------------------------------------------------------------------------------------- helpers

def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def norm(s: str) -> str:
    return " ".join(s.split())


def repo_dir(repo: str) -> str:
    return repo.replace("/", "__")


def _population_mod():
    spec = importlib.util.spec_from_file_location("population_r1_for_imex_s2_harvest", POPULATION_PY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def git_blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def lines_text(text: str, a: int, b: int) -> str:
    """Whitespace-normalised text of 1-based lines a..b of a file."""
    return norm("\n".join(text.split("\n")[a - 1:b]))


# ------------------------------------------------------------------------------------- expression syntax and class

TOKEN = re.compile(r"\s*(?:(?P<num>(?:\d+\.\d*|\.\d+|\d+)(?:[eE][+-]?\d+)?)|(?P<id>[^\W\d]\w*)|(?P<op>//|[-+*/^()√])"
                   r"|(?P<bad>\S))")


def tokens(s: str) -> list[tuple[str, str]]:
    out = []
    pos = 0
    s = s.rstrip()
    while pos < len(s):
        m = TOKEN.match(s, pos)
        if not m or m.end() == pos:
            break
        kind = m.lastgroup
        out.append((kind, m.group(kind)))
        pos = m.end()
    return out


def is_decimal(lit: str) -> bool:
    return "." in lit or "e" in lit.lower()


class _Parser:
    """Julia arithmetic subset -> sympy text. Precedence as Julia: + - < * / // < unary - + √ < numeric-literal
    juxtaposition (2γ, 2(x), 2√2: one factor) < ^ (right associative; its right operand may carry a unary sign)."""

    def __init__(self, toks):
        self.t = toks
        self.i = 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else (None, None)

    def take(self):
        tok = self.peek()
        self.i += 1
        return tok

    def parse(self):
        e = self.additive()
        if self.i != len(self.t):
            raise ValueError("trailing tokens")
        return e

    def additive(self):
        e = self.mult()
        while self.peek()[1] in ("+", "-"):
            op = self.take()[1]
            e = f"({e} {op} {self.mult()})"
        return e

    def mult(self):
        e = self.unary()
        while self.peek()[1] in ("*", "/", "//"):
            op = self.take()[1]
            r = self.unary()
            e = f"({e}*{r})" if op == "*" else f"({e}/{r})"
        return e

    def unary(self):
        k, v = self.peek()
        if v in ("-", "+"):
            self.take()
            e = self.unary()
            return f"(-{e})" if v == "-" else e
        if v == "√":
            self.take()
            return f"sqrt({self.unary()})"
        return self.juxt()

    def juxt(self):
        k, v = self.peek()
        e = self.power()
        if k == "num":
            k2, v2 = self.peek()
            if k2 == "id" or v2 == "(":
                e = f"({e}*{self.power()})"
            elif v2 == "√":
                self.take()
                e = f"({e}*sqrt({self.power()}))"
        return e

    def power(self):
        b = self.atom()
        if self.peek()[1] == "^":
            self.take()
            k, v = self.peek()
            if v in ("-", "+", "√"):
                ex = self.unary()
            else:
                ex = self.power()
            return f"({b})**({ex})"
        return b

    def atom(self):
        k, v = self.take()
        if k == "num":
            return v
        if k == "id":
            if self.peek()[1] == "(" and v == "sqrt":
                self.take()
                e = self.additive()
                if self.take()[1] != ")":
                    raise ValueError("unbalanced")
                return f"sqrt({e})"
            return v
        if v == "(":
            e = self.additive()
            if self.take()[1] != ")":
                raise ValueError("unbalanced")
            return f"({e})"
        raise ValueError(f"unexpected token {v!r}")


def classify(resolved: str) -> dict:
    """Class of one entry from its resolved expression text (see the module docstring)."""
    toks = tokens(resolved)
    rebuilt = "".join(v for _, v in toks)
    out: dict = {}
    if rebuilt != resolved.replace(" ", "").replace("\t", ""):
        out.update({"class": "X", "reason": "text outside the arithmetic syntax"})
        return out
    bad = [v for k, v in toks if k == "bad"]
    ids = sorted({v for k, v in toks if k == "id" and v != "sqrt"})
    if bad or ids:
        why = []
        if ids:
            why.append("unresolved identifier(s) " + ", ".join(ids))
        if bad:
            why.append("token(s) outside the syntax " + ", ".join(bad))
        out.update({"class": "X", "reason": "; ".join(why)})
        return out
    try:
        sym = _Parser(toks).parse()
    except ValueError as e:
        out.update({"class": "X", "reason": f"does not parse: {e}"})
        return out
    decimals = [v for k, v in toks if k == "num" and is_decimal(v)]
    sqrt = any(v == "√" or v == "sqrt" for _, v in toks)
    if decimals:
        out.update({"class": "D", "decimals": decimals})
    elif sqrt:
        out.update({"class": "S", "sympy": sym})
    else:
        out.update({"class": "R", "sympy": sym})
    if out["class"] != "D":
        out["julia_float_division"] = any(v == "/" for _, v in toks)
    return out


def combine(classes) -> str:
    cs = set(classes)
    for c in ("X", "D", "S"):
        if c in cs:
            return c
    return "R"


# --------------------------------------------------------------------------------------- scanning the Julia source

OPEN, CLOSE = "([{", ")]}"


def strip_comments(text: str) -> str:
    """Blank out '#' comments, keeping offsets (no string literal in the scanned bodies holds '#')."""
    return re.sub(r"#[^\n]*", lambda m: " " * len(m.group(0)), text)


def split_top(s: str, base: int, seps: str) -> list[tuple[str, int]]:
    """Split s at depth-0 separator characters (whitespace if seps == ' '); -> [(piece, absolute offset)]."""
    out, depth, start = [], 0, 0
    for i, ch in enumerate(s):
        if ch in OPEN:
            depth += 1
        elif ch in CLOSE:
            depth -= 1
        elif depth == 0 and ((seps == " " and ch in " \t") or (seps != " " and ch in seps)):
            out.append((s[start:i], base + start))
            start = i + 1
    out.append((s[start:], base + start))
    res = []
    for piece, off in out:
        lead = len(piece) - len(piece.lstrip())
        if piece.strip():
            res.append((piece.strip(), off + lead))
    return res


def matching(s: str, i: int) -> int:
    """Index of the bracket closing the one at s[i]."""
    depth = 0
    for j in range(i, len(s)):
        if s[j] in OPEN:
            depth += 1
        elif s[j] in CLOSE:
            depth -= 1
            if depth == 0:
                return j
    raise ValueError("unbalanced brackets")


class Body:
    """A function body: text with comments blanked, and offset -> 1-based file line."""

    def __init__(self, file_text: str, first_line: int, last_line: int):
        lines = file_text.split("\n")
        self.first = first_line
        self.raw = "\n".join(lines[first_line - 1:last_line])
        self.text = strip_comments(self.raw)

    def line(self, off: int) -> int:
        return self.first + self.text.count("\n", 0, off)


def find_definitions(files: dict[str, str], scheme: str) -> list[tuple[str, int]]:
    pat = re.compile(r"^function IMEXTableau\((?:\(;[^)]*\))?::" + re.escape(scheme) + r"\)\s*$"
                     r"|^IMEXTableau\((?:\(;[^)]*\))?::" + re.escape(scheme) + r"\)\s*=", re.M)
    found = []
    for path in sorted(files):
        for m in pat.finditer(files[path]):
            found.append((path, files[path].count("\n", 0, m.start()) + 1))
    return found


def function_end(text: str, def_line: int) -> int:
    lines = text.split("\n")
    for i in range(def_line, len(lines)):
        if lines[i] == "end":
            return i + 1
    raise ValueError("no closing end")


def find_line(text: str, pattern: str) -> int:
    hits = [i + 1 for i, ln in enumerate(text.split("\n")) if re.search(pattern, ln)]
    if len(hits) != 1:
        raise SystemExit(f"pattern {pattern!r} found {len(hits)} times (one expected)")
    return hits[0]


def parse_array(value: str, off: int, body: Body) -> dict:
    """`@SArray([...])` / `@SArray(\\n[...]\\n)` -> {'shape', 'cells': [[(expr, line)]] or [(expr, line)]}."""
    v = value
    m = re.match(r"@SArray\s*\(", v)
    if not m:
        raise ValueError(f"not an @SArray literal: {norm(v)[:60]}")
    p = v.index("(", m.start())
    q = matching(v, p)
    inner_off = p + 1
    inner = v[inner_off:q]
    lead = len(inner) - len(inner.lstrip())
    inner_off += lead
    inner = inner.strip()
    if not (inner.startswith("[") and inner.endswith("]")):
        raise ValueError("@SArray without a [...] literal")
    content = inner[1:-1]
    coff = off + inner_off + 1
    rows = split_top(content, coff, "\n;")
    has_comma = len(split_top(content, coff, ",")) > 1
    is_matrix = not has_comma and (len(rows) > 1 or len(split_top(content, coff, " ")) > 1)
    if not is_matrix:
        cells = [(norm(e), body.line(o)) for e, o in split_top(content, coff, ",")]
        return {"shape": [len(cells)], "cells": cells}
    matrix = []
    for row, roff in rows:
        cells = [(norm(e), body.line(o)) for e, o in split_top(row, roff, " ")]
        for e, _ in cells:
            if e in ("+", "-", "*", "/", "^") or e.endswith(("+", "-", "*", "/")) or e.startswith(("*", "/", "^")):
                raise ValueError(f"operator split across matrix cells near {e!r}")
        matrix.append(cells)
    n = len(matrix)
    if any(len(r) != n for r in matrix):
        raise ValueError("matrix is not square")
    return {"shape": [n, n], "cells": matrix}


def parse_tuple(value: str, off: int, body: Body) -> list[tuple[str, int]]:
    v = value.strip()
    if not (v.startswith("(") and v.endswith(")")):
        raise ValueError("IMKGTableau argument is not a tuple literal")
    return [(norm(e), body.line(o)) for e, o in split_top(v[1:-1], off + 1, ",")]


# ----------------------------------------------------------------------------------------------- substitution

IDENT = re.compile(r"[^\W\d]\w*")


def substitute(expr: str, env: dict[str, str]) -> str:
    def rep(m):
        name = m.group(0)
        # a name glued after digits/'.' is part of a number exponent only for e/E; our literals have none
        return f"({env[name]})" if name in env else name
    return IDENT.sub(rep, expr)


def ternary(rhs: str):
    """'cond ? x : y' at depth 0 -> (cond, x, y), else None."""
    parts = split_top(rhs, 0, "?")
    if len(parts) != 2:
        return None
    alt = split_top(parts[1][0], 0, ":")
    if len(alt) != 2:
        raise ValueError("ternary without ':'")
    return parts[0][0], alt[0][0], alt[1][0]


# ------------------------------------------------------------------------------------- ClimaTimeSteppers locator

BINDING = re.compile(r"^\s*([^\W\d]\w*)\s*=(?!=)", re.M)


def parse_cts_body(text: str, def_line: int, end_line: int):
    body = Body(text, def_line + 1, end_line - 1)
    t = body.text
    call = re.search(r"\b(IMEXTableau|IMKGTableau)\(", t)
    if not call:
        raise ValueError("no IMEXTableau / IMKGTableau call in the body")
    pre = t[:call.start()]
    m_ret = re.search(r"\breturn\s*$", pre)
    if m_ret:
        pre = pre[:m_ret.start()]
    starts = [m for m in BINDING.finditer(pre)]
    bindings = []
    for i, m in enumerate(starts):
        stop = starts[i + 1].start() if i + 1 < len(starts) else len(pre)
        seg = pre[m.end():stop]
        rhs_off = m.end() + len(seg) - len(seg.lstrip())
        rhs = norm(seg)
        if rhs.startswith("return "):
            raise ValueError("unexpected return in bindings")
        a = body.line(m.start() + len(m.group(0)) - len(m.group(0).lstrip()))
        b = body.line(rhs_off + len(seg.strip()) - 1)
        bindings.append({"name": m.group(1), "expr": rhs, "lines": [a, b]})
    p = call.end() - 1
    q = matching(t, p)
    args = t[p + 1:q]
    call_lines = [body.line(call.start()), body.line(q)]
    kind = call.group(1)
    if kind == "IMEXTableau":
        a2 = args.lstrip()
        if not a2.startswith(";"):
            raise ValueError("IMEXTableau call without keyword arguments")
        aoff = p + 1 + (len(args) - len(a2)) + 1
        kw = []
        for piece, off in split_top(a2[1:], aoff, ","):
            m = re.match(r"([^\W\d]\w*)\s*=\s*", piece)
            if not m:
                raise ValueError(f"not a keyword argument: {norm(piece)[:40]}")
            kw.append((m.group(1), piece[m.end():], off + m.end(),
                       [body.line(off), body.line(off + len(piece) - 1)]))
        return body, bindings, kind, kw, call_lines
    pieces = split_top(args, p + 1, ",")
    pos = [(piece, off, [body.line(off), body.line(off + len(piece) - 1)]) for piece, off in pieces]
    return body, bindings, kind, pos, call_lines


def entry(expr: str, line: int, env: dict[str, str], origin: str) -> dict:
    resolved = norm(substitute(expr, env))
    e = {"expr": expr, "line": line, "origin": origin}
    if resolved != expr:
        e["resolved"] = resolved
    e.update(classify(resolved))
    return e


def table_from_cells(arr: dict, env, origin: str, lines, text: str) -> dict:
    if len(arr["shape"]) == 1:
        entries = [entry(e, ln, env, origin) for e, ln in arr["cells"]]
        flat = entries
    else:
        entries = [[entry(e, ln, env, origin) for e, ln in row] for row in arr["cells"]]
        flat = [x for row in entries for x in row]
    return {"shape": arr["shape"], "lines": lines, "source_text": lines_text(text, *lines), "origin": origin,
            "class": combine(x["class"] for x in flat), "entries": entries}


def default_b(A: dict, name: str, ctor_line: int) -> dict:
    last = A["entries"][-1]
    entries = [dict(x, origin="default") for x in last]
    return {"shape": [len(entries)], "lines": [ctor_line, ctor_line], "source_text": None,
            "origin": f"default {name} = {'a_exp' if name == 'b_exp' else 'a_imp'}[end, :] (constructor line "
                      f"{ctor_line}): the last row of the matrix above",
            "class": combine(x["class"] for x in entries), "entries": entries}


def build_cts_tables(text: str, def_line: int, end_line: int, ctor: dict, builder: dict, branch_env: dict):
    body, bindings, kind, args, call_lines = parse_cts_body(text, def_line, end_line)
    env: dict[str, str] = {}
    for b in bindings:
        tern = ternary(b["expr"])
        rhs = b["expr"]
        if tern:
            b["ternary"] = {"condition": tern[0], "if_true": tern[1], "if_false": tern[2]}
            rhs = tern[1] if branch_env.get(tern[0]) else tern[2]
        b["resolved"] = norm(substitute(rhs, env))
        env[b["name"]] = b["resolved"]
    tables: dict[str, dict] = {}
    if kind == "IMEXTableau":
        for name, value, off, lines in args:
            if name not in KWARG_TABLE:
                raise ValueError(f"unknown keyword {name}")
            arr = parse_array(value, off, body)
            tables[KWARG_TABLE[name]] = table_from_cells(arr, env, "literal", lines, text)
        for bname, aname, tname, line in (("b_exp", "A_E", "b_E", ctor["b_exp"]), ("b_imp", "A_I", "b_I",
                                                                                   ctor["b_imp"])):
            if tname not in tables:
                tables[tname] = default_b(tables[aname], bname, line)
                tables[tname]["source_text"] = lines_text(text, line, line)
    else:
        if len(args) not in (3, 4):
            raise ValueError("IMKGTableau with an unexpected argument count")
        tups = [(parse_tuple(piece, off, body), lines) for piece, off, lines in args]
        alpha, ahat, dhat = (x[0] for x in tups[:3])
        if len(tups) == 4:
            beta = tups[3][0]
        else:
            beta = [("0", builder["IMKGTableau"][0])] * len(dhat)
        s = len(ahat) + 1
        bl_exp, bl_imp = builder["imkg_exp"][0], builder["imkg_imp"][1]   # the lines holding the builder's `0`

        def mk(src, origin):
            e, ln = src
            return entry(e, ln, env, origin)

        A_E, A_I = [], []
        for i in range(1, s + 1):
            re_, ri = [], []
            for j in range(1, s + 1):
                if i == j + 1:
                    re_.append(mk(alpha[j - 1], f"IMKGTableau alpha[{j}]"))
                elif i > 2 and j == 1:
                    re_.append(mk(beta[i - 3], f"IMKGTableau beta[{i - 2}]"))
                else:
                    re_.append(mk(("0", bl_exp), "builder"))
                if i == j + 1:
                    ri.append(mk(ahat[j - 1], f"IMKGTableau alpha_hat[{j}]"))
                elif i > 2 and j == 1:
                    ri.append(mk(beta[i - 3], f"IMKGTableau beta[{i - 2}]"))
                elif 1 < i <= len(ahat) and i == j:
                    ri.append(mk(dhat[i - 2], f"IMKGTableau delta_hat[{i - 1}]"))
                else:
                    ri.append(mk(("0", bl_imp), "builder"))
            A_E.append(re_)
            A_I.append(ri)
        for tname, mat in (("A_E", A_E), ("A_I", A_I)):
            tables[tname] = {"shape": [s, s], "lines": call_lines, "source_text": lines_text(text, *call_lines),
                             "origin": "IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule "
                                       "(module docstring)",
                             "class": combine(x["class"] for r in mat for x in r), "entries": mat}
        for bname, aname, tname, line in (("b_exp", "A_E", "b_E", ctor["b_exp"]), ("b_imp", "A_I", "b_I",
                                                                                   ctor["b_imp"])):
            tables[tname] = default_b(tables[aname], bname, line)
            tables[tname]["source_text"] = lines_text(text, line, line)
    ordered = {k: tables[k] for k in TABLE_ORDER if k in tables}
    n = ordered["A_E"]["shape"][0]
    for k, tb in ordered.items():
        want = [n, n] if k.startswith("A") else [n]
        if tb["shape"] != want:
            raise ValueError(f"{k} has shape {tb['shape']}, {want} expected")
    return bindings, kind, call_lines, ordered


def cts_locate(scheme: str, files: dict[str, str], path_hint: str = "src/solvers/imex_tableaus.jl") -> dict:
    src = {p: t for p, t in files.items() if p.startswith("src/") and p.endswith(".jl")}
    defs = find_definitions(src, scheme)
    if len(defs) != 1:
        return {"status": "UNRESOLVED", "reason": f"{len(defs)} definitions of IMEXTableau for {scheme} in src/",
                "candidates": [{"path": p, "line": ln} for p, ln in defs]}
    path, def_line = defs[0]
    text = src[path]
    end_line = function_end(text, def_line)
    ctor = {"b_exp": find_line(text, r"^\s*b_exp = a_exp\[end, :\],"),
            "b_imp": find_line(text, r"^\s*b_imp = a_imp\[end, :\],")}
    ctor_def = find_line(text, r"^function IMEXTableau\(;\s*$")
    ie = find_line(text, r"^imkg_exp\(i, j, α, β\) =")
    ii = find_line(text, r"^imkg_imp\(i, j, α̂, β, δ̂\) =")
    ik = find_line(text, r"^function IMKGTableau\(α, α̂, δ̂, β = ntuple\(_ -> 0, length\(δ̂\)\)\)$")
    builder = {"imkg_exp": [ie, ie], "imkg_imp": [ii, ii + 2], "IMKGTableau": [ik, function_end(text, ik)]}
    struct_line = find_line(text, r"^(Base\.@kwdef )?struct " + re.escape(scheme) + r"\b")
    rec = {"path": path, "definition_lines": [def_line, end_line],
           "definition_text": lines_text(text, def_line, end_line),
           "struct_lines": [struct_line, struct_line], "struct_text": lines_text(text, struct_line, struct_line),
           "constructor": {"lines": [ctor_def, ctor_def + 7], "text": lines_text(text, ctor_def, ctor_def + 7),
                           "b_exp_default_line": ctor["b_exp"], "b_imp_default_line": ctor["b_imp"]}}
    bindings, kind, call_lines, tables = build_cts_tables(text, def_line, end_line, ctor, builder, {})
    rec["call"] = {"function": kind, "lines": call_lines}
    if kind == "IMKGTableau":
        rec["builder"] = {k: {"lines": v, "text": lines_text(text, *v)} for k, v in builder.items()}
    terns = [b for b in bindings if "ternary" in b]
    rec["bindings"] = bindings
    if not terns:
        rec.update({"status": "HARVESTED", "tables": tables, "class": combine(t["class"] for t in tables.values())})
    else:
        if len(terns) != 1:
            raise ValueError("more than one ternary binding")
        cond = terns[0]["ternary"]["condition"]
        cands = []
        for val in (False, True):
            b2, _, _, t2 = build_cts_tables(text, def_line, end_line, ctor, builder, {cond: val})
            cands.append({"label": f"{cond} = {str(val).lower()}",
                          "binding": {b["name"]: b["resolved"] for b in b2},
                          "tables": t2, "class": combine(t["class"] for t in t2.values())})
        for b in rec["bindings"]:
            b.pop("resolved", None)
        rec.update({"status": "UNRESOLVED",
                    "reason": f"the table depends on `{cond}` (binding `{terns[0]['name']}` at line "
                              f"{terns[0]['lines'][0]}): two candidate tables, both harvested; we do not pick one",
                    "candidates": cands})
    notes = []
    for line, note in SOURCE_NOTES.get(scheme, []):
        notes.append({"line": line, "text": lines_text(text, line, line), "note": note})
    if notes:
        rec["source_notes"] = notes
    return rec


def no_table_locate(repo: str, scheme: str, files: dict[str, str]) -> dict:
    src = {p: t for p, t in files.items() if p.startswith("src/") and p.endswith(".jl")}
    ev = []
    pat = re.compile(r"\bstruct " + re.escape(scheme) + r"\b|Time\{" + re.escape(scheme) + r"\}")
    for p in sorted(src):
        for i, ln in enumerate(src[p].split("\n"), 1):
            if pat.search(ln):
                ev.append({"path": p, "lines": [i, i], "text": norm(ln)})
    return {"status": "UNRESOLVED", "reason": NO_TABLE_REASON[(repo, scheme)], "evidence": ev, "candidates": []}


# --------------------------------------------------------------------------------------------------------- driver

def in_scope_keys() -> tuple[list[dict], dict]:
    rec = json.loads(RECONCILED.read_text(encoding="utf-8"))
    limit = set(rec["limit"]["keys"])
    idmap = json.loads(ID_MAP.read_text(encoding="utf-8"))["map"]
    items = [{i["id"]: i for i in json.loads(p.read_text(encoding="utf-8"))} for p in ITEMS]
    keys, excluded = [], {"limit": [], "out": []}
    for k in rec["keys"]:
        if any(c.startswith("OUT") for c in k["classes"]):
            excluded["out"].append({"key": k["key"], "class": k["classes"][0]})
            continue
        if k["key"] in limit:
            excluded["limit"].append({"key": k["key"], "stated_order": k["stated_order"]})
            continue
        if k["status"] != "reconciled" or len(k["classes"]) != 1:
            raise SystemExit(f"{k['key']}: unexpected reconciled record")
        assert idmap[k["id"]].get("key") == k["key"], k["key"]
        it = [x[k["id"]] for x in items]
        if it[0]["scheme"] != it[1]["scheme"] or it[0]["function"] != it[1]["function"]:
            raise SystemExit(f"{k['key']}: writers' items disagree on the scheme")
        keys.append({"key": k["key"], "repo": k["repo"], "scheme": it[0]["scheme"], "function": it[0]["function"],
                     "claim_class": k["classes"][0], "stated_order": k["stated_order"]})
    return keys, excluded


def read_repos(clones: str, repos: list[str]) -> tuple[dict, dict]:
    pop = _population_mod()
    arch = json.loads(ARCHIVES.read_text(encoding="utf-8"))["archives"]
    meta, texts = {}, {}
    for repo in repos:
        a = arch[repo]
        h, files, skipped, n = pop.read_archive(clones, repo, a["commit"], {".jl"}, 1 << 62)
        if h != a["tree_sha256"] or n != a["tracked_files"]:
            raise SystemExit(f"{repo}: tree sha256 {h} / {n} files != population_archives.json: refused")
        meta[repo] = {"record_commit": a["commit"], "tree_sha256": h, "tracked_files": n, "files": {}}
        texts[repo] = {p: b.decode("utf-8") for p, b in files.items()}
        texts[repo]["__bytes__"] = files
    return meta, texts


def harvest(clones: str) -> dict:
    keys, excluded = in_scope_keys()
    repos = sorted({k["repo"] for k in keys})
    meta, texts = read_repos(clones, repos)
    sources: dict[str, dict] = {}
    for k in keys:
        sid = f"{k['repo']}::{k['scheme']}"
        if sid in sources:
            continue
        files = {p: t for p, t in texts[k["repo"]].items() if p != "__bytes__"}
        if k["repo"] == "CliMA/ClimaTimeSteppers.jl":
            rec = cts_locate(k["scheme"], files)
        elif (k["repo"], k["scheme"]) in NO_TABLE_REASON:
            rec = no_table_locate(k["repo"], k["scheme"], files)
        else:
            raise SystemExit(f"no locator for {k['repo']}")
        rec = {"repo": k["repo"], "scheme": k["scheme"], **rec}
        sources[sid] = rec
        used = {rec["path"]} if "path" in rec else {e["path"] for e in rec.get("evidence", [])}
        for p in sorted(used):
            b = texts[k["repo"]]["__bytes__"][p]
            meta[k["repo"]]["files"][p] = {"sha256": sha256_bytes(b), "git_blob": git_blob_id(b)}
    out_keys = []
    for k in keys:
        s = sources[f"{k['repo']}::{k['scheme']}"]
        row = dict(k, source=f"{k['repo']}::{k['scheme']}", status=s["status"])
        if s["status"] == "HARVESTED":
            row["class"] = s["class"]
        out_keys.append(row)
    doc = {"schema": SCHEMA,
           "what": "IMEX stage 2 (d) part 1: coefficient tables of the in-scope claims, harvested from the shipped "
                   "source at each repository's record commit by benchmark/imex_s2/harvest.py (rules in its "
                   "docstring). Expression strings only: no verdict, no evaluation.",
           "inputs": {str(p.relative_to(ROOT)): sha256_bytes(p.read_bytes())
                      for p in (RECONCILED, *ITEMS, ID_MAP, ARCHIVES, PREDICTIONS)},
           "repos": meta, "keys": out_keys, "sources": sources, "excluded": excluded}
    doc["counts"] = counts(doc)
    doc["predictions"] = compare_predictions(doc)
    return doc


def all_entries(tables: dict):
    for name, tb in tables.items():
        rows = tb["entries"] if len(tb["shape"]) == 1 else [x for r in tb["entries"] for x in r]
        for e in rows:
            yield name, e


def counts(doc: dict) -> dict:
    c = {"in_scope_keys": len(doc["keys"]), "harvested_keys": 0, "unresolved_keys": 0,
         "keys_by_class": {"R": 0, "D": 0, "S": 0, "X": 0}, "by_repo": {},
         "sources": len(doc["sources"]), "sources_by_class": {"R": 0, "D": 0, "S": 0, "X": 0},
         "entries_by_class": {"R": 0, "D": 0, "S": 0, "X": 0}, "entries_julia_float_division": 0,
         "excluded_limit": len(doc["excluded"]["limit"]), "excluded_out": len(doc["excluded"]["out"])}
    for k in doc["keys"]:
        r = c["by_repo"].setdefault(k["repo"], {"keys": 0, "R": 0, "D": 0, "S": 0, "X": 0, "UNRESOLVED": 0})
        r["keys"] += 1
        if k["status"] == "HARVESTED":
            c["harvested_keys"] += 1
            c["keys_by_class"][k["class"]] += 1
            r[k["class"]] += 1
        else:
            c["unresolved_keys"] += 1
            r["UNRESOLVED"] += 1
    for s in doc["sources"].values():
        if s["status"] != "HARVESTED":
            continue
        c["sources_by_class"][s["class"]] += 1
        for _, e in all_entries(s["tables"]):
            if e["origin"] == "default":
                continue
            c["entries_by_class"][e["class"]] += 1
            c["entries_julia_float_division"] += bool(e.get("julia_float_division"))
    c["by_repo"] = dict(sorted(c["by_repo"].items()))
    return c


# ------------------------------------------------------------------------------------------- predictions compare

def predicted_types() -> dict[str, str]:
    out = {}
    for line in PREDICTIONS.read_text(encoding="utf-8").split("\n"):
        line = line.strip()
        if not line.startswith("| ") or "#" not in line.split("|")[1]:
            continue
        cells = [c.strip() for c in line.strip("|").split(" | ")]
        if len(cells) == 11:
            out[cells[0]] = cells[6]
    return out


def predicted_letter(t: str) -> str:
    if t.startswith("exact rational"):
        return "R"
    if t.startswith("decimal"):
        return "D"
    if t.startswith("irrational"):
        return "S"
    raise ValueError(f"unknown expected entry type {t!r}")


def compare_predictions(doc: dict) -> list[dict]:
    pred = predicted_types()
    rows = []
    for k in doc["keys"]:
        t = pred.get(k["key"])
        if t is None:
            raise SystemExit(f"{k['key']}: no row in the predictions entry")
        p = predicted_letter(t)
        s = doc["sources"][k["source"]]
        if k["status"] == "HARVESTED":
            got = k["class"]
            verdict = "agree" if got == p else "differ"
        else:
            cands = [c["class"] for c in s.get("candidates", [])]
            got = "UNRESOLVED" + (" (candidates " + ", ".join(cands) + ")" if cands else " (no table)")
            verdict = "n/a (UNRESOLVED)"
        rows.append({"key": k["key"], "scheme": k["scheme"], "predicted_entry_type": t.split(":")[0].split(",")[0]
                     .split(" (")[0], "predicted_letter": p, "harvested": got, "compare": verdict})
    return rows


# ---------------------------------------------------------------------------------------------------- rendering

def _cls(d: dict) -> str:
    return ", ".join(f"{k} {d[k]}" for k in ("R", "D", "S", "X"))


def _ordered(tables: dict):
    return [(n, tables[n]) for n in TABLE_ORDER if n in tables]


def render_md(doc: dict) -> str:
    doc = json.loads(dump(doc))   # render the canonical (sorted) form, so a fresh and a loaded doc give one text
    c = doc["counts"]
    L = ["# IMEX stage 2, (d) part 1: coefficient harvest", "",
         "Written by `benchmark/imex_s2/harvest.py --write`; `--check` re-extracts it from the clones. Expression "
         "strings from the shipped source at the record commit; no verdict computed, nothing evaluated. Classes: R "
         "exact integer/ratio expressions, D any decimal literal, S closed-form square roots, X unresolved.", "",
         "## Sources read", "", "| repository | record commit | tree sha256 (R1, checked) | file | sha256 |",
         "|---|---|---|---|---|"]
    for repo, m in doc["repos"].items():
        for p, f in sorted(m["files"].items()):
            L.append(f"| {repo} | {m['record_commit']} | {m['tree_sha256']} | {p} | {f['sha256']} |")
    L += ["", "## Counts", "",
          f"In-scope keys (not LIMIT, not OUT): {c['in_scope_keys']}; harvested {c['harvested_keys']}, UNRESOLVED "
          f"{c['unresolved_keys']}. Excluded: LIMIT {c['excluded_limit']}, OUT {c['excluded_out']}.", "",
          "Harvested keys by class: " + _cls(c["keys_by_class"]) + ".",
          f"Distinct source tables (pairs): {c['sources']}, harvested by class: "
          + _cls(c["sources_by_class"]) + ".",
          "Entries written in the source (defaults not counted again), by class: "
          + _cls(c["entries_by_class"])
          + f"; of the non-D entries, {c['entries_julia_float_division']} use Julia `/` (Float64 division at run "
            "time).", "",
          "| repository | keys | R | D | S | X | UNRESOLVED |", "|---|---|---|---|---|---|---|"]
    for repo, r in c["by_repo"].items():
        L.append(f"| {repo} | {r['keys']} | {r['R']} | {r['D']} | {r['S']} | {r['X']} | {r['UNRESOLVED']} |")
    L += ["", "## Per key", "",
          "| key | scheme | status | class | A_E | b_E | A_I | b_I | source lines |", "|---|---|---|---|---|---|---|---|---|"]
    for k in doc["keys"]:
        s = doc["sources"][k["source"]]
        if s["status"] == "HARVESTED":
            t = s["tables"]
            cl = [t[n]["class"] + (" (default)" if t[n]["origin"].startswith("default") else "")
                  for n in ("A_E", "b_E", "A_I", "b_I")]
            loc = f"{s['path']}:{s['definition_lines'][0]}-{s['definition_lines'][1]}"
            L.append(f"| {k['key']} | {k['scheme']} | HARVESTED | {k['class']} | " + " | ".join(cl) + f" | {loc} |")
        else:
            loc = (f"{s['path']}:{s['definition_lines'][0]}-{s['definition_lines'][1]}" if "path" in s else
                   "; ".join(f"{e['path']}:{e['lines'][0]}" for e in s["evidence"]))
            L.append(f"| {k['key']} | {k['scheme']} | UNRESOLVED | - | - | - | - | - | {loc} |")
    L += ["", "## UNRESOLVED", ""]
    seen = set()
    for k in doc["keys"]:
        s = doc["sources"][k["source"]]
        if s["status"] != "UNRESOLVED" or k["source"] in seen:
            continue
        seen.add(k["source"])
        ks = ", ".join(x["key"] for x in doc["keys"] if x["source"] == k["source"])
        L.append(f"- {k['scheme']} ({ks}): {s['reason']}.")
        for cnd in s.get("candidates", []):
            if "tables" in cnd:
                L.append(f"  - candidate `{cnd['label']}`: class {cnd['class']} ("
                         + ", ".join(f"{n} {t['class']}" for n, t in _ordered(cnd["tables"])) + "); bindings "
                         + "; ".join(f"`{n} = {v}`" for n, v in cnd["binding"].items()))
            else:
                L.append(f"  - candidate {cnd}")
        for e in s.get("evidence", []):
            L.append(f"  - {e['path']}:{e['lines'][0]}: `{e['text']}`")
    L += ["", "## Representation case against the predictions entry", "",
          "The predictions entry (benchmark/prereg/20261209T141930Z-prereg-imex-s2-predictions.md, column 'entry type "
          "expected') is read as a letter: 'exact rational' -> R, 'decimal' -> D, 'irrational' -> S (a closed form; "
          "the entry treats an irrational table evaluated and printed as decimals as case D). Differences are "
          "reported here, not fixed in either file.", "",
          "| key | scheme | predicted entry type | predicted | harvested | compare |", "|---|---|---|---|---|---|"]
    for r in doc["predictions"]:
        L.append(f"| {r['key']} | {r['scheme']} | {r['predicted_entry_type']} | {r['predicted_letter']} | "
                 f"{r['harvested']} | {r['compare']} |")
    agree = sum(r["compare"] == "agree" for r in doc["predictions"])
    differ = [r for r in doc["predictions"] if r["compare"] == "differ"]
    L += ["", f"agree {agree}, differ {len(differ)}, n/a (UNRESOLVED) "
          f"{sum(r['compare'].startswith('n/a') for r in doc['predictions'])}."]
    L += ["", "## Source notes (possible different table from the one the claim names)", ""]
    for sid, s in doc["sources"].items():
        for n in s.get("source_notes", []):
            L.append(f"- {s['scheme']} ({s['path']}:{n['line']}): {n['note']}.")
    L += ["", "## Tables", "", "Each entry is the source expression; where local bindings were substituted, the "
          "resolved text follows after '=>'. Class letter in brackets.", ""]
    for sid, s in doc["sources"].items():
        variants = []
        if s["status"] == "HARVESTED":
            variants.append(("", s["tables"]))
        else:
            variants += [(f" [candidate {c['label']}]", c["tables"]) for c in s.get("candidates", [])]
        for lab, tables in variants:
            L.append(f"### {s['scheme']}{lab}")
            L.append("")
            for b in s.get("bindings", []):
                L.append(f"- binding line {b['lines'][0]}: `{b['name']} = {b['expr']}`")
            for name, tb in _ordered(tables):
                L.append(f"- {name} [{tb['class']}] ({tb['origin'] if tb['origin'] != 'literal' else 'lines ' + str(tb['lines'][0]) + '-' + str(tb['lines'][1])}):")
                rows = [tb["entries"]] if len(tb["shape"]) == 1 else tb["entries"]
                for row in rows:
                    L.append("  - " + " | ".join(
                        f"`{e['expr']}`" + (f" => `{e['resolved']}`" if "resolved" in e and e["class"] != "R"
                                             and e['resolved'] != e['expr'] and len(e['resolved']) < 90 else "")
                        + f" [{e['class']}]" for e in row))
            L.append("")
    return "\n".join(L).rstrip() + "\n"


def dump(doc: dict) -> str:
    return json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


# ------------------------------------------------------------------------------------------------------- check

def check_spans(doc: dict, clones: str) -> list[str]:
    """Re-read every recorded file at the record commit (via the archive reader) and compare stored texts."""
    errs = []
    repos = sorted(doc["repos"])
    meta, texts = read_repos(clones, repos)
    for repo in repos:
        if meta[repo]["record_commit"] != doc["repos"][repo]["record_commit"]:
            errs.append(f"{repo}: record commit differs")
        for p, f in doc["repos"][repo]["files"].items():
            b = texts[repo]["__bytes__"].get(p)
            if b is None or sha256_bytes(b) != f["sha256"] or git_blob_id(b) != f["git_blob"]:
                errs.append(f"{repo}:{p}: file hash differs")

    def span(repo, path, lines, want, what):
        got = lines_text(texts[repo][path], *lines)
        if got != want:
            errs.append(f"{repo}:{path}:{lines}: {what} text differs")

    for s in doc["sources"].values():
        repo = s["repo"]
        if "path" in s:
            p = s["path"]
            span(repo, p, s["definition_lines"], s["definition_text"], "definition")
            span(repo, p, s["struct_lines"], s["struct_text"], "struct")
            span(repo, p, s["constructor"]["lines"], s["constructor"]["text"], "constructor")
            for k, v in s.get("builder", {}).items():
                span(repo, p, v["lines"], v["text"], k)
            for n in s.get("source_notes", []):
                span(repo, p, [n["line"], n["line"]], n["text"], "note")
            tsets = [s["tables"]] if s["status"] == "HARVESTED" else [c["tables"] for c in s.get("candidates", [])]
            for tables in tsets:
                for name, tb in tables.items():
                    if tb["source_text"] is not None:
                        span(repo, p, tb["lines"], tb["source_text"], name)
                    for _, e in all_entries({name: tb}):
                        if e["expr"] not in lines_text(texts[repo][p], e["line"], e["line"]):
                            errs.append(f"{repo}:{p}:{e['line']}: entry {e['expr']!r} not on its line")
        for e in s.get("evidence", []):
            span(repo, e["path"], e["lines"], e["text"], "evidence")
    return errs


def main(argv=None):
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    ap.add_argument("--clones", default=DEFAULT_CLONES)
    a = ap.parse_args(argv)
    if not os.path.isdir(a.clones):
        raise SystemExit(f"clone directory {a.clones} not found")
    if a.write:
        doc = harvest(a.clones)
        OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
        OUT_JSON.write_text(dump(doc), encoding="utf-8")
        OUT_MD.write_text(render_md(doc), encoding="utf-8")
        print(json.dumps(doc["counts"], indent=1, ensure_ascii=False))
        return 0
    committed = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    errs = check_spans(committed, a.clones)
    doc = harvest(a.clones)
    if dump(doc) != OUT_JSON.read_text(encoding="utf-8"):
        errs.append("re-harvest differs from the committed HARVEST.json")
    if render_md(doc) != OUT_MD.read_text(encoding="utf-8"):
        errs.append("re-rendered HARVEST.md differs from the committed one")
    for e in errs:
        print("FAIL", e, file=sys.stderr)
    if errs:
        return 1
    print(f"check ok: {len(committed['keys'])} keys, {len(committed['sources'])} sources re-extracted")
    return 0


if __name__ == "__main__":
    sys.exit(main())
