"""Reader v4, amendment A7 (entry benchmark/prereg/20261212T035122Z-ec-s4-v4-a7-refuse-by-default.md, part 4): write
benchmark/ec_s4/v4/toys/a7/<id>/ and its MANIFEST.json.

The toys D1-D17 (A7a, dispatch), N1-N6 (A7b, annotations) and P1-P12 (A7c, package closure) and their expectations
are those of the entry, written before any reader or Julia ran on them: the fifth-fault mini-package
(make_toys_f5.files) with the lines the entry names changed.

Manifest fields: id, entry (D1.., N1.., P1..), rule (A7a / A7b / A7c), construct, key, why, expected {"main_s6",
"main_s4", "s6", "s6_reason", "s4", "s4_reason"} (main = the stacks on main; s6 / s4 = with A7; V / VU / U / R; a
reason code or None when the entry fixes none), "predicted_false_main" (the stacks where the entry predicts a false
verdict on main), "by_design" (a true yes A7 refuses), "julia" {"label", "error"}.

Usage: uv run python benchmark/ec_s4/v4/make_toys_a7.py   (rewrites the toy tree; the committed tree must match)
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import make_toys_f5 as MF  # noqa: E402  (builders; nothing is written on import)

OUT = HERE / "toys" / "a7"
ENTRY = "20261212T035122Z"
E1 = MF.E1
EQ, FLUX, LN, rep = MF.EQ, MF.FLUX, MF.LN, MF.rep
STRUCT1, SIG1, c2p, BODY = MF.STRUCT1, MF.SIG1, MF.c2p, MF.BODY
LN_HEAD, KEY_HEAD, RHO_AVG, RET = MF.LN_HEAD, MF.KEY_HEAD, MF.RHO_AVG, MF.RET
STRUCT_D, FLUX_DERIVED, B_EQ, B_FLUX = MF.STRUCT_D, MF.FLUX_DERIVED, MF.B_EQ, MF.B_FLUX
files = MF.files

V, VU, U, R = "VERIFIED", "VERIFIED-UNDER", "UNKNOWN", "REFUTED"
EXT, UNP, PKG = "external call", "unparsed", "package-level overload"
EC, NOT, ERR = "EC", "not EC", "error"
LN_BODY = LN[len(LN_HEAD):]                   # the log-mean body and its `end`
assert LN == LN_HEAD + LN_BODY


def ln(head):
    return head + LN_BODY


def T(entry, id_, rule, construct, fs, main, new, julia, why, reasons=(None, None), false=(), design=False,
      system="euler1d"):
    t = {"id": id_, "entry": entry, "rule": rule, "construct": construct, "files": fs,
         "key": {"path": "src/flux.jl", "name": "flux_toy", "system": system, "direction": "orientation",
                 "reading": "PRIMARY", "claim": "reals"},
         "expected": {"main_s6": main[0], "main_s4": main[1], "s6": new[0], "s6_reason": reasons[0], "s4": new[1],
                      "s4_reason": reasons[1]},
         "predicted_false_main": list(false), "by_design": design,
         "julia": {"label": julia[0], "error": julia[1] if len(julia) > 1 else None}, "why": why}
    return t


DIS, ANN, CLO = "A7a", "A7b", "A7c"
HALF_FLUX = MF.HALF_FLUX
LN_REAL = ln("@inline function ln_mean(x::Real, y::Real)\n")
LN_DIAG = ln("@inline function ln_mean(x::RealT, y::RealT) where {RealT <: Real}\n")
FORWARD = "@inline ln_mean(x::Real, y::Real) = ln_mean(promote(x, y)...)\n"
FORWARD64 = "@inline ln_mean(x::Float64, y::Float64) = ln_mean(promote(x, y)...)\n"
LN_F32 = ln("@inline function ln_mean(x::Float32, y::Float32)\n")
EQ_TUPLE = rep(EQ, "    return SVector(rho, v1, p)\n", "    return (rho, v1, p)\n")
UNPACK = "\n@inline unpack3(v::AbstractVector) = (v[1], v[2], v[3])\n"
DESTRUCT_UNPACK = ("    rho_ll, v1_ll, p_ll = unpack3(cons2prim(u_ll, equations))\n"
                   "    rho_rr, v1_rr, p_rr = unpack3(cons2prim(u_rr, equations))\n")
DESTRUCT = ("    rho_ll, v1_ll, p_ll = cons2prim(u_ll, equations)\n"
            "    rho_rr, v1_rr, p_rr = cons2prim(u_rr, equations)\n")
assert DESTRUCT in FLUX


def key(eq_type):
    return rep(FLUX, KEY_HEAD, KEY_HEAD.replace(f"::{E1})", f"::{eq_type})"))


OUTER_REAL = STRUCT_D + f"end\n\n{E1}(gamma::Real) = {E1}(gamma, inv(gamma - 1))\n"
OUTER_INT = STRUCT_D + f"end\n\n{E1}(gamma::Integer) = {E1}(gamma, inv(gamma - 1))\n"
INNER_TYPED = (STRUCT_D + f"    function {E1}(gamma)\n        inv_gm1::Int = inv(gamma - 1)\n"
               "        new{typeof(gamma)}(gamma, inv_gm1)\n    end\nend\n")
HALF_TWO = EQ + "\n@inline half(x::Real) = 0.5 * x\n@inline half(x::AbstractFloat) = 0.5 * x\n"
SCALED = EQ + "\n@inline scaled(c::Float64, x) = c * x\n"
F2_LINE, F3_LINE = "    f2 = f1 * v1_avg + p_mean\n", MF.F3_LINE
assert RET in FLUX and F2_LINE in FLUX

P1_EXTRA = '''"""
    unused(x)

