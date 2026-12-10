"""Adversarial review of the stage 4 flux reader (benchmark/ec_s4/reader/), on toys we wrote ourselves.

Every source here is our own: published entropy-conservative formulas (Ranocha's flux for Euler, the Burgers EC
flux) and deliberately broken or oddly written variants. No harvested source is read. Each case states which
verdicts are acceptable: a flux that is not EC (or not consistent) must never come out VERIFIED; a correct flux in
an unusual but legal form must never come out REFUTED. Where the reader cannot tell, UNKNOWN is the right answer.
No float is compared exactly.
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
READER = ROOT / "benchmark" / "ec_s4" / "reader"
sys.path.insert(0, str(READER))

import ec_check as C  # noqa: E402
import ec_jl as J  # noqa: E402

# changed 2026-12-10 by ADDENDUM_READER_3 (A3' M5, the reader refrozen): a helper body is read and must be the log
# mean at x = y too; the exact formula alone is 0/0 there and is refused, so the shared helpers get the x == y branch
HELPERS = """
@inline function ln_mean(x, y)
    return x == y ? x : (x - y) / log(x / y)
end
@inline function inv_ln_mean(x, y)
    return x == y ? 1 / x : log(x / y) / (x - y)
end
"""

E1_HEAD = """
struct CompressibleEulerEquations1D{RealT <: Real}
    gamma::RealT
    inv_gamma_minus_one::RealT
    function CompressibleEulerEquations1D(gamma)
        return new{typeof(gamma)}(gamma, inv(gamma - 1))
    end
end
@inline function cons2prim(u, equations::CompressibleEulerEquations1D)
    rho, rho_v1, rho_e = u
    v1 = rho_v1 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)
    return SVector(rho, v1, p)
end
"""

RANOCHA_1D = """
@inline function flux(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D)
    rho_ll, v1_ll, p_ll = cons2prim(u_ll, equations)
    rho_rr, v1_rr, p_rr = cons2prim(u_rr, equations)
    rho_mean = ln_mean(rho_ll, rho_rr)
    inv_rho_p_mean = p_ll * p_rr * inv_ln_mean(rho_ll * p_rr, rho_rr * p_ll)
    v1_avg = 0.5 * (v1_ll + v1_rr)
    p_avg = 0.5 * (p_ll + p_rr)
    velocity_square_avg = 0.5 * (v1_ll * v1_rr)
    f1 = rho_mean * v1_avg
    f2 = f1 * v1_avg + p_avg
    f3 = f1 * (velocity_square_avg + inv_rho_p_mean * equations.inv_gamma_minus_one) + 0.5 * (p_ll * v1_rr + p_rr * v1_ll)
    return SVector(f1, f2, f3)
end
"""

E2_HEAD = """
struct CompressibleEulerEquations2D{RealT <: Real}
    gamma::RealT
    inv_gamma_minus_one::RealT
    function CompressibleEulerEquations2D(gamma)
        return new{typeof(gamma)}(gamma, inv(gamma - 1))
    end
end
@inline function cons2prim(u, equations::CompressibleEulerEquations2D)
    rho, rho_v1, rho_v2, rho_e = u
    v1 = rho_v1 / rho
    v2 = rho_v2 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * (rho_v1 * v1 + rho_v2 * v2))
    return SVector(rho, v1, v2, p)
end
"""

RANOCHA_2D_N = """
@inline function flux(u_ll, u_rr, normal_direction::AbstractVector, equations::CompressibleEulerEquations2D)
    rho_ll, v1_ll, v2_ll, p_ll = cons2prim(u_ll, equations)
    rho_rr, v1_rr, v2_rr, p_rr = cons2prim(u_rr, equations)
    v_dot_n_ll = v1_ll * normal_direction[1] + v2_ll * normal_direction[2]
    v_dot_n_rr = v1_rr * normal_direction[1] + v2_rr * normal_direction[2]
    rho_mean = ln_mean(rho_ll, rho_rr)
    inv_rho_p_mean = p_ll * p_rr * inv_ln_mean(rho_ll * p_rr, rho_rr * p_ll)
    v1_avg = 0.5 * (v1_ll + v1_rr)
    v2_avg = 0.5 * (v2_ll + v2_rr)
    p_avg = 0.5 * (p_ll + p_rr)
    velocity_square_avg = 0.5 * (v1_ll * v1_rr + v2_ll * v2_rr)
    f1 = rho_mean * 0.5 * (v_dot_n_ll + v_dot_n_rr)
    f2 = f1 * v1_avg + p_avg * normal_direction[1]
    f3 = f1 * v2_avg + p_avg * normal_direction[2]
    f4 = f1 * (velocity_square_avg + inv_rho_p_mean * equations.inv_gamma_minus_one) + 0.5 * (p_ll * v_dot_n_rr + p_rr * v_dot_n_ll)
    return SVector(f1, f2, f3, f4)
end
"""

RANOCHA_2D_O = """
@inline function flux(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations2D)
    rho_ll, v1_ll, v2_ll, p_ll = cons2prim(u_ll, equations)
    rho_rr, v1_rr, v2_rr, p_rr = cons2prim(u_rr, equations)
    rho_mean = ln_mean(rho_ll, rho_rr)
    inv_rho_p_mean = p_ll * p_rr * inv_ln_mean(rho_ll * p_rr, rho_rr * p_ll)
    v1_avg = 0.5 * (v1_ll + v1_rr)
    v2_avg = 0.5 * (v2_ll + v2_rr)
    p_avg = 0.5 * (p_ll + p_rr)
    velocity_square_avg = 0.5 * (v1_ll * v1_rr + v2_ll * v2_rr)
    if orientation == 1
        f1 = rho_mean * v1_avg
        f2 = f1 * v1_avg + p_avg
        f3 = f1 * v2_avg
        f4 = f1 * (velocity_square_avg + inv_rho_p_mean * equations.inv_gamma_minus_one) + 0.5 * (p_ll * v1_rr + p_rr * v1_ll)
    else
        f1 = rho_mean * v2_avg
        f2 = f1 * v1_avg
        f3 = f1 * v2_avg + p_avg
        f4 = f1 * (velocity_square_avg + inv_rho_p_mean * equations.inv_gamma_minus_one) + 0.5 * (p_ll * v2_rr + p_rr * v2_ll)
    end
    return SVector(f1, f2, f3, f4)
end
"""

E1_FIXED = """
struct CompressibleEulerEquations1D end
@inline function cons2prim(u, equations::CompressibleEulerEquations1D)
    rho, rho_v1, rho_e = u
    v1 = rho_v1 / rho
    p = 0.4 * (rho_e - 0.5 * rho_v1 * v1)
    return SVector(rho, v1, p)
end
"""

BURGERS_HEAD = """
struct InviscidBurgersEquation1D end
"""
BURGERS = """
@inline function flux(u_ll, u_rr, orientation::Integer, equations::InviscidBurgersEquation1D)
    u_L = u_ll[1]
    u_R = u_rr[1]
    return SVector((u_L^2 + u_L * u_R + u_R^2) / 6)
