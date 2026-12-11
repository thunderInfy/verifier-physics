"""Reader v4, STEP 1, A6 [dispatch:unique]: write benchmark/ec_s4/v4/toys/a6/<id>/ and its MANIFEST.json.

The toys and their expected verdicts are those of the prereg entry
benchmark/prereg/20261211T105456Z-ec-s4-v4-step1-entry-a6.md (T1-T14, M1-M18, K1), written before A6 ran on any of
them. They are the A2 mini-package (make_toys_a2.py) with the lines the entry names changed, written from the
descriptions in benchmark/ec_s4/score14/UNKNOWN_REASONS.md (several matching methods, Val-type orientation dispatch,
half(Float64) beside half(Real), key method not found uniquely), not from batch D's text or its run-14 output.

Manifest fields as for A3 (make_toys_a3.T), plus "a6": A6's expected state (inactive / picked / refused) and "julia":
the dispatched call the entry names, {"f", "types" (reader types; "=X" a raw Julia type), "pick" ("<file>|<text
of the method's first line>", or "error")}: what Julia's which() is expected to give with the key's types.

Usage: uv run python benchmark/ec_s4/v4/make_toys_a6.py   (rewrites the toy tree; the committed tree must match)
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import make_toys_a2 as MT  # noqa: E402  (builders; nothing is written on import)
import make_toys_a3 as M3  # noqa: E402

OUT = HERE / "toys" / "a6"
ENTRY = "20261211T105456Z"
RULE = "A6 [dispatch:unique]"
DU = "dispatch:unique"
SV, FR, MM, HM, S_LN = MT.SV, MT.FR, MT.MM, MT.HM, MT.S_LN
EP, SS = M3.EP, M3.SS
rep = M3.rep

E1 = "CompressibleEulerEquations1D"
E2 = "CompressibleEulerEquations2D"
STRUCT1 = f"struct {E1}{{RealT <: Real}}\n    gamma::RealT\nend\n"
STRUCT2 = f"\nstruct {E2}{{RealT <: Real}}\n    gamma::RealT\nend\n"
BODY = """    rho, rho_v1, rho_e = u
    v1 = rho_v1 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)
"""
RET_OK = "    return SVector(rho, v1, p)\n"
RET_SWAP = "    return SVector(p, v1, rho)\n"
M2D = f"""
@inline function cons2prim(u, equations::{E2})
    rho, rho_v1, rho_v2, rho_e = u
    v1 = rho_v1 / rho
    v2 = rho_v2 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * (rho_v1 * v1 + rho_v2 * v2))
    return SVector(rho, v1, v2, p)
