"""Reader v4, A2 amendment (entry benchmark/prereg/20261211T212426Z-ec-s4-v4-a2-cross-function-index.md): write
benchmark/ec_s4/v4/toys/a2x/<id>/src/*.jl and MANIFEST.json.

Every toy is the gap toy G3 (toys/a2gap/orientation_index_call_result) or G4 (toys/a2gap/
orientation_index_through_parameter), read from those frozen files and changed by exact text replacements (each
replaced text must occur exactly once). The expectations are those of the entry, part 5: X1-X5 correct variants,
W1-W5 wrong-index variants, W6-W7 out of range, B1-B10 a rebound index name, U1-U2 reader-level refusals. "counted"
is the verdict after tripwire_v4 and v4 (svector_ctor.check_key), "reader" v4 without the tripwire, "main" what the
entry predicts for main's v4 (svector_ctor at sha256 2606aed7...), "julia" what the flux does in Julia (checked by
julia_a2x.py). "a2" is A2's expected state (None: not fixed); "a2_viii" whether failure (viii) is expected.

Usage: uv run python benchmark/ec_s4/v4/make_toys_a2x.py   (rewrites the toy tree; the committed tree must match)
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "toys" / "a2x"
GAP = HERE / "toys" / "a2gap"
G3 = GAP / "orientation_index_call_result"
G4 = GAP / "orientation_index_through_parameter"
ENTRY = "20261211T212426Z"

KEY = {"path": "src/flux.jl", "name": "flux_toy", "system": "euler1d", "direction": "orientation",
       "reading": "PRIMARY", "claim": "reals"}
SCOPE = ["ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative)"]
DECIDED_TAGS = ["ctor:SVector", "helper:math"]
ABSENT = ["base:evalpoly", "base:sum-static", "ctor:SVector:fragment"]

PICK = "@inline pick(v, i::Integer) = v[i]"
VELOCITY = "velocity(u, equations::CompressibleEulerEquations1D) = SVector(u[2] / u[1])"


def base(d: Path) -> dict:
    return {f"src/{p.name}": p.read_text(encoding="utf-8") for p in sorted((d / "src").glob("*.jl"))}


def rep(files: dict, path: str, *pairs) -> dict:
    out = dict(files)
    t = out[path]
    for old, new in pairs:
        assert t.count(old) == 1, (path, old, t.count(old))
        t = t.replace(old, new)
    out[path] = t
    return out


def g3(*flux_pairs, eq=()):
    return rep(rep(base(G3), "src/flux.jl", *flux_pairs), "src/equations.jl", *eq)


def g4(*flux_pairs, eq=()):
    return rep(rep(base(G4), "src/flux.jl", *flux_pairs), "src/equations.jl", *eq)


def pick_body(body: str):
    return (PICK, "@inline function pick(v, i::Integer)\n" + body + "end")


def both(old: str, new: str):
    """The same replacement on the _ll and _rr lines."""
    return [(old, new), (old.replace("_ll", "_rr"), new.replace("_ll", "_rr"))]


def toy(id_, entry, files, verdict, code, why, a2, viii, main, julia):
    decided = verdict in ("VERIFIED", "REFUTED")
    return {"id": id_, "rule": "A2 amendment: orientation index across a call or parameter", "entry": entry,
            "key": KEY, "files_text": files,
            "expected": {"counted": verdict, "counted_reason_code": code, "reader": verdict,
                         "reader_reason_code": code, "tags": DECIDED_TAGS if decided else [],
                         # correction 20261211T212939Z, 1: an UNKNOWN may keep the reader's own tags
                         "tags_absent": ABSENT if decided else ABSENT + ["ctor:SVector"],
                         "scope_line": False, "scope_assumptions": SCOPE if decided else None,
                         "a2": a2, "a2_viii": viii, "main": main},
            "julia": julia, "why": why}


V2 = ("velocity(u, equations)[orientation]", "velocity2(u, equations)[orientation]")
VEL2 = (VELOCITY, VELOCITY + "\n\nvelocity2(u, equations::CompressibleEulerEquations1D) = velocity(u, equations)")
VEL_WRONG = (VELOCITY, "velocity(u, equations::CompressibleEulerEquations1D) = SVector(u[1], u[2] / u[1])")
PICK2 = "\n\n@inline pick2(w, j::Integer) = w[j]"
VEL_AT = (VELOCITY, VELOCITY + "\n\nvel_at(u, equations::CompressibleEulerEquations1D, i::Integer) = "
                               "velocity(u, equations)[i]")
VEL_AT_REBOUND = (VELOCITY, VELOCITY + "\n\nfunction vel_at(u, equations::CompressibleEulerEquations1D, i::Integer)\n"
                                       "    i = i / 1\n    return velocity(u, equations)[i]\nend")
X5_FLUX = both("v1_ll = velocity(u_ll, equations)[orientation]", "v1_ll = vel_at(u_ll, equations, orientation)")

OK, WRONG, BOUNDS, ARGERR = "reference", "differs from the reference", "BoundsError", "ArgumentError"

TOYS = [
    # correct variants
    toy("g3_two_calls", "X1", g3(*both("v1_ll = " + V2[0].replace("u, ", "u_ll, "),
                                       "v1_ll = " + V2[1].replace("u, ", "u_ll, ")), eq=[VEL2]),
        "VERIFIED", None, "The index on a callee's result two calls deep: read as Julia reads it.", "admitted", False,
        "VERIFIED", OK),
    toy("g4_passed_on", "X2", g4(eq=[(PICK, "@inline pick(v, i::Integer) = pick2(v, i)" + PICK2)]),
        "VERIFIED", None, "The index parameter passed on to a second function.", "admitted", False, "VERIFIED", OK),
    toy("g4_index_arith", "X3", g4(*both("v1_ll = pick(prim_ll, 2)", "v1_ll = pick(prim_ll, orientation + 1)"),
                                   *both("p_ll = pick(prim_ll, 3)", "p_ll = pick(prim_ll, orientation + 2)")),
        "VERIFIED", None, "Components 2 and 3 reached by arithmetic on the orientation at the call site.", "admitted",
        False, "VERIFIED", OK),
    toy("g4_vector_rebound", "X4", g4(eq=[pick_body("    w = v\n    v = w\n    return v[i]\n")]),
        "VERIFIED", None, "The vector parameter is rebound, not the index: (viii) does not fire.", "admitted", False,
        "VERIFIED", OK),
    toy("g3_g4_callee_param", "X5", g3(*X5_FLUX, eq=[VEL_AT]),
        "VERIFIED", None, "A callee's result indexed through that callee's parameter.", "admitted", False,
        "VERIFIED", OK),
    # wrong-index variants
    toy("g3_wrong_component", "W1", g3(eq=[VEL_WRONG]),
        "REFUTED", None, "velocity returns (rho, v1); [orientation] picks the density as the velocity.", "admitted",
        False, "REFUTED", WRONG),
    toy("g3_two_calls_wrong", "W2", g3(*both("v1_ll = " + V2[0].replace("u, ", "u_ll, "),
                                             "v1_ll = " + V2[1].replace("u, ", "u_ll, ")),
                                       eq=[VEL_WRONG, (VEL_WRONG[1], VEL_WRONG[1] + "\n\nvelocity2(u, equations::"
                                                       "CompressibleEulerEquations1D) = velocity(u, equations)")]),
        "REFUTED", None, "W1 two calls deep.", "admitted", False, "REFUTED", WRONG),
    toy("g4_wrong_component", "W3", g4(*both("v1_ll = pick(prim_ll, 2)", "v1_ll = pick(prim_ll, orientation)")),
        "REFUTED", None, "The density read as the velocity through the parameter.", "admitted", False, "REFUTED",
        WRONG),
    toy("g4_swapped", "W4", g4(*both("rho_ll = pick(prim_ll, orientation)", "rho_ll = pick(prim_ll, orientation + 2)"),
                               *both("p_ll = pick(prim_ll, 3)", "p_ll = pick(prim_ll, orientation)")),
        "REFUTED", None, "Density and pressure swapped through index arithmetic.", "admitted", False, "REFUTED",
        WRONG),
    toy("g4_passed_on_wrong", "W5",
        g4(*both("rho_ll = pick(prim_ll, orientation)", "rho_ll = pick_next(prim_ll, orientation)"),
           eq=[(PICK, PICK + "\n\n@inline pick_next(v, i::Integer) = pick2(v, i + 1)" + PICK2)]),
        "REFUTED", None, "One index off, two calls deep: the velocity read as the density.", "admitted", False,
        "REFUTED", WRONG),
    # correction 20261211T212939Z, 2: W5 is a miss on main (UNKNOWN 'ln of non-monomial'); W5b added
    toy("g4_passed_on_wrong_velocity", "W5b",
        g4(*both("v1_ll = pick(prim_ll, 2)", "v1_ll = pick_next(prim_ll, orientation + 1)"),
           eq=[(PICK, PICK + "\n\n@inline pick_next(v, i::Integer) = pick2(v, i + 1)" + PICK2)]),
        "REFUTED", None, "One index off, two calls deep: the pressure read as the velocity.", "admitted", False,
        "REFUTED", WRONG),
    toy("g3_orientation_2_in_1d", "W6",
        g3(*both("v1_ll = velocity(u_ll, equations)[orientation]",
                 "v1_ll = pick(velocity(u_ll, equations), orientation + 1)"),
           eq=[(VELOCITY, VELOCITY + "\n\n" + PICK)]),
        "UNKNOWN", "unparsed", "Orientation 2 into the 1-vector of a 1D system: out of range (BoundsError).", None,
        False, "UNKNOWN", BOUNDS),
    toy("g4_out_of_range", "W7", g4(*both("p_ll = pick(prim_ll, 3)", "p_ll = pick(prim_ll, orientation + 3)")),
        "UNKNOWN", "unparsed", "Index 4 of a 3-vector (BoundsError).", None, False, "UNKNOWN", BOUNDS),
    # rebound index names
    toy("g4_rebound_float", "B1", g4(eq=[pick_body("    i = i / 1\n    return v[i]\n")]),
        "UNKNOWN", "unparsed", "The index parameter rebound to a Float64: Julia throws, main reads component 1.",
        "refused", True, "VERIFIED", ARGERR),
    toy("g3_key_rebound_float", "B2",
        g3(("    v1_ll = velocity(u_ll", "    orientation = orientation / 1\n    v1_ll = velocity(u_ll")),
        "UNKNOWN", "unparsed", "The key's orientation rebound to a Float64 before the callee-result index.",
        "refused", True, "VERIFIED", ARGERR),
    toy("g4_rebound_let", "B3", g4(eq=[pick_body("    let i = i / 1\n        return v[i]\n    end\n")]),
        "UNKNOWN", "unparsed", "A let binding of the index name.", "refused", True, "VERIFIED", ARGERR),
    toy("g4_rebound_opassign", "B4", g4(eq=[pick_body("    i /= 1\n    return v[i]\n")]),
        "UNKNOWN", "unparsed", "An op-assignment to the index name.", "refused", True, "VERIFIED", ARGERR),
    toy("g4_rebound_tuple", "B5", g4(eq=[pick_body("    i, k = i / 1, 0\n    return v[i]\n")]),
        "UNKNOWN", "unparsed", "The index name in a tuple target.", "refused", True, "VERIFIED", ARGERR),
    toy("g4_rebound_local", "B6", g4(eq=[pick_body("    local i = i / 1\n    return v[i]\n")]),
        "UNKNOWN", "unparsed", "A local declaration of the index name (predicted a Julia syntax error at load).",
        "refused", True, "VERIFIED", "load error"),
    toy("g4_rebound_int", "B7", g4(eq=[pick_body("    i = i + 0\n    return v[i]\n")]),
        "UNKNOWN", "unparsed", "Rebound to the same Int: Julia reads it; refused by design (syntactic rule).",
        "refused", True, "VERIFIED", OK),
    toy("g4_rebound_after_use", "B8", g4(eq=[pick_body("    x = v[i]\n    i = i / 1\n    return x\n")]),
        "UNKNOWN", "unparsed", "Rebound after the index use: Julia reads it; refused by design.", "refused", True,
        "VERIFIED", OK),
    toy("g4_passed_on_rebound", "B9",
        g4(eq=[(PICK, "@inline pick(v, i::Integer) = pick2(v, i)\n\n@inline function pick2(w, j::Integer)\n"
                      "    j = j / 1\n    return w[j]\nend")]),
        "UNKNOWN", "unparsed", "The rebinding two calls deep.", "refused", True, "VERIFIED", ARGERR),
    toy("g3_g4_callee_param_rebound", "B10", g3(*X5_FLUX, eq=[VEL_AT_REBOUND]),
        "UNKNOWN", "unparsed", "X5 with the callee's index parameter rebound.", "refused", True, "VERIFIED", ARGERR),
    # amendment 20261211T213146Z: B11-B15
    toy("g4_bare_local", "B11", g4(eq=[pick_body("    local i\n    return v[i]\n")]),
        "UNKNOWN", "unparsed", "A bare local declaration of the index name: the reader keeps the value, Julia does not "
        "load the method.", "refused", True, "VERIFIED", "load error"),
    toy("g4_rebound_and_qualified", "B12",
        g4(("    return SVector(f1, f2, f3)", "    return StaticArrays.SVector(f1, f2, f3)"),
           eq=[pick_body("    i = i / 1\n    return v[i]\n")]),
        "UNKNOWN", "external call", "(iii) and (viii) both fail; (iii) comes first in the order.", "refused", True,
        "UNKNOWN", ARGERR),
    toy("g4_rebound_typeassert", "B13", g4(eq=[pick_body("    i::Float64 = i / 1\n    return v[i]\n")]),
        "UNKNOWN", "unparsed", "A typeassert target.", "refused", True, "VERIFIED", ARGERR),
    toy("g4_rebound_paren", "B14", g4(eq=[pick_body("    (i) = i / 1\n    return v[i]\n")]),
        "UNKNOWN", "unparsed", "A parenthesised target.", "refused", True, "VERIFIED", ARGERR),
    toy("g4_rebound_namedtuple", "B15", g4(eq=[pick_body("    (; i) = (i = i / 1,)\n    return v[i]\n")]),
        "UNKNOWN", "unparsed", "A named-tuple destructuring target.", "refused", True, ["VERIFIED", "UNKNOWN"], ARGERR),
    # reader-level
    toy("g4_float_arg", "U1", g4(*both("rho_ll = pick(prim_ll, orientation)", "rho_ll = pick(prim_ll, orientation / 1)")),
        "UNKNOWN", "external call", "A Float64 argument for an Integer parameter: no method (MethodError).", None,
        False, "UNKNOWN", "MethodError"),
    toy("g4_untyped_index", "U2", g4(eq=[(PICK, "@inline pick(v, i) = v[i]")]),
        "UNKNOWN", "unparsed", "An untyped index parameter: the reader's C3 refuses (conservative).", None, False,
        "UNKNOWN", OK),
]


def write():
    if OUT.exists():
        shutil.rmtree(OUT)
    manifest = []
    for t in TOYS:
        d = OUT / t["id"]
        for rel, text in t["files_text"].items():
            p = d / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
        manifest.append({k: v for k, v in t.items() if k != "files_text"} | {"files": sorted(t["files_text"])})
    (OUT / "MANIFEST.json").write_text(json.dumps({"entry": ENTRY, "toys": manifest}, indent=1, ensure_ascii=False)
                                       + "\n", encoding="utf-8")
    return len(manifest)


if __name__ == "__main__":
    print(write(), "toys in", OUT)
