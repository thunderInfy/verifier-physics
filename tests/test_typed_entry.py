"""The frozen decimal-reading rule physverify/typed_entry.py: every listed case, one assertion each."""

from fractions import Fraction as F

import pytest

from physverify.typed_entry import typed_entry


def box(v, d):
    v, h = F(v), F(5, 10 ** (d + 1))
    return ("box", v - h, v + h)


@pytest.mark.parametrize("raw, S, want", [
    ("1", 6, ("exact", F(1))),
    ("-3", 6, ("exact", F(-3))),
    ("+2", 6, ("exact", F(2))),
    ("1234567", 6, ("exact", F(1234567))),        # integers are exact whatever their length
    ("007", 6, ("exact", F(7))),
    ("3/4", 6, ("exact", F(3, 4))),
    ("-1/6", 6, ("exact", F(-1, 6))),
    ("+1/6", 6, ("exact", F(1, 6))),
    ("2/4", 6, ("exact", F(1, 2))),
    ("1.0", 6, ("exact", F(1))),                  # 2 significant digits
    ("0.0", 6, ("exact", F(0))),                  # all zeros: 0 significant digits
    ("-0.0", 6, ("exact", F(0))),
    ("-0", 6, ("exact", F(0))),
    ("0.000000000000000", 6, ("exact", F(0))),
    ("0.75", 6, ("exact", F(3, 4))),
    ("0.000123", 6, ("exact", F(123, 10 ** 6))),  # 3 significant digits
    ("0.50000", 6, ("exact", F(1, 2))),           # 5 significant digits
    ("0.500000", 6, box("0.5", 6)),               # 6: the box
    ("100.0", 4, box("100", 1)),                  # 4 significant digits, S = 4
    ("100.0", 6, ("exact", F(100))),
    ("0.166667", 6, box("0.166667", 6)),
    ("-0.707106781186548", 6, box("-0.707106781186548", 15)),
    ("0.333333333333", 10, box("0.333333333333", 12)),
    ("0.333333333333", 13, ("exact", F(333333333333, 10 ** 12))),
    ("0.0001234", 4, box("0.0001234", 7)),        # leading zeros do not count: 4 digits
    ("0.0001234", 5, ("exact", F(1234, 10 ** 7))),
    ("  0.5  ", 6, ("exact", F(1, 2))),           # surrounding whitespace stripped
    ("\t1/2\n", 6, ("exact", F(1, 2))),
])
def test_cases(raw, S, want):
    assert typed_entry(raw, S) == want


def test_default_S_is_6():
    assert typed_entry("0.12345") == ("exact", F(12345, 10 ** 5))
    assert typed_entry("0.123456") == box("0.123456", 6)


def test_exact_is_the_written_decimal_not_the_double():
    kind, v = typed_entry("0.1")
    assert kind == "exact" and v == F(1, 10) and v != F(0.1)


@pytest.mark.parametrize("raw", [
    "1e-3", "1.5E2", "1E2", ".5", "5.", ".", "1/0", "1/-2", "1/2.0", "0.5/2", "--1", "+-1", "1_000", "1_0.5",
    "١", "1.٢", "inf", "nan", "-inf", "0x10", "", " ", "1 /2", "0. 5", "1,5", " 1", "one",
])
def test_refused(raw):
    with pytest.raises(ValueError):
        typed_entry(raw)


@pytest.mark.parametrize("raw", [0.5, 1, F(1, 2), True, None, b"0.5"])
def test_not_text(raw):
    with pytest.raises(TypeError):
        typed_entry(raw)


@pytest.mark.parametrize("S", [0, -1, 1.5, True, "6"])
def test_bad_S(S):
    with pytest.raises(ValueError):
        typed_entry("0.5", S)
