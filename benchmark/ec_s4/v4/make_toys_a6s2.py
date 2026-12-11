"""Reader v4, A6 single-method amendment 20261211T230653Z: write benchmark/ec_s4/v4/toys/a6s2/<id>/ and its
MANIFEST.json: S13 (kills subtype_param_yes) and S14 (kills single_no_as_yes), with the expectations of the entry.

Usage: uv run python benchmark/ec_s4/v4/make_toys_a6s2.py   (rewrites the toy tree; the committed tree must match)
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import make_toys_a6s as MS  # noqa: E402  (builders; nothing is written on import)

M6 = MS.M6
OUT = HERE / "toys" / "a6s2"
E1 = M6.E1
SV_SIG1 = f"u::SVector, equations::{E1}"
EQ_S13 = (M6.STRUCT1 + M6.c2p(SV_SIG1) + M6.STRUCT2
          + M6.M2D.replace("cons2prim(u, equations::", "cons2prim(u::SVector, equations::"))
assert EQ_S13.count("u::SVector") == 2
FLUX_S13 = M6.FLUX.replace(M6.KEY_HEAD, "@inline function flux_toy(u_ll::AbstractVector, u_rr::AbstractVector, "
                                        f"orientation::Integer, equations::{E1})\n")
assert FLUX_S13 != M6.FLUX
AXIS = "@inline axis_weight(o::OrientationKind) = 0.5"
EQ_S14 = M6.EQ + f"\nabstract type OrientationKind end\nabstract type Integer <: OrientationKind end\n{AXIS}\n"
FLUX_S14 = M6.rep(M6.FLUX, M6.RHO_AVG, "    rho_avg = axis_weight(orientation) * (rho_ll + rho_rr)\n")


def tag(t, kills):
    t["kills"] = kills
    t["rule"] = "A6 single-method amendment 20261211T230653Z"
    return t


TOYS = [
    tag(MS.U("key_abstract_state", "S13", M6.files(EQ_S13, FLUX_S13),
             "The key declares its states AbstractVector; cons2prim(u::SVector, ...) for E1D and E2D: in the scan "
             "SVector is below AbstractVector, maybe (over-refusal).",
             f"external call: cons2prim (ambiguous dispatch: 1 method may apply: cons2prim(u::SVector", "UNKNOWN",
             julia=M6.J("cons2prim", M6.JC, f"src/equations.jl|@inline function cons2prim({SV_SIG1})"),
             frozen="UNKNOWN"), "subtype_param_yes"),
    tag(MS.U("shadowed_tabled_name", "S14", M6.files(EQ_S14, FLUX_S14),
             "The package's own `abstract type Integer <: OrientationKind`: the frozen resolve follows the source, "
             "A6's chain reads Integer from its table and says no.",
             "external call: axis_weight (A6: no applicable method shown: the only method axis_weight(o::OrientationKind)",
             "UNKNOWN", julia=M6.J("axis_weight", ("Int",), "error"), frozen="UNKNOWN"), "single_no_as_yes"),
]


def write():
    return M6.M3.write_set(OUT, TOYS)


if __name__ == "__main__":
    print(write(), "toys in", OUT)
