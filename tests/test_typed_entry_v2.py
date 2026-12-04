"""physverify/typed_entry_v2.py: forms, kinds, bounds, refusals, and agreement with v1 on every literal v1 accepts."""

import ast
import itertools
from fractions import Fraction as F
from pathlib import Path

import pytest

from physverify import typed_entry as v1
from physverify.typed_entry_v2 import INTENDED, WRITTEN_DECIMAL, Refused, typed_entry, typed_literal

W, I = WRITTEN_DECIMAL, INTENDED


def half(d, e=0):
    """Half a unit in the last written digit: d digits after the point, exponent e."""
    return F(5, 10 ** (d + 1)) * F(10) ** e


# raw, lang, value, kind, bound, form
CASES = [
    # integers and integer quotients (INTENDED)
    ("1", None, F(1), I, 0, "integer"),
    ("-3", None, F(-3), I, 0, "integer"),
    ("007", None, F(7), I, 0, "integer"),
    ("1/6", None, F(1, 6), I, 0, "quotient"),
    ("1 / 6", None, F(1, 6), I, 0, "quotient"),
    ("-1/6", None, F(-1, 6), I, 0, "quotient"),
    ("+3 /4", None, F(3, 4), I, 0, "quotient"),
    ("1//6", None, F(1, 6), I, 0, "rational_literal"),
    ("-1 // 6", "julia", F(-1, 6), I, 0, "rational_literal"),
    ("Rational(1,6)", None, F(1, 6), I, 0, "rational_call"),
    ("Rational(1, 6)", None, F(1, 6), I, 0, "rational_call"),
    ("sympy.Rational(-1, 6)", None, F(-1, 6), I, 0, "rational_call"),
    ("sp.Rational(1,-6)", None, F(-1, 6), I, 0, "rational_call"),
    ("Rational{Int}(2,4)", None, F(1, 2), I, 0, "rational_call"),
    ("Fraction(3, 4)", None, F(3, 4), I, 0, "rational_call"),
    ("-Fraction(3, 4)", None, F(-3, 4), I, 0, "rational_call"),
    ("1_8", "fortran", F(1), I, 0, "integer"),
    ("1_000", "python", F(1000), I, 0, "integer"),
    ("1_000_000", None, F(10 ** 6), I, 0, "integer"),
    # decimals (WRITTEN-DECIMAL; 0.5 is exactly 1/2 but its kind is WRITTEN-DECIMAL)
    ("0.5", None, F(1, 2), W, F(5, 100), "decimal"),
    ("0.75", None, F(3, 4), W, half(2), "decimal"),
    ("0.1481", None, F(1481, 10 ** 4), W, F(5, 10 ** 5), "decimal"),
    ("-1.207106781186548", None, F(-1207106781186548, 10 ** 15), W, half(15), "decimal"),
    # Fortran exponent letters d/D and kinds
    ("1.d0", None, F(1), W, F(1, 2), "decimal"),
    ("1.D0", None, F(1), W, F(1, 2), "decimal"),
    ("1.5D-3", None, F(15, 10 ** 4), W, F(5, 100) * F(1, 1000), "decimal"),
    ("1.5d-3", None, F(3, 2000), W, half(1, -3), "decimal"),
    ("0.5d0", None, F(1, 2), W, half(1), "decimal"),
    ("2.5d+2", None, F(250), W, half(1, 2), "decimal"),
    ("1d0", None, F(1), W, F(1, 2), "decimal"),
    ("1.0_dp", None, F(1), W, half(1), "decimal"),
    ("0.5_wp", None, F(1, 2), W, half(1), "decimal"),
    ("0.25_rk", None, F(1, 4), W, half(2), "decimal"),
    ("1.0_8", "fortran", F(1), W, half(1), "decimal"),
    ("1._8", None, F(1), W, F(1, 2), "decimal"),
    ("1.5e-3_dp", None, F(3, 2000), W, half(1, -3), "decimal"),
    ("-0.5_dp", None, F(-1, 2), W, half(1), "decimal"),
    # exponents e/E and Julia f
    ("1e-3", None, F(1, 1000), W, half(0, -3), "decimal"),
    ("1.5E2", None, F(150), W, half(1, 2), "decimal"),
    ("0.5f0", None, F(1, 2), W, half(1), "decimal"),
    # trailing dot, leading dot
    ("1.", None, F(1), W, F(1, 2), "decimal"),
    ("2.e0", None, F(2), W, F(1, 2), "decimal"),
    ("-3.", None, F(-3), W, F(1, 2), "decimal"),
    (".5", None, F(1, 2), W, half(1), "decimal"),
    # digit separators
    ("1_000.0", None, F(1000), W, half(1), "decimal"),
    ("1_000.000_1", None, F(10000001, 10 ** 4), W, half(4), "decimal"),
    ("0.333_333", "julia", F(333333, 10 ** 6), W, half(6), "decimal"),
    ("1.0_8", "python", F(108, 100), W, half(2), "decimal"),
    ("1e1_0", "julia", F(10 ** 10), W, half(0, 10), "decimal"),
    ("1e1_0", "fortran", F(10), W, half(0, 1), "decimal"),
    ("1._e0", None, F(1), W, F(1, 2), "decimal"),  # Fortran kind named e0
    ("1e+05", None, F(10 ** 5), W, half(0, 5), "decimal"),
]


