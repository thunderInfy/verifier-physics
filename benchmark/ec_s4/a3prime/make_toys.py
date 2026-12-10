"""A3' toys (ours, new): write benchmark/ec_s4/a3prime/reader/toys/a3prime/<id>/{src,ext}/*.jl and MANIFEST.json.

Every toy is its own mini-package (a directory with src/ and, for the extension toys, ext/), so the A3' package
tripwire acts per toy. The key is always `flux_toy` in src/flux.jl, Euler 1D, orientation, PRIMARY reading (no file
macro). The expected verdicts below were written with the toys, before the draft reader was run on any of them; the
commit that adds this file says so. Nothing here comes from a key body: the shapes copy what the run-13 report and
the brief name (NaN-returning sqrt, LLVM intrinsics, promote-and-forward ln_mean, preference-keyed @static if, GPU
device overrides, `function f end`, a struct whose supertype is on the next line).

"counted" is the verdict after the A3' tripwire (tripwire_a3.py) and the reader; "reader" is the reader alone on
src/ (it never sees ext/). "tags" must be a subset of the counted tags. "scope_line": the ext/ scope line must be in
the verdict text.

Usage: uv run python benchmark/ec_s4/a3prime/make_toys.py   (rewrites the toy tree; the committed tree must match)
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "reader" / "toys" / "a3prime"

STRUCT = """struct CompressibleEulerEquations1D{RealT <: Real}
    gamma::RealT
end
"""

CONS2PRIM = """@inline function cons2prim(u, equations::CompressibleEulerEquations1D)
    rho, rho_v1, rho_e = u
    v1 = rho_v1 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)
    return SVector(rho, v1, p)
end
"""

# Chandrashekar-type flux (EC for the Euler pair of M3). HOOK is the first line of the body after the unpacking.
FLUX = """@inline function flux_toy(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D)
    rho_ll, v1_ll, p_ll = cons2prim(u_ll, equations)
    rho_rr, v1_rr, p_rr = cons2prim(u_rr, equations)
    s_ll = {S_LL}
    beta_ll = 0.5 * s_ll / p_ll
    beta_rr = 0.5 * rho_rr / p_rr
    specific_kin_ll = 0.5 * v1_ll^2
    specific_kin_rr = 0.5 * v1_rr^2
    rho_avg = 0.5 * (rho_ll + rho_rr)
    rho_mean = ln_mean(rho_ll, rho_rr)
    beta_mean = ln_mean(beta_ll, beta_rr)
    beta_avg = 0.5 * (beta_ll + beta_rr)
    v1_avg = 0.5 * (v1_ll + v1_rr)
    p_mean = 0.5 * rho_avg / beta_avg
    velocity_square_avg = specific_kin_ll + specific_kin_rr
    f1 = rho_mean * v1_avg
    f2 = f1 * v1_avg + p_mean
    f3 = f1 * 0.5 * ({INV_GM1} / beta_mean - velocity_square_avg) + f2 * v1_avg
    return SVector(f1, f2, f3)
end
"""

SQRT_HOOK = "sqrt(rho_ll * rho_ll)"         # = rho_ll on rho > 0 for a true sqrt
PLAIN_HOOK = "rho_ll"
INV_GM1 = "1 / (equations.gamma - 1)"


def flux(hook=SQRT_HOOK, inv_gm1=INV_GM1, struct=STRUCT, cons2prim=CONS2PRIM):
    return (struct + "\n" if struct else "") + (cons2prim + "\n" if cons2prim else "") + \
        FLUX.replace("{S_LL}", hook).replace("{INV_GM1}", inv_gm1)


# the toy log mean (as the round-2 generator's helper): a series branch near x = y, the exact formula otherwise
LN_MEAN = """@inline function ln_mean(x, y)
    z = (x - y) / (x + y)
    u = z * z
    if u < 1.0e-6
        return (x + y) / (2 + 2 * u / 3 + 2 * u * u / 5)
    end
    return (x - y) / log(x / y)
