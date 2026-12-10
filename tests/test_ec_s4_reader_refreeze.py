"""EC s4 reader refreeze (benchmark/ec_s4/ADDENDUM_READER_2.md): R1 (literal-only operations Julia rounds: one test
per row of the R1 table) and R2 (type-specialised dispatch), plus the two example toys of the Julia differential's
MISMATCHES.md. Toy sources only (our own Burgers / Euler text), no package source."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "benchmark" / "ec_s4" / "reader"))
sys.path.insert(0, str(ROOT / "benchmark" / "ec_s4" / "review_r2"))

import ec_check as C  # noqa: E402
import ec_reader as R  # noqa: E402
from r2_printer import HELPERS_JL  # noqa: E402

V, F, U = "VERIFIED", "REFUTED", "UNKNOWN"

BURGERS = """struct InviscidBurgersEquation1D end
struct OtherEquation end
{pre}
@inline function flux_case(u_ll, u_rr, orientation::Integer, equations::InviscidBurgersEquation1D)
    ue_ll = u_ll[1]
    ue_rr = u_rr[1]
    s = ue_ll^2 + ue_ll * ue_rr + ue_rr^2
    return SVector({expr})
end
"""


def burgers(expr, pre="", direction=None):
    """The Burgers EC flux is s / 6 with s = uL^2 + uL uR + uR^2: `expr` is a way of writing it."""
    src = BURGERS.format(expr=expr, pre=pre)
    return C.check_key({"case.jl": src, "helpers.jl": HELPERS_JL}, "case.jl", "burgers", name="flux_case",
                       direction=direction)


def lit_texts(r):
    return [x["text"] for x in r["certificate"].get("literals", [])]


def lit(r, text):
    recs = [x for x in r["certificate"].get("literals", []) if x["text"] == text]
    assert recs, (text, lit_texts(r))
    return recs[0]


def is_float_constant(r):
    return r["verdict"] == U and (r["reason"] or "").startswith("float constant")


# ------------------------------------------------------------------------------------------- R1, one test per row

def test_r1_row1_int_division_unchanged_and_beyond_2_53_refused():
    r = burgers("s * (1/6)")
    assert r["verdict"] == V and "lit:text" in r["tags"] and lit(r, "1/6")["kind"] == "integer division"
    r = burgers("s * (9007199254740993/54043195528445958)")     # = 1/6, but both Ints round on conversion
    assert is_float_constant(r) and "2^53" in r["reason"], r["reason"]


def test_r1_row2_inv_of_an_int_is_recorded_and_tagged():
    r = burgers("s * inv(6)")
    assert r["verdict"] == V and "lit:text" in r["tags"], (r["verdict"], r["reason"], r["tags"])
    rec = lit(r, "inv(6)")
    assert rec["kind"] == "integer division" and rec["value"] == "1/6" and rec["inexact_binary"] is True
    r = burgers("s * inv(2 * 3)")                                 # an Int expression
    assert r["verdict"] == V and "lit:text" in r["tags"] and lit(r, "inv((2 * 3))")
    r = burgers("s * inv(2) / 3")                                 # exact in binary: unchanged, no tag
    assert r["verdict"] == V and "lit:text" not in r["tags"]
    r = burgers("s * inv(0)")                                     # Inf in Julia
    assert r["verdict"] == U and r["reason"] == "unparsed: integer division by zero"


def test_r1_row2_inv_of_an_int_is_not_silently_exact_on_a_wrong_flux():
    r = burgers("s * inv(7)")
    assert r["verdict"] == F and "lit:text" in r["tags"] and lit(r, "inv(7)")


def test_r1_row3_int_to_the_minus_one():
    r = burgers("s * 6^-1")
    assert r["verdict"] == V and "lit:text" in r["tags"] and lit(r, "(6 ^ -1)")["kind"] == "integer division"


def test_r1_row4_int_to_a_power_below_minus_one():
    r = burgers("s * (3^-2 * 1.5)")
    assert is_float_constant(r), r["reason"]
    r = burgers("s * 2^-1 / 3")                                   # 2^-1 exact in binary: unchanged
    assert r["verdict"] == V and "lit:text" not in r["tags"]


def test_r1_row5_sqrt_of_a_constant():
    for e in ("s * sqrt(2) * sqrt(2) / 12", "s * √2 * √2 / 12"):
        r = burgers(e)
        assert is_float_constant(r) and "sqrt of a constant" in r["reason"], (e, r["reason"])
    for e in ("s / sqrt(36)", "s / √36", "s * sqrt(0.25) / 3"):  # exact in Julia: read as before
        r = burgers(e)
        assert r["verdict"] == V and "lit:text" not in r["tags"], (e, r["verdict"], r["reason"])


def test_r1_row6_log_of_a_constant():
    r = burgers("s / 6 + log(2) - log(2)")
    assert is_float_constant(r) and "log of a constant" in r["reason"], r["reason"]
    r = burgers("s / 6 + log(1)")
    assert r["verdict"] == V


def test_r1_row7_exp_of_a_constant_still_refused():
    r = burgers("s * exp(1) / exp(1) / 6")
    assert r["verdict"] == U and r["reason"].startswith("non-smooth or exp")


@pytest.mark.parametrize("call", ["log2(3)", "log10(3)", "log1p(1)", "log(2, 3)", "exp2(1)", "expm1(1)", "cbrt(2)",
                                  "hypot(3, 4)", "sin(1)", "atan(1, 2)", "float(6)", "Float64(6)", "Float32(6)",
                                  "big(6)", "BigFloat(6)"])
def test_r1_row8_other_float_functions_still_external(call):
    r = burgers(f"s / 6 * {call} / {call}")
    assert r["verdict"] == U and r["reason"].startswith("external call"), (call, r["reason"])


def test_r1_row9_left_division_still_refused():
    r = burgers("6 \\ s")
    assert r["verdict"] == U and r["reason"].startswith("unparsed: operator \\")


def test_r1_row10_non_integer_exponent_still_refused():
    r = burgers("s * 2^0.5 / 2^0.5 / 6")
    assert r["verdict"] == U and r["reason"].startswith("unparsed")


def test_r1_row11_float_constant_arithmetic_is_recorded():
    for e, text in (("s * (1.0 / 6.0)", "(1.0 / 6.0)"), ("s * (1 / 6.0)", "(1 / 6.0)"),
                    ("s * ((1//3) * 0.5)", "(((1 // 3)) * 0.5)")):
        r = burgers(e)
        assert r["verdict"] == V and "lit:text" in r["tags"], (e, r["reason"])
        rec = lit(r, text)
        assert rec["kind"] == "float constant operation" and rec["value"] == "1/6"
    r = burgers("s * (0.5 * 0.5) * 2 / 3")                       # exact in binary: no tag
    assert r["verdict"] == V and "lit:text" not in r["tags"]


def test_r1_row12_inv_of_a_float_constant():
    r = burgers("s * inv(6.0)")
    assert r["verdict"] == V and "lit:text" in r["tags"] and lit(r, "inv(6.0)")["kind"] == "float constant operation"


def test_r1_row13_powers_of_a_float_constant():
    r = burgers("s * 6.0^-1")
    assert r["verdict"] == V and "lit:text" in r["tags"]
    r = burgers("s * (3.0^-2 * 1.5)")
    assert is_float_constant(r), r["reason"]
    r = burgers("s * 1.5^2 / 13.5")             # 1.5^2 = 2.25 exact in binary: read as before, no record
    assert r["verdict"] == V and "lit:text" not in r["tags"]


def test_r1_row14_muladd_of_constants():
    r = burgers("s / muladd(2.0, 2.0, 2.0)")                     # 6, exact
    assert r["verdict"] == V and "fn:muladd" in r["tags"]
    r = burgers("s / fma(2, 2, 2)")                               # Int, exact
    assert r["verdict"] == V
    r = burgers("s * muladd(0.5, 1.0, -0.5 / 1.5)")               # 1/6, inexact
    assert is_float_constant(r), r["reason"]


def test_r1_row15_helper_of_constants():
    r = burgers("s / 6 + ln_mean(2.0, 4.0) - ln_mean(2.0, 4.0)")
    assert is_float_constant(r) and "ln_mean of constants" in r["reason"], r["reason"]


def test_r1_row16_int_beyond_2_53_meeting_a_float():
    r = burgers("s * 9007199254740993 / 54043195528445958")
    assert r["verdict"] == V and "lit:text" in r["tags"], r["reason"]
    assert any(x["kind"] == "int to Float64" and x["text"] == "9007199254740993 -> Float64"
               for x in r["certificate"]["literals"])


def test_r1_row17_float32_constants_refused():
    r = burgers("s * (1f0 / 6f0)")
    assert is_float_constant(r) and "Float32" in r["reason"], r["reason"]
    r = burgers("s * inv(6) * 1f0")                              # a Float32 literal after a recorded constant
    assert is_float_constant(r) and "Float32" in r["reason"], r["reason"]


def test_r1_row18_zero_one_oftype():
    r = burgers("oftype(ue_ll, 1/6) * s")
    assert r["verdict"] == V and lit(r, "1/6")
    r = burgers("s / 6 + zero(ue_ll)")
    assert r["verdict"] == V and "lit:text" not in r["tags"]
    r = burgers("one(ue_ll) / 6 * s")                             # over-fires (documented): a tag only
    assert r["verdict"] == V and "lit:text" in r["tags"]


def test_r1_row19_rational_literal_unchanged():
    r = burgers("s * (1//6)")
    assert r["verdict"] == V and "lit:text" not in r["tags"]


def test_r1_row20_int_arithmetic_unchanged():
    r = burgers("s / (2 * 3)")
    assert r["verdict"] == V and "lit:text" not in r["tags"]


def test_r1_row21_inexact_decimal_literal_unchanged():
    r = burgers("s * 0.1 / 0.6")
    assert r["verdict"] == V and "lit:text" in r["tags"] and lit(r, "0.1")["kind"] == "float64"


# ------------------------------------------------------------------------------------------------------------ R2

def is_r2(r):
    return r["verdict"] == U and (r["reason"] or "").startswith("type-specialised dispatch")


@pytest.mark.parametrize("pre", [
    "sixth(x::Float64) = x / 6\nsixth(x::Real) = x / 7\n",                       # Float64 vs Real
    "sixth(x::Float32) = x / 7\nsixth(x::Real) = x / 6\n",                       # Float32 vs Real
    "sixth(x::Float64) = x / 6\nsixth(x::Float32) = x / 7\n",                    # incomparable, no generic method
    "sixth(x::Float64) = x / 6\nsixth(x) = x / 7\n",                             # Float64 vs unannotated
    "sixth(x::Float64) = x / 6\nsixth(x::T) where {T} = x / 7\n",                # vs a type variable
    "sixth(x::Float64) = x / 6\nsixth(x::T) where {T<:AbstractFloat} = x / 7\n",  # vs a bounded type variable
    "sixth(x::Float64) = x / 6\nsixth(x::Number) = x / 7\n",
])
def test_r2_fires(pre):
    r = burgers("sixth(s)", pre=pre)
    assert r["verdict"] == U, (pre, r["verdict"], r["reason"])
    r2 = [x for x in r["certificate"]["reasons_all"] if x["code"] == "type-specialised dispatch"]
    assert r2 and r2[0]["detail"].count("sixth(") == 2 and r2[0]["rank"] == "R0.17", (pre, r["reason"])
    # D2 alone already refuses an ambiguous pair (Float32 vs Real: no Float32 in its builtin table) as an
    # external call, the lower rank; R2 is then listed too
    assert is_r2(r) or r["reason"] == "external call: sixth (dispatch: 2 methods match)", r["reason"]


def test_r2_int_vs_integer_fires():
    pre = "scale(k::Int, x) = x / k\nscale(k::Integer, x) = x / (k + 1)\n"
    r = burgers("scale(6, s)", pre=pre)
    assert is_r2(r), r["reason"]


@pytest.mark.parametrize("pre", [
    "sixth(x) = x / 6\n",                                                         # a single generic method
    "sixth(x) = x / 6\nsixth(x, y) = x / y\n",                                    # arity only
    "sixth(x::Float64) = x / 6\n",                                                # EXPLICIT NON-TRIGGER (R2)
])
def test_r2_does_not_fire(pre):
    r = burgers("sixth(s)", pre=pre)
    assert r["verdict"] == V, (pre, r["verdict"], r["reason"])


def test_r2_non_numeric_argument_does_not_fire():
    pre = ("sixth(x, e::InviscidBurgersEquation1D) = x / 6\n"
           "sixth(x, e::OtherEquation) = x / 7\n")
    r = burgers("sixth(s, equations)", pre=pre)
    assert r["verdict"] == V, (r["verdict"], r["reason"])


def test_r2_nested_helper_fires():
    pre = "inner(x::Float64) = x / 6\ninner(x::Real) = x / 7\nouter(x) = inner(x)\n"
    r = burgers("outer(s)", pre=pre)
    assert is_r2(r), r["reason"]
    assert "inner" in r["reason"]


def test_r2_key_name_with_methods_by_number_type_fires():
    extra = ("@inline function flux_case(u_ll, u_rr, orientation::Int, equations::InviscidBurgersEquation1D)\n"
             "    return SVector(u_ll[1])\nend\n")
    r = burgers("s / 6", pre=extra, direction="orientation")
    assert is_r2(r) and "flux_case" in r["reason"], r["reason"]


def test_r2_orientation_and_normal_forms_do_not_fire():
    extra = ("@inline function flux_case(u_ll, u_rr, normal::AbstractVector, equations::InviscidBurgersEquation1D)\n"
             "    return SVector(u_ll[1])\nend\n")
    r = burgers("s / 6", pre=extra, direction="orientation")
    assert r["verdict"] == V, r["reason"]


def test_r2_unit_rule():
    src = R.Source({"t.jl": "f(x::Float64) = x\nf(x::Real) = x\ng(x::Float64) = x\nh(x, y) = x\nh(x) = x\n"
                            "struct A end\nstruct B end\nk(x, a::A) = x\nk(x, b::B) = x\n"
                            "m(x::Int) = x\nm(x::Integer) = x\nln_mean(x::Float64, y::Float64) = x\n"
                            "ln_mean(x, y) = x\n"})
    assert len(R.type_specialised(src, "f", 1)) == 2
    assert R.type_specialised(src, "g", 1) == []
    assert R.type_specialised(src, "g", 1, builtin=True) != []     # a same-source method of a builtin's name
    assert R.type_specialised(src, "h", 1) == [] and R.type_specialised(src, "h", 2) == []
    assert R.type_specialised(src, "k", 2) == []
    assert len(R.type_specialised(src, "m", 1)) == 2
    assert R.type_specialised(src, "ln_mean", 2) == []             # H1: by name


# ---------------------------------------------------------------------------- the two reported example toys

TOY_A_00064 = """# Generated by benchmark/ec_s4/review_r2 (our own code). case 00064

