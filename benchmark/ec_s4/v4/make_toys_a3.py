"""Reader v4, STEP 1, A3 [base:evalpoly] [base:sum-static] and the A2 gap toys: write
benchmark/ec_s4/v4/toys/a3/<id>/ and benchmark/ec_s4/v4/toys/a2gap/<id>/ with a MANIFEST.json each.

The toys and their expected verdicts are those of the prereg entry
benchmark/prereg/20261211T092454Z-ec-s4-v4-step1-entry-a3.md (T1-T23, M1-M28 in toys/a3; G1-G4 in toys/a2gap),
written before A3 ran on any of them. They are the A2 mini-package (make_toys_a2.py: module ToyPkg, `using
StaticArrays`, the A3' toy log mean, cons2prim returning SVector, the Chandrashekar-type flux `flux_toy`) with the
lines the entry names changed, written from the description of the run-14 family in
benchmark/ec_s4/score14/UNKNOWN_REASONS.md ("external call": evalpoly, sum), not from batch D's text or its run-14
output.

Manifest fields as for A2 (make_toys_a2.T), plus "a3": A3's expected state (inactive / refused / rewritten; None: not
fixed) and "a3_touched" (None: not fixed). "frozen" is the frozen reader's verdict (its reason code is not checked).

Usage: uv run python benchmark/ec_s4/v4/make_toys_a3.py   (rewrites both toy trees; the committed trees must match)
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import make_toys_a2 as MT  # noqa: E402  (the A2 mini-package builders; nothing is written on import)

OUT = HERE / "toys" / "a3"
OUT_GAP = HERE / "toys" / "a2gap"
ENTRY = "20261211T092454Z"

SV, FR, MM, HM, S_LN = MT.SV, MT.FR, MT.MM, MT.HM, MT.S_LN
EP, SS = "base:evalpoly", "base:sum-static"
A3_TAGS = (EP, SS)

FLUX = MT.flux()
KIN_LL = "    specific_kin_ll = 0.5 * v1_ll^2\n"
KIN_RR = "    specific_kin_rr = 0.5 * v1_rr^2\n"
RHO_AVG = "    rho_avg = 0.5 * (rho_ll + rho_rr)\n"
P_MEAN = "    p_mean = 0.5 * rho_avg / beta_avg\n"
VSQ = "    velocity_square_avg = specific_kin_ll + specific_kin_rr\n"
F2 = MT.F2
KIN_SV = "    kin = SVector(specific_kin_ll, specific_kin_rr)\n"
KIN_TUP = "    kin = (specific_kin_ll, specific_kin_rr)\n"


def rep(text, *pairs):
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert text.count(old) == 1, (old, text.count(old))
        text = text.replace(old, new)
    return text


def fx(*pairs):
    return rep(FLUX, *pairs)


def vsq(expr, kin=None):
    """The velocity_square_avg line replaced by `expr`, with `kin` defined before it."""
    return fx(VSQ, (kin or "") + f"    velocity_square_avg = {expr}\n")


F2_EVAL = "    f2 = evalpoly(v1_avg, (p_mean, f1))\n"
FLUX_T1 = fx(F2, F2_EVAL)
FLUX_T1_T6 = rep(FLUX_T1, VSQ, "    velocity_square_avg = sum((specific_kin_ll, specific_kin_rr))\n")
FOO = MT.FOO


def T(id_, entry, fs, verdict, reason, why, a3, tags=(), absent=(), scope=None, frozen=None, reading="PRIMARY",
      claim="reals", touched=None, a2=None, rule="A3 [base:evalpoly] [base:sum-static]"):
    return {"id": id_, "rule": rule, "entry": entry, "files": fs,
            "key": {"path": "src/flux.jl", "name": "flux_toy", "system": "euler1d", "direction": "orientation",
                    "reading": reading, "claim": claim},
            "expected": {"counted": verdict, "counted_reason_code": reason, "reader": verdict,
                         "reader_reason_code": reason, "tags": list(tags), "tags_absent": list(absent),
                         "scope_line": False, "scope_assumptions": None if scope is None else list(scope),
                         "frozen": frozen, "a2": a2, "a3": a3, "a3_touched": touched},
            "why": why}


def V(id_, entry, fs, why, tags, absent=None, frozen="UNKNOWN", a3="rewritten", touched=True, **kw):
    absent = tuple(x for x in A3_TAGS + (FR,) if x not in tags) if absent is None else absent
    return T(id_, entry, fs, "VERIFIED", None, why, a3, tags=tags + (SV, HM), absent=absent, scope=(S_LN,),
             frozen=frozen, touched=touched, **kw)


def R(id_, entry, fs, why, tags, frozen="UNKNOWN", **kw):
    absent = tuple(x for x in A3_TAGS + (FR,) if x not in tags)
    return T(id_, entry, fs, "REFUTED", None, why, "rewritten", tags=tags + (SV, HM), absent=absent, scope=(S_LN,),
             frozen=frozen, touched=True, **kw)


def U(id_, entry, fs, why, reason, a3="rewritten", frozen="UNKNOWN", touched=None, **kw):
    return T(id_, entry, fs, "UNKNOWN", reason, why, a3, absent=A3_TAGS + (SV, FR), frozen=frozen, touched=touched,
             **kw)


F = MT.files
MUL = "using StaticArrays\nusing MuladdMacro"
EXT_EVALPOLY = """module ToyExt