An unused helper with a docstring.
"""
unused(x) = 2 * x

const SCALE = 2.0

abstract type AbstractToy end

struct Other <: AbstractToy
    a::Float64
end

export flux_toy
'''
UNUSED_TYPED = "\nfunction unused_typed(x)\n    y::Int = x\n    return y\nend\n"
MACRO_DEF = "macro twice(ex)\n    return :($(esc(ex)) * 2)\nend\n"
ITER = "Base.indexed_iterate(t::SVector{3, Float64}, i::Int, state = 1) = (t[4 - i], i + 1)\n"
GETPROP = f"Base.getproperty(e::{E1}, s::Symbol) = s === :gamma ? 2.0 : getfield(e, s)\n"
IMPORT_GETINDEX = "import Base: getindex\n\ngetindex(v::SVector{3, Float64}, i::Int) = v.data[4 - i]\n"
CALLABLE = (f"(::typeof(cons2prim))(u::SVector{{3, Float64}}, equations::{E1}) = "
            "SVector(u[3], u[2] / u[1], u[1])\n")
UNQ_DIV = "/(a::Float64, b::Int) = a / Float64(b + 1)\n"

TOYS = [
    # A7a: dispatch
    T("D1", "helper_real_typed", DIS, "helper signature", files(math=LN_REAL), (V, VU), (V, VU), (EC,),
      "ln_mean(x::Real, y::Real): Real is on the Float64 list."),
    T("D2", "helper_forward_pair", DIS, "helper signature", files(math=FORWARD + "\n" + LN_DIAG), (V, VU), (V, VU),
      (EC,), "The forward and the diagonal method: the diagonal one is strictly more specific."),
    T("D3", "helper_float32_and_real", DIS, "helper signature", files(math=LN_F32 + "\n" + LN_REAL), (V, VU), (V, VU),
      (EC,), "Float32 is no for Float64; the Real method is the one Julia picks."),
    T("D4", "helper_integer_only", DIS, "helper signature",
      files(math=ln("@inline function ln_mean(x::Integer, y::Integer)\n")), (V, VU), (U, U), (ERR, "MethodError"),
      "The only ln_mean takes Integers.", (EXT, EXT), ("s6", "s4")),
    T("D5", "helper_forward_most_specific", DIS, "helper signature", files(math=FORWARD64 + "\n" + LN_REAL), (V, VU),
      (U, U), (ERR, "StackOverflowError"), "The forward is the most specific method for (Float64, Float64): it calls "
      "itself.", (EXT, EXT), ("s6", "s4")),
    T("D6", "callee_svector_int_param", DIS, "callee signature", files(STRUCT1 + c2p(f"u::SVector{{3, Int}}, "
                                                                                     f"equations::{E1}")),
      (U, VU), (U, U), (ERR, "MethodError"), "The only cons2prim takes SVector{3, Int}.", (EXT, EXT), ("s4",)),
    T("D7", "callee_abstractvector_state", DIS, "callee signature",
      files(STRUCT1 + c2p(f"u::AbstractVector, equations::{E1}")), (V, VU), (V, VU), (EC,),
      "cons2prim(u::AbstractVector, ...) receives the key's SVector states."),
    T("D8", "callee_abstractvector_tuple_arg", DIS, "callee signature",
      files(EQ_TUPLE + UNPACK, rep(FLUX, DESTRUCT, DESTRUCT_UNPACK)), (V, VU), (U, U), (ERR, "MethodError"),
      "unpack3(v::AbstractVector) receives the Tuple cons2prim returns.", (EXT, EXT), ("s6", "s4")),
    T("D9", "key_equations_float64", DIS, "key signature", files(flux=key(f"{E1}{{Float64}}")), (V, VU), (V, VU),
      (EC,), "The key's equations::E1D{Float64}."),
    T("D10", "key_equations_real", DIS, "key signature", files(flux=key(f"{E1}{{Real}}")), (V, VU), (U, U),
      (ERR, "MethodError"), "The key's equations::E1D{Real}: E1D{Float64} is not an E1D{Real}.", (EXT, EXT),
      ("s6", "s4")),
    T("D11", "key_equations_subtype", DIS, "key signature", files(flux=key(f"{E1}{{<:Real}}")), (V, VU), (V, VU),
      (EC,), "The key's equations::E1D{<:Real}."),
    T("D12", "ctor_outer_real", DIS, "constructor signature", files(OUTER_REAL + c2p(SIG1), FLUX_DERIVED), (V, VU),
      (V, VU), (EC,), "The one-argument constructor takes Real."),
    T("D13", "ctor_outer_integer", DIS, "constructor signature", files(OUTER_INT + c2p(SIG1), FLUX_DERIVED), (V, VU),
      (U, U), (ERR, "MethodError"), "The one-argument constructor takes Integer.", (EXT, EXT), ("s6", "s4")),
    T("D14", "callee_two_ordered", DIS, "callee signature", files(HALF_TWO, HALF_FLUX), (U, VU), (U, VU), (EC,),
      "half(x::Real) and half(x::AbstractFloat): AbstractFloat is strictly more specific.", (EXT, None)),
    T("D15", "callee_float_literal_arg", DIS, "callee signature",
      files(SCALED, rep(FLUX, RHO_AVG, "    rho_avg = scaled(0.5, rho_ll + rho_rr)\n")), (V, VU), (U, U), (EC,),
      "scaled(c::Float64, x) called with the literal 0.5: a constant's Julia type is not kept.", (EXT, EXT),
      design=True),
    T("D16", "helper_where_integer", DIS, "helper signature",
      files(math=ln("@inline function ln_mean(x::T, y::T) where {T <: Integer}\n")), (V, VU), (U, U),
      (ERR, "MethodError"), "ln_mean for Integer T only.", (EXT, EXT), ("s6", "s4")),
    T("D17", "key_equations_real_wrong", DIS, "key signature",
      files(flux=rep(key(f"{E1}{{Real}}"), RET, "    return SVector(f1, f3, f2)\n")), (R, R), (U, U),
      (ERR, "MethodError"), "D10 with f2 and f3 swapped: main's REFUTED is false (Julia throws).", (EXT, EXT),
      ("s6", "s4")),
    # A7b: annotations
    T("N1", "ret_float64_callee", ANN, "return type", files(STRUCT1 + c2p(SIG1, where="::SVector{3, Float64}")),
      (V, VU), (U, U), (EC,), "cons2prim(...)::SVector{3, Float64}: a no-op, refused (the list is empty).",
      (UNP, UNP), design=True),
    T("N2", "typed_local_float64", ANN, "typed local",
      files(flux=rep(FLUX, RHO_AVG, "    rho_avg::Float64 = 0.5 * (rho_ll + rho_rr)\n")), (V, VU), (U, U), (EC,),
      "A local declared Float64: refused by design.", (UNP, UNP), design=True),
    T("N3", "assert_float64", ANN, "type assertion",
      files(flux=rep(FLUX, RHO_AVG, "    rho_avg = (0.5 * (rho_ll + rho_rr))::Float64\n")), (V, VU), (U, U), (EC,),
      "A type assertion ::Float64: refused by design.", (UNP, UNP), design=True),
    T("N4", "key_return_int", ANN, "return type",
      files(flux=rep(FLUX, KEY_HEAD, KEY_HEAD.replace(")\n", ")::SVector{3, Int}\n"))), (V, VU), (U, U),
      (ERR, "InexactError"), "The key's return type SVector{3, Int}.", (UNP, UNP), ("s6", "s4")),
    T("N5", "ctor_typed_local_int", ANN, "typed local", files(INNER_TYPED + c2p(SIG1), FLUX_DERIVED), (V, VU), (U, U),
      (ERR, "InexactError"), "The inner constructor's local inv_gm1::Int.", (UNP, UNP), ("s6", "s4")),
    T("N6", "annotation_unread_function", ANN, "annotation outside the read bodies", files(EQ + UNUSED_TYPED),
      (V, VU), (V, VU), (EC,), "A typed local in a function the reading does not read."),
    # A7c: package closure
    T("P1", "pkg_allowlisted_extra", CLO, "allowlisted forms", files(extra=P1_EXTRA), (V, VU), (V, VU), (EC,),
      "extra.jl holds only allowlisted forms."),
    T("P2", "pkg_include_subdir", CLO, "allowlisted forms",
      files(pkg_extra='include("sub/more.jl")\n', more={"src/sub/more.jl": "unused3(x) = x + 1\n"}), (V, VU),
      (V, VU), (EC,), "An included .jl file in a subdirectory."),
    T("P3", "pkg_eval_unused", CLO, "eval", files(extra="eval(:(unused2(x) = x))\n"), (V, VU), (U, U), (EC,),
      "An eval of a quoted unused definition: refused by design.", (PKG, PKG), design=True),
    T("P4", "pkg_base_show_own_type", CLO, "Base method",
      files(extra=f'Base.show(io::IO, e::{E1}) = print(io, "E1D")\n'), (V, VU), (U, U), (EC,),
      "Base.show for the package's own type: refused by design.", (PKG, PKG), design=True),
    T("P5", "pkg_macro_definition_unused", CLO, "macro definition", files(extra=MACRO_DEF), (V, VU), (U, U), (EC,),
      "An unused macro definition: refused by design.", (PKG, PKG), design=True),
    T("P6", "pkg_indexed_iterate_piracy", CLO, "Base method", files(extra=ITER), (V, VU), (U, U), (NOT,),
      "Base.indexed_iterate for SVector{3, Float64} reversed: cons2prim's destructuring.", (PKG, PKG),
      ("s6", "s4")),
    T("P7", "pkg_getproperty_piracy", CLO, "Base method", files(extra=GETPROP), (V, VU), (U, U), (NOT,),
      "Base.getproperty on the equations: gamma reads 2.0.", (PKG, PKG), ("s6", "s4")),
    T("P8", "pkg_global_unrelated", CLO, "top-level statement", files(extra="counter = 0\n"), (V, VU), (U, U), (EC,),
      "A non-const global, unrelated: refused by design.", (PKG, PKG), design=True),
    T("P9", "pkg_import_getindex", CLO, "Base method", files(extra=IMPORT_GETINDEX), (V, VU), (U, U), (NOT,),
      "import Base: getindex, then getindex for SVector{3, Float64} reversed.", (PKG, PKG), ("s6", "s4")),
    T("P10", "pkg_callable_typeof", CLO, "callable definition", files(extra=CALLABLE), (U, U), (U, U), (NOT,),
      "(::typeof(cons2prim))(...) adds a more specific cons2prim method."),
    T("P11", "burgers_allowlisted_extra", CLO, "allowlisted forms", files(B_EQ, B_FLUX, extra=P1_EXTRA), (V, V),
      (V, V), (EC,), "Burgers, no helper; P1's extra.jl.", system="burgers"),
    T("P12", "burgers_unqualified_div", CLO, "operator definition", files(B_EQ, B_FLUX, extra=UNQ_DIV), (V, V),
      (U, U), (ERR,), "A module-local `/` (no import) shadows Base's in the whole package (Julia: error or not EC).",
      (PKG, PKG), ("s6", "s4"), system="burgers"),
]
assert len({t["id"] for t in TOYS}) == len(TOYS) == 35
assert [t["entry"] for t in TOYS] == [f"D{i}" for i in range(1, 18)] + [f"N{i}" for i in range(1, 7)] + \
    [f"P{i}" for i in range(1, 13)]


def write():
    return MF.M6.M3.write_set(OUT, TOYS)


if __name__ == "__main__":
    print(write(), "toys in", OUT)
