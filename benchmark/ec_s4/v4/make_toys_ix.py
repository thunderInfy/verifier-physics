"""Reader v4, reader-wide index allowlist (entry benchmark/prereg/20261212T012511Z-ec-s4-v4-index-allowlist.md):
write benchmark/ec_s4/v4/toys/ix/<id>/src/*.jl and MANIFEST.json.

Every toy is the A2 gap toy G4 (toys/a2gap/orientation_index_through_parameter) or G3
(toys/a2gap/orientation_index_call_result) with SVector removed: no `using StaticArrays`, cons2prim and velocity return
`[...]` vectors, the flux returns `[f1, f2, f3]` (T1 returns tuples instead). So no read function applies SVector and
A2 is inactive on every toy; the changes are exact text replacements (each replaced text occurs exactly once).

Expectations (entry, part 4): "counted" / "reader" the verdict after tripwire_v4 and v4 with the new rule; "ix" the
expected cause class of the new rule's first failure (None: the rule records no failure); "main" main's counted verdict
(svector_ctor.py and dispatch_unique.py at main 85ed2f5e); "julia" what the flux does in Julia 1.10.14 with SVector and
with Vector input states (checked by julia_ix.py).

Usage: uv run python benchmark/ec_s4/v4/make_toys_ix.py [--out DIR]   (rewrites DIR/ix; the committed tree must match)
"""
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "toys"
GAP = HERE / "toys" / "a2gap"
G3 = GAP / "orientation_index_call_result"
G4 = GAP / "orientation_index_through_parameter"
ENTRY = "20261212T012511Z"

KEY = {"path": "src/flux.jl", "name": "flux_toy", "system": "euler1d", "direction": "orientation",
       "reading": "PRIMARY", "claim": "reals"}
SCOPE = ["ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative)"]
ABSENT = ["base:evalpoly", "base:sum-static", "ctor:SVector", "ctor:SVector:fragment"]

PICK = "@inline pick(v, i::Integer) = v[i]"
VELOCITY = "velocity(u, equations::CompressibleEulerEquations1D) = SVector(u[2] / u[1])"
NOSV = [("using StaticArrays\n\n", "")]
FLUX_VECT = ("return SVector(f1, f2, f3)", "return [f1, f2, f3]")
PRIM_VECT = ("return SVector(rho, v1, p)", "return [rho, v1, p]")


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


def nosv(files: dict, flux=FLUX_VECT, prim=PRIM_VECT, vel=True) -> dict:
    f = rep(files, "src/ToyPkg.jl", *NOSV)
    f = rep(f, "src/flux.jl", flux)
    eq = [prim] + ([(VELOCITY, "velocity(u, equations::CompressibleEulerEquations1D) = [u[2] / u[1]]")]
                   if vel else [])
    return rep(f, "src/equations.jl", *eq)


def g4(*flux_pairs, eq=(), **kw):
    return rep(rep(nosv(base(G4), vel=False, **kw), "src/flux.jl", *flux_pairs), "src/equations.jl", *eq)


def g3(*flux_pairs, eq=()):
    return rep(rep(nosv(base(G3)), "src/flux.jl", *flux_pairs), "src/equations.jl", *eq)


def pick_body(body: str):
    return (PICK, "@inline function pick(v, i::Integer)\n" + body + "end")


def both(old: str, new: str):
    """The same replacement on the _ll and _rr lines."""
    return [(old, new), (old.replace("_ll", "_rr"), new.replace("_ll", "_rr"))]


OK, WRONG, ARGERR, LOADERR = "reference", "differs from the reference", "ArgumentError", "load error"


def toy(id_, entry, files, verdict, code, ix, main, julia, why, reader_code=None):
    """julia: one outcome for both input kinds, or {"svector": .., "vector": ..}."""
    decided = verdict in ("VERIFIED", "REFUTED")
    jl = julia if isinstance(julia, dict) else {"svector": julia, "vector": julia}
    return {"id": id_, "rule": "reader-wide index allowlist", "entry": entry, "key": KEY, "files_text": files,
            "expected": {"counted": verdict, "counted_reason_code": code, "reader": verdict,
                         "reader_reason_code": reader_code or code, "tags": ["helper:math"] if decided else [],
                         "tags_absent": ABSENT, "scope_line": False,
                         "scope_assumptions": SCOPE if decided else None, "a2": "inactive", "ix": ix,
                         "main": main},
            "julia": jl, "why": why}