struct Foo
    a::Float64
end

Base.evalpoly(x, p::Foo) = p.a

end # module
"""
EQ_SUM = rep(MT.EQUATIONS.replace("{PRIM}", "SVector(rho, v1, p)"), "    v1 = rho_v1 / rho\n",
             "    v1 = sum((rho_v1 / rho,))\n")

TOYS = [
    V("evalpoly_linear", "T1", F(FLUX_T1), "evalpoly(v1_avg, (p_mean, f1)) = p_mean + f1 * v1_avg.", (EP,)),
    V("evalpoly_quadratic", "T2",
      F(fx(KIN_LL, "    specific_kin_ll = evalpoly(v1_ll, (0, 0, 0.5))\n",
           KIN_RR, "    specific_kin_rr = evalpoly(v1_rr, (0, 0, 0.5))\n")),
      "0.5 v^2 as evalpoly(v, (0, 0, 0.5)).", (EP,)),
    V("evalpoly_one_coefficient", "T3",
      F(fx(P_MEAN, "    p_mean = evalpoly(v1_avg, (0.5 * rho_avg / beta_avg,))\n")),
      "A 1-tuple of coefficients: the constant.", (EP,)),
    V("evalpoly_multiline", "T4",
      F(fx(F2, "    f2 = evalpoly(v1_avg,\n                  (p_mean,\n                   f1))\n")),
      "T1 over three lines; line numbers kept.", (EP,)),
    V("base_evalpoly", "T5", F(fx(F2, "    f2 = Base.evalpoly(v1_avg, (p_mean, f1))\n")), "Base.evalpoly qualified.",
      (EP,)),
    V("sum_tuple", "T6", F(vsq("sum((specific_kin_ll, specific_kin_rr))")), "sum of a literal tuple.", (SS,)),
    V("sum_one_term", "T7", F(fx(RHO_AVG, "    rho_avg = 0.5 * sum((rho_ll + rho_rr,))\n")), "sum of a 1-tuple.",
      (SS,)),
    V("base_sum", "T8", F(vsq("Base.sum((specific_kin_ll, specific_kin_rr))")), "Base.sum qualified.", (SS,)),
    V("sum_generator_in", "T9", F(vsq("sum(kin[i] for i in 1:2)", KIN_SV)),
      "A generator over 1:2 indexing a local SVector.", (SS,)),
    V("sum_generator_eq", "T10", F(vsq("sum(kin[i] for i = 1:2)", KIN_TUP)), "`for i = 1:2` over a tuple.", (SS,)),
    V("sum_generator_elem", "T11", F(vsq("sum(kin[i] for i ∈ 1:2)", KIN_TUP)), "`for i ∈ 1:2`.", (SS,)),
    V("sum_generator_arith", "T12",
      F(fx(RHO_AVG, "    rho_avg = 0.5 * sum(rho_ll * (2 - i) + rho_rr * (i - 1) for i in 1:2)\n")),
      "The loop variable used arithmetically.", (SS,)),
    V("sum_generator_juxtaposed", "T13",
      F(fx(RHO_AVG, "    rho_avg = 0.5 * sum((2 - 1i) * rho_ll + (1i - 1) * rho_rr for i in 1:2)\n")),
      "Juxtaposition 1i: substituted as 1(k), never 1k.", (SS,)),
    V("nested", "T14",
      F(vsq("sum((evalpoly(v1_ll, (0, 0, 0.5)), evalpoly(v1_rr, (0, 0, 0.5))))")),
      "A sum of evalpolys: innermost first.", (EP, SS)),
    R("evalpoly_reversed", "T15", F(fx(F2, "    f2 = evalpoly(v1_avg, (f1, p_mean))\n")),
      "Reversed coefficients, read as written: f1 + p_mean * v1_avg.", (EP,)),
    R("sum_generator_short", "T16", F(vsq("sum(kin[i] for i in 1:1)", KIN_TUP)),
      "Only the left kinetic term.", (SS,)),
    V("muladd_scope", "T17", F(MT.wrap(FLUX_T1_T6), using=MUL), "A3 inside a file-level @muladd scope.",
      (MM, EP, SS)),
    V("svector_arguments", "T18",
      F(fx(MT.RET, "    return SVector(f1, evalpoly(v1_avg, (p_mean, f1)), f3)\n")),
      "An evalpoly as an SVector argument.", (EP,)),
    V("fragment", "T19", F(FLUX_T1_T6, fragment=True), "A3 in a fragment (A2's fragment rule).", (EP, SS, FR)),
    V("not_used", "T20", F(FLUX, extra="unused_poly(x) = evalpoly(x, (1.0, 2.0))\n"),
      "An evalpoly in a function the key never reads: rewritten, not touched, no tag.", (), frozen="VERIFIED",
      touched=False),
    V("reading_s", "T21", F(FLUX_T1_T6), "T1 + T6 under reading S.", (EP, SS), reading="S"),
    V("callee_sum", "T22", dict(F(FLUX), **{"src/equations.jl": EQ_SUM}), "A sum in cons2prim (a read callee).",
      (SS,)),
    V("nested_generator_shadow", "T23", F(vsq("sum(sum(kin[i] for i in 1:2) for i in 1:1)", KIN_TUP)),
      "The inner i shadows the outer one.", (SS,)),
    # ---- mutants
    U("coeffs_variable", "M1", F(fx(F2, "    coeffs = (p_mean, f1)\n    f2 = evalpoly(v1_avg, coeffs)\n")),
      "Coefficients from a variable: left as written.", "external call", touched=False),
    U("generator_nonliteral_bound", "M2", F(vsq("sum(kin[i] for i in 1:n)", KIN_TUP + "    n = 2\n")),
      "A non-literal bound.", None, touched=False),
    U("generator_length_bound", "M3", F(vsq("sum(kin[i] for i in 1:length(kin))", KIN_TUP)),
      "A bound length(kin).", None, touched=False),
    U("same_source_evalpoly", "M4", F(FLUX_T1, extra=FOO + "evalpoly(x, p::Foo) = p.a\n"),
      "A module-local evalpoly method: refused.", None, a3="refused"),
    U("same_source_sum", "M5", F(vsq("sum((specific_kin_ll, specific_kin_rr))"), extra=FOO + "sum(x::Foo) = x.a\n"),
      "A module-local sum method: refused.", None, a3="refused"),
    U("base_sum_method", "M6",
      F(vsq("sum((specific_kin_ll, specific_kin_rr))"), extra=FOO + "Base.sum(x::Foo) = x.a\n"),
      "A method added to Base.sum: refused (over-refusal by the plan's scope).", None, a3="refused"),
    U("ext_method", "M7", F(FLUX_T1, ext={"ext/ToyExt.jl": EXT_EVALPOLY}), "Base.evalpoly method in ext/: refused.",
      "external call", a3="refused"),
    U("binding_sum", "M8", F(vsq("sum((specific_kin_ll, specific_kin_rr))"), extra="const sum = +\n"),
      "A binding of sum: refused.", None, a3="refused"),
    U("local_named_sum", "M9",
      F(vsq("sum((specific_kin_ll, specific_kin_rr))"),
        extra="function total(a, b)\n    sum = a + b\n    return sum\nend\n"),
      "A local named sum in an unread function: refused (condition (ii) is source-wide).", "external call",
      a3="refused"),
    U("g0_evalpoly", "M10", F(FLUX_T1), "T1 under a float claim: G0.", "G0", claim="float", touched=True),
    U("g0_sum", "M11", F(vsq("sum((specific_kin_ll, specific_kin_rr))")), "T6 under a float claim: G0.", "G0",
      claim="float", touched=True),
    U("empty_tuple_evalpoly", "M12", F(fx(F2, "    f2 = f1 * v1_avg + p_mean + evalpoly(v1_avg, ())\n")),
      "evalpoly(x, ()) throws in Julia: left as written.", "external call", touched=False),
    U("empty_tuple_sum", "M13", F(vsq("specific_kin_ll + specific_kin_rr + sum(())")),
      "sum(()) throws in Julia: left as written.", "external call", touched=False),
    U("empty_range_sum", "M14", F(vsq("specific_kin_ll + specific_kin_rr + sum(kin[i] for i in 3:2)", KIN_TUP)),
      "A sum over an empty range throws in Julia: left as written.", None, touched=False),
    U("sum_function_argument", "M15", F(vsq("0.5 * sum(abs2, (v1_ll, v1_rr))")),
      "sum(f, itr): out of scope (entry, 4).", None, touched=False),
    U("qualified_other", "M16", F(fx(F2, "    f2 = PolyTools.evalpoly(v1_avg, (p_mean, f1))\n")),
      "A qualifier other than Base.", "external call", touched=False),
    U("sum_vector_literal", "M17", F(vsq("sum([specific_kin_ll, specific_kin_rr])")), "A vector literal.", None,
      touched=False),
    U("generator_filter", "M18", F(vsq("sum(kin[i] for i in 1:2 if i > 0)", KIN_TUP)), "A generator filter.", None,
      touched=False),
    U("generator_step", "M19", F(vsq("sum(kin[i] for i in 1:1:2)", KIN_TUP)), "A step range.", None,
      touched=False),
    U("generator_over_tuple", "M20", F(vsq("sum(k for k in kin)", KIN_TUP)), "A generator over a tuple.", None,
      touched=False),
    U("sum_keyword", "M21", F(vsq("sum((specific_kin_ll, specific_kin_rr); init = 0.0)")), "A keyword argument.",
      None, touched=False),
    U("evalpoly_vector_coeffs", "M22", F(fx(F2, "    f2 = evalpoly(v1_avg, [p_mean, f1])\n")),
      "Coefficients in a vector literal.", None, touched=False),
    U("evalpoly_splat", "M23", F(fx(F2, "    cs = (p_mean, f1)\n    f2 = evalpoly(v1_avg, (cs...,))\n")),
      "A splat in the coefficient tuple.", None, touched=False),
    U("evalpoly_macro", "M24", F(fx(F2, "    f2 = @evalpoly(v1_avg, p_mean, f1)\n")),
      "The @evalpoly macro is not A3: the reader's arithmetic-macro refusal.", "arithmetic macro", a3="inactive"),
    U("muladd_g0", "M25", F(MT.wrap(FLUX_T1_T6), using=MUL), "T17 under a float claim: G0.", "G0", claim="float",
      touched=True),
    U("sum_as_value", "M26",
      F(vsq("sum((specific_kin_ll, specific_kin_rr))"),
        extra="apply_to(f, x) = f(x)\ntwice_total(x) = apply_to(sum, (x, x))\n"),
      "sum named as a value in an unread function: refused (condition (ii), an over-refusal).", "external call",
      a3="refused"),
    U("generator_body_lambda", "M27", F(vsq("sum((x -> x)(kin[i]) for i in 1:2)", KIN_TUP)),
      "A lambda in the generator body.", None, touched=False),
    U("too_many_terms", "M28", F(vsq("specific_kin_ll + specific_kin_rr + sum(0 * v1_avg for i in 1:65)")),
      "65 terms, over the cap of 64.", None, touched=False),
]

# ---- part G: the A2 gap toys (A3 inactive on all of them)
EQ = MT.EQUATIONS.replace("{PRIM}", "SVector(rho, v1, p)")
EQ_VELOCITY = EQ + "\nvelocity(u, equations::CompressibleEulerEquations1D) = SVector(u[2] / u[1])\n"
EQ_PICK = EQ + "\n@inline pick(v, i::Integer) = v[i]\n"
D_VELOCITY = """    rho_ll, v1_unused_ll, p_ll = cons2prim(u_ll, equations)
    rho_rr, v1_unused_rr, p_rr = cons2prim(u_rr, equations)
    v1_ll = velocity(u_ll, equations)[orientation]
    v1_rr = velocity(u_rr, equations)[orientation]
