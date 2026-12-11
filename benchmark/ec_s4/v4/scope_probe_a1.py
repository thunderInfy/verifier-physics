"""Reader v4, A1 round 3, step 1 (investigation, no code change): the scope the @muladd pre-pass computes for
`@muladd <annotation> function` and for multi-line expression-level `@muladd`, against the Julia meaning (a macro
applies to the whole next expression).

Part 1: short sources, the pre-pass's scope (first and last line, form) per case, and for the annotation-prefixed
function forms the token index where the statement-end parse (ec_jl.stmt_end, which that form goes through) ends the
scope next to the index just past the `end` matching the `function` keyword (ec_jl.match_end).
Part 2: toy-shaped mini-packages (make_toys_a1 helpers) through tripwire_v4 + the pre-pass + the v4 reader: verdict,
tags, pre-pass state, scopes, rewritten calls, refusals. A dev probe: nothing here is a toy or an expectation.

    uv run python benchmark/ec_s4/v4/scope_probe_a1.py [--out FILE]      # prints; --out writes a markdown record
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_toys_a1 as M  # noqa: E402
import muladd_prepass as P  # noqa: E402
import tripwire_v4 as TW  # noqa: E402

J = P.J
U = "using MuladdMacro\n"

SOURCES = {
    "fn_if_first": "@muladd @inline function f(a, b, c)\n    if a < 0 error(\"x\") end\n    y = a * b + c\n"
                   "    return y\nend\nz = 1\n",
    "fn_assign_first": "@muladd @inline function f(a, b, c)\n    t = 1\n    y = a * b + c\n    return y\nend\nz = 1\n",
    "fn_let_first": "@muladd @inline function f(a, b, c)\n    t = let s = a; s end\n    y = a * b + c\n    return y\n"
                    "end\nz = 1\n",
    "fn_nested_begin_for_if": "@muladd @inline function f(a, b, c)\n    s = 0.0\n    begin\n        for i in 1:3\n"
                              "            if i > 1\n                s += a * b + c\n            else\n"
                              "                s -= c\n            end\n        end\n    end\n    return s\nend\nz = 1\n",
    "fn_inbounds_inline": "@muladd @inbounds @inline function f(a, b, c)\n    t = 1\n    return a * b + c\nend\nz = 1\n",
    "fn_one_line_end_semicolon": "@muladd @inline function f(a, b, c) a * b + c end; z = 1\nw = 2\n",
    "fn_bare_declaration": "@muladd @inline function f end\nz = 1\n",
    "one_line_method": "@muladd @inline f(a, b, c) = a * b + c\nz = 1\n",
    "one_line_method_where": "@muladd @inline f(a::T, b::T, c::T) where {T} = a * b + c\nz = 1\n",
    "annotation_then_newline": "@muladd @inline\nfunction f(a, b, c)\n    a * b + c\nend\n",
    "expr_open_group_paren": "function g(a, b, c, d)\n    y = @muladd (a * b +\n        c * d)\n    z = 1\n    return y\nend\n",
    "expr_open_call_paren": "function g(a, b, c, d)\n    y = @muladd foo(a * b,\n        c * d)\n    z = 1\n    return y\n"
                            "end\n",
    "expr_trailing_op": "function g(a, b, c, d)\n    y = @muladd a * b +\n        c * d\n    z = 1\n    return y\nend\n",
    "expr_trailing_op_twice": "function g(a, b, c, d)\n    y = @muladd a * b +\n        c * d -\n        a\n    z = 1\n"
                              "    return y\nend\n",
    "expr_trailing_op_eol_comment": "function g(a, b, c, d)\n    y = @muladd a * b + # c\n        c * d\n    z = 1\n"
                                    "    return y\nend\n",
    "expr_trailing_op_comment_line": "function g(a, b, c, d)\n    y = @muladd a * b +\n        # a comment line\n"
                                     "        c * d\n    z = 1\n    return y\nend\n",
    "expr_trailing_op_blank_line": "function g(a, b, c, d)\n    y = @muladd a * b +\n\n        c * d\n    z = 1\n"
                                   "    return y\nend\n",
    "expr_leading_op_next_line": "function g(a, b, c, d)\n    y = @muladd a * b\n        + c * d\n    z = 1\n"
                                 "    return y\nend\n",
    "stmt_assign_trailing_op": "function g(a, b, c, d)\n    @muladd y = a * b +\n        c * d\n    z = 1\n    return y\n"
                               "end\n",
}


def ends(src):
    """For each annotation-prefixed `@muladd ... function`: (stmt_end index, match_end index of `function`)."""
    toks = J.tokenize(src)
    out = []
    for i in P.applications(toks):
        k = i + 1
        f = k
        while toks[f].kind == "macro":
            f += 1
        if f > k and toks[f].kind == "kw" and toks[f].text == "function":
            out.append((J.stmt_end(toks, k), J.match_end(toks, f), [t.line for t in toks][J.match_end(toks, f) - 1]))
    return out


SIG = "equations::CompressibleEulerEquations1D)\n"
LATE_CALL = "    f2 = muladd(f1, v1_avg, p_mean)\n"
CALL3 = f"muladd(f1 * 0.5, {M.INV}, -f1 * 0.5 * velocity_square_avg)"
ONE_LINE_MATH = M.LN_MEAN + "\n@muladd @inline avg(x, y) = 0.5 * x + 0.5 * y\n"
UNREAD_LOOP = ("@muladd @inline function sum_sq(x)\n    s = zero(eltype(x))\n    for i in eachindex(x)\n"
               "        s += x[i] * x[i]\n    end\n    return @fastmath sqrt(s)\nend\n")


def first(stmt, **kw):
    return M.flux(**kw).replace(SIG, SIG + stmt, 1)


def avg_flux():
    return M.flux().replace("v1_avg = 0.5 * (v1_ll + v1_rr)", "v1_avg = avg(v1_ll, v1_rr)")


PACKAGES = {
    "pkg_fn_assign_first": (M.files(first("    half = 0.5\n", head="@muladd @inline", f2=LATE_CALL)), "reals"),
    "pkg_fn_let_first": (M.files(first("    half = let h = 0.5; h end\n", head="@muladd @inline", f2=LATE_CALL)),
                         "reals"),
    "pkg_fn_let_first_float": (M.files(first("    half = let h = 0.5; h end\n", head="@muladd @inline",
                                             f2=LATE_CALL)), "float"),
    "pkg_fn_if_first": (M.files(first("    if orientation != 1 throw(ArgumentError(\"1D\")) end\n",
                                      head="@muladd @inline", f2=LATE_CALL)), "reals"),
    "pkg_fn_nested_begin_if": (M.files(M.flux(head="@muladd @inline", body="    half = 0.5\n    begin\n"
                                              "        if orientation == 1\n    " + M.F1 + "        end\n"
                                              + LATE_CALL.replace("    ", "        ") + "    end\n" + M.F3)),
                               "reals"),
    "pkg_fn_nested_for": (M.files(M.flux(head="@muladd @inline", body="    half = 0.5\n    s = 0.0\n"
                                         "    for i in 1:2\n        s += half\n    end\n" + M.F1 + LATE_CALL + M.F3)),
                          "reals"),
    "pkg_fn_inbounds_inline": (M.files(first("    half = 0.5\n", head="@muladd @inbounds @inline", f2=LATE_CALL)),
                               "reals"),
    "pkg_fn_fastmath_late": (M.files(first("    half = 0.5\n", head="@muladd @inline",
                                           f3=f"    f3 = @fastmath(f1 * 0.5 * ({M.INV} - velocity_square_avg) + "
                                              "f2 * v1_avg)\n")), "reals"),
    "pkg_unread_fn_loop_then_fastmath": (M.files(M.FLUX_PLAIN + "\n" + UNREAD_LOOP), "reals"),
    "pkg_one_line_method": (M.files(avg_flux(), math=ONE_LINE_MATH), "reals"),
    "pkg_one_line_method_then_fastmath": (M.files(avg_flux(), math=ONE_LINE_MATH + "\nsq_fast(x) = @fastmath x * x\n"),
                                          "reals"),
    "pkg_expr_call_open_paren": (M.files(M.flux(f3=f"    f3 = @muladd f2 * v1_avg + muladd(f1 * 0.5, {M.INV},\n"
                                                   "                                       "
                                                   "-f1 * 0.5 * velocity_square_avg)\n")), "reals"),
    "pkg_expr_group_open_paren": (M.files(M.flux(f3=f"    f3 = @muladd (f2 * v1_avg +\n          {CALL3})\n")),
                                  "reals"),
    "pkg_expr_trailing_op": (M.files(M.flux(f3=f"    f3 = @muladd f2 * v1_avg +\n         {CALL3}\n")), "reals"),
    "pkg_expr_trailing_op_comment_line": (M.files(M.flux(f3=f"    f3 = @muladd f2 * v1_avg +\n"
                                                            f"         # the energy part\n         {CALL3}\n")),
                                          "reals"),
    "pkg_expr_trailing_op_blank_line": (M.files(M.flux(f3=f"    f3 = @muladd f2 * v1_avg +\n\n         {CALL3}\n")),
                                        "reals"),
    "pkg_expr_trailing_op_comment_line_fastmath": (
        M.files(M.flux(f3=f"    f3 = @muladd f2 * v1_avg +\n         # the energy part\n"
                          f"         @fastmath(f1 * 0.5 * ({M.INV} - velocity_square_avg))\n")), "reals"),
    "pkg_no_muladd_trailing_op_comment_line": (
        M.files(M.flux(f3=f"    f3 = f2 * v1_avg +\n         # the energy part\n"
                          f"         f1 * 0.5 * ({M.INV} - velocity_square_avg)\n")), "reals"),
}


def main(out):
    L = ["# A1 round 3, step 1: the scope the pre-pass computes (dev probe, no code change)", "",
         "Generated by `uv run python benchmark/ec_s4/v4/scope_probe_a1.py --out "
         "benchmark/ec_s4/v4/out/SCOPE_PROBE_R3.md` on the pre-pass as of the round-2 records "
         f"(muladd_prepass.py unchanged). Each source below is prefixed with `{U.strip()}`.", "",
         "## Part 1: short sources", "",
         "| case | scopes (first line, last line, form) | refused | annotation function: stmt_end / match_end "
         "index (line of `end`) |", "|---|---|---|---|"]
    for name, src in SOURCES.items():
        src = U + src
        pp = P.prepass({"src/x.jl": src})
        sc = [(s["line"], s["last_line"], s["form"]) for s in pp.get("scopes", [])]
        ref = "; ".join(x["why"] for x in pp.get("refused", []))
        e = ", ".join(f"{a} / {b} (line {ln})" for a, b, ln in ends(src))
        L.append(f"| {name} | {sc} | {ref} | {e} |")
    L += ["", "## Part 2: toy-shaped packages (tripwire_v4 + pre-pass + v4 reader, key flux_toy, PRIMARY)", "",
          "| case | claim | counted (reason code) | tags | pre-pass | scopes (file, first, last, form) | calls "
          "rewritten | refused |", "|---|---|---|---|---|---|---|---|"]
    for name, (fs, claim) in PACKAGES.items():
        pp = P.prepass(fs)
        r = P.check_key(fs, "src/flux.jl", "euler1d", claim=claim, name="flux_toy", reading="PRIMARY",
                        direction="orientation")
        g = TW.combine(TW.judge_package(fs, {}), r)
        sc = [(s["file"], s["line"], s["last_line"], s["form"]) for s in pp.get("scopes", [])]
        L.append(f"| {name} | {claim} | {g['verdict']} ({g['reason_code']}) | {' '.join(g['tags'])} | {pp['state']} "
                 f"| {sc} | {len(pp.get('calls', []))} | {'; '.join(x['why'] for x in pp.get('refused', []))} |")
    text = "\n".join(L) + "\n"
    print(text)
    if out:
        Path(out).write_text(text)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    main(ap.parse_args().out)