struct InviscidBurgersEquation1D end

@inline function flux_case(u_ll, u_rr, orientation::Integer, equations::InviscidBurgersEquation1D)
    ue_ll = u_ll[1]
    ue_rr = u_rr[1]
    return SVector((ue_ll^2 + ue_ll * ue_rr + ue_rr^2) * inv(6))
end
"""

TOY_B_00280 = """# Generated by benchmark/ec_s4/review_r2 (our own code). case 00280

struct CompressibleEulerEquations1D{RealT <: Real}
    gamma::RealT
end

@inline avg(a::Float64, b::Float64) = (a + b) / 3
@inline avg(a::Real, b::Real) = 0.5 * (a + b)

@inline function flux_case(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D)
    rho_ll = u_ll[1]
    v1_ll = u_ll[2] / rho_ll
    p_ll = (equations.gamma - 1) * (u_ll[3] - 0.5 * (u_ll[2] * v1_ll))
    rho_rr = u_rr[1]
    v1_rr = u_rr[2] / rho_rr
    p_rr = (equations.gamma - 1) * (u_rr[3] - 0.5 * (u_rr[2] * v1_rr))
    beta_ll = 0.5 * rho_ll / p_ll
    beta_rr = 0.5 * rho_rr / p_rr
    rho_avg = avg(rho_ll, rho_rr)
    rho_mean = ln_mean(rho_ll, rho_rr)
    beta_mean = ln_mean(beta_ll, beta_rr)
    beta_avg = avg(beta_ll, beta_rr)
    v1_avg = avg(v1_ll, v1_rr)
    p_mean = 0.5 * rho_avg / beta_avg
    velocity_square_avg = avg(v1_ll^2, v1_rr^2)
    energy_coef = 0.5 / ((equations.gamma - 1) * beta_mean) - 0.5 * velocity_square_avg
    f1 = rho_mean * v1_avg
    f2 = f1 * v1_avg + p_mean
    f3 = f1 * energy_coef + f2 * v1_avg
    return SVector(f1, f2, f3)
end
"""


def test_mismatch_example_a_00064_is_tagged():
    r = C.check_key({"case.jl": TOY_A_00064, "helpers.jl": HELPERS_JL}, "case.jl", "burgers", name="flux_case")
    assert r["verdict"] == V and "lit:text" in r["tags"]
    assert lit(r, "inv(6)")["value"] == "1/6"


def test_mismatch_example_b_00280_is_type_specialised():
    r = C.check_key({"case.jl": TOY_B_00280, "helpers.jl": HELPERS_JL}, "case.jl", "euler1d", name="flux_case")
    assert is_r2(r), (r["verdict"], r["reason"])
    assert "avg(Float64, Float64) at case.jl:7" in r["reason"] and "avg(Real, Real) at case.jl:8" in r["reason"]