"""
D_PICK = """    prim_ll = cons2prim(u_ll, equations)
    rho_ll = pick(prim_ll, orientation)
    v1_ll = pick(prim_ll, 2)
    p_ll = pick(prim_ll, 3)
    prim_rr = cons2prim(u_rr, equations)
    rho_rr = pick(prim_rr, orientation)
    v1_rr = pick(prim_rr, 2)
    p_rr = pick(prim_rr, 3)
"""
GAP_RULE = "A2 [ctor:SVector] gap toy"


def GV(id_, entry, fs, why, verdict="VERIFIED", frozen="VERIFIED", a2="admitted"):
    return T(id_, entry, fs, verdict, None, why, "inactive", tags=(SV, HM), absent=A3_TAGS + (FR,), scope=(S_LN,),
             frozen=frozen, a2=a2, rule=GAP_RULE)


GAP = [
    GV("swapped_rho_p_cons2prim", "G1", F(prim="SVector(p, v1, rho)"),
       "cons2prim returns (p, v1, rho); density and pressure trade places, positivity survives; not EC, not "
       "consistent.", verdict="REFUTED", frozen="REFUTED"),
    T("two_a2_failures", "G2",
      F(MT.flux(ret="    w = SVector(f1, f2, f3)\n    g1 = w[orientation]\n"
                    "    return StaticArrays.SVector(g1, w[2], w[3])\n")),
      "UNKNOWN", "external call",
      "(vi) found before (iii) in one function; the reported code is (iii)'s, the first in the order (i)-(vii).",
      "inactive", absent=A3_TAGS + (SV, FR), frozen="VERIFIED", a2="refused", rule=GAP_RULE),
    GV("orientation_index_call_result", "G3",
       dict(F(MT.flux(destruct=D_VELOCITY)), **{"src/equations.jl": EQ_VELOCITY}),
       "The known gap: an orientation index on a callee's SVector result is not followed by (vi); the frozen "
       "reading (Julia's, orientation = 1) stands."),
    GV("orientation_index_through_parameter", "G4",
       dict(F(MT.flux(destruct=D_PICK)), **{"src/equations.jl": EQ_PICK}),
       "The known gap: the orientation index reaches the SVector through another function's parameter."),
]


def write_set(out: Path, toys: list) -> int:
    if out.exists():
        shutil.rmtree(out)
    manifest = []
    for t in toys:
        d = out / t["id"]
        for rel, text in t["files"].items():
            p = d / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
        manifest.append({k: v for k, v in t.items() if k != "files"} | {"files": sorted(t["files"])})
    (out / "MANIFEST.json").write_text(json.dumps({"toys": manifest}, indent=1, ensure_ascii=False) + "\n",
                                       encoding="utf-8")
    return len(manifest)


def write():
    return write_set(OUT, TOYS), write_set(OUT_GAP, GAP)


if __name__ == "__main__":
    print(write(), "toys in", OUT, OUT_GAP)
