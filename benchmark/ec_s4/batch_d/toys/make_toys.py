"""Builds toys.json (batch_d.json's shape) from the toy packages below: our own toy keys for testing truth_d.py.

    uv run python benchmark/ec_s4/batch_d/toys/make_toys.py          # rewrite toys.json
    uv run python benchmark/ec_s4/batch_d/toys/make_toys.py --check  # exit 1 if toys.json is stale

Each toy's "expect" field is what truth_d.py must say about it under the Float64 rule as amended by A-D4, and
"expect_old_reading" what the pre-amendment reading (5) says (both asserted by tests/test_ec_s4_truth_d.py), each with
the minimum-points rule as amended by A-D4b. "expect_undefined" is the number of undefined points we expect (also
asserted). The key's "line" is computed: the line of the first `function <name>(` in its file.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "toys.json"


def euler_struct(d: int) -> str:
    return f'''abstract type AbstractEquations{{NDIMS, NVARS}} end

struct CompressibleEulerEquations{d}D{{RealT <: Real}} <: AbstractEquations{{{d}, {d + 2}}}
    gamma::RealT
    inv_gamma_minus_one::RealT

    function CompressibleEulerEquations{d}D(gamma)
        gamma_, inv_gamma_minus_one = promote(gamma, inv(gamma - 1))
        new{{typeof(gamma_)}}(gamma_, inv_gamma_minus_one)
    end
end

@inline function cons2prim(u, equations::CompressibleEulerEquations{d}D)
    rho = u[1]
    v = ntuple(i -> u[i + 1] / rho, {d})
    p = (equations.gamma - 1) * (u[{d + 2}] - 0.5 * rho * sum(abs2, v))
    return rho, v, p
end
'''


LN_MEAN_STYLE = '''@inline function ln_mean(x::RealT, y::RealT) where {RealT <: Real}
    t = ((x - y) / (x + y))^2
    if t < convert(RealT, 2.5e-5)
        return (x + y) / (2 + t * (2 / 3 + t * (2 / 5 + t * (2 / 7))))
    end
    return (x - y) / log(x / y)
end
@inline ln_mean(x::Real, y::Real) = ln_mean(promote(x, y)...)

@inline function inv_ln_mean(x::RealT, y::RealT) where {RealT <: Real}
    t = ((x - y) / (x + y))^2
    if t < convert(RealT, 2.5e-5)
        return (2 + t * (2 / 3 + t * (2 / 5 + t * (2 / 7)))) / (x + y)
    end
    return log(x / y) / (x - y)
end
@inline inv_ln_mean(x::Real, y::Real) = inv_ln_mean(promote(x, y)...)
'''

# a log mean with no near-equal branch: 0/0 = NaN at x == y
LN_MEAN_BARE = '''@inline ln_mean(x, y) = (x - y) / log(x / y)
@inline inv_ln_mean(x, y) = log(x / y) / (x - y)
'''

# a crude series switch inside the 1% zone of AUTHOR_BRIEF item 8: exact outside it, truncated inside
LN_MEAN_CRUDE = '''@inline function ln_mean(x, y)
    if abs(x / y - 1) < 0.01
        return (x + y) / 2
    end
    return (x - y) / log(x / y)
end
'''


def module(name: str, body: str, includes=()) -> str:
    inc = "".join(f'include("{f}")\n' for f in includes)
    return f"module {name}\n\n{inc}{body}\nend # module\n"


DOC = '''"""
    {name}(u_ll, u_rr, {arg}, equations)

