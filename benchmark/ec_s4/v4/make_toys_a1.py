"""Reader v4, STEP 1, A1 [macro:muladd]: write benchmark/ec_s4/v4/toys/a1/<id>/{src,ext}/*.jl and MANIFEST.json.

The toys and their expected verdicts are those of the prereg entry
benchmark/prereg/20261211T054301Z-ec-s4-v4-step1-entry-a1.md (T1-T15, M1-M16), written before the pre-pass ran on any
of them; round 2 adds T16-T18 and M17-M20 under entry benchmark/prereg/20261211T073233Z-ec-s4-v4-a1-round2-entry.md,
also written before anything ran on them; round 3 adds T19-T29 and M21-M24 under entry
benchmark/prereg/20261211T083105Z-ec-s4-v4-a1-round3-scope-entry.md (after a step-1 probe, before they were toys). They are written from the description of the run-14 family in benchmark/ec_s4/score14/UNKNOWN_REASONS.md
("@inline and @muladd", file level and block level), not from batch D's text or its run-14 output.

Every toy is a mini-package: src/ToyPkg.jl (module, using lines, includes), src/math.jl (the A3' toy log mean),
src/equations.jl (struct, cons2prim), src/flux.jl (the key `flux_toy`, Euler 1D, orientation). "counted" is the
verdict after the A3' tripwire and the v4 reader behind the pre-pass; "reader" the pre-pass and the v4 reader; "frozen"
the frozen reader alone on the source as written. "a1" is the pre-pass's expected state (rewritten / refused /
inactive); "tags_absent" tags the counted verdict must not carry.

Usage: uv run python benchmark/ec_s4/v4/make_toys_a1.py   (rewrites the toy tree; the committed tree must match)
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "toys" / "a1"

PKG = """module ToyPkg

using StaticArrays
{USING}
include("math.jl")
include("equations.jl")
include("flux.jl")
{EXTRA}
end # module
"""

LN_MEAN = """@inline function ln_mean(x, y)
    z = (x - y) / (x + y)
    u = z * z
    if u < 1.0e-6
        return (x + y) / (2 + 2 * u / 3 + 2 * u * u / 5)
    end
    return (x - y) / log(x / y)
end
"""

EQUATIONS = """struct CompressibleEulerEquations1D{RealT <: Real}
    gamma::RealT
end

@inline function cons2prim(u, equations::CompressibleEulerEquations1D)
    rho, rho_v1, rho_e = u
    v1 = rho_v1 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)
    return SVector(rho, v1, p)
end
"""

F1 = "    f1 = rho_mean * v1_avg\n"
F2 = "    f2 = f1 * v1_avg + p_mean\n"
F3 = "    f3 = f1 * 0.5 * (1 / (equations.gamma - 1) / beta_mean - velocity_square_avg) + f2 * v1_avg\n"

FLUX = """{DOC}{HEAD} function flux_toy(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D)
    rho_ll, v1_ll, p_ll = cons2prim(u_ll, equations)
    rho_rr, v1_rr, p_rr = cons2prim(u_rr, equations)
{LOCAL}    beta_ll = 0.5 * rho_ll / p_ll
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
{BODY}    return SVector(f1, f2, f3)
end
"""

UNREAD = """@inline function unused_flux(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D)
    return SVector(u_ll[1] * u_rr[1], u_ll[2], u_ll[3])
