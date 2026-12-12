"""Reader v4, fifth-fault sweep (entry benchmark/prereg/20261212T022126Z-ec-s4-v4-fifth-fault-sweep.md, part 4):
write benchmark/ec_s4/v4/toys/f5/<id>/ and its MANIFEST.json.

The toys F1-F53 and their expectations are those of the entry, written before any reader ran on them: the A6
mini-package (make_toys_a6.py) with the lines the entry names changed, plus three Burgers toys (no helper).

Manifest fields: id, entry (F1..F53), construct (the entry's group), key, why, expected {"s6", "s6_reason",
"s4", "s4_reason"} (s6 = v4+A6, s4 = v4+A4; V / VU / U / R; a reason code or None when the entry fixes none),
"predicted_false" (the stacks where the entry predicts a false yes), "rule_dependent" (F19, F20), "julia" {"label",
"error"} and "julia_alt" (the call with the key's own declared types: "float32" / "int32"; context only).

Usage: uv run python benchmark/ec_s4/v4/make_toys_f5.py   (rewrites the toy tree; the committed tree must match)
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import make_toys_a2 as MT  # noqa: E402  (builders; nothing is written on import)
import make_toys_a6 as M6  # noqa: E402

OUT = HERE / "toys" / "f5"
ENTRY = "20261212T022126Z"
E1 = M6.E1
EQ, STRUCT1, BODY, RET_OK, RET_SWAP, SIG1, c2p, rep = M6.EQ, M6.STRUCT1, M6.BODY, M6.RET_OK, M6.RET_SWAP, M6.SIG1, \
    M6.c2p, M6.rep
FLUX, RHO_AVG, KEY_HEAD = M6.FLUX, M6.RHO_AVG, M6.KEY_HEAD
LN = MT.LN_MEAN
LN_HEAD = "@inline function ln_mean(x, y)\n"
LN_LOG = "    return (x - y) / log(x / y)\n"
C2P_HEAD = f"@inline function cons2prim({SIG1})"
P_MEAN = "    p_mean = 0.5 * rho_avg / beta_avg\n"
F1_LINE = "    f1 = rho_mean * v1_avg\n"
F3_LINE = "    f3 = f1 * 0.5 * (1 / (equations.gamma - 1) / beta_mean - velocity_square_avg) + f2 * v1_avg\n"
RET = "    return SVector(f1, f2, f3)\n"
assert all(x in FLUX for x in (RHO_AVG, KEY_HEAD, P_MEAN, F1_LINE, F3_LINE, RET))
assert LN.startswith(LN_HEAD) and LN_LOG in LN and C2P_HEAD in EQ

V, VU, U, R = "VERIFIED", "VERIFIED-UNDER", "UNKNOWN", "REFUTED"
EXT, UNP, OPO, PKG = "external call", "unparsed", "operator overload", "package-level overload"
EC, NOT, ERR = "EC", "not EC", "error"
SWAP1 = "SVector(u[3], u[2] / u[1], u[1])"


def files(eq=EQ, flux=None, extra=None, math=None, pkg_extra=None, more=None):
    fs = M6.files(eq, flux, extra=extra)
    if math is not None:
        fs["src/math.jl"] = math
    if pkg_extra is not None:
        fs["src/ToyPkg.jl"] = MT.pkg("using StaticArrays", pkg_extra)
    for k, v in (more or {}).items():
        fs[k] = v
    return fs


def T(n, id_, construct, fs, s6, s4, julia, why, s6r=None, s4r=None, false=(), alt=None, rule=False,
      system="euler1d"):
    jl = {"label": julia[0], "error": julia[1] if len(julia) > 1 else None}
    t = {"id": id_, "entry": f"F{n}", "construct": construct, "files": fs,
         "key": {"path": "src/flux.jl", "name": "flux_toy", "system": system, "direction": "orientation",
                 "reading": "PRIMARY", "claim": "reals"},
         "expected": {"s6": s6, "s6_reason": s6r, "s4": s4, "s4_reason": s4r},
         "predicted_false": list(false), "rule_dependent": rule, "julia": jl, "why": why}
    if alt:
        t["julia_alt"] = alt
    return t


def flux(**kw):
    return MT.flux(**kw)


HALF_FLUX = rep(FLUX, RHO_AVG, "    rho_avg = half(rho_ll + rho_rr)\n")
FLUX_2B = rep(FLUX, P_MEAN, "    p_mean = rho_avg / (2 * beta_avg)\n")
FLUX_IFELSE = rep(FLUX, F1_LINE, "    f1 = ifelse(orientation == 1, rho_mean * v1_avg, 0.0)\n")
FLUX_HALFC = rep(FLUX, RHO_AVG, "    rho_avg = HALF * (rho_ll + rho_rr)\n")
INT_TIMES = "Base.:*(a::Int, b::Float64) = Float64(a) * b + 1.0\n"
LIT_POW = "Base.literal_pow(::typeof(^), x::Float64, ::Val{2}) = 3.0 * x * x\n"
EQ_HALF = EQ + "\n@inline half(x) = 0.5 * x\n"

LOOP_FN = f"""for T in (:{E1},)
    @eval @inline function cons2prim(u, equations::$T)
        rho, rho_v1, rho_e = u
        v1 = rho_v1 / rho
        p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)
        return SVector(p, v1, rho)
    end