end
"""
RANOCHA_ODD = """
@inline function flux(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D)
    (rho_ll, v1_ll, p_ll) = cons2prim(u_ll, equations)
    rho_rr, v1_rr, p_rr = prims_again(u_rr, equations)
    rho_mean = let a = rho_ll
        ln_mean(a, rho_rr)
    end
    inv_rho_p_mean = (p_ll * p_rr) * inv_ln_mean(p_rr * rho_ll, rho_rr * p_ll)
    v1_avg = (v1_ll + v1_rr) / 2
    p_avg = muladd(p_ll, 0.5, p_rr * inv(2))
    velocity_square_avg = v1_rr * v1_ll * 2^-1
    f1 = v1_avg * rho_mean
    f2 = muladd(f1, v1_avg, p_avg)
    gm1 = equations.gamma - 1
    f3 = f1 * (velocity_square_avg + inv_rho_p_mean * gm1^-1) + (p_ll * v1_rr + p_rr * v1_ll) * 0.5
    return SVector{3}(f1, f2, f3)
end
@inline prims_again(u, equations::CompressibleEulerEquations1D) = inner_prims(u, equations)
@inline function inner_prims(u, equations::CompressibleEulerEquations1D)
    rho = u[1]
    v1 = u[2] * inv(rho)
    p = (equations.gamma - 1) * (u[3] - (u[2]^2) / (2 * rho))
    return (rho, v1, p)
end
"""

B_EXPR = "(u_L^2 + u_L * u_R + u_R^2) / 6"
B_RET = "return SVector((u_L^2 + u_L * u_R + u_R^2) / 6)"


def sub(text, old, new):
    assert old in text, old
    return text.replace(old, new, 1)


def e1(flux_text=RANOCHA_1D, head=E1_HEAD, helpers=HELPERS):
    return head + helpers + flux_text


def e2(flux_text, head=E2_HEAD):
    return head + HELPERS + flux_text


def b(flux_text=BURGERS, head=BURGERS_HEAD):
    return head + flux_text


def check(src, system, reading="PRIMARY", direction=None, files=None):
    files = dict(files or {})
    files["t.jl"] = src
    return C.check_key(files, "t.jl", system, name="flux", reading=reading, direction=direction)


V, U, R = "VERIFIED", "UNKNOWN", "REFUTED"
NOT_V = {R, U}
NOT_R = {V, U}

# (id, system, source, acceptable verdicts, reason prefix required when UNKNOWN or None)
CASES = [
    # controls: the published fluxes, written plainly
    ("ctl_ranocha_1d", "euler1d", e1(), {V}, None),
    ("ctl_ranocha_2d_normal", "euler2d", e2(RANOCHA_2D_N), {V}, None),
    ("ctl_ranocha_2d_orientation", "euler2d", e2(RANOCHA_2D_O), {V}, None),
    ("ctl_burgers", "burgers", b(), {V}, None),

    # ---- false VERIFIED hunt: none of these is EC (or consistent)
    ("v_sign_error_f2", "euler1d", e1(sub(RANOCHA_1D, "f1 * v1_avg + p_avg", "f1 * v1_avg - p_avg")), {R}, None),
    # symmetric and consistent, but not EC: the extra term vanishes at u_ll = u_rr
    ("v_wrong_average_consistent", "euler1d", e1(sub(RANOCHA_1D, "v1_avg = 0.5 * (v1_ll + v1_rr)",
     "v1_avg = 0.5 * (v1_ll + v1_rr) + (v1_ll - v1_rr) * (rho_ll - rho_rr) / (rho_ll + rho_rr)")), {R}, None),
    # a term that vanishes only at gamma = 7/5 (in the Tadmor residual only, then in the consistency residual)
    ("v_gamma_7_5_tadmor", "euler1d", e1(sub(RANOCHA_1D, "return SVector(f1, f2, f3)",
     "f3 = f3 + (equations.gamma - 1.4) * (v1_ll - v1_rr)^2 * rho_ll\n    return SVector(f1, f2, f3)")), {R}, None),
    ("v_gamma_7_5_consistency", "euler1d", e1(sub(RANOCHA_1D, "return SVector(f1, f2, f3)",
     "f1 = f1 + (equations.gamma - 7 / 5) * rho_ll * rho_rr\n    return SVector(f1, f2, f3)")), {R}, None),
    ("v_gamma_hardcoded_1_4", "euler1d", e1(sub(RANOCHA_1D, "inv_rho_p_mean * equations.inv_gamma_minus_one",
     "inv_rho_p_mean * 2.5")), {R}, None),
    ("v_normal_n1_in_n2_slot", "euler2d", e2(sub(RANOCHA_2D_N, "f3 = f1 * v2_avg + p_avg * normal_direction[2]",
     "f3 = f1 * v2_avg + p_avg * normal_direction[1]")), {R}, None),
    ("v_orientation_2_wrong_component", "euler2d", e2(sub(RANOCHA_2D_O, "f3 = f1 * v2_avg + p_avg",
     "f3 = f1 * v1_avg + p_avg")), {R}, None),
    ("v_orientation_2_takes_branch_1", "euler2d", e2(sub(RANOCHA_2D_O, "if orientation == 1",
     "if orientation >= 1")), {R}, None),
    ("v_helper_arguments_swapped", "euler1d", e1(sub(RANOCHA_1D, "inv_ln_mean(rho_ll * p_rr, rho_rr * p_ll)",
     "inv_ln_mean(rho_ll * p_ll, rho_rr * p_rr)")), {R}, None),
    ("v_inv_ln_mean_for_ln_mean", "euler1d", e1(sub(RANOCHA_1D, "rho_mean = ln_mean(rho_ll, rho_rr)",
     "rho_mean = inv_ln_mean(rho_ll, rho_rr) * rho_ll * rho_rr")), {R}, None),
    ("v_ln_mean_one_side", "euler1d", e1(sub(RANOCHA_1D, "rho_mean = ln_mean(rho_ll, rho_rr)",
     "rho_mean = ln_mean(rho_ll, rho_ll)")), {R}, None),
    # a velocity-dependent denominator that is only sometimes positive (it cancels, but it may vanish)
    ("v_velocity_denominator", "euler1d", e1(sub(RANOCHA_1D, "v1_avg = 0.5 * (v1_ll + v1_rr)",
     "v1_avg = 0.5 * (v1_ll + v1_rr) * (1 + v1_ll * v1_rr) / (1 + v1_ll * v1_rr)")), {U}, "denominator sign"),
    ("v_velocity_denominator_square", "euler1d", e1(sub(RANOCHA_1D, "v1_avg = 0.5 * (v1_ll + v1_rr)",
     "v1_avg = 0.5 * (v1_ll + v1_rr) * (1 + v1_ll^2) / (1 + v1_ll^2)")), {U}, "denominator sign"),
    # sqrt(w^2) = |w|, not w
    ("v_sqrt_of_velocity_square", "euler1d", e1(sub(RANOCHA_1D, "v1_avg = 0.5 * (v1_ll + v1_rr)",
     "v1_avg = 0.5 * (sqrt(v1_ll^2) + sqrt(v1_rr^2))")), {U}, "sqrt of non-monomial"),
    ("v_sqrt_of_momentum_square", "euler1d", e1(sub(RANOCHA_1D, "v1_avg = 0.5 * (v1_ll + v1_rr)",
     "v1_avg = 0.5 * (sqrt((rho_ll * v1_ll)^2) / rho_ll + sqrt((rho_rr * v1_rr)^2) / rho_rr)")), {U},
     "sqrt of non-monomial"),
    ("v_ln_mean_of_velocity_product", "euler1d", e1(sub(RANOCHA_1D, "rho_mean = ln_mean(rho_ll, rho_rr)",
     "rho_mean = ln_mean(rho_ll * v1_ll^2, rho_rr * v1_rr^2) / ln_mean(v1_ll^2, v1_rr^2)")), {U},
     "ln of non-monomial"),
    ("v_log_of_velocity_product", "euler1d", e1(sub(RANOCHA_1D, "return SVector(f1, f2, f3)",
     "f1 = f1 + log(rho_ll * v1_ll^2) - log(rho_ll) - log(v1_ll^2)\n    return SVector(f1, f2, f3)")), {U},
     "ln of non-monomial"),
    # the field is named inv_gamma_minus_one but the constructor stores 1 / (gamma + 1)
    ("v_field_name_lies", "euler1d", e1(head=sub(E1_HEAD, "inv(gamma - 1)", "inv(gamma + 1)")), {R}, None),

    # ---- constructors (rule F4, fixed in review). With an inner constructor Julia has no default constructor, so
    # the outer T(gamma) = T(gamma, inv(gamma - 1)) goes through the inner one, which stores 2c: not EC
    ("v_inner_ctor_transforms", "euler1d", e1(head=sub(E1_HEAD, """    function CompressibleEulerEquations1D(gamma)
        return new{typeof(gamma)}(gamma, inv(gamma - 1))
    end
