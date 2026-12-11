"""Reader v4, A6 single-method applicability (K1) and the parser's bare declarations (R1): write
benchmark/ec_s4/v4/toys/a6s/<id>/ and its MANIFEST.json.

The toys S1-S12 and their expectations are those of the prereg entry
benchmark/prereg/20261211T223154Z-ec-s4-v4-a6-single-method.md (part 4), written before any reader ran on them and
before the code change: the A6 toys' mini-package (make_toys_a6.py) with the lines the entry names changed.

Manifest fields as for make_toys_a6r2.py: expected (verdicts, reason codes, reader_reason_contains, tags, absent
tags, scope, frozen, a6), "main" (v4+A6 before the change, from the entry), "julia" ({"f", "types", "pick", "load"}).

Usage: uv run python benchmark/ec_s4/v4/make_toys_a6s.py   (rewrites the toy tree; the committed tree must match)
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import make_toys_a6 as M6  # noqa: E402  (builders; nothing is written on import)

OUT = HERE / "toys" / "a6s"
ENTRY = "20261211T223154Z"
RULE = "A6 single-method applicability"
E1, E2 = M6.E1, M6.E2
DU, SV, HM, FR, EP, SS, MM, S_LN = M6.DU, M6.SV, M6.HM, M6.FR, M6.EP, M6.SS, M6.MM, M6.S_LN
EQ, EQ_T1, STRUCT1, STRUCT2, M2D, SIG1, BODY, c2p = M6.EQ, M6.EQ_T1, M6.STRUCT1, M6.STRUCT2, M6.M2D, M6.SIG1, \
    M6.BODY, M6.c2p
FLUX, RHO_AVG, files, J, JC, PICK1, rep = M6.FLUX, M6.RHO_AVG, M6.files, M6.J, M6.JC, M6.PICK1, M6.rep


def T(id_, entry, fs, verdict, reason, why, a6, julia, main, text=None, tags=(), absent=(), scope=None, frozen=None,
      flux=None):
    return {"id": id_, "rule": RULE, "entry": entry, "files": fs,
            "key": {"path": "src/flux.jl", "name": "flux_toy", "system": "euler1d", "direction": "orientation",
                    "reading": "PRIMARY", "claim": "reals"},
            "expected": {"counted": verdict, "counted_reason_code": reason, "reader": verdict,
                         "reader_reason_code": reason, "reader_reason_contains": text, "tags": list(tags),
                         "tags_absent": list(absent), "scope_line": False,
                         "scope_assumptions": None if scope is None else list(scope), "frozen": frozen, "a6": a6},
            "main": main, "julia": dict(julia, load="ok"), "why": why}


def V(id_, entry, fs, why, main, julia=PICK1, picked=False, frozen="VERIFIED"):
    """VERIFIED; [dispatch:unique] and a6 picked only when A6 decides a several-method call (`picked`)."""
    tags = (DU, SV, HM) if picked else (SV, HM)
    absent = (EP, SS, MM, FR) if picked else (DU, EP, SS, MM, FR)
    return T(id_, entry, fs, "VERIFIED", None, why, "picked" if picked else "inactive", julia, main, tags=tags,
             absent=absent, scope=(S_LN,), frozen=frozen)


def U(id_, entry, fs, why, text, main, julia=PICK1, a6="refused", frozen="VERIFIED"):
    return T(id_, entry, fs, "UNKNOWN", "external call", why, a6, julia, main, text=text,
             absent=(DU, SV, FR, EP, SS), frozen=frozen)


SINGLE = "external call: cons2prim (A6: no applicable method shown: the only method "
ERR = J("cons2prim", JC, "error")


def one(sig, where=""):
    return J("cons2prim", JC, f"src/equations.jl|@inline function cons2prim({sig}){where}")


S1_SIG = f"u, equations::{E1}{{Float32}}"
S2_SIG = f"u, equations::{E1}{{RealT}}"
S3_SIG = f"u::AbstractVector{{T}}, equations::{E1}{{T}}"
S4_SIG = "u, equations::T"
S7_SIG = f"u::SVector, equations::{E1}"
WEIGHT = f"@inline weight(k::Integer, equations::{E1}) = 0.5"
VEL = f"@inline velocity(u::SVector, equations::{E1}) = u[2] / u[1]"
BODY_VEL = rep(BODY, "    v1 = rho_v1 / rho\n", "    v1 = velocity(u, equations)\n")
HALF = "@inline half(x::Float64) = 0.5 * x"
DECL2 = "function cons2prim\nend\n\n"
DECL2Q = "function ToyPkg.cons2prim\nend\n\n"
NOT_DET = "(A6: methods not determined: "

TOYS = [
    U("k1_narrowed", "S1", files(STRUCT1 + c2p(S1_SIG)),
      "K1 again (body correct): the only method is for E1D{Float32}; A6: E1D{Float32} matches only for some type "
      "parameters, maybe.", SINGLE + f"cons2prim({S1_SIG})", "VERIFIED", julia=ERR),
    U("k1_bounded_float32", "S2", files(STRUCT1 + c2p(S2_SIG, where=" where {RealT <: Float32}")),
      "The only method's type parameter bounded by Float32: maybe.", SINGLE + f"cons2prim({S2_SIG})", "VERIFIED",
      julia=ERR),
    U("diagonal_where", "S3", files(STRUCT1 + c2p(S3_SIG, where=" where {T}")),
      "The only method has a type variable used twice (diagonal): maybe. Julia applies it when the state's and the "
      "equation's float types agree; the reading fixes neither (over-refusal by the rule).",
      SINGLE + f"cons2prim({S3_SIG})", "VERIFIED", julia=one(S3_SIG, " where {T}")),
    V("bounded_where_applies", "S4", files(STRUCT1 + c2p(S4_SIG, where=f" where {{T <: {E1}}}")),
      "The only method's equations parameter is a variable bounded by E1D: yes, read as before.", "VERIFIED",
      julia=one(S4_SIG, f" where {{T <: {E1}}}")),
    V("abstract_param_applies", "S5", files(EQ + "\n" + WEIGHT + "\n",
                                            rep(FLUX, RHO_AVG, "    rho_avg = weight(1, equations) * (rho_ll + rho_rr)\n")),
      "A single method with an abstract-typed parameter (Integer) called with an integer literal: yes in both phases.",
      "VERIFIED", julia=J("weight", ("Int", E1), f"src/equations.jl|{WEIGHT}")),
    U("unknown_argument_single", "S6", files(STRUCT1 + "\n" + VEL + "\n" + c2p(SIG1, body=BODY_VEL)),
      "One velocity(u::SVector, ...) called with an untyped u: unknown in the scan, maybe.",
      "external call: velocity (A6: no applicable method shown: the only method velocity(u::SVector", "VERIFIED",
      julia=J("velocity", JC, f"src/equations.jl|{VEL}")),
    U("state_typed_single", "S7", files(STRUCT1 + c2p(S7_SIG)),
      "The only cons2prim types its state SVector; the flux's u_ll is untyped, unknown in the scan: maybe "
      "(over-refusal in the scan phase).", SINGLE + f"cons2prim({S7_SIG})", "VERIFIED", julia=one(S7_SIG)),
    U("float64_single", "S8", files(EQ + "\n" + HALF + "\n", rep(FLUX, RHO_AVG, "    rho_avg = half(rho_ll + rho_rr)\n")),
      "One half(x::Float64): the key does not fix the float type, maybe.",
      "external call: half (A6: no applicable method shown: the only method half(x::Float64)", "VERIFIED",
      julia=J("half", ("Float64",), f"src/equations.jl|{HALF}")),
    U("no_method_single", "S9", files(STRUCT1 + STRUCT2 + M2D),
      "Only the 2D method: the frozen resolve finds no method, A6 does not act.", "external call: cons2prim",
      "UNKNOWN", julia=ERR, a6="inactive", frozen="UNKNOWN"),
    V("two_line_declaration_single", "S10", files(DECL2 + EQ),
      "R1's source: a two-line forward declaration and one method; the parser records the declaration, count 1.",
      "UNKNOWN"),
    V("two_line_declaration_two_methods", "S11", files(DECL2 + EQ_T1),
      "The two-line declaration in front of T1: two methods, A6 picks the E1D one.", "UNKNOWN", picked=True),
    U("two_line_declaration_qualified", "S12", files(DECL2Q + EQ_T1),
      "A qualified two-line declaration still fails c2.",
      NOT_DET + "(c2) a definition of cons2prim the reader did not index at src/equations.jl:1 (qualified)", "UNKNOWN"),
]
assert [t["entry"] for t in TOYS] == [f"S{i}" for i in range(1, 13)]


def write():
    return M6.M3.write_set(OUT, TOYS)


if __name__ == "__main__":
    print(write(), "toys in", OUT)
