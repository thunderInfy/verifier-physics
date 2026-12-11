"""Reader v4, A6 [dispatch:unique] mutation round 2: write benchmark/ec_s4/v4/toys/a6r2/<id>/ and its MANIFEST.json.

The toys R1-R16 and their expectations are those of the prereg entry
benchmark/prereg/20261211T204516Z-ec-s4-v4-a6-mutation-round-2.md, written before any reader or mutant ran on them:
one toy per survivor of the first A6 mutation round (out/a6/A6_MUTATION.md), built from the A6 toys' mini-package
(make_toys_a6.py) with the lines the entry names changed.

Manifest fields as for make_toys_a6.py, plus: expected["reader_reason_contains"] (a substring the reader's reason must
contain; checked by run_toys_a6r2.checks), "kills" (the round-1 survivor the toy is aimed at) and julia["load"]
("ok", or "error" for the one toy Julia cannot load).

Usage: uv run python benchmark/ec_s4/v4/make_toys_a6r2.py   (rewrites the toy tree; the committed tree must match)
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import make_toys_a6 as M6  # noqa: E402  (builders; nothing is written on import)

OUT = HERE / "toys" / "a6r2"
RULE = "A6 [dispatch:unique] mutation round 2"
E1, E2 = M6.E1, M6.E2
DU, SV, HM, FR, EP, SS, MM, S_LN = M6.DU, M6.SV, M6.HM, M6.FR, M6.EP, M6.SS, M6.MM, M6.S_LN
EQ, EQ_T1, STRUCT1, STRUCT2, M2D, SIG1, BODY, c2p = M6.EQ, M6.EQ_T1, M6.STRUCT1, M6.STRUCT2, M6.M2D, M6.SIG1, \
    M6.BODY, M6.c2p
FLUX, RHO_AVG, files, J, JC, PICK1, rep = M6.FLUX, M6.RHO_AVG, M6.files, M6.J, M6.JC, M6.PICK1, M6.rep
ASWE = "abstract type AbstractShallowWaterEquations end\n"


def T(id_, entry, kills, fs, verdict, reason, why, a6, julia, text=None, tags=(), absent=(), scope=None,
      frozen=None, counted=None, counted_reason=None, load="ok"):
    """reader = `verdict` (`reason`); counted = reader unless `counted` is given (the tripwire fires first)."""
    return {"id": id_, "rule": RULE, "entry": entry, "kills": kills, "files": fs,
            "key": {"path": "src/flux.jl", "name": "flux_toy", "system": "euler1d", "direction": "orientation",
                    "reading": "PRIMARY", "claim": "reals"},
            "expected": {"counted": counted or verdict,
                         "counted_reason_code": counted_reason if counted else reason,
                         "reader": verdict, "reader_reason_code": reason, "reader_reason_contains": text,
                         "tags": list(tags), "tags_absent": list(absent), "scope_line": False,
                         "scope_assumptions": None if scope is None else list(scope), "frozen": frozen, "a6": a6},
            "julia": dict(julia, load=load), "why": why}


def V(id_, entry, kills, fs, why, julia=PICK1, frozen=None):
    return T(id_, entry, kills, fs, "VERIFIED", None, why, "picked", julia, tags=(DU, SV, HM),
             absent=(EP, SS, MM, FR), scope=(S_LN,), frozen=frozen)


def U(id_, entry, kills, fs, why, text, julia=PICK1, a6="refused", frozen=None, **kw):
    return T(id_, entry, kills, fs, "UNKNOWN", "external call", why, a6, julia, text=text,
             absent=(DU, SV, FR, EP, SS), frozen=frozen, **kw)


NOT_DET = "(A6: methods not determined: "
EQ_R2 = EQ + STRUCT2 + M2D.replace(f"@inline function cons2prim(u, equations::{E2})",
                                   f"@inline function ToyPkg.cons2prim(u, equations::{E2})")
assert EQ_R2.count("ToyPkg.cons2prim") == 1
EXTRA_R3 = f"""function prim_definition(name)
    return quote
        $name(u, equations::{E2}) = SVector(u[1], u[2], u[3])
    end