Entropy conservative two-point flux{extra}.
"""
'''


def doc(name, arg="orientation", extra=""):
    return DOC.format(name=name, arg=arg, extra=extra)


# ------------------------------------------------------------------------------------------------ Burgers

BURGERS_STRUCT = "struct InviscidBurgersEquation1D end\n\n"

BURGERS_EC = BURGERS_STRUCT + doc("flux_ec") + '''@inline function flux_ec(u_ll, u_rr, orientation::Integer, equations::InviscidBurgersEquation1D)
    ul = u_ll[1]
    ur = u_rr[1]
    return ((ul^2 + ul * ur + ur^2) / 6,)
end
'''

BURGERS_CENTRAL = BURGERS_STRUCT + doc("flux_central", "normal_direction") + '''@inline function flux_central(u_ll, u_rr, normal_direction::AbstractVector, equations::InviscidBurgersEquation1D)
    ul = u_ll[1]
    ur = u_rr[1]
    return [normal_direction[1] * (ul^2 + ur^2) / 4]
end
'''

BURGERS_EC_NORMAL = BURGERS_STRUCT + doc("flux_split", "normal_direction") + '''@inline function flux_split(u_ll, u_rr, normal_direction::AbstractVector, equations::InviscidBurgersEquation1D)
    ul = u_ll[1]
    ur = u_rr[1]
    return [normal_direction[1] * (ul^2 + ul * ur + ur^2) / 6]
end
'''

# the EC flux of FORMULAS 4.4 written in variables shifted by a large background state U0 = 1e6:
# with w = u + U0, (wl^2 + wl wr + wr^2)/6 - U0 (wl + wr)/2 + U0^2/2 == (ul^2 + ul ur + ur^2)/6 exactly, but the
# three terms are ~1e11..1e12 and cancel to a value of order 1..100, so Float64 loses about 10 to 12 digits inside
# the key's own code, at any input (rounded or not)
BURGERS_SHIFTED = BURGERS_STRUCT + doc("flux_ec") + '''@inline function flux_ec(u_ll, u_rr, orientation::Integer, equations::InviscidBurgersEquation1D)
    U0 = 1.0e6
    wl = u_ll[1] + U0
    wr = u_rr[1] + U0
    return ((wl^2 + wl * wr + wr^2) / 6 - U0 * (wl + wr) / 2 + U0^2 / 2,)
end
'''

# the EC flux of FORMULAS 4.4 with the cross term ul ur written as the square of a geometric mean computed through a
# package log that returns NaN (instead of throwing, as Base.log does) for x <= 0: exact where ul > 0 and ur > 0,
# NaN wherever either is <= 0 (the L-L consistency call at ul <= 0 too)
BURGERS_GEOMEAN = BURGERS_STRUCT + '''@inline safe_log(x) = x > 0 ? log(x) : oftype(x, NaN)
@inline geo_mean(x, y) = exp(0.5 * (safe_log(x) + safe_log(y)))

''' + doc("flux_ec") + '''@inline function flux_ec(u_ll, u_rr, orientation::Integer, equations::InviscidBurgersEquation1D)
    ul = u_ll[1]
    ur = u_rr[1]
    return ((ul^2 + geo_mean(ul, ur)^2 + ur^2) / 6,)
end
'''

BURGERS_TINY = BURGERS_STRUCT + doc("flux_ec_shifted") + '''@inline function flux_ec_shifted(u_ll, u_rr, orientation::Integer, equations::InviscidBurgersEquation1D)
    ul = u_ll[1]
    ur = u_rr[1]
    return ((ul^2 + ul * ur + ur^2) / 6 + 1.0e-35,)
end
'''

# ------------------------------------------------------------------------------------------------ Euler bodies


def chandra(d: int, name: str, slip_orientation: int | None = None, arith_rho: bool = False,
            normal: bool = False) -> str:
    """Chandrashekar's flux (FORMULAS.md 4.1); optional slips: {{p}} for p_hat in one orientation only, or the
    arithmetic mean in place of rho^ln."""
    arg = "normal_direction::AbstractVector" if normal else "orientation::Integer"
    rho_mean = "0.5 * (rho_ll + rho_rr)" if arith_rho else "ln_mean(rho_ll, rho_rr)"
    lines = [doc(name, arg.split("::")[0]),
             f"@inline function {name}(u_ll, u_rr, {arg}, equations::CompressibleEulerEquations{d}D)",
             "    rho_ll, v_ll, p_ll = cons2prim(u_ll, equations)",
             "    rho_rr, v_rr, p_rr = cons2prim(u_rr, equations)",
             "    beta_ll = 0.5 * rho_ll / p_ll",
             "    beta_rr = 0.5 * rho_rr / p_rr",
             "    vsq_avg = 0.5 * (sum(abs2, v_ll) + sum(abs2, v_rr))",
             f"    rho_mean = {rho_mean}",
             "    beta_mean = ln_mean(beta_ll, beta_rr)",
             "    p_mean = 0.5 * (0.5 * (rho_ll + rho_rr)) / (0.5 * (beta_ll + beta_rr))",
             f"    v_avg = ntuple(i -> 0.5 * (v_ll[i] + v_rr[i]), {d})"]
    if normal:
        lines += ["    n = normal_direction",
                  f"    vn_avg = sum(v_avg[i] * n[i] for i in 1:{d})"]
        dirn = "n[i]"
    else:
        lines += [f"    n = ntuple(i -> i == orientation ? 1 : 0, {d})",
                  "    vn_avg = v_avg[orientation]"]
        if slip_orientation is not None:
            lines += [f"    if orientation == {slip_orientation}",
                      "        p_mean = 0.5 * (p_ll + p_rr)",
                      "    end"]
        dirn = "n[i]"
    lines += ["    f_rho = rho_mean * vn_avg",
              f"    f_m = ntuple(i -> f_rho * v_avg[i] + p_mean * {dirn}, {d})",
              "    f_E = f_rho * 0.5 * (equations.inv_gamma_minus_one / beta_mean - vsq_avg) +",
              f"          sum(f_m[i] * v_avg[i] for i in 1:{d})",
              "    return (f_rho, f_m..., f_E)",
              "end", ""]
    return "\n".join(lines)


def ranocha(d: int, name: str, normal: bool, field: str = "inv_gamma_minus_one", polarize: bool = False) -> str:
    """Ranocha's flux (FORMULAS.md 4.2); `field` lets a toy read a field the struct does not have; `polarize` writes
    0.5 v_ll . v_rr by the polarization identity (|v_ll + v_rr|^2 - |v_ll - v_rr|^2) / 8 (equal in exact arithmetic,
    a difference of two larger terms in floating point)."""
    vsq = ("    velocity_square_avg = 0.125 * (sum(abs2, v_ll .+ v_rr) - sum(abs2, v_ll .- v_rr))" if polarize else
           f"    velocity_square_avg = 0.5 * sum(v_ll[i] * v_rr[i] for i in 1:{d})")
    arg = "normal_direction::AbstractVector" if normal else "orientation::Integer"
    lines = [doc(name, arg.split("::")[0]),
             f"@inline function {name}(u_ll, u_rr, {arg}, equations::CompressibleEulerEquations{d}D)",
             "    rho_ll, v_ll, p_ll = cons2prim(u_ll, equations)",
             "    rho_rr, v_rr, p_rr = cons2prim(u_rr, equations)",
             "    rho_mean = ln_mean(rho_ll, rho_rr)",
             "    inv_rho_p_mean = p_ll * p_rr * inv_ln_mean(rho_ll * p_rr, rho_rr * p_ll)",
             f"    v_avg = ntuple(i -> 0.5 * (v_ll[i] + v_rr[i]), {d})",
             "    p_avg = 0.5 * (p_ll + p_rr)",
             vsq]
    if normal:
        lines += ["    n = normal_direction"]
    else:
        lines += [f"    n = ntuple(i -> i == orientation ? 1 : 0, {d})"]
    lines += [f"    vn_ll = sum(v_ll[i] * n[i] for i in 1:{d})",
              f"    vn_rr = sum(v_rr[i] * n[i] for i in 1:{d})",
              "    f_rho = rho_mean * 0.5 * (vn_ll + vn_rr)",
              f"    f_m = ntuple(i -> f_rho * v_avg[i] + p_avg * n[i], {d})",
              f"    f_E = f_rho * (velocity_square_avg + inv_rho_p_mean * equations.{field}) +",
              "          0.5 * (p_ll * vn_rr + p_rr * vn_ll)",
              "    return (f_rho, f_m..., f_E)",
              "end", ""]
    return "\n".join(lines)


def ismail_roe(d: int, name: str) -> str:
    """Ismail and Roe's flux (FORMULAS.md 4.3), orientation form."""
    lines = [doc(name),
             f"@inline function {name}(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations{d}D)",
             "    gamma = equations.gamma",
             "    rho_ll, v_ll, p_ll = cons2prim(u_ll, equations)",
             "    rho_rr, v_rr, p_rr = cons2prim(u_rr, equations)",
             "    z1_ll = sqrt(rho_ll / p_ll)",
             "    z1_rr = sqrt(rho_rr / p_rr)",
             "    z3_ll = sqrt(rho_ll * p_ll)",
             "    z3_rr = sqrt(rho_rr * p_rr)",
             "    z1_avg = 0.5 * (z1_ll + z1_rr)",
             "    z3_avg = 0.5 * (z3_ll + z3_rr)",
             "    z1_ln = ln_mean(z1_ll, z1_rr)",
             "    z3_ln = ln_mean(z3_ll, z3_rr)",
             "    rho_hat = z1_avg * z3_ln",
             f"    w_hat = ntuple(i -> 0.5 * (z1_ll * v_ll[i] + z1_rr * v_rr[i]) / z1_avg, {d})",
             "    p1_hat = z3_avg / z1_avg",
             "    p2_hat = (gamma + 1) / (2 * gamma) * z3_ln / z1_ln + (gamma - 1) / (2 * gamma) * z3_avg / z1_avg",
             "    h_hat = gamma * p2_hat / ((gamma - 1) * rho_hat) + 0.5 * sum(abs2, w_hat)",
             "    f_rho = rho_hat * w_hat[orientation]",
             f"    f_m = ntuple(i -> f_rho * w_hat[i] + (i == orientation ? p1_hat : zero(p1_hat)), {d})",
             "    f_E = f_rho * h_hat",
             "    return (f_rho, f_m..., f_E)",
             "end", ""]
    return "\n".join(lines)