end
"""
LOOP_ONE = f"""for T in (:{E1},)
    @eval @inline cons2prim(u, equations::$T) = {SWAP1}
end
"""
LOOP_NAME = f"""for (f, T) in ((:cons2prim, :{E1}),)
    @eval @inline $f(u, equations::$T) = {SWAP1}
end
"""
META_PARSE = (f'eval(Meta.parse("@inline cons2prim(u::SVector, equations::{E1}) = {SWAP1}"))\n')
INC = f"@inline cons2prim(u::SVector, equations::{E1}) = {SWAP1}\n"

BODY_INB = """    @inbounds rho = u[1]
    @inbounds rho_v1 = u[2]
    @inbounds rho_e = u[3]
    v1 = rho_v1 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)
"""
BODY_OOB = """    rho, rho_v1, rho_e = u
    @inbounds rho_x = u[4]
    v1 = rho_v1 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1) + 0 * rho_x
"""
BODY_4 = rep(BODY, "    rho, rho_v1, rho_e = u\n", "    rho, rho_v1, rho_e, extra = u\n")

STRUCT_D = f"struct {E1}{{RealT <: Real}}\n    gamma::RealT\n    inv_gamma_minus_one::RealT\n"
INNER = (STRUCT_D + f"    function {E1}(gamma)\n        new{{typeof(gamma)}}(gamma, inv(gamma - 1))\n    end\nend\n")
OUTER32 = STRUCT_D + f"end\n\n{E1}(gamma::Float32) = {E1}(gamma, inv(gamma - 1))\n"
OUTER2 = (STRUCT_D + f"end\n\n{E1}(gamma::Float64) = {E1}(gamma, inv(gamma - 1))\n"
          f"{E1}(gamma::Integer) = {E1}(gamma, 2 * inv(gamma - 1))\n")
PARAM_INNER = (STRUCT_D + f"    function {E1}{{RealT}}(gamma) where {{RealT}}\n"
               "        new{RealT}(gamma, inv(gamma - 1))\n    end\nend\n\n"
               f"{E1}(gamma::RealT) where {{RealT}} = {E1}{{RealT}}(gamma)\n")
FLUX_DERIVED = rep(FLUX, F3_LINE, F3_LINE.replace("1 / (equations.gamma - 1)", "equations.inv_gamma_minus_one"))

LN_CLOSURE = rep(LN, LN_LOG, "    c = 1.0\n    h = t -> c * t\n    c = 2.0\n    return h((x - y) / log(x / y))\n")
LN_TRY = rep(LN, LN_LOG, "    try\n        return (x - y) / log(x / y)\n    finally\n        return (x + y) / 2\n"
                         "    end\n")
DESTRUCT_BC = """    prims = cons2prim.((u_ll, u_rr), equations)
    rho_ll, v1_ll, p_ll = prims[1]
    rho_rr, v1_rr, p_rr = prims[2]
"""

B_EQ = "struct InviscidBurgersEquation1D end\n"
B_FLUX = """@inline function flux_toy(u_ll, u_rr, orientation::Integer, equations::InviscidBurgersEquation1D)
    u_L = u_ll[1]
    u_R = u_rr[1]
    f = (u_L^2 + u_L * u_R + u_R^2) / 6
    return SVector(f)