end
"""


def c2p(sig, swapped=False, where="", body=BODY):
    return f"\n@inline function cons2prim({sig}){where}\n{body}{RET_SWAP if swapped else RET_OK}end\n"


SIG1 = f"u, equations::{E1}"
EQ = STRUCT1 + c2p(SIG1)            # the A2 mini-package's equations.jl, as written there
assert EQ.strip() == MT.EQUATIONS.replace("{PRIM}", "SVector(rho, v1, p)").strip()
EQ_T1 = EQ + STRUCT2 + M2D

FLUX = MT.flux()
RHO_AVG = "    rho_avg = 0.5 * (rho_ll + rho_rr)\n"
KEY_HEAD = f"@inline function flux_toy(u_ll, u_rr, orientation::Integer, equations::{E1})\n"


def files(eq, flux=None, **kw):
    fs = MT.files(flux, **kw)
    fs["src/equations.jl"] = eq
    return fs


def T(id_, entry, fs, verdict, reason, why, a6, julia, tags=(), absent=(), scope=None, frozen=None,
      reading="PRIMARY", claim="reals"):
    return {"id": id_, "rule": RULE, "entry": entry, "files": fs,
            "key": {"path": "src/flux.jl", "name": "flux_toy", "system": "euler1d", "direction": "orientation",
                    "reading": reading, "claim": claim},
            "expected": {"counted": verdict, "counted_reason_code": reason, "reader": verdict,
                         "reader_reason_code": reason, "tags": list(tags), "tags_absent": list(absent),
                         "scope_line": False, "scope_assumptions": None if scope is None else list(scope),
                         "frozen": frozen, "a6": a6},
            "julia": julia, "why": why}


def J(f, types, pick):
    return {"f": f, "types": list(types), "pick": pick}


JC = ("SVector", E1)
PICK1 = J("cons2prim", JC, f"src/equations.jl|@inline function cons2prim({SIG1})")


def V(id_, entry, fs, why, julia=PICK1, tags=(), verdict="VERIFIED", frozen="VERIFIED", **kw):
    extra = tuple(tags)
    absent = tuple(x for x in (EP, SS, MM, FR) if x not in extra)
    return T(id_, entry, fs, verdict, None, why, "picked", julia, tags=(DU, SV, HM) + extra, absent=absent,
             scope=(S_LN,), frozen=frozen, **kw)


def U(id_, entry, fs, why, julia, reason="external call", a6="refused", frozen=None, **kw):
    return T(id_, entry, fs, "UNKNOWN", reason, why, a6, julia, absent=(DU, SV, FR, EP, SS), frozen=frozen, **kw)


ABS = "abstract type AbstractEulerEquations end\nabstract type AbstractShallowWaterEquations end\n\n"
EQ_T6 = (ABS + STRUCT1.replace("{RealT <: Real}\n", "{RealT <: Real} <: AbstractEulerEquations\n")
         + c2p("u, equations::AbstractEulerEquations") + c2p("u, equations::AbstractShallowWaterEquations", True))
P1 = "    p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)\n"
EQ_T8 = (STRUCT1 + c2p(SIG1, body=BODY.replace(P1, "    p = pressure(rho, rho_v1, rho_e, equations)\n"))
         + STRUCT2
         + f"\n@inline pressure(rho, rho_v1, rho_e, equations::{E1}) = (equations.gamma - 1) * "
           "(rho_e - 0.5 * rho_v1^2 / rho)\n"
         + f"@inline pressure(rho, rho_v1, rho_e, equations::{E2}) = 2 * (equations.gamma - 1) * "
           "(rho_e - 0.5 * rho_v1^2 / rho)\n")
EQ_T9 = (EQ + STRUCT2 + f"\n@inline weight(k::Int64, equations::{E1}) = 0.5\n"
         f"@inline weight(k::Int64, equations::{E2}) = 0.25\n")
EQ_M3 = EQ + "\n@inline half(x::Float64) = 0.5 * x\n@inline half(x::Real) = 0.5 * x\n"
EXT_M9 = f"""module ToyExt

using ToyPkg
using StaticArrays

@inline function ToyPkg.cons2prim(u::SVector, equations::ToyPkg.{E1})
{BODY}{RET_SWAP}end

end # module
"""
EXTRA_M10 = """macro swapped_prim(T)
    return esc(quote
        @inline function cons2prim(u, equations::$T)
            rho, rho_v1, rho_e = u
            v1 = rho_v1 / rho
            p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)
            return SVector(p, v1, rho)
        end
    end)
end

