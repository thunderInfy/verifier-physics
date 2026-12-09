"""IMEX stage 2: the reader inputs, built from the coefficient harvest (out/HARVEST.json). No reader is run here.

    uv run python benchmark/imex_s2/make_inputs.py --write    # writes out/INPUTS.json and out/INPUTS.md
    uv run python benchmark/imex_s2/make_inputs.py --check    # rebuilds both and requires them byte-identical

GOVERNING TEXT. benchmark/prereg/20261209T170555Z-imex-s2-addendum-c.md (the literal-variable description language),
with the stage 2 entry 20261209T105719Z-imex-stage2.md (d), the predictions entry 20261209T141930Z-prereg-imex-s2-
predictions.md (case letters R / D / S) and addendum (b) (what reading (b) reads). This script turns harvested
expression strings into inputs; it computes no order condition, no box, no identification and no verdict, and it
imports nothing from physverify.

PER KEY (the 59 graded keys, in HARVEST.json order), by the harvested class:
  R  every entry an integer / rational expression. Input "exact": each entry the exact rational it writes (addendum
     (c)(1): `/` is exact division whatever Julia does at run time), as a Fraction string. Input "literal": the same
     entries, no literal variable (n = 0). Runs: the exact path, and reading (a) (addendum (b)(1): R entries go
     through the exact reading and reading (a), never (b)). The count of entries whose `/` runs in Float64 (HARVEST
     flag julia_float_division) is given per key, per source (entries written, defaults not counted again) and in total.
  S  a closed form in one square root (every S table here uses exactly one of sqrt 2, sqrt 3). Input "exact": the
     field Q(sqrt k) as stage 1 passes it to physverify (monic minimal polynomial x^2 - k low -> high, an isolating
     interval with rational ends), every entry as its power-basis coordinates [a, b] (a + b sqrt k) or a rational
     string; the coordinates come from the harvest's sympy form, rationalised by sympy and checked exactly
     (minimal polynomial of the difference is x). Runs: the exact path only, never (a) / (b) (the predictions entry
     (b): case S is read exactly as an algebraic number).
  D  any decimal literal. Input "literal" (addendum (c)(3)): `literals` = {variable: printed string}; every entry an
     expression over the variables, integers and exact `/`. Runs: readings (a) and (b).
       * A name bound once to a bare decimal literal (`γ = 0.4358665215084590`) is ONE variable, named as in the
         source, wherever the name is used.
       * Every other binding is DERIVED and inlined, in parentheses, recursively (`a43 = a42` becomes a42, `b1 = ...`
         its expression); the inlined bindings are listed per key.
       * An unnamed decimal literal is one variable per SOURCE OCCURRENCE. An occurrence in a table entry is named
         by the entry's position (A_I_5_1 for A_I[5][1]; with several literals in one entry A_I_5_1__2, ...). A b
         taken from the constructor default b = A[end, :] repeats the last row's expressions, not new occurrences, so
         it uses the last row's variables (HARVEST origin "default"). Identical strings at different occurrences are
         NOT tied. An unnamed literal inside a derived binding is one occurrence wherever the binding is used, named
         <binding>__<k>.
       * Julia syntax is rewritten to the readers' language: `^` stays (both parsers read it), juxtaposition `2γ` is
         the product, bound tighter than * and / and looser than ^ (Julia's rule: 1 / 2γ = 1/(2γ), 2γ^2 = 2(γ^2)),
         written `(2*γ)`. A square root in a D entry is refused (no such entry exists in the harvest).
       * R entries of a D table are written as their exact rational.
       * A whole entry that is a decimal zero on or above the diagonal of A_E or A_I is a structural zero (impl
         notes (4)): its printed text is passed as it is (both readers read it as an exact 0), not as a variable.
         (A b copied by the default b = A[end, :] then carries that text into b, where the readers' own rule makes it
         an inline variable; no harvested table has this case.)
  X  (UNRESOLVED with no table: mberto79/XCALibre.jl #0) no input; the runner records route "refused" (addendum (c)(4):
     an unpredicted refusal).
  ARK2GKC (#18, #73; UNRESOLVED in the harvest with two candidates) is built from the candidate
     `paper_version = false`, the shipped default (addendum (c)(2)); the `paper_version = true` table is not read.

LIMIT and OUT keys are listed with their reason and no input (not read).

PER-KEY COUNTS (for the report): literal variables named / unnamed, inlined bindings, decimal literals with fewer
than 5 significant digits (D <= 4: no candidate is admissible for (b), addendum (b)(3)) and those that read as zero,
and entries that DIVIDE by an expression containing a variable (rational-function entries).

JULIA FLOAT64 `/` IN R ENTRIES, two numbers (addendum (c)(1) reads every `/` as exact division; these only count
where Julia's run-time value differs in kind):
  table entries     R entries flagged julia_float_division, written in the source (b = A[end, :] defaults not
                    counted again), each source once. A written expression used in two entries counts twice here.
  source `/`        the written `/` operators those entries evaluate, each counted once: the IMKGTableau beta tuple
                    feeds column 1 of both A_E and A_I (one written `/`, two entries), and a binding (ARK2GKC's
                    `a32 = 1 / 2`) is one written `/` however many entries use it.

SOURCE PROVENANCE. Every source file the harvest read (HARVEST.json "repos": repository, record commit, path) is read
again here AS OF THE RECORD COMMIT (`git -C <clone> show <commit>:<path>`, never the clone's working tree or HEAD), and
INPUTS.json records per file the repository, record commit, path, git blob id and sha256 of the bytes read; each key
names its source file(s). The bytes must hash to what HARVEST.json recorded, or the build stops. Without the clones
(CI) the recorded hashes are taken from HARVEST.json unverified, which gives the same file; `--write` requires them.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
HARVEST = HERE / "out" / "HARVEST.json"
OUT_JSON = HERE / "out" / "INPUTS.json"
OUT_MD = HERE / "out" / "INPUTS.md"
SCHEMA = "imex_s2/inputs v1"
PREDICTIONS = "benchmark/prereg/20261209T141930Z-prereg-imex-s2-predictions.md"
ADDENDUM_C = "benchmark/prereg/20261209T170555Z-imex-s2-addendum-c.md"
ARK2GKC_DEFAULT = "paper_version = false"
DEFAULT_CLONES = os.environ.get("IMEX_S2_CLONES", "/home/quetictech/office-persist/imex_s2_clones")
TABLES = ("A_E", "b_E", "A_I", "b_I")
SIDE_TABLE = {"A_E": "A_E", "b_E": "A_E", "A_I": "A_I", "b_I": "A_I"}
# Q(sqrt k): monic minimal polynomial low -> high and an isolating interval (rational ends, irk's (lo, hi])
FIELDS = {2: {"m": ["-2", "0", "1"], "interval": ["141/100", "71/50"]},
          3: {"m": ["-3", "0", "1"], "interval": ["173/100", "87/50"]}}

DECIMAL = re.compile(r"\d+\.\d*(?:[eE][+-]?\d+)?|\d*\.\d+(?:[eE][+-]?\d+)?|\d+[eE][+-]?\d+")
TOKEN = re.compile(r"\s+|(?P<num>\d+\.\d*(?:[eE][+-]?\d+)?|\d*\.\d+(?:[eE][+-]?\d+)?|\d+[eE][+-]?\d+|\d+)"
                   r"|(?P<name>[^\W\d]\w*)|(?P<op>//|[-+*/^(),])")


class InputError(ValueError):
    pass


# ---------------------------------------------------------------- Julia expression text -> reader text

def tokens(text: str) -> list[tuple[str, str, bool]]:
    """(kind, text, space_before) tokens of a Julia arithmetic expression; kind in num, dec, name, op."""
    out, pos, space = [], 0, False
    while pos < len(text):
        m = TOKEN.match(text, pos)
        if not m or m.end() == pos:
            raise InputError(f"{text!r}: cannot read at {text[pos:]!r}")
        pos = m.end()
        if m.lastgroup is None:
            space = True
            continue
        kind = m.lastgroup
        if kind == "num" and DECIMAL.fullmatch(m.group()):
            kind = "dec"
        out.append((kind, m.group(), space))
        space = False
    return out


def _primary_end(toks, k):
    """Index after the primary starting at toks[k] (a name, a number or a parenthesised group), with any ^ power."""
    if toks[k][1] == "(":
        depth = 0
        for j in range(k, len(toks)):
            depth += toks[j][1] == "("
            depth -= toks[j][1] == ")"
            if depth == 0:
                end = j + 1
                break
        else:
            raise InputError("unbalanced parentheses")
    elif toks[k][0] in ("name", "num", "dec"):
        end = k + 1
    else:
        raise InputError(f"no primary at {toks[k][1]!r}")
    while end < len(toks) and toks[end][1] == "^":           # x^2, x^-1 is not used; x^(n) is a group
        end += 1
        if end < len(toks) and toks[end][1] in "+-":
            end += 1
        end = _primary_end(toks, end)
    return end


def juxtapose(toks):
    """Julia's numeric-literal juxtaposition `2γ`, `2(x)`: a number token directly followed (no space) by a name or
    '(' is the product, grouped as one factor: [(, 2, *, γ, )]. Applied left to right, recursively in the factor."""
    out, k = [], 0
    while k < len(toks):
        t = toks[k]
        nxt = toks[k + 1] if k + 1 < len(toks) else None
        if t[0] in ("num", "dec") and nxt is not None and not nxt[2] and (nxt[0] == "name" or nxt[1] == "("):
            end = _primary_end(toks, k + 1)
            out += [("op", "(", t[2]), t, ("op", "*", False)] + juxtapose(toks[k + 1:end]) + [("op", ")", False)]
            k = end
            continue
        out.append(t)
        k += 1
    return out


class Builder:
    """The literal-variable form of one D (or R) table: variables, entry texts, inlined bindings."""

    def __init__(self, bindings: list[dict]):
        self.literal_names: dict[str, str] = {}       # name -> printed literal (named once)
        self.derived: dict[str, str] = {}             # name -> source expression
        for b in bindings:
            name, expr = b["name"], b["expr"].strip()
            if "ternary" in b:
                raise InputError(f"binding {name} is a ternary (choose a candidate first)")
            if DECIMAL.fullmatch(expr):
                self.literal_names[name] = expr
            else:
                self.derived[name] = expr
        self.variables: dict[str, dict] = {}          # variable -> {text, named, source}
        self.inlined: list[dict] = []                 # derived bindings used, in first-use order
        self._binding_cache: dict[str, list] = {}

    def _var(self, name, text, named, source):
        if name in self.variables:
            if self.variables[name]["text"] != text:
                raise InputError(f"variable {name} bound to two literals")
        else:
            self.variables[name] = {"text": text, "named": named, "source": source}
        return ("name", name, True)

    def _expand(self, toks, owner: str, stack=()):
        """Token list with names resolved: literal names kept, derived names inlined, unnamed literals named."""
        out, count = [], 0
        for kind, text, space in toks:
            if kind == "dec":
                count += 1
                out.append(self._var(f"{owner}__{count}" if owner.startswith("@") else f"{owner}#{count}", text,
                                     False, owner))
            elif kind == "name":
                if text in self.literal_names:
                    out.append(self._var(text, self.literal_names[text], True, f"binding {text}"))
                elif text in self.derived:
                    if text in stack:
                        raise InputError(f"binding {text} refers to itself")
                    if text not in self._binding_cache:
                        self.inlined.append({"name": text, "expr": self.derived[text]})
                        inner = juxtapose(tokens(self.derived[text]))
                        self._binding_cache[text] = self._expand(inner, "@" + text, stack + (text,))
                    out += [("op", "(", space)] + self._binding_cache[text] + [("op", ")", False)]
                else:
                    raise InputError(f"unknown name {text!r} (not a binding of this table)")
            else:
                out.append((kind, text, space))
        return out

    def entry(self, expr: str, owner: str) -> str:
        if "√" in expr or "sqrt" in expr:
            raise InputError(f"{owner}: a square root in a decimal table")
        toks = self._expand(juxtapose(tokens(expr)), owner)
        return render(toks)


def render(toks) -> str:
    s = ""
    for kind, text, _space in toks:
        if kind == "name" and s and s[-1].isalnum():
            s += " "
        s += text
    return s


def _ident(name: str, several: bool) -> str:
    """The identifier of a provisional unnamed-literal name: A_I[5][1]#1 -> A_I_5_1 (A_I_5_1__k when the entry has
    several), @b1__1 -> b1__1."""
    if name.startswith("@"):
        return name[1:]
    m = re.fullmatch(r"(A|b)_([EI])\[(\d+)\](?:\[(\d+)\])?#(\d+)", name)
    if not m:
        raise InputError(f"cannot name {name!r}")
    a, side, i, j, k = m.groups()
    base = f"{a}_{side}_{i}" + (f"_{j}" if j else "")
    return base + (f"__{k}" if several else "")


# ---------------------------------------------------------------- one table

def _flat(entries):
    return [e for r in entries for e in r] if entries and isinstance(entries[0], list) else list(entries)


def _shape(entries):
    return "matrix" if entries and isinstance(entries[0], list) else "vector"


def _positions(table: str, entries):
    if _shape(entries) == "matrix":
        return [(f"{table}[{i + 1}][{j + 1}]", i, j) for i, r in enumerate(entries) for j in range(len(r))]
    return [(f"{table}[{i + 1}]", i, None) for i in range(len(entries))]


class Surd:
    """a + b sqrt k, a and b Fractions (k a non-square positive integer, or b = 0 with k None): exact arithmetic."""

    def __init__(self, a, b=0, k=None):
        self.a, self.b, self.k = Fraction(a), Fraction(b), k

    def _k(self, o):
        if self.k and o.k and self.k != o.k:
            raise InputError(f"sqrt {self.k} and sqrt {o.k} in one entry")
        return self.k or o.k

    def __add__(self, o):
        return Surd(self.a + o.a, self.b + o.b, self._k(o))

    def __sub__(self, o):
        return Surd(self.a - o.a, self.b - o.b, self._k(o))

    def __neg__(self):
        return Surd(-self.a, -self.b, self.k)

    def __mul__(self, o):
        k = self._k(o)
        return Surd(self.a * o.a + (self.b * o.b * k if k else 0), self.a * o.b + self.b * o.a, k)

    def inv(self):
        k = self.k
        nrm = self.a * self.a - (self.b * self.b * k if k else 0)      # nonzero: sqrt k is irrational
        if nrm == 0:
            raise InputError("division by zero")
        return Surd(self.a / nrm, -self.b / nrm, k)

    def __truediv__(self, o):
        return self * o.inv()


def surd_eval(text: str) -> Surd:
    """Exact value of a harvest "sympy" form: integers, + - * / **, sqrt(k), parentheses (Python syntax)."""
    import ast

    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, int) and not isinstance(n.value, bool):
            return Surd(n.value)
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
            return -ev(n.operand) if isinstance(n.op, ast.USub) else ev(n.operand)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "sqrt" and len(n.args) == 1 \
                and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, int):
            k = n.args[0].value
            r = int(k ** 0.5)
            while r * r > k:
                r -= 1
            while (r + 1) * (r + 1) <= k:
                r += 1
            return Surd(r) if r * r == k else Surd(0, 1, k)
        if isinstance(n, ast.BinOp):
            if isinstance(n.op, ast.Pow):
                if not (isinstance(n.right, ast.Constant) and isinstance(n.right.value, int) and n.right.value >= 0):
                    raise InputError(f"{text!r}: only non-negative integer powers")
                out, base = Surd(1), ev(n.left)
                for _ in range(n.right.value):
                    out = out * base
                return out
            ops = {ast.Add: Surd.__add__, ast.Sub: Surd.__sub__, ast.Mult: Surd.__mul__, ast.Div: Surd.__truediv__,
                   ast.FloorDiv: Surd.__truediv__}
            if type(n.op) in ops:
                return ops[type(n.op)](ev(n.left), ev(n.right))
        raise InputError(f"{text!r}: unsupported")

    return ev(ast.parse(text, mode="eval"))


def _rational(sym: str) -> Fraction:
    v = surd_eval(sym)
    if v.b != 0:
        raise InputError(f"{sym!r} is not a rational")
    return v.a


def _surd(sym: str, k: int):
    """(a, b) with the entry = a + b sqrt k, exactly."""
    v = surd_eval(sym)
    if v.b != 0 and v.k != k:
        raise InputError(f"{sym!r} is not in Q(sqrt {k})")
    return v.a, v.b


def exact_tables(tables: dict, k: int | None) -> dict:
    """R / S tables -> {A_E, b_E, A_I, b_I} as irk entries: a rational string, or [a, b] power-basis coordinates."""
    out = {}
    for t in TABLES:
        ents = tables[t]["entries"]
        vals = []
        for e in _flat(ents):
            if e["class"] not in ("R", "S"):
                raise InputError(f"{t}: class {e['class']} entry in an exact table")
            if k is None:
                vals.append(str(_rational(e["sympy"])))
            else:
                a, b = _surd(e["sympy"], k)
                vals.append(str(a) if b == 0 else [str(a), str(b)])
        out[t] = _reshape(vals, ents)
    return out


def _reshape(vals, ents):
    if _shape(ents) == "vector":
        return vals
    n = len(ents[0])
    return [vals[i * n:(i + 1) * n] for i in range(len(ents))]


def literal_tables(tables: dict, bindings: list[dict]) -> dict:
    """D (or R) tables -> the literal-variable form of addendum (c)(3)."""
    B = Builder(bindings)
    texts: dict[str, str] = {}
    default_of: dict[str, str] = {}
    for t in TABLES:
        ents = tables[t]["entries"]
        flat = _flat(ents)
        for (pos, i, j), e in zip(_positions(t, ents), flat):
            if e.get("origin") == "default":
                # b = A[end, :]: the last row's expression, the same source occurrences
                s = len(flat)
                default_of[pos] = f"{SIDE_TABLE[t]}[{s}][{i + 1}]"
                continue
            if e["class"] in ("R",) and "sympy" in e:
                texts[pos] = str(_rational(e["sympy"]))
            elif e["class"] == "D" and j is not None and j >= i and DECIMAL.fullmatch(e["expr"].strip()) \
                    and Fraction(e["expr"].strip()) == 0:
                # impl notes (4): a decimal zero on or above the diagonal of A_E or A_I is a structural zero; its
                # printed text goes to the readers unchanged (both read it as an exact 0), never as a variable
                texts[pos] = e["expr"].strip()
            elif e["class"] == "D":
                texts[pos] = B.entry(e["expr"], pos)
            else:
                raise InputError(f"{pos}: class {e['class']} entry in a decimal table")
    for pos, src in default_of.items():
        texts[pos] = texts[src]
    # identifiers for the unnamed occurrences
    per_owner: dict[str, int] = {}
    for v in B.variables:
        if not B.variables[v]["named"]:
            owner = v.rsplit("#", 1)[0] if "#" in v else v.rsplit("__", 1)[0]
            per_owner[owner] = per_owner.get(owner, 0) + 1
    rename = {}
    for v, info in B.variables.items():
        if info["named"]:
            rename[v] = v
        else:
            owner = v.rsplit("#", 1)[0] if "#" in v else v.rsplit("__", 1)[0]
            rename[v] = _ident(v, per_owner[owner] > 1)
    if len(set(rename.values())) != len(rename):
        raise InputError("two variables got one name")
    clash = set(rename.values()) & set(B.derived)
    if clash:
        raise InputError(f"variable names clash with bindings: {sorted(clash)}")

    def sub(text):
        for old in sorted(rename, key=len, reverse=True):
            if old != rename[old]:
                text = text.replace(old, rename[old])
        return text
    texts = {p: sub(x) for p, x in texts.items()}
    # variables in table order (A_E row-major, b_E, A_I, b_I), the readers' order
    order = []
    for t in TABLES:
        for pos, _i, _j in _positions(t, tables[t]["entries"]):
            for name in re.findall(r"[^\W\d]\w*", texts[pos]):
                if name in rename.values() and name not in order:
                    order.append(name)
    inv = {rename[v]: v for v in rename}
    variables = [{"name": n, "text": B.variables[inv[n]]["text"], "named": B.variables[inv[n]]["named"],
                  "source": ("binding " + n) if B.variables[inv[n]]["named"] else
                  (inv[n].rsplit("#", 1)[0] if "#" in inv[n] else "binding " + inv[n][1:].rsplit("__", 1)[0])}
                 for n in order]
    unused = [rename[v] for v in B.variables if rename[v] not in order]
    if unused:
        raise InputError(f"variables not used by any entry: {unused}")
    out = {"literals": {v["name"]: v["text"] for v in variables}, "variables": variables,
           "inlined": B.inlined}
    for t in TABLES:
        ents = tables[t]["entries"]
        out[t] = _reshape([texts[pos] for pos, _i, _j in _positions(t, ents)], ents)
    return out


# ---------------------------------------------------------------- counts on a literal form

def significant_digits(text: str) -> int:
    s = text.strip().lstrip("+-")
    mant = re.split(r"[eE]", s)[0]
    return len(mant.replace(".", "").lstrip("0"))


def divides_by_variable(text: str, names) -> bool:
    """Is a variable inside the right operand of a `/` (or `//`) of the entry text? (syntactic; such an entry is a
    rational function of the variables, not a polynomial)."""
    import ast
    tree = ast.parse(text.replace("^", "**"), mode="eval")
    names = set(names)
    for n in ast.walk(tree):
        if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Div, ast.FloorDiv)):
            if any(isinstance(x, ast.Name) and x.id in names for x in ast.walk(n.right)):
                return True
    return False


def literal_counts(lit: dict) -> dict:
    vs = lit["variables"]
    names = [v["name"] for v in vs]
    rf = [f"{t}{_idx(i)}" for t in TABLES for i, x in _enum(lit[t]) if names and divides_by_variable(x, names)]
    return {"n_literals": len(vs), "named": sum(v["named"] for v in vs), "unnamed": sum(not v["named"] for v in vs),
            "inlined_bindings": len(lit["inlined"]),
            "short_literals": [v["name"] for v in vs if significant_digits(v["text"]) <= 4],
            "zero_literals": [v["name"] for v in vs if Fraction(v["text"]) == 0],
            "rational_function_entries": rf}


def _enum(x):
    if x and isinstance(x[0], list):
        return [((i, j), e) for i, r in enumerate(x) for j, e in enumerate(r)]
    return [((i,), e) for i, e in enumerate(x)]


def _idx(i):
    return "".join(f"[{k + 1}]" for k in i)


# ---------------------------------------------------------------- the whole file

def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def float_division(tables: dict, written_only: bool) -> int:
    return sum(1 for t in TABLES for e in _flat(tables[t]["entries"])
               if e["class"] == "R" and e.get("julia_float_division")
               and not (written_only and e.get("origin") == "default"))


SLASH = re.compile(r"(?<!/)/(?!/)")          # Julia `/` (not the Rational constructor `//`)
NAME = re.compile(r"[^\W\d]\w*")


def float_division_sites(tables: dict, bindings: dict[str, str]) -> list[str]:
    """The written `/` operators that the source's Float64-division R entries evaluate (defaults excluded), each once.

    A site is named by where it is written: an IMKGTableau argument element (`IMKGTableau beta[2]@596#1`: one element
    of the tuple, used by A_E and A_I alike), a binding (`binding a32#1`, however many entries use it), or otherwise
    the entry's own table position (`A_E[3][1]#1`). Every flagged entry must contain at least one site, and where the
    harvest gives the entry's resolved text, its `/` count must equal the sites found (own text plus bindings)."""
    sites: set[str] = set()

    def of_bindings(text: str, seen: tuple = ()) -> set[str]:
        out = set()
        for nm in NAME.findall(text):
            if nm in bindings and nm not in seen:
                out |= {f"binding {nm}#{k + 1}" for k in range(len(SLASH.findall(bindings[nm])))}
                out |= of_bindings(bindings[nm], seen + (nm,))
        return out

    for t in TABLES:
        ents = tables[t]["entries"]
        for (pos, _i, _j), e in zip(_positions(t, ents), _flat(ents)):
            if e["class"] != "R" or not e.get("julia_float_division") or e.get("origin") == "default":
                continue
            origin = e.get("origin") or ""
            where = f"{origin}@{e['line']}" if origin.startswith("IMKGTableau") else pos
            mine = {f"{where}#{k + 1}" for k in range(len(SLASH.findall(e["expr"])))} | of_bindings(e["expr"])
            if not mine:
                raise InputError(f"{pos}: flagged julia_float_division, no `/` found in {e['expr']!r} or its bindings")
            if "resolved" in e and len(mine) != len(SLASH.findall(e["resolved"])):
                raise InputError(f"{pos}: {len(mine)} `/` sites, resolved text {e['resolved']!r} has another count")
            sites |= mine
    return sorted(sites)


