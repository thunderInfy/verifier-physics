"""Reader v4, STEP 1, A5 [parse:namedtuple]: write benchmark/ec_s4/v4/toys/a5/<id>/src/*.jl and MANIFEST.json.

The toys and their expected verdicts are those of the prereg entry
benchmark/prereg/20261211T030746Z-ec-s4-v4-step1-entry-a5.md (T1-T9, M1-M14), written before the v4 code ran on any
of them. They are written from the description of the run-14 parse gap in benchmark/ec_s4/score14/UNKNOWN_REASONS.md
("NamedTuple primitive state with field access"), not from batch D's text or its run-14 output.

Every toy is its own mini-package (src/ only). The key is always `flux_toy` in src/flux.jl, Euler 1D, orientation,
PRIMARY reading. "counted" is the verdict after the A3' tripwire (tripwire_v4.py) and the v4 reader; "reader" the v4
reader alone; "frozen" the frozen reader alone (expected UNKNOWN on every toy). "tags" must be a subset of the counted
tags; "scope_assumptions" (V / R toys) the exact assumption lines of the counted verdict text.

Usage: uv run python benchmark/ec_s4/v4/make_toys_a5.py   (rewrites the toy tree; the committed tree must match)
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "toys" / "a5"

STRUCT = """struct CompressibleEulerEquations1D{RealT <: Real}
    gamma::RealT
end
"""

# the A3' toy log mean (make_toys.py LN_MEAN): a series branch near x = y, the exact formula otherwise
LN_MEAN = """@inline function ln_mean(x, y)
    z = (x - y) / (x + y)
    u = z * z
    if u < 1.0e-6
        return (x + y) / (2 + 2 * u / 3 + 2 * u * u / 5)
    end
    return (x - y) / log(x / y)
end
"""

CONS2PRIM = """@inline function cons2prim(u, equations::CompressibleEulerEquations1D)
    rho, rho_v1, rho_e = u
    v1 = rho_v1 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)
    return SVector(rho, v1, p)
end
"""

# primitive state as a NamedTuple; {EXTRA} is a line before the return, {RET} the returned NamedTuple
PRIM = """@inline function primitive_state(u, equations::CompressibleEulerEquations1D)
    rho, rho_v1, rho_e = u
    v1 = rho_v1 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)
{EXTRA}    return {RET}
end
"""

RET_EXPLICIT = "(rho = rho, v1 = v1, p = p)"
RET_SHORT = "(; rho, v1, p)"


def prim(ret=RET_EXPLICIT, extra=""):
    return PRIM.replace("{RET}", ret).replace("{EXTRA}", extra)


# the A3' Chandrashekar-type toy flux (EC for the Euler pair); {UNPACK} sets rho_ll, v1_ll, p_ll, rho_rr, v1_rr, p_rr
FLUX = """@inline function flux_toy(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D)
{UNPACK}    beta_ll = 0.5 * rho_ll / p_ll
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
    {RETURN}