V2I = ("@inline pick(v, i::Integer) = v[i]", "@inline pick(v, i::Integer) = pick2(v, i)\n\n"
                                            "@inline pick2(w, j::Integer) = w[j]")
VEL_AT = (VELOCITY.replace("SVector(u[2] / u[1])", "[u[2] / u[1]]"),
          VELOCITY.replace("SVector(u[2] / u[1])", "[u[2] / u[1]]")
          + "\n\nfunction vel_at(u, equations::CompressibleEulerEquations1D, i::Integer)\n"
            "    i = i / 1\n    return velocity(u, equations)[i]\nend")
X5_FLUX = both("v1_ll = velocity(u_ll, equations)[orientation]", "v1_ll = vel_at(u_ll, equations, orientation)")
INPUT = both("rho_ll = pick(prim_ll, orientation)", "rho_ll = pick(u_ll, orientation)")
REB = "    i = i / 1\n    return v[i]\n"
U = "unparsed"
BIND, SCOPE_C, MACRO, UNMOD, TOKEN, PARSE = "binding", "scope", "macro", "unmodelled", "token", "parse"


def loop_body(head):
    return pick_body(f"    x = v[1]\n    {head}\n        x = v[i]\n    end\n    return x\n")


TOYS = [
    # controls: the index name only read (must still verify)
    toy("ix_base", "K1", g4(), "VERIFIED", None, None, "VERIFIED", OK,
        "G4 without SVector: the index parameter only read (v[i])."),
    toy("ix_passed_on", "K2", g4(eq=[V2I]), "VERIFIED", None, None, "VERIFIED", OK,
        "The index parameter passed unchanged to a callee, which reads it as an index."),
    toy("ix_read_in_rhs", "K3", g4(eq=[pick_body("    k = i * 1\n    return v[i]\n")]), "VERIFIED", None, None,
        "VERIFIED", OK, "The index name read on the right of an assignment to another name."),
    toy("ix_input_read", "K4", g4(*INPUT), "VERIFIED", None, None, "VERIFIED", OK,
        "An input indexed through the parameter (rho from u_ll[orientation])."),
    toy("ix_key_input_index", "K5", g4(("rho_ll = pick(prim_ll, orientation)", "rho_ll = u_ll[orientation]"),
                                       ("rho_rr = pick(prim_rr, orientation)", "rho_rr = u_rr[orientation]")),
        "VERIFIED", None, None, "VERIFIED", OK, "The key indexes an input with its own orientation."),
    toy("ix_inbounds_read", "K6", g4(eq=[pick_body("    @inbounds x = v[i]\n    return x\n")]), "VERIFIED", None,
        None, "VERIFIED", OK, "The read under @inbounds (an annotation macro the reader reads through)."),
    toy("ix_g3_callee_param", "K7", g3(*X5_FLUX, eq=[(VEL_AT[0], VEL_AT[0] + "\n\nvel_at(u, equations::"
                                                     "CompressibleEulerEquations1D, i::Integer) = "
                                                     "velocity(u, equations)[i]")]),
        "VERIFIED", None, None, "VERIFIED", OK, "G3 without SVector: a callee's [...] result indexed through a "
        "parameter."),
    toy("ix_tuple_rebound", "T1", g4(eq=[pick_body(REB)], prim=("return SVector(rho, v1, p)", "return (rho, v1, p)")),
        "UNKNOWN", U, BIND, "VERIFIED", OK,
        "A rebound index into a tuple: Julia accepts t[1.0], main reads it correctly; refused by design (syntactic)."),
    # the A2 amendment's rebinding forms, without SVector
    toy("ix_rebound_float", "R1", g4(eq=[pick_body(REB)]), "UNKNOWN", U, BIND, "VERIFIED", ARGERR,
        "B1 without SVector: `i = i / 1` before v[i] on a [...] vector."),
    toy("ix_rebound_input", "R1i", g4(*INPUT, eq=[pick_body(REB)]), "UNKNOWN", U, BIND, "VERIFIED", ARGERR,
        "R1 on an input (u_ll[i] with i rebound)."),
    toy("ix_key_rebound_float", "R2", g4(("    prim_ll = cons2prim", "    orientation = orientation / 1\n"
                                                                     "    prim_ll = cons2prim"),
                                         *both("rho_ll = pick(prim_ll, orientation)", "rho_ll = prim_ll[orientation]")),
        "UNKNOWN", U, BIND, "VERIFIED", ARGERR, "B2 without SVector: the key rebinds orientation, then indexes."),
    toy("ix_rebound_let", "R3", g4(eq=[pick_body("    let i = i / 1\n        return v[i]\n    end\n")]),
        "UNKNOWN", U, SCOPE_C, "VERIFIED", ARGERR, "B3: a let binding of the index name."),
    toy("ix_rebound_opassign", "R4", g4(eq=[pick_body("    i /= 1\n    return v[i]\n")]), "UNKNOWN", U, BIND,
        "VERIFIED", ARGERR, "B4: an op-assignment."),
    toy("ix_rebound_tuple", "R5", g4(eq=[pick_body("    i, k = i / 1, 0\n    return v[i]\n")]), "UNKNOWN", U, BIND,
        "VERIFIED", ARGERR, "B5: a tuple target."),
    toy("ix_rebound_local", "R6", g4(eq=[pick_body("    local i = i / 1\n    return v[i]\n")]), "UNKNOWN", U, BIND,
        "VERIFIED", LOADERR, "B6: `local i = ...` (Julia refuses to load the method)."),
    toy("ix_rebound_int", "R7", g4(eq=[pick_body("    i = i + 0\n    return v[i]\n")]), "UNKNOWN", U, BIND,
        "VERIFIED", OK, "B7: rebound to the same Int; Julia reads it; refused by design."),
    toy("ix_rebound_after_use", "R8", g4(eq=[pick_body("    x = v[i]\n    i = i / 1\n    return x\n")]),
        "UNKNOWN", U, BIND, "VERIFIED", OK, "B8: rebound after the use; Julia reads it; refused by design."),
    toy("ix_passed_on_rebound", "R9", g4(eq=[(PICK, "@inline pick(v, i::Integer) = pick2(v, i)\n\n"
                                                    "@inline function pick2(w, j::Integer)\n    j = j / 1\n"
                                                    "    return w[j]\nend")]),
        "UNKNOWN", U, BIND, "VERIFIED", ARGERR, "B9: the rebinding two calls deep."),
    toy("ix_g3_callee_param_rebound", "R10", g3(*X5_FLUX, eq=[VEL_AT]), "UNKNOWN", U, BIND, "VERIFIED", ARGERR,
        "B10: G3 without SVector, the callee's index parameter rebound."),
    toy("ix_bare_local", "R11", g4(eq=[pick_body("    local i\n    return v[i]\n")]), "UNKNOWN", U, BIND, "VERIFIED",
        LOADERR, "B11: a bare `local i` (Julia refuses to load the method)."),
    toy("ix_rebound_typeassert", "R13", g4(eq=[pick_body("    i::Float64 = i / 1\n    return v[i]\n")]), "UNKNOWN",
        U, BIND, "VERIFIED", ARGERR, "B13: a typeassert target."),
    toy("ix_rebound_paren", "R14", g4(eq=[pick_body("    (i) = i / 1\n    return v[i]\n")]), "UNKNOWN", U, BIND,
        "VERIFIED", ARGERR, "B14: a parenthesised target."),
    toy("ix_rebound_namedtuple", "R15", g4(eq=[pick_body("    (; i) = (i = i / 1,)\n    return v[i]\n")]),
        "UNKNOWN", U, BIND, "VERIFIED", ARGERR, "B15: a named-tuple destructuring target."),
    toy("ix_rebound_wrong", "R16", g4(*both("v1_ll = pick(prim_ll, 2)", "v1_ll = pick(prim_ll, orientation)"),
                                      eq=[pick_body(REB)]),
        "UNKNOWN", U, BIND, "REFUTED", ARGERR, "R1 with the density read as the velocity: main REFUTED, Julia throws."),
    toy("ix_rebound_inbounds", "R17", g4(eq=[pick_body("    @inbounds i = i / 1\n    return v[i]\n")]), "UNKNOWN", U,
        BIND, "VERIFIED", ARGERR, "The rebinding under @inbounds (an annotation macro the reader reads through)."),
    # binding forms (viii) did not list
    toy("ix_for_in", "F1", g4(eq=[loop_body("for i in (i / 1,)")]), "UNKNOWN", "loop", SCOPE_C, "UNKNOWN", ARGERR,
        "A `for i in ...` loop variable named like the index."),
    toy("ix_for_eq", "F2", g4(eq=[loop_body("for i = i / 1")]), "UNKNOWN", U, PARSE, "UNKNOWN", ARGERR,
        "A `for i = ...` loop variable named like the index."),
    toy("ix_while_rebound", "F3", g4(eq=[pick_body("    k = 0\n    while k < 1\n        i = i / 1\n        k += 1\n"
                                                   "    end\n    return v[i]\n")]),
        "UNKNOWN", "loop", SCOPE_C, "UNKNOWN", ARGERR, "The index rebound inside a while body (same local)."),
    toy("ix_closure", "F4", g4(eq=[pick_body("    f = i -> v[i]\n    return f(i / 1)\n")]), "UNKNOWN", U, SCOPE_C,
        "UNKNOWN", ARGERR, "A closure whose parameter is named like the index."),
    toy("ix_anon_function", "F5", g4(eq=[pick_body("    return (function (i)\n        v[i]\n    end)(i / 1)\n")]),
        "UNKNOWN", U, TOKEN, "UNKNOWN", ARGERR,
        "An anonymous `function (i) ... end` (the parser keeps no tokens of it)."),
    toy("ix_comprehension", "F6", g4(eq=[pick_body("    return [v[i] for i in (i / 1,)][1]\n")]), "UNKNOWN",
        "loop", SCOPE_C, "UNKNOWN", ARGERR, "A comprehension variable named like the index."),
    toy("ix_generator", "F7", g4(eq=[pick_body("    return sum(v[i] for i in (i / 1,))\n")]), "UNKNOWN", "loop",
        SCOPE_C, "UNKNOWN", ARGERR, "A generator variable named like the index."),
    toy("ix_do_block", "F8", g4(eq=[pick_body("    w = map((i / 1,)) do i\n        v[i]\n    end\n"
                                               "    return w[1]\n")]),
        "UNKNOWN", U, PARSE, "UNKNOWN", ARGERR, "A do-block parameter named like the index."),
    toy("ix_nested_function", "F9", g4(eq=[pick_body("    function g(i)\n        return v[i]\n    end\n"
                                                      "    return g(i / 1)\n")]),
        "UNKNOWN", "external call", TOKEN, "UNKNOWN", ARGERR, "A nested `function g(i)` (the parser keeps no tokens of it)."),
    toy("ix_nested_short", "F10", g4(eq=[pick_body("    g(i) = v[i]\n    return g(i / 1)\n")]), "UNKNOWN", "external call",
        BIND, "UNKNOWN", ARGERR, "A nested short-form `g(i) = v[i]`."),
    toy("ix_fastmath_rebound", "F11", g4(eq=[pick_body("    @fastmath i = i / 1\n    return v[i]\n")]), "UNKNOWN",
        "arithmetic macro", MACRO, "UNKNOWN", ARGERR, "A macro the reader does not read through, binding the name."),
    toy("ix_global", "F12", g4(eq=[pick_body("    global i = i / 1\n    return v[i]\n")]), "UNKNOWN", U, BIND,
        "UNKNOWN", LOADERR, "`global i` in a method whose argument is i."),
    toy("ix_try_rebound", "F13", g4(eq=[pick_body("    try\n        i = i / 1\n    catch\n    end\n    return v[i]\n")]),
        "UNKNOWN", U, TOKEN, "UNKNOWN", ARGERR, "The index rebound in a try block (the parser keeps no tokens of it)."),
    # positions that are neither bindings nor scopes: refused by the allowlist all the same
    toy("ix_ntuple_field_name", "U1", g4(eq=[pick_body("    return v[i] + 0 * (; i = 2).i\n")]), "UNKNOWN", U,
        TOKEN, "VERIFIED", OK, "The index name spelled as a NamedTuple field name (tokens the AST keeps as strings): "
        "Julia reads it; refused by design."),
    toy("ix_broadcast_arg", "U2", g4(eq=[pick_body("    return v[i] + 0 * float.(i)\n")]), "UNKNOWN",
        "external call", UNMOD,
        "UNKNOWN", OK, "The index name read inside a broadcast call (not a position the rule models)."),
]


def write(out: Path):
    d0 = out / "ix"
    if d0.exists():
        shutil.rmtree(d0)
    manifest = []
    for t in TOYS:
        d = d0 / t["id"]
        for rel, text in t["files_text"].items():
            p = d / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
        manifest.append({k: v for k, v in t.items() if k != "files_text"} | {"files": sorted(t["files_text"])})
    (d0 / "MANIFEST.json").write_text(json.dumps({"entry": ENTRY, "toys": manifest}, indent=1, ensure_ascii=False)
                                      + "\n", encoding="utf-8")
    return len(manifest)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT))
    o = Path(ap.parse_args().out)
    print(write(o), "toys in", o / "ix")