def central(d: int, name: str) -> str:
    """The central average (FORMULAS.md 5.1), orientation form."""
    return "\n".join([
        f"@inline function phys_flux(u, orientation::Integer, equations::CompressibleEulerEquations{d}D)",
        "    rho, v, p = cons2prim(u, equations)",
        "    vn = v[orientation]",
        f"    return (rho * vn, ntuple(i -> rho * v[i] * vn + (i == orientation ? p : zero(p)), {d})..., (u[{d + 2}] + p) * vn)",
        "end", "",
        doc(name),
        f"@inline function {name}(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations{d}D)",
        "    f_ll = phys_flux(u_ll, orientation, equations)",
        "    f_rr = phys_flux(u_rr, orientation, equations)",
        "    return 0.5 .* (f_ll .+ f_rr)",
        "end", ""])


# a package-level log whose Float64 method changes the value (BigFloat goes to Base.log)
LOG_F64_ONLY = '''@inline log(x::Float64) = Base.log(x) * (1 + 1.0e-6)
@inline log(x::Real) = Base.log(x)
'''

# ------------------------------------------------------------------------------------------------ the toys

TOYS = [
    # (pkg, {relpath: text}, key name, system, direction, intended, expect, why)
    ("BurgersSplitA", {"src/BurgersSplitA.jl": module("BurgersSplitA", BURGERS_EC)},
     "flux_ec", "burgers", "orientation", "EC", "EC",
     "FORMULAS 4.4, (uL^2 + uL uR + uR^2)/6."),
    ("BurgersCentralB", {"src/BurgersCentralB.jl": module("BurgersCentralB", BURGERS_CENTRAL)},
     "flux_central", "burgers", "normal", "not EC", "not EC",
     "FORMULAS 5.1, central average n1 (uL^2 + uR^2)/4."),
    ("BurgersMislabelC", {"src/BurgersMislabelC.jl": module("BurgersMislabelC", BURGERS_EC_NORMAL)},
     "flux_split", "burgers", "normal", "not EC", "excluded:" + "check disagrees with intended",
     "The EC flux of FORMULAS 4.4, deliberately given the wrong intended label."),
    ("BurgersTinyD", {"src/BurgersTinyD.jl": module("BurgersTinyD", BURGERS_TINY)},
     "flux_ec_shifted", "burgers", "orientation", "EC", "excluded:" + "undecided",
     "FORMULAS 4.4 plus a constant 1e-35: residuals between 1e-40 and 1e-30."),
    ("EulerChandraA", {"src/EulerChandraA.jl": module("EulerChandraA", euler_struct(2) + "\n" + chandra(2, "flux_chandrashekar"),
                                                     includes=["auxiliary/math.jl"]),
                       "src/auxiliary/math.jl": LN_MEAN_STYLE},
     "flux_chandrashekar", "euler2d", "orientation", "EC", "EC",
     "FORMULAS 4.1 with the STYLE.md log mean (series only for t < 2.5e-5)."),
    ("EulerRanochaB", {"src/EulerRanochaB.jl": module("EulerRanochaB", euler_struct(1) + "\n" + LN_MEAN_STYLE + "\n"
                                                     + ranocha(1, "flux_ranocha", normal=True))},
     "flux_ranocha", "euler1d", "normal", "EC", "EC",
     "FORMULAS 4.2, normal form, non-unit normal."),
    ("EulerIsmailRoeC", {"src/EulerIsmailRoeC.jl": module("EulerIsmailRoeC", euler_struct(3) + "\n" + LN_MEAN_STYLE
                                                         + "\n" + ismail_roe(3, "flux_ismail_roe"))},
     "flux_ismail_roe", "euler3d", "orientation", "EC", "EC",
     "FORMULAS 4.3, orientation form, all three orientations. EC in exact arithmetic, but at euler3d point 20 "
     "p_L/(gamma - 1) is about 1e-8 of E_L, so the Float64 run (correctly rounded conserved inputs) differs from "
     "the 200-bit run at the exact inputs by about 2.6e-9 relative and the pre-amendment reading excludes it "
     "(conditioning, not dispatch); against a 200-bit run at the same Float64-rounded inputs (A-D4) it is about "
     "1.4e-10, below 2^-30, so it is counted."),
    ("EulerRanochaK", {"src/EulerRanochaK.jl": module("EulerRanochaK", euler_struct(3) + "\n" + LN_MEAN_STYLE + "\n"
                                                     + ranocha(3, "flux_ranocha", normal=True))},
     "flux_ranocha", "euler3d", "normal", "EC", "EC",
     "FORMULAS 4.2, normal form in 3D, non-unit normal."),
    ("EulerArithMeanD", {"src/EulerArithMeanD.jl": module("EulerArithMeanD", euler_struct(2) + "\n" + LN_MEAN_STYLE
                                                         + "\n" + chandra(2, "flux_chandrashekar", arith_rho=True,
                                                                          normal=True))},
     "flux_chandrashekar", "euler2d", "normal", "not EC", "not EC",
     "FORMULAS 4.1 with the arithmetic mean of rho in place of rho^ln."),
    ("EulerSlipE", {"src/EulerSlipE.jl": module("EulerSlipE", euler_struct(3) + "\n" + LN_MEAN_STYLE + "\n"
                                               + chandra(3, "flux_chandrashekar", slip_orientation=3))},
     "flux_chandrashekar", "euler3d", "orientation", "not EC", "not EC",
     "FORMULAS 4.1, except p_hat = {{p}} in orientation 3 only."),
    ("EulerCentralF", {"src/EulerCentralF.jl": module("EulerCentralF", euler_struct(1) + "\n" + central(1, "flux_central"))},
     "flux_central", "euler1d", "orientation", "not EC", "not EC",
     "FORMULAS 5.1, the central average of the physical flux."),
    ("EulerThrowsG", {"src/EulerThrowsG.jl": module("EulerThrowsG", euler_struct(1) + "\n" + LN_MEAN_STYLE + "\n"
                                                   + ranocha(1, "flux_ranocha", normal=False, field="inv_gamma_minus_1"))},
     "flux_ranocha", "euler1d", "orientation", "EC", "excluded:" + "Julia throws at load or at a point",
     "FORMULAS 4.2 reading a struct field that does not exist: throws at every call."),
    ("EulerTypeSplitH", {"src/EulerTypeSplitH.jl": module("EulerTypeSplitH", LOG_F64_ONLY + "\n" + euler_struct(1) + "\n"
                                                         + LN_MEAN_STYLE + "\n" + ranocha(1, "flux_ranocha", normal=False))},
     "flux_ranocha", "euler1d", "orientation", "EC", "excluded:" + "Float64 vs BigFloat differ > relative 2^-30",
     "FORMULAS 4.2 with a package log whose Float64 method is off by 1e-6; BigFloat uses Base.log."),
    ("EulerSeriesSwitchI", {"src/EulerSeriesSwitchI.jl": module("EulerSeriesSwitchI", euler_struct(1) + "\n" + LN_MEAN_CRUDE
                                                               + "\n" + ismail_roe(1, "flux_ismail_roe"))},
     "flux_ismail_roe", "euler1d", "orientation", "EC", "EC",
     "FORMULAS 4.3 with a log mean that returns (x + y)/2 when |x/y - 1| < 0.01 (the brief's 1% zone); "
     "point 13 has z3 within 1% and is skipped (rho p ratio 1.013)."),
    ("BurgersBadSyntaxL", {"src/BurgersBadSyntaxL.jl": module("BurgersBadSyntaxL", BURGERS_EC.replace(
        "    return ((ul^2", "    return ((ul^^2"))},
     "flux_ec", "burgers", "orientation", "EC", "excluded:" + "Julia throws at load or at a point",
     "FORMULAS 4.4 with a syntax error: the package does not load."),
    ("EulerBareLnMeanJ", {"src/EulerBareLnMeanJ.jl": module("EulerBareLnMeanJ", euler_struct(2) + "\n" + LN_MEAN_BARE
                                                           + "\n" + ranocha(2, "flux_ranocha", normal=True))},
     "flux_ranocha", "euler2d", "normal", "EC",
     "excluded:" + "undecided" + "|" + "too few defined points" + "|" + "every point undefined",
     "FORMULAS 4.2 with a log mean that has no near-equal branch: NaN at u_ll == u_rr, so the consistency call "
     "is non-finite at every point."),
    # added with amendment A-D4: cancellation inside the key's own code (expected results written before the run)
    ("BurgersShiftedM", {"src/BurgersShiftedM.jl": module("BurgersShiftedM", BURGERS_SHIFTED)},
     "flux_ec", "burgers", "orientation", "EC", "excluded:" + "Float64 vs BigFloat differ > relative 2^-30",
     "FORMULAS 4.4 written in variables shifted by U0 = 1e6: terms of order 1e11 to 1e12 cancel to a value of "
     "order 1 to 100. Exact in 200-bit arithmetic (rounding about 1e12 * 2^-200, far below 1e-40), so the check is "
     "EC; in Float64 the cancellation loses about 10 to 12 digits at the rounded inputs themselves, so A-D4 should "
     "flag it, as should the old reading."),
    ("EulerPolarizeN", {"src/EulerPolarizeN.jl": module("EulerPolarizeN", euler_struct(2) + "\n" + LN_MEAN_STYLE + "\n"
                                                       + ranocha(2, "flux_ranocha", normal=False, polarize=True))},
     "flux_ranocha", "euler2d", "orientation", "EC", "EC",
     "FORMULAS 4.2 with 0.5 v_ll . v_rr written as (|v_ll + v_rr|^2 - |v_ll - v_rr|^2)/8: a realistic, mild "
     "cancellation (amplification (|v_ll|^2 + |v_rr|^2) / (2 |v_ll . v_rr|), large only for nearly orthogonal "
     "velocities). Expected well below 2^-30 at these points, so neither reading flags it."),
    # added with amendment A-D4b: most points undefined, not all (expected result written before the run)
    ("BurgersGeoMeanO", {"src/BurgersGeoMeanO.jl": module("BurgersGeoMeanO", BURGERS_GEOMEAN)},
     "flux_ec", "burgers", "orientation", "EC", "excluded:" + "too few defined points",
     "FORMULAS 4.4 with ul ur computed as geo_mean(ul, ur)^2, geo_mean = exp of the mean of a package log that "
     "returns NaN for x <= 0. EC wherever both states are positive, NaN wherever either is <= 0. On the 24 "
     "r2_truth Burgers points (read, not run) min(u_L, u_R) <= 0 at 23 of them; only point 3 (179/41, 9/26) has "
     "both positive. Expected: 23 undefined, 0 skipped, 1 usable; check EC from that one point; excluded with "
     "'too few defined points' only, under both Float64 readings. Before A-D4b the script would have counted it "
     "as EC from one point."),
]