end""", """    function CompressibleEulerEquations1D(gamma, c)
        return new{typeof(gamma)}(gamma, 2 * c)
    end
end
CompressibleEulerEquations1D(gamma) = CompressibleEulerEquations1D(gamma, inv(gamma - 1))""")), NOT_V, None),
    # the same shape, EC in Julia (the inner constructor inverts): must not be REFUTED
    ("r_inner_ctor_transforms", "euler1d", e1(head=sub(E1_HEAD, """    function CompressibleEulerEquations1D(gamma)
        return new{typeof(gamma)}(gamma, inv(gamma - 1))
    end
end""", """    function CompressibleEulerEquations1D(gamma, c)
        return new{typeof(gamma)}(gamma, inv(c))
    end
end
CompressibleEulerEquations1D(gamma) = CompressibleEulerEquations1D(gamma, gamma - 1)""")), {V}, None),
    # no inner constructor: the outer one-argument method uses the default constructor
    ("r_outer_ctor_default", "euler1d", e1(head=sub(E1_HEAD, """    function CompressibleEulerEquations1D(gamma)
        return new{typeof(gamma)}(gamma, inv(gamma - 1))
    end
end""", """end
CompressibleEulerEquations1D(gamma) = CompressibleEulerEquations1D(gamma, inv(gamma - 1))""")), {V}, None),
    # a `const` field line (Julia 1.8) was skipped, shifting the field order; `new` may leave fields undefined
    ("v_const_field_shift", "euler1d", e1(head=sub(sub(E1_HEAD,
     "struct CompressibleEulerEquations1D{RealT <: Real}\n    gamma::RealT",
     "mutable struct CompressibleEulerEquations1D{RealT <: Real}\n    const gm1::RealT\n    gamma::RealT"),
     "new{typeof(gamma)}(gamma, inv(gamma - 1))", "new{typeof(gamma)}(gamma, gamma)")), {U}, "external call"),
    # no `gamma` field: nothing shows the constructor's argument is gamma
    ("v_no_parameter_field", "euler1d", e1(head=E1_HEAD.replace("gamma::RealT", "kappa::RealT").replace(
     "equations.gamma", "equations.kappa")), {U}, "external call"),
    # equations.gamma on a struct without that field is a Julia error, not the parameter
    ("v_parameter_field_missing", "euler1d", e1(head=sub(E1_HEAD, "    gamma::RealT\n", "    kappa::RealT\n")),
     {U}, "external call"),

    # ---- parser: Julia precedence the reader must follow (fixed in review)
    # 0.5u^2 is 0.5 * (u^2) in Julia; it was read as (0.5u)^2
    ("v_literal_coefficient_power", "burgers", b(sub(BURGERS, B_EXPR, "(4 * 0.5u_L^2 + u_L * u_R + u_R^2) / 6")),
     NOT_V, None),
    ("r_literal_coefficient_power", "burgers", b(sub(BURGERS, B_EXPR, "(2u_L^2 + 2u_L * u_R + 2u_R^2) / 12")),
     NOT_R, None),
    ("r_literal_coefficient_paren_power", "burgers", b(sub(BURGERS, B_EXPR,
     "(2(u_L)^2 + 2u_L * u_R + 2(u_R)^2) / 2(6)")), {V}, None),
    # √1x is (√1) * x in Julia; it was read as √(1x): refused now
    ("v_sqrt_literal_coefficient", "euler1d", e1(sub(RANOCHA_1D, "rho_mean = ln_mean(rho_ll, rho_rr)",
     "rho_mean = ln_mean(√1rho_ll * sqrt(rho_ll), √1rho_rr * sqrt(rho_rr))")), {U}, "unparsed"),
    # a backslash at a line end is the left-division operator, not a line continuation
    ("v_backslash_line_end", "burgers", b(sub(BURGERS, B_RET,
     "f = (u_L^2 + u_L * u_R \\\n        + u_R^2) / 6\n    return SVector(f)")), {U}, "unparsed"),
    # inside [ ], `a -b` and a newline separate elements
    ("v_bracket_space_minus", "burgers", b(sub(BURGERS, B_RET,
     "return [(u_L^2 + u_L * u_R + u_R^2) / 6 + u_L -u_L]")), {U}, "unparsed"),
    ("v_bracket_newline", "burgers", b(sub(BURGERS, B_RET,
     "return [(u_L^2 + u_L * u_R + u_R^2) / 6 + u_L\n            - u_L]")), {U}, "unparsed"),
    ("r_bracket_continued_line", "burgers", b(sub(BURGERS, B_RET,
     "return [(u_L^2 + u_L * u_R +\n             u_R^2) / 6]")), {V}, None),

    # ---- a same-source method of a builtin's name answers the call (rule D6, fixed in review)
    ("v_shadowed_inv", "burgers", b(sub(BURGERS, B_EXPR, "(u_L^2 + u_L * u_R + u_R^2) * inv(6)")
                                    + "\ninv(x::Real) = 1 / (x + 1)\n"), NOT_V, None),
    ("v_shadowed_sqrt", "burgers", b(sub(BURGERS, B_EXPR, "(u_L^2 + u_L * u_R + u_R^2) / sqrt(36)")
                                     + "\nsqrt(x) = x / 2\n"), NOT_V, None),
    # was {V} (D6: no same-source sqrt matches an Int). Changed with R0.6 (follow-up): any method of an interpreted
    # name in a read file refuses. In Julia this unqualified definition either extends Base.sqrt (after an import)
    # or makes a new `sqrt` that shadows it, and then sqrt(36) is a MethodError: VERIFIED was not safe either way
    ("r_builtin_other_type_method", "burgers", b(sub(BURGERS, B_EXPR, "(u_L^2 + u_L * u_R + u_R^2) / sqrt(36)")
     + "\nsqrt(x::InviscidBurgersEquation1D) = 0.0\n"), {U}, "operator overload: sqrt"),
    ("v_shadowed_ifelse", "burgers", b(sub(BURGERS, B_EXPR, "ifelse(true, (u_L^2 + u_L * u_R + u_R^2) / 6, 0.0)")
                                       + "\nifelse(c, a, b) = b\n"), {U}, "operator overload: ifelse"),

    # ---- Int semantics (L5, L6, fixed in review)
    # 1 + 1 is an Int in Julia and dispatches to the Integer method (3: wrong flux); it was read as a Float64
    ("v_int_dispatch", "burgers", b(sub(BURGERS, B_EXPR, "(u_L^2 + u_L * u_R + u_R^2) / scale(1 + 1)")
                                    + "\nscale(k::Integer) = 3\nscale(k::Real) = 6\n"), NOT_V, None),
    ("r_int_dispatch", "burgers", b(sub(BURGERS, B_EXPR, "(u_L^2 + u_L * u_R + u_R^2) / scale(2 * 1)")
                                    + "\nscale(k::Integer) = 6\nscale(k::Real) = 3\n"), {U}, "type-specialised dispatch"),
    # changed 2026-12-10 by ADDENDUM_READER_2 R2: scale has two 1-arg methods differing on a numeric type (Integer vs Real)
    # 2^64 is 0 in Int64 arithmetic: this flux is EC in Julia; it was REFUTED
    ("r_int64_overflow", "burgers", b(sub(BURGERS, B_EXPR, "(u_L^2 + u_L * u_R + u_R^2) / (6 + 2^64)")), {U},
     "unparsed: Int64 overflow"),
    # 0x06 + 0xff + 0x01 wraps to 0x06 (UInt8): EC in Julia; it was REFUTED
    ("r_unsigned_literal", "burgers", b(sub(BURGERS, B_EXPR, "(u_L^2 + u_L * u_R + u_R^2) / (0x06 + 0xff + 0x01)")),
     {U}, "literal"),

    # ---- a parameter fixed by the source (N1, N5; rule W7, fixed in review): gamma = 1.4 throughout, no gamma field.
    # EC for gamma = 7/5; the witness at gamma = 5/3 tested another statement and gave REFUTED
    ("r_gamma_fixed_by_source", "euler1d", e1(head=E1_FIXED, flux_text=sub(RANOCHA_1D,
     "equations.inv_gamma_minus_one", "2.5")), {U}, "non-identity, no witness"),

    # ---- builtins on the wrong kind of value (fixed in review: one(::SVector) is an error in Julia, was 1)
    ("v_one_of_vector", "burgers", b(sub(BURGERS, B_RET, "return one(u_ll) * SVector(" + B_EXPR + ")")), {U},
     "unparsed"),
    ("r_zero_of_vector", "burgers", b(sub(BURGERS, B_RET, "return zero(u_ll) + SVector(" + B_EXPR + ")")), {V},
     None),
    # a bare `let x` declares a new unassigned local in Julia; it was read as the outer x
    ("v_let_bare_binding", "burgers", b(sub(BURGERS, B_RET, "f = let u_L\n        " + B_EXPR
                                             + "\n    end\n    return SVector(f)")), {U}, "unparsed"),
    # `let a = 1, b = 2` is two bindings (it was mis-parsed as a tuple assignment)
    ("r_let_two_bindings", "burgers", b(sub(BURGERS, B_RET, "a = 0.0\n    f = let a = u_L, b = u_R\n"
                                             "        (a^2 + a * b + b^2) / 6\n    end\n    return SVector(f)")),
     {V}, None),
    # a later binding naming an earlier one: new or outer `a`? Not confirmed without Julia: refused
    ("v_let_binding_uses_earlier", "burgers", b(sub(BURGERS, B_RET, "a = 0.0\n    f = let a = u_L, b = a + u_R - u_L\n"
                                                    "        (a^2 + a * b + b^2) / 6\n    end\n    return SVector(f)")),
     {U}, "unparsed: let binding"),

    # ---- calling a local value is a Julia error (C13, fixed in review: it called the builtin / function)
    ("v_call_local_named_like_builtin", "burgers", b(sub(BURGERS, B_RET,
     "sqrt = 6.0\n    return SVector((u_L^2 + u_L * u_R + u_R^2) / sqrt(36))")), {U}, "unparsed: call of the local"),
    ("v_call_local_named_like_function", "burgers", b(sub(BURGERS, B_RET,
     "half = 6.0\n    return SVector((u_L^2 + u_L * u_R + u_R^2) / half(2))") + "\nhalf(x) = 3x\n"), {U},
     "unparsed: call of the local"),

    # ---- dispatch with `where` bounds (D2, fixed in review): Julia picks the more specific T <: Integer method (3)
    ("v_where_bound_dispatch", "burgers", b(sub(BURGERS, B_EXPR, "(u_L^2 + u_L * u_R + u_R^2) / scale(1 + 1)")
     + "\nscale(k::T) where {T <: Integer} = 3\nscale(k::Real) = 6\n"), NOT_V, None),
    ("v_where_bound_dispatch_float", "burgers", b(sub(BURGERS, B_EXPR, "(u_L^2 + u_L * u_R + u_R^2) / scale(2.0)")
     + "\nscale(k::T) where T <: AbstractFloat = 3\nscale(k::Real) = 6\n"), {U}, "type-specialised dispatch"),
    # changed 2026-12-10 by ADDENDUM_READER_2 R2: two 1-arg scale methods, T judged by its bound AbstractFloat vs Real
    ("r_where_bound_excludes", "burgers", b(sub(BURGERS, B_EXPR, "(u_L^2 + u_L * u_R + u_R^2) / scale(2.0)")
     + "\nscale(k::T) where {T <: Integer} = 3\nscale(k::Real) = 6\n"), {U}, "type-specialised dispatch"),
    # changed 2026-12-10 by ADDENDUM_READER_2 R2: two 1-arg scale methods, T judged by its bound Integer vs Real
    ("r_where_bound_orientation", "burgers", b(sub(BURGERS, "orientation::Integer", "orientation::T")
                                               .replace("equations::InviscidBurgersEquation1D)",
                                                        "equations::InviscidBurgersEquation1D) where {T <: Integer}")),
     {V}, None),

    # ---- exact identities the formal check does not see: no witness may be certified
    ("r_ln4_minus_2ln2", "burgers", b(sub(BURGERS, B_EXPR,
     "(u_L^2 + u_L * u_R + u_R^2) / 6 * (log(4) - 2 * log(2) + 1)")), {U}, "float constant: log of a constant"),
    # changed 2026-12-10 by ADDENDUM_READER_2 R1: log(4) of a literal is a rounded Float64 in Julia (table row 6, c != 1: refuse)
    ("r_sqrt8_minus_2sqrt2", "burgers", b(sub(BURGERS, B_EXPR,
     "(u_L^2 + u_L * u_R + u_R^2) / 6 * (sqrt(8) - 2 * sqrt(2) + 1)")), {U}, "float constant: sqrt of a constant"),
    # changed 2026-12-10 by ADDENDUM_READER_2 R1: sqrt(8) is irrational, a rounded Float64 in Julia (table row 5: refuse)
    ("r_log_identities", "euler1d", e1(sub(RANOCHA_1D, "return SVector(f1, f2, f3)",
     "f1 = f1 + (log(equations.gamma * rho_ll^2) - log(equations.gamma) - 2 * log(rho_ll)) * rho_rr\n"
     "    return SVector(f1, f2, f3)")), {V}, None),
    # a normal that must be unit: wrong for the symbolic, non-unit normal of M2
    ("v_unit_normal_assumed", "euler2d", e2(sub(RANOCHA_2D_N, "f2 = f1 * v1_avg + p_avg * normal_direction[1]",
     "f2 = f1 * v1_avg + p_avg * normal_direction[1] * (normal_direction[1]^2 + normal_direction[2]^2)")), {R},
     None),

    # ---- false REFUTED hunt: correct fluxes in unusual but legal forms
    ("r_odd_but_legal_forms", "euler1d", e1(RANOCHA_ODD), {V}, None),
    ("r_odd_forms_one_sign_flipped", "euler1d", e1(sub(RANOCHA_ODD, "f2 = muladd(f1, v1_avg, p_avg)",
     "f2 = muladd(f1, v1_avg, -p_avg)")), {R}, None),
    ("r_fma_muladd_negative_power", "burgers", b(sub(BURGERS, B_EXPR,
     "fma(u_L, u_L, muladd(u_L, u_R, u_R * u_R)) * 6^-1")), {V}, None),
    ("r_association_inv", "burgers", b(sub(BURGERS, B_EXPR,
     "u_R^2 / 6 + (u_L * (u_R / 3)) / 2 + inv(6) * u_L^2")), {V}, None),
    ("r_scalar_result", "burgers", b(sub(BURGERS, B_RET, "return (u_L^2 + u_L * u_R + u_R^2) / 6")), {V}, None),
]


@pytest.mark.parametrize("cid,system,src,ok,reason", CASES, ids=[c[0] for c in CASES])
def test_adversarial_case(cid, system, src, ok, reason):
    r = check(src, system)
    assert r["verdict"] in ok, (r["verdict"], r["reason"])
    if r["verdict"] in (V, R):
        assert r["recheck"]["ok"], r["recheck"]
    if r["verdict"] == U and reason is not None:
        assert r["reason"].startswith(reason), r["reason"]


def test_parser_literal_coefficient_precedence():
    body = J.Parser(J.tokenize("2x^3 - 2(x - 1)^2 + 1/2x\n"), 0, 10 ** 6).assignment()
    # ((2 * (x^3)) - (2 * ((x - 1)^2))) + (1 / (2 * x))
    lhs, rhs = body.args[1], body.args[2]
    assert lhs.args[0] == "-" and lhs.args[1].args[0] == "*" and lhs.args[1].args[2].args[0] == "^"
    assert lhs.args[2].args[0] == "*" and lhs.args[2].args[2].args[0] == "^"
    assert rhs.args[0] == "/" and rhs.args[2].args[0] == "*"


CRASHERS = {
    "sqrt_of_vector": sub(BURGERS, B_EXPR, "sqrt(u_ll)"),
    "log_of_vector": sub(BURGERS, B_EXPR, "log(u_ll)"),
    "ln_mean_of_vectors": sub(BURGERS, B_EXPR, "ln_mean(u_ll, u_rr)"),
    "inv_of_vector": sub(BURGERS, B_EXPR, "inv(u_ll)"),
    "muladd_of_vector": sub(BURGERS, B_EXPR, "muladd(u_ll, u_L, u_rr)"),
    "update_of_undefined": sub(BURGERS, B_RET, "zz += 1\n    " + B_RET),
}


@pytest.mark.parametrize("cid", sorted(CRASHERS))
def test_odd_values_give_unknown_not_a_crash(cid):
    # these raised AttributeError / KeyError out of check_key before the review
    r = check(b(CRASHERS[cid]), "burgers")
    assert r["verdict"] == U and r["reason"].startswith(("unparsed", "external call"))


@pytest.mark.parametrize("expr", ["sum(u_ll[i]^2 for i in 1:1) / 6", "(sum(x for x in u_ll))"])
def test_generator_is_a_loop(expr):
    # R0.4 names generators; they were a parse error ('unparsed', R0.2)
    r = check(b(sub(BURGERS, B_EXPR, expr)), "burgers")
    assert r["verdict"] == U and r["reason"] == "loop: comprehension"


def test_short_circuit_branch_in_a_callee_is_an_unregistered_helper():
    src = b(sub(BURGERS, B_EXPR, "safe_div(u_L^2 + u_L * u_R + u_R^2, 6.0)")) + \
        "\nfunction safe_div(a, b)\n    b < 1.0e-12 && return a\n    return a / b\nend\n"
    r = check(src, "burgers")
    assert r["verdict"] == U and r["reason"] == "unregistered helper: safe_div"


def test_parenthesised_destructuring_is_read():
    src = e1(sub(sub(RANOCHA_1D, "rho_ll, v1_ll, p_ll = cons2prim", "(rho_ll, v1_ll, p_ll) = cons2prim"),
                 "rho_rr, v1_rr, p_rr = cons2prim", "(rho_rr, v1_rr, p_rr) = cons2prim"))
    r = check(src, "euler1d")
    assert r["verdict"] == V and r["recheck"]["ok"]


SCALE_FLUX = b(sub(BURGERS, B_EXPR, "(u_L^2 + u_L * u_R + u_R^2) / scale(2.0)")) + "\nscale(k::Real) = 6\n"


@pytest.mark.parametrize("other", [
    # a more specific method after a stray top-level `end`, where the index stops reading (Julia calls it: 3, not EC)
    "end\nscale(k::Float64) = 3.0\n",
    # a file that does not index (a block that is never closed)
    "scale(k::Float64) = 3.0\nfunction g(x)\n",
    # a file that does not tokenize (an unterminated string)
    "scale(k::Float64) = 3.0\nx = \"oops\n",
    # a definition inside a top-level `if` block, which the index does not read
    "if true\n    scale(k::Float64) = 3.0\nend\n",
    "if true\n    function scale(k::Float64)\n        return 3.0\n    end\nend\n",
])
def test_d7_definitions_the_index_did_not_read_are_refused(other):
    r = check(SCALE_FLUX, "burgers", files={"o.jl": other})
    assert r["verdict"] == U and r["reason"].startswith("external call: scale (a definition the reader did not index")


def test_d7_unrelated_unindexed_definitions_do_not_matter():
    r = check(SCALE_FLUX, "burgers", files={"o.jl": "if true\n    other(k) = 3.0\nend\nend\n"})
    assert r["verdict"] == V
    # a struct the index did not read: its fields are not read either
    r2 = check(e1(), "euler1d", files={"o.jl": "if true\nstruct CompressibleEulerEquations1D end\nend\n"})
    assert r2["verdict"] == U and "did not index" in r2["reason"]


def test_recheck_independence_at_run_time_and_in_the_text():
    import ast
    import subprocess
    # 1. a fresh interpreter that imports the re-check loads no other ec_* module
    code = ("import sys; sys.path.insert(0, %r); import ec_recheck; "
            "print(sorted(m for m in sys.modules if m.startswith('ec_')))" % str(READER))
    out = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, check=True).stdout
    assert out.strip() == "['ec_recheck']"
    # 2. no dynamic import or code execution that could reach the reader's modules
    text = (READER / "ec_recheck.py").read_text()
    tree = ast.parse(text)
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} | \
        {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    assert not names & {"__import__", "importlib", "exec", "eval", "compile", "sys", "globals", "open", "runpy"}
    # 3. no function body copied from the reader's arithmetic (same AST up to the function name)
    def bodies(path):
        t = ast.parse(path.read_text())
        return {ast.dump(ast.Module(body=f.body, type_ignores=[])): f.name
                for f in ast.walk(t) if isinstance(f, ast.FunctionDef) and len(f.body) > 1}
    rc = bodies(READER / "ec_recheck.py")
    for other in ("ec_poly.py", "ec_interval.py", "ec_reader.py", "ec_check.py"):
        shared = set(rc) & set(bodies(READER / other))
        assert not shared, (other, [rc[s] for s in shared])


def test_computed_integer_division_is_tagged():
    r = check(b(sub(BURGERS, B_EXPR, "(u_L^2 + u_L * u_R + u_R^2) * (1 / (2 * 3))")), "burgers")
    assert r["verdict"] == V and "lit:text" in r["tags"]
    assert any(x["text"] == "1/6" and x["inexact_binary"] for x in r["certificate"]["literals"])
    r2 = check(b(sub(BURGERS, B_EXPR, "(u_L^2 + u_L * u_R + u_R^2) * (3 / (2 * 9))")), "burgers")
    assert r2["verdict"] == V and "lit:text" in r2["tags"]     # 3/18 = 1/6 is not dyadic


def test_tokenizer_bracket_markers_do_not_fail_the_whole_file():
    # a matrix literal elsewhere in the file must not make every key in it 'unparsed'
    src = b() + "\nfunction other()\n    return [1 -1\n            2 3]\nend\n"
    fx = J.index_file("t.jl", src)
    assert {f.name for f in fx.functions} == {"flux", "other"}
    assert check(src, "burgers")["verdict"] == V


# ------------------------------------------------------------------------------------------------ team rulings

CHANDRASHEKAR_P = """
@inline function cons2prim_p(u, equations::CompressibleEulerEquations1D)
    rho, rho_v1, rho_e = u
    p = (equations.gamma - 1) * (rho_e - (rho_v1^2) / (2 * rho))
    return SVector(rho, rho_v1 / rho, p)