end
"""


def ind(*lines):
    return "".join(f"    {x}\n" for x in lines)


FIELDS = ind("prim_ll = primitive_state(u_ll, equations)", "prim_rr = primitive_state(u_rr, equations)",
             "rho_ll = prim_ll.rho", "v1_ll = prim_ll.v1", "p_ll = prim_ll.p",
             "rho_rr = prim_rr.rho", "v1_rr = prim_rr.v1", "p_rr = prim_rr.p")


def destructure(lhs="(; rho, v1, p)", rhs="primitive_state"):
    return ind(f"{lhs} = {rhs}(u_ll, equations)", "rho_ll = rho", "v1_ll = v1", "p_ll = p",
               f"{lhs} = {rhs}(u_rr, equations)", "rho_rr = rho", "v1_rr = v1", "p_rr = p")


POSITIONAL = ind("rho_ll, v1_ll, p_ll = primitive_state(u_ll, equations)",
                 "rho_rr, v1_rr, p_rr = primitive_state(u_rr, equations)")

INV_GM1 = "1 / (equations.gamma - 1)"
RETURN = "return SVector(f1, f2, f3)"


def flux(unpack=FIELDS, inv_gm1=INV_GM1, ret=RETURN, f2=None):
    t = FLUX.replace("{UNPACK}", unpack).replace("{INV_GM1}", inv_gm1).replace("{RETURN}", ret)
    if f2 is not None:
        t = t.replace("    f2 = f1 * v1_avg + p_mean\n", f"    f2 = {f2}\n")
    return t


def files(flux_text, prim_text=None, extra_eq=""):
    """src/equations.jl (struct, primitive_state, anything extra), src/flux.jl, src/math.jl (the log mean)."""
    eq = STRUCT + "\n" + (prim(RET_EXPLICIT) if prim_text is None else prim_text) + extra_eq
    return {"src/equations.jl": eq, "src/flux.jl": flux_text, "src/math.jl": LN_MEAN}


NT = "parse:namedtuple"
HM = "helper:math"
S_LN = "ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative)"


def T(id_, entry, fs, verdict, reason, why, tags=(), scope=None):
    """counted = reader = `verdict` (no toy defines a package overload); frozen reader: UNKNOWN."""
    return {"id": id_, "rule": "A5 [parse:namedtuple]", "entry": entry, "files": fs,
            "key": {"path": "src/flux.jl", "name": "flux_toy", "system": "euler1d", "direction": "orientation",
                    "reading": "PRIMARY"},
            "expected": {"counted": verdict, "counted_reason_code": reason, "reader": verdict,
                         "reader_reason_code": reason, "tags": list(tags), "scope_line": False,
                         "scope_assumptions": None if scope is None else list(scope), "frozen": "UNKNOWN"},
            "why": why}


def V(id_, entry, fs, why):
    return T(id_, entry, fs, "VERIFIED", None, why, tags=(NT, HM), scope=(S_LN,))


def R(id_, entry, fs, why):
    return T(id_, entry, fs, "REFUTED", None, why, tags=(NT, HM), scope=(S_LN,))


def U(id_, entry, fs, why):
    return T(id_, entry, fs, "UNKNOWN", "unparsed", why)


REORDERED = "(p = p, v1 = v1, rho = rho)"

TOYS = [
    V("nt_construct_field", "T1", files(flux()), "The fields are the cons2prim values, read by name."),
    V("nt_shorthand_construct", "T2", files(flux(), prim(RET_SHORT)), "`(; rho, v1, p)` is (rho = rho, ...)."),
    V("nt_destructure", "T3", files(flux(destructure()), prim(RET_SHORT)), "`(; rho, v1, p) = nt` binds by name."),
    V("nt_destructure_reordered", "T4", files(flux(destructure("(; p, rho, v1)")), prim(RET_SHORT)),
      "Destructuring by name: the order of the names does not matter."),
    V("nt_positional_destructure", "T5", files(flux(POSITIONAL)),
      "Positional destructuring iterates the values in construction order: rho, v1, p."),
    V("nt_field_of_call", "T6",
      files(flux(ind("rho_ll = primitive_state(u_ll, equations).rho", "v1_ll = primitive_state(u_ll, equations).v1",
                     "p_ll = primitive_state(u_ll, equations).p", "rho_rr = primitive_state(u_rr, equations).rho",
                     "v1_rr = primitive_state(u_rr, equations).v1", "p_rr = primitive_state(u_rr, equations).p"))),
      "A field of a call's NamedTuple result."),
    V("nt_field_in_helper", "T7",
      files(flux(FIELDS.replace("p_ll = prim_ll.p", "p_ll = pressure(prim_ll)")
                 .replace("p_rr = prim_rr.p", "p_rr = pressure(prim_rr)")),
            extra_eq="\n@inline pressure(prim) = prim.p\n"),
      "An untyped helper's parameter holds the NamedTuple; prim.p is its field."),
    V("nt_run14_shape", "T8",
      {"src/equations.jl": STRUCT + "\nfunction primitive_state end\n\n" + prim(RET_SHORT),
       "src/flux.jl": flux(), "src/math.jl": LN_MEAN},
      "Forward declaration, then the NamedTuple primitive state, read by field access in the flux."),
    R("nt_flux_bug", "T9", files(flux(f2="f1 * v1_avg - p_mean")),
      "f2 has the wrong sign of the pressure: consistency fails at uL = uR."),
    # ---- mutants
    U("mut_wrong_field_name", "M1", files(flux(FIELDS.replace("p_ll = prim_ll.p", "p_ll = prim_ll.pres"))),
      "The tuple has no field pres: Julia raises an error."),
    U("mut_wrong_field_destructure", "M2", files(flux(destructure("(; rho, v1, pres)")), prim(RET_SHORT)),
      "Destructuring a field the tuple does not have: Julia raises an error."),
    V("mut_local_named_like_field", "M3",
      files(flux(ind("prim_ll = primitive_state(u_ll, equations)", "prim_rr = primitive_state(u_rr, equations)",
                     "rho = prim_rr.rho", "rho_ll = prim_ll.rho", "v1_ll = prim_ll.v1", "p_ll = prim_ll.p",
                     "rho_rr = rho", "v1_rr = prim_rr.v1", "p_rr = prim_rr.p"))),
      "A local named rho does not change prim_ll.rho: a field is read from its tuple."),
    R("mut_shorthand_takes_reassigned_local", "M4", files(flux(), prim(RET_SHORT, extra="    p = 2 * p\n")),
      "The shorthand takes the current value 2p: the flux's pressure is doubled, consistency fails."),
    V("mut_field_order_by_name", "M5", files(flux(), prim(REORDERED)),
      "Construction order p, v1, rho; read by field name, so the order does not matter."),
    R("mut_field_order_positional", "M6", files(flux(POSITIONAL), prim(REORDERED)),
      "Read as written: rho_ll gets p and p_ll gets rho; consistency fails."),
    U("mut_splat", "M7",
      files(flux(FIELDS.replace("prim_ll = primitive_state(u_ll, equations)",
                                "prim_ll = (; primitive_state(u_ll, equations)...)"))),
      "A NamedTuple built from a splat is refused."),
    U("mut_splat_with_field", "M8",
      files(flux(FIELDS.replace("rho_ll = prim_ll.rho", "q_ll = (; prim_ll..., p = prim_ll.p)\n    rho_ll = q_ll.rho"))),
      "A NamedTuple built from a splat is refused."),
    U("mut_duplicate_field", "M9", files(flux(), prim("(rho = rho, rho = v1, p = p)")),
      "Julia rejects a repeated field name."),
    U("mut_positional_index", "M10", files(flux(FIELDS.replace("rho_ll = prim_ll.rho", "rho_ll = prim_ll[1]"))),
      "Indexing a NamedTuple is not read."),
    U("mut_returns_namedtuple", "M11", files(flux(ret="return (f1 = f1, f2 = f2, f3 = f3)")),
      "The flux's result is a NamedTuple, not a vector of scalars."),
    U("mut_field_of_non_namedtuple_local", "M12",
      files(flux(FIELDS + ind("eq = equations"), inv_gm1="1 / (eq.gamma - 1)")),
      "eq holds the equations, not a NamedTuple: the frozen reason 'field access .gamma' is kept."),
    U("mut_arith_on_namedtuple", "M13",
      files(flux(FIELDS + ind("avg = 0.5 * (prim_ll + prim_rr)", "rho_avg2 = avg.rho"))),
      "Julia has no + for NamedTuples."),
    U("mut_destructure_non_namedtuple", "M14",
      files(flux(destructure(rhs="cons2prim")), extra_eq="\n" + CONS2PRIM),
      "cons2prim returns an SVector: `(; rho, v1, p) = ` on it is not read (Julia: no field rho)."),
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
