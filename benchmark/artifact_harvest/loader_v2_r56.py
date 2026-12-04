"""Round-2 (schema v2) loader with rules R5 and R6 ('loader_v2 r56'): benchmark/artifact_harvest/loader_v2.py, pinned
as 'loader_v2 blind' (it gives the PRIMARY round-2 number), imported and run UNCHANGED, plus two relaxations of
round-1 guards for step code. The SECONDARY round-2 number comes from this module.

    uv run python benchmark/artifact_harvest/loader_v2_r56.py RECORD.json --clones DIR    # one JSON line per artifact

PROVENANCE (not blind). Rules R5 and R6 were designed after seeing round-2 e1/e2/adjudicated outputs
(Fortran-Astrodynamics-Toolkit rk4, pyGIMLi): step code leaves the zero terms of a Shu-Osher row unwritten (SSPRK3's
u2 = 3/4 u + 1/4 u1 + 1/4 dt L(u1) has no dt L(u0) term), which round-1 G8 refuses since no v2 field carries a zero,
and step code may write one term twice (y + h*(f1 + f2 + f2 + f3 + f3 + f4)/6), which round-1 G1 refuses as a
position recorded twice. A number obtained with these rules is the SECONDARY number and must be labelled so.

THE R-TABLE. R1-R4 are loader_v2's (its docstring, unchanged). This module adds:
  R5 G8 (no defaulting), step-code SHU-OSHER artifacts only (`step_code` true, form shu_osher; Butcher step code and
     every table keep G8 unchanged). A position alpha[i][k] / beta[i][k] (k < i) with no entry is 0, INTENDED, only
     if stage i's update statement is FULLY COVERED (below); the position is then recorded in the item's provenance
     as `absent_zero` (and in the result's `absent_zero` list, which the report counts). Never a zero without
     coverage: a stage with an absent position whose coverage fails keeps the round-1 G8 refusal (row incomplete),
     with the stage's coverage cause as the cause:
       step_coverage_unparsed  the statement cannot be delimited or read (see STATEMENT), or a claim cannot be placed;
       step_term_unclaimed     an occurrence in the right-hand side is claimed by no entry (file:line:col of the
                               first one);
       step_operand_mismatch   a claimed term's operand is not the u_k of the entry's position (see OPERANDS).
  R6 G1 "position recorded twice", step code (either form). Two or more entries at one position are SUMMED (exact,
     Val addition of loader_v2's typing of each entry alone) only if (i) step_code is true; (ii) each cites a
     DISTINCT occurrence: pairwise either on different lines or both with factor_source items whose column spans
     are disjoint (an entry with no column, i.e. a text-only or implicit-unit entry, is distinct from another only
     by its line); all of them lie in ONE delimited statement (STATEMENT; for Shu-Osher the statement of stage i);
     they agree in their divisor object and in having or not having implicit_unit (loader_v2 keys both by
     position); (iii) every one passes its own guards (every guard runs on every entry as before, so any failure
     refuses the artifact). Otherwise the round-1 refusal stays. Provenance lists the summed entries (`summed`).
     Stated tightening: alpha entries with implicit_unit are not in loader_v2's v1 view, so round-1 G1 never sees
     two of them at one position (loader_v2 keeps the last one's value); here such a pair that fails R6 gets the G1
     problem "position recorded twice" added.
  Nothing else is relaxed: every other round-1 and v2 guard runs as in loader_v2, on the same inputs.

HOW IT WRAPS (no copy of loader_v2's logic). evaluate_artifact runs loader_v2.evaluate_artifact with three of its
module globals swapped for the duration of the call: `LO` (round-1 loader.py) by a proxy whose evaluate_artifact
returns round-1's result with only (a) the G1 problems "<entry> (<pos>): position recorded twice" of R6-approved
positions removed (or the R6 tightening's problem added) and (b) the G8 `missing` positions that R5 made absent_zero
removed; `type_entries` by one that types each R6-approved entry alone (loader_v2's own type_entries) and sums, and
adds the absent_zero positions as exact 0. The result's `v1_guards`, `v1_row`, `v1_causes` stay round-1's own. An
artifact to which neither rule applies goes through loader_v2.evaluate_artifact unswapped: identical result.

STATEMENT (the stage's update expression, mechanical). Code view = loader_v2's (comments and strings blanked); an
inactive artifact is not parsed (step_coverage_unparsed). Lines: the entries of the stage (all in one file); the
first of them must hold the assignment: exactly one top-level '=' (also Julia '.='; not '==', '<=', '>=', '!=',
'=>', ':='; an augmented '+=' etc. accumulates over statements: unparsed), a target that is a name (dotted, '%',
'->') with optional subscripts (a C/Julia declaration word before it allowed: const double float auto local
static register long real). The statement runs to the end of the first line (>= the last entry line) where the
bracket depth is 0 and the line does not end in a continuation ('\\', '&', a binary operator, ',', '(' or '='); C:
to the first top-level ';'. Unparsed if: the line before ends in such a continuation or the first line starts with
'&'; the next line starts with '&' or a binary operator; a top-level ';' is followed by more code (two
statements); brackets do not balance; a C line in it is a preprocessor line or ends in '\\' (macro); the statement
lies in the body of a loop whose loop variable occurs in it (python: enclosing 'for' by indentation; fortran: 'do'
stack; julia: block stack; c: '{' headers and brace-less 'for'/'while'; a 'while' loop has no variable and is not
refused: the time loop around a step is usually one); the statement is more than 50 lines.

CLAIMS. Each entry of the stage claims one span of the right-hand side (RHS):
  - implicit_unit (alpha or beta): an occurrence of its operand, token-aligned, in additive context (RHS start, '+'
    or a plain '(' before it; RHS end, '+', '-', ')' or ';' after it), holding no top-level '+'/'-'. The entries
    with one (line, operand) must match exactly as many such occurrences.
  - a beta with factors: each non-null factor_source item must be a whole number token; its '*'-chain (through
    '*', '/', '.*', './', '**', '^', '.^' and atoms: numbers, names with call/subscript brackets, bracket groups)
    is the claim; all factors of the entry give the same chain.
  - any other entry with a literal text (an alpha "3", a beta without factors): the '*'-chains of the occurrences
    of its text (token sequence) on its line in the RHS that are not a factor_source token, not the divisor and not
    inside a call or subscript; the entries with one (line, text) must match exactly as many occurrences.
  - via_name, computed or outside entries, and a factor "1" with neither a column nor implicit_unit: unparsed.
  A claim inside a call's arguments or a subscript, or a chain through a bracket group holding a top-level '+' or
  '-' (a literal multiplying several terms, e.g. 0.5*(u + u1 + dt*L(u1))), is unparsed. Two entries claiming one
  token: unparsed. ('+' and '-' include Julia's broadcast '.+' and '.-' throughout.)
COVERAGE. Every token of the RHS is claimed by exactly one entry, or is the '/' and literal of a divisor of the
stage's entries (loader_v2.divisor_occurrence), or is '+', a plain bracket, or a final ';'. Any other token (a name,
a call, a literal, '-', '*', ...) is unclaimed: step_term_unclaimed at its file:line:col. This contains the brief's
rule (every occurrence of a stage-state operand name and every right-hand-side call must be claimed) and is
stricter: an identifier that is neither (e.g. a name holding a stored RHS value) must be claimed too.
OPERANDS (stated addition, beyond the brief: an entry recorded at the wrong k with the right term would otherwise make
the true position an absent zero). Checked for every entry of a stage that has an absent position. A name (subscripts
dropped; Fortran lower-cased) on stage i's statement holds what its LAST binding (a code-view line starting with the
name, optional subscripts and '=' / '.=', a declaration word allowed) on the lines from the artifact's first line up
to the statement gives: a binding inside stage k's statement (k < i) -> u_k; one on a line rhs_calls cites with a
single k -> L(u_k); no binding there and the name is u_0 (the one name of alpha[1][0]'s claim) -> u_0; else nothing.
An alpha[i][k] claim must hold exactly one name, holding u_k. A beta[i][k] claim's names and its calls' whole
arguments together must give exactly {L(u_k)} (a call argument holding u_k' gives L(u_k'); a name holding u_k' in a
beta term gives u_k', which never matches). Otherwise step_operand_mismatch. (pyGIMLi rebinds: `k2 =
explicitRHS(k1, t)` then `k2 = (3*u + k1 + dt*k2)/4`: the k2 of that right-hand side is L(u_1), the k1 is u_1.)

Results carry `r56`: per stage the coverage status, cause, where and absent positions; per repeated position R6's
decision and reason. `relaxed` gains {"id": "R5", ...} / {"id": "R6", ...} when they apply.
"""