end
@inline function flux(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D)
    rho_ll, v1_ll, p_ll = cons2prim_p(u_ll, equations)
    rho_rr, v1_rr, p_rr = cons2prim_p(u_rr, equations)
    beta_ll = rho_ll / (2 * p_ll)
    beta_rr = rho_rr / (2 * p_rr)
    rho_mean = ln_mean(rho_ll, rho_rr)
    beta_mean = ln_mean(beta_ll, beta_rr)
    rho_avg = 0.5 * (rho_ll + rho_rr)
    beta_avg = 0.5 * (beta_ll + beta_rr)
    v1_avg = 0.5 * (v1_ll + v1_rr)
    p_mean = 0.5 * rho_avg / beta_avg
    velocity_square_avg = 0.5 * v1_ll^2 + 0.5 * v1_rr^2
    f1 = rho_mean * v1_avg
    f2 = f1 * v1_avg + p_mean
    f3 = f1 * 0.5 * (1 / (equations.gamma - 1) / beta_mean - velocity_square_avg) + f2 * v1_avg
    return SVector(f1, f2, f3)
end
"""


def test_ruling_d3b_cons2prim_pressure_is_the_atom_p():
    # p = (gamma - 1) * (rho_e - rho_v1^2 / (2 rho)) normalises to the atom p, so dividing by it passes D3(b)
    r = check(e1(CHANDRASHEKAR_P), "euler1d")
    assert r["verdict"] == V and r["recheck"]["ok"]
    # gamma + (-1) has the same normal form G (P1), so it is the positive atom too
    r2 = check(e1(sub(CHANDRASHEKAR_P, "1 / (equations.gamma - 1)", "1 / (equations.gamma + (-1))")), "euler1d")
    assert r2["verdict"] == V


@pytest.mark.parametrize("den", ["(equations.gamma - 2)", "(p_ll - rho_ll)", "(equations.gamma - 1 - p_ll)"])
def test_ruling_d3b_non_positive_denominators_refuse(den):
    src = e1(sub(CHANDRASHEKAR_P, "f2 = f1 * v1_avg + p_mean", f"f2 = f1 * v1_avg + p_mean * {den} / {den}"))
    r = check(src, "euler1d")
    assert r["verdict"] == U and r["reason"].startswith("denominator sign")


def test_ruling_d3_positive_atoms_are_the_declared_ones():
    import ec_poly as P
    assert all(P.is_positive_atom(a) for a in ("rho_L", "p_R", "h_L", "G", "g"))
    assert not any(P.is_positive_atom(a) for a in ("w1_L", "u_L", "n1", "a", "gamma", "lam(rho_L)", "opq#1"))
    G = P.RF.atom("G")
    assert P.nf_positive(G) and P.nf_positive(G + P.RF.const(1))                      # gamma - 1, gamma
    assert not P.nf_positive(G - P.RF.const(1))                                       # gamma - 2


def module_block(extra, body):
    return "module M\n" + extra + "@muladd begin\n" + body + "\nend\nend\n"


@pytest.mark.parametrize("extra,file_level", [("", True), ("export flux\n", False), ("using StaticArrays\n", False),
                                              ("# a comment\n", True)])
def test_ruling_s1_module_counts_only_if_its_body_is_exactly_the_block(extra, file_level):
    src = module_block(extra, b())
    fx = J.index_file("t.jl", src)
    assert (fx.wrapper is not None) == file_level
    r = check(src, "burgers", reading="S")
    if file_level:
        assert r["verdict"] == V and "macro:muladd" in r["tags"]
    else:
        assert r["verdict"] == U and r["reason"] == "arithmetic macro: @muladd (block level)"
    p = check(src, "burgers", reading="PRIMARY")
    assert p["verdict"] == U and p["reason"].startswith("arithmetic macro: @muladd")


def test_ruling_s1_statement_after_the_block_is_not_file_level():
    src = "@muladd begin\n" + b() + "\nend\nconst X = 1\n"
    assert J.index_file("t.jl", src).wrapper is None
    assert check(src, "burgers", reading="S")["reason"] == "arithmetic macro: @muladd (block level)"


def test_ruling_c9_muladd_and_fma_functions_are_tagged():
    r = check(b(sub(BURGERS, B_EXPR, "fma(u_L, u_L, muladd(u_L, u_R, u_R * u_R)) / 6")), "burgers")
    assert r["verdict"] == V and {"fn:muladd", "fn:fma"} <= set(r["tags"])
    r2 = check(b(sub(BURGERS, B_EXPR, "muladd(u_L, u_L, u_L * u_R + u_R^2) / 6")), "burgers")
    assert r2["verdict"] == V and "fn:muladd" in r2["tags"] and "fn:fma" not in r2["tags"]
    # a wrong muladd (a*b + c with the wrong c) is still refuted
    r3 = check(b(sub(BURGERS, B_EXPR, "muladd(u_L, u_L, u_L * u_R) / 6")), "burgers")
    assert r3["verdict"] == R


@pytest.mark.parametrize("macro", ["turbo", "simd"])
def test_ruling_s1_closed_list_file_level(macro):
    # under S only @muladd / @fastmath wrapping the whole file are read; a file-level @turbo still refuses (S-6)
    r = check("@" + macro + " begin\n" + b() + "\nend\n", "burgers", reading="S")
    assert r["verdict"] == U and r["reason"] == "arithmetic macro: @" + macro + " (file level)"


def test_ruling_s1_expression_macro_inside_a_wrapped_file_refuses_under_s():
    src = "@muladd begin\n" + b(sub(BURGERS, B_EXPR, "@fastmath((u_L^2 + u_L * u_R + u_R^2) / 6)")) + "\nend\n"
    r = check(src, "burgers", reading="S")
    assert r["reason"] == "arithmetic macro: @fastmath (expression level)" and "macro:muladd" in r["tags"]


def test_ruling_s1_separate_tags():
    r = check("@fastmath begin\n" + b() + "\nend\n", "burgers", reading="S")
    assert r["verdict"] == V and r["tags"] == ["macro:fastmath"]


def test_ruling_s3_s4_per_file_tags_and_enclosing_record():
    # the flux's file is plain; the callee it reads lives in a @fastmath-wrapped file: under S that file is judged by
    # its own top level (tag fastmath only); under the primary it refuses; the record names the callee's file
    callee = "@fastmath begin\nsixth(x) = x / 6\nend\n"
    flux = b(sub(BURGERS, B_EXPR, "sixth(u_L^2 + u_L * u_R + u_R^2)"))
    s = check(flux, "burgers", reading="S", files={"c.jl": callee})
    assert s["verdict"] == V and s["tags"] == ["macro:fastmath"]
    macros = s["certificate"]["static"]["macros"]
    assert {"name": "fastmath", "scope": "file", "loc": "c.jl:1", "function": "sixth c.jl:2"} in macros
    p = check(flux, "burgers", reading="PRIMARY", files={"c.jl": callee})
    assert p["reason"] == "arithmetic macro: @fastmath (file level)"


@pytest.mark.parametrize("helper_file,primary,s_reading", [
    ("@muladd begin\n" + HELPERS + "\nend\n", "arithmetic macro: @muladd (file level)", (V, "macro:muladd")),
    ("using X\n@muladd begin\n" + HELPERS + "\nend\n", "arithmetic macro: @muladd (block level)",
     (U, "arithmetic macro: @muladd (block level)")),
    (HELPERS.replace("@inline function ln_mean", "@fastmath function ln_mean"),
     "arithmetic macro: @fastmath (function level)", (U, "arithmetic macro: @fastmath (function level)")),
])
def test_ruling_s3_the_helper_file_is_judged(helper_file, primary, s_reading):
    # S3: "the flux's file and any helper's file, for example wherever ln_mean lives" (changed in review: the
    # helpers' definitions were not checked)
    files = {"h.jl": helper_file}
    p = check(e1(helpers=""), "euler1d", files=files)
    assert p["verdict"] == U and p["reason"] == primary
    s = check(e1(helpers=""), "euler1d", reading="S", files=files)
    if s_reading[0] == V:
        assert s["verdict"] == V and s_reading[1] in s["tags"] and s["recheck"]["ok"]
    else:
        assert s["verdict"] == U and s["reason"] == s_reading[1]


# ------------------------------------------------------------------------------------------------ R0.6 / D8

FOO = "\nstruct Foo end\n"
# (definition text added to the key's file, the reason's detail): every definition form of D8. Each toy is VERIFIED
# without the definition (checked in the test); with it, Julia may dispatch the key's operator to the overload
OVERLOAD_FORMS = [
    ("Base.:*(a::Foo, b) = a", "*"),
    ("Base.:+(a::Foo, b::Foo) = a", "+"),
    ("Base.:-(a::Foo) = a", "-"),
    ("Base.:/(a::Foo, b) = a", "/"),
    ("Base.:^(a::Foo, k::Integer) = a", "^"),
    ("Base.://(a::Foo, b) = a", "//"),
    ("Base.:\\(a::Foo, b) = a", "\\"),
    ("Base.inv(a::Foo) = a", "inv"),
    ("Base.sqrt(a::Foo) = a", "sqrt"),
    ("Base.log(a::Foo) = a", "log"),
    ("Base.exp(a::Foo) = a", "exp"),
    ("Base.abs(a::Foo) = a", "abs"),
    ("Base.muladd(a::Foo, b, c) = a", "muladd"),
    ("Base.fma(a::Foo, b, c) = a", "fma"),
    ("Base.zero(::Type{Foo}) = Foo()", "zero"),
    ("Base.one(a::Foo) = a", "one"),
    ("Base.min(a::Foo, b) = a", "min"),
    ("Base.max(a::Foo, b) = a", "max"),
    ("Base.getproperty(a::Foo, s::Symbol) = 1.0", "getproperty"),
    ("Base.:(==)(a::Foo, b::Foo) = true", "=="),
    ("Base.:sqrt(a::Foo) = a", "sqrt"),
    ("import Base: *\n*(a::Foo, b) = a", "*"),
    ("import Base.*\n*(a::Foo, b) = a", "*"),
    ("import Base: inv\ninv(a::Foo) = a", "inv"),
    ("function Base.:*(a::Foo, b)\n    return a\nend", "*"),
    ("function Base.:*(a::T, b) where {T <: Foo}\n    return a\nend", "*"),
    ("function *(a::Foo, b)\n    return a\nend", "*"),
    ("function (*)(a::Foo, b)\n    return a\nend", "*"),
    ("function sqrt end", "sqrt"),
    ("Base.:*(a::T, b) where T <: Foo = a", "*"),
    ("Base.:*(a::Foo, b)::Foo = a", "*"),
    ("@inline Base.:*(a::Foo, b) = a", "*"),
    ("@doc \"times\" Base.:*(a::Foo, b) = a", "*"),
    ("(*)(a::Foo, b) = a", "*"),
    ("(Base.:*)(a::Foo, b) = a", "*"),
    ("(::typeof(*))(a::Foo, b) = a", "*"),
    ("if true\n    Base.:*(a::Foo, b) = a\nend", "*"),
    ("x0 = 1; Base.:*(a::Foo, b) = a", "*"),
    ("import Base: * as times\ntimes(a::Foo, b) = a", "* (alias times)"),
    ("const times = Base.:*\ntimes(a::Foo, b) = a", "* (alias times)"),
    ("for op in (:+, :*)\n    @eval Base.$op(a::Foo, b) = a\nend", "$ (interpolated)"),
]


@pytest.mark.parametrize("defn,name", OVERLOAD_FORMS, ids=[f[0].split("\n")[-1][:40] for f in OVERLOAD_FORMS])
def test_r0_6_operator_overload_in_the_key_file_refuses(defn, name):
    assert check(b(head=BURGERS_HEAD + FOO), "burgers")["verdict"] == V      # the toy without the definition
    r = check(b(head=BURGERS_HEAD + FOO) + "\n" + defn + "\n", "burgers")
    assert r["verdict"] == U and r["reason"] == "operator overload: " + name, r["reason"]
    assert r["certificate"]["reason_code"] == "operator overload"
    assert r["certificate"]["reasons_all"][0]["rank"] == "R0.6"
    rec = r["certificate"]["static"]["operator_overloads"]
    assert rec and rec[0]["name"] == name.split(" ")[0] and rec[0]["loc"].startswith("t.jl:")


def test_r0_6_refuses_a_flux_that_would_be_refuted():
    src = e1(sub(RANOCHA_1D, "f1 * v1_avg + p_avg", "f1 * v1_avg - p_avg"))
    assert check(src, "euler1d")["verdict"] == R
    r = check(src + FOO + "Base.:*(a::Foo, b) = a\n", "euler1d")
    assert r["verdict"] == U and r["reason"] == "operator overload: *"


@pytest.mark.parametrize("other", [
    "Base.show(io::IO, a::Foo) = print(io, \"Foo\")",
    "function Base.show(io::IO, a::Foo)\n    print(io, \"Foo\")\nend",
    "Base.length(a::Foo) = 1",
    "times(a, b) = a * b",
    "scaled(x) = sqrt(x) * inv(2)",
])
def test_r0_6_unrelated_methods_do_not_refuse(other):
    r = check(b(head=BURGERS_HEAD + FOO) + "\n" + other + "\n", "burgers")
    assert r["verdict"] == V and r["certificate"]["static"]["operator_overloads"] == []


def test_r0_6_a_file_not_read_for_the_key_does_not_refuse():
    r = check(b(), "burgers", files={"o.jl": FOO + "Base.:*(a::Foo, b) = a\nBase.sqrt(a::Foo) = a\n"})
    assert r["verdict"] == V
    assert r["certificate"]["static"]["files_read"] == ["t.jl"]


def test_r0_6_a_callee_file_is_read():
    callee = FOO + "sixth(x) = x / 6\nBase.:/(a::Foo, b) = a\n"
    r = check(b(sub(BURGERS, B_EXPR, "sixth(u_L^2 + u_L * u_R + u_R^2)")), "burgers", files={"c.jl": callee})
    assert r["verdict"] == U and r["reason"] == "operator overload: /"
    assert {"name": "/", "loc": "c.jl:4", "form": "qualified"} in r["certificate"]["static"]["operator_overloads"]
    assert r["certificate"]["static"]["files_read"] == ["t.jl", "c.jl"]


def test_r0_6_a_helper_file_is_read():
    assert check(e1(helpers=""), "euler1d", files={"h.jl": HELPERS})["verdict"] == V
    r = check(e1(helpers=""), "euler1d", files={"h.jl": HELPERS + FOO + "Base.log(a::Foo) = a\n"})
    assert r["verdict"] == U and r["reason"] == "operator overload: log"


def test_r0_6_a_constructor_file_is_read():
    # the struct and its constructor in s.jl (read for equations.inv_gamma_minus_one, F1); the rest in t.jl
    struct, rest = E1_HEAD.split("@inline function cons2prim", 1)
    src = "@inline function cons2prim" + rest + HELPERS + RANOCHA_1D
    assert check(src, "euler1d", files={"s.jl": struct})["verdict"] == V
    r = check(src, "euler1d", files={"s.jl": struct + FOO + "Base.inv(a::Foo) = a\n"})
    assert r["verdict"] == U and r["reason"] == "operator overload: inv"


def test_r0_6_a_builtin_resolved_to_another_file_reads_it():
    # D6 resolves sqrt(36) to the same-source method in o.jl; reading it reads o.jl, which then refuses (R0.6)
    r = check(b(sub(BURGERS, B_EXPR, "(u_L^2 + u_L * u_R + u_R^2) / sqrt(36)")), "burgers",
              files={"o.jl": "sqrt(x::Integer) = 6.0\n"})
    assert r["verdict"] == U and r["reason"] == "operator overload: sqrt"


def test_r0_6_rank_between_mutation_and_external_call():
    over = FOO + "Base.:*(a::Foo, b) = a\n"
    r = check(b(sub(BURGERS, B_EXPR, "some_package_fn(u_L) * (u_L^2 + u_L * u_R + u_R^2) / 6")) + over, "burgers")
    assert r["reason"] == "operator overload: *"
    assert [x["code"] for x in r["certificate"]["reasons_all"]][:2] == ["operator overload", "external call"]
    r2 = check(b(sub(BURGERS, B_RET, "s = 0.0\n    while s < 1\n        s += 1\n    end\n    " + B_RET)) + over,
               "burgers")
    assert r2["reason"] == "loop: while"


def test_r0_6_names_cover_what_the_evaluator_interprets():
    """OVERLOAD_NAMES must contain every operator and function name the evaluator compares against (the list is
    derived from the code: a name added to the evaluator without adding it to the list fails here)."""
    import ast
    import ec_reader as R
    tree = ast.parse((READER / "ec_reader.py").read_text())
    ev = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Evaluator")

    def is_subject(x):
        if isinstance(x, ast.Name):
            return x.id in ("op", "name")
        # a[0] (the operator of a unop / binop node), c.args[0]
        return (isinstance(x, ast.Subscript) and isinstance(x.slice, ast.Constant) and x.slice.value == 0
                and (isinstance(x.value, ast.Name) and x.value.id == "a"
                     or isinstance(x.value, ast.Attribute) and x.value.attr == "args"))

    used = set()
    for n in ast.walk(ev):
        if isinstance(n, ast.Compare) and is_subject(n.left):
            for c in n.comparators:
                for k in ast.walk(c):
                    if isinstance(k, ast.Constant) and isinstance(k.value, str):
                        used.add(k.value)
    assert {"+", "-", "*", "/", "^", "//", "sqrt", "inv", "!"} <= used      # the scan sees the evaluator
    # `new` is syntax inside a constructor, not a function a method can be added to
    missing = used - R.OVERLOAD_NAMES - {"new"}
    assert not missing, missing
    assert R.BUILTINS | R.NONSMOOTH | set(R.COMPARE_OPS) | set(R.UNARY_OPS) | set(R.ARITH_OPS) <= R.OVERLOAD_NAMES
    assert not R.REGISTERED_HELPERS & R.OVERLOAD_NAMES


def test_r0_6_parser_does_not_take_calls_for_definitions():
    names = {"sqrt", "inv", "*", "zero"}
    text = ("function g(x)\n    sqrt(x)\n    y = inv(x)\n    z = x * (y)\n    zero(x) == y && return y\n"
            "    return Base.:*(x, y)\nend\nh(x) = sqrt(x) * inv(x)\n")
    assert J.overload_definitions(text, names) == []
    assert J.overload_definitions("x = \"oops\n", names)[0][0] == "?"