# ---------------------------------------------------------------- source provenance

def _git_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def read_at_commit(clones: str, repo: str, commit: str, path: str) -> bytes:
    """The bytes of `path` as of `commit` in the clone of `repo` (never the working tree or HEAD)."""
    clone = os.path.join(clones, repo.replace("/", "__"))
    r = subprocess.run(["git", "-C", clone, "show", f"{commit}:{path}"], capture_output=True)
    if r.returncode != 0:
        raise InputError(f"{repo}: cannot read {path} at {commit}: {r.stderr.decode(errors='replace').strip()}")
    return r.stdout


def provenance(harvest: dict, clones: str | None) -> list[dict]:
    """Per source file of the harvest: repository, record commit, path, git blob and sha256 of the bytes read at the
    record commit. With `clones` the bytes are read and must match HARVEST.json; without, HARVEST.json's record."""
    out = []
    for repo, meta in sorted(harvest["repos"].items()):
        for path, rec in sorted(meta["files"].items()):
            row = {"repo": repo, "record_commit": meta["record_commit"], "path": path,
                   "git_blob": rec["git_blob"], "sha256": rec["sha256"]}
            if clones is not None:
                data = read_at_commit(clones, repo, meta["record_commit"], path)
                got = {"git_blob": _git_blob(data), "sha256": hashlib.sha256(data).hexdigest()}
                if got != {"git_blob": rec["git_blob"], "sha256": rec["sha256"]}:
                    raise InputError(f"{repo}:{path} at {meta['record_commit']}: bytes {got} differ from "
                                     f"HARVEST.json {rec}")
            out.append(row)
    return out