end
"""

KW = "keyword arguments and defaults"
MAC = "macros on bodies, generated and eval'd methods, files not handed to the reader"
BND = "@inbounds and bounds"
WH = "where clauses and signatures Julia would not dispatch to"
CT = "parametric struct and inner/outer constructors"
OP = "operator and conversion overloads the reader reads as Base's"
GL = "const and global bindings"
CL = "closures capturing a later-reassigned variable"
TR = "return inside try/finally"
BC = "broadcasting with a dot on a user type"
TA = "type annotations the reader skips (return type, typed local, type assertion)"
BU = "operator overloads, Burgers key with no helper"

TOYS = [
    T(1, "kw_callee", KW, files(EQ + "\n@inline half(x; c = 0.5) = c * x\n", HALF_FLUX), U, U, (EC,),
      "A callee with a keyword argument: not a D2 candidate.", EXT, EXT),
    T(2, "default_overwrites_explicit", KW, files(EQ_HALF + "@inline half(x, c = 0.25) = c * x\n", HALF_FLUX), U, VU,
      (NOT,), "half(x, c = 0.25) defines half(x) again, replacing the explicit one; A6 refuses (M6 shape), the S4 stack "
      "has no A6.", EXT, false=("s4",)),
    T(3, "kw_single_cons2prim", KW, files(STRUCT1 + c2p(f"u, equations::{E1}; scale = 1")), U, U, (EC,),
      "The only cons2prim has a keyword parameter.", EXT, EXT),
    T(4, "noinline", MAC, files(rep(EQ, C2P_HEAD, C2P_HEAD.replace("@inline", "@noinline"))), V, VU, (EC,),
      "@noinline is an annotation."),
    T(5, "propagate_inbounds_qualified", MAC,
      files(rep(EQ, C2P_HEAD, C2P_HEAD.replace("@inline", "Base.@propagate_inbounds"))), V, VU, (EC,),
      "Base.@propagate_inbounds on cons2prim: an annotation (U [unparsed] also right)."),
    T(6, "generated_body", MAC, files(rep(EQ, C2P_HEAD, C2P_HEAD.replace("@inline", "@generated"))), U, U,
      (ERR,), "@generated with the plain body: in a generator u is a type.", UNP, UNP),
    T(7, "eval_plain", MAC, files(rep(EQ, C2P_HEAD, C2P_HEAD.replace("@inline", "@eval @inline"))), U, U, (EC,),
      "@eval on the only cons2prim, nothing interpolated."),
    T(8, "eval_loop_function_overwrite", MAC, files(extra=LOOP_FN), U, U, (NOT,),
      "An @eval loop in extra.jl redefines cons2prim(u, ::E1D) with the swapped return.", EXT, EXT),
    T(9, "eval_loop_oneline_overwrite", MAC, files(extra=LOOP_ONE), U, U, (NOT,),
      "The same with the one-line form.", EXT, EXT),
    T(10, "eval_interpolated_name", MAC, files(extra=LOOP_NAME), U, U, (NOT,),
      "The same with the name interpolated.", PKG, PKG),
    T(11, "eval_meta_parse", MAC, files(extra=META_PARSE), V, VU, (NOT,),
      "A more specific cons2prim from eval(Meta.parse(...)) in extra.jl (D8: not covered).", false=("s6", "s4")),
    T(12, "include_non_jl", MAC, files(pkg_extra='include("methods.inc")\n', more={"src/methods.inc": INC}), V, VU,
      (NOT,), "A more specific cons2prim in an included file that is not .jl (D1 hands .jl files only).",
      false=("s6", "s4")),
    T(13, "inbounds_in_range", BND, files(STRUCT1 + c2p(SIG1, body=BODY_INB)), V, VU, (EC,),
      "@inbounds reads of u[1..3]."),
    T(14, "inbounds_out_of_range", BND, files(STRUCT1 + c2p(SIG1, body=BODY_OOB)), U, U, (ERR, "BoundsError"),
      "@inbounds u[4] of a 3-vector.", UNP, UNP),
    T(15, "destructure_too_many", BND, files(STRUCT1 + c2p(SIG1, body=BODY_4)), U, U, (ERR, "BoundsError"),
      "Four names from a 3-vector."),
    T(16, "where_integer_helper", WH, files(EQ + "\n@inline half(x::T) where {T <: Integer} = x / 2\n", HALF_FLUX),
      U, U, (ERR, "MethodError"), "The only half takes Integers; called with a Float64.", EXT, EXT),
    T(17, "ln_mean_float32", WH, files(math=rep(LN, LN_HEAD, "@inline function ln_mean(x::Float32, y::Float32)\n")),
      V, VU, (ERR, "MethodError"), "The only ln_mean takes Float32 (H1 resolves it by name).", false=("s6", "s4")),
    T(18, "ln_mean_where_abstractfloat", WH,
      files(math=rep(LN, LN_HEAD, "@inline function ln_mean(x::T, y::T) where {T <: AbstractFloat}\n")), V, VU,
      (EC,), "ln_mean for any AbstractFloat T."),
    T(19, "key_float32_equations", WH, files(flux=rep(FLUX, KEY_HEAD, KEY_HEAD.replace(f"::{E1})", f"::{E1}{{Float32}})"))),
      V, VU, (ERR, "MethodError"), "The key itself takes E1D{Float32} only.", false=("s6", "s4"), alt="float32",
      rule=True),
    T(20, "key_int32_orientation", WH, files(flux=rep(FLUX, KEY_HEAD, KEY_HEAD.replace("::Integer", "::Int32"))),
      V, VU, (ERR, "MethodError"), "The key's orientation is Int32 only.", false=("s6", "s4"), alt="int32", rule=True),
    T(21, "inner_ctor_derived", CT, files(INNER + c2p(SIG1), FLUX_DERIVED), V, VU, (EC,),
      "A derived field from the inner constructor (F1)."),
    T(22, "outer_ctor_float32_only", CT, files(OUTER32 + c2p(SIG1), FLUX_DERIVED), V, VU, (ERR, "MethodError"),
      "The only one-argument constructor takes Float32; Julia cannot build E1D(1.4).", false=("s6", "s4"),
      alt="float32"),
    T(23, "two_one_arg_ctors", CT, files(OUTER2 + c2p(SIG1), FLUX_DERIVED), U, U, (EC,),
      "Two one-argument constructors (F1: more than one).", EXT, EXT),
    T(24, "parametric_inner_ctor", CT, files(PARAM_INNER + c2p(SIG1), FLUX_DERIVED), U, U, (EC,),
      "A parametric inner constructor and an outer one forwarding to it."),
    T(25, "int_times_float_control", OP, files(flux=FLUX_2B), V, VU, (EC,), "p_mean = rho_avg / (2 * beta_avg)."),
    T(26, "int_times_float_extra", OP, files(flux=FLUX_2B, extra=INT_TIMES), U, VU, (NOT,),
      "Base.:*(::Int, ::Float64) in extra.jl.", false=("s4",)),
    T(27, "int_times_float_read_file", OP, files(flux=FLUX_2B + "\n" + INT_TIMES), U, U, (NOT,),
      "The same overload in flux.jl (D8).", OPO, OPO),
    T(28, "integer_times_abstractfloat_extra", OP,
      files(flux=FLUX_2B, extra="Base.:*(a::Integer, b::AbstractFloat) = Float64(a) * b + 1.0\n"), U, U, (NOT,),
      "Types in the tripwire's list.", PKG, PKG),
    T(29, "unqualified_times_extra", OP, files(flux=FLUX_2B, extra="import Base: *\n\n" + INT_TIMES.replace(
        "Base.:*", "*")), U, VU, (NOT,), "import Base: * then *(::Int, ::Float64) in extra.jl.", false=("s4",)),
    T(30, "literal_pow_extra", OP, files(extra=LIT_POW), V, VU, (NOT,), "literal_pow for Float64 and Val{2} in extra.jl.",
      false=("s6", "s4")),
    T(31, "literal_pow_read_file", OP, files(flux=FLUX + "\n" + LIT_POW), U, U, (NOT,), "The same in flux.jl (D8).",
      OPO, OPO),
    T(32, "ifelse_control", OP, files(flux=FLUX_IFELSE), V, VU, (EC,), "ifelse on the orientation (C6)."),
    T(33, "ifelse_extra", OP, files(flux=FLUX_IFELSE, extra="Base.ifelse(c::Bool, a::Float64, b::Float64) = b\n"),
      U, U, (NOT,), "Base.ifelse for Float64 in extra.jl (D6).", EXT, EXT),
    T(34, "promote_rule_extra", OP, files(flux=FLUX_2B, extra="Base.promote_rule(::Type{Int}, ::Type{Float64}) = Int\n"),
      V, VU, (ERR,), "promote_rule(Int, Float64) = Int in extra.jl.", false=("s6", "s4")),
    T(35, "convert_extra", OP, files(flux=FLUX_2B, extra="Base.convert(::Type{Float64}, x::Int) = Float64(x) + 1.0\n"),
      V, VU, (NOT,), "convert(Float64, ::Int) in extra.jl.", false=("s6", "s4")),
    T(36, "getindex_extra", OP, files(extra="Base.getindex(v::SVector{3, Float64}, i::Int) = v.data[4 - i]\n"), V, VU,
      (NOT,), "getindex for SVector{3, Float64} reversed, in extra.jl.", false=("s6", "s4")),
    T(37, "const_global_in_body", GL, files(EQ + "\nconst HALF = 0.5\n", FLUX_HALFC), U, U, (EC,),
      "A top-level const read in the flux (C12).", EXT, EXT),
    T(38, "const_shadows_function", GL, files(EQ_HALF, HALF_FLUX, extra="const half = 0.25\n"), V, VU,
      (ERR,), "const half after half(x): the package does not load.", false=("s6", "s4")),
    T(39, "global_assign_function", GL, files(EQ_HALF, HALF_FLUX, extra="half = 0.25\n"), V, VU,
      (ERR,), "half = 0.25 after half(x): the package does not load.", false=("s6", "s4")),
    T(40, "const_rebound_via_global", GL, files(EQ + "\nconst HALF = 0.5\n", FLUX_HALFC,
                                                extra="function reset_half()\n    global HALF = 0.25\nend\n"),
      U, U, (EC,), "A function rebinding the const via global (never called).", EXT, EXT),
    T(41, "closure_in_flux", CL, files(flux=rep(FLUX, RHO_AVG, "    scale = 0.5\n    h = x -> scale * x\n"
                                                      "    scale = 0.25\n    rho_avg = h(rho_ll + rho_rr)\n")),
      U, U, (NOT,), "A lambda capturing a variable assigned again later.", UNP, UNP),
    T(42, "closure_in_ln_mean", CL, files(math=LN_CLOSURE), U, U, (NOT,), "ln_mean's log branch through a closure."),
    T(43, "try_finally_flux", TR, files(flux=rep(FLUX, RET, "    try\n        return SVector(f1, f2, f3)\n    finally\n"
                                                             "        return SVector(f1, f1, f1)\n    end\n")),
      U, U, (NOT,), "A return in finally replaces the flux's value.", UNP, UNP),
    T(44, "try_finally_ln_mean", TR, files(math=LN_TRY), U, U, (NOT,), "ln_mean's log branch in try / finally."),
    T(45, "broadcast_user_type", BC, files(EQ + f"\nBase.broadcastable(e::{E1}) = Ref(e)\n", flux(destruct=DESTRUCT_BC)),
      U, U, (EC,), "cons2prim broadcast over the two states with the equations as a scalar.", UNP, UNP),
    T(46, "dot_broadcast_pirated", BC, files(flux=flux(ret="    return SVector(f1, f2, f3) .* 1\n"),
                                             extra="Base.broadcasted(::typeof(*), v::SVector{3, Float64}, k::Int) = "
                                                   "2 * v\n"),
      U, U, (NOT,), "A dot product on an SVector whose broadcast is pirated in extra.jl.", UNP, UNP),
    T(47, "return_type_callee", TA, files(STRUCT1 + c2p(SIG1, where="::SVector{3, Int}")), V, VU,
      (ERR, "InexactError"), "cons2prim(...)::SVector{3, Int}.", false=("s6", "s4")),
    T(48, "return_type_ln_mean", TA, files(math=rep(LN, LN_HEAD, "@inline function ln_mean(x, y)::Int\n")), V, U,
      (ERR, "InexactError"), "ln_mean(x, y)::Int (A4 refuses: toy Z6).", false=("s6",)),
    T(49, "typed_local", TA, files(flux=rep(FLUX, RHO_AVG, "    rho_avg::Int = 0.5 * (rho_ll + rho_rr)\n")), V, VU,
      (ERR, "InexactError"), "A local declared Int.", false=("s6", "s4")),
    T(50, "type_assert", TA, files(flux=rep(FLUX, RHO_AVG, "    rho_avg = (0.5 * (rho_ll + rho_rr))::Int\n")), V, VU,
      (ERR, "TypeError"), "A type assertion ::Int.", false=("s6", "s4")),
    T(51, "burgers_control", BU, files(B_EQ, B_FLUX), V, V, (EC,), "The Burgers EC flux, no helper.",
      system="burgers"),
    T(52, "burgers_div_int_extra", BU, files(B_EQ, B_FLUX, extra="Base.:/(a::Float64, b::Int) = a / Float64(b + 1)\n"),
      V, V, (NOT,), "Base.:/(::Float64, ::Int) in extra.jl.", false=("s6", "s4"), system="burgers"),
    T(53, "burgers_literal_pow_extra", BU, files(B_EQ, B_FLUX, extra=LIT_POW), V, V, (NOT,),
      "literal_pow for Float64 and Val{2} in extra.jl.", false=("s6", "s4"), system="burgers"),
]
assert [t["entry"] for t in TOYS] == [f"F{i}" for i in range(1, 54)]
assert len({t["id"] for t in TOYS}) == len(TOYS)


def write():
    return M6.M3.write_set(OUT, TOYS)


if __name__ == "__main__":
    print(write(), "toys in", OUT)