end
"""
EQ_R8 = EQ + STRUCT2 + f"\n@inline cons2prim(u::$T, equations::{E2}) = SVector(u[1], u[2], u[3])\n"
EQ_R10 = STRUCT1 + STRUCT2 + M2D + c2p("u::T, equations::T", where=" where {T}")
KIN = (f"\n@inline kinetic(v::AbstractFloat, equations::{E1}) = 0.5 * v^2\n"
       f"@inline kinetic(v::AbstractFloat, equations::{E2}) = v^2\n"
       f"@inline kinetic_of(v::Float64, equations::{E1}) = kinetic(v, equations)\n")
FLUX_R11 = rep(FLUX, "    specific_kin_ll = 0.5 * v1_ll^2\n", "    specific_kin_ll = kinetic_of(v1_ll, equations)\n",
               "    specific_kin_rr = 0.5 * v1_rr^2\n", "    specific_kin_rr = kinetic_of(v1_rr, equations)\n")
VEL = (f"\n@inline velocity(u::SVector, equations::{E1}) = u[2] / u[1]\n"
       f"@inline velocity(u::SVector, equations::{E2}) = u[3] / u[1]\n")
BODY_VEL = rep(BODY, "    v1 = rho_v1 / rho\n", "    v1 = velocity(u, equations)\n")
EQ_R12 = STRUCT1 + STRUCT2 + VEL + c2p(SIG1, body=BODY_VEL)
EQ_R13 = STRUCT1 + STRUCT2 + VEL + c2p(f"u::AbstractVector, equations::{E1}", body=BODY_VEL)
EQ_R15 = STRUCT1 + "\n" + ASWE + STRUCT2 + M2D + c2p("u, equations::AbstractShallowWaterEquations", True)
VEL_PICK = J("velocity", JC, f"src/equations.jl|@inline velocity(u::SVector, equations::{E1}) = u[2] / u[1]")
AMB1, AMB2 = "(ambiguous dispatch: 1 method may apply: ", "(ambiguous dispatch: 2 methods may apply: "

TOYS = [
    U("two_line_declaration", "R1", "c2_unindexed_off", files("function cons2prim\nend\n\n" + EQ),
      "A forward declaration over two lines (C3 decl_ok_long): an unindexed definition for A6, c2 fails; the "
      "over-refusal STEP2_A6.md reports, pinned.",
      f"external call: cons2prim {NOT_DET}(c2) a definition of cons2prim the reader did not index at "
      "src/equations.jl:1", frozen="VERIFIED"),
    U("qualified_definition", "R2", "c2_qualified_off", files(EQ_R2),
      "The 2D method qualified by the package's own module: indexed, but c2 refuses a qualified definition.",
      f"{NOT_DET}(c2) a qualified definition of cons2prim at src/equations.jl:"),
    U("interpolated_quote", "R3", "c2_interpolated_off", files(EQ_T1, extra=EXTRA_R3),
      "An interpolated definition inside a quote that is never evaluated: '$' for every name, c2 fails; the frozen "
      "A2 tripwire never discharges '$'.",
      f"{NOT_DET}(c2) a definition the reader cannot name (interpolated) at src/extra.jl:",
      counted="UNKNOWN", counted_reason="package-level overload"),
    U("macro_definition", "R4", "c3_off", files(EQ_T1, extra="macro toy_identity(ex)\n    return esc(ex)\nend\n"),
      "A macro definition, never called: only c3 fails.", f"{NOT_DET}(c3) a macro definition at src/extra.jl:1"),
    U("eval_other_name", "R5", "c4_off", files(EQ_T1, extra="@eval toy_unused(x) = x\n"),
      "@eval of another name: only c4 fails.", f"{NOT_DET}(c4) eval at src/extra.jl:1"),
    U("macro_call_names", "R6", "c5_off", files(EQ_T1, extra="@assert cons2prim isa Function\n"),
      "A non-annotation macro call naming cons2prim, no eval: only c5 fails.",
      f"{NOT_DET}(c5) @assert names cons2prim at src/extra.jl:1"),
    V("one_line_declaration", "R7", "bare_declaration_counted", files("function cons2prim end\n\n" + EQ_T1),
      "T1 after a one-line forward declaration (amendment 20261211T110315Z): not a method.", frozen="VERIFIED"),
    U("interpolated_signature", "R8", "macro_made_trusted", files(EQ_R8),
      "The 2D method with `$T` in a signature at top level: indexed, macro-made ('interpolated signature'), so "
      "maybe. Julia cannot load this file.", AMB2, julia=J("cons2prim", JC, "error"), load="error"),
    V("bounded_variable_disjoint", "R9", "bounded_var_yes",
      files(ASWE + "\n" + EQ_T1 + c2p("u, equations::T", True, where=" where {T <: AbstractShallowWaterEquations}")),
      "A parameter typed by a type variable bounded by an unrelated abstract type: no.", frozen="VERIFIED"),
    U("diagonal_variable", "R10", "diagonal_ignored", files(EQ_R10),
      "(u::T, equations::T) where {T} and the 2D method, no E1D method: Julia has no method; the frozen resolve "
      "reads the diagonal method.", AMB1, julia=J("cons2prim", JC, "error"), frozen="VERIFIED"),
    U("float_specific_declared", "R11", "float_specific_yes", files(EQ_T1 + KIN, FLUX_R11),
      "kinetic(v::AbstractFloat, ...) for E1D and E2D called with v declared Float64: maybe for A6.",
      "external call: kinetic " + AMB1,
      julia=J("kinetic", ("Float64", E1),
              f"src/equations.jl|@inline kinetic(v::AbstractFloat, equations::{E1}) = 0.5 * v^2"),
      frozen="VERIFIED"),
    U("unknown_argument", "R12", "unknown_arg_yes", files(EQ_R12),
      "velocity(u::SVector, ...) for E1D and E2D called with an untyped u in the scan: maybe.",
      "external call: velocity " + AMB1, julia=VEL_PICK, frozen="VERIFIED"),
    U("abstract_declared_below", "R13", "subtype_param_yes", files(EQ_R13),
      "As R12 with u declared AbstractVector: SVector below it, maybe.",
      "external call: velocity " + AMB1, julia=VEL_PICK, frozen="UNKNOWN"),
    U("unknown_supertype_chain", "R14", "unknown_chain_disjoint", files(EQ + c2p("u, equations::AbstractDict", True)),
      "A method on AbstractDict, a type outside A6's table: maybe beside the E1D method.", AMB2,
      frozen="VERIFIED"),
    U("no_method", "R15", "no_method_frozen", files(EQ_R15),
      "Methods for E2D and AbstractShallowWaterEquations only: every method no.",
      "external call: cons2prim (A6: no method applies)", julia=J("cons2prim", JC, "error"), frozen="UNKNOWN"),
    U("picked_then_unknown", "R16", "tag_on_unknown",
      files(EQ_T1, rep(FLUX, RHO_AVG, "    rho_avg = toy_external_avg(rho_ll, rho_rr)\n")),
      "A6 picks cons2prim; the verdict is UNKNOWN for a call of a name defined nowhere: no tag.",
      "external call: toy_external_avg", a6="picked", frozen="UNKNOWN"),
]


def write():
    return M6.M3.write_set(OUT, TOYS)


if __name__ == "__main__":
    print(write(), "toys in", OUT)
