"""The decimal-reading rule for printed tableau entries (agreed 2026-12-02; frozen by the prereg).

    typed_entry(raw, S=6) -> ("exact", Fraction) | ("box", lo, hi)

* An integer ("1", "-3") or a fraction ("3/4", "-1/6") is exact.
* A decimal literal ("0.25", "-1.207106781186548") is read as the exact rational of its written digits (never the
  IEEE double a program would execute). Its significant digits are its written digits with the leading zeros
  dropped; trailing zeros count ("0.500000" has 6, "1.0" has 2, "0.000123" has 3, "100.0" has 4). A literal whose
  digits are all zero ("0.0", "-0.000") has 0 significant digits.
  - fewer than S significant digits: exact (width 0);
  - S or more: the closed box [v - h, v + h], h = half a unit in the last written digit = 5 * 10^-(d+1) for d
    digits after the point.
* Everything else is an explicit decision (each one is tested in tests/test_typed_entry.py):
  - surrounding ASCII whitespace is stripped; whitespace inside the literal is refused;
  - one leading sign, "+" or "-", is allowed on integers, fractions and decimals (on a fraction only before the
    numerator); "-0", "-0.0" read as exact 0; the sign is not a significant digit;
  - refused (ValueError): exponents ("1e-3", "1.5E2"), a bare point (".5", "5.", "."), a zero denominator ("1/0"),
    a signed or decimal denominator ("1/-2", "1/2.0"), a decimal numerator ("0.5/2"), two signs ("--1", "+-1"),
    underscores ("1_000", which Python's Fraction would accept), non-ASCII digits, "inf"/"nan", hex, the empty
    string;
  - not a str (a float, an int, a Fraction, bool, None): TypeError. A float has no written digits to count;
  - S must be an int >= 1 (ValueError otherwise).

Standard library only, pure (no I/O, no global state).
"""

from __future__ import annotations

import re
from fractions import Fraction

_INT = re.compile(r"[+-]?[0-9]+")
_FRAC = re.compile(r"([+-]?[0-9]+)/([0-9]+)")
_DEC = re.compile(r"([+-]?)([0-9]+)\.([0-9]+)")
_WS = " \t\n\r\f\v"


def typed_entry(raw: str, S: int = 6):
    """("exact", Fraction) or ("box", lo, hi) for one written entry; see the module docstring."""
    if not isinstance(raw, str):
        raise TypeError(f"typed_entry: expected the written text (str), got {type(raw).__name__}")
    if not isinstance(S, int) or isinstance(S, bool) or S < 1:
        raise ValueError(f"typed_entry: S must be an int >= 1, got {S!r}")
    t = raw.strip(_WS)
    if _INT.fullmatch(t):
        return ("exact", Fraction(int(t)))
    m = _FRAC.fullmatch(t)
    if m:
        den = int(m[2])
        if den == 0:
            raise ValueError(f"typed_entry: zero denominator in {raw!r}")
        return ("exact", Fraction(int(m[1]), den))
    m = _DEC.fullmatch(t)
    if m:
        ip, fp = m[2], m[3]
        d = len(fp)
        value = Fraction(int(ip + fp), 10 ** d)
        if m[1] == "-":
            value = -value
        sig = len((ip + fp).lstrip("0"))
        if sig < S:
            return ("exact", value)
        h = Fraction(5, 10 ** (d + 1))
        return ("box", value - h, value + h)
    raise ValueError(f"typed_entry: {raw!r} is not an integer, a fraction a/b or a decimal d.ddd")

