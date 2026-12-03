"""Round-1 loader: adjudicated T records + pinned source -> typed originals, or exactly one refusal row per artifact.

Implements benchmark/ARTIFACT_PREREG.md sections 3.1-3.3 (reading rule, the literal-to-typed mapping) for the
ORIGINAL harvested T artifacts, behind guards G1-G11 (numbers kept for traceability with the team's design notes).
This docstring is the rule text; the code implements what it says and the tests check each sentence that has a
fixture.

    uv run python benchmark/artifact_harvest/loader.py RECORD.json --clones DIR [--S 6]   # one JSON line per artifact

INPUTS. An adjudicated record (the schema of briefs/extractor_T.md, plus the adjudicator's fields of
briefs/adjudicator_T.md) and the pinned source. Source text is read ONLY as `git -C <clone> show <commit>:<path>` (never
a working tree): `GitSource`. Tests pass a dict-backed reader with synthetic files instead.

ROWS. Each artifact lands in exactly one row of this fixed list, in this precedence order:

    not_type_T > schema_refusal > verbatim_refusal > maximal_literal_refusal > coverage_refusal > incomplete >
    outside_input_form > typed

not_type_T: `type_T` false (counted, not loaded; no guard runs). For every other artifact EVERY guard is evaluated
and stored (pass/fail with details), also after the first failure, so the report can count refusals by each guard
ALONE. Tags on every artifact: repository, chunk, step_code (T in tables vs T in step code), inactive, the
adjudicator's `ambiguous` (absent counts as not set), and, for typed artifacts only, SEEN.

G1 SCHEMA WHITELIST. Exactly the fields of the two briefs, at every level:
  record: repository, commit, regions, counts, matching, unmatched;
  region: id, outcome, reason, note, artifacts;
  artifact: artifact_id, form, type_T, step_code, inactive, name_in_code, file, lines, stages, embedded_pair,
    entries, implicit_zeros, attached_text, remarks, found_by_adjudicator, ambiguous, doc_code_mismatch, note (the
    adjudicator brief asks for the reason of `ambiguous` in `note`);
  entry: pos, text, factors, file, line, via_name, computed, outside; via_name: name, line;
  attached_text item: file, lines, text; matching item: artifact_id, P_id, Q_id, L_id; unmatched: P, Q, L;
  counts: regions, with_artifacts, passover_by_reason, artifacts, artifacts_type_T, step_code, inactive, entries,
    computed_entries, found_by_adjudicator, ambiguous, doc_code_mismatch.
  `doc_code_mismatch` is null or an object whose content the brief leaves free ("with both positions"): not
  whitelisted inside. Any unknown field (e.g. `divisors`, `divisor`, `implicit_unit`, any unknown key inside an
  entry) -> schema_refusal with the field's name and level logged. An unknown field at record level refuses every
  artifact of the record; at region level every artifact of the region. Also schema_refusal: a required field
  missing (artifact: artifact_id, form, type_T, file, lines, stages, entries; entry: pos, text, file, line), a field
  of the wrong JSON type, a type-T artifact whose form is not butcher or shu_osher, a `pos` not of the forms
  A[i][j], b[i], b_hat[i], c[i] (Butcher) or alpha[i][k], beta[i][k] (Shu-Osher) or out of range (1 <= i, j <= s;
  1 <= i <= s, 0 <= k <= i - 1), a repeated pos, b_hat without embedded_pair, `factors` on anything but a beta
  entry of a step_code artifact.

G2 VERBATIM. Every entry `text` and every `factors` element occurs verbatim in the pinned source, starting on its
  cited file:line (a multi-line literal starts on that line). An occurrence must be token-aligned: no numeric
  literal token of the source is cut by it and it is not the tail of a name ("1" inside "1.0" or "u1" is not an
  occurrence of "1"). A `via_name` entry's text is checked at its binding line, and the name must occur as an
  identifier on the via_name line. Miss -> verbatim_refusal. The only exception is G3.

G3 BARE UNIT (the ONLY non-verbatim text accepted). A factor text exactly "1" with no occurrence as a value token in
  the code of its cited line (after comment/string stripping; a subscript or excluded integer is not a value; a "1"
  in a comment is not code) is a bare unit. It is accepted only if all hold:
  (i) it is an element of `factors` of a beta entry of a step_code artifact;
  (ii) the cited line, after comment/string stripping, contains exactly one call, found by
       (?<![\\w.>])(?:[A-Za-z_]\\w*(?:\\.|->))*(?P<op>[A-Za-z_]\\w*)\\s*\\(
       with op not in {if, for, while, switch, return, elif, sizeof};
  (iii) op is the same for every bare-unit factor of the artifact (the section-12 step-code rule: every stage calls
       the same right-hand-side operator);
  (iv) the line has no numeric literal adjacent to that call as a multiplier: no match of
       <NUM>\\s*\\*\\s*(?:[\\w.]+(?:\\.|->))*op\\s*\\(   nor of   op\\s*\\([^;]*\\)\\s*\\*\\s*<NUM>
       (NUM = the G11 literal token of the file's language).
  Non-verbatim text anywhere else (Butcher entries, alpha, an entry's own text) -> verbatim_refusal. A G3 failure
  is a verbatim_refusal.

G4 IMPLICIT UNIT ALPHA. u1 = u0 + dt*L(u0) has no form in the frozen schema: an alpha recorded anyway as
  non-verbatim text is refused by G2/G3; one not recorded is a missing position (G8).

G8 NO DEFAULTING. The ONLY positions the loader fills are the structural zeros of a Butcher A (on and above the
  diagonal), counted. Any other position not present (A below the diagonal, b, b_hat of a declared pair, any
  Shu-Osher alpha[i][k] or beta[i][k], step-code terms absent from the code included) -> incomplete, the missing
  positions listed. Consequence, stated and not fixed: most step-code artifacts land in incomplete (a bare Euler
  stage writes no literal), as prereg section 12 says of the step_code row. Nodes c are optional (s1.3): c entries
  pass through every guard (their literals count as consumed) but are not given to either checker (the item form
  of benchmark/crosscheck_rk has no c).

G10 MAXIMAL LITERAL. An entry's text (or a factor's) must be a maximal literal expression on its line, after
  stripping: the nearest token on each side may not be `*`, `/`, `^`, `**` or `//` (nor their Julia dotted forms),
  nor a name or call joined to the literal by an operator (so `+`, `-` and every other operator next to the
  literal refuse it; a leading sign of the text must be unary). Commas, brackets, braces, `=`, `;`, `:`, line ends
  (incl. continuation marks `&`, `\\`) are fine; so is a name or literal separated only by whitespace with no
  operator between (Julia matrix literals `[0 0; 1//2 0]`, `return 0.5`), but not one glued to the literal
  (Julia `2x`). Fortran `(/ ... /)` and the slashes of a DATA statement are brackets.
  ONE exception, step code only: an alpha text or a beta factor may be joined by `*` to a single operand (a name, a
  call or a bracketed group, with any trailing subscripts/arguments) whose own literals are consumed by other
  entries/factors of the same artifact, provided the literal's other side is `+`, `-`, `=`, `(`, `,` or a line
  end, and the operand's far side is not again `*`, `/`, `^`, `**` or `//` (a single operand, so `0.5*dt*L(u)`
  is refused). A `/` adjacent on either side is always a refusal unless the whole quotient is the recorded text.
  JUSTIFICATION: the exception is safe because every literal of the operand is itself consumed by another
  entry/factor of the artifact (G11: by an entry or factor text other than this one, or as an RHS subscript that
  equals a component of a recorded position on the line), so no scale can hide behind the `*`: a literal factor
  inside the operand would have to be recorded, and a quotient or power next to it is refused outright.
  Fixtures: the w0551 record (`divisors`, G1), `0.5*x/3`, `0.5/denom`, `0.25*(u1 + dt*L(u1))` (accepted),
  `u1/3.0` with "1" recorded or nothing recorded (refused).

G11 LITERAL COVERAGE (all type-T artifacts). Every numeric literal token inside the artifact's `lines` range, plus
  each entry's own line, must be consumed by an entry or factor text: token-level, by position on the line, not
  by value. Each entry text and each non-bare factor is one claimant that occupies one token-aligned occurrence
  of its text starting on its own line and consumes the value tokens inside it; one claimant cannot occupy two
  places, so two `0.5` tokens need two `0.5` claimants (a step-code alpha and the beta factor distributed from the
  same literal are two claimants and may share its token). Otherwise coverage_refusal, with the unconsumed tokens.
  LEXICAL PASS first, the same pass for all four exclusions below:
  (i) comments stripped per language: C/C++/CUDA `//`, `/* */`; Fortran `!` outside strings, and in fixed form
      (.f, .for, .f77, any case) a `c`, `C`, `*` or `!` in column 1; Python `#`; Julia `#` and nested `#= =#`.
  (d) string literals and Python/Julia docstrings stripped in the same pass, WHOLE string tokens only: Python
      '..', "..", triple-quoted, prefixes r/b/f/u (and rb, br, fr, rf); Julia "..", triple-quoted, char literals
      (a `'` right after a name, a closing bracket, a digit, `.` or `'` is the transpose operator); C strings and
      char literals (and R"(..)"); Fortran '..' and "..". A `lines` range that is empty of code after stripping
      -> coverage_refusal with reason `no_code` (no artifact), never a pass.
      For `inactive` artifacts (commented-out code, docstring tables) the pass instead removes only the comment
      markers (the marker run, e.g. `//`, `///`, `#`, `!>`, a fixed-form column-1 `c`, `/*`, `*/` and the leading
      `*` of block-comment lines) and the enclosing docstring's delimiters, of the comments and docstrings that
      touch the artifact's lines, then tokenises the remaining text as code of that language (comments and strings
      inside it are stripped again); the counts of this mode are reported separately.
  (ii) integer subscripts on an assignment LHS ONLY: integer literals inside name(...)/name[...] left of the first
      top-level assignment operator (`=`, `.=`, `+=`, ...; not `==`, `<=`, `>=`, `!=`, `=>`, Fortran `/=`; not
      inside brackets, so not the `=` of a keyword argument). RHS subscripts and offsets (u(i-1), u[j+2], U[0])
      are NEVER excluded: an integer in an RHS subscript (`[...]` after a name in C, Python and Julia; `(...)` after
      a name in Fortran) is consumed only if it equals a component of the recorded position of an entry/factor on
      that same line, in the artifact's base. Components are the positions' 0-based indices: Butcher A[i][j]
      gives i-1 and j-1, b[i]/b_hat[i]/c[i] give i-1; Shu-Osher alpha[i][k]/beta[i][k] give i and k (stage
      vectors u(0)..u(s)). Base 0 compares the integer with a component, base 1 with a component + 1. The base is
      fixed ONCE per artifact: the frozen schema has no structured field stating a convention, so it is taken from
      the artifact's first RHS-subscript integer that matches under exactly one base (if none decides, base 0 if
      every one matches under it, else base 1); a token that matches only under the other base -> refusal
      (`base_conflict`): choosing the base per line doubles the chance of a spurious match, which this guard exists
      to stop. The base used is recorded and counted. A step-code line whose RHS stage index matches no component
      -> refusal (the T analogue of a stencil offset that disagrees with its recorded position).
  (iii) shape/type parameters only INSIDE type-parameter brackets or declaration shape specs: Julia `{...}` right
      after a name (SMatrix{4,4,Float64}); Fortran dimension(...), real(8)/integer(4)/... kind parentheses,
      real*8-style lengths, kind=8, len=.., and the declarator shapes of a declaration (after `::` up to its `=`,
      or a whole old-style declaration line); C array sizes in a declarator (`double a[4][4]`). The values of
      `SMatrix{4,4}(...)` stay on the range.
  TOKENIZER, one literal each: Fortran `0.5d0`, `1.5d-3`, `1.0_dp`, `1.0_rk`, `0.5_wp` (the kind suffix is part of
  the token, never a free integer); C `1.0f`, `2.0L`, `3u`; Julia `1//2` (one rational token), `2.0f0`, `1e-3`,
  `0x1p-3` (hex -> a token, consumed or refused); Python `1e-3`, `1_000.0`. Exponents in code (`x^2`, `dt**2`,
  `pow(x,2)`) are literals: consumed or refused, never excluded.
  Reported per run: artifacts refused by G11 alone; hit counts of (i), (d), (ii), (iii); inactive-mode count.
  A hit of (i) or (d) is a literal token of the raw text on the artifact's lines that the pass removed, counted
  under (i) if it stood in a comment and under (d) if in a string; a hit of (ii) or (iii) is an integer token so
  classified. `no_code` applies to active artifacts (an inactive range is read as code by construction).
  Not excluded, so consumed or refused (stated, not fixed here): Fortran fixed-form statement labels (columns
  1-5), continuation marks in column 6 and sequence numbers past column 72; C++ template arguments
  (std::array<double, 4>); Cython declarators in .pyx files (read as Python).

MAPPING (prereg s3.3), after the guards pass. Each entry text (its resolved literal for a via_name entry) ->
  - a reading-rule literal -> typed_entry(text, S) as written (physverify/typed_entry.py; a bare point such as
    "1." is refused there and is outside the input form);
  - a quotient of two reading-rule literals ("1.0/6.0", Julia "1//6", optional parentheses around each operand)
    -> exact iff both operands are exact, else outside_input_form;
  - a decimal exponent ("1.5e-3", "1.5d-3", Julia "2.0f0") is rewritten by moving the point, keeping the
    significant digits and the place of the last digit ("0.0015"), counted; if the last digit would land left of
    the point with S or more significant digits no decimal text keeps its box: outside_input_form;
  - kind suffixes (Fortran "_dp", "_8", and "d0") and C suffixes ("f", "L", "u") are stripped, counted;
  - an integer quotient in a language where it truncates (C, C++, CUDA, Fortran: `1/6` with both operands integer;
    Python 2 is not detectable and not flagged) is counted and LISTED, and the rational reading is used (s3.3);
  - a step-code beta is the product of its factors: all exact -> the exact product; exactly one box factor and all
    others exactly 1 -> that box; anything else -> outside_input_form (counted);
  - `computed: true`, `outside: true`, an unresolvable name, any other arithmetic -> outside_input_form.
  An embedded pair gives two typed objects (A, b) and (A, b_hat), ids `<artifact>.b` and `<artifact>.bhat`.
  The typed object is the item form of benchmark/crosscheck_rk (make_items.py / run.py): {"id", "form", "raw",
  "stages", "known_order": None, "variant": "original"}, raw = {"A", "b"} (s x s, structural zeros "0") or
  {"alpha", "beta"} (row i has i entries), every entry its reading text, so run.typed_input takes it unchanged.

SEEN (typed artifacts only): tools/seen_match.match against every item of benchmark/crosscheck_rk/items.jsonl
({form: raw}); SEEN.jsonl rows carry only their normalized form, so they are compared as
benchmark/crosscheck_rk/make_seen.py compares such rows (seen_match._forms_meet in the canonical stage order).
"""