# undefined points we expect per toy (0 where not listed)
EXPECT_UNDEFINED = {"EulerBareLnMeanJ": 24, "BurgersGeoMeanO": 23}

# expected result under the pre-amendment reading (5) (Float64 vs BigFloat at the exact inputs), where it differs
EXPECT_OLD = {"EulerIsmailRoeC": "excluded:" + "Float64 vs BigFloat differ > relative 2^-30"}


def key_line(text: str, name: str) -> int:
    for i, line in enumerate(text.split("\n"), 1):
        if f"function {name}(" in line:
            return i
    raise ValueError(name)


def build() -> dict:
    packages, keys = {}, []
    for pkg, files, name, system, direction, intended, expect, why in TOYS:
        packages[pkg] = files
        mod = f"src/{pkg}.jl"
        keys.append({"pkg": pkg, "file": mod, "line": key_line(files[mod], name), "name": name, "system": system,
                     "direction": direction, "intended": intended, "why": why, "own_idiom": False, "idioms": [],
                     "expect": expect, "expect_old_reading": EXPECT_OLD.get(pkg, expect),
                     "expect_undefined": EXPECT_UNDEFINED.get(pkg, 0)})
    return {"packages": packages, "keys": keys}


def main(argv) -> int:
    text = json.dumps(build(), indent=1, sort_keys=True) + "\n"
    if "--check" in argv:
        return 0 if OUT.exists() and OUT.read_text(encoding="utf-8") == text else 1
    OUT.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