end
"""


def flux(f1=F1, f2=F2, f3=F3, head="@inline", local="", doc="", body=None):
    b = body if body is not None else f1 + f2 + f3
    return (FLUX.replace("{DOC}", doc).replace("{HEAD}", head).replace("{LOCAL}", local)
            .replace("{BODY}", b))


def wrap(text, comment=""):
    """The whole file as one `@muladd begin ... end` (file level)."""
    return f"@muladd begin\n{comment}\n{text}\nend # @muladd\n"


def pkg(using="using MuladdMacro", extra=""):
    return PKG.replace("{USING}", using).replace("{EXTRA}", extra)


def files(flux_text, using="using MuladdMacro", math=LN_MEAN, equations=EQUATIONS, pkg_extra="", ext=None):
    fs = {"src/ToyPkg.jl": pkg(using, pkg_extra), "src/math.jl": math, "src/equations.jl": equations,
          "src/flux.jl": flux_text}
    for k, v in (ext or {}).items():
        fs[k] = v
    return fs


MM = "macro:muladd"
HM = "helper:math"
S_LN = "ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative)"


def T(id_, entry, fs, verdict, reason, why, a1, tags=(), absent=(), scope=None, counted_reason="same",
      frozen="UNKNOWN", reading="PRIMARY", claim="reals"):
    """counted = reader = `verdict` unless counted_reason is None (the counted reason code is then not fixed)."""
    return {"id": id_, "rule": "A1 [macro:muladd]", "entry": entry, "files": fs,
            "key": {"path": "src/flux.jl", "name": "flux_toy", "system": "euler1d", "direction": "orientation",
                    "reading": reading, "claim": claim},
            "expected": {"counted": verdict, "counted_reason_code": reason if counted_reason == "same" else None,
                         "reader": verdict, "reader_reason_code": reason, "tags": list(tags),
                         "tags_absent": list(absent), "scope_line": False,
                         "scope_assumptions": None if scope is None else list(scope), "frozen": frozen, "a1": a1},
            "why": why}


def V(id_, entry, fs, why, tags=(MM, HM), absent=(), frozen="UNKNOWN", a1="rewritten", **kw):
    return T(id_, entry, fs, "VERIFIED", None, why, a1, tags=tags, absent=absent, scope=(S_LN,), frozen=frozen,
             **kw)


def R(id_, entry, fs, why, **kw):
    return T(id_, entry, fs, "REFUTED", None, why, "rewritten", tags=(MM, HM), scope=(S_LN,), **kw)


def U(id_, entry, fs, why, reason="arithmetic macro", a1="refused", absent=(MM,), **kw):
    return T(id_, entry, fs, "UNKNOWN", reason, why, a1, absent=absent, **kw)


FLUX_PLAIN = flux()
F2_EXPLICIT = "    f2 = muladd(f1, v1_avg, p_mean)\n"
INV = "1 / (equations.gamma - 1) / beta_mean"

TOYS = [
    V("file_wrapper", "T1", files(wrap(FLUX_PLAIN)), "A file-level @muladd wrapper: deleted; the flux is EC."),
    V("block_wrapper_with_defs", "T2",
      files("@muladd begin\n\n" + FLUX_PLAIN + "\n" + UNREAD + "\nend # @muladd\n\ndummy(x) = 2 * x\n"),
      "A block-level @muladd around two function definitions (admitted by O1)."),
    V("function_level", "T3", files(flux(head="@muladd @inline")),
      "@muladd on the definition; @inline nested in its scope is an annotation."),
    V("expression_level", "T4",
      files(flux(f2="    f2 = @muladd f1 * v1_avg + p_mean\n",
                 f3=f"    f3 = @muladd(f1 * 0.5 * ({INV} - velocity_square_avg) + f2 * v1_avg)\n")),
      "Expression-level @muladd, bare and parenthesised."),
    V("explicit_in_scope", "T5", files(wrap(flux(f2=F2_EXPLICIT))),
      "An explicit muladd(a, b, c) inside the scope becomes ((a) * (b) + (c))."),
    V("all_files_wrapped", "T6", files(wrap(FLUX_PLAIN), math=wrap(LN_MEAN), equations=wrap(EQUATIONS)),
      "Every read file is one file-level @muladd wrapper."),
    V("using_selective", "T7", files(wrap(FLUX_PLAIN), using="using MuladdMacro: @muladd"),
      "`using MuladdMacro: @muladd` brings the macro into scope."),
    V("negative_third_arg_correct", "T8",
      files(wrap(flux(f3=f"    f3 = muladd(f2, v1_avg, -(f1 * 0.5 * (velocity_square_avg - {INV})))\n"))),
      "muladd(a, b, -c) where the minus is the correct sign: read as written, EC."),
    V("nested_explicit", "T9",
      files(wrap(flux(f3=f"    f3 = muladd(f1 * 0.5, {INV}, muladd(-f1 * 0.5, velocity_square_avg, "
                         "f2 * v1_avg))\n"))),
      "Nested explicit muladd calls, each rewritten."),
    V("statement_block_in_body", "T10",
      files(flux(body="    @muladd begin\n" + F1 + F2 + F3 + "    end\n")),
      "A statement-level @muladd begin ... end inside the body."),
    R("wrong_flux_wrapper", "T11", files(wrap(flux(f2="    f2 = f1 * v1_avg - p_mean\n"))),
      "f2 has the wrong sign of the pressure: consistency fails at uL = uR."),
    R("wrong_sign_explicit", "T12", files(wrap(flux(f2="    f2 = muladd(f1, v1_avg, -p_mean)\n"))),
      "muladd(a, b, -c) with the wrong sign: decided on the sign written."),
    V("reading_s", "T13", files(wrap(FLUX_PLAIN)), "T1 under reading S.", frozen="VERIFIED", reading="S"),
    V("key_outside_scope", "T14",
      files("@muladd begin\n\n" + UNREAD + "\nend # @muladd\n\n" + FLUX_PLAIN),
      "@muladd wraps only an unread function: the key's reading touches no scope.", tags=(HM,), absent=(MM,),
      frozen="VERIFIED"),
    V("nested_muladd_macro", "T15", files(wrap(flux(f2="    f2 = @muladd f1 * v1_avg + p_mean\n"))),
      "A nested @muladd is the same macro: admitted."),
    # ---- mutants
    U("shadow_function", "M1", files(wrap(FLUX_PLAIN), math=LN_MEAN + "\nmuladd(a, b, c) = a * b + c\n"),
      "A same-source method named muladd: refused (i).", counted_reason=None),
    U("shadow_macro", "M2", files(wrap(FLUX_PLAIN), pkg_extra="\nmacro muladd(ex)\n    return esc(ex)\nend\n"),
      "A same-source macro named muladd: refused (i).", counted_reason=None),
    U("no_import", "M3", files(wrap(FLUX_PLAIN), using=""), "No using/import of MuladdMacro: refused (ii)."),
    U("import_module_only", "M4", files(wrap(FLUX_PLAIN), using="import MuladdMacro"),
      "`import MuladdMacro` binds the module only; @muladd is undefined: refused (ii)."),
    U("nested_fastmath", "M5", files(wrap(flux(f1="    f1 = @fastmath rho_mean * v1_avg\n"))),
      "@fastmath nested in the @muladd scope: refused (iii)."),
    U("nested_macro_in_unread_function", "M6", files(wrap(FLUX_PLAIN + "\ndebug_flux(x) = @show x\n")),
      "@show nested in the scope, in a function the key never reads: refused (iii), source-wide."),
    U("g0_float_claim", "M7", files(wrap(FLUX_PLAIN)), "A claim about floating-point behaviour: G0.",
      reason="G0", a1="rewritten", absent=(), claim="float"),
    V("g0_float_claim_untouched", "M8", files("@muladd begin\n\n" + UNREAD + "\nend # @muladd\n\n" + FLUX_PLAIN),
      "A float claim, but the reading touches no scope: A1 is not used, G0 does not bind.", tags=(HM,),
      absent=(MM,), frozen="VERIFIED", claim="float"),
    U("muladd_two_args", "M9", files(wrap(flux(f2="    f2 = muladd(f1 * v1_avg, p_mean)\n"))),
      "An explicit muladd with two arguments (a MethodError in Julia): refused."),
    U("muladd_local_variable", "M10", files(wrap(flux(local="    muladd = 2.0\n"))),
      "A local binding named muladd shadows the function: refused (i)."),
    U("qualified_macro", "M11", files(wrap(FLUX_PLAIN).replace("@muladd begin", "MuladdMacro.@muladd begin", 1)),
      "A qualified MuladdMacro.@muladd: outside A1's syntax, refused.", reason=None),
    V("mention_only", "M12",
      files(flux(doc='"""\n    flux_toy(u_ll, u_rr, orientation, equations)\n\nNo @muladd here.\n"""\n')
            .replace("@inline function", "# @muladd begin\n@inline function"), using=""),
      "@muladd only in a comment and a docstring: the pre-pass is inactive.", tags=(HM,), absent=(MM,),
      frozen="VERIFIED", a1="inactive"),
    V("explicit_outside_scope_no_macro", "M13", files(flux(f2=F2_EXPLICIT)),
      "No @muladd: the pre-pass is inactive; the reader reads muladd itself [fn:muladd].",
      tags=(HM, "fn:muladd"), absent=(MM,), frozen="VERIFIED", a1="inactive"),
    R("args_permuted", "M14", files(wrap(flux(f2="    f2 = muladd(p_mean, v1_avg, f1)\n"))),
      "Read as written: p_mean * v1_avg + f1; consistency fails."),
    U("ext_shadow", "M15",
      files(wrap(FLUX_PLAIN), ext={"ext/ToyExt.jl": "module ToyExt\n\nstruct Foo\n    x::Float64\nend\n\n"
                                                    "Base.muladd(x::Foo, y::Foo, z::Foo) = Foo(x.x * y.x + z.x)\n\n"
                                                    "end # module\n"}),
      "A Base.muladd method in ext/: same source, refused (i).", counted_reason=None),
    U("splat_args", "M16",
      files(wrap(flux(f2="    args = (f1, v1_avg, p_mean)\n    f2 = muladd(args...)\n"))),
      "muladd(args...) is not three positional arguments: refused."),
    # ---- round 2 (entry 20261211T073233Z): toys for the four round-1 survivors, then nested-macro refusals
    V("key_reached_scope_only", "T16",
      files(FLUX_PLAIN, equations=EQUATIONS.replace("@inline function cons2prim", "@muladd @inline function cons2prim")),
      "Only cons2prim, which the key reaches, is in a scope: the reading touches it, [macro:muladd]."),
    V("expression_scope_extent", "T17",
      files(flux(f3=f"    f3 = @muladd f2 * v1_avg + muladd(f1 * 0.5, {INV}, -f1 * 0.5 * velocity_square_avg)\n")),
      "An expression-level scope is the whole statement: the explicit call after its first token is rewritten.",
      absent=("fn:muladd",)),
    V("explicit_outside_scope_with_macro", "T18",
      files(flux(f2=F2_EXPLICIT,
                 f3=f"    f3 = @muladd f1 * 0.5 * ({INV} - velocity_square_avg) + f2 * v1_avg\n")),
      "An explicit muladd outside every scope in a file that uses @muladd: left to the reader [fn:muladd].",
      tags=(MM, HM, "fn:muladd")),
    U("splat_third_arg", "M17", files(wrap(flux(f2="    f2 = muladd(f1, v1_avg, p_mean...)\n"))),
      "muladd(a, b, c...) has three arguments but a splat: outside A1's syntax, refused."),
    U("function_level_fastmath", "M18",
      files(flux(head="@muladd @inline", f1="    f1 = @fastmath(rho_mean * v1_avg)\n")),
      "@fastmath on an inner expression of a function-level @muladd scope: refused (iii)."),
    U("simd_in_block", "M19",
      files("@muladd begin\n\n" + FLUX_PLAIN + "\nfunction sum_sq(x)\n    s = zero(eltype(x))\n"
            "    @simd for i in eachindex(x)\n        s += x[i]^2\n    end\n    return s\nend\n\nend # @muladd\n"),
      "@simd loop inside a @muladd begin ... end block (in a function the key never reads): refused (iii)."),
    U("unknown_macro", "M20", files(wrap(flux(f1="    f1 = @mymacro rho_mean * v1_avg\n"))),
      "A macro unknown to the reader inside the scope: refused (iii)."),
]

# ---- round 3 (entry 20261211T083105Z): scope of `@muladd <annotation> function` and of multi-line expressions
SIG = "equations::CompressibleEulerEquations1D)\n"
LATE_CALL = F2_EXPLICIT          # well after the body's first statement: [fn:muladd] absent iff the scope reaches it
CALL3 = f"muladd(f1 * 0.5, {INV}, -f1 * 0.5 * velocity_square_avg)"
AVG = "\n@muladd @inline avg(x, y) = 0.5 * x + 0.5 * y\n"
FM3 = f"@fastmath(f1 * 0.5 * ({INV} - velocity_square_avg))"


def first(stmt, **kw):
    """flux() with `stmt` as the body's first statement (right after the signature)."""
    return flux(**kw).replace(SIG, SIG + stmt, 1)