from __future__ import annotations

import argparse
import bisect
import json
import re
import subprocess
import sys
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
for _p in (str(ROOT), str(ROOT / "tools")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from physverify.typed_entry import typed_entry          # noqa: E402
import seen_match as SEENM                               # noqa: E402

ROWS = ("not_type_T", "schema_refusal", "verbatim_refusal", "maximal_literal_refusal", "coverage_refusal",
        "incomplete", "outside_input_form", "typed")
GUARD_OF_ROW = {"schema_refusal": "G1", "verbatim_refusal": "G2", "maximal_literal_refusal": "G10",
                "coverage_refusal": "G11", "incomplete": "G8", "outside_input_form": "mapping"}

# ---------------------------------------------------------------- G1: the schema whitelist

RECORD_FIELDS = {"repository", "commit", "regions", "counts", "matching", "unmatched"}
REGION_FIELDS = {"id", "outcome", "reason", "note", "artifacts"}
ARTIFACT_FIELDS = {"artifact_id", "form", "type_T", "step_code", "inactive", "name_in_code", "file", "lines",
                   "stages", "embedded_pair", "entries", "implicit_zeros", "attached_text", "remarks",
                   "found_by_adjudicator", "ambiguous", "doc_code_mismatch", "note"}
ENTRY_FIELDS = {"pos", "text", "factors", "file", "line", "via_name", "computed", "outside"}
VIA_FIELDS = {"name", "line"}
ATTACHED_FIELDS = {"file", "lines", "text"}
MATCHING_FIELDS = {"artifact_id", "P_id", "Q_id", "L_id"}
UNMATCHED_FIELDS = {"P", "Q", "L"}
COUNT_FIELDS = {"regions", "with_artifacts", "passover_by_reason", "artifacts", "artifacts_type_T", "step_code",
                "inactive", "entries", "computed_entries", "found_by_adjudicator", "ambiguous", "doc_code_mismatch"}

_POS_2 = re.compile(r"(A|alpha|beta)\[(\d+)\]\[(\d+)\]")
_POS_1 = re.compile(r"(b|b_hat|c)\[(\d+)\]")


def _unknown(obj, allowed, where):
    if not isinstance(obj, dict):
        return [f"{where}: not an object"]
    return [f"{where}: unknown field '{k}'" for k in sorted(set(obj) - allowed)]


def record_schema(record) -> tuple[list, dict]:
    """(record-level problems, {region index: region-level problems})."""
    rec = _unknown(record, RECORD_FIELDS, "record")
    for k, allowed in (("counts", COUNT_FIELDS), ("unmatched", UNMATCHED_FIELDS)):
        if isinstance(record, dict) and record.get(k) is not None:
            rec += _unknown(record[k], allowed, k)
    if isinstance(record, dict):
        for n, m in enumerate(record.get("matching") or []):
            rec += _unknown(m, MATCHING_FIELDS, f"matching[{n}]")
    reg = {}
    regions = record.get("regions") if isinstance(record, dict) else None
    if not isinstance(regions, list):
        rec.append("record: 'regions' missing or not a list")
        return rec, reg
    for n, r in enumerate(regions):
        reg[n] = _unknown(r, REGION_FIELDS, f"region {r.get('id') if isinstance(r, dict) else n}")
    return rec, reg


def parse_pos(pos):
    """('A', i, j) | ('b', i, None) | ... or None."""
    if not isinstance(pos, str):
        return None
    m = _POS_2.fullmatch(pos)
    if m:
        return (m[1], int(m[2]), int(m[3]))
    m = _POS_1.fullmatch(pos)
    if m:
        return (m[1], int(m[2]), None)
    return None


def artifact_schema(a) -> list:
    """G1 at artifact and entry level (unknown fields, required fields, types, positions)."""
    out = _unknown(a, ARTIFACT_FIELDS, "artifact")
    if not isinstance(a, dict):
        return out
    for k in ("artifact_id", "form", "type_T", "file", "lines", "stages", "entries"):
        if k not in a:
            out.append(f"artifact: required field '{k}' missing")
    types = {"artifact_id": str, "form": str, "type_T": bool, "step_code": bool, "inactive": bool, "file": str,
             "embedded_pair": bool, "found_by_adjudicator": bool, "ambiguous": bool, "entries": list,
             "attached_text": list}
    for k, t in types.items():
        if a.get(k) is not None and not isinstance(a[k], t):
            out.append(f"artifact: field '{k}' is not {t.__name__}")
    if a.get("stages") is not None and (not isinstance(a["stages"], int) or isinstance(a["stages"], bool)
                                        or a["stages"] < 1):
        out.append("artifact: 'stages' is not a positive integer")
    ln = a.get("lines")
    if ln is not None and not (isinstance(ln, list) and len(ln) == 2 and all(isinstance(x, int) for x in ln)
                               and 1 <= ln[0] <= ln[1]):
        out.append("artifact: 'lines' is not [first, last]")
    for n, t in enumerate(a.get("attached_text") or []):
        out += _unknown(t, ATTACHED_FIELDS, f"attached_text[{n}]")
    if a.get("form") not in ("butcher", "shu_osher"):
        out.append(f"artifact: type-T form {a.get('form')!r} is not butcher or shu_osher")
        return out
    s = a.get("stages") if isinstance(a.get("stages"), int) else None
    seen = set()
    for n, e in enumerate(a.get("entries") or []):
        w = f"entry {n} ({e.get('pos') if isinstance(e, dict) else '?'})"
        out += _unknown(e, ENTRY_FIELDS, w)
        if not isinstance(e, dict):
            continue
        for k in ("pos", "text", "file", "line"):
            if k not in e:
                out.append(f"{w}: required field '{k}' missing")
        if "text" in e and not isinstance(e["text"], str):
            out.append(f"{w}: 'text' is not a string")
        if "line" in e and (not isinstance(e["line"], int) or isinstance(e["line"], bool) or e["line"] < 1):
            out.append(f"{w}: 'line' is not a positive integer")
        if "file" in e and not isinstance(e["file"], str):
            out.append(f"{w}: 'file' is not a string")
        for k in ("computed", "outside"):
            if e.get(k) is not None and not isinstance(e[k], bool):
                out.append(f"{w}: '{k}' is not a bool")
        if e.get("via_name") is not None:
            v = e["via_name"]
            out += _unknown(v, VIA_FIELDS, f"{w} via_name")
            if not (isinstance(v, dict) and isinstance(v.get("name"), str) and isinstance(v.get("line"), int)):
                out.append(f"{w}: via_name needs a name (str) and a line (int)")
        p = parse_pos(e.get("pos"))
        if p is None:
            out.append(f"{w}: pos {e.get('pos')!r} is not of the schema's forms")
            continue
        key, i, j = p
        if a["form"] == "butcher" and key not in ("A", "b", "b_hat", "c"):
            out.append(f"{w}: {key} in a Butcher artifact")
        if a["form"] == "shu_osher" and key not in ("alpha", "beta"):
            out.append(f"{w}: {key} in a Shu-Osher artifact")
        if s is not None:
            if key in ("alpha", "beta"):
                ok = 1 <= i <= s and 0 <= j <= i - 1
            elif key == "A":
                ok = 1 <= i <= s and 1 <= j <= s
            else:
                ok = 1 <= i <= s
            if not ok:
                out.append(f"{w}: position out of range for {s} stages")
        if p in seen:
            out.append(f"{w}: position recorded twice")
        seen.add(p)
        if key == "b_hat" and not a.get("embedded_pair"):
            out.append(f"{w}: b_hat without embedded_pair")
        if "factors" in e:
            f = e["factors"]
            if not (isinstance(f, list) and f and all(isinstance(x, str) for x in f)):
                out.append(f"{w}: 'factors' is not a non-empty list of strings")
            if key != "beta" or not a.get("step_code"):
                out.append(f"{w}: 'factors' outside a step-code beta")
    return out


# ---------------------------------------------------------------- source access

class GitSource:
    """Reads files ONLY as `git -C clone show commit:path` (never the working tree); cached."""

    def __init__(self, clone: Path, commit: str):
        self.clone, self.commit, self.cache = Path(clone), commit, {}

    def has_commit(self) -> bool:
        p = subprocess.run(["git", "-C", str(self.clone), "cat-file", "-e", f"{self.commit}^{{commit}}"],
                           capture_output=True)
        return p.returncode == 0

    def __call__(self, path: str):
        if path not in self.cache:
            p = subprocess.run(["git", "-C", str(self.clone), "show", f"{self.commit}:{path}"], capture_output=True)
            if p.returncode != 0:
                self.cache[path] = None
            else:
                try:
                    self.cache[path] = p.stdout.decode("utf-8")
                except UnicodeDecodeError:
                    self.cache[path] = p.stdout.decode("latin-1")
        return self.cache[path]


# ---------------------------------------------------------------- languages and the lexical pass

LANG_BY_EXT = {".py": "python", ".pyx": "python", ".jl": "julia",
               ".c": "c", ".h": "c", ".cc": "c", ".cpp": "c", ".cxx": "c", ".c++": "c", ".hh": "c", ".hpp": "c",
               ".hxx": "c", ".cu": "c", ".cuh": "c",
               ".f": "fortran_fixed", ".for": "fortran_fixed", ".f77": "fortran_fixed",
               ".f90": "fortran", ".f95": "fortran", ".f03": "fortran", ".f08": "fortran"}


def lang_of(path: str) -> str | None:
    return LANG_BY_EXT.get(Path(path).suffix.lower())


@dataclass
class Span:
    start: int
    end: int
    kind: str                    # comment | string | docstring
    markers: list = field(default_factory=list)   # [(s, e)] removed in inactive mode


def _close(t, j, q, multiline, doubled=False):
    """End offset (after the closing quote q) of a string body starting at j; unterminated -> line end."""
    n = len(t)
    k = j
    while k < n:
        c = t[k]
        if c == "\\" and not doubled:
            k += 2
            continue
        if t.startswith(q, k):
            if doubled and t.startswith(q + q, k):
                k += 2 * len(q)
                continue
            return k + len(q), True
        if c == "\n" and not multiline:
            return k, False
        k += 1
    return n, False


def _string_span(t, i, body_start, q, kind, multiline, doubled=False):
    end, closed = _close(t, body_start, q, multiline, doubled)
    marks = [(i, body_start)] + ([(end - len(q), end)] if closed else [])
    return Span(i, end, kind, marks), end


_PY_STR = re.compile(r"(?i)(?:rb|br|fr|rf|r|b|u|f)?('''|\"\"\"|'|\")")


def _lex_python(t):
    spans, i, n = [], 0, len(t)
    while i < n:
        c = t[i]
        if c == "#":
            j = t.find("\n", i)
            j = n if j < 0 else j
            k = i
            while k < j and t[k] == "#":
                k += 1
            spans.append(Span(i, j, "comment", [(i, k)]))
            i = j
            continue
        if c in "'\"" or (c.isalpha() and (i == 0 or not (t[i - 1].isalnum() or t[i - 1] == "_"))):
            m = _PY_STR.match(t, i)
            if m:
                q = m[1]
                sp, i = _string_span(t, i, m.end(), q, "docstring" if len(q) == 3 else "string", len(q) == 3)
                spans.append(sp)
                continue
        if c.isalnum() or c == "_":
            j = i
            while j < n and (t[j].isalnum() or t[j] == "_"):
                j += 1
            i = j
            continue
        i += 1
    return spans


_JL_CHAR = re.compile(r"'(?:\\[^'\n]{1,10}|[^'\\\n])'")


def _lex_julia(t):
    spans, i, n = [], 0, len(t)
    while i < n:
        c = t[i]
        if t.startswith("#=", i):
            depth, k, marks = 1, i + 2, [(i, i + 2)]
            while k < n and depth:
                if t.startswith("#=", k):
                    depth += 1
                    marks.append((k, k + 2))
                    k += 2
                elif t.startswith("=#", k):
                    depth -= 1
                    marks.append((k, k + 2))
                    k += 2
                else:
                    k += 1
            spans.append(Span(i, k, "comment", marks))
            i = k
            continue
        if c == "#":
            j = t.find("\n", i)
            j = n if j < 0 else j
            k = i
            while k < j and t[k] == "#":
                k += 1
            spans.append(Span(i, j, "comment", [(i, k)]))
            i = j
            continue
        if t.startswith('"""', i):
            sp, i = _string_span(t, i, i + 3, '"""', "docstring", True)
            spans.append(sp)
            continue
        if c == '"':
            sp, i = _string_span(t, i, i + 1, '"', "string", True)
            spans.append(sp)
            continue
        if c == "'":
            prev = t[i - 1] if i else ""
            if prev and (prev.isalnum() or prev in "_)]}'."):
                i += 1                                   # transpose
                continue
            m = _JL_CHAR.match(t, i)
            if m:
                spans.append(Span(i, m.end(), "string", [(i, i + 1), (m.end() - 1, m.end())]))
                i = m.end()
                continue
            i += 1
            continue
        if c.isalnum() or c == "_":
            j = i
            while j < n and (t[j].isalnum() or t[j] == "_"):
                j += 1
            i = j
            continue
        i += 1
    return spans


_C_RAW = re.compile(r'R"([^()\\ \n]{0,16})\(')


def _lex_c(t):
    spans, i, n = [], 0, len(t)
    while i < n:
        c = t[i]
        if t.startswith("//", i):
            j = t.find("\n", i)
            j = n if j < 0 else j
            k = i + 2
            while k < j and t[k] in "/!<":
                k += 1
            spans.append(Span(i, j, "comment", [(i, k)]))
            i = j
            continue
        if t.startswith("/*", i):
            j = t.find("*/", i + 2)
            end = n if j < 0 else j + 2
            k = i + 2
            while k < end and t[k] in "*!<" and not t.startswith("*/", k):
                k += 1
            marks = [(i, k)]
            if j >= 0:
                marks.append((j, j + 2))
            for m in re.finditer(r"\n([ \t]*)\*(?!/)", t[i:j if j >= 0 else n]):
                s = i + m.start(1) + len(m[1]) + 1
                marks.append((s, s + 1))
            spans.append(Span(i, end, "comment", marks))
            i = end
            continue
        if c == "R" and (i == 0 or not (t[i - 1].isalnum() or t[i - 1] == "_")):
            m = _C_RAW.match(t, i)
            if m:
                close = ")" + m[1] + '"'
                j = t.find(close, m.end())
                end = n if j < 0 else j + len(close)
                spans.append(Span(i, end, "string", [(i, m.end())] + ([(j, end)] if j >= 0 else [])))
                i = end
                continue
        if c == '"':
            sp, i = _string_span(t, i, i + 1, '"', "string", False)
            spans.append(sp)
            continue
        if c == "'":
            prev = t[i - 1] if i else ""
            if prev and (prev.isalnum() or prev == "_"):
                i += 1                                   # digit separator or similar
                continue
            sp, i = _string_span(t, i, i + 1, "'", "string", False)
            spans.append(sp)
            continue
        if c.isalnum() or c == "_":
            j = i
            while j < n and (t[j].isalnum() or t[j] == "_"):
                j += 1
            i = j
            continue
        i += 1
    return spans


def _lex_fortran(t, fixed):
    spans, pos = [], 0
    for line in t.split("\n"):
        ls = pos
        pos += len(line) + 1
        if fixed and line[:1] in ("c", "C", "*", "!"):
            k = 1
            while k < len(line) and line[k] in "!><$":
                k += 1
            spans.append(Span(ls, ls + len(line), "comment", [(ls, ls + k)]))
            continue
        i = 0
        while i < len(line):
            c = line[i]
            if c in "'\"":
                sp, end = _string_span(t, ls + i, ls + i + 1, c, "string", False, doubled=True)
                spans.append(sp)
                i = end - ls
                continue
            if c == "!":
                k = i + 1
                while k < len(line) and line[k] in "!><$":
                    k += 1
                spans.append(Span(ls + i, ls + len(line), "comment", [(ls + i, ls + k)]))
                break
            i += 1
    return spans


def lex(text: str, lang: str) -> list:
    """Comment and string spans of one file (the lexical pass of G11 (i) and (d))."""
    if lang == "python":
        return _lex_python(text)
    if lang == "julia":
        return _lex_julia(text)
    if lang == "c":
        return _lex_c(text)
    if lang in ("fortran", "fortran_fixed"):
        return _lex_fortran(text, lang == "fortran_fixed")
    raise ValueError(f"no lexer for {lang!r}")


def _blank(text, ranges):
    """text with the characters of ranges replaced by spaces (newlines kept, so offsets and lines stay)."""
    if not ranges:
        return text
    out, last = [], 0
    for s, e in sorted(ranges):
        if s < last:
            s = last
        if e <= s:
            continue
        out.append(text[last:s])
        out.append(re.sub(r"[^\n]", " ", text[s:e]))
        last = e
    out.append(text[last:])
    return "".join(out)


class FileText:
    """One source file: raw text, line offsets, language, lexical spans, the code view(s)."""

    def __init__(self, path, text):
        self.path, self.text = path, text
        self.lang = lang_of(path)
        self.starts = [0] + [m.end() for m in re.finditer("\n", text)]
        self.spans = lex(text, self.lang) if self.lang else []
        self.span_starts = [s.start for s in self.spans]
        self._active = None
        self._raw_tokens = None

    @property
    def nlines(self):
        return len(self.starts) - (1 if self.text.endswith("\n") else 0)

    def line_range(self, ln):
        """(start, end) offsets of 1-based line ln, without its newline."""
        s = self.starts[ln - 1]
        e = self.starts[ln] - 1 if ln < len(self.starts) else len(self.text)
        return s, e

    def line_of(self, off):
        return bisect.bisect_right(self.starts, off)

    def span_at(self, off):
        k = bisect.bisect_right(self.span_starts, off) - 1
        if k >= 0 and self.spans[k].start <= off < self.spans[k].end:
            return self.spans[k]
        return None

    def active_view(self):
        if self._active is None:
            self._active = _blank(self.text, [(s.start, s.end) for s in self.spans])
        return self._active

    def inactive_view(self, lines: set):
        """Remove only the markers of comments / the delimiters of docstrings touching `lines`, then re-lex."""
        ranges = [self.line_range(ln) for ln in sorted(lines) if 1 <= ln <= self.nlines]
        marks = []
        for sp in self.spans:
            if sp.kind == "string":
                continue
            if any(sp.start <= e and s < sp.end for s, e in ranges):
                marks += sp.markers
        t2 = _blank(self.text, marks)
        spans2 = lex(t2, self.lang)
        return _blank(t2, [(s.start, s.end) for s in spans2])

    def raw_tokens(self):
        if self._raw_tokens is None:
            self._raw_tokens = tokens(self.text, self.lang)
        return self._raw_tokens


# ---------------------------------------------------------------- the literal tokenizer (G11)

NUM = {
    "python": r"(?<![\w.])(?:0[xX][0-9a-fA-F_]+|0[oO][0-7_]+|0[bB][01_]+"
              r"|(?:\d[\d_]*(?:\.[\d_]*)?|\.\d[\d_]*)(?:[eE][+-]?\d[\d_]*)?[jJ]?)",
    "julia": r"(?<![\w.])(?:0x[0-9a-fA-F_]+(?:\.[0-9a-fA-F_]*)?(?:p[+-]?\d+)?|0b[01_]+|0o[0-7_]+"
             r"|\d[\d_]*//\d[\d_]*"
             r"|(?:\d[\d_]*(?:\.(?![.*/^+\-\\'=<>|&%!])[\d_]*)?|\.\d[\d_]*)(?:[eEf][+-]?\d+)?)",
    "c": r"(?<![\w.])(?:0[xX][0-9a-fA-F]+(?:\.[0-9a-fA-F]*)?(?:[pP][+-]?\d+)?[uUlL]*"
         r"|(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?[fFlLuU]*)",
    "fortran": r"(?<![\w])(?:(?:\d+(?:\.\d*)?|\.\d+)(?:[eEdDqQ][+-]?\d+)?(?:_\w+)?)",
}
NUM["fortran_fixed"] = NUM["fortran"]
_NUM_RE = {k: re.compile(v) for k, v in NUM.items()}
_INT_TOKEN = re.compile(r"\d[\d_]*")


@dataclass
class Tok:
    start: int
    end: int
    text: str
    cls: str = "value"          # value | lhs | shape | rhs_sub

    @property
    def is_int(self):
        return bool(_INT_TOKEN.fullmatch(self.text))


def tokens(text, lang):
    return [Tok(m.start(), m.end(), m[0]) for m in _NUM_RE[lang].finditer(text)]


# ---------------------------------------------------------------- per-line structure: (ii), (iii), RHS subscripts

_C_DECL = re.compile(
    r"\s*(?:(?:static|const|constexpr|extern|volatile|register|inline|unsigned|signed|long|short|struct)\s+)*"
    r"(?!(?:return|else|case|goto|delete|new|throw|sizeof|typedef|using)\b)"
    r"[A-Za-z_][\w:]*(?:\s*<[^<>;=]*>)?(?:\s*[*&]+\s*|\s+)[A-Za-z_]\w*\s*\[")
_F_TYPE = re.compile(r"(?i)\s*(?:real|integer|complex|logical|character|double\s+precision|dimension|type\s*\()"
                     r"(?=[\s(*,:]|$)")
_F_KEYWORD_PAREN = re.compile(r"(?i)\b(?:dimension|real|integer|complex|logical|character)\s*\(")
_F_STAR = re.compile(r"(?i)\b(?:real|integer|complex|logical|character)\s*\*\s*(\d+)")
_F_KINDLEN = re.compile(r"(?i)\b(?:kind|len)\s*=\s*(\d+)")
_WORD = re.compile(r"\w")


def _assign_pos(line, lang):
    """Offset of the first top-level assignment operator on the line, or None."""
    depth = 0
    for k, c in enumerate(line):
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c == "=" and depth == 0:
            nxt = line[k + 1] if k + 1 < len(line) else ""
            prv = line[k - 1] if k else ""
            if nxt in "=>" or prv in "=<>!":
                continue
            if prv == "/" and lang.startswith("fortran"):
                continue
            return k
    return None


def _brackets(line):
    """For each offset: the stack of open brackets [(char, offset, after_name, glued)] in force there."""
    stack, out = [], []
    for k, c in enumerate(line):
        out.append(list(stack))
        if c in "([{":
            j = k - 1
            while j >= 0 and line[j] in " \t":
                j -= 1
            prev = line[j] if j >= 0 else ""
            after_name = bool(prev) and (prev.isalnum() or prev in "_]})")
            glued = j == k - 1 and bool(prev) and (prev.isalnum() or prev == "_")
            stack.append((c, k, after_name, glued))
        elif c in ")]}" and stack:
            stack.pop()
    return out


def classify_line(line, toks, lang):
    """Set Tok.cls for the tokens of one line (offsets relative to the line): 'shape' (iii), 'lhs' (ii),
    'rhs_sub' (an integer in an RHS subscript) or 'value'."""
    if not toks:
        return
    st = _brackets(line)
    ap = _assign_pos(line, lang)
    sub_open = "(" if lang.startswith("fortran") else "["
    shape_ranges = []          # (start, end, only integers inside parentheses count)
    if lang == "julia":
        for k, c in enumerate(line):
            if c == "{" and k and (line[k - 1].isalnum() or line[k - 1] == "_"):
                d, j = 0, k
                while j < len(line):
                    d += line[j] == "{"
                    d -= line[j] == "}"
                    if d == 0:
                        break
                    j += 1
                shape_ranges.append((k, j, False))
    elif lang == "c":
        if _C_DECL.match(line):
            stop = min([x for x in (ap, line.find(";")) if x is not None and x >= 0] or [len(line)])
            for k, c in enumerate(line[:stop]):
                if c == "[":
                    j = line.find("]", k)
                    shape_ranges.append((k, j if j >= 0 else len(line), False))
    elif lang.startswith("fortran"):
        for m in _F_STAR.finditer(line):
            shape_ranges.append((m.start(1), m.end(1), False))
        for m in _F_KINDLEN.finditer(line):
            shape_ranges.append((m.start(1), m.end(1), False))
        for m in _F_KEYWORD_PAREN.finditer(line):
            k = m.end() - 1
            d, j = 0, k
            while j < len(line):
                d += line[j] == "("
                d -= line[j] == ")"
                if d == 0:
                    break
                j += 1
            shape_ranges.append((k, j, False))
        dc = line.find("::")
        if dc >= 0 and _F_TYPE.match(line):
            stop = _assign_pos(line[dc + 2:], lang)
            stop = len(line) if stop is None else dc + 2 + stop
            shape_ranges.append((dc, stop, True))
        elif dc < 0 and _F_TYPE.match(line) and ap is None:
            shape_ranges.append((0, len(line), True))
    for t in toks:
        if not t.is_int:
            t.cls = "value"
            continue
        stack = st[t.start] if t.start < len(st) else []
        in_paren = any(c == "(" for c, *_ in stack)
        if any(s <= t.start < e and (in_paren or not paren_only) for s, e, paren_only in shape_ranges):
            t.cls = "shape"
        elif ap is not None and t.start < ap and any(c in "([" and an for c, _, an, _ in stack):
            t.cls = "lhs"
        elif stack and stack[-1][0] == sub_open and stack[-1][2]:
            t.cls = "rhs_sub"
        else:
            t.cls = "value"


# ---------------------------------------------------------------- occurrences

def occurrences(view, toks_sorted, starts_list, text, s0, e0):
    """Token-aligned occurrences [(s, e, [token indices])] of `text` in `view` starting in [s0, e0]."""
    out = []
    if not text:
        return out
    k = view.find(text, s0)
    while 0 <= k <= e0:
        e = k + len(text)
        ok = True
        if (text[0].isalnum() or text[0] in "_.") and k > 0 and (view[k - 1].isalnum() or view[k - 1] in "_."):
            ok = False
        if (text[-1].isalnum() or text[-1] in "_.") and e < len(view) and (view[e].isalnum() or view[e] == "_"):
            ok = False
        if ok:
            lo = bisect.bisect_left(starts_list, k)
            # a token starting before k may still reach into [k, e)
            idx = []
            j = lo - 1
            if j >= 0 and toks_sorted[j].end > k:
                ok = False
            j = lo
            while ok and j < len(toks_sorted) and toks_sorted[j].start < e:
                if toks_sorted[j].end > e:
                    ok = False
                idx.append(j)
                j += 1
            if ok:
                out.append((k, e, idx))
        k = view.find(text, k + 1)
    return out


# ---------------------------------------------------------------- mapping (s3.3)

class Outside(Exception):
    pass


_LIT = {
    "c": re.compile(r"([+-]?)(?:(\d+)(?:\.(\d*))?|\.(\d+))(?:([eE])([+-]?\d+))?([fFlLuU]*)"),
    "fortran": re.compile(r"([+-]?)(?:(\d+)(?:\.(\d*))?|\.(\d+))(?:([eEdDqQ])([+-]?\d+))?(_\w+)?"),
    "julia": re.compile(r"([+-]?)(?:(\d+)(?:\.(\d*))?|\.(\d+))(?:([eEf])([+-]?\d+))?()"),
    "python": re.compile(r"([+-]?)(?:(\d+)(?:\.(\d*))?|\.(\d+))(?:([eE])([+-]?\d+))?()"),
}
_LIT["fortran_fixed"] = _LIT["fortran"]
_JL_RAT = re.compile(r"([+-]?\d+)//(\d+)")
_INTLIT = re.compile(r"[+-]?\d+")


def _move_point(sign, ip, fp, exp, S):
    digits = (ip or "") + (fp or "")
    places = len(fp or "") - exp
    sig = len(digits.lstrip("0"))
    core = digits.lstrip("0") or "0"
    if places <= 0:
        if sig >= S:
            raise Outside("exponent rewrite: the last written digit lies left of the point and the literal has "
                          f">= {S} significant digits (no decimal text keeps its box)")
        return sign + str(int(core) * 10 ** (-places))
    core = core.rjust(places + 1, "0")
    return f"{sign}{core[:-places]}.{core[-places:]}"


def map_literal(text, lang, S, notes):
    """One reading-rule literal (with suffix/exponent handling) -> its reading text; notes get 'rewrite'/'suffix'."""
    t = text.strip()
    if lang == "julia":
        m = _JL_RAT.fullmatch(t)
        if m:
            return f"{m[1]}/{m[2]}"
    m = _LIT[lang].fullmatch(t)
    if not m:
        raise Outside(f"not a literal of the reading rule: {text!r}")
    sign, ip, fp, fp2, elet, ex, suf = m.groups()
    if fp2 is not None:
        ip, fp = "", fp2
        bare_lead = True
    else:
        bare_lead = False
    reading = None
    if elet is not None:
        if elet in "dD" and ex in ("0", "+0", "-0"):
            notes.append(("suffix", f"{text} -> {elet}{ex} stripped"))
        else:
            reading = _move_point(sign, ip, fp, int(ex), S)
            notes.append(("rewrite", f"{text} -> {reading}"))
    if suf:
        notes.append(("suffix", f"{text} -> {suf} stripped"))
    if reading is None:
        if bare_lead:
            reading = f"{sign}.{fp}"
        elif fp is None:
            reading = f"{sign}{ip}"
        else:
            reading = f"{sign}{ip}.{fp}"
    try:
        typed_entry(reading, S)
    except ValueError as e:
        raise Outside(f"typed_entry refuses {reading!r} (from {text!r}): {e}") from None
    return reading


_QUOT = re.compile(r"(?:\((?P<a1>[^()/]+)\)|(?P<a2>[^()/]+?))\s*/\s*(?:\((?P<b1>[^()/]+)\)|(?P<b2>[^()/]+?))")


def frac_text(x: Fraction) -> str:
    return f"{x.numerator}/{x.denominator}"


def map_text(text, lang, S, notes):
    """Entry text -> (reading text, typed value) where typed value = ('exact', F) | ('box', lo, hi)."""
    t = text.strip()
    if "//" not in t or lang == "julia":
        try:
            r = map_literal(t, lang, S, notes)
            return r, typed_entry(r, S)
        except Outside:
            if "/" not in t:
                raise
    m = _QUOT.fullmatch(t)
    if not m or "//" in t:
        raise Outside(f"arithmetic or other form outside the input form: {text!r}")
    a = (m["a1"] or m["a2"]).strip()
    b = (m["b1"] or m["b2"]).strip()
    sub = []
    ra, rb = map_literal(a, lang, S, sub), map_literal(b, lang, S, sub)
    ta, tb = typed_entry(ra, S), typed_entry(rb, S)
    if ta[0] != "exact" or tb[0] != "exact":
        raise Outside(f"quotient with a box operand: {text!r}")
    if tb[1] == 0:
        raise Outside(f"quotient by zero: {text!r}")
    if rb.startswith(("-", "+")):
        raise Outside(f"signed denominator: {text!r}")
    notes.extend(sub)
    def bare_int(x):
        x = re.sub(r"_\w+$", "", x) if lang.startswith("fortran") else x.rstrip("uUlL")
        return bool(_INTLIT.fullmatch(x))
    if lang in ("c", "fortran", "fortran_fixed") and bare_int(a) and bare_int(b):
        notes.append(("integer_quotient", text))
    v = ta[1] / tb[1]
    return frac_text(v), ("exact", v)


# ---------------------------------------------------------------- the artifact evaluation

_CALL = re.compile(r"(?<![\w.>])(?:[A-Za-z_]\w*(?:\.|->))*(?P<op>[A-Za-z_]\w*)\s*\(")
_CALL_EXCLUDED = {"if", "for", "while", "switch", "return", "elif", "sizeof"}


def g3_line(code_line: str, lang: str) -> dict:
    """G3 (ii) and (iv) on ONE stripped line: {'ok', 'op', 'calls', 'reason'}."""
    calls = [m["op"] for m in _CALL.finditer(code_line) if m["op"] not in _CALL_EXCLUDED]
    if len(calls) != 1:
        return {"ok": False, "op": None, "calls": calls, "reason": f"{len(calls)} calls on the line (need exactly 1)"}
    op = calls[0]
    num = NUM[lang]
    r1 = re.compile(num + r"\s*\*\s*(?:[\w.]+(?:\.|->))*" + re.escape(op) + r"\s*\(")
    r2 = re.compile(re.escape(op) + r"\s*\([^;]*\)\s*\*\s*" + num)
    if r1.search(code_line) or r2.search(code_line):
        return {"ok": False, "op": op, "calls": calls, "reason": f"a numeric literal multiplies the call {op}(...)"}
    return {"ok": True, "op": op, "calls": calls, "reason": None}


_MULS = ("**", "//", ".*", "./", ".^", "*", "/", "^")
_ADD = ("+", "-")


def _neighbor(view, pos, direction, lang, file: FileText):
    """Nearest token from pos (exclusive) in direction -1/+1 on the same line: (kind, text, offset, gap)."""
    n = len(view)
    k = pos - 1 if direction < 0 else pos
    gap = False
    while 0 <= k < n and view[k] in " \t\r":
        k += direction
        gap = True
    if k < 0 or k >= n or view[k] == "\n":
        return ("end", "", k, gap)
    c = view[k]
    two = view[k - 1:k + 1] if direction < 0 else view[k:k + 2]
    if lang.startswith("fortran") and c == "/":
        # (/ ... /) array constructors and DATA statement slashes are brackets
        j = k + direction
        while 0 <= j < n and view[j] in " \t":
            j += direction
        if 0 <= j < n and ((direction < 0 and view[j] == "(") or (direction > 0 and view[j] == ")")):
            return ("sep", "(/" if direction < 0 else "/)", k, gap)
        ln = file.line_of(k)
        if _in_data_statement(view, file, ln, lang):
            return ("sep", "/", k, gap)
    if c.isalnum() or c == "_":
        j = k
        if direction < 0:
            while j >= 0 and (view[j].isalnum() or view[j] in "_."):
                j -= 1
            word = view[j + 1:k + 1]
        else:
            while j < n and (view[j].isalnum() or view[j] in "_."):
                j += 1
            word = view[k:j]
        kind = "num" if (word[0].isdigit() or (word[0] == "." and len(word) > 1)) else "name"
        return (kind, word, k, gap)
    if two in ("**", "//", ".*", "./", ".^") or (direction < 0 and view[k - 1:k + 1] in ("**", "//")):
        return ("div" if two != ".*" else "mul", two, k, gap)
    if two in ("==", "<=", ">=", "!=", "=>", ".+", ".-") or (direction > 0 and view[k:k + 2] == "=>"):
        return ("op", two, k, gap)
    if c == "*":
        return ("mul", c, k, gap)
    if c in "/^":
        return ("div", c, k, gap)
    if c in "+-":
        return ("addsub", c, k, gap)
    if c == "=":
        prev = view[k - 1] if k else ""
        if direction > 0 and k + 1 < n and view[k + 1] in "=>":
            return ("op", "=" + view[k + 1], k, gap)
        if direction < 0 and prev in "=<>!":
            return ("op", prev + "=", k, gap)
        if direction < 0 and prev in "+-*/.^%&|":
            return ("sep", prev + "=", k, gap)       # compound assignment: the literal is the whole RHS start
        return ("sep", "=", k, gap)
    if c in ",()[]{};:&\\":
        return ("sep", c, k, gap)
    return ("op", c, k, gap)


def _in_data_statement(view, file, ln, lang):
    """The line belongs to a Fortran DATA statement (walking back over continuation lines)."""
    L = ln
    while L >= 1 and ln - L < 100:
        line = view[slice(*file.line_range(L))]
        body = line[6:] if lang == "fortran_fixed" else line
        if re.match(r"(?i)\s*data\b", body):
            return True
        if lang == "fortran_fixed":
            cont = len(line) > 5 and line[5] not in " 0"
        else:
            prev = view[slice(*file.line_range(L - 1))] if L > 1 else ""
            cont = line.lstrip().startswith("&") or prev.rstrip().endswith("&")
        if not cont:
            return False
        L -= 1
    return False


_NAME_CHAIN_END = re.compile(r"(?<![\w.>:])(?:[A-Za-z_]\w*\s*(?:\.|->|::)\s*)*[A-Za-z_]\w*$")


def _operand(view, pos, direction, lang, file):
    """Span (s, e) of a single operand (name chain with trailing groups, call, or bracketed group) starting next to
    pos in direction, and the neighbor beyond it; None if there is no such operand."""
    n = len(view)

    def match_close(k):
        d = 0
        while k < n:
            if view[k] in "([{":
                d += 1
            elif view[k] in ")]}":
                d -= 1
                if d == 0:
                    return k + 1
            elif view[k] == "\n" and d == 0:
                return None
            k += 1
        return None

    def match_open(k):
        d = 0
        while k >= 0:
            if view[k] in ")]}":
                d += 1
            elif view[k] in "([{":
                d -= 1
                if d == 0:
                    return k
            k -= 1
        return None

    if direction > 0:
        k = pos
        while k < n and view[k] in " \t":
            k += 1
        s = k
        if k < n and view[k] in "([":
            e = match_close(k)
            if e is None:
                return None
        elif k < n and (view[k].isalpha() or view[k] == "_"):
            m = re.compile(r"[A-Za-z_]\w*(?:\s*(?:\.|->|::)\s*[A-Za-z_]\w*)*").match(view, k)
            e = m.end()
            while True:
                j = e
                while j < n and view[j] in " \t":
                    j += 1
                if j < n and view[j] in "([":
                    e2 = match_close(j)
                    if e2 is None:
                        return None
                    e = e2
                    continue
                break
        else:
            return None
        return (s, e, _neighbor(view, e, +1, lang, file))
    k = pos - 1
    while k >= 0 and view[k] in " \t":
        k -= 1
    e = k + 1
    while k >= 0 and view[k] in ")]":
        o = match_open(k)
        if o is None:
            return None
        k = o - 1
        j = k
        while j >= 0 and view[j] in " \t":
            j -= 1
        if j >= 0 and (view[j].isalnum() or view[j] in "_)]"):
            k = j
            continue
        return (o, e, _neighbor(view, o, -1, lang, file))
    if k >= 0 and (view[k].isalnum() or view[k] == "_"):
        ls = view.rfind("\n", 0, k + 1) + 1
        m = _NAME_CHAIN_END.search(view[ls:k + 1])
        if m is None:
            return None
        s = ls + m.start()
        return (s, e, _neighbor(view, s, -1, lang, file))
    return None


@dataclass
class Claimant:
    """An entry text or a factor text: one occupant of one occurrence."""
    entry: int
    text: str
    file: str
    line: int
    role: str          # 'text' | 'factor'
    is_alpha: bool
    is_beta: bool
    bare: bool = False


def _components(key, i, j, form):
    if key in ("alpha", "beta"):
        return {i, j}
    if key == "A":
        return {i - 1, j - 1}
    return {i - 1}


@dataclass
class Ctx:
    """Everything one artifact's guards need."""
    art: dict
    files: dict          # path -> FileText or None
    S: int


def _view(ctx, path, mode, lines):
    f = ctx.files.get(path)
    if f is None or f.lang is None:
        return None
    if mode == "inactive":
        key = ("inactive", path, tuple(sorted(lines)))
        if key not in ctx.views:
            ctx.views[key] = f.inactive_view(lines)
        return ctx.views[key]
    return f.active_view()


def evaluate_artifact(art, read_source, S=6, record_problems=(), region_problems=(), meta=None):
    """All guards of one artifact, the row, and the typed object(s). See the module docstring."""
    meta = dict(meta or {})
    out = {**meta, "artifact_id": art.get("artifact_id") if isinstance(art, dict) else None,
           "file": art.get("file") if isinstance(art, dict) else None,
           "lines": art.get("lines") if isinstance(art, dict) else None,
           "form": art.get("form") if isinstance(art, dict) else None,
           "type_T": bool(art.get("type_T")) if isinstance(art, dict) else None,
           "step_code": bool(art.get("step_code")) if isinstance(art, dict) else False,
           "inactive": bool(art.get("inactive")) if isinstance(art, dict) else False,
           "ambiguous": art.get("ambiguous") is True if isinstance(art, dict) else False,
           "ambiguous_field": ("absent" if not isinstance(art, dict) or "ambiguous" not in art
                               else bool(art["ambiguous"])),
           "guards": {}, "mapping": None, "items": [], "seen": None, "row": None}
    if isinstance(art, dict) and art.get("type_T") is False:
        out["row"] = "not_type_T"
        return out
    g = out["guards"]
    schema = list(record_problems) + list(region_problems) + artifact_schema(art)
    g["G1"] = {"pass": not schema, "problems": schema}
    if not isinstance(art, dict):
        out["row"] = "schema_refusal"
        return out
    entries = [e if isinstance(e, dict) else {} for e in (art.get("entries") or [])]
    form = art.get("form")
    step = bool(art.get("step_code"))
    inactive = bool(art.get("inactive"))
    s = art.get("stages") if isinstance(art.get("stages"), int) else None

    # files
    paths = set()
    if isinstance(art.get("file"), str):
        paths.add(art["file"])
    for e in entries:
        if isinstance(e.get("file"), str):
            paths.add(e["file"])
    files = {}
    for p in sorted(paths):
        txt = read_source(p)
        files[p] = FileText(p, txt) if txt is not None else None
    ctx = Ctx(art, files, S)
    ctx.views = {}
    mode = "inactive" if inactive else "active"
    out["language"] = lang_of(art["file"]) if isinstance(art.get("file"), str) else None
    out["mode"] = mode

    # target lines per file
    targets = {}
    ln = art.get("lines")
    if isinstance(ln, list) and len(ln) == 2 and all(isinstance(x, int) for x in ln) and isinstance(art.get("file"), str):
        targets.setdefault(art["file"], set()).update(range(ln[0], ln[1] + 1))
    for e in entries:
        if isinstance(e.get("file"), str) and isinstance(e.get("line"), int):
            targets.setdefault(e["file"], set()).add(e["line"])

    # views and tokens of the target lines
    tok = {}        # path -> sorted list of Tok (in view), only target lines
    for p, lines in targets.items():
        f = files.get(p)
        if f is None or f.lang is None:
            continue
        lines = {x for x in lines if 1 <= x <= f.nlines}
        targets[p] = lines
        v = _view(ctx, p, mode, lines)
        lst = []
        for L in sorted(lines):
            s0, e0 = f.line_range(L)
            lt = tokens(v[s0:e0], f.lang)
            classify_line(v[s0:e0], lt, f.lang)
            for t in lt:
                lst.append(Tok(t.start + s0, t.end + s0, t.text, t.cls))
        tok[p] = lst
    starts_of = {p: [t.start for t in lst] for p, lst in tok.items()}

    # claimants
    claimants = []
    for n, e in enumerate(entries):
        p = parse_pos(e.get("pos"))
        key = p[0] if p else None
        if not isinstance(e.get("text"), str) or not isinstance(e.get("file"), str) or \
                not isinstance(e.get("line"), int):
            continue
        facs = e.get("factors") if isinstance(e.get("factors"), list) else None
        if facs and key == "beta":
            for x in facs:
                if isinstance(x, str):
                    claimants.append(Claimant(n, x, e["file"], e["line"], "factor", False, True))
        else:
            claimants.append(Claimant(n, e["text"], e["file"], e["line"], "text", key == "alpha", key == "beta"))

    def occ_of(c):
        f = files.get(c.file)
        if f is None or f.lang is None or c.file not in tok or not (1 <= c.line <= f.nlines):
            return []
        v = _view(ctx, c.file, mode, targets.get(c.file, set()))
        s0, e0 = f.line_range(c.line)
        return occurrences(v, tok[c.file], starts_of[c.file], c.text, s0, e0)

    occ = [occ_of(c) for c in claimants]
    for c, oc in zip(claimants, occ):
        if c.role == "factor" and c.text.strip() == "1":
            c.bare = not any(any(tok[c.file][k].cls == "value" for k in idx) for _, _, idx in oc)

    # ---------------- G2 (+ G3)
    miss = []
    for n, e in enumerate(entries):
        if not isinstance(e.get("text"), str) or not isinstance(e.get("file"), str) or \
                not isinstance(e.get("line"), int):
            miss.append(f"entry {n}: no text/file/line to check")
            continue
        f = files.get(e["file"])
        if f is None:
            miss.append(f"{e.get('pos')}: file {e['file']} not in the source at the pinned commit")
            continue
        if not 1 <= e["line"] <= f.nlines:
            miss.append(f"{e.get('pos')}: line {e['line']} outside the file")
            continue
        rt = f.raw_tokens()
        rs = [t.start for t in rt]
        s0, e0 = f.line_range(e["line"])
        if not occurrences(f.text, rt, rs, e["text"], s0, e0):
            miss.append(f"{e.get('pos')}: text {e['text']!r} not verbatim at {e['file']}:{e['line']}")
        v = e.get("via_name")
        if isinstance(v, dict) and isinstance(v.get("name"), str) and isinstance(v.get("line"), int):
            if not 1 <= v["line"] <= f.nlines or not re.search(
                    r"(?<![\w.])" + re.escape(v["name"]) + r"(?!\w)", f.text[slice(*f.line_range(v["line"]))]):
                miss.append(f"{e.get('pos')}: name {v['name']!r} not at {e['file']}:{v['line']}")
    g3_items, g3_fail = [], []
    for c in claimants:
        if c.role != "factor":
            continue
        f = files.get(c.file)
        if f is None or not 1 <= c.line <= f.nlines:
            continue
        if c.bare:
            v = _view(ctx, c.file, mode, targets.get(c.file, set()))
            res = g3_line(v[slice(*f.line_range(c.line))], f.lang)
            why = []
            if not (step and c.is_beta):
                why.append("not a factor of a step-code beta")
            if not res["ok"]:
                why.append(res["reason"])
            g3_items.append({"entry": c.entry, "line": c.line, "op": res["op"], "calls": res["calls"],
                             "fail": why})
            if why:
                g3_fail.append(f"{entries[c.entry].get('pos')}: bare unit at line {c.line}: {'; '.join(why)}")
        else:
            rt = f.raw_tokens()
            s0, e0 = f.line_range(c.line)
            if not occurrences(f.text, rt, [t.start for t in rt], c.text, s0, e0):
                miss.append(f"{entries[c.entry].get('pos')}: factor {c.text!r} not verbatim at {c.file}:{c.line}")
    ops = sorted({x["op"] for x in g3_items if x["op"]})
    if len(ops) > 1:
        g3_fail.append(f"bare units call different operators: {ops}")
    g["G3"] = {"pass": not g3_fail, "bare_units": len(g3_items), "ops": ops, "problems": g3_fail,
               "applies": bool(g3_items)}
    g["G2"] = {"pass": not miss and not g3_fail, "problems": miss + g3_fail}

    # ---------------- G11
    g11 = {"pass": True, "problems": [], "hits": {"i": 0, "d": 0, "ii": 0, "iii": 0}, "mode": mode, "base": None,
           "no_code": False, "uncovered": []}
    lang_ok = all(files.get(p) is not None and files[p].lang for p in targets)
    if not lang_ok:
        g11["pass"] = False
        g11["problems"].append("a file is missing or of no known language")
    else:
        for p, lines in targets.items():
            f = files[p]
            v = _view(ctx, p, mode, lines)
            vstarts = {t.start for t in tok[p]}
            for t in f.raw_tokens():
                if f.line_of(t.start) in lines and t.start not in vstarts:
                    sp = f.span_at(t.start)
                    if sp is not None:
                        g11["hits"]["i" if sp.kind == "comment" else "d"] += 1
            for t in tok[p]:
                if t.cls == "lhs":
                    g11["hits"]["ii"] += 1
                elif t.cls == "shape":
                    g11["hits"]["iii"] += 1
        f = files.get(art["file"]) if isinstance(art.get("file"), str) else None
        if f is not None and art["file"] in targets and mode == "active" and isinstance(ln, list) and len(ln) == 2:
            v = _view(ctx, art["file"], mode, targets[art["file"]])
            s0 = f.line_range(max(1, ln[0]))[0]
            e0 = f.line_range(min(f.nlines, ln[1]))[1]
            if not v[s0:e0].strip():
                g11["no_code"] = True
                g11["pass"] = False
                g11["problems"].append("no_code: the lines range is empty of code after stripping")
        # RHS subscripts against recorded positions, one base per artifact
        comps = {}
        for e in entries:
            p = parse_pos(e.get("pos"))
            if p and isinstance(e.get("file"), str) and isinstance(e.get("line"), int):
                comps.setdefault((e["file"], e["line"]), set()).update(_components(*p, form))
        subs = [(p, t) for p in sorted(tok) for t in tok[p] if t.cls == "rhs_sub"]

        def m(p, t, b):
            return int(t.text.replace("_", "")) - b in comps.get((p, files[p].line_of(t.start)), set())
        base = None
        for p, t in subs:
            m0, m1 = m(p, t, 0), m(p, t, 1)
            if m0 != m1:
                base = 0 if m0 else 1
                break
        if base is None and subs:
            base = 0 if all(m(p, t, 0) for p, t in subs) else 1
        g11["base"] = base
        for p, t in subs:
            if not m(p, t, base):
                other = m(p, t, 1 - base)
                g11["pass"] = False
                g11["problems"].append(
                    f"{'base_conflict' if other else 'rhs_subscript_mismatch'}: {p}:{files[p].line_of(t.start)} "
                    f"subscript {t.text} (base {base})")
        # value tokens covered by claimant occurrences
        values = [(p, k) for p in sorted(tok) for k, t in enumerate(tok[p]) if t.cls == "value"]
        cands = {pk: [] for pk in values}
        for ci, (c, oc) in enumerate(zip(claimants, occ)):
            if c.bare:
                continue
            for oi, (s0, e0, idx) in enumerate(oc):
                for k in idx:
                    if (c.file, k) in cands:
                        cands[(c.file, k)].append((ci, oi))
        covered = {}
        used = set()
        steps = [0]

        def dfs(i):
            while i < len(values) and values[i] in covered:
                i += 1
            if i == len(values):
                return True
            steps[0] += 1
            if steps[0] > 200000:
                raise Outside("search limit")
            for ci, oi in cands[values[i]]:
                if ci in used:
                    continue
                c = claimants[ci]
                newly = [(c.file, k) for k in occ[ci][oi][2]
                         if (c.file, k) in cands and (c.file, k) not in covered]
                used.add(ci)
                for x in newly:
                    covered[x] = ci
                if dfs(i + 1):
                    return True
                used.discard(ci)
                for x in newly:
                    del covered[x]
            return False
        try:
            if any(not cands[pk] for pk in values):
                ok = False
            else:
                old = sys.getrecursionlimit()
                sys.setrecursionlimit(max(old, 4 * len(values) + 1000))
                try:
                    ok = dfs(0)
                finally:
                    sys.setrecursionlimit(old)
        except Outside:
            ok = False
            g11["problems"].append("coverage search limit reached")
        if not ok:
            g11["pass"] = False
            none = [(p, k) for p, k in values if not cands[(p, k)]]
            show = none or values
            g11["uncovered"] = [f"{p}:{files[p].line_of(tok[p][k].start)} {tok[p][k].text!r}" for p, k in show][:50]
            g11["problems"].append(
                f"{len(none)} literal token(s) consumed by no entry or factor" if none else
                "the literal tokens cannot all be consumed with one occurrence per entry/factor")
    g["G11"] = g11

    # ---------------- G10
    g10_fail = []
    for ci, (c, oc) in enumerate(zip(claimants, occ)):
        if c.bare:
            continue
        f = files.get(c.file)
        if f is None or f.lang is None:
            continue
        v = _view(ctx, c.file, mode, targets.get(c.file, set()))
        good = False
        why = "no occurrence in the code of its line" if not oc else None
        for s0, e0, idx in oc:
            if idx and not any(tok[c.file][k].cls == "value" for k in idx):
                continue
            L = _neighbor(v, s0, -1, f.lang, f)
            R = _neighbor(v, e0, +1, f.lang, f)
            r = _maximal(c, L, R, v, s0, e0, f, step, claimants, occ, ci, tok, comps)
            if r is None:
                good = True
                break
            why = r
        if not good:
            g10_fail.append(f"{entries[c.entry].get('pos')}: {c.role} {c.text!r} at {c.file}:{c.line}: {why}")
    g["G10"] = {"pass": not g10_fail, "problems": g10_fail}

    # ---------------- G8
    have = {}
    for e in entries:
        p = parse_pos(e.get("pos"))
        if p:
            have[p] = e
    missing, filled = [], 0
    if s is not None and form in ("butcher", "shu_osher"):
        if form == "butcher":
            for i in range(1, s + 1):
                for j in range(1, i):
                    if ("A", i, j) not in have:
                        missing.append(f"A[{i}][{j}]")
                for j in range(i, s + 1):
                    if ("A", i, j) not in have:
                        filled += 1
            for i in range(1, s + 1):
                if ("b", i, None) not in have:
                    missing.append(f"b[{i}]")
                if art.get("embedded_pair") and ("b_hat", i, None) not in have:
                    missing.append(f"b_hat[{i}]")
        else:
            for i in range(1, s + 1):
                for k in range(i):
                    for key in ("alpha", "beta"):
                        if (key, i, k) not in have:
                            missing.append(f"{key}[{i}][{k}]")
    else:
        missing.append("stages or form unknown")
    g["G8"] = {"pass": not missing, "missing": missing, "structural_zeros_filled": filled}

    # ---------------- mapping
    mp = {"pass": True, "problems": [], "notes": [], "structural_zeros_filled": filled}
    readings = {}
    lang = out["language"]
    for e in entries:
        p = parse_pos(e.get("pos"))
        if not p or not isinstance(e.get("text"), str):
            continue
        ef = e.get("file") if isinstance(e.get("file"), str) else art.get("file")
        el = lang_of(ef) if ef else lang
        try:
            if e.get("computed"):
                raise Outside(f"{e['pos']}: computed")
            if e.get("outside"):
                raise Outside(f"{e['pos']}: outside the given files")
            if el is None:
                raise Outside(f"{e['pos']}: no known language for {ef}")
            notes = []
            if p[0] == "beta" and step and isinstance(e.get("factors"), list):
                fr = []
                for x in e["factors"]:
                    if x.strip() == "1":
                        fr.append(("1", ("exact", Fraction(1))))
                    else:
                        fr.append(map_text(x, el, S, notes))
                boxes = [r for r in fr if r[1][0] == "box"]
                non1 = [r for r in fr if not (r[1][0] == "exact" and r[1][1] == 1)]
                if not boxes:
                    if len(non1) == 1:
                        readings[p] = non1[0][0]
                    else:
                        prod = Fraction(1)
                        for r in fr:
                            prod *= r[1][1]
                        readings[p] = frac_text(prod)
                elif len(boxes) == 1 and len(non1) == 1:
                    readings[p] = boxes[0][0]
                else:
                    raise Outside(f"{e['pos']}: product of factors with a box factor and another factor not 1")
            else:
                readings[p] = map_text(e["text"], el, S, notes)[0]
            for kind, txt in notes:
                mp["notes"].append({"kind": kind, "pos": e["pos"], "text": txt, "file": ef, "line": e.get("line")})
            if p[0] == "A" and p[2] >= p[1]:
                t = typed_entry(readings[p], S)
                if t[0] != "exact" or t[1] != 0:
                    raise Outside(f"{e['pos']}: nonzero entry on or above the diagonal (not explicit)")
        except Outside as x:
            mp["pass"] = False
            mp["problems"].append(str(x) if str(x).startswith(e["pos"]) else f"{e['pos']}: {x}")
    g["mapping"] = mp
    out["mapping"] = {**{k: mp[k] for k in ("notes", "structural_zeros_filled")},
                      "readings": {e.get("pos"): readings[p] for e in entries
                                   for p in [parse_pos(e.get("pos"))] if p in readings}}

    # ---------------- row
    order = [("schema_refusal", "G1"), ("verbatim_refusal", "G2"), ("maximal_literal_refusal", "G10"),
             ("coverage_refusal", "G11"), ("incomplete", "G8"), ("outside_input_form", "mapping")]
    out["row"] = next((row for row, k in order if not g[k]["pass"]), "typed")
    if out["row"] == "typed":
        out["items"] = build_items(art, readings)
        out["seen"] = any(is_seen({it["form"]: it["raw"]}) for it in out["items"])
    return out


def _maximal(c, L, R, v, s0, e0, f, step, claimants, occ, ci, tok, comps):
    """None if the occurrence [s0, e0) of claimant c is maximal (G10), else the reason."""
    lang = f.lang

    def bad(nb):
        kind, txt, _, gap = nb
        if kind in ("mul", "div", "addsub", "op"):
            return True
        if kind in ("name", "num") and not gap:
            return True
        return False
    lead_sign = c.text.strip()[:1] in "+-"
    if lead_sign:
        kind, txt, _, gap = L
        if kind in ("name",) or (kind == "num" and not (lang == "julia" and gap)) or \
                (kind == "sep" and txt in (")", "]", "}")):
            return "its leading sign is a binary operator here"
    if not bad(L) and not bad(R):
        return None
    if "div" in (L[0], R[0]):
        return f"'{L[1] if L[0] == 'div' else R[1]}' next to it (a quotient or power not recorded whole)"
    if not step or not (c.is_alpha or (c.role == "factor" and c.is_beta)):
        side = L if bad(L) else R
        return f"'{side[1]}' next to it: not a maximal literal"
    # the step-code exception
    for mul, other, direction in ((R, L, +1), (L, R, -1)):
        if mul[0] != "mul":
            continue
        okside = other[0] == "end" or (other[0] == "addsub") or (other[0] == "sep" and other[1] in ("=", "(", ","))
        if not okside:
            continue
        # right: the operand starts after the operator; left: it ends before the operator's first character
        start = mul[2] + len(mul[1]) if direction > 0 else mul[2] - len(mul[1]) + 1
        opnd = _operand(v, start, direction, lang, f)
        if opnd is None:
            continue
        os_, oe, beyond = opnd
        if beyond[0] in ("mul", "div"):
            return "joined by '*' to more than a single operand"
        # every literal of the operand consumed by another entry/factor (or an RHS subscript matching a position)
        line = f.line_of(os_)
        for k, t in enumerate(tok.get(c.file, [])):
            if not (os_ <= t.start < oe):
                continue
            if t.cls == "rhs_sub":
                n = int(t.text.replace("_", ""))
                cs = comps.get((c.file, f.line_of(t.start)), set())
                if n in cs or n - 1 in cs:
                    continue
                return f"operand literal {t.text} (a subscript) matches no recorded position"
            if t.cls != "value":
                continue
            if not any(cj != ci and not claimants[cj].bare and any(k in idx for _, _, idx in occ[cj])
                       for cj in range(len(claimants)) if claimants[cj].file == c.file):
                return f"operand literal {t.text} at line {line} is consumed by no other entry/factor"
        return None
    return "next to an operator, and the step-code '*' exception does not apply"


def build_items(art, readings):
    """The typed object(s) in the item form of benchmark/crosscheck_rk."""
    s, aid = art["stages"], art["artifact_id"]
    base = {"stages": s, "known_order": None, "variant": "original", "artifact_id": aid}
    if art["form"] == "shu_osher":
        raw = {"alpha": [[readings[("alpha", i, k)] for k in range(i)] for i in range(1, s + 1)],
               "beta": [[readings[("beta", i, k)] for k in range(i)] for i in range(1, s + 1)]}
        return [{**base, "id": aid, "form": "shu_osher", "raw": raw}]
    A = [[readings.get(("A", i, j), "0") for j in range(1, s + 1)] for i in range(1, s + 1)]
    b = [readings[("b", i, None)] for i in range(1, s + 1)]
    if art.get("embedded_pair"):
        bh = [readings[("b_hat", i, None)] for i in range(1, s + 1)]
        return [{**base, "id": f"{aid}.b", "form": "butcher", "raw": {"A": A, "b": b}},
                {**base, "id": f"{aid}.bhat", "form": "butcher", "raw": {"A": [r[:] for r in A], "b": bh}}]
    return [{**base, "id": aid, "form": "butcher", "raw": {"A": A, "b": b}}]


# ---------------------------------------------------------------- SEEN

_SEEN_ROWS = None
_CROSS_ITEMS = None


def _seen_data():
    global _SEEN_ROWS, _CROSS_ITEMS
    if _SEEN_ROWS is None:
        _SEEN_ROWS = [json.loads(x) for x in (ROOT / "benchmark/artifacts/SEEN.jsonl").read_text().splitlines()
                      if x.strip()]
        _CROSS_ITEMS = [json.loads(x) for x in (ROOT / "benchmark/crosscheck_rk/items.jsonl").read_text()
                        .splitlines() if x.strip()]
    return _SEEN_ROWS, _CROSS_ITEMS


def is_seen(method) -> bool:
    rows, items = _seen_data()
    try:
        A, b = SEENM.butcher(method)
    except ValueError:
        return False
    mine = SEENM._form(A, b, None)
    for r in rows:
        nf = r["normalized"]
        conv = {"s": nf["s"], "A": [[tuple(Fraction(x) for x in e) for e in row] for row in nf["A"]],
                "b": [tuple(Fraction(x) for x in e) for e in nf["b"]],
                "c": [tuple(Fraction(x) for x in e) for e in nf["c"]]}
        if SEENM._forms_meet(mine, conv):
            return True
    done = set()
    for it in items:
        key = json.dumps([it["form"], it["raw"]], sort_keys=True)
        if key in done:
            continue
        done.add(key)
        if SEENM.match(method, {it["form"]: it["raw"]}):
            return True
    return False


# ---------------------------------------------------------------- a record

def load_record(record, read_source, chunk=None, S=6) -> list:
    """Every artifact of one adjudicated record -> its evaluation (see evaluate_artifact)."""
    rec_p, reg_p = record_schema(record)
    out = []
    meta = {"repository": record.get("repository") if isinstance(record, dict) else None,
            "commit": record.get("commit") if isinstance(record, dict) else None, "chunk": chunk}
    for n, r in enumerate(record.get("regions") or [] if isinstance(record, dict) else []):
        if not isinstance(r, dict):
            continue
        for a in r.get("artifacts") or []:
            out.append(evaluate_artifact(a, read_source, S, rec_p, reg_p.get(n, []),
                                         {**meta, "region": r.get("id")}))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("record")
    ap.add_argument("--clones", required=True)
    ap.add_argument("--S", type=int, default=6)
    a = ap.parse_args(argv)
    rec = json.loads(Path(a.record).read_text())
    clone = Path(a.clones) / rec["repository"].replace("/", "__")
    src = GitSource(clone, rec["commit"])
    if not src.has_commit():
        print(f"commit {rec['commit']} not in {clone}: refusing to start", file=sys.stderr)
        return 2
    for r in load_record(rec, src, Path(a.record).stem, a.S):
        print(json.dumps(r, sort_keys=True, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