end
"""

SQRT_NAN = """@inline sqrt(x::Real) = x < zero(x) ? oftype(x, NaN) : Base.sqrt(x)
@inline sqrt(x::Float64) = ccall("llvm.sqrt.f64", llvmcall, Float64, (Float64,), x)
@inline sqrt(x::Float32) = ccall("llvm.sqrt.f32", llvmcall, Float32, (Float32,), x)
"""

TRIXI_STYLE_LN_MEAN = """@inline ln_mean(x::Real, y::Real) = ln_mean(promote(x, y)...)

@inline function ln_mean(x::RealT, y::RealT) where {RealT <: Real}
    epsilon_f2 = convert(RealT, 1.0e-4)
    f2 = (x * (x - 2 * y) + y * y) / (x * (x + 2 * y) + y * y) # f2 = f^2
    if f2 < epsilon_f2
        return (x + y) / @evalpoly(f2,
                         2,
                         convert(RealT, 2 / 3),
                         convert(RealT, 2 / 5),
                         convert(RealT, 2 / 7))
    else
        return (y - x) / log(y / x)
    end
end

# a method for a vector type of our own (not a number type): never selected for a number
@inline function ln_mean(x::MyVec, y::MyVec)
    return MyVec(x.data)
end

@inline inv_ln_mean(x::Real, y::Real) = inv_ln_mean(promote(x, y)...)

@inline function inv_ln_mean(x::RealT, y::RealT) where {RealT <: Real}
    epsilon_f2 = convert(RealT, 1.0e-4)
    f2 = (x * (x - 2 * y) + y * y) / (x * (x + 2 * y) + y * y) # f2 = f^2
    if f2 < epsilon_f2
        return @evalpoly(f2,
                         2,
                         convert(RealT, 2 / 3),
                         convert(RealT, 2 / 5),
                         convert(RealT, 2 / 7)) / (x + y)
    else
        return log(y / x) / (y - x)
    end
end
"""

PREF_CONST = 'const _PREFERENCE_SQRT = @load_preference("sqrt", "{DEFAULT}")\n'
PREF_BLOCK = """@static if _PREFERENCE_SQRT == "sqrt_NaN"
    @inline sqrt(x::Real) = x < zero(x) ? oftype(x, NaN) : Base.sqrt(x)
else
    @inline sqrt(x::Real) = 2 * Base.sqrt(x)
end
"""

TRIXI_STRUCT = """abstract type AbstractEquations{NDIMS, NVARS} end
abstract type AbstractCompressibleEulerEquations{NDIMS, NVARS} <:
              AbstractEquations{NDIMS, NVARS} end

struct CompressibleEulerEquations1D{RealT <: Real} <:
       AbstractCompressibleEulerEquations{1, 3}
    gamma::RealT               # ratio of specific heats
    inv_gamma_minus_one::RealT # = inv(gamma - 1)

    function CompressibleEulerEquations1D(gamma)
        γ, inv_gamma_minus_one = promote(gamma, inv({GM1}))
        return new{typeof(γ)}(γ, inv_gamma_minus_one)
    end
end
"""

NEXTLINE_STRUCT_NO_CTOR = """struct CompressibleEulerEquations1D{RealT <: Real} <:
       AbstractCompressibleEulerEquations{1, 3}
    gamma::RealT
