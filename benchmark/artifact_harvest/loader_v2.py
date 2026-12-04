"""Round-2 (schema v2) loader: v2 adjudicated record + pinned source -> per type-T artifact, either typed item(s) for
physverify/rk_round2.py or a refusal with ONE cause. benchmark/ARTIFACT_PREREG.md section 12, 2026-12-04 DESIGN
round 2, route (a) TEXT: "keeps every round-1 guard; each new field gets its own guard and its own refusal cause".
This docstring is the rule text; tests/test_loader_v2.py checks each rule that has a fixture.

    uv run python benchmark/artifact_harvest/loader_v2.py RECORD.json --clones DIR    # one JSON line per artifact

ROUND-1 GUARDS, KEPT BY CALLING THEM. Every round-1 guard (G1, G2/G3, G10, 4a, 4b, G11, G8, G13, B2, R18, SHAPE,
the cause buckets) is run by benchmark/artifact_harvest/loader.py (pinned, imported, never copied): its
`evaluate_artifact` on the V1 VIEW of the artifact, i.e. the artifact with the v2 fields taken out:
  record: `passover_notes` (counted, never typed); artifact: `rhs_calls`; entry: `divisor`, `factor_source`,
  `implicit_unit`, `scope`. An alpha entry whose `implicit_unit` is set is left out of the view (round 1 had no form
  for it, G4). Nothing else is changed: any other key, at any level, is still an unknown field to round-1 G1.
The v2 structure of these fields is checked here; a key inside them outside the v2 schema is an unknown field.

RELAXED ROUND-1 GUARDS (each only for the field that carries what round 1 had to refuse; nothing else is relaxed):
  R1 the occurrence guards G11 (coverage), G10 (maximal literal), 4a (literal inside a call), 4b (sign lost) and
     R18 (occurrence reuse), fields `divisor` and `rhs_calls[].time_arg`. The divisor of a group ("(/ 1, 4, 1 /) /
     6", "(3*u + u1 + dt*L(u1))/4") and a time argument ("L(u1, t + dt/2)") are carried by those fields, not by an
     entry. Round 1 would refuse them only for that: G11 finds their literals unconsumed; G10, which requires EVERY
     occurrence of a claimant's text on its line to be maximal, refuses a claimant that shares its text with the
     divisor ("3" in "(3*u + ...)/3") or with a time-argument literal, and refuses a '*'-chain through a call whose
     time argument holds a '/'; 4a counts a time-argument literal equal to a claimant as a literal inside a call.
     These five guards are therefore read from a SECOND run of evaluate_artifact on the source with exactly these
     characters blanked: the divisor's '/' (or './') and its literal; each verbatim occurrence of a time argument
     that is a whole call argument on its cited line (see time_arg_occurrences). Every other guard (G1, G2/G3,
     G13, B2, G8, SHAPE, the kept mapping refusals) is read from the run on the unblanked source. A claimant whose
     only occurrence is a blanked one has no occurrence in the second run and is refused by G10.
  R2 G8 (no defaulting), field `implicit_unit` on an alpha. The alpha of a bare operand ("u + dt*L(u)") has no
     literal; round 1 could only leave the position missing. A position whose implicit_unit guard passes is not
     missing; its value is 1, INTENDED.
  R3 MAPPING (round-1 s3.3 literal mapping via typed_entry.py), replaced by typed_entry_v2 as the design line says
     ("a new literal parser typed_entry_v2.py ... typed_entry.py and every round-1 number stay unchanged"). Of the
     round-1 mapping causes, "computed", "computed via shared default" and "outside the given files" are kept as
     round-1 refusals; the literal-form ones (literal_form, exponent, arithmetic, quotient, product, other) are
     superseded by the typing below, whose refusals carry typed_entry_v2's Refused.reason. SHAPE is applied again
     with the v2 values (loader.out_of_shape; a value exactly 0 is a padding zero, anything else refuses).
  R4 G2 (verbatim), field `implicit_unit` on a beta. The v2 brief exempts the text "1" of an entry with
     implicit_unit from the verbatim check (the operand is checked instead). Exactly the G2 problem "<pos>: text '1'
     not verbatim at <file>:<line>" of such an entry whose implicit_unit guard passes is dropped; its bare factor
     "1" still goes through round-1 G3. (Implicit-unit alphas are not in the v1 view at all, see R2.)
  NOT relaxed, stated: G3 (a bare unit factor needs exactly one call on its line, round-1 rule (ii)) also when
  `implicit_unit` names the operand, so `k1 = L(u); u1 = u + dt*k1` stays refused; G13 counts bindings in the whole
  file whatever `scope` says; G8 for step-code terms absent from the code (no v2 field carries a zero).

NEW GUARDS, one per new field, each with its own refusal cause (row v2_field_refusal):
  divisor          -> "divisor_refused". {text, file, line}. The text occurs on its line right after a '/' (or
                      Julia './'; not '//', not a Fortran '(/' or '/)') that follows a closing ')' or ']', exactly
                      once on that line, token-aligned, and is not followed by '*', '/', '^', '.', '(', '[' or a
                      digit (nothing else divides or multiplies it); the bracket group it divides spans the
                      entry's line; it types by typed_entry_v2 (lang of its file) as INTENDED or WRITTEN-DECIMAL;
                      its value is not 0. Entry value = (text or product of factors) / divisor, exact Fraction.
  factor_source    -> "factor_source_refused". Step-code beta entries with `factors` only, and required there: a
                      list as long as `factors`; item k null iff factor k is "1" (a 1 no literal writes); else
                      {file, line, col_start, col_end} with 1 <= col_start <= col_end <= line length and the slice
                      [col_start, col_end] (1-based, inclusive, characters) of the cited line == the factor text.
  implicit_unit    -> "implicit_unit_refused". {operand, file, line}; on an alpha (text must be "1") or on a
                      step-code beta with a factor "1" whose factor_source item is null (and such a beta must have
                      it); same file as the entry. The operand occurs verbatim and BARE on its line in the code view
                      (comments and strings stripped): not part of a longer name, call or subscript, and with only
                      additive context: left of it (whitespace skipped) the line start, '=' (also '+=', not '==',
                      '<=', '>=', '!=', '-=', '*=', '/='), '+', or the '(' that opens the entry's divisor group
                      (itself in additive context); right of it the line end, '+', '-', ';', or the ')' that closes
                      the entry's divisor group. Inside any other bracket only one place is accepted: the argument
                      list of a call opened on a line that rhs_calls cites, where the operand is one additive term
                      of a multi-term argument ("L(u + dt*k1, t)"; not the whole argument as in "L(u, t)", which
                      is the input of the call). Value 1, INTENDED.
  scope            -> "scope_refused". Required with `via_name`, forbidden without. {kind: file | function | block,
                      name, line_start, line_end}; function needs a name occurring on line_start; file needs name
                      null and the whole file; the binding line (entry line) and the use line (via_name.line) lie in
                      [line_start, line_end]. (G13 is unchanged, see above.)
  rhs_calls        -> "time_arg_refused". Step-code artifacts only. Each item {k, file, line, time_arg}, 0 <= k < s,
                      the call's line exists; time_arg is "absent" or {text, file, line} whose text occurs verbatim
                      on its line as a whole call argument (token-aligned, '(' or ',' or a line start before it,
                      ')' or ',' or a line end after it).
  unknown fields   -> "schema_unknown_field" (row schema_refusal; round-1 G1 behaviour kept, on the v1 view plus
                      the v2 objects' own keys).

TYPING (row typing_refusal, cause "typed_entry_v2: <Refused.reason>"). Every entry text, non-bare factor and divisor
is read by physverify/typed_entry_v2.typed_literal with lang from the cited file's extension: .py python; .jl julia;
.f .F .f90 .F90 .f95 .F95 .f03 fortran; .c .h .cc .cpp .hpp .cxx c; else None. typed_entry_v2 has no "c" language, so
C files are typed with lang None (stated). Each value carries its kind and an exact interval [value - h, value + h]
(h = typed_entry_v2's bound); products and quotients are taken in exact interval arithmetic. A step-code beta is the
product of its factors (a bare "1" is exactly 1). Entry kind = the weakest kind among its literals; item table_kind =
the weakest kind among its entries (rk_round2: INTENDED > WRITTEN-DECIMAL).

ITEMS. rk_round2.Entry per position: INTENDED -> rk_round2.intended(value). WRITTEN-DECIMAL -> value and radius
(the largest distance from value to its interval's ends); its text is the plain decimal d.ddd with the same value
and radius when one exists (rk_round2.written(text), checked equal), else None. With text None rk_round2's
written-precision box step cannot run (rk_box raises Unsupported) and the runner reports it; the exact step and the
radius-based checks (stage times, within_bound_order) still run. Butcher: A (structural zeros above the diagonal
filled, as round 1), b (and b_hat: two items <id>.b, <id>.bhat, as round 1), c if every c[1..s] is given as data.
Shu-Osher: converted to Butcher exactly, u_i = sum_k alpha_ik u_k + dt beta_ik L(u_k), A row of stage k+1 = the
coefficients of u_k, b = those of u_s; refused (row conversion_refusal, cause "shu_osher_alpha_sum") if some
sum_k alpha_ik != 1 exactly. A converted entry that depends on a WRITTEN-DECIMAL entry keeps that kind, gets the
radius of its exact interval enclosure over the alpha/beta box, and text None always: the image of the alpha/beta
box is not a box of Butcher entries, so no written-precision certificate is claimed for it (its exclusions and
necessary-only containments stay sound: the enclosure contains the image).

STAGE TIMES. Butcher: c from c entries (all s, else 'not observed', cause "c_partial", or "c_not_given" when there is
no c entry). Step code: from rhs_calls; the
call with k feeds c[k+1]. A time argument is parsed only as `t` or `t + E` / `E + t`, E a product/quotient (`*`,
`/`, parentheses) of exactly ONE occurrence of the step-size name and literals typed_entry_v2 types (with lang);
c = E / step size, exact Fraction, kind = weakest literal kind (INTENDED if E has no decimal literal). The names
come from the record's time arguments: t is the one name that is, in every parseable argument, the whole argument
or the bare name term of its sum (if not unique, nothing is parsed); the step size is the one name inside every E,
and it must occur as an identifier on the line of some beta entry of the artifact. Anything else (other names,
several terms, '-', calls, '//' in Python, the step size twice or in a denominator) -> that call 'unparsed'. c is
observed only if every stage k = 0..s-1 has a call and all its calls parse to the same value; otherwise c is
'not observed' with cause "time_arg_unparsed" (some call unparsed), "absent" (some call passes none),
"time_arg_conflict" (two calls of one stage disagree), "rhs_calls_missing_stage" or "no_rhs_calls". The item is
never refused for its c, and c is never guessed.

ROWS, in precedence order (one row, one cause per artifact; `all_causes` lists every failing guard's causes):
    not_type_T > schema_refusal > v2_field_refusal > verbatim_refusal > maximal_literal_refusal > coverage_refusal >
    incomplete > outside_input_form > typing_refusal > conversion_refusal > typed
"""