@swapped_prim CompressibleEulerEquations1D
"""
EXTRA_M11 = STRUCT2.lstrip() + f"\n@eval cons2prim(u, equations::{E2}) = SVector(u[1], u[2], u[3])\n"
EQ_M13 = (STRUCT1
          + f"\n@inline velocity(u::SVector, equations::{E1}) = u[2] / u[1]\n"
          + f"@inline velocity(u::AbstractVector, equations::{E1}) = u[1] / u[2]\n"
          + c2p(f"u::AbstractVector, equations::{E1}",
                body=BODY.replace("    v1 = rho_v1 / rho\n", "    v1 = velocity(u, equations)\n")))
EQ_M14 = ("abstract type AbstractEulerEquations{NDIMS} end\n\n"
          + STRUCT1.replace("{RealT <: Real}\n", "{RealT <: Real} <: AbstractEulerEquations{1}\n")
          + STRUCT2.replace("{RealT <: Real}\n", "{RealT <: Real} <: AbstractEulerEquations{2}\n")
          + c2p("u, equations::AbstractEulerEquations{1}") + c2p("u, equations::AbstractEulerEquations{2}", True))
VAL_KEY = (f"@inline flux_toy(u_ll, u_rr, orientation::Integer, equations::{E1}) = "
           "flux_toy(u_ll, u_rr, Val(orientation), equations)\n\n")
FLUX_M15 = VAL_KEY + rep(FLUX, KEY_HEAD, f"@inline function flux_toy(u_ll, u_rr, ::Val{{1}}, equations::{E1})\n")
FLUX_M17 = FLUX + "\n" + FLUX.replace(KEY_HEAD, KEY_HEAD.replace(E1, E2))

TOYS = [
    V("two_dims", "T1", files(EQ_T1), "cons2prim for E1D and E2D; only the E1D method applies."),
    V("two_dims_swapped_1d", "T2", files(STRUCT1 + c2p(SIG1, True) + STRUCT2 + M2D),
      "The E1D method returns (p, v1, rho); the E2D method is not picked.", verdict="REFUTED", frozen="REFUTED"),
    V("other_dimension_swapped", "T3", files(EQ + STRUCT2 + c2p(f"u, equations::{E2}", True)),
      "Plan mutant: right family, other dimension, swapped body; not picked."),
    V("split_files", "T4", files(EQ, extra=STRUCT2.lstrip() + M2D),
      "The E2D struct and method in src/extra.jl."),
    V("other_arity", "T5", files(EQ + c2p(f"u, scale, equations::{E1}", True)),
      "A three-argument method beside the two-argument one."),
    V("sibling_abstract", "T6", files(EQ_T6),
      "A method on the struct's abstract parent beside one on an unrelated abstract type.",
      julia=J("cons2prim", JC, "src/equations.jl|@inline function cons2prim(u, equations::AbstractEulerEquations)")),
    V("free_type_parameter", "T7",
      files(STRUCT1 + c2p(f"u, equations::{E1}{{RealT}}", where=" where {RealT}") + STRUCT2 + M2D),
      "E1D{RealT} where {RealT}: an unbounded type variable used once.",
      julia=J("cons2prim", JC, f"src/equations.jl|@inline function cons2prim(u, equations::{E1}{{RealT}}) "
                               "where {RealT}")),
    V("scalar_helper", "T8", files(EQ_T8), "pressure(..., equations) for E1D and E2D, called in cons2prim.",
      julia=J("pressure", ("Float64", "Float64", "Float64", E1),
              f"src/equations.jl|@inline pressure(rho, rho_v1, rho_e, equations::{E1}) = (equations.gamma - 1) * "
              "(rho_e - 0.5 * rho_v1^2 / rho)")),
    V("int_literal_int64", "T9", files(EQ_T9, rep(FLUX, RHO_AVG, "    rho_avg = weight(1, equations) * (rho_ll + "
                                                               "rho_rr)\n")),
      "weight(k::Int64, ...) called with the literal 1: Int is Int64.", frozen="UNKNOWN",
      julia=J("weight", ("Int", E1), f"src/equations.jl|@inline weight(k::Int64, equations::{E1}) = 0.5")),
    V("muladd", "T10", files(MT.wrap(EQ_T1), using=M3.MUL), "File-level @muladd around the T1 equations.jl.",
      tags=(MM,), frozen="UNKNOWN",
      julia=J("cons2prim", JC, f"src/equations.jl|@inline function cons2prim({SIG1})")),
    V("evalpoly", "T11", files(EQ_T1, M3.FLUX_T1), "T1 with the A3 toy T1 flux.", tags=(EP,), frozen="UNKNOWN"),
    V("reading_s", "T12", files(EQ_T1), "T1 under reading S.", reading="S"),
    V("fragment", "T13", files(EQ_T1, fragment=True), "T1 with no src/ToyPkg.jl.", tags=(FR,)),
    V("float_claim", "T14", files(EQ_T1), "T1 with claim float: A6 has no G0 clause.", claim="float"),
    U("two_applicable", "M1", files(EQ + c2p(f"u::AbstractVector, equations::{E1}")),
      "Plan mutant: two applicable methods, one more specific.", frozen="VERIFIED",
      julia=J("cons2prim", JC, f"src/equations.jl|@inline function cons2prim(u::AbstractVector, equations::{E1})")),
    U("untyped_fallback", "M2", files(EQ + c2p("u, equations", True)),
      "An untyped fallback beside the typed method.", PICK1, frozen="VERIFIED"),
    U("float_specialised", "M3", files(EQ_M3, rep(FLUX, RHO_AVG, "    rho_avg = half(rho_ll + rho_rr)\n")),
      "Plan mutant: half(Float64) beside half(Real); R2's reason, no allowance.",
      J("half", ("Float64",), "src/equations.jl|@inline half(x::Float64) = 0.5 * x"),
      reason="type-specialised dispatch", a6="inactive", frozen="UNKNOWN"),
    U("narrowed_type_parameter", "M4",
      files(STRUCT1 + c2p(f"u, equations::{E1}{{Float32}}", True) + c2p("u, equations")),
      "Plan mutant: E1D{Float32} matches only after the type parameter is narrowed.",
      J("cons2prim", JC, "src/equations.jl|@inline function cons2prim(u, equations)"), frozen="REFUTED"),
    U("bounded_type_parameter", "M5",
      files(STRUCT1 + c2p(f"u, equations::{E1}{{RealT}}", where=" where {RealT <: AbstractFloat}") + STRUCT2 + M2D),
      "A bounded type variable inside braces: an over-refusal.",
      J("cons2prim", JC, f"src/equations.jl|@inline function cons2prim(u, equations::{E1}{{RealT}}) where "
                         "{RealT <: AbstractFloat}"), frozen="VERIFIED"),
    U("default_argument", "M6", files(EQ + c2p(f"u, equations::{E1}, scale = 1", True)),
      "A default-argument method replaces cons2prim(u, ::E1D) in Julia.",
      J("cons2prim", JC, f"src/equations.jl|@inline function cons2prim(u, equations::{E1}, scale = 1)"),
      frozen="VERIFIED"),
    U("vararg", "M7", files(EQ + c2p(f"u, equations::{E1}, rest...", True)),
      "A vararg method also applies: an over-refusal.", PICK1, frozen="VERIFIED"),
    U("keyword_method", "M8", files(STRUCT1 + c2p(f"u, equations::{E1}; scale = 1") + STRUCT2 + M2D),
      "The one applicable method has a keyword parameter: not read.",
      J("cons2prim", JC, f"src/equations.jl|@inline function cons2prim(u, equations::{E1}; scale = 1)"),
      frozen="UNKNOWN"),
    U("ext_method", "M9", files(EQ, ext={"ext/ToyExt.jl": EXT_M9}), "A method in ext/.",
      J("cons2prim", JC, f"ext/ToyExt.jl|@inline function ToyPkg.cons2prim(u::SVector, equations::ToyPkg.{E1})"),
      frozen="VERIFIED"),
    U("macro_method", "M10", files(EQ, extra=EXTRA_M10), "A method defined by a source macro.",
      J("cons2prim", JC, "src/extra.jl|        @inline function cons2prim(u, equations::$T)")),
    U("eval_method", "M11", files(EQ, extra=EXTRA_M11), "A method defined under @eval.", PICK1),
    U("julia_ambiguous", "M12", files(EQ + c2p("u::AbstractVector, equations", True)),
      "Two methods neither more specific: ambiguous in Julia.", J("cons2prim", JC, "error"), frozen="UNKNOWN"),
    U("abstract_declared_argument", "M13", files(EQ_M13), "velocity(u::SVector) beside velocity(u::AbstractVector), "
      "called with a parameter declared AbstractVector.",
      J("velocity", JC, f"src/equations.jl|@inline velocity(u::SVector, equations::{E1}) = u[2] / u[1]")),
    U("dimension_in_type_parameter", "M14", files(EQ_M14), "Dimension as a supertype parameter: an over-refusal.",
      J("cons2prim", JC, "src/equations.jl|@inline function cons2prim(u, equations::AbstractEulerEquations{1})"),
      frozen="UNKNOWN"),
    U("val_orientation", "M15", files(EQ, FLUX_M15), "Run-14 idiom: the Integer method forwards to a Val method.",
      J("flux_toy", ("SVector", "SVector", "=Val{1}", E1),
        f"src/flux.jl|@inline function flux_toy(u_ll, u_rr, ::Val{{1}}, equations::{E1})"), frozen="UNKNOWN"),
    U("imported_name", "M16", files(EQ_T1, using="using StaticArrays\nimport OtherPkg: cons2prim"),
      "The name is imported from another package.", PICK1),
    U("key_name_several", "M17", files(EQ + STRUCT2, FLUX_M17), "Key 15 shape: two key methods by name.",
      J("flux_toy", ("SVector", "SVector", "Int", E1), f"src/flux.jl|{KEY_HEAD.rstrip()}"),
      reason="unparsed", a6="inactive", frozen="UNKNOWN"),
    U("same_signature_two_files", "M18", files(EQ, extra=c2p(SIG1, True).lstrip()),
      "cons2prim(u, ::E1D) redefined in src/extra.jl.",
      J("cons2prim", JC, f"src/extra.jl|@inline function cons2prim({SIG1})"), frozen="UNKNOWN"),
    T("single_method_narrowed", "K1", files(STRUCT1 + c2p(f"u, equations::{E1}{{Float32}}")), "VERIFIED", None,
      "Known gap outside A6's scope: one method, which Julia does not apply to E1D{Float64}.", "inactive",
      J("cons2prim", JC, "error"), tags=(SV, HM), absent=(DU, FR, EP, SS), scope=(S_LN,), frozen="VERIFIED"),
]


def write():
    return M3.write_set(OUT, TOYS)


if __name__ == "__main__":
    print(write(), "toys in", OUT)