end
"""


def T(id_, rule, files, counted, reason, reader, why, tags=(), scope_line=False, reader_reason=None, scope=None):
    """scope (condition C2): the exact assumption lines the counted verdict text must carry, in order (None: not
    checked; used for the toys whose counted verdict is VERIFIED or REFUTED)."""
    return {"id": id_, "rule": rule, "files": files,
            "key": {"path": "src/flux.jl", "name": "flux_toy", "system": "euler1d", "direction": "orientation",
                    "reading": "PRIMARY"},
            "expected": {"counted": counted, "counted_reason_code": reason, "reader": reader,
                         "reader_reason_code": reader_reason, "tags": list(tags), "scope_line": scope_line,
                         "scope_assumptions": None if scope is None else list(scope)},
            "why": why}


PM = "overload:package-math"
HM = "helper:math"
# C2 verdict-text lines (written before the C2 code first ran). LN_MEAN: 3-term series for f^2 < 1e-6, bound
# K'^3 / (7 (1 - K')) = 1.43e-19; TRIXI_STYLE_LN_MEAN: 4-term series for f^2 < 1e-4, bound K'^4 / (9 (1 - K')) =
# 1.11e-17.
S_LN = "ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative)"
S_LN4 = "ln_mean read as the exact log mean; the source's series differs by <= 1.11e-17 (relative)"
S_INV4 = "inv_ln_mean read as the exact reciprocal log mean; the source's series differs by <= 1.11e-17 (relative)"
S_F64 = "trusts LLVM intrinsic llvm.sqrt.f64 = IEEE sqrt"
S_F32 = "trusts LLVM intrinsic llvm.sqrt.f32 = IEEE sqrt"

TOYS = [
    # ---- rule 1: semantic allowance (sqrt)
    T("sqrt_nan_intrinsic", "A3'-1", {"src/flux.jl": flux(), "src/math.jl": LN_MEAN + "\n" + SQRT_NAN},
      "VERIFIED", None, "VERIFIED",
      "Real method: x < zero(x) is false on x >= 0, so Base.sqrt(x); Float64/Float32 methods: the whitelisted "
      "llvm.sqrt intrinsics. Every number method is sqrt on its domain.", tags=(PM, HM),
      scope=(S_LN, S_F32, S_F64)),
    T("sqrt_nan_real_only", "A3'-1",
      {"src/flux.jl": flux(), "src/math.jl": LN_MEAN + "\nsqrt(x::Real) = x < 0 ? NaN : Base.sqrt(x)\n"},
      "VERIFIED", None, "VERIFIED", "x < 0 is false on x >= 0: Base.sqrt(x).", tags=(PM, HM), scope=(S_LN,)),
    T("sqrt_off_by_factor", "A3'-1",
      {"src/flux.jl": flux(), "src/math.jl": LN_MEAN + "\nsqrt(x::Real) = 1.01 * Base.sqrt(x)\n"},
      "UNKNOWN", "package-level overload", "UNKNOWN",
      "1.01 * sqrt(x) is not sqrt on x > 0: not reduced. Read as sqrt it would give a false VERIFIED.",
      reader_reason="operator overload"),
    T("sqrt_plus_epsilon", "A3'-1",
      {"src/flux.jl": flux(), "src/math.jl": LN_MEAN +
       "\n@inline sqrt(x::Real) = x < zero(x) ? oftype(x, NaN) : Base.sqrt(x) + 1.0e-14\n"},
      "UNKNOWN", "package-level overload", "UNKNOWN", "sqrt(x) + 1e-14 is not sqrt: not reduced.",
      reader_reason="operator overload"),
    T("sqrt_guard_wrong_side", "A3'-1",
      {"src/flux.jl": flux(), "src/math.jl": LN_MEAN +
       "\n@inline sqrt(x::Real) = x > zero(x) ? oftype(x, NaN) : Base.sqrt(x)\n"},
      "UNKNOWN", "package-level overload", "UNKNOWN",
      "The guard is true on x > 0, so the value there is NaN: not sqrt.", reader_reason="operator overload"),
    T("sqrt_wrong_intrinsic", "A3'-1 / A3'-3",
      {"src/flux.jl": flux(), "src/math.jl": LN_MEAN +
       "\n@inline sqrt(x::Real) = x < zero(x) ? oftype(x, NaN) : Base.sqrt(x)\n"
       "@inline sqrt(x::Float64) = ccall(\"llvm.log.f64\", llvmcall, Float64, (Float64,), x)\n"},
      "UNKNOWN", "package-level overload", "UNKNOWN",
      "The Float64 method calls the log intrinsic: not sqrt; the Real one is. Two formulas by number type: R2.",
      reader_reason="type-specialised dispatch"),
    # ---- rule 1, M2 suffix = type (condition C1; these expectations were written before the C1 code first ran)
    T("m2_f32_intrinsic_in_float64_method", "A3'-1 M2 (C1)",
      {"src/flux.jl": flux(), "src/math.jl": LN_MEAN +
       "\n@inline sqrt(x::Float64) = ccall(\"llvm.sqrt.f32\", llvmcall, Float64, (Float64,), x)\n"},
      "UNKNOWN", "package-level overload", "UNKNOWN",
      "llvm.sqrt.f32 is a Float32 square root; declared with Float64 in and out it is not `sqrt in Float64` (C1).",
      reader_reason="operator overload"),
    T("m2_return_type_mismatch", "A3'-1 M2 (C1)",
      {"src/flux.jl": flux(), "src/math.jl": LN_MEAN +
       "\n@inline sqrt(x::Float64) = ccall(\"llvm.sqrt.f64\", llvmcall, Float32, (Float64,), x)\n"},
      "UNKNOWN", "package-level overload", "UNKNOWN", "The ccall's return type is Float32, the suffix's is Float64.",
      reader_reason="operator overload"),
    T("m2_argument_type_mismatch", "A3'-1 M2 (C1)",
      {"src/flux.jl": flux(), "src/math.jl": LN_MEAN +
       "\n@inline sqrt(x::Float64) = ccall(\"llvm.sqrt.f64\", llvmcall, Float64, (Float32,), x)\n"},
      "UNKNOWN", "package-level overload", "UNKNOWN",
      "The argument tuple says Float32: ccall converts x to Float32 first (C1).", reader_reason="operator overload"),
    T("m2_method_type_mismatch", "A3'-1 M2 (C1)",
      {"src/flux.jl": flux(), "src/math.jl": LN_MEAN +
       "\n@inline sqrt(x::Float32) = ccall(\"llvm.sqrt.f64\", llvmcall, Float64, (Float64,), x)\n"},
      "UNKNOWN", "package-level overload", "UNKNOWN",
      "The method is for Float32 but the intrinsic is the Float64 one: ccall converts in and out (C1).",
      reader_reason="operator overload"),
    T("m2_float32_all_match", "A3'-1 M2 (C1)",
      {"src/flux.jl": flux(), "src/math.jl": LN_MEAN +
       "\n@inline sqrt(x::Float64) = ccall(\"llvm.sqrt.f64\", llvmcall, Float64, (Float64,), x)\n"
       "@inline sqrt(x::Float32)::Float32 = ccall(\"llvm.sqrt.f32\", llvmcall, Float32, (Float32,), x)\n"},
      "VERIFIED", None, "VERIFIED", "Each method's intrinsic suffix, ccall types and method types agree.",
      tags=(PM, HM), scope=(S_LN, S_F32, S_F64)),
    T("m2_return_annotation_mismatch", "A3'-1 M2 (C1)",
      {"src/flux.jl": flux(), "src/math.jl": LN_MEAN +
       "\n@inline sqrt(x::Float64)::Float32 = ccall(\"llvm.sqrt.f64\", llvmcall, Float64, (Float64,), x)\n"},
      "UNKNOWN", "package-level overload", "UNKNOWN", "The method's return annotation converts to Float32 (C1).",
      reader_reason="operator overload"),
    # ---- rule 1: the log-mean helpers
    T("lnmean_named_but_arithmetic", "A3'-1 (helpers)",
      {"src/flux.jl": flux(PLAIN_HOOK), "src/math.jl": "@inline ln_mean(x, y) = (x + y) / 2\n"},
      "UNKNOWN", "operator overload", "UNKNOWN",
      "Named ln_mean, computes the arithmetic mean. The frozen reader (H1, name trust) reads it as the log mean.",
      reader_reason="operator overload"),
    T("lnmean_wrong_series_coefficient", "A3'-1 (helpers)",
      {"src/flux.jl": flux(PLAIN_HOOK), "src/math.jl": LN_MEAN.replace("2 * u * u / 5", "2 * u * u / 7")},
      "UNKNOWN", "operator overload", "UNKNOWN", "The series branch is not a truncation of the log mean's series.",
      reader_reason="operator overload"),
    T("lnmean_wide_switch", "A3'-1 (helpers)",
      {"src/flux.jl": flux(PLAIN_HOOK), "src/math.jl": LN_MEAN.replace("1.0e-6", "0.25")},
      "UNKNOWN", "operator overload", "UNKNOWN",
      "Right coefficients, but used for f^2 < 1/4: truncation error far above 2^-52 on its region.",
      reader_reason="operator overload"),
    T("lnmean_no_diagonal_branch", "A3'-1 (helpers)",
      {"src/flux.jl": flux(PLAIN_HOOK), "src/math.jl": "@inline ln_mean(x, y) = (x - y) / log(x / y)\n"},
      "UNKNOWN", "operator overload", "UNKNOWN",
      "Exact off the diagonal, 0/0 at x = y (where the consistency reading evaluates it): not the log mean there.",
      reader_reason="operator overload"),
    T("lnmean_exact_with_diagonal", "A3'-1 (helpers)",
      {"src/flux.jl": flux(PLAIN_HOOK),
       "src/math.jl": "@inline ln_mean(x, y) = x == y ? x : (x - y) / log(x / y)\n"},
      "VERIFIED", None, "VERIFIED", "Exact everywhere: x at x == y, the formula elsewhere.", tags=(HM,), scope=()),
    T("lnmean_promote_forward", "A3'-1 (helpers)",
      {"src/flux.jl": flux(PLAIN_HOOK), "src/math.jl": TRIXI_STYLE_LN_MEAN},
      "VERIFIED", None, "VERIFIED",
      "The (Real, Real) method forwards to the (RealT, RealT) method after promote; that one is the exact formula "
      "off the diagonal and the 4-term series for f^2 < 1e-4 (truncation <= 2^-52); the MyVec method takes no "
      "number. Two applicable ln_mean methods fire A2; A3' discharges them.", tags=(HM, PM),
      scope=(S_INV4, S_LN4)),
    T("log_package_forward", "A3'-1",
      {"src/flux.jl": flux(PLAIN_HOOK), "src/math.jl": LN_MEAN + "\n@inline log(x::Real) = Base.log(x)\n"},
      "VERIFIED", None, "VERIFIED", "The helper's log is the package log, which forwards to Base.log.",
      tags=(HM, PM), scope=(S_LN,)),
    T("log_package_wrong_in_helper", "A3'-1",
      {"src/flux.jl": flux(PLAIN_HOOK), "src/math.jl": LN_MEAN + "\n@inline log(x::Real) = 2 * Base.log(x)\n"},
      "UNKNOWN", "package-level overload", "UNKNOWN",
      "The helper's log is the package log, 2 ln x: the helper is not the log mean.",
      reader_reason="operator overload"),
    # ---- rule 2: preferences
    T("pref_default_selects_true_sqrt", "A3'-2",
      {"src/Toy.jl": PREF_CONST.replace("{DEFAULT}", "sqrt_NaN"), "src/flux.jl": flux(),
       "src/math.jl": LN_MEAN + "\n" + PREF_BLOCK},
      "VERIFIED", None, "VERIFIED",
      "Default setting sqrt = \"sqrt_NaN\" selects the true sqrt; the wrong else branch is not selected.",
      tags=(PM, HM), scope=(S_LN, "under the package default preferences: sqrt=sqrt_NaN")),
    T("pref_default_selects_wrong_sqrt", "A3'-2",
      {"src/Toy.jl": PREF_CONST.replace("{DEFAULT}", "sqrt_fast"), "src/flux.jl": flux(),
       "src/math.jl": LN_MEAN + "\n" + PREF_BLOCK},
      "UNKNOWN", "package-level overload", "UNKNOWN",
      "Default sqrt = \"sqrt_fast\" selects the else branch, 2 sqrt(x).", reader_reason="operator overload"),
    T("pref_not_static", "A3'-2",
      {"src/Toy.jl": 'const _PREFERENCE_SQRT = get(ENV, "TOY_SQRT", "sqrt_NaN")\n', "src/flux.jl": flux(),
       "src/math.jl": LN_MEAN + "\n" + PREF_BLOCK},
      "UNKNOWN", "package-level overload", "UNKNOWN", "The setting is read from the environment: no static default.",
      reader_reason="operator overload"),
    # ---- condition C2: the assumption lines in the verdict text (written before the C2 code first ran)
    T("c2_pref_bool_default", "A3'-2 (C2)",
      {"src/Toy.jl": 'const _PREFERENCE_FAST = @load_preference("fast_sqrt", false)\n', "src/flux.jl": flux(),
       "src/math.jl": LN_MEAN + "\n@static if _PREFERENCE_FAST\n    @inline sqrt(x::Real) = 2 * Base.sqrt(x)\n"
                                "else\n    @inline sqrt(x::Real) = x < zero(x) ? oftype(x, NaN) : Base.sqrt(x)\nend\n"},
      "VERIFIED", None, "VERIFIED",
      "Bool preference, default false: the else branch (the true sqrt) is selected; the verdict text says so.",
      tags=(PM, HM), scope=(S_LN, "under the package default preferences: fast_sqrt=false")),
    T("c2_log_intrinsic_in_helper", "A3'-1 M2 (C2)",
      {"src/flux.jl": flux(PLAIN_HOOK), "src/math.jl": LN_MEAN +
       "\n@inline log(x::Float64) = ccall(\"llvm.log.f64\", llvmcall, Float64, (Float64,), x)\n"},
      "VERIFIED", None, "VERIFIED",
      "The helper's log is the package's Float64 log, the llvm.log.f64 intrinsic; the verdict text names it.",
      tags=(PM, HM), scope=(S_LN, "trusts LLVM intrinsic llvm.log.f64 = IEEE log")),
    # ---- rule 3: number types
    T("float64_only_with_wrong_generic", "A3'-3",
      {"src/flux.jl": flux(), "src/math.jl": LN_MEAN +
       "\n@inline sqrt(x::Float64) = ccall(\"llvm.sqrt.f64\", llvmcall, Float64, (Float64,), x)\n"
       "@inline sqrt(x::Real) = 2 * Base.sqrt(x)\n"},
      "UNKNOWN", "package-level overload", "UNKNOWN",
      "Float64 gets the true sqrt, every other number type 2 sqrt(x): R2's behaviour, unchanged.",
      reader_reason="type-specialised dispatch"),
    T("float64_only_single_method", "A3'-3",
      {"src/flux.jl": flux(), "src/math.jl": LN_MEAN +
       "\n@inline sqrt(x::Float64) = ccall(\"llvm.sqrt.f64\", llvmcall, Float64, (Float64,), x)\n"},
      "VERIFIED", None, "VERIFIED",
      "One concrete method (R2's explicit non-trigger: another type gets a MethodError, not a second formula); "
      "it is the sqrt intrinsic. The verdict covers Float64 (Scope).", tags=(PM, HM), scope=(S_LN, S_F64)),
    # ---- rule 4: extensions
    T("ext_device_override", "A3'-4",
      {"src/flux.jl": flux(), "src/math.jl": LN_MEAN + "\n" + SQRT_NAN,
       "ext/ToyGPUExt.jl": "module ToyGPUExt\nimport Toy\n@device_override Toy.sqrt(x::Float64) = "
                           "ccall(\"extern __nv_sqrt\", llvmcall, Cdouble, (Cdouble,), x)\nend\n"},
      "VERIFIED", None, "VERIFIED", "A device-method-table override, not read; the scope line says so.",
      tags=(PM, HM), scope_line=True, scope=(S_LN, S_F32, S_F64)),
    T("ext_cpu_override_wrong", "A3'-4",
      {"src/flux.jl": flux(), "src/math.jl": LN_MEAN + "\n" + SQRT_NAN,
       "ext/ToyExt.jl": "module ToyExt\nimport Toy\nToy.sqrt(x::Float64) = 2.0 * Base.sqrt(x)\nend\n"},
      "UNKNOWN", "package-level overload", "VERIFIED",
      "A plain (CPU) method in an extension changes CPU dispatch once the extension loads; it is not a device "
      "override and it is not sqrt. The reader alone (src/ only) does not see it."),
    # ---- rule 5a: `function name end`
    T("decl_with_methods", "A3'-5a",
      {"src/equations.jl": "function cons2prim end\n", "src/flux.jl": flux(PLAIN_HOOK), "src/math.jl": LN_MEAN},
      "VERIFIED", None, "VERIFIED", "The declaration has no method; cons2prim resolves to the method in flux.jl.",
      tags=(HM,), scope=(S_LN,)),
    T("decl_without_methods", "A3'-5a",
      {"src/equations.jl": "function cons2prim end\n",
       "src/flux.jl": flux(PLAIN_HOOK, cons2prim=None), "src/math.jl": LN_MEAN},
      "UNKNOWN", "external call", "UNKNOWN", "No method anywhere: Julia raises a MethodError.",
      reader_reason="external call"),
    # ---- rule 5b: struct supertype on the next line, inner constructor
    T("struct_nextline_ctor", "A3'-5b",
      {"src/equations.jl": TRIXI_STRUCT.replace("{GM1}", "gamma - 1"),
       "src/flux.jl": flux(PLAIN_HOOK, inv_gm1="equations.inv_gamma_minus_one", struct=None), "src/math.jl": LN_MEAN},
      "VERIFIED", None, "VERIFIED",
      "inv_gamma_minus_one is read from the inner constructor: inv(gamma - 1) after promote.", tags=(HM,),
      scope=(S_LN,)),
    T("struct_nextline_ctor_wrong", "A3'-5b",
      {"src/equations.jl": TRIXI_STRUCT.replace("{GM1}", "gamma + 1"),
       "src/flux.jl": flux(PLAIN_HOOK, inv_gm1="equations.inv_gamma_minus_one", struct=None), "src/math.jl": LN_MEAN},
      "REFUTED", None, "REFUTED", "The constructor stores inv(gamma + 1): not EC.", tags=(HM,), scope=(S_LN,)),
    T("struct_nextline_no_ctor", "A3'-5b",
      {"src/equations.jl": "abstract type AbstractCompressibleEulerEquations{NDIMS, NVARS} end\n\n"
                           + NEXTLINE_STRUCT_NO_CTOR,
       "src/flux.jl": flux(PLAIN_HOOK, struct=None), "src/math.jl": LN_MEAN},
      "VERIFIED", None, "VERIFIED", "Only the supertype line break; equations.gamma is the parameter field.",
      tags=(HM,), scope=(S_LN,)),
    # ---- R0.6 / D8 for names the reader refuses when called (unused shadowing definitions)
    T("unused_shadow_max", "A3'-1 (unused)",
      {"src/flux.jl": flux(PLAIN_HOOK), "src/math.jl": LN_MEAN + "\n@inline max(args...) = @fastmath max(args...)\n"},
      "VERIFIED", None, "VERIFIED",
      "A module-local max (no import) that the reading never names cannot change a value read.", tags=(HM,),
      scope=(S_LN,)),
    T("used_shadow_max", "A3'-1 (unused)",
      {"src/flux.jl": flux("max(rho_ll, rho_ll)"),
       "src/math.jl": LN_MEAN + "\n@inline max(args...) = @fastmath max(args...)\n"},
      "UNKNOWN", "operator overload", "UNKNOWN", "max is named by the reading: the overload is judged and not reduced.",
      reader_reason="operator overload"),
    T("qualified_max_unused", "A3'-1 (unused)",
      {"src/flux.jl": flux(PLAIN_HOOK), "src/math.jl": LN_MEAN + "\nBase.max(a::Float64, b::Float64) = a\n"},
      "UNKNOWN", "operator overload", "UNKNOWN",
      "A method added to Base's max changes Base's own callers too: no unused exemption.",
      reader_reason="operator overload"),
]


def write():
    if OUT.exists():
        shutil.rmtree(OUT)
    manifest = []
    for t in TOYS:
        d = OUT / t["id"]
        for rel, text in t["files"].items():
            p = d / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
        manifest.append({k: v for k, v in t.items() if k != "files"} | {"files": sorted(t["files"])})
    (OUT / "MANIFEST.json").write_text(json.dumps({"toys": manifest}, indent=1, ensure_ascii=False) + "\n",
                                       encoding="utf-8")
    return len(manifest)


if __name__ == "__main__":
    print(write(), "toys in", OUT)