@pytest.mark.parametrize("raw, lang, value, kind, bound, form", CASES)
def test_forms(raw, lang, value, kind, bound, form):
    t = typed_literal(raw, lang)
    assert (t.value, t.kind, t.bound, t.form) == (value, kind, F(bound), form)


def test_bound_examples_from_the_brief():
    assert typed_literal("0.5").bound == F(5, 100)
    assert typed_literal("0.1481").bound == F(5, 10 ** 5)
    assert typed_literal("1.5d-3").bound == F(5, 100) * F(1, 10 ** 3)


def test_written_decimal_is_the_written_value_not_the_double():
    t = typed_literal("0.1")
    assert t.value == F(1, 10) and t.value != F(0.1) and t.kind == W


def qbound(p, hp, q, hq):
    return (hp * abs(q) + abs(p) * hq) / (abs(q) * (abs(q) - hq))


@pytest.mark.parametrize("raw, p, hp, q, hq", [
    ("1.0/6.0", F(1), half(1), F(6), half(1)),
    ("1.0d0/6.0d0", F(1), half(1), F(6), half(1)),
    ("1.0 / 6", F(1), half(1), F(6), F(0)),
    ("1/6.0", F(1), F(0), F(6), half(1)),
    ("1.5e-3/0.25", F(3, 2000), half(1, -3), F(1, 4), half(2)),
    ("2._dp/3._dp", F(2), F(1, 2), F(3), F(1, 2)),
])
def test_decimal_quotients(raw, p, hp, q, hq):
    t = typed_literal(raw)
    assert t.kind == W and t.form == "decimal_quotient"
    assert t.value == p / q
    assert t.bound == qbound(p, hp, q, hq)


def test_decimal_quotient_sign():
    assert typed_literal("-1.0/6.0").value == F(-1, 6)
    assert typed_literal("-1.0/6.0").bound == typed_literal("1.0/6.0").bound


@pytest.mark.parametrize("raw", ["1.0/6.0", "2._dp/3._dp", "1.5e-3/0.25", "0.1/0.3"])
def test_quotient_bound_is_a_bound(raw):
    """|p'/q' - p/q| <= h at every corner and the midpoints of the operand boxes."""
    t = typed_literal(raw)
    a, b = raw.split("/")
    p, q = typed_literal(a), typed_literal(b)
    for sp, sq in itertools.product((-1, 0, 1), repeat=2):
        assert abs((p.value + sp * p.bound) / (q.value + sq * q.bound) - t.value) <= t.bound


@pytest.mark.parametrize("raw, lang, reason", [
    ("0x1.8p-1", None, "hex_float"),
    ("0x1p3", None, "hex_float"),
    ("-0X1.0P0", None, "hex_float"),
    ("0x10", None, "hex_integer"),
    ("inf", None, "inf_nan"),
    ("-Inf", None, "inf_nan"),
    ("nan", None, "inf_nan"),
    ("", None, "empty"),
    ("  ", None, "empty"),
    ("1.٢", None, "non_ascii"),
    ("0. 5", None, "whitespace_inside"),
    ("1/0", None, "zero_denominator"),
    ("1.0/0.0", None, "zero_denominator"),
    ("1//0", None, "zero_denominator"),
    ("Rational(1, 0)", None, "zero_denominator"),
    ("1/-2", None, "signed_denominator"),
    ("1.0_8", None, "ambiguous_underscore"),
    ("1_8", None, "ambiguous_underscore"),
    ("1_000", None, "ambiguous_underscore"),
    ("0.333_333", None, "ambiguous_underscore"),
    ("1__0", None, "bad_underscore"),
    ("1_", None, "bad_underscore"),
    ("1e1_0", None, "ambiguous_underscore"),
    ("1.5e3_8", None, "ambiguous_underscore"),
    ("1._", None, "bad_underscore"),
    ("1.0d1_0", "julia", "bad_underscore"),
    ("1_.0", None, "bad_underscore"),
    ("1e-9" + "9" * 5000, None, "exponent_out_of_range"),
    ("1.0d0_8", None, "bad_underscore"),
    ("1.0d0_dp", "fortran", "bad_underscore"),
    ("1_000.0", "fortran", "bad_underscore"),
    ("1.0_dp", "python", "bad_underscore"),
    ("0.5f0", "fortran", "unrecognised"),
    ("1.0//6", None, "rational_of_decimal"),
    ("1//6", "python", "floor_division"),
    ("1e999", None, "exponent_out_of_range"),
    ("--1", None, "unrecognised"),
    ("+-1", None, "unrecognised"),
    ("- 1", None, "unrecognised"),
    ("1/2/3", None, "unrecognised"),
    ("2*0.5", None, "unrecognised"),
    ("(1/6)", None, "unrecognised"),
    ("1,5", None, "unrecognised"),
    ("one", None, "unrecognised"),
    (".", None, "unrecognised"),
    ("1.0j", None, "unrecognised"),
    ("sqrt(2.0)", None, "unrecognised"),
    ("e5", None, "unrecognised"),
])
def test_refused(raw, lang, reason):
    with pytest.raises(Refused) as e:
        typed_literal(raw, lang)
    assert e.value.reason == reason
    assert isinstance(e.value, ValueError)