from __future__ import annotations

import argparse
import copy
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
for _p in (str(ROOT), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import loader as LO                                       # noqa: E402
from physverify import rk_box as RB                       # noqa: E402
from physverify import rk_round2 as RR                    # noqa: E402
from physverify import typed_entry_v2 as TV               # noqa: E402

ROWS = ("not_type_T", "schema_refusal", "v2_field_refusal", "verbatim_refusal", "maximal_literal_refusal",
        "coverage_refusal", "incomplete", "outside_input_form", "typing_refusal", "conversion_refusal", "typed")
V2_CAUSES = {"divisor": "divisor_refused", "factor_source": "factor_source_refused",
             "implicit_unit": "implicit_unit_refused", "scope": "scope_refused", "rhs_calls": "time_arg_refused"}
SCHEMA_UNKNOWN = "schema_unknown_field"
V2_ENTRY = ("divisor", "factor_source", "implicit_unit", "scope")
DIVISOR_FIELDS = {"text", "file", "line"}
FSRC_FIELDS = {"file", "line", "col_start", "col_end"}
UNIT_FIELDS = {"operand", "file", "line"}
SCOPE_FIELDS = {"kind", "name", "line_start", "line_end"}
CALL_FIELDS = {"k", "file", "line", "time_arg"}
TARG_FIELDS = {"text", "file", "line"}
NOTE_FIELDS = {"artifact_id", "region_id", "note"}
KEPT_MAPPING_KINDS = ("computed", "computed_shared_default", "outside")
R1_GUARDS = ("G11", "G10", "call", "sign", "reuse")         # read from the blanked run (R1)

RELAXED = (
    {"id": "R1", "guard": "G11, G10, 4a, 4b, R18", "fields": ["divisor", "rhs_calls[].time_arg"],
     "reason": "the divisor of a group and a time argument are carried by those fields; the occurrence guards are "
               "read from a run with exactly those characters blanked (divisor '/' and literal; whole time-argument "
               "call arguments), every other guard from the unblanked run"},
    {"id": "R4", "guard": "G2", "fields": ["implicit_unit (beta)"],
     "reason": "the brief exempts the text '1' of an entry with implicit_unit from the verbatim check (the operand "
               "is checked); only that exact G2 problem is dropped"},
    {"id": "R2", "guard": "G8", "fields": ["implicit_unit (alpha)"],
     "reason": "an alpha of 1 written as a bare operand has no literal; a position whose implicit_unit guard passes is "
               "not missing (value 1, INTENDED)"},
    {"id": "R3", "guard": "mapping (s3.3, typed_entry.py)", "fields": ["(literal parser)"],
     "reason": "typed_entry_v2 replaces the round-1 parser by the design line; computed / shared default / outside "
               "refusals are kept, the literal-form ones are superseded by typed_entry_v2's refusals; SHAPE re-applied "
               "on v2 values"},
)

_TYPING_LANG = {".py": "python", ".jl": "julia",
                ".f": "fortran", ".F": "fortran", ".f90": "fortran", ".F90": "fortran", ".f95": "fortran",
                ".F95": "fortran", ".f03": "fortran",
                ".c": "c", ".h": "c", ".cc": "c", ".cpp": "c", ".hpp": "c", ".cxx": "c"}


def file_lang(path) -> str | None:
    """The language of a cited file by its extension (the brief's dispatch, case as listed)."""
    if not isinstance(path, str):
        return None
    return _TYPING_LANG.get(Path(path).suffix)


def parser_lang(path) -> str | None:
    """The lang given to typed_entry_v2 (which has no "c": C files are typed with None)."""
    lang = file_lang(path)
    return None if lang == "c" else lang


# ---------------------------------------------------------------- exact values with intervals

class Val:
    """An exact value, its kind and an exact enclosing interval [lo, hi] (lo <= value <= hi)."""

    __slots__ = ("value", "kind", "lo", "hi")

    def __init__(self, value, kind=RR.INTENDED, lo=None, hi=None):
        self.value = Fraction(value)
        self.kind = kind
        self.lo = self.value if lo is None else Fraction(lo)
        self.hi = self.value if hi is None else Fraction(hi)

    @staticmethod
    def of(t: TV.Typed) -> "Val":
        return Val(t.value, t.kind, t.value - t.bound, t.value + t.bound)

    def _k(self, o):
        return max(self.kind, o.kind, key=RR._RANK.__getitem__)

    @property
    def exact_zero(self):
        return self.lo == self.hi == 0

    def __add__(self, o):
        if self.exact_zero:
            return o
        if o.exact_zero:
            return self
        return Val(self.value + o.value, self._k(o), self.lo + o.lo, self.hi + o.hi)

    def __mul__(self, o):
        if self.exact_zero or o.exact_zero:          # an exact 0 term contributes nothing, whatever the other kind
            return ZERO
        ps = [a * b for a in (self.lo, self.hi) for b in (o.lo, o.hi)]
        return Val(self.value * o.value, self._k(o), min(ps), max(ps))

    def __truediv__(self, o):
        if o.lo <= 0 <= o.hi:
            raise ZeroDivisionError("divisor interval contains 0")
        qs = [a / b for a in (self.lo, self.hi) for b in (o.lo, o.hi)]
        return Val(self.value / o.value, self._k(o), min(qs), max(qs))

    @property
    def radius(self):
        return max(self.hi - self.value, self.value - self.lo)

    def key(self):
        return (self.value, self.kind, self.lo, self.hi)


ONE = Val(1)
ZERO = Val(0)


def canonical_text(value: Fraction, radius: Fraction) -> str | None:
    """The plain decimal d.ddd (>= 1 place) whose rk_box reading is exactly (value, radius), or None."""
    if radius <= 0:
        return None
    k = 0
    while Fraction(5, 10 ** (k + 1)) > radius and k < 400:
        k += 1
    if k < 1 or Fraction(5, 10 ** (k + 1)) != radius or (value * 10 ** k).denominator != 1:
        return None
    t = RB._dec(value, k)
    return t if RB.entry(t) == (value, radius) else None


def to_entry(v: Val, convertible=True) -> RR.Entry:
    """rk_round2.Entry of a Val (see ITEMS in the module docstring)."""
    if v.kind == RR.INTENDED:
        assert v.lo == v.hi == v.value
        return RR.intended(v.value)
    if v.radius == 0:                                # a decimal product with no width left: an exact point
        return RR.Entry(v.value, v.kind, Fraction(0), str(v.value))
    t = canonical_text(v.value, v.radius) if convertible else None
    if t is not None:
        e = RR.written(t)
        assert e.value == v.value and e.radius == v.radius
        return e
    return RR.Entry(v.value, v.kind, v.radius, None)


def entry_json(e: RR.Entry) -> dict:
    return {"value": str(e.value), "kind": e.kind, "radius": str(e.radius), "text": e.text}


# ---------------------------------------------------------------- source helpers

def _file(read_source, cache, path):
    if path not in cache:
        txt = read_source(path) if isinstance(path, str) else None
        cache[path] = LO.FileText(path, txt) if txt is not None else None
    return cache[path]


def _line(f, ln):
    if f is None or not isinstance(ln, int) or isinstance(ln, bool) or not 1 <= ln <= f.nlines:
        return None
    return f.text[slice(*f.line_range(ln))]


def _int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def _unknown(obj, allowed, where):
    return [f"{where}: unknown field '{k}'" for k in sorted(set(obj) - allowed)] if isinstance(obj, dict) else []


_NUM_TOKEN = re.compile(r"(?:\d[\w]*(?:\.[\w]*)?|\.\d[\w]*)(?:[eEdDfF][+-]?\d[\w]*)?")


# ---------------------------------------------------------------- the divisor guard

_DIV_AFTER_BAD = re.compile(r"\s*(?:\*|/|\^|\.|\(|\[|\d|%)")


def _innermost(spans, a, b):
    """The innermost bracket pair (open, close) strictly enclosing [a, b), or None."""
    best = None
    for o, c, _ in spans:
        if o < a and b <= c and (best is None or o > best[0]):
            best = (o, c)
    return best


def divisor_occurrence(f, v, d):
    """(start, end, op_start, group_open, group_close) of the divisor's single occurrence in file f (code view v),
    or a reason (str)."""
    raw = _line(f, d["line"])
    if raw is None:
        return f"divisor line {d['file']}:{d['line']} not in the source"
    s0 = f.line_range(d["line"])[0]
    vline = v[s0:s0 + len(raw)]
    text = d["text"]
    hits = []
    for m in re.finditer(re.escape(text), vline):
        a, b = m.start(), m.end()
        if (a > 0 and re.match(r"[\w.]", vline[a - 1])) or (b < len(vline) and re.match(r"[\w.]", vline[b])):
            continue                                  # not token-aligned
        j = a - 1
        while j >= 0 and vline[j] in " \t":
            j -= 1
        if j < 0 or vline[j] != "/" or (j > 0 and vline[j - 1] == "/"):
            continue                                  # no '/' before it, or '//'
        op = j - 1 if j > 0 and vline[j - 1] == "." else j
        k = op - 1
        while k >= 0 and vline[k] in " \t":
            k -= 1
        if k < 0 or vline[k] not in ")]":
            continue                                  # the '/' does not follow a closing bracket
        if _DIV_AFTER_BAD.match(vline[b:]):
            continue                                  # something else divides or multiplies it
        hits.append((s0 + a, s0 + b, s0 + op, s0 + k))
    if not hits:
        return f"divisor {text!r} not found after a closing bracket and '/' at {d['file']}:{d['line']}"
    if len(hits) > 1:
        return f"divisor {text!r} occurs {len(hits)} times after a bracket and '/' at {d['file']}:{d['line']}"
    a, b, op, close = hits[0]
    opens = [o for o, c, _ in LO.bracket_spans(v) if c == close]
    if not opens:
        return f"no opening bracket for the group divided by {text!r}"
    return a, b, op, opens[0], close


def check_divisor(e, view_of, read_source, files):
    """(problems, Val or None, (file, op_start, end) or None, (open, close) or None)."""
    d = e.get("divisor")
    if d is None:
        return [], None, None, None
    w = f"{e.get('pos')}: divisor"
    if not isinstance(d, dict) or not isinstance(d.get("text"), str) or not isinstance(d.get("file"), str) \
            or not _int(d.get("line")):
        return [f"{w}: not {{text: str, file: str, line: int}}"], None, None, None
    f = _file(read_source, files, d["file"])
    if f is None or f.lang is None:
        return [f"{w}: file {d['file']} not in the source or of no known language"], None, None, None
    occ = divisor_occurrence(f, view_of(d["file"]), d)
    if isinstance(occ, str):
        return [f"{w}: {occ}"], None, None, None
    a, b, op, o, c = occ
    if e.get("file") != d["file"] or not _int(e.get("line")) or not f.line_of(o) <= e["line"] <= f.line_of(c):
        return [f"{w}: the group it divides (lines {f.line_of(o)}-{f.line_of(c)}) does not span the entry's line"], \
            None, None, None
    # the entry itself (its text, its written factors, or its implicit-unit operand) lies inside the group
    u = e.get("implicit_unit")
    if isinstance(u, dict) and isinstance(u.get("operand"), str):
        texts = [u["operand"]]
    elif isinstance(e.get("factors"), list):
        texts = [x for x in e["factors"] if isinstance(x, str)]
    else:
        texts = [e.get("text")] if isinstance(e.get("text"), str) else []
    v = view_of(d["file"])
    s0, e0 = f.line_range(e["line"])
    inside = any(o < s0 + m.start() and s0 + m.end() <= c
                 for t in texts if t for m in re.finditer(re.escape(t), v[s0:e0]))
    if not inside:
        return [f"{w}: the entry {texts!r} does not occur inside the group it divides"], None, None, None
    try:
        t = TV.typed_literal(d["text"], parser_lang(d["file"]))
    except TV.Refused as x:
        return [f"{w}: typed_entry_v2 refused {d['text']!r} ({x.reason})"], None, None, None
    if t.value == 0:
        return [f"{w}: divisor 0"], None, None, None
    if t.value - t.bound <= 0 <= t.value + t.bound:
        return [f"{w}: the divisor's written-precision box contains 0"], None, None, None
    return [], Val.of(t), (d["file"], op, b), (o, c)


# ---------------------------------------------------------------- factor_source

def check_factor_source(e, step, files, read_source):
    fs = e.get("factor_source")
    pos = LO.parse_pos(e.get("pos"))
    facs = e.get("factors")
    w = f"{e.get('pos')}: factor_source"
    applies = step and pos is not None and pos[0] == "beta" and isinstance(facs, list)
    if not applies:
        return [f"{w}: set outside a step-code beta with factors"] if fs is not None else []
    if not isinstance(fs, list):
        return [f"{w}: missing (required for a step-code beta)"]
    if len(fs) != len(facs):
        return [f"{w}: {len(fs)} items for {len(facs)} factors"]
    out = []
    for k, (x, item) in enumerate(zip(facs, fs)):
        bare = isinstance(x, str) and x.strip() == "1"
        if item is None:
            if not bare:
                out.append(f"{w}[{k}]: null for factor {x!r} (only a 1 that no literal writes may be null)")
            continue
        if not (isinstance(item, dict) and isinstance(item.get("file"), str) and
                all(_int(item.get(q)) for q in ("line", "col_start", "col_end"))):
            out.append(f"{w}[{k}]: not {{file, line, col_start, col_end}}")
            continue
        raw = _line(_file(read_source, files, item["file"]), item["line"])
        if raw is None:
            out.append(f"{w}[{k}]: {item['file']}:{item['line']} not in the source")
            continue
        cs, ce = item["col_start"], item["col_end"]
        if not 1 <= cs <= ce <= len(raw):
            out.append(f"{w}[{k}]: columns [{cs}, {ce}] outside the line (length {len(raw)})")
            continue
        if raw[cs - 1:ce] != x:
            out.append(f"{w}[{k}]: columns [{cs}, {ce}] hold {raw[cs - 1:ce]!r}, not the factor {x!r}")
    return out


# ---------------------------------------------------------------- implicit_unit

def _left_ok(v, a, group, call=None):
    """Additive context left of offset a: line start (or a Fortran '&' continuation), '=' / '+=', '+', the '('
    opening `group` (itself in additive context), or, inside the argument list `call` of a cited right-hand-side
    call, its '(' or a ',' at its top level."""
    j = a - 1
    while j >= 0 and v[j] in " \t":
        j -= 1
    if call is not None:
        return j >= 0 and (j == call[0] or (v[j] == "," and call[2](j) == call[:2]) or
                           (v[j] == "+" and not (j > 0 and v[j - 1] in "*/^+-")))
    if j < 0 or v[j] == "\n":
        return True
    if v[j] == "&":
        k = j - 1
        while k >= 0 and v[k] in " \t":
            k -= 1
        return k < 0 or v[k] == "\n"
    if v[j] == "+":
        return not (j > 0 and v[j - 1] in "*/^+-")
    if v[j] == "=":
        p = v[j - 1] if j > 0 else ""
        return p == "+" or p == "" or p not in "=<>!-*/:.%&|^~"
    if v[j] == "(":
        return group is not None and j == group[0] and _left_ok(v, j, None)
    return False


def _right_ok(v, b, group, call=None):
    """Additive context right of offset b: line end, '+', '-', ';', a continuation mark, or the ')' closing
    `group`; inside the argument list `call`: '+', '-', its ')' or a ',' at its top level."""
    j = b
    while j < len(v) and v[j] in " \t":
        j += 1
    if call is not None:
        return j < len(v) and (v[j] in "+-" or j == call[1] or (v[j] == "," and call[2](j) == call[:2]))
    if j >= len(v) or v[j] == "\n" or v[j] in "+-;&\\":
        return True
    return v[j] == ")" and group is not None and j == group[1]


def check_implicit_unit(e, step, view_of, spans_of, read_source, files, group, call_lines=frozenset()):
    """problems; group = the (open, close) offsets of the entry's divisor group or None; call_lines = the (file,
    line) of every rhs_calls item (an operand may stand bare in one argument of a call opened on such a line)."""
    u = e.get("implicit_unit")
    pos = LO.parse_pos(e.get("pos"))
    facs = e.get("factors") if isinstance(e.get("factors"), list) else None
    fs = e.get("factor_source") if isinstance(e.get("factor_source"), list) else None
    w = f"{e.get('pos')}: implicit_unit"
    bare_factor = bool(facs) and any(isinstance(x, str) and x.strip() == "1" and
                                     (fs is None or k >= len(fs) or fs[k] is None) for k, x in enumerate(facs))
    if u is None:
        if step and pos is not None and pos[0] == "beta" and bare_factor:
            return [f"{w}: missing for a factor 1 that no literal writes"]
        return []
    if not (isinstance(u, dict) and isinstance(u.get("operand"), str) and u["operand"].strip()
            and isinstance(u.get("file"), str) and _int(u.get("line"))):
        return [f"{w}: not {{operand: str, file: str, line: int}}"]
    if not step or pos is None or pos[0] not in ("alpha", "beta"):
        return [f"{w}: set outside a step-code alpha or beta"]
    if pos[0] == "alpha" and e.get("text") != "1":
        return [f"{w}: on an alpha whose text is {e.get('text')!r}, not '1'"]
    if pos[0] == "beta" and not bare_factor:
        return [f"{w}: on a beta with no factor 1 that no literal writes"]
    if u["file"] != e.get("file"):
        return [f"{w}: in {u['file']}, the entry in {e.get('file')}"]
    f = _file(read_source, files, u["file"])
    raw = _line(f, u["line"])
    if raw is None or f.lang is None:
        return [f"{w}: {u['file']}:{u['line']} not in the source or of no known language"]
    v = view_of(u["file"])
    spans = spans_of(u["file"])
    s0 = f.line_range(u["line"])[0]
    op = u["operand"]
    found = False
    for m in re.finditer(re.escape(op), v[s0:s0 + len(raw)]):
        a, b = s0 + m.start(), s0 + m.end()
        if a > 0 and re.match(r"[\w.%>]", v[a - 1]):
            continue                                  # the tail of a longer name
        if b < len(v) and re.match(r"[\w.%(\[]", v[b]):
            continue                                  # a longer name, a call or a subscript
        found = True
        inner = _innermost(spans, a, b)
        if inner is not None and inner != group:
            # inside a bracket other than the divisor group: only the argument list of a cited RHS call
            k = inner[0] - 1
            while k >= 0 and v[k] in " \t":
                k -= 1
            if v[inner[0]] != "(" or k < 0 or not re.match(r"\w", v[k]) or \
                    (u["file"], f.line_of(inner[0])) not in call_lines:
                continue
            call = (inner[0], inner[1], lambda j: _innermost(spans, j, j + 1))
            if _left_ok(v, a, None, call) and _right_ok(v, b, None, call) and \
                    (v[:a].rstrip()[-1:] == "+" or v[b:].lstrip()[:1] in ("+", "-")):
                return []                             # one term of a multi-term argument (a stage combination)
            continue
        if _left_ok(v, a, group) and _right_ok(v, b, group):
            return []
    if not found:
        return [f"{w}: operand {op!r} not in the code of {u['file']}:{u['line']}"]
    return [f"{w}: operand {op!r} at {u['file']}:{u['line']} is not bare (only additive context allowed)"]


# ---------------------------------------------------------------- scope

def check_scope(e, files, read_source):
    sc, vn = e.get("scope"), e.get("via_name")
    w = f"{e.get('pos')}: scope"
    if vn is None:
        return [f"{w}: set without via_name"] if sc is not None else []
    if sc is None:
        return [f"{w}: missing (required with via_name)"]
    if not (isinstance(sc, dict) and sc.get("kind") in ("file", "function", "block") and
            (sc.get("name") is None or isinstance(sc.get("name"), str)) and
            _int(sc.get("line_start")) and _int(sc.get("line_end"))):
        return [f"{w}: not {{kind: file|function|block, name, line_start, line_end}}"]
    f = _file(read_source, files, e.get("file"))
    if f is None:
        return [f"{w}: file {e.get('file')} not in the source"]
    a, b = sc["line_start"], sc["line_end"]
    if not 1 <= a <= b <= f.nlines:
        return [f"{w}: lines [{a}, {b}] outside the file"]
    if sc["kind"] == "file" and (sc["name"] is not None or (a, b) != (1, f.nlines)):
        return [f"{w}: kind file needs name null and lines [1, {f.nlines}]"]
    if sc["kind"] == "function":
        if not sc["name"]:
            return [f"{w}: kind function without a name"]
        if not re.search(r"(?<![\w.])" + re.escape(sc["name"]) + r"(?!\w)", _line(f, a)):
            return [f"{w}: function name {sc['name']!r} not on line {a}"]
    use = vn.get("line") if isinstance(vn, dict) else None
    bind = e.get("line")
    if not (_int(use) and _int(bind) and a <= use <= b and a <= bind <= b):
        return [f"{w}: binding line {bind} or use line {use} outside [{a}, {b}]"]
    return []


# ---------------------------------------------------------------- rhs_calls (structure, verbatim)

def check_rhs_calls(art, files, read_source):
    """(problems, occurrences [(file, start, end)] of every time_arg)."""
    rc = art.get("rhs_calls")
    if rc is None:
        return [], []
    if not art.get("step_code"):
        return ["rhs_calls on an artifact that is not step code"], []
    if not isinstance(rc, list):
        return ["rhs_calls is not a list"], []
    s = art.get("stages") if _int(art.get("stages")) else None
    out, occ = [], []
    for n, c in enumerate(rc):
        w = f"rhs_calls[{n}]"
        if not (isinstance(c, dict) and _int(c.get("k")) and isinstance(c.get("file"), str) and _int(c.get("line"))):
            out.append(f"{w}: not {{k: int, file, line: int, time_arg}}")
            continue
        if s is None or not 0 <= c["k"] < s:
            out.append(f"{w}: k = {c['k']} outside 0..s-1")
        if _line(_file(read_source, files, c["file"]), c["line"]) is None:
            out.append(f"{w}: call line {c['file']}:{c['line']} not in the source")
        ta = c.get("time_arg")
        if ta == "absent":
            continue
        if not (isinstance(ta, dict) and isinstance(ta.get("text"), str) and ta["text"].strip()
                and isinstance(ta.get("file"), str) and _int(ta.get("line"))):
            out.append(f"{w}: time_arg is neither \"absent\" nor {{text, file, line}}")
            continue
        f = _file(read_source, files, ta["file"])
        raw = _line(f, ta["line"])
        if raw is None or ta["text"] not in raw:
            out.append(f"{w}: time_arg {ta['text']!r} not verbatim at {ta['file']}:{ta['line']}")
            continue
        args = time_arg_occurrences(raw, ta["text"])
        if not args:
            out.append(f"{w}: time_arg {ta['text']!r} at {ta['file']}:{ta['line']} is not a whole call argument")
            continue
        s0 = f.line_range(ta["line"])[0]
        occ += [(ta["file"], s0 + a, s0 + b) for a, b in args]
    return out, occ


def time_arg_occurrences(raw, text):
    """[(start, end)] of the occurrences of `text` on the line `raw` that are a whole call argument: token-aligned,
    with '(' or ',' (or only whitespace: a continuation line) before it and ')' or ',' (or only whitespace) after."""
    out = []
    for m in re.finditer(re.escape(text), raw):
        a, b = m.start(), m.end()
        if (a > 0 and re.match(r"[\w.]", raw[a - 1]) and re.match(r"[\w.]", text[0])) or \
                (b < len(raw) and re.match(r"\w", raw[b]) and re.match(r"\w", text[-1])):
            continue
        left, right = raw[:a].rstrip(), raw[b:].lstrip()
        if (not left or left[-1] in "(,") and (not right or right[0] in "),"):
            out.append((a, b))
    return out


# ---------------------------------------------------------------- time arguments -> c

_NAME = r"[A-Za-z_]\w*(?:\s*(?:\.|->|%|::)\s*[A-Za-z_]\w*)*"
_TA_TOKEN = re.compile(rf"\s*(?:(?P<rat>\d+\s*//\s*\d+)|(?P<num>{_NUM_TOKEN.pattern})|(?P<name>{_NAME})|"
                       r"(?P<op>//|[-+*/()]))")


class _Unparsed(Exception):
    pass


def _ta_tokens(text):
    out, i = [], 0
    while i < len(text):
        if text[i:].strip() == "":
            break
        m = _TA_TOKEN.match(text, i)
        if not m or m.end() == i:
            raise _Unparsed(f"cannot read {text[i:]!r}")
        if m["rat"]:
            out.append(("num", re.sub(r"\s+", "", m["rat"])))
        elif m["num"]:
            out.append(("num", m["num"]))
        elif m["name"]:
            out.append(("name", re.sub(r"\s+", "", m["name"])))
        else:
            out.append(("op", m["op"]))
        i = m.end()
    if any(t == ("op", "//") for t in out):
        raise _Unparsed("'//' between operands")
    return out


def _split_plus(toks):
    """Top-level '+' terms; '-' anywhere at top level, or an unbalanced bracket, is unparsed."""
    terms, cur, depth = [], [], 0
    for t in toks:
        if t == ("op", "("):
            depth += 1
        elif t == ("op", ")"):
            depth -= 1
            if depth < 0:
                raise _Unparsed("unbalanced ')'")
        if depth == 0 and t == ("op", "+"):
            terms.append(cur)
            cur = []
            continue
        if t == ("op", "-"):
            raise _Unparsed("'-' in the time argument")
        cur.append(t)
    if depth:
        raise _Unparsed("unbalanced '('")
    terms.append(cur)
    if any(not x for x in terms):
        raise _Unparsed("an empty term")
    return terms


def _product(toks, h, lang):
    """(Val coefficient, power of h, number of h occurrences) of a product/quotient token list."""
    pos = [0]

    def factor():
        if pos[0] >= len(toks):
            raise _Unparsed("expression ends early")
        kind, x = toks[pos[0]]
        pos[0] += 1
        if kind == "num":
            try:
                return Val.of(TV.typed_literal(x, lang)), 0, 0
            except TV.Refused as r:
                raise _Unparsed(f"typed_entry_v2 refused {x!r} ({r.reason})")
        if kind == "name":
            if x != h:
                raise _Unparsed(f"name {x!r} is not the step size")
            return ONE, 1, 1
        if x == "(":
            v = term()
            if pos[0] >= len(toks) or toks[pos[0]] != ("op", ")"):
                raise _Unparsed("unclosed '('")
            pos[0] += 1
            return v
        raise _Unparsed(f"unexpected {x!r}")

    def term():
        v, p, n = factor()
        while pos[0] < len(toks) and toks[pos[0]] in (("op", "*"), ("op", "/")):
            op = toks[pos[0]][1]
            pos[0] += 1
            w, q, m = factor()
            if op == "*":
                v, p = v * w, p + q
            else:
                if w.lo <= 0 <= w.hi:
                    raise _Unparsed("division by 0")
                v, p = v / w, p - q
            n += m
        return v, p, n

    v, p, n = term()
    if pos[0] != len(toks):
        raise _Unparsed(f"unexpected {toks[pos[0]][1]!r}")
    return v, p, n


def _bare_name(term):
    return term[0][1] if len(term) == 1 and term[0][0] == "name" else None


def _names(toks):
    return [x for k, x in toks if k == "name"]


def parse_time_args(texts, beta_lines_text, lang_of_arg):
    """{index: (Val c, None) | (None, reason)} for the parseable texts (index -> text), plus (t, h) used."""
    shapes = {}
    for n, text in texts.items():
        try:
            terms = _split_plus(_ta_tokens(text))
            if len(terms) > 2:
                raise _Unparsed("more than two additive terms")
            shapes[n] = terms
        except _Unparsed as x:
            shapes[n] = str(x)
    cand = None
    for n, sh in shapes.items():
        if isinstance(sh, str):
            continue
        here = {x for x in (_bare_name(t) for t in sh) if x}
        cand = here if cand is None else cand & here
    out = {}
    if not cand or len(cand) != 1:
        why = "no name is the time in every argument" if not cand else f"time name ambiguous among {sorted(cand)}"
        return {n: (None, sh if isinstance(sh, str) else why) for n, sh in shapes.items()}, (None, None)
    t = next(iter(cand))
    hs = set()
    for sh in shapes.values():
        if isinstance(sh, str) or len(sh) == 1:
            continue
        e = sh[1] if _bare_name(sh[0]) == t else sh[0]
        hs.update(x for x in _names(e) if x != t)
    h = None
    if len(hs) == 1:
        h = next(iter(hs))
        if not any(re.search(r"(?<![\w.%>])" + re.escape(h).replace(r"\.", r"\s*\.\s*") + r"(?!\w)", L)
                   for L in beta_lines_text):
            h = None
    for n, sh in shapes.items():
        if isinstance(sh, str):
            out[n] = (None, sh)
            continue
        if len(sh) == 1:
            out[n] = (ZERO, None)
            continue
        e = sh[1] if _bare_name(sh[0]) == t else sh[0]
        if h is None:
            out[n] = (None, "no single step-size name occurring on a beta line" if len(hs) <= 1
                      else f"several candidate step-size names {sorted(hs)}")
            continue
        try:
            v, p, cnt = _product(e, h, lang_of_arg(n))
            if cnt != 1 or p != 1:
                raise _Unparsed(f"the step size occurs {cnt} time(s) with power {p}, not once as a factor")
            out[n] = (v, None)
        except _Unparsed as x:
            out[n] = (None, str(x))
    return out, (t, h)


def stage_times_from_calls(art, files, read_source):
    """{'status': 'observed'|'not observed', 'cause', 'c': [Val] | None, 'calls': [...], 't', 'h'}."""
    rc = art.get("rhs_calls")
    s = art["stages"]
    if not rc:
        return {"status": "not observed", "cause": "no_rhs_calls", "c": None, "calls": [], "t": None, "h": None}
    beta_lines = []
    for e in art.get("entries") or []:
        p = LO.parse_pos(e.get("pos"))
        if p and p[0] == "beta":
            L = _line(_file(read_source, files, e.get("file")), e.get("line"))
            if L is not None:
                beta_lines.append(L)
    texts = {n: c["time_arg"]["text"] for n, c in enumerate(rc) if isinstance(c.get("time_arg"), dict)}
    parsed, (t, h) = parse_time_args(texts, beta_lines, lambda n: parser_lang(rc[n]["time_arg"]["file"]))
    calls, per_k = [], {}
    for n, c in enumerate(rc):
        if c.get("time_arg") == "absent":
            calls.append({"k": c["k"], "line": c["line"], "status": "absent"})
            per_k.setdefault(c["k"], []).append("absent")
            continue
        v, why = parsed[n]
        if v is None:
            calls.append({"k": c["k"], "line": c["line"], "text": texts[n], "status": "unparsed", "why": why})
            per_k.setdefault(c["k"], []).append("unparsed")
        else:
            calls.append({"k": c["k"], "line": c["line"], "text": texts[n], "status": "parsed",
                          "c": str(v.value), "kind": v.kind})
            per_k.setdefault(c["k"], []).append(v)
    out = {"status": "not observed", "c": None, "calls": calls, "t": t, "h": h}
    if any("unparsed" in x for x in per_k.values()):
        return {**out, "cause": "time_arg_unparsed"}
    if any("absent" in x for x in per_k.values()):
        return {**out, "cause": "absent"}
    if any(len({v.key() for v in x}) > 1 for x in per_k.values()):
        return {**out, "cause": "time_arg_conflict"}
    if set(per_k) != set(range(s)):
        return {**out, "cause": "rhs_calls_missing_stage", "missing_k": sorted(set(range(s)) - set(per_k))}
    return {**out, "status": "observed", "cause": None, "c": [per_k[k][0] for k in range(s)]}


# ---------------------------------------------------------------- the v1 view and the blanked source

def v1_view(art):
    """The artifact without its v2 fields; implicit-unit alpha entries left out. (view, dropped positions)."""
    a = copy.deepcopy(art)
    a.pop("rhs_calls", None)
    kept, dropped = [], []
    for e in a.get("entries") or []:
        if not isinstance(e, dict):
            kept.append(e)
            continue
        p = LO.parse_pos(e.get("pos"))
        if p and p[0] == "alpha" and isinstance(e.get("implicit_unit"), dict) and a.get("step_code"):
            dropped.append(p)
            continue
        for k in V2_ENTRY:
            e.pop(k, None)
        kept.append(e)
    if isinstance(a.get("entries"), list):
        a["entries"] = kept
    return a, dropped


def blanked_reader(read_source, ranges):
    """read_source with the given {path: [(start, end)]} character ranges replaced by spaces."""
    cache = {}

    def read(path):
        if path not in cache:
            txt = read_source(path)
            cache[path] = LO._blank(txt, ranges.get(path, [])) if txt is not None else None
        return cache[path]
    return read


# ---------------------------------------------------------------- typing

def _typed(text, path, refusals, where):
    try:
        return Val.of(TV.typed_literal(text, parser_lang(path)))
    except TV.Refused as x:
        refusals.append({"where": where, "text": text, "reason": x.reason, "file": path})
        return None


def type_entries(art, entries, divisors, units_ok, refusals):
    """{pos tuple: Val} for every entry (None where a literal is refused; refusals appended)."""
    step = bool(art.get("step_code"))
    vals = {}
    for e in entries:
        p = LO.parse_pos(e.get("pos"))
        if p is None or not isinstance(e.get("text"), str) or e.get("computed") or e.get("outside"):
            continue                                  # computed / outside: refused by the kept round-1 mapping
        path = e.get("file") if isinstance(e.get("file"), str) else art.get("file")
        if p in units_ok and p[0] == "alpha":
            v = ONE
        elif p[0] == "beta" and step and isinstance(e.get("factors"), list):
            v = ONE
            for x in e["factors"]:
                if x.strip() == "1":
                    continue
                fx = _typed(x, path, refusals, f"{e['pos']} factor")
                if fx is None:
                    v = None
                    break
                v = v * fx
        else:
            v = _typed(e["text"], path, refusals, e["pos"])
        if v is not None and p in divisors:
            v = v / divisors[p]
        vals[p] = v
    return vals


def shu_osher_to_butcher(alpha, beta, s):
    """(A rows for stages 1..s as lists of Val, b) from alpha/beta Val dicts; raises ValueError on an alpha row sum
    != 1. u_0 = (0,...,0); u_i = sum_k alpha_ik u_k + beta_ik e_{k+1}."""
    vec = {0: [ZERO] * s}
    for i in range(1, s + 1):
        tot = sum((alpha[(i, k)].value for k in range(i)), Fraction(0))
        if tot != 1:
            raise ValueError(f"sum_k alpha[{i}][k] = {tot}, not 1")
        row = [ZERO] * s
        for k in range(i):
            row = [row[j] + alpha[(i, k)] * vec[k][j] for j in range(s)]
            row[k] = row[k] + beta[(i, k)]
        vec[i] = row
    A = [[vec[i - 1][j] if j < i - 1 else ZERO for j in range(s)] for i in range(1, s + 1)]
    return A, vec[s]


# ---------------------------------------------------------------- one artifact

def evaluate_artifact(art, read_source, S=6, record_problems=(), region_problems=(), meta=None):
    """Round-1 guards (by loader.py) + the v2 guards, typing and items of one artifact. See the module docstring."""
    meta = dict(meta or {})
    view, dropped = v1_view(art) if isinstance(art, dict) else (art, [])
    files = {}
    v2p = {k: [] for k in V2_CAUSES}
    unknown = []
    entries = [e for e in (art.get("entries") or []) if isinstance(e, dict)] if isinstance(art, dict) else []
    step = bool(art.get("step_code")) if isinstance(art, dict) else False
    is_T = isinstance(art, dict) and art.get("type_T") is not False

    # v2 objects' own keys (unknown keys -> schema)
    for e in entries:
        for k, allowed in (("divisor", DIVISOR_FIELDS), ("implicit_unit", UNIT_FIELDS), ("scope", SCOPE_FIELDS)):
            unknown += _unknown(e.get(k), allowed, f"entry {e.get('pos')} {k}")
        if isinstance(e.get("factor_source"), list):
            for n, it in enumerate(e["factor_source"]):
                unknown += _unknown(it, FSRC_FIELDS, f"entry {e.get('pos')} factor_source[{n}]")
    if isinstance(art, dict) and isinstance(art.get("rhs_calls"), list):
        for n, c in enumerate(art["rhs_calls"]):
            unknown += _unknown(c, CALL_FIELDS, f"rhs_calls[{n}]")
            if isinstance(c, dict):
                unknown += _unknown(c.get("time_arg"), TARG_FIELDS, f"rhs_calls[{n}] time_arg")

    v1 = LO.evaluate_artifact(view, read_source, S, record_problems, list(region_problems) + unknown, meta)
    out = {k: v1[k] for k in ("artifact_id", "file", "lines", "form", "type_T", "step_code", "inactive", "ambiguous",
                              "ambiguous_field") if k in v1}
    out.update({**meta, "language": file_lang(art.get("file")) if isinstance(art, dict) else None,
                "v1_row": v1["row"], "v1_causes": v1.get("all_causes"), "guards": {}, "v2_guards": {},
                "relaxed": [], "typing_refusals": [], "items": [], "c": None, "row": None, "cause": None,
                "all_causes": [], "v1_guards": v1.get("guards")})
    if not isinstance(art, dict):
        out["row"], out["cause"], out["all_causes"] = "schema_refusal", "G1 schema other", ["G1 schema other"]
        return out
    if not is_T:
        out["row"] = "not_type_T"
        return out
    g = copy.deepcopy(v1["guards"])
    out["guards"] = g

    # ---------------- v2 field guards
    # the code view the round-1 guards read: comments and strings stripped, or for an inactive artifact the
    # inactive-mode view of its lines and its entries' lines (loader.FileText.inactive_view)
    views, spans = {}, {}
    targets = {}
    if isinstance(art.get("file"), str) and isinstance(art.get("lines"), list) and len(art["lines"]) == 2 \
            and all(_int(x) for x in art["lines"]):
        targets.setdefault(art["file"], set()).update(range(art["lines"][0], art["lines"][1] + 1))
    for e in entries:
        if isinstance(e.get("file"), str) and _int(e.get("line")):
            targets.setdefault(e["file"], set()).add(e["line"])

    def view_of(path):
        if path not in views:
            f = _file(read_source, files, path)
            if f is None or f.lang is None:
                views[path] = f.text if f is not None else ""
            elif art.get("inactive"):
                views[path] = f.inactive_view({x for x in targets.get(path, set()) if 1 <= x <= f.nlines})
            else:
                views[path] = f.active_view()
        return views[path]

    def spans_of(path):
        if path not in spans:
            spans[path] = LO.bracket_spans(view_of(path))
        return spans[path]

    divisors, div_ranges, groups = {}, {}, {}
    for e in entries:
        p = LO.parse_pos(e.get("pos"))
        probs, dv, rng, grp = check_divisor(e, view_of, read_source, files)
        v2p["divisor"] += probs
        if dv is not None and p is not None:
            divisors[p] = dv
            div_ranges.setdefault(rng[0], set()).add((rng[1], rng[2]))
            groups[p] = grp
        v2p["factor_source"] += check_factor_source(e, step, files, read_source)
        v2p["scope"] += check_scope(e, files, read_source)
    rc_probs, ta_occ = check_rhs_calls(art, files, read_source)
    v2p["rhs_calls"] += rc_probs
    call_lines = frozenset((c["file"], c["line"]) for c in art.get("rhs_calls") or []
                           if isinstance(c, dict) and isinstance(c.get("file"), str) and _int(c.get("line")))
    units_ok = set()
    for e in entries:
        p = LO.parse_pos(e.get("pos"))
        pr = check_implicit_unit(e, step, view_of, spans_of, read_source, files, groups.get(p), call_lines)
        v2p["implicit_unit"] += pr
        if not pr and isinstance(e.get("implicit_unit"), dict) and p is not None:
            units_ok.add(p)
    out["v2_guards"] = {k: {"pass": not v, "problems": v} for k, v in v2p.items()}
    # stage times from the time arguments, reported for every step-code artifact whose rhs_calls pass their guard
    # (the item's c uses the same function)
    if step and not rc_probs and _int(art.get("stages")):
        out["c"] = _c_json(stage_times_from_calls(art, files, read_source))

    # ---------------- R1: the occurrence guards from the blanked run
    ranges = {}
    for path, rs in div_ranges.items():
        ranges.setdefault(path, []).extend(sorted(rs))
    for path, a, b in ta_occ:
        ranges.setdefault(path, []).append((a, b))
    if ranges:
        v1b = LO.evaluate_artifact(view, blanked_reader(read_source, ranges), S, record_problems,
                                   list(region_problems) + unknown, meta)
        before = {k: g[k]["pass"] for k in R1_GUARDS}
        for k in R1_GUARDS:
            g[k] = v1b["guards"][k]
        out["relaxed"].append({"id": "R1", "guards": list(R1_GUARDS),
                               "blanked": {p: len(r) for p, r in ranges.items()},
                               "pass_unblanked": before, "pass": {k: g[k]["pass"] for k in R1_GUARDS}})

    # ---------------- R2: G8 for implicit-unit alphas
    if dropped:
        miss = g["G8"]["missing"]
        keep = [m for m in miss if LO.parse_pos(m) not in units_ok]
        out["relaxed"].append({"id": "R2", "guard": "G8", "positions": [m for m in miss if m not in keep]})
        g["G8"] = {**g["G8"], "missing": keep, "pass": not keep}

    # ---------------- R4: G2 for the text "1" of an implicit-unit beta (the operand is checked instead)
    exempt = {f"{e['pos']}: text {'1'!r} not verbatim at {e['file']}:{e['line']}" for e in entries
              if LO.parse_pos(e.get("pos")) in units_ok and e.get("text") == "1"
              and isinstance(e.get("file"), str) and _int(e.get("line"))}
    hit = [x for x in g["G2"]["problems"] if x in exempt]
    if hit:
        rest = [x for x in g["G2"]["problems"] if x not in exempt]
        g["G2"] = {**g["G2"], "problems": rest, "pass": not rest and g["G3"]["pass"], "exempted": hit}
        out["relaxed"].append({"id": "R4", "guard": "G2", "exempted": hit})

    # ---------------- R3: mapping kinds kept / superseded
    mp = g["mapping"]
    kept = [k for k in mp["kinds"] if k.partition(":")[0] in KEPT_MAPPING_KINDS]
    superseded = [k for k in mp["kinds"] if k not in kept]
    g["mapping"] = {**mp, "kinds": kept, "pass": not kept, "superseded_kinds": superseded,
                    "problems": [x for x, k in zip(mp["problems"], mp["kinds"]) if k in kept]
                    if len(mp["problems"]) == len(mp["kinds"]) else mp["problems"]}
    if superseded:
        out["relaxed"].append({"id": "R3", "guard": "mapping", "superseded_kinds": superseded})

    # ---------------- typing (typed_entry_v2) and SHAPE on v2 values
    vals = {}
    if all(g[k]["pass"] for k in ("G1",)):
        vals = type_entries(art, entries, divisors, units_ok, out["typing_refusals"])
    s = art.get("stages") if _int(art.get("stages")) else None
    shp = dict(g["shape"])
    if s is not None:
        for p, v in vals.items():
            if v is not None and LO.out_of_shape(p, s) and v.value != 0:
                shp["pass"] = False
                shp["problems"] = list(shp.get("problems", [])) + [f"{p}: out-of-shape nonzero (v2 value {v.value})"]
    g["shape"] = shp

    # ---------------- row and cause
    order = [("schema_refusal", ("G1",)), ("v2_field_refusal", None), ("verbatim_refusal", ("G2",)),
             ("maximal_literal_refusal", LO.MAXIMAL_GUARDS), ("coverage_refusal", ("G11",)),
             ("incomplete", ("G8",)), ("outside_input_form", LO.OUTSIDE_GUARDS)]

    def causes(row):
        if row == "schema_refusal":
            return [SCHEMA_UNKNOWN if any("unknown field" in x for x in g["G1"]["problems"]) else "G1 schema other"]
        if row == "v2_field_refusal":
            return [V2_CAUSES[k] for k in V2_CAUSES if v2p[k]]
        return LO.causes_of(row, g)

    def fails(row, ks):
        return any(v2p.values()) if ks is None else any(not g[k]["pass"] for k in ks)
    failing = [row for row, ks in order if fails(row, ks)]
    if out["typing_refusals"]:
        failing.append("typing_refusal")
    all_causes = [c for row in failing if row != "typing_refusal" for c in causes(row)]
    all_causes += [f"typed_entry_v2: {r}" for r in dict.fromkeys(x["reason"] for x in out["typing_refusals"])]
    out["all_causes"] = all_causes
    if failing:
        out["row"] = failing[0]
        out["cause"] = (causes(failing[0])[0] if failing[0] != "typing_refusal"
                        else f"typed_entry_v2: {out['typing_refusals'][0]['reason']}")
        return out

    # ---------------- items
    try:
        items = build_items(art, vals, files, read_source)
    except ValueError as x:
        out["row"], out["cause"] = "conversion_refusal", "shu_osher_alpha_sum"
        out["all_causes"] = ["shu_osher_alpha_sum"]
        out["conversion_problem"] = str(x)
        return out
    out["items"] = items
    out["c"] = items[0]["c_status"] if items else None
    out["row"] = "typed"
    return out


def _weakest(entries):
    return RR._kind(entries)


def build_items(art, vals, files, read_source):
    s, aid = art["stages"], art["artifact_id"]
    prov = {}
    for e in art.get("entries") or []:
        p = LO.parse_pos(e.get("pos"))
        if p in vals and vals[p] is not None:
            v = vals[p]
            prov[e["pos"]] = {"file": e.get("file"), "line": e.get("line"), "text": e.get("text"),
                              "factors": e.get("factors"), "divisor": (e.get("divisor") or {}).get("text"),
                              "implicit_unit": (e.get("implicit_unit") or {}).get("operand"),
                              "value": str(v.value), "kind": v.kind, "radius": str(v.radius)}
    if art["form"] == "shu_osher":
        alpha = {(p[1], p[2]): v for p, v in vals.items() if p[0] == "alpha" and not LO.out_of_shape(p, s)}
        beta = {(p[1], p[2]): v for p, v in vals.items() if p[0] == "beta" and not LO.out_of_shape(p, s)}
        Av, bv = shu_osher_to_butcher(alpha, beta, s)
        A = [[to_entry(x, convertible=False) if j < i else RR.intended(0) for j, x in enumerate(r)]
             for i, r in enumerate(Av)]
        b = [to_entry(x, convertible=False) for x in bv]
        st = stage_times_from_calls(art, files, read_source)
        c = [to_entry(x) for x in st["c"]] if st["status"] == "observed" else None
        return [_item(aid, "shu_osher", A, b, c, _c_json(st), prov)]
    A = [[to_entry(vals[("A", i, j)]) if j < i else RR.intended(0) for j in range(1, s + 1)] for i in range(1, s + 1)]
    have_c = [("c", i, None) in vals for i in range(1, s + 1)]
    if all(have_c):
        c = [to_entry(vals[("c", i, None)]) for i in range(1, s + 1)]
        cst = {"status": "observed", "cause": None, "source": "c entries"}
    else:
        c = None
        cst = {"status": "not observed", "cause": "c_partial" if any(have_c) else "c_not_given"}
    b = [to_entry(vals[("b", i, None)]) for i in range(1, s + 1)]
    if art.get("embedded_pair"):
        bh = [to_entry(vals[("b_hat", i, None)]) for i in range(1, s + 1)]
        return [_item(f"{aid}.b", "butcher", A, b, c, cst, prov),
                _item(f"{aid}.bhat", "butcher", [r[:] for r in A], bh, c, cst, prov)]
    return [_item(aid, "butcher", A, b, c, cst, prov)]


def _c_json(st):
    return {k: v for k, v in st.items() if k != "c"} | (
        {"values": [str(x.value) for x in st["c"]], "kinds": [x.kind for x in st["c"]]} if st.get("c") else {})


def _item(iid, src_form, A, b, c, cst, prov):
    return {"id": iid, "source_form": src_form, "A": A, "b": b, "c": c, "c_status": cst,
            "table_kind": _weakest([x for r in A for x in r] + b),
            "table_kind_with_c": _weakest([x for r in A for x in r] + b + c) if c else None, "provenance": prov}


def item_json(it):
    return {**{k: v for k, v in it.items() if k not in ("A", "b", "c")},
            "A": [[entry_json(x) for x in r] for r in it["A"]], "b": [entry_json(x) for x in it["b"]],
            "c": [entry_json(x) for x in it["c"]] if it["c"] else None}


def result_json(r):
    return {**r, "items": [item_json(it) for it in r.get("items") or []]}


# ---------------------------------------------------------------- a record

def record_problems(record):
    """(record-level problems, {region index: problems}, passover_notes count): round-1 G1 on the record without its
    `passover_notes`, plus the v2 check of passover_notes."""
    if not isinstance(record, dict):
        return LO.record_schema(record) + (0,)
    rec = {k: v for k, v in record.items() if k != "passover_notes"}
    rp, gp = LO.record_schema(rec)
    notes = record.get("passover_notes")
    n = 0
    if notes is not None:
        if not isinstance(notes, list):
            rp.append("record: 'passover_notes' is not a list")
        else:
            n = len(notes)
            for k, x in enumerate(notes):
                if not isinstance(x, dict):
                    rp.append(f"passover_notes[{k}]: not an object")
                    continue
                rp += _unknown(x, NOTE_FIELDS, f"passover_notes[{k}]")
    return rp, gp, n


def load_record(record, read_source, chunk=None, S=6) -> list:
    rp, gp, n_notes = record_problems(record)
    out = []
    meta = {"repository": record.get("repository") if isinstance(record, dict) else None,
            "commit": record.get("commit") if isinstance(record, dict) else None, "chunk": chunk,
            "passover_notes": n_notes}
    for n, r in enumerate(record.get("regions") or [] if isinstance(record, dict) else []):
        if not isinstance(r, dict):
            continue
        for a in r.get("artifacts") or []:
            out.append(evaluate_artifact(a, read_source, S, rp, gp.get(n, []), {**meta, "region": r.get("id")}))
    return out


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