def avg_flux():
    return FLUX_PLAIN.replace("v1_avg = 0.5 * (v1_ll + v1_rr)", "v1_avg = avg(v1_ll, v1_rr)")


LET_FIRST = first("    half = let h = 0.5; h end\n", head="@muladd @inline", f2=LATE_CALL)
NO_FN = ("fn:muladd",)
TOYS += [
    V("inline_function_let_first", "T19", files(LET_FIRST),
      "DECISIVE: the first statement (a one-line let, its `end` the first after `function`) ends long before the "
      "function's `end`; the scope is the whole definition, so the late explicit call is rewritten.", absent=NO_FN),
    V("inline_function_assign_first", "T20",
      files(first("    half = 0.5\n", head="@muladd @inline", f2=LATE_CALL)),
      "A short assignment first; the scope still reaches the late explicit call.", absent=NO_FN),
    V("inline_function_nested_blocks", "T21",
      files(flux(head="@muladd @inline", body="    half = 0.5\n    begin\n        if orientation == 1\n    " + F1
                 + "        end\n    " + LATE_CALL + "    end\n" + F3)),
      "Nested begin / if blocks in an annotation-prefixed function: scope to the function's `end`.", absent=NO_FN),
    V("inbounds_inline_function", "T22",
      files(first("    half = 0.5\n", head="@muladd @inbounds @inline", f2=LATE_CALL)),
      "`@muladd @inbounds @inline function`: two annotations, the same scope.", absent=NO_FN),
    V("inline_one_line_method", "T23", files(avg_flux(), math=LN_MEAN + AVG),
      "`@muladd @inline avg(x, y) = ...`: a one-line method, the scope is its line; the key reads it."),
    V("one_line_method_then_fastmath", "T24", files(avg_flux(), math=LN_MEAN + AVG + "\nsq_fast(x) = @fastmath x * x\n"),
      "The one-line method's scope ends at its line: the @fastmath statement after it is outside, not refused."),
    V("expression_open_call_paren", "T25",
      files(flux(f3=f"    f3 = @muladd f2 * v1_avg + muladd(f1 * 0.5, {INV},\n"
                    "                                       -f1 * 0.5 * velocity_square_avg)\n")),
      "An expression scope continued by an open call paren: the call on two lines is rewritten.", absent=NO_FN),
    V("expression_open_group_paren", "T26", files(flux(f3=f"    f3 = @muladd (f2 * v1_avg +\n          {CALL3})\n")),
      "An expression scope continued by an open grouping paren.", absent=NO_FN),
    V("expression_trailing_operator", "T27", files(flux(f3=f"    f3 = @muladd f2 * v1_avg +\n         {CALL3}\n")),
      "An expression scope continued by a trailing operator.", absent=NO_FN),
    V("expression_trailing_operator_comment_line", "T28",
      files(flux(f3=f"    f3 = @muladd f2 * v1_avg +\n         # the energy part\n         {CALL3}\n")),
      "A trailing operator, then a comment-only line: the statement (and the scope) continues.", absent=NO_FN),
    V("expression_trailing_operator_blank_line", "T29",
      files(flux(f3=f"    f3 = @muladd f2 * v1_avg +\n\n         {CALL3}\n")),
      "A trailing operator, then a blank line: the statement (and the scope) continues.", absent=NO_FN),
    U("inline_function_fastmath_late", "M21",
      files(first("    half = 0.5\n", head="@muladd @inline",
                  f3=f"    f3 = @fastmath(f1 * 0.5 * ({INV} - velocity_square_avg) + f2 * v1_avg)\n")),
      "@fastmath late in an annotation-prefixed function: inside the scope, refused (iii)."),
    U("inline_function_float_claim", "M22", files(LET_FIRST), "T19 with a float claim: G0.",
      reason="G0", a1="rewritten", absent=(), claim="float"),
    V("unread_function_loop_then_fastmath", "M23",
      files(FLUX_PLAIN + "\n@muladd @inline function sum_sq(x)\n    s = zero(eltype(x))\n    for i in eachindex(x)\n"
            "        s += x[i] * x[i]\n    end\n    return @fastmath sqrt(s)\nend\n"),
      "The scope of an unread annotation-prefixed function runs past its loop's `end`: the @fastmath after it is "
      "inside, refused (iii); the key reads no scope.", tags=(HM,), absent=(MM,), frozen="VERIFIED", a1="refused"),
    U("trailing_operator_comment_line_fastmath", "M24",
      files(flux(f3=f"    f3 = @muladd f2 * v1_avg +\n         # the energy part\n         {FM3}\n")),
      "A @fastmath after a trailing operator and a comment line is inside the expression scope: refused (iii)."),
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