@pytest.mark.parametrize("raw", [0.5, 1, F(1, 2), True, None, b"0.5"])
def test_not_text(raw):
    with pytest.raises(TypeError):
        typed_literal(raw)
    with pytest.raises(TypeError):
        typed_entry(raw)


def test_bad_lang():
    with pytest.raises(ValueError):
        typed_literal("1", "c")
    with pytest.raises(ValueError):
        typed_entry("1", 6, "c")


# --- agreement with v1 -------------------------------------------------------------------------------------------

def v1_accepted_from_its_tests():
    """Every raw string that tests/test_typed_entry.py passes to typed_entry and expects to be accepted."""
    tree = ast.parse((Path(__file__).parent / "test_typed_entry.py").read_text())
    raws = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name in ("test_cases", "test_default_S_is_6",
                                                                "test_exact_is_the_written_decimal_not_the_double"):
            for dec in node.decorator_list:
                if isinstance(dec, ast.Call):
                    for elt in dec.args[1].elts:
                        raws.add(ast.literal_eval(elt.elts[0]))
            for call in ast.walk(node):
                if (isinstance(call, ast.Call) and getattr(call.func, "id", None) == "typed_entry"
                        and isinstance(call.args[0], ast.Constant)):
                    raws.add(ast.literal_eval(call.args[0]))
    return sorted(raws)


V1_RAWS = v1_accepted_from_its_tests()
# plus forms built from v1's grammar
V1_RAWS += [s + x for s in ("", "-", "+") for x in ("0", "12", "5/7", "10/4", "0.1", "3.14159265358979",
                                                      "0.000000", "123456.7", "0.0001")]


def test_v1_list_is_not_empty():
    assert len(V1_RAWS) > 40 and "0.166667" in V1_RAWS


@pytest.mark.parametrize("raw", V1_RAWS)
@pytest.mark.parametrize("lang", [None, "fortran", "python", "julia"])
def test_same_value_as_v1(raw, lang):
    for S in (1, 4, 6, 10, 13):
        r1 = v1.typed_entry(raw, S)
        value = r1[1] if r1[0] == "exact" else (r1[1] + r1[2]) / 2
        assert typed_literal(raw, lang).value == value
        assert typed_entry(raw, S, lang) == r1


@pytest.mark.parametrize("raw", V1_RAWS)
def test_v1_kinds(raw):
    t = typed_literal(raw)
    assert t.kind == (W if "." in raw else I)
    assert (t.bound == 0) == (t.kind == I)


# --- typed_entry (v1 API) on the new forms ------------------------------------------------------------------------

def test_typed_entry_new_forms():
    assert typed_entry("1.d0") == ("exact", F(1))
    assert typed_entry("0.5_dp") == ("exact", F(1, 2))
    assert typed_entry("1 / 6") == ("exact", F(1, 6))
    assert typed_entry("1//6") == ("exact", F(1, 6))
    assert typed_entry("Rational(1, 6)") == ("exact", F(1, 6))
    assert typed_entry("1.0/6.0") == ("exact", F(1, 6))
    v = F(1666667, 10 ** 7)
    assert typed_entry("0.1666667d0") == ("box", v - half(7), v + half(7))
    assert typed_entry("-0.1666667d0") == ("box", -v - half(7), -v + half(7))


def test_typed_entry_decimal_quotient_box():
    lo, hi = F(1666665, 10 ** 7), F(1666675, 10 ** 7)
    kind, a, b = typed_entry("0.166667/1.0")
    assert kind == "box" and (a, b) == (lo, hi)
    kind, a, b = typed_entry("-1.0/6.00000")
    assert kind == "box" and a == F(-1) / (6 - half(5)) and b == F(-1) / (6 + half(5))


def test_typed_entry_refusals_are_value_errors():
    for raw in ("0x1p3", "1.0_8", "1e999", ""):
        with pytest.raises(ValueError):
            typed_entry(raw)
    with pytest.raises(ValueError):
        typed_entry("0.5", 0)