from __future__ import annotations

import argparse
import contextlib
import copy
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
for _p in (str(ROOT), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import loader as LO                                       # noqa: E402
import loader_v2 as L2                                    # noqa: E402
from physverify import rk_round2 as RR                    # noqa: E402

UNCLAIMED, UNPARSED, MISMATCH = "step_term_unclaimed", "step_coverage_unparsed", "step_operand_mismatch"
R56_CAUSES = (UNCLAIMED, UNPARSED, MISMATCH)
TWICE = "position recorded twice"
_TWICE_PROBLEM = re.compile(r"entry \d+ \((.*)\): " + re.escape(TWICE))         # loader.artifact_schema's wording
MAX_LINES = 50
# a record field of the wrong shape met while planning (loader_v2's own guards refuse it): the rule is not applied
_MALFORMED = (KeyError, TypeError, ValueError, IndexError, AttributeError)

RULES = (
    {"id": "R5", "guard": "G8", "fields": ["(none: absent step-code term)"],
     "reason": "Shu-Osher step code: a position with no entry is 0 INTENDED only when every token of its stage's "
               "update statement is claimed by exactly one entry (or is a divisor, '+' or a bracket) and every "
               "claimed term's operand is the u_k of its position; else G8 stays, cause step_term_unclaimed / "
               "step_coverage_unparsed / step_operand_mismatch"},
    {"id": "R6", "guard": "G1 (position recorded twice)", "fields": ["factor_source (columns)", "line"],
     "reason": "step code: entries at one position citing distinct occurrences (different lines or disjoint "
               "factor_source columns) in one statement, with the same divisor and implicit_unit presence, are "
               "summed"},
)
DESIGNED_AFTER = ("rules R5/R6 were designed after seeing round-2 e1/e2/adjudicated outputs "
                  "(Fortran-Astrodynamics-Toolkit rk4, pyGIMLi)")

_ORIG_EVAL = L2.evaluate_artifact
_ORIG_TYPE = L2.type_entries


class _Refuse(Exception):
    def __init__(self, cause, msg, where=None):
        super().__init__(msg)
        self.cause, self.msg, self.where = cause, msg, where


def _unparsed(msg):
    return _Refuse(UNPARSED, msg)


# ---------------------------------------------------------------- tokens of a code range

_TOK = re.compile(r"""
 (?P<ws>\s+)
|(?P<num>(?:\d\w*(?:\.(?![*/^+\-])\w*)?|\.\d\w*)(?:[eEdDfF][+-]?\d\w*)?)
|(?P<name>[A-Za-z_]\w*!?(?:\s*(?:\.|%|->|::)\s*[A-Za-z_]\w*!?)*)
|(?P<op>\.\*|\./|\.\^|\.\+|\.-|\*\*|//|[-+*/^=;,()\[\]{}])
""", re.X)
MUL = {"*", "/", ".*", "./", "**", "^", ".^"}
PLUS = ("+", ".+")
ADDSUB = ("+", "-", ".+", ".-")
OPEN, CLOSE = "([{", ")]}"


class Tok:
    __slots__ = ("kind", "text", "a", "b")

    def __init__(self, kind, text, a, b):
        self.kind, self.text, self.a, self.b = kind, text, a, b


def tokens(v, a, b):
    out, i = [], a
    while i < b:
        m = _TOK.match(v, i, b)
        if not m:
            out.append(Tok("other", v[i], i, i + 1))
            i += 1
            continue
        if m.lastgroup != "ws":
            out.append(Tok(m.lastgroup, m.group(), m.start(), m.end()))
        i = m.end()
    return out


class Expr:
    """The tokens of a right-hand side, their bracket matching and parents."""

    def __init__(self, v, a, b):
        self.v, self.a, self.b = v, a, b
        self.T = tokens(v, a, b)
        self.match, self.parent = {}, []
        st = []
        for k, t in enumerate(self.T):
            self.parent.append(st[-1] if st else None)
            if t.text in OPEN:
                st.append(k)
            elif t.text in CLOSE:
                if not st or OPEN.index(self.T[st[-1]].text) != CLOSE.index(t.text):
                    raise _unparsed("brackets do not balance in the right-hand side")
                o = st.pop()
                self.match[o], self.match[k] = k, o
                self.parent[k] = st[-1] if st else None
        if st:
            raise _unparsed("brackets do not balance in the right-hand side")

    def plain(self, o):
        """True if the bracket opened at token o is a plain group (not a call / subscript)."""
        return self.T[o].text == "(" and not (o > 0 and (self.T[o - 1].kind == "name" or
                                                         self.T[o - 1].text in (")", "]")))

    def at(self, off):
        for k, t in enumerate(self.T):
            if t.a == off:
                return k
        return None

    def ending(self, off):
        for k, t in enumerate(self.T):
            if t.b == off:
                return k
        return None

    # atoms and '*'-chains
    def atom_end(self, k):
        if k >= len(self.T):
            raise _unparsed("expression ends inside a product")
        t = self.T[k]
        if t.kind == "num":
            j = k + 1
            if j < len(self.T) and self.T[j].text in "([" and self.T[j].a == t.b:
                raise _unparsed(f"juxtaposed number {t.text!r}")
            return j
        if t.kind == "name":
            j = k + 1
        elif t.text in "(":
            j = self.match[k] + 1
        else:
            raise _unparsed(f"{t.text!r} where a factor is expected")
        while j < len(self.T) and self.T[j].text in "([":
            j = self.match[j] + 1
        return j

    def atom_start(self, m):
        if m < 0:
            raise _unparsed("expression starts inside a product")
        j = m
        while self.T[j].text in ")]":
            o = self.match[j]
            if o > 0 and (self.T[o - 1].kind == "name" or self.T[o - 1].text in ")]"):
                j = o - 1
                continue
            if self.T[o].text != "(":
                raise _unparsed("a bracket group that is not '(' in a product")
            return o
        if self.T[j].kind in ("num", "name"):
            return j
        raise _unparsed(f"{self.T[j].text!r} where a factor is expected")

    def chain(self, k):
        """(first, last + 1) token indices of the '*'-chain holding the atom that starts at token k."""
        left, right = k, self.atom_end(k)
        while left - 1 >= 0 and self.T[left - 1].text in MUL:
            left = self.atom_start(left - 2)
        while right < len(self.T) and self.T[right].text in MUL:
            right = self.atom_end(right + 1)
        for j in range(left, right):
            if self.T[j].text == "(" and self.plain(j) and self.parent[j] == self.parent[left] \
                    and self.top_additive(j):
                raise _unparsed("a literal multiplies a bracket group holding several terms")
            if self.T[j].text == "[" and not (j > 0 and (self.T[j - 1].kind == "name" or self.T[j - 1].text in ")]")):
                raise _unparsed("an array literal in a product")
        return left, right

    def top_additive(self, o):
        c = self.match[o]
        return any(self.T[j].text in ADDSUB and self.parent[j] == o for j in range(o + 1, c))

    def check_context(self, first, last):
        """Refuse a claim inside a call's arguments or a subscript (every enclosing bracket must be a plain group)."""
        p = self.parent[first]
        if p != self.parent[last - 1] and not (self.T[last - 1].text in CLOSE and self.parent[last - 1] == p):
            raise _unparsed("a claimed term crosses a bracket")
        while p is not None:
            if not self.plain(p):
                raise _unparsed("a claimed term inside a call's arguments or a subscript")
            p = self.parent[p]

    def atoms(self, first, last):
        """[(start, end)] token ranges of the atoms of the chain [first, last)."""
        out, k = [], first
        while k < last:
            if self.T[k].text in MUL:
                k += 1
                continue
            e = self.atom_end(k)
            out.append((k, e))
            k = e
        return out

    def top_args(self, o):
        c = self.match[o]
        args, cur = [], o + 1
        for j in range(o + 1, c):
            if self.T[j].text == "," and self.parent[j] == o:
                args.append((cur, j))
                cur = j + 1
        args.append((cur, c))
        return [self.v[self.T[a].a:self.T[b - 1].b] for a, b in args if b > a]


def _norm(name, lang):
    n = re.sub(r"\s+", "", name)
    while True:                                   # drop trailing subscripts: u1(:), u[:], y[i]
        m = re.fullmatch(r"(.*\S)[\[(][^\[\]()]*[\])]", n)
        if not m:
            break
        n = m[1]
    return n.lower() if lang == "fortran" else n


# ---------------------------------------------------------------- the statement

_DECL = {"const", "double", "float", "auto", "local", "static", "register", "long", "real"}
_TARGET = re.compile(r"(?P<name>[A-Za-z_]\w*(?:\s*(?:\.|%|->)\s*[A-Za-z_]\w*)*)(?:\s*[\[(][^\[\]()=]*[\])])*")
_CONT_END = re.compile(r"(?:\\|&|\+|-|\*|/|,|\(|\[|=)\s*$")
_CONT_START = re.compile(r"^\s*(?:&|\+|-|\*|/|\.[*/+^-])")


class Statement:
    __slots__ = ("file", "lo", "hi", "rhs_a", "rhs_b", "target", "view")


def _line_text(f, v, ln):
    a, b = f.line_range(ln)
    return v[a:b]


def statement(f, v, lo, lang):
    """The assignment statement starting on line lo of file f (code view v). Raises _Refuse(UNPARSED)."""
    if lang is None:
        raise _unparsed(f"no known language for {f.path}")
    first = _line_text(f, v, lo)
    if re.match(r"\s*&", first):
        raise _unparsed(f"{f.path}:{lo} is a continuation line")
    if lo > 1:
        prev = lo - 1
        while prev >= 1 and not _line_text(f, v, prev).strip():
            prev -= 1
        if prev >= 1 and _CONT_END.search(_line_text(f, v, prev)):
            raise _unparsed(f"the statement may start before {f.path}:{lo} (line {prev} continues)")
    # the assignment '=' at depth 0 of the first line
    depth, eqs = 0, []
    for j, ch in enumerate(first):
        if ch in OPEN:
            depth += 1
        elif ch in CLOSE:
            depth -= 1
        elif ch == "=" and depth == 0:
            nx = first[j + 1] if j + 1 < len(first) else ""
            pv = first[j - 1] if j > 0 else ""
            if nx == "=" or (pv and pv in "=<>!"):
                continue                          # '==', '<=', '>=', '!=' (and the second '=' of '==')
            eqs.append(j)
    if len(eqs) != 1:
        raise _unparsed(f"{f.path}:{lo}: {len(eqs)} top-level assignments, not one")
    j = eqs[0]
    if j + 1 < len(first) and first[j + 1] == ">":
        raise _unparsed(f"{f.path}:{lo}: '=>' is not an assignment")
    pv = first[j - 1] if j > 0 else ""
    lhs_end = j
    if pv == "." and lang == "julia":
        lhs_end = j - 1
    elif pv and pv in "+-*/%^&|:<>~\\.":
        raise _unparsed(f"{f.path}:{lo}: augmented assignment '{pv}=' accumulates over statements")
    lhs = first[:lhs_end].strip()
    words = lhs.split()
    while len(words) > 1 and words[0] in _DECL:
        words = words[1:]
    lhs = " ".join(words)
    m = _TARGET.fullmatch(lhs)
    if not m:
        raise _unparsed(f"{f.path}:{lo}: assignment target {lhs!r} is not a name")
    a0 = f.line_range(lo)[0]
    rhs_a = a0 + j + 1
    # the end of the statement
    depth = 0
    for ch in first[:j]:
        depth += (ch in OPEN) - (ch in CLOSE)
    if depth:
        raise _unparsed(f"{f.path}:{lo}: brackets open before the assignment")
    ln, rhs_b = lo, None
    pos = rhs_a
    while ln <= f.nlines and ln < lo + MAX_LINES:
        la, lb = f.line_range(ln)
        seg = v[max(pos, la):lb]
        if lang == "c":
            raw = f.text[la:lb]
            if raw.lstrip().startswith("#") or raw.rstrip().endswith("\\"):
                raise _unparsed(f"{f.path}:{ln}: preprocessor line or macro continuation")
        for k, ch in enumerate(seg):
            if ch in OPEN:
                depth += 1
            elif ch in CLOSE:
                depth -= 1
                if depth < 0:
                    raise _unparsed(f"{f.path}:{ln}: ')' closes a bracket opened before the statement")
            elif ch == ";" and depth == 0:
                rest = seg[k + 1:]
                if rest.strip():
                    raise _unparsed(f"{f.path}:{ln}: a second statement after ';'")
                if lang == "c":
                    rhs_b = max(pos, la) + k
                    break
        if rhs_b is not None:
            break
        if lang != "c" and depth == 0 and not _CONT_END.search(seg if seg.strip() else "x"):
            rhs_b = lb
            break
        ln += 1
        pos = f.line_range(ln)[0] if ln <= f.nlines else lb
    if rhs_b is None:
        raise _unparsed(f"{f.path}:{lo}: the statement does not end within {MAX_LINES} lines")
    nxt = ln + 1
    while nxt <= f.nlines and not _line_text(f, v, nxt).strip():
        nxt += 1
    if lang != "c" and nxt <= f.nlines and _CONT_START.match(_line_text(f, v, nxt)):
        raise _unparsed(f"{f.path}:{nxt} continues the statement")
    _loop_check(f, v, lo, ln, lang)
    st = Statement()
    st.file, st.lo, st.hi, st.rhs_a, st.target = f.path, lo, ln, rhs_a, _norm(m["name"], lang)
    # continuation marks blanked so that a product may cross lines
    sv = list(v[:rhs_b])
    for L in range(lo, ln + 1):
        la, lb = f.line_range(L)
        t = v[la:lb]
        mm = re.search(r"(?:&|\\)\s*$", t)
        if mm and lang in ("fortran", "python") and la + mm.start() < rhs_b:
            sv[la + mm.start()] = " "
        mm = re.match(r"\s*&", t)
        if mm and lang == "fortran" and L > lo:
            sv[la + mm.end() - 1] = " "
    st.view = "".join(sv) + v[rhs_b:]
    st.rhs_b = rhs_b
    return st


_LOOP_VAR = {
    "python": re.compile(r"\s*(?:async\s+)?for\s+(.+?)\s+in\b"),
    "fortran": re.compile(r"\s*(?:\d+\s+)?(?:\w+\s*:\s*)?do\s+(?:\d+\s*,?\s*)?(\w+)\s*=", re.I),
    "julia": re.compile(r"\s*for\s+(.+?)\s*(?:\bin\b|=|∈)"),
    "c": re.compile(r"for\s*\(\s*(?:[A-Za-z_]\w*\s+)*([A-Za-z_]\w*)\s*="),
}


def _loop_vars_enclosing(f, v, lo, lang):
    """The loop variables of the loops enclosing line lo (best effort per language; see STATEMENT)."""
    lines = [_line_text(f, v, L) for L in range(1, lo)]
    out = []
    if lang == "python":
        cur = len(_line_text(f, v, lo)) - len(_line_text(f, v, lo).lstrip())
        for t in reversed(lines):
            if not t.strip():
                continue
            ind = len(t) - len(t.lstrip())
            if ind < cur:
                cur = ind
                s = t.strip()
                if re.match(r"(?:async\s+)?def\b|class\b", s):
                    break
                m = _LOOP_VAR["python"].match(t)
                if m:
                    out += re.findall(r"[A-Za-z_]\w*", m[1])
            if cur == 0:
                break
        return out
    if lang == "fortran":
        st = []
        for t in lines:
            s = t.strip().lower()
            if re.match(r"(?:end\s*)?(?:subroutine|function|program|module)\b", s) or \
                    re.match(r"\w[\w\s(),*]*\b(?:subroutine|function)\b", s):
                st = []
                continue
            m = _LOOP_VAR["fortran"].match(t)
            if m or re.match(r"(?:\w+\s*:\s*)?do\b", s):
                st.append(m[1].lower() if m else None)
            elif re.match(r"end\s*do\b|enddo\b", s) and st:
                st.pop()
        return [x for x in st if x]
    if lang == "julia":
        st = []
        opener = re.compile(r"(?:function|if|for|while|let|begin|module|baremodule|struct|mutable\s+struct|quote|"
                            r"try|macro|abstract\s+type|primitive\s+type)\b")
        for t in lines:
            s = t.strip()
            if not s:
                continue
            depth, flat = 0, []
            for ch in s:
                depth += (ch in OPEN) - (ch in CLOSE)
                flat.append(ch if depth == 0 or ch in CLOSE else " ")
            flat = "".join(flat)
            if opener.match(s):
                m = _LOOP_VAR["julia"].match(t)
                st.append(re.findall(r"[A-Za-z_]\w*", m[1]) if m and s.startswith("for") else [])
            elif re.search(r"\bdo\b(?:\s+[\w, ()]*)?$", flat):
                st.append([])
            for _ in re.findall(r"\bend\b", flat[1:] if opener.match(s) else flat):
                if st:
                    st.pop()
        return [x for frame in st for x in frame]
    if lang == "c":
        a0 = f.line_range(lo)[0]
        text = v[:a0]
        st, last = [], 0
        for k, ch in enumerate(text):
            if ch == "{":
                head = text[last:k].strip()
                m = _LOOP_VAR["c"].match(head)
                st.append([m[1]] if m else [])
                last = k + 1
            elif ch == "}":
                if st:
                    st.pop()
                last = k + 1
            elif ch == ";":
                last = k + 1
        head = text[last:].strip()
        m = _LOOP_VAR["c"].match(head)
        if m:
            st.append([m[1]])
        return [x for frame in st for x in frame]
    return out


def _loop_check(f, v, lo, hi, lang):
    names = _loop_vars_enclosing(f, v, lo, lang)
    if not names:
        return
    body = v[f.line_range(lo)[0]:f.line_range(hi)[1]]
    for n in names:
        if re.search(r"(?<![\w.%])" + re.escape(n) + r"(?!\w)", body, re.I if lang == "fortran" else 0):
            raise _unparsed(f"{f.path}:{lo}: inside a loop whose variable {n!r} occurs in the statement")


# ---------------------------------------------------------------- claims and coverage of one stage

def _col(f, off):
    ln = f.line_of(off)
    return f"{f.path}:{ln}:{off - f.line_range(ln)[0] + 1}"


def _additive_ctx(X, first, last):
    before = X.T[first - 1] if first > 0 else None
    after = X.T[last] if last < len(X.T) else None
    ok_l = before is None or before.text in PLUS or (before.text == "(" and X.plain(first - 1))
    ok_r = after is None or after.text in ADDSUB + (";",) or (after.text == ")" and X.plain(X.match[last]))
    return ok_l and ok_r


def stage_claims(entries, st, f, lang, divisor_ranges):
    """{entry index: (first, last) token range} of the entries of one stage on the statement st; raises _Refuse."""
    X = Expr(st.view, st.rhs_a, st.rhs_b)
    claims = {}
    fs_tokens = set()
    for n, e in entries:
        for it in e.get("factor_source") or []:
            if isinstance(it, dict):
                la = f.line_range(it["line"])[0] if L2._int(it.get("line")) and 1 <= it["line"] <= f.nlines else None
                if la is None:
                    raise _unparsed(f"{e.get('pos')}: factor_source line not in the file")
                k = X.at(la + it["col_start"] - 1)
                if k is None or X.T[k].b != la + it["col_end"] or X.T[k].kind != "num":
                    raise _unparsed(f"{e.get('pos')}: factor_source columns are not one number token of the "
                                    f"statement's right-hand side")
                fs_tokens.add(k)
    in_div = set()
    for a, b in divisor_ranges:
        for k, t in enumerate(X.T):
            if a <= t.a and t.b <= b:
                in_div.add(k)
    groups = defaultdict(list)                     # (kind, line, text) -> [entry index]
    for n, e in entries:
        pos = LO.parse_pos(e.get("pos"))
        if e.get("via_name") is not None or e.get("computed") or e.get("outside"):
            raise _unparsed(f"{e.get('pos')}: via_name / computed / outside entry in step code")
        if not (L2._int(e.get("line")) and st.lo <= e["line"] <= st.hi):
            raise _unparsed(f"{e.get('pos')}: line {e.get('line')} outside the statement {st.lo}-{st.hi}")
        u = e.get("implicit_unit")
        facs = e.get("factors") if isinstance(e.get("factors"), list) else None
        fsrc = e.get("factor_source") if isinstance(e.get("factor_source"), list) else None
        lits = [it for it in (fsrc or []) if isinstance(it, dict)]
        if pos[0] == "beta" and facs is not None and lits:
            if isinstance(u, dict) or any(it is None for it in fsrc):
                raise _unparsed(f"{e.get('pos')}: factors partly bare and partly written")
            spans = set()
            for it in lits:
                la = f.line_range(it["line"])[0]
                spans.add(X.chain(X.at(la + it["col_start"] - 1)))
            if len(spans) != 1:
                raise _unparsed(f"{e.get('pos')}: its factors lie in different terms")
            claims[n] = spans.pop()
        elif isinstance(u, dict) and isinstance(u.get("operand"), str):
            groups[("unit", e["line"], u["operand"])].append(n)
        elif facs is not None:
            raise _unparsed(f"{e.get('pos')}: a step-code beta with no column and no implicit_unit")
        elif isinstance(e.get("text"), str):
            groups[("text", e["line"], e["text"])].append(n)
        else:
            raise _unparsed(f"{e.get('pos')}: no text")
    for (kind, line, text), ns in sorted(groups.items(), key=lambda x: (x[0][1], x[0][0], x[0][2])):
        la, lb = f.line_range(line)
        want = tokens(text, 0, len(text))
        cands = []
        for k in range(len(X.T)):
            if not la <= X.T[k].a < lb or k + len(want) > len(X.T):
                continue
            seg = X.T[k:k + len(want)]
            if [t.text for t in seg] != [w.text for w in want]:
                continue
            last = k + len(want)
            if kind == "unit":
                if X.T[k].kind == "name" and k > 0 and X.T[k - 1].text in (".", "%", "->"):
                    continue
                if last < len(X.T) and X.T[last].text in "([" and X.T[last - 1].kind == "name":
                    continue                       # a call or subscript of the operand's last name
                try:
                    X.check_context(k, last)
                except _Refuse:
                    continue
                if not _additive_ctx(X, k, last):
                    continue
                if any(X.T[j].text in ADDSUB and X.parent[j] == X.parent[k] for j in range(k, last)):
                    raise _unparsed(f"implicit_unit operand {text!r} spans several terms")
                cands.append((k, last))
            else:
                if k in fs_tokens or k in in_div:
                    continue
                if X.T[k].kind != "num":
                    continue
                try:
                    X.check_context(k, last)
                except _Refuse:
                    continue
                cands.append(X.chain(k))
        if len(cands) > len(ns):                   # which one is unclaimed is not decidable: the first is cited
            raise _Refuse(UNCLAIMED, f"{len(cands)} occurrences of {text!r} on line {line} for {len(ns)} entries",
                          _col(f, X.T[cands[0][0]].a))
        if len(cands) < len(ns):
            raise _unparsed(f"{len(ns)} entries with {text!r} on line {line}, {len(cands)} occurrence(s) to claim")
        for n, c in zip(ns, cands):
            claims[n] = c
    for n, (a, b) in claims.items():
        X.check_context(a, b)
    return X, claims, in_div


def coverage(X, claims, in_div, f):
    """Raise _Refuse unless every RHS token is claimed by exactly one entry or is a divisor, '+', a plain bracket or
    a final ';'."""
    owner = {}
    for n, (a, b) in claims.items():
        for k in range(a, b):
            if k in owner and owner[k] != n:
                raise _unparsed(f"the token {X.T[k].text!r} at {_col(f, X.T[k].a)} is claimed by two entries")
            owner[k] = n
    for k, t in enumerate(X.T):
        if k in owner or k in in_div:
            continue
        if t.text in PLUS:
            continue
        if t.text in "()" and X.plain(k if t.text == "(" else X.match[k]):
            continue
        if t.text == ";" and k == len(X.T) - 1:
            continue
        raise _Refuse(UNCLAIMED, f"{t.text!r} is claimed by no entry", _col(f, t.a))


def _term_names(X, a, b, lang):
    """[(base name, [whole call arguments] or None)] of the non-number atoms of the term [a, b)."""
    out = []
    for s, e in X.atoms(a, b):
        t = X.T[s]
        if t.kind == "name":
            args = [_norm(x, lang) for x in X.top_args(s + 1)] if e > s + 1 and X.T[s + 1].text == "(" else None
            out.append((_norm(t.text, lang), args))
        elif t.text == "(":
            raise _Refuse(MISMATCH, "a bracket group in a term")
    return out


def check_operands(X, claims, entries, resolve, lang, f):
    """OPERANDS: every claim of the stage is a term in u_k for its position k. resolve(name, line) -> ("stage", k) |
    ("rhs", k) | None: what the name holds at that line (see make_plan)."""
    for n, e in entries:
        key, _, k = LO.parse_pos(e["pos"])
        a, b = claims[n]
        line = f.line_of(X.T[a].a)
        atoms = _term_names(X, a, b, lang)
        where = _col(f, X.T[a].a)
        if key == "alpha":
            got = [resolve(nm, line) for nm, _ in atoms]
            if got != [("stage", k)]:
                raise _Refuse(MISMATCH, f"{e['pos']}: the term's names {[nm for nm, _ in atoms]} hold {got}, not "
                                        f"u_{k}", where)
        else:
            found = set()
            for nm, args in atoms:
                r = resolve(nm, line)
                if r is not None:
                    found.add(r)
                for x in args or []:
                    r = resolve(x, line)
                    if r is not None and r[0] == "stage":
                        found.add(("rhs", r[1]))
            if found != {("rhs", k)}:
                raise _Refuse(MISMATCH, f"{e['pos']}: the term holds {sorted(found)}, not L(u_{k})", where)


# ---------------------------------------------------------------- the plan

class Plan:
    def __init__(self):
        self.absent_zero = []           # pos strings
        self.approved = {}              # pos string -> [entry index]
        self.inject = []                # G1 problems added (R6 tightening)
        self.stages = {}                # i -> report
        self.r6 = {}                    # pos string -> report
        self.parts = {}                 # pos tuple -> [Val] (filled while typing)
        self.v1_guards = None

    @property
    def active(self):
        return bool(self.absent_zero or self.approved or self.inject)

    def report(self):
        return {"rules": "r56", "stages": {str(k): v for k, v in sorted(self.stages.items())}, "R6": self.r6,
                "absent_zero": list(self.absent_zero)}


def _pos_str(p):
    return f"{p[0]}[{p[1]}]" + (f"[{p[2]}]" if p[2] is not None else "")


def make_plan(art, read_source):
    plan = Plan()
    if not isinstance(art, dict) or art.get("type_T") is False or not art.get("step_code"):
        return plan
    ents = [(n, e) for n, e in enumerate(art.get("entries") or []) if isinstance(e, dict)
            and LO.parse_pos(e.get("pos")) is not None]
    files = {}
    stmts = {}

    def view_of(path):
        f = L2._file(read_source, files, path)
        return f, (f.active_view() if f is not None and f.lang else None)

    def stmt_at(path, lo):
        key = (path, lo)
        if key not in stmts:
            try:
                if art.get("inactive"):
                    raise _unparsed("inactive (commented-out) code is not parsed")
                f, v = view_of(path)
                if f is None or v is None:
                    raise _unparsed(f"file {path} not in the source or of no known language")
                stmts[key] = statement(f, v, lo, L2.file_lang(path))
            except _Refuse as x:
                stmts[key] = x
        return stmts[key]

    s = art.get("stages") if L2._int(art.get("stages")) else None
    so = art.get("form") == "shu_osher" and s is not None and s >= 1
    by_row = defaultdict(list)
    for n, e in ents:
        p = LO.parse_pos(e["pos"])
        if p[0] in ("alpha", "beta"):
            by_row[p[1]].append((n, e))

    def stage_stmt(i):
        es = by_row.get(i) or []
        if not es:
            return _unparsed(f"no entry cites stage {i}")
        paths = {e.get("file") for _, e in es}
        if len(paths) != 1 or not isinstance(next(iter(paths)), str) or \
                not all(L2._int(e.get("line")) for _, e in es):
            return _unparsed(f"stage {i}: entries not in one file with lines")
        return stmt_at(next(iter(paths)), min(e["line"] for _, e in es))

    # ---------------- R6
    def r6_why(p, es):
        """None if R6 sums the entries es at position p, else the reason."""
        why = None
        if len({json.dumps(e.get("divisor"), sort_keys=True) for _, e in es}) != 1:
            why = "the entries carry different divisors"
        elif len({isinstance(e.get("implicit_unit"), dict) for _, e in es}) != 1:
            why = "some entries carry implicit_unit and some do not"
        elif len({e.get("file") for _, e in es}) != 1 or not all(L2._int(e.get("line")) for _, e in es):
            why = "the entries are not in one file with lines"
        else:
            for x in range(len(es)):
                for y in range(x + 1, len(es)):
                    a, b = es[x][1], es[y][1]
                    if a["line"] != b["line"]:
                        continue
                    ca = [(it["line"], it["col_start"], it["col_end"]) for it in a.get("factor_source") or []
                          if isinstance(it, dict)]
                    cb = [(it["line"], it["col_start"], it["col_end"]) for it in b.get("factor_source") or []
                          if isinstance(it, dict)]
                    if not ca or not cb:
                        why = f"two entries on line {a['line']} with no column to tell their occurrences apart"
                    elif any(u[0] == w[0] and u[1] <= w[2] and w[1] <= u[2] for u in ca for w in cb):
                        why = f"two entries cite the same occurrence (columns) on line {a['line']}"
            if why is None:
                st = stage_stmt(p[1]) if p[0] in ("alpha", "beta") else \
                    stmt_at(es[0][1]["file"], min(e["line"] for _, e in es))
                if isinstance(st, _Refuse):
                    why = f"statement not delimited: {st.msg}"
                elif not all(st.lo <= e["line"] <= st.hi for _, e in es):
                    why = f"the entries are not in one statement ({st.lo}-{st.hi})"
        return why

    dups = defaultdict(list)
    for n, e in ents:
        dups[e["pos"]].append((n, e))
    for pos, es in sorted(dups.items()):
        if len(es) < 2:
            continue
        p = LO.parse_pos(pos)
        try:
            why = r6_why(p, es)
        except _MALFORMED as x:
            why = f"malformed or unreadable record field ({type(x).__name__}: {x})"
        if why is None:
            plan.approved[pos] = [n for n, _ in es]
            plan.r6[pos] = {"decision": "summed", "entries": [n for n, _ in es]}
        else:
            plan.r6[pos] = {"decision": "refused", "reason": why}
            hidden = [n for n, e in es if p[0] == "alpha" and isinstance(e.get("implicit_unit"), dict)]
            if len(es) - len(hidden) < 2:
                plan.inject.append(f"entry {es[0][0]} ({pos}): {TWICE} (R6 refused: {why})")

    # ---------------- R5
    if not so:
        return plan
    have = {LO.parse_pos(e["pos"]) for _, e in ents}
    ustage = {}

    def stage_divisors(i, st, f):
        """[(op start, end)] of the divisors of stage i's entries (loader_v2.divisor_occurrence)."""
        out = []
        for _, e in by_row[i]:
            d = e.get("divisor")
            if d is None:
                continue
            if not (isinstance(d, dict) and isinstance(d.get("text"), str) and L2._int(d.get("line"))
                    and d.get("file") == st.file):
                raise _unparsed(f"{e['pos']}: divisor not readable")
            occ = L2.divisor_occurrence(f, st.view, d)
            if isinstance(occ, str):
                raise _unparsed(f"{e['pos']}: {occ}")
            if not (st.rhs_a <= occ[2] and occ[1] <= st.rhs_b):
                raise _unparsed(f"{e['pos']}: divisor outside the statement")
            out.append((occ[2], occ[1]))
        return out

    def u0_name():
        """The step input: the one name of alpha[1][0]'s claim, or None."""
        if 0 not in ustage:
            ustage[0] = None
            first = [n for n, e in by_row.get(1, []) if LO.parse_pos(e["pos"]) == ("alpha", 1, 0)]
            st = stage_stmt(1)
            if len(first) == 1 and not isinstance(st, _Refuse):
                try:
                    f, _ = view_of(st.file)
                    X, cl, _ = stage_claims(by_row[1], st, f, L2.file_lang(st.file), stage_divisors(1, st, f))
                    atoms = _term_names(X, *cl[first[0]], L2.file_lang(st.file))
                    if len(atoms) == 1:
                        ustage[0] = atoms[0][0]
                except _Refuse:
                    pass
        return ustage[0]

    rhs_lines = defaultdict(set)
    for c in art.get("rhs_calls") or []:
        if isinstance(c, dict) and L2._int(c.get("k")) and L2._int(c.get("line")):
            rhs_lines[(c.get("file"), c["line"])].add(c["k"])
    lines0 = art.get("lines")[0] if isinstance(art.get("lines"), list) and art["lines"] and \
        L2._int(art["lines"][0]) else 1

    def resolver(i, path):
        """resolve(name, line): what `name` holds on `line` of stage i's statement, by its last binding (a line
        `name = ...` or `name[...] = ...` in the code view) on the lines from the artifact's first line to the
        statement's first line: within stage k's statement (k < i) -> ("stage", k); on a line rhs_calls cites with one
        k -> ("rhs", k); no binding there and the name is u_0 -> ("stage", 0); else None."""
        f, v = view_of(path)
        lang = L2.file_lang(path)
        spans = {}
        for k in range(1, i):
            st = stage_stmt(k)
            if not isinstance(st, _Refuse) and st.file == path:
                spans[k] = (st.lo, st.hi)
        lo = stage_stmt(i).lo

        def resolve(name, line):
            pat = re.compile(r"\s*(?:(?:" + "|".join(sorted(_DECL)) + r")\s+)*" + r"\s*(?:[.%]|->)\s*".join(re.escape(x) for x in re.split(r"\s*(?:\.|%|->)\s*",
                                                                                              name))
                             + r"\s*(?:[\[(][^\[\]()=]*[\])]\s*)*\.?=(?!=)", re.I if lang == "fortran" else 0)
            last = None
            for L in range(max(1, lines0), lo):
                if pat.match(_line_text(f, v, L)):
                    last = L
            if last is None:
                return ("stage", 0) if name == u0_name() else None
            for k, (a, b) in spans.items():
                if a <= last <= b:
                    return ("stage", k)
            ks = rhs_lines.get((path, last))
            if ks and len(ks) == 1:
                return ("rhs", next(iter(ks)))
            return None
        return resolve

    for i in range(1, s + 1):
        miss = [_pos_str((key, i, k)) for k in range(i) for key in ("alpha", "beta") if (key, i, k) not in have]
        if not miss:
            continue
        rep = {"absent": miss, "status": "refused", "cause": None, "why": None, "where": None}
        plan.stages[i] = rep
        try:
            st = stage_stmt(i)
            if isinstance(st, _Refuse):
                raise st
            f, _ = view_of(st.file)
            lang = L2.file_lang(st.file)
            rep["statement"] = f"{st.file}:{st.lo}-{st.hi}"
            X, claims, in_div = stage_claims(by_row[i], st, f, lang, stage_divisors(i, st, f))
            coverage(X, claims, in_div, f)
            check_operands(X, claims, by_row[i], resolver(i, st.file), lang, f)
        except _Refuse as x:
            rep.update(cause=x.cause, why=x.msg, where=x.where)
            continue
        except _MALFORMED as x:                    # a field loader_v2's own guards refuse; never a relaxation
            rep.update(cause=UNPARSED, why=f"malformed or unreadable record field ({type(x).__name__}: {x})")
            continue
        rep["status"] = "covered"
        plan.absent_zero += miss
    return plan


# ---------------------------------------------------------------- running loader_v2 with the plan

class _LoaderProxy:
    """loader.py as loader_v2 sees it during one r56 evaluation: G1 / G8 adjusted as the plan says."""

    def __init__(self, plan):
        self._plan = plan

    def __getattr__(self, k):
        return getattr(LO, k)

    def evaluate_artifact(self, view, *a, **kw):
        r = LO.evaluate_artifact(view, *a, **kw)
        if self._plan.v1_guards is None:
            self._plan.v1_guards = r.get("guards")
        g = copy.deepcopy(r.get("guards") or {})
        if "G1" in g:
            def approved(x):
                m = _TWICE_PROBLEM.fullmatch(x)
                return m is not None and m[1] in self._plan.approved
            probs = [x for x in g["G1"]["problems"] if not approved(x)] + self._plan.inject
            g["G1"] = {**g["G1"], "problems": probs, "pass": not probs}
        if "G8" in g:
            miss = [m for m in g["G8"]["missing"] if m not in set(self._plan.absent_zero)]
            g["G8"] = {**g["G8"], "missing": miss, "pass": not miss}
        return {**r, "guards": g}


def _type_entries(plan):
    def typed(art, entries, divisors, units_ok, refusals):
        by = defaultdict(list)
        for e in entries:
            by[LO.parse_pos(e.get("pos"))].append(e)
        vals = {}
        for p, es in by.items():
            if p is not None and _pos_str(p) in plan.approved and len(es) > 1:
                parts = [_ORIG_TYPE(art, [e], divisors, units_ok, refusals) for e in es]
                if all(p in x for x in parts):
                    vs = [x[p] for x in parts]
                    plan.parts[p] = vs
                    tot = None
                    if all(v is not None for v in vs):
                        tot = vs[0]
                        for v in vs[1:]:
                            tot = tot + v
                    vals[p] = tot
            else:
                vals.update(_ORIG_TYPE(art, es, divisors, units_ok, refusals))
        for ps in plan.absent_zero:
            vals.setdefault(LO.parse_pos(ps), L2.ZERO)
        return vals
    return typed


@contextlib.contextmanager
def _swapped(mod, **attrs):
    old = {k: getattr(mod, k) for k in attrs}
    for k, v in attrs.items():
        setattr(mod, k, v)
    try:
        yield
    finally:
        for k, v in old.items():
            setattr(mod, k, v)


def evaluate_artifact(art, read_source, S=6, record_problems=(), region_problems=(), meta=None):
    """loader_v2.evaluate_artifact with R5 and R6 (see the module docstring)."""
    plan = make_plan(art, read_source)
    if plan.active:
        with _swapped(L2, LO=_LoaderProxy(plan), type_entries=_type_entries(plan)):
            out = _ORIG_EVAL(art, read_source, S, record_problems, region_problems, meta)
        out["v1_guards"] = plan.v1_guards
    else:
        out = _ORIG_EVAL(art, read_source, S, record_problems, region_problems, meta)
    out["r56"] = plan.report()
    out["absent_zero"] = list(plan.absent_zero) if out["row"] == "typed" else []
    out["summed"] = sorted(plan.approved) if out["row"] == "typed" else []
    if plan.absent_zero:
        out["relaxed"].append({"id": "R5", "guard": "G8", "positions": list(plan.absent_zero)})
    if plan.approved:
        out["relaxed"].append({"id": "R6", "guard": "G1", "positions": sorted(plan.approved)})
    refused = [r for _, r in sorted(plan.stages.items()) if r["status"] == "refused"]
    if refused and "G8 incomplete" in out["all_causes"]:
        rc = list(dict.fromkeys(r["cause"] for r in refused))
        k = out["all_causes"].index("G8 incomplete")
        out["all_causes"] = out["all_causes"][:k] + rc + out["all_causes"][k + 1:]
        if out["row"] == "incomplete":
            out["cause"] = rc[0]
    if out["row"] == "typed":
        ents = art.get("entries") or []
        for it in out["items"]:
            prov = it["provenance"]
            for i, r in plan.stages.items():
                if r["status"] == "covered":
                    for ps in r["absent"]:
                        prov[ps] = {"absent_zero": True, "value": "0", "kind": RR.INTENDED,
                                    "statement": r.get("statement")}
            for ps, ns in plan.approved.items():
                vs = plan.parts.get(LO.parse_pos(ps)) or [None] * len(ns)
                prov.setdefault(ps, {})["summed"] = [
                    {"file": ents[n].get("file"), "line": ents[n].get("line"), "text": ents[n].get("text"),
                     "factors": ents[n].get("factors"), "factor_source": ents[n].get("factor_source"),
                     "value": None if v is None else str(v.value)} for n, v in zip(ns, vs)]
    return out


def load_record(record, read_source, chunk=None, S=6) -> list:
    """loader_v2.load_record with this module's evaluate_artifact."""
    with _swapped(L2, evaluate_artifact=evaluate_artifact):
        return L2.load_record(record, read_source, chunk, S)


result_json = L2.result_json


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("record")
    ap.add_argument("--clones", required=True)
    ap.add_argument("--S", type=int, default=6)
    a = ap.parse_args(argv)
    rec = json.loads(Path(a.record).read_text())
    clone = Path(a.clones) / rec["repository"].replace("/", "__")
    src = LO.GitSource(clone, rec["commit"])
    if not src.has_commit():
        print(f"commit {rec['commit']} not in {clone}: refusing to start", file=sys.stderr)
        return 2
    for r in load_record(rec, src, Path(a.record).stem, a.S):
        print(json.dumps(result_json(r), sort_keys=True, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