def source_files(src: dict) -> list[str]:
    """The files a harvested source was read from: its table's path, or the paths its evidence quotes."""
    if src.get("path"):
        return [src["path"]]
    return sorted({e["path"] for e in src.get("evidence", [])})


def surd_of(tables: dict) -> int | None:
    ks = {int(k) for t in TABLES for e in _flat(tables[t]["entries"]) if e["class"] == "S"
          for k in re.findall(r"sqrt\((\d+)\)", e["sympy"])}
    if len(ks) > 1:
        raise InputError(f"several square roots {sorted(ks)} in one table")
    return ks.pop() if ks else None


def key_input(k: dict, src: dict) -> dict:
    base = {"key": k["key"], "repo": k["repo"], "scheme": k["scheme"], "function": k["function"],
            "claim_class": k["claim_class"], "p": k["stated_order"], "source": k["source"],
            "source_files": source_files(src), "harvest_status": k["status"]}
    notes = []
    if k["status"] == "UNRESOLVED" and not src.get("candidates"):
        return {**base, "class": "X", "runs": [], "exact": None, "literal": None, "counts": None,
                "notes": ["no coefficient table in the source (HARVEST UNRESOLVED): an unpredicted refusal "
                          "(addendum (c)(4)); the runner records route 'refused'"],
                "reason": src.get("reason")}
    if k["status"] == "UNRESOLVED":
        cand = [c for c in src["candidates"] if c["label"] == ARK2GKC_DEFAULT]
        if k["scheme"] != "ARK2GKC" or len(cand) != 1:
            raise InputError(f"{k['key']}: UNRESOLVED with candidates, no rule chooses one")
        tables, cls = cand[0]["tables"], cand[0]["class"]
        bindings = [{"name": n, "expr": v} for n, v in cand[0]["binding"].items()]
        notes.append(f"addendum (c)(2): read at the shipped default `{ARK2GKC_DEFAULT}` (binding "
                     + ", ".join(f"{n} = {v}" for n, v in cand[0]["binding"].items())
                     + "); the `paper_version = true` table is not read. Claim text (docstring of ARK2GKC(; "
                       "paper_version = false)) states order 2 for the algorithm and does not cite the paper's "
                       "table alone: no (c)(2) finding")
    else:
        tables, cls, bindings = src["tables"], src["class"], src.get("bindings", [])
    for t in TABLES:
        if t not in tables:
            raise InputError(f"{k['key']}: no {t}")
    extra = [t for t in tables if t not in TABLES]
    if extra:
        notes.append(f"harvested {', '.join(extra)} not used (autonomous form, as reading (a) and imex_order's "
                     "check_c=False)")
    fd = {"r_float_division": float_division(tables, False), "r_float_division_written": float_division(tables, True),
          "r_float_division_source_slashes": len(float_division_sites(
              tables, {b["name"]: b["expr"] for b in bindings if "ternary" not in b}))}
    if cls == "R":
        ex = exact_tables(tables, None)
        lit = literal_tables(tables, bindings)
        return {**base, "class": "R", "runs": ["exact", "a"], "exact": {"field": None, **ex}, "literal": lit,
                "counts": {**literal_counts(lit), **fd}, "notes": notes}
    if cls == "S":
        kk = surd_of(tables)
        ex = exact_tables(tables, kk)
        return {**base, "class": "S", "runs": ["exact"], "exact": {"field": FIELDS[kk], "surd": kk, **ex},
                "literal": None, "counts": fd,
                "notes": notes + [f"exact field Q(sqrt {kk}); never read by (a) or (b)"]}
    if cls == "D":
        lit = literal_tables(tables, bindings)
        return {**base, "class": "D", "runs": ["a", "b"], "exact": None, "literal": lit,
                "counts": {**literal_counts(lit), **fd}, "notes": notes}
    raise InputError(f"{k['key']}: class {cls}")


