"""Literal parser v2 for written tableau entries (round 2; typed_entry.py and every round-1 number are unchanged).

    typed_literal(raw, lang=None) -> Typed(value, kind, bound, form)
    typed_entry(raw, S=6, lang=None) -> ("exact", Fraction) | ("box", lo, hi)    # the v1 API, extended

typed_literal reads one written entry and returns its exact value, its table_kind and its a-priori bound, all
decided from the literal text only.

Accepted forms (after stripping surrounding ASCII whitespace; one leading "+" or "-" applies to the whole entry):
* integer "7", "-3", "1_000_000" (digit separators, see Underscores), "1_8" (Fortran kind, lang="fortran");
* decimal: digits with a point and/or an exponent. The point may have no digits after it ("1.", "2.e0") or none
  before it (".5"). Exponent letters: e E (all languages), d D (Fortran double, "1.d0", "1.5D-3"), f F (Julia
  Float32, "0.5f0"). A Fortran kind suffix may follow: "1.0_dp", "1.0_wp", "1.0_rk", "1.0_8" (a name, or digits;
  not after a d/D exponent, which Fortran forbids). The suffix selects a storage precision and does not change the
  written value;
* quotient "a/b", "a / b" (whitespace around the operator only) of two unsigned numbers of the forms above;
* exact rational literal: "1//6" (Julia), "Rational(1, 6)", "Fraction(1, 6)", optionally qualified
  ("sympy.Rational(1,6)", "sp.Rational(1,6)") or with a Julia type parameter ("Rational{Int}(1,6)"); the two
  arguments are signed integers.

Value: the exact rational of the written digits (never the binary double a program would execute):
  mantissa digits / 10^(digits after the point) * 10^exponent. A finite decimal IS an exact rational: "0.5" has
value exactly 1/2. A quotient's value is the exact quotient of its two operands' values.

table_kind (from the text only):
* INTENDED: integers, quotients of two integers ("1/6", "1 / 6"), exact rational literals ("1//6", "Rational(1,6)").
  bound = 0.
* WRITTEN-DECIMAL: any literal with a decimal point or an exponent ("0.5" included: its value is exactly 1/2, but
  its kind is WRITTEN-DECIMAL), and any quotient with at least one such operand ("1.0/6.0", "1.0/6", "1/6.0").
  The bound is the a-priori half unit in the last written digit:
      h = 5 * 10^-(d+1) * 10^e          (d digits after the point, e the exponent, 0 if absent)
  so 0.5 -> 0.05, 0.1481 -> 0.00005, 1.5d-3 -> 0.05e-3, "1." -> 0.5, "1e-3" -> 0.5e-3. An integer operand has h = 0.
  For a quotient p/q with operand bounds hp, hq (|q| > hq always holds for q != 0, because |q| >= 10^-d * 10^e >
  h_q), the bound is
      h = (hp * |q| + |p| * hq) / (|q| * (|q| - hq)),
  which bounds |p'/q' - p/q| for every |p' - p| <= hp, |q' - q| <= hq, since
  |p'q - pq'| <= |p' - p| |q| + |p| |q' - q| and |q'| >= |q| - hq. It is a bound, not the tightest one.

Underscores. "_" is a digit separator in Python and Julia ("1_000.0") and the kind-suffix marker in Fortran
("1.0_8"). A text with an underscore has two candidate readings:
  - Fortran kind: exactly one suffix "_<name>" or "_<digits>" after an underscore-free number (no f/F exponent,
    and no d/D exponent, which Fortran forbids with a kind);
  - separators: every underscore sits between two digits (of the integer part, the fraction part or the exponent;
    not doubled, not leading or trailing, not next to the point or the exponent letter; no kind suffix; no d/D
    exponent).
lang="fortran" allows only the first, lang="python" / "julia" only the second, lang=None both. Exactly one valid
reading: used. Both valid ("1.0_8", "1_8", "1_000", "0.333_333", "1e1_0": Fortran reads kind 8 / 8 / 000 / 333 / 0,
Python and Julia read 1.08, 18, 1000, 0.333333, 1e10): refused, reason "ambiguous_underscore"; pass lang to decide.
None valid ("1__0", "1_", "1_.0", "1.0d0_8"): refused, reason "bad_underscore". So "1.0_dp", "1._8" are Fortran kinds and
"1_000.0", "1_000_000" are separators with lang=None.

"//": Julia's rational constructor, INTENDED, of integers only ("1.0//6" refused, reason "rational_of_decimal").
In Python "//" is floor division, so with lang="python" it is refused (reason "floor_division").

Refused with a named reason (Refused, a ValueError, .reason): hex float literals ("0x1.8p-1", "0x1p3"; reason
"hex_float": the parser reads decimal text only and does not type binary-exponent literals), hex integers ("0x10";
"hex_integer"), "inf"/"nan" ("inf_nan"), non-ASCII characters ("non_ascii"), the empty string ("empty"), whitespace
inside a number ("whitespace_inside"), a zero denominator ("zero_denominator"), a signed denominator in a quotient
("1/-2"; "signed_denominator"), an exponent beyond +-400 ("exponent_out_of_range"; keeps the exact
arithmetic bounded), underscores as above ("ambiguous_underscore", "bad_underscore"), "//" as above
("rational_of_decimal", "floor_division"), and anything else
("unrecognised": complex numbers, products, nested parentheses, three-term quotients, two signs, ...).
Not a str: TypeError.

typed_entry(raw, S, lang) keeps the v1 rule (physverify.typed_entry, which it calls unchanged on every text v1
accepts, so on those it returns exactly what v1 returns) and extends it to the new forms: an INTENDED entry is
exact; a WRITTEN-DECIMAL number with fewer than S significant mantissa digits is exact, otherwise the box
[v - h, v + h] with h its half-unit bound above; a WRITTEN-DECIMAL quotient is the interval quotient of its operands'
v1 readings (exact iff both are exact).

Standard library only, pure (no I/O, no global state).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from fractions import Fraction

from physverify import typed_entry as _v1

INTENDED = "INTENDED"
WRITTEN_DECIMAL = "WRITTEN-DECIMAL"
LANGS = (None, "fortran", "python", "julia")
MAX_EXPONENT = 400

_WS = _v1._WS
_DIGITS = r"[0-9]+(?:_[0-9]+)*"
_NUM = re.compile(
    rf"(?P<ip>{_DIGITS})?(?:(?P<pt>\.)(?P<fp>{_DIGITS})?)?(?:(?P<el>[eEdDfF])(?P<es>[+-]?)(?P<ed>{_DIGITS}))?")
_KIND = re.compile(r"(?P<body>[^_]+)_(?:[A-Za-z][A-Za-z0-9]*|[0-9]+)")
_D_EXP = re.compile(r"[dD][+-]?[0-9]+$")
_RATIONAL_CALL = re.compile(
    r"(?:[A-Za-z_][A-Za-z0-9_]*\.)*(?:Rational|Fraction)(?:\{[A-Za-z0-9_]+\})?"
    r"\(\s*(?P<p>[+-]?[0-9]+)\s*,\s*(?P<q>[+-]?[0-9]+)\s*\)")
_QUOTIENT = re.compile(r"(?P<a>[^\s/]+)[ \t]*(?P<op>//|/)[ \t]*(?P<b>[^\s/]+)")


class Refused(ValueError):
    """A literal typed_entry_v2 does not type; .reason names the cause."""

    def __init__(self, reason: str, raw: str):
        super().__init__(f"typed_entry_v2: {raw!r} refused ({reason})")
        self.reason = reason


@dataclass(frozen=True)
class Typed:
    value: Fraction
    kind: str
    bound: Fraction
    form: str


@dataclass(frozen=True)
class _Number:
    value: Fraction
    decimal: bool
    bound: Fraction
    sig: int


def _plain(t: str, separators: bool, f_exponent: bool) -> _Number | None:
    """An unsigned integer or decimal without kind suffix, or None."""
    n = _NUM.fullmatch(t)
    if not n or not (n["ip"] or n["fp"]):
        return None
    if ("_" in t and not separators) or (n["el"] in ("f", "F") and not f_exponent):
        return None
    if separators and n["el"] in ("d", "D"):  # d/D is Fortran's, and Fortran has no digit separators
        return None
    ip = (n["ip"] or "").replace("_", "")
    fp = (n["fp"] or "").replace("_", "")
    ed = (n["ed"] or "0").replace("_", "").lstrip("0") or "0"
    e = int((n["es"] or "") + ed) if len(ed) <= 4 else MAX_EXPONENT + 1
    if abs(e) > MAX_EXPONENT:
        raise Refused("exponent_out_of_range", t)
    decimal = bool(n["pt"] or n["el"])
    d = len(fp)
    scale = Fraction(10) ** e
    value = Fraction(int(ip + fp or "0"), 10 ** d) * scale
    bound = Fraction(5, 10 ** (d + 1)) * scale if decimal else Fraction(0)
    return _Number(value, decimal, bound, len((ip + fp).lstrip("0")))


def _fortran_kind(t: str) -> _Number | None:
    m = _KIND.fullmatch(t)
    if not m or _D_EXP.search(m["body"]):
        return None
    return _plain(m["body"], separators=False, f_exponent=False)


def _number(t: str, raw: str, lang) -> _Number:
    """One unsigned number (integer or decimal, optional Fortran kind suffix or digit separators)."""
    if "_" not in t:
        n = _plain(t, separators=False, f_exponent=lang != "fortran")
        if n is None:
            raise Refused("unrecognised", raw)
        return n
    kind = _fortran_kind(t) if lang in (None, "fortran") else None
    sep = _plain(t, separators=True, f_exponent=True) if lang != "fortran" else None
    if kind and sep:
        raise Refused("ambiguous_underscore", raw)
    if not (kind or sep):
        raise Refused("bad_underscore", raw)
    return kind or sep


def _precheck(raw):
    if not isinstance(raw, str):
        raise TypeError(f"typed_entry_v2: expected the written text (str), got {type(raw).__name__}")
    t = raw.strip(_WS)
    if not t:
        raise Refused("empty", raw)
    if not t.isascii():
        raise Refused("non_ascii", raw)
    low = t.lstrip("+-").lower()
    if low.startswith("0x"):
        raise Refused("hex_float" if ("p" in low or "." in low) else "hex_integer", raw)
    if low in ("inf", "nan", "infinity") or low.startswith(("inf", "nan")):
        raise Refused("inf_nan", raw)
    return t


def _split_sign(t: str, raw: str):
    if t[:1] in ("+", "-"):
        sign, t = t[0], t[1:]
        if not t or t[0] in "+-" or t[0] in _WS:
            raise Refused("unrecognised", raw)
        return -1 if sign == "-" else 1, t
    return 1, t


def _parse(raw: str, lang):
    """(sign, structure) where structure is ("number", _Number) | ("quotient", _Number, _Number, op) |
    ("rational", p, q)."""
    if lang not in LANGS:
        raise ValueError(f"typed_entry_v2: lang must be one of {LANGS}, got {lang!r}")
    t = _precheck(raw)
    sign, t = _split_sign(t, raw)
    m = _RATIONAL_CALL.fullmatch(t)
    if m:
        p, q = int(m["p"]), int(m["q"])
        if q == 0:
            raise Refused("zero_denominator", raw)
        return sign, ("rational", p, q, "rational_call")
    m = _QUOTIENT.fullmatch(t)
    if m:
        a, b, op = m["a"], m["b"], m["op"]
        if b[:1] in "+-":
            raise Refused("signed_denominator", raw)
        if a[:1] in "+-":
            raise Refused("unrecognised", raw)
        if op == "//" and lang == "python":
            raise Refused("floor_division", raw)
        na, nb = _number(a, raw, lang), _number(b, raw, lang)
        if nb.value == 0:
            raise Refused("zero_denominator", raw)
        if op == "//":
            if na.decimal or nb.decimal:
                raise Refused("rational_of_decimal", raw)
            return sign, ("rational", na.value, nb.value, "rational_literal")
        return sign, ("quotient", na, nb)
    if any(c in _WS for c in t):
        raise Refused("whitespace_inside", raw)
    return sign, ("number", _number(t, raw, lang))


def _quotient_bound(p: _Number, q: _Number) -> Fraction:
    aq, ap = abs(q.value), abs(p.value)
    assert aq > q.bound
    return (p.bound * aq + ap * q.bound) / (aq * (aq - q.bound))


def typed_literal(raw: str, lang=None) -> Typed:
    """Typed(value, kind, bound, form) for one written entry; see the module docstring."""
    sign, s = _parse(raw, lang)
    if s[0] == "rational":
        return Typed(sign * Fraction(s[1], s[2]), INTENDED, Fraction(0), s[3])
    if s[0] == "number":
        n = s[1]
        if n.decimal:
            return Typed(sign * n.value, WRITTEN_DECIMAL, n.bound, "decimal")
        return Typed(sign * n.value, INTENDED, Fraction(0), "integer")
    p, q = s[1], s[2]
    value = sign * p.value / q.value
    if not (p.decimal or q.decimal):
        return Typed(value, INTENDED, Fraction(0), "quotient")
    return Typed(value, WRITTEN_DECIMAL, _quotient_bound(p, q), "decimal_quotient")


def _v1_reading(n: _Number, S: int):
    if not n.decimal or n.sig < S:
        return n.value, n.value
    return n.value - n.bound, n.value + n.bound


def typed_entry(raw: str, S: int = 6, lang=None):
    """("exact", Fraction) or ("box", lo, hi): v1's rule, unchanged on v1's forms, extended to v2's forms."""
    if not isinstance(raw, str):
        raise TypeError(f"typed_entry_v2: expected the written text (str), got {type(raw).__name__}")
    if not isinstance(S, int) or isinstance(S, bool) or S < 1:
        raise ValueError(f"typed_entry_v2: S must be an int >= 1, got {S!r}")
    if lang not in LANGS:
        raise ValueError(f"typed_entry_v2: lang must be one of {LANGS}, got {lang!r}")
    try:
        return _v1.typed_entry(raw, S)
    except ValueError:
        pass
    sign, s = _parse(raw, lang)
    if s[0] == "rational":
        return ("exact", sign * Fraction(s[1], s[2]))
    if s[0] == "number":
        lo, hi = _v1_reading(s[1], S)
    else:
        plo, phi = _v1_reading(s[1], S)
        qlo, qhi = _v1_reading(s[2], S)
        corners = [a / b for a in (plo, phi) for b in (qlo, qhi)]
        lo, hi = min(corners), max(corners)
    lo, hi = (lo, hi) if sign > 0 else (-hi, -lo)
    return ("exact", lo) if lo == hi else ("box", lo, hi)