def build(harvest: dict, harvest_sha: str, clones: str | None = None) -> dict:
    keys = [key_input(k, harvest["sources"][k["source"]]) for k in harvest["keys"]]
    files = provenance(harvest, clones)
    known = {(f["repo"], f["path"]) for f in files}
    for k in keys:
        missing = [p for p in k["source_files"] if (k["repo"], p) not in known]
        if missing:
            raise InputError(f"{k['key']}: source files {missing} not in HARVEST.json repos")
    by_class: dict[str, int] = {}
    for k in keys:
        by_class[k["class"]] = by_class.get(k["class"], 0) + 1
    seen, fd_written, fd_slashes = set(), 0, 0
    for k in keys:
        if k["source"] not in seen and k["counts"]:
            seen.add(k["source"])
            fd_written += k["counts"]["r_float_division_written"]
            fd_slashes += k["counts"]["r_float_division_source_slashes"]
    counts = {"graded_keys": len(keys), "keys_by_class": dict(sorted(by_class.items())),
              "limit_keys": len(harvest["excluded"]["limit"]), "out_keys": len(harvest["excluded"]["out"]),
              "r_float_division_entries_written": fd_written,
              "r_float_division_source_slashes": fd_slashes,
              "r_float_division_entries_per_key_sum": sum((k["counts"] or {}).get("r_float_division", 0)
                                                           for k in keys)}
    return {"schema": SCHEMA,
            "what": "Reader inputs of the 59 graded IMEX stage 2 keys, built by benchmark/imex_s2/make_inputs.py from "
                    "out/HARVEST.json under addendum (c); no reader was run to make this file.",
            "inputs": {"benchmark/imex_s2/out/HARVEST.json": harvest_sha},
            "source_files": files,
            "governing": [ADDENDUM_C, PREDICTIONS],
            "counts": counts, "keys": keys,
            "limit": [{**x, "status": "LIMIT (IMEX order > 3): listed, not read"} for x in harvest["excluded"]["limit"]],
            "out": [{**x, "status": "OUT: listed, not read"} for x in harvest["excluded"]["out"]]}


def _cell(x) -> str:
    return str(x).replace("|", "\\|").replace("\n", " ")


def render_md(doc: dict) -> str:
    c = doc["counts"]
    L = ["# IMEX stage 2: reader inputs", "",
         "Written by `benchmark/imex_s2/make_inputs.py --write` from out/HARVEST.json "
         f"(sha256 {doc['inputs']['benchmark/imex_s2/out/HARVEST.json']}) under addendum (c). No reader was run.", "",
         f"Graded keys: {c['graded_keys']}; by class: "
         + ", ".join(f"{k} {v}" for k, v in c["keys_by_class"].items())
         + f". LIMIT {c['limit_keys']} and OUT {c['out_keys']} keys listed, not read.", "",
         f"Julia Float64 `/` in R entries (addendum (c)(1) reads each as exact division): "
         f"{c['r_float_division_source_slashes']} `/` operators written in the source (each written `/` once, "
         f"however many table entries use it); {c['r_float_division_entries_written']} table entries that evaluate "
         f"one (each source once, b = A[end, :] defaults not counted again; the IMKG342a / IMKG343a beta tuple "
         f"fills A_E and A_I, and ARK2GKC's binding a32 fills two A_E entries); summed over keys (defaults and the "
         f"two keys per scheme counted): {c['r_float_division_entries_per_key_sum']} entries.", "",
         "Source files, read at the record commit (`git show <commit>:<path>`):", "",
         "| repository | record commit | path | git blob | sha256 |", "|---|---|---|---|---|"]
    L += [f"| {f['repo']} | {f['record_commit']} | {f['path']} | {f['git_blob']} | {f['sha256']} |"
          for f in doc["source_files"]]
    L += ["",
         "## Per key", "",
         "| key | scheme | p | class | runs | literals (named / unnamed) | inlined bindings | short (D <= 4) | "
         "zero | rational-function entries | R float `/` | notes |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k in doc["keys"]:
        cn = k["counts"] or {}
        lit = k["literal"] or {}
        L.append("| " + " | ".join(_cell(x) for x in [
            k["key"], k["scheme"], k["p"], k["class"], ", ".join(k["runs"]) or "refused",
            (f"{cn['n_literals']} ({cn['named']} / {cn['unnamed']})" if "n_literals" in cn else "-"),
            (", ".join(b["name"] for b in lit.get("inlined", [])) or "-") if lit else "-",
            len(cn.get("short_literals", [])) if "n_literals" in cn else "-",
            len(cn.get("zero_literals", [])) if "n_literals" in cn else "-",
            len(cn.get("rational_function_entries", [])) if "n_literals" in cn else "-",
            cn.get("r_float_division", "-"), "; ".join(k["notes"])]) + " |")
    L += ["", "## Literal-variable inputs (class D)", ""]
    for k in doc["keys"]:
        if k["class"] != "D":
            continue
        lit = k["literal"]
        L += [f"### {k['key']} {k['scheme']} (IMEX order {k['p']})", "",
              "Variables (reader order):", ""]
        L += [f"- `{v['name']}` = `{v['text']}` ({'named in the source' if v['named'] else 'unnamed, ' + v['source']})"
              for v in lit["variables"]]
        if lit["inlined"]:
            L += ["", "Inlined bindings: " + "; ".join(f"`{b['name']} = {b['expr']}`" for b in lit["inlined"])]
        for t in TABLES:
            L += ["", f"{t}:", ""]
            rows = lit[t] if isinstance(lit[t][0], list) else [lit[t]]
            L += ["- " + " \\| ".join(f"`{x}`" for x in r) for r in rows]
        L.append("")
    L += ["## LIMIT (listed, not read)", ""] + [f"- {x['key']}: stated order {x['stated_order']}" for x in doc["limit"]]
    L += ["", "## OUT (listed, not read)", ""] + [f"- {x['key']}: {x['class']}" for x in doc["out"]]
    return "\n".join(L) + "\n"


def make(harvest_path: Path = HARVEST, clones: str | None = None) -> tuple[str, str]:
    """Both files' text. With `clones`, every source file is read at its record commit and checked against
    HARVEST.json; without, HARVEST.json's recorded hashes are used (the same output when they match)."""
    doc = build(json.loads(harvest_path.read_text(encoding="utf-8")), _sha(harvest_path), clones)
    return json.dumps(doc, indent=1, ensure_ascii=False) + "\n", render_md(doc)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    ap.add_argument("--clones", default=DEFAULT_CLONES)
    a = ap.parse_args(argv)
    have = os.path.isdir(a.clones)
    if a.write and not have:
        raise SystemExit(f"clone directory {a.clones} not found: --write reads every source file at its record commit")
    if not have:
        print(f"no clones at {a.clones}: source hashes taken from HARVEST.json, not re-read")
    js, md = make(clones=a.clones if have else None)
    if a.write:
        OUT_JSON.write_text(js, encoding="utf-8")
        OUT_MD.write_text(md, encoding="utf-8")
        print(f"wrote {OUT_JSON.relative_to(ROOT)} and {OUT_MD.relative_to(ROOT)}")
        return
    ok = OUT_JSON.read_text(encoding="utf-8") == js and OUT_MD.read_text(encoding="utf-8") == md
    print("INPUTS up to date" if ok else "INPUTS differ from a rebuild")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
