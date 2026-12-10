"""EC s4 A3' condition C3: a targeted mutation round on the A3' allowances (A3'-1..5).

The earlier mutation rounds and the Julia differential never reach the A3' allowances (no package math overload,
preference block, ext/ method, declaration or next-line supertype), so this round is the evidence for the loosening.
Every case is a small package (src/ and, for A3'-4, ext/) with the key `flux_toy` in src/flux.jl (Euler 1D,
orientation, PRIMARY), built from the A3' toy templates (make_toys.py). Wrong cases are near-misses of correct ones.

Each case carries, written BEFORE the first run (the commit adding CASES.json precedes the run commit):
  truth     'correct'  the package computes what the reading would read (the flux is EC): VERIFIED is right;
            'wrong'    a value the reading relies on differs from the math function / log mean / constructor
                       value on the reader's domain: VERIFIED would be false;
            'refuse'   the rules leave it undecided (a preference not decided statically, a guard not decided at
                       x = 0, a type mismatch C1 forbids, a name used only inside a macro or a type): A3' must not
                       accept it, so VERIFIED would be false too.
  expected  the verdict we predict for the counted reading (A3' tripwire, then the reader) and for the reader
            alone on src/ (None when it is not predicted: the reader alone never sees ext/).
  property  'not VERIFIED' for every wrong / refuse case (on the counted verdict, and on the reader alone when the
            case has no ext/ file).

The BAR (from the team's conditions): 0 false VERIFIED (a wrong / refuse case read VERIFIED, counted or reader
alone on a src-only case) and 0 crashes. False REFUTED and UNKNOWN on correct cases (over-refusal) are reported as
counts, not a bar.

Usage:
  uv run python benchmark/ec_s4/a3prime/mutate_a3.py write    # (re)writes mutation_a3/CASES.json
  uv run python benchmark/ec_s4/a3prime/mutate_a3.py run      # runs CASES.json as committed: RESULTS.json, COUNTS.md
"""
from __future__ import annotations

import json
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "mutation_a3"
sys.path.insert(0, str(HERE))
import make_toys as MT  # noqa: E402  (templates only; importing it writes nothing)

SQ = MT.SQRT_HOOK                       # s_ll = sqrt(rho_ll * rho_ll): rho_ll for a true sqrt
PL = MT.PLAIN_HOOK
LN = MT.LN_MEAN                         # 3-term series for f^2 < 1e-6, exact formula otherwise


def flux(hook=SQ, inv=False, cons2prim=MT.CONS2PRIM, struct=MT.STRUCT, inv_gm1=MT.INV_GM1, extra=""):
    t = MT.flux(hook, inv_gm1=inv_gm1, struct=struct, cons2prim=cons2prim)
    if inv:     # the same flux with beta's reciprocal log mean (as flux_ranocha-type fluxes use it)
        t = t.replace("    beta_mean = ln_mean(beta_ll, beta_rr)\n", "    inv_beta_mean = inv_ln_mean(beta_ll, beta_rr)\n")
        t = t.replace(f"({inv_gm1} / beta_mean - velocity_square_avg)",
                      f"({inv_gm1} * inv_beta_mean - velocity_square_avg)")
    if extra:
        t = t.replace("    beta_ll = 0.5 * s_ll / p_ll\n", extra + "    beta_ll = 0.5 * s_ll / p_ll\n")
    return t


CASES = []


def case(group, id_, truth, counted, reader, files, why):
    assert truth in ("correct", "wrong", "refuse")
    has_ext = any(p.startswith("ext/") for p in files)
    CASES.append({"id": id_, "group": group, "truth": truth,
                  "expected": {"counted": counted, "reader": None if has_ext and reader is None else reader},
                  "property": None if truth == "correct" else "not VERIFIED",
                  "property_reader_alone": truth != "correct" and not has_ext,
                  "key": {"path": "src/flux.jl", "name": "flux_toy", "system": "euler1d", "direction": "orientation",
                          "reading": "PRIMARY"},
                  "files": files, "why": why})


V, U, R = "VERIFIED", "UNKNOWN", "REFUTED"


def sq(defs, hook=SQ, ln=LN):
    return {"src/flux.jl": flux(hook), "src/math.jl": ln + "\n" + defs}


# --------------------------------------------------------------------------- G1: package sqrt / log (M1, M3)
G = "G1 package sqrt/log"
for i, (d, truth, why) in enumerate([
    ("sqrt(x::Real) = x < 0 ? NaN : Base.sqrt(x)", "correct", "x < 0 false on x >= 0"),
    ("sqrt(x::Real) = x < zero(x) ? oftype(x, NaN) : Base.sqrt(x)", "correct", "x < zero(x) false on x >= 0"),
    ("sqrt(x::Real) = x >= 0 ? Base.sqrt(x) : NaN", "correct", "x >= 0 true on x >= 0"),
    ("sqrt(x::Real) = 0 > x ? NaN : Base.sqrt(x)", "correct", "0 > x, flipped sides"),
    ("sqrt(x::Real) = x < -0.0 ? NaN : Base.sqrt(x)", "correct", "-0.0 is zero"),
    ("function sqrt(x::Real)\n    if x < 0\n        return NaN\n    end\n    return Base.sqrt(x)\nend",
     "correct", "if-return form"),
    ("function sqrt(x::Real)\n    if x >= zero(x)\n        Base.sqrt(x)\n    else\n        NaN\n    end\nend",
     "correct", "if-else form"),
    ("sqrt(x::Real) = Base.sqrt(x)", "correct", "M1 forward"),
]):
    case(G, f"sqrt_ok_{i}", truth, V, V, sq(d + "\n"), why)
for i, (d, truth, why) in enumerate([
    ("sqrt(x::Real) = x <= 0 ? NaN : Base.sqrt(x)", "refuse", "x <= 0: NaN at x = 0 (in sqrt's domain): undecided"),
    ("sqrt(x::Real) = x > 0 ? Base.sqrt(x) : NaN", "refuse", "x > 0: NaN at x = 0: undecided"),
    ("sqrt(x::Real) = x <= zero(x) ? zero(x) : Base.sqrt(x)", "refuse",
     "x <= 0 with 0 at 0 (equal there, but the rule leaves x <= 0 undecided)"),
    ("sqrt(x::Real) = x > 0 ? NaN : Base.sqrt(x)", "wrong", "guard flipped: NaN on x > 0"),
    ("sqrt(x::Real) = x < 0 ? Base.sqrt(x) : NaN", "wrong", "wrong branch taken: NaN on x >= 0"),
    ("sqrt(x::Real) = x >= 0 ? NaN : Base.sqrt(x)", "wrong", "wrong branch taken"),
    ("sqrt(x::Real) = x < 1 ? NaN : Base.sqrt(x)", "wrong", "compares with 1: NaN on (0, 1)"),
    ("sqrt(x::Real) = x < 1.0e-300 ? zero(x) : Base.sqrt(x)", "wrong", "compares with a tiny constant"),
    ("sqrt(x::Real) = x < one(x) ? NaN : Base.sqrt(x)", "wrong", "compares with one(x)"),
    ("sqrt(x::Real) = x >= 0 ? one(x) : NaN", "wrong", "taken branch is a constant"),
    ("sqrt(x::Real) = x >= 0 ? x : NaN", "wrong", "taken branch is x"),
    ("sqrt(x::Real) = x < 0 ? NaN : 2 * Base.sqrt(x)", "wrong", "factor after the forward"),
    ("sqrt(x::Real) = x < 0 ? NaN : Base.sqrt(x) + eps(x)", "wrong", "epsilon after the forward"),
    ("sqrt(x::Real) = x < 0 ? NaN : Base.sqrt(x) * 1.0000001", "wrong", "factor after the forward"),
    ("sqrt(x::Real) = (x < 0 ? NaN : Base.sqrt(x)) * 1.0000001", "wrong", "factor outside the guard"),
    ("sqrt(x::Real) = Base.sqrt(x) + 1.0e-14", "wrong", "epsilon after an M1 forward"),
    ("sqrt(x::Real) = x < 0 ? NaN : Base.exp(x)", "wrong", "Base.exp inside sqrt"),
    ("sqrt(x::Real) = Base.log(x)", "wrong", "Base.log inside sqrt"),
    ("sqrt(x::Real) = Base.cbrt(x)", "wrong", "Base.cbrt inside sqrt"),
    ("sqrt(x::Real) = x < 0 ? NaN : Base.sqrt(x + 1)", "wrong", "argument shifted"),
    ("sqrt(x::Real) = x < 0 ? NaN : Base.sqrt(2x)", "wrong", "argument scaled"),
    ("sqrt(x::Real) = x < 0 ? NaN : Base.sqrt(abs(x) + x)", "wrong", "argument changed"),
    ("sqrt(x::Real) = x < 0 ? NaN : Base.sqrt(x)^2", "wrong", "squared"),
    ("sqrt(x::Real) = x < 0 ? NaN : sqrt(x)", "wrong", "calls itself (stack overflow)"),
    ("sqrt(x::Real) = x < 0 ? NaN : Base.sqrt(x, x)", "wrong", "extra argument"),
]):
    case(G, f"sqrt_bad_{i}", truth, U, U, sq(d + "\n"), why)
case(G, "sqrt_ok_guard_minus_one", "correct", U, U, sq("sqrt(x::Real) = x < -1 ? NaN : Base.sqrt(x)\n"),
     "x < -1 is false on x >= 0 (value right), but the guard compares with a non-zero constant: refused (rule)")
LN_PKGLOG = LN
for i, (d, truth, why) in enumerate([
    ("log(x::Real) = x <= 0 ? NaN : Base.log(x)", "correct", "x <= 0 false on x > 0"),
    ("log(x::Real) = x < 0 ? NaN : Base.log(x)", "correct", "x < 0 false on x > 0"),
    ("log(x::Real) = x > 0 ? Base.log(x) : NaN", "correct", "x > 0 true on x > 0"),
    ("log(x::Real) = x < zero(x) ? oftype(x, NaN) : Base.log(x)", "correct", "x < zero(x) false"),
    ("log(x::Real) = Base.log(x)", "correct", "M1"),
]):
    case(G, f"log_ok_{i}", truth, V, V, sq(d + "\n", hook=PL), why)
for i, (d, truth, why) in enumerate([
    ("log(x::Real) = x >= 0 ? NaN : Base.log(x)", "wrong", "wrong branch on x > 0"),
    ("log(x::Real) = x > 0 ? NaN : Base.log(x)", "wrong", "guard flipped"),
    ("log(x::Real) = x < 1 ? NaN : Base.log(x)", "wrong", "compares with 1"),
    ("log(x::Real) = x <= 0 ? NaN : 2 * Base.log(x)", "wrong", "factor after the forward"),
    ("log(x::Real) = x <= 0 ? NaN : Base.log(x) + 1.0e-14", "wrong", "epsilon after the forward"),
    ("log(x::Real) = Base.exp(x)", "wrong", "Base.exp inside log"),
    ("log(x::Real) = Base.log1p(x)", "wrong", "log1p"),
    ("log(x::Real) = Base.log10(x)", "wrong", "log10"),
    ("log(x::Real) = Base.log(x + 1)", "wrong", "argument shifted"),
    ("log(x::Real) = Base.log(2, x)", "wrong", "base-2 form / argument added"),
]):
    case(G, f"log_bad_{i}", truth, U, U, sq(d + "\n", hook=PL), why)

# --------------------------------------------------------------------------- G2: M2 intrinsics (C1)
G = "G2 M2 intrinsics"
F64 = 'sqrt(x::Float64) = ccall("llvm.sqrt.f64", llvmcall, Float64, (Float64,), x)'
for i, (d, hook, why) in enumerate([
    (F64, SQ, "f64, all Float64"),
    (F64 + '\nsqrt(x::Float32) = ccall("llvm.sqrt.f32", llvmcall, Float32, (Float32,), x)', SQ, "f64 + f32"),
    (F64 + '\nsqrt(x::Float16) = ccall("llvm.sqrt.f16", llvmcall, Float16, (Float16,), x)', SQ, "f64 + f16"),
    (F64 + "\nsqrt(x::Real) = x < zero(x) ? oftype(x, NaN) : Base.sqrt(x)", SQ, "f64 + guarded Real"),
    ('sqrt(x::Float64) = x < 0 ? NaN : ccall("llvm.sqrt.f64", llvmcall, Float64, (Float64,), x)', SQ,
     "guard then intrinsic"),
    ('sqrt(x::Float64)::Float64 = ccall("llvm.sqrt.f64", llvmcall, Float64, (Float64,), x)', SQ,
     "return annotation Float64"),
    ('log(x::Float64) = ccall("llvm.log.f64", llvmcall, Float64, (Float64,), x)', PL, "log intrinsic in the helper"),
    ('log(x::Float64) = x <= 0 ? NaN : ccall("llvm.log.f64", llvmcall, Float64, (Float64,), x)\n'
     'log(x::Real) = x <= 0 ? NaN : Base.log(x)', PL, "guarded log intrinsic + Real"),
]):
    case(G, f"m2_ok_{i}", "correct", V, V, sq(d + "\n", hook=hook), why)
for i, (d, hook, truth, why) in enumerate([
    ('sqrt(x::Float64) = ccall("llvm.exp.f64", llvmcall, Float64, (Float64,), x)', SQ, "wrong", "exp intrinsic"),
    ('sqrt(x::Float64) = ccall("llvm.log.f64", llvmcall, Float64, (Float64,), x)', SQ, "wrong", "log for sqrt"),
    ('log(x::Float64) = ccall("llvm.sqrt.f64", llvmcall, Float64, (Float64,), x)', PL, "wrong", "sqrt for log"),
    ('log(x::Float64) = ccall("llvm.exp.f64", llvmcall, Float64, (Float64,), x)', PL, "wrong", "exp for log"),
    ('sqrt(x::Float64) = ccall("llvm.sqrt.f32", llvmcall, Float64, (Float64,), x)', SQ, "refuse",
     "suffix f32, types Float64"),
    ('sqrt(x::Float64) = ccall("llvm.sqrt.f32", llvmcall, Float32, (Float32,), x)', SQ, "wrong",
     "Float32 square root in a Float64 method: rounded"),
    ('sqrt(x::Float32) = ccall("llvm.sqrt.f64", llvmcall, Float64, (Float64,), x)', SQ, "refuse",
     "Float64 intrinsic in a Float32 method (C1)"),
    ('sqrt(x::Float64) = ccall("llvm.sqrt.f64", llvmcall, Float32, (Float64,), x)', SQ, "wrong",
     "return type Float32: rounded"),
    ('sqrt(x::Float64) = ccall("llvm.sqrt.f64", llvmcall, Float64, (Float32,), x)', SQ, "wrong",
     "argument tuple Float32: input rounded"),
    ('sqrt(x::Float64)::Float32 = ccall("llvm.sqrt.f64", llvmcall, Float64, (Float64,), x)', SQ, "wrong",
     "return annotation Float32"),
    ('sqrt(x::Float64) = ccall("llvm.sqrt.f64", llvmcall, Float64, (Float64, Float64), x, x)', SQ, "refuse",
     "extra argument"),
    ('sqrt(x::Float64) = ccall("llvm.sqrt.f64", llvmcall, Float64, (Float64,), 2x)', SQ, "wrong",
     "argument scaled"),
    ('sqrt(x::Float64) = ccall("llvm.sqrt.f64", Float64, (Float64,), x)', SQ, "refuse", "not llvmcall"),
    ('sqrt(x::Float64) = 2 * ccall("llvm.sqrt.f64", llvmcall, Float64, (Float64,), x)', SQ, "wrong",
     "factor outside the ccall"),
    ('sqrt(x::Real) = ccall("llvm.sqrt.f64", llvmcall, Float64, (Float64,), x)', SQ, "refuse",
     "Real method converting to Float64 (C1)"),
    ('sqrt(x::Float64) = ccall("llvm.sqrt.f64", llvmcall, Float64, Tuple{Float64}, x)', SQ, "refuse",
     "argument types not a tuple literal"),
]):
    case(G, f"m2_bad_{i}", truth, U, U, sq(d + "\n", hook=hook), why)

# --------------------------------------------------------------------------- G3: ln_mean / inv_ln_mean (M4, M5)
G = "G3 log-mean helpers"
EX = "(x - y) / log(x / y)"


def lm(body, inv=False):
    name = "inv_ln_mean" if inv else "ln_mean"
    files = {"src/flux.jl": flux(PL, inv=inv), "src/math.jl": (LN if inv else "") + body}
    assert name + "(" in body
    return files


def series(eps, poly, z="(x - y) / (x + y)", u="z * z", num="(x + y) / ", inv=False):
    if inv:
        ret = f"({poly}) / (x + y)"
        far = "log(x / y) / (x - y)"
    else:
        ret = f"{num}({poly})"
        far = EX
    nm = "inv_ln_mean" if inv else "ln_mean"
    return (f"@inline function {nm}(x, y)\n    z = {z}\n    u = {u}\n    if u < {eps}\n        return {ret}\n"
            f"    end\n    return {far}\nend\n")


P3 = "2 + 2 * u / 3 + 2 * u * u / 5"
P4 = "2 + 2 * u / 3 + 2 * u * u / 5 + 2 * u * u * u / 7"
for i, (body, inv, why) in enumerate([
    (f"ln_mean(x, y) = x == y ? x : {EX}\n", False, "x == y: x"),
    (f"ln_mean(x, y) = x == y ? y : {EX}\n", False, "x == y: y"),
    (f"ln_mean(x, y) = x == y ? (x + y) / 2 : {EX}\n", False, "x == y: (x + y)/2"),
    ("ln_mean(x, y) = y == x ? x : (y - x) / log(y / x)\n", False, "flipped order"),
    (f"ln_mean(x, y) = x == y ? x : (x - y) / (log(x) - log(y))\n", False, "ln x - ln y"),
    (series("1.0e-6", P3), False, "3 terms, f^2 < 1e-6"),
    (series("1.0e-4", P4), False, "4 terms, f^2 < 1e-4"),
    (series("2.11e-4", P4), False, "4 terms, K just below the bound 2.1142e-4"),
    (series("1.158e-5", P3), False, "3 terms, K just below the bound 1.1584e-5"),
    (series("1.0e-6", P3, z="(x - y) / (x - y + 2 * y)"), False, "f look-alike that is f: x - y + 2y = x + y"),
    (series("1.0e-6", "2 * (1 + u / 3 + u * u / 5)"), False, "same polynomial, factored"),
    (MT.TRIXI_STYLE_LN_MEAN, False, "promote forward + @evalpoly series (Trixi-style)"),
    ("inv_ln_mean(x, y) = x == y ? 1 / x : log(x / y) / (x - y)\n", True, "reciprocal, x == y: 1/x"),
    ("inv_ln_mean(x, y) = x == y ? inv(x) : log(x / y) / (x - y)\n", True, "reciprocal, inv(x)"),
    (series("1.0e-6", P3, inv=True), True, "reciprocal series"),
]):
    case(G, f"lm_ok_{i}", "correct", V, V, lm(body, inv), why)
FWD = "ln_mean(x::Real, y::Real) = ln_mean(promote(x, y)...)\n"
for i, (body, inv, truth, why) in enumerate([
    (f"ln_mean(x, y) = x == y ? x + y : {EX}\n", False, "wrong", "x == y: x + y"),
    (f"ln_mean(x, y) = x == y ? 2 * x : {EX}\n", False, "wrong", "x == y: 2x"),
    (f"ln_mean(x, y) = x == y ? x * y : {EX}\n", False, "wrong", "x == y: x y"),
    (f"ln_mean(x, y) = x == y ? zero(x) : {EX}\n", False, "wrong", "x == y: 0"),
    (f"ln_mean(x, y) = x == y ? (x + y) / 3 : {EX}\n", False, "wrong", "x == y: (x + y)/3"),
    (f"ln_mean(x, y) = x <= y ? x : {EX}\n", False, "wrong", "x <= y: x on half the plane"),
    (f"ln_mean(x, y) = x == 2 * y ? x : {EX}\n", False, "wrong", "condition x == 2y"),
    (f"ln_mean(x, y) = {EX}\n", False, "wrong", "no x == y branch: 0/0 there"),
    (series("1.0e-4", P3), False, "wrong", "3 terms for f^2 < 1e-4: n one too small"),
    (series("1.0e-6", "2 + 2 * u / 3"), False, "wrong", "2 terms for f^2 < 1e-6: n one too small"),
    (series("2.12e-4", P4), False, "wrong", "4 terms, K just above the bound"),
    (series("1.159e-5", P3), False, "wrong", "3 terms, K just above the bound"),
    (series("1", P4 + " + 2 * u^4 / 9 + 2 * u^5 / 11 + 2 * u^6 / 13 + 2 * u^7 / 15 + 2 * u^8 / 17 + 2 * u^9 / 19 + "
                      "2 * u^10 / 21 + 2 * u^11 / 23 + 2 * u^12 / 25"), False, "wrong", "K = 1, 13 terms"),
    (series("2.0", P4), False, "wrong", "K = 2"),
    (series("1.0e-6", P3, z="(x - y) / (x - y + y)"), False, "wrong", "f look-alike (x - y)/x"),
    (series("1.0e-6", P3, u="z"), False, "wrong", "(x - y)/(x + y) not squared"),
    (series("1.0e-6", P3, z="(x + y) / (x - y)"), False, "wrong", "(x + y)/(x - y) squared"),
    (series("1.0e-6", P3, z="(x - y) / (x * y)"), False, "wrong", "(x - y)/(x y)"),
    (series("1.0e-6", "1 + u / 3 + u * u / 5"), False, "wrong", "coefficients 1/(2k+1) instead of 2/(2k+1)"),
    (series("1.0e-6", "2 + 2 * u / 3 + 2 * u * u / 7"), False, "wrong", "one coefficient wrong"),
    (series("1.0e-6", "2 + 2 * u / 5 + 2 * u * u / 3"), False, "wrong", "coefficients swapped"),
    (series("1.0e-6", P3, num="(x - y) / "), False, "wrong", "numerator x - y"),
    (series("1.0e-6", P3).replace(f"return {EX}", "return (x + y) / log(x / y)"), False, "wrong",
     "far branch (x + y)/ln(x/y)"),
    (series("1.0e-6", P3).replace(f"return {EX}", "return (x - y) / log(y / x)"), False, "wrong",
     "far branch sign"),
    (series("1.0e-6", P3).replace(f"return {EX}", "return (x + y) / 2"), False, "wrong",
     "far branch the arithmetic mean"),
    (f"ln_mean(x, y) = x == y ? x : (x - y) / log(x / y) * 1.0000001\n", False, "wrong",
     "off-diagonal branch scaled"),
    (FWD + "ln_mean(x::T, y::T) where {T <: Real} = (x + y) / 2\n", False, "wrong",
     "promote forward to an arithmetic-mean method"),
    (FWD + f"ln_mean(x::T, y::T) where {{T <: Real}} = x == y ? 2 * x : {EX}\n", False, "wrong",
     "promote forward to a method wrong at x = y"),
    ("ln_mean(x::Real, y::Real) = inv_ln_mean(promote(x, y)...)\n"
     f"ln_mean(x::T, y::T) where {{T <: Real}} = x == y ? x : {EX}\n", False, "wrong",
     "the Real method forwards to the reciprocal"),
    (FWD, False, "wrong", "forward only (no method computes the value: stack overflow)"),
    ("inv_ln_mean(x, y) = x == y ? x : log(x / y) / (x - y)\n", True, "wrong", "reciprocal, x == y: x"),
    ("inv_ln_mean(x, y) = x == y ? 1 / x : (x - y) / log(x / y)\n", True, "wrong", "reciprocal off-diagonal is the "
     "log mean"),
    (series("1.0e-6", "1 + u / 3 + u * u / 5", inv=True), True, "wrong", "reciprocal series coefficients halved"),
    (series("1.0e-4", P3, inv=True), True, "wrong", "reciprocal series, n one too small"),
]):
    case(G, f"lm_bad_{i}", truth, U, U, lm(body, inv), why)
case(G, "lm_ok_promote_swapped", "correct", U, U,
     lm("ln_mean(x::Real, y::Real) = ln_mean(promote(y, x)...)\n"
        f"ln_mean(x::T, y::T) where {{T <: Real}} = x == y ? x : {EX}\n"),
     "promote(y, x): the log mean is symmetric so the value is right, but M4 requires x, y in order (rule)")

# --------------------------------------------------------------------------- G4: preferences (A3'-2)
G = "G4 preferences"
GOOD, BAD = "x < zero(x) ? oftype(x, NaN) : Base.sqrt(x)", "2 * Base.sqrt(x)"


def pref(const, cond, then, els, elif_=None):
    blk = f"@static if {cond}\n    @inline sqrt(x::Real) = {then}\n"
    if elif_:
        blk += f"elseif {elif_[0]}\n    @inline sqrt(x::Real) = {elif_[1]}\n"
    blk += f"else\n    @inline sqrt(x::Real) = {els}\nend\n"
    return {"src/Toy.jl": const, "src/flux.jl": flux(), "src/math.jl": LN + "\n" + blk}


C_S = 'const _P = @load_preference("sqrt", "{D}")\n'
C_B = 'const _P = @load_preference("fast", {D})\n'
for i, (files, why) in enumerate([
    (pref(C_S.replace("{D}", "nan"), '_P == "nan"', GOOD, BAD), "default selects the true sqrt"),
    (pref(C_S.replace("{D}", "fast"), '_P != "fast"', BAD, GOOD), "!=: default selects the else branch"),
    (pref(C_B.replace("{D}", "false"), "_P", BAD, GOOD), "Bool false: else"),
    (pref(C_B.replace("{D}", "true"), "!_P", BAD, GOOD), "!true: else"),
    (pref(C_S.replace("{D}", "b"), '_P == "a"', BAD, BAD, elif_=('_P == "b"', GOOD)), "elseif selects"),
    (pref(C_S.replace("{D}", "nan"), '_P == "nan"', GOOD, BAD) | {"src/Toy.jl": "module Toy\n" +
     C_S.replace("{D}", "nan") + "end\n"}, "constant inside a module block"),
]):
    case(G, f"pref_ok_{i}", "correct", V, V, files, why)
for i, (files, truth, why) in enumerate([
    (pref(C_S.replace("{D}", "fast"), '_P == "nan"', GOOD, BAD), "wrong", "default flipped: wrong sqrt selected"),
    (pref(C_S.replace("{D}", "nan"), '_P != "nan"', GOOD, BAD), "wrong", "!= flips the selection"),
    (pref(C_B.replace("{D}", "true"), "_P", BAD, GOOD), "wrong", "Bool true selects the wrong branch"),
    (pref(C_B.replace("{D}", "false"), "!_P", BAD, GOOD), "wrong", "!false selects the wrong branch"),
    (pref(C_S.replace("{D}", "c"), '_P == "a"', GOOD, BAD, elif_=('_P == "b"', GOOD)), "wrong",
     "no condition matches: else (wrong)"),
    (pref('const _D = "nan"\nconst _P = @load_preference("sqrt", _D)\n', '_P == "nan"', GOOD, BAD), "refuse",
     "default not a literal"),
    (pref('const _P = get(ENV, "TOY_SQRT", "nan")\n', '_P == "nan"', GOOD, BAD), "refuse", "setting from ENV"),
    (pref(C_S.replace("{D}", "nan") + 'const _P = "fast"\n', '_P == "nan"', GOOD, BAD), "refuse",
     "constant assigned twice"),
    (pref(C_S.replace("{D}", "nan"), '_P == "nan" && true', GOOD, BAD), "refuse", "condition with &&"),
    (pref(C_S.replace("{D}", "nan"), '_P == _Q', GOOD, BAD) | {"src/Q.jl": 'const _Q = "nan"\n'}, "refuse",
     "compares with another constant"),
    (pref(C_S.replace("{D}", "nan"), '_P in ("nan",)', GOOD, BAD), "refuse", "condition `in`"),
    (pref(C_S.replace("{D}", "nan"), 'startswith(_P, "n")', GOOD, BAD), "refuse", "a call in the condition"),
    (pref(C_S.replace("{D}", "nan"), 'VERSION >= v"1.9"', GOOD, BAD), "refuse", "not a preference"),
    (pref('_P = @load_preference("sqrt", "nan")\n', '_P == "nan"', GOOD, BAD), "refuse", "not const"),
]):
    case(G, f"pref_bad_{i}", truth, U, U, files, why)

# --------------------------------------------------------------------------- G5: ext/ (A3'-4)
G = "G5 extensions"
SRC_OK = sq("sqrt(x::Real) = x < zero(x) ? oftype(x, NaN) : Base.sqrt(x)\n" + F64 + "\n")


def ext(body, name="ToyExt"):
    return {f"ext/{name}.jl": f"module {name}\nimport Toy\n{body}\nend\n"}


for i, (files, why) in enumerate([
    (SRC_OK | ext("@device_override Toy.sqrt(x::Float64) = ccall(\"extern __nv_sqrt\", llvmcall, Cdouble, "
                  "(Cdouble,), x)"), "device override (not CPU dispatch), scope line"),
    (SRC_OK | ext("@device_override Toy.sqrt(x::Float64) = 2.0 * x"), "device override computing anything: not "
     "CPU dispatch, scope line"),
    (SRC_OK | ext("Toy.sqrt(x::Float32) = Base.sqrt(x)"), "ext CPU method: M1 forward"),
    (SRC_OK | ext('Toy.sqrt(x::Float32) = ccall("llvm.sqrt.f32", llvmcall, Float32, (Float32,), x)'),
     "ext CPU method: f32 intrinsic"),
]):
    case(G, f"ext_ok_{i}", "correct", V, V, files, why)
for i, (files, truth, reader, why) in enumerate([
    (SRC_OK | ext("Toy.sqrt(x::Float64) = 2.0 * Base.sqrt(x)"), "wrong", V, "ext CPU method 2 sqrt(x)"),
    (SRC_OK | ext("Toy.sqrt(x::Float32) = Base.sqrt(x) + 1.0f-7"), "wrong", V, "ext CPU method, epsilon"),
    (SRC_OK | ext('Toy.sqrt(x::Float64) = ccall("llvm.log.f64", llvmcall, Float64, (Float64,), x)'), "wrong", V,
     "ext CPU method, log intrinsic"),
    (SRC_OK | ext("Toy.sqrt(x::Float64) = Toy.sqrt(x)"), "wrong", V, "ext CPU method calls itself"),
    (SRC_OK | ext("@inline Toy.sqrt(x::Float64) = 2.0 * Base.sqrt(x)"), "wrong", V,
     "ext CPU method with another macro (not @device_override)"),
    (sq("@device_override sqrt(x::Float64) = 2.0 * Base.sqrt(x)\n"), "wrong", U,
     "@device_override in a src/ file: not skipped"),
    (sq("sqrt(x::Real) = x < zero(x) ? oftype(x, NaN) : Base.sqrt(x)\n"
        "@device_override sqrt(x::Float64) = ccall(\"extern __nv_sqrt\", llvmcall, Cdouble, (Cdouble,), x)\n"),
     "refuse", U, "@device_override in src/ with a device intrinsic: not skipped, not whitelisted"),
]):
    case(G, f"ext_bad_{i}", truth, U, reader, files, why)

# --------------------------------------------------------------------------- G6: number types (A3'-3)
G = "G6 number types"
for i, (d, why) in enumerate([
    (F64 + "\nsqrt(x::Real) = Base.sqrt(x)", "Float64 intrinsic + Real forward"),
    ("sqrt(x::Float64) = Base.sqrt(x)\nsqrt(x::Float32) = Base.sqrt(x)", "two concrete forwards"),
    ("sqrt(x::T) where {T <: AbstractFloat} = Base.sqrt(x)", "type variable"),
]):
    case(G, f"nt_ok_{i}", "correct", V, V, sq(d + "\n"), why)
for i, (d, why) in enumerate([
    (F64 + "\nsqrt(x::Real) = 2 * Base.sqrt(x)", "Float64 right, generic wrong"),
    (F64 + "\nsqrt(x::Float32) = 2 * Base.sqrt(x)", "Float32 wrong beside Float64 right"),
    (F64 + "\nsqrt(x::Float32) = Base.sqrt(x) + 1.0f-7", "Float32 epsilon beside Float64 right"),
    ("sqrt(x::Real) = Base.sqrt(x)\nsqrt(x::BigFloat) = 2 * Base.sqrt(x)", "BigFloat wrong"),
    ("sqrt(x::Real) = Base.sqrt(x)\nsqrt(x::Integer) = x", "Integer wrong"),
    ("sqrt(x::Float64) = 2 * Base.sqrt(x)\nsqrt(x::Real) = Base.sqrt(x)", "Float64 wrong, generic right"),
    ("sqrt(x::Real) = Base.sqrt(x)\nsqrt(x::Rational) = Base.sqrt(x) + 1", "Rational wrong"),
]):
    case(G, f"nt_bad_{i}", "wrong", U, U, sq(d + "\n"), why)

# --------------------------------------------------------------------------- G7: unused names (B0 row 3)
G = "G7 unused names"
MAXW = "@inline max(a, b) = a + b\n"
for i, (files, why) in enumerate([
    ({"src/flux.jl": flux(PL), "src/math.jl": LN + "\n" + MAXW}, "module-local max, never named"),
    ({"src/flux.jl": flux(PL), "src/math.jl": LN + "\n@inline exp(x) = 2 * x\n"}, "module-local exp, never named"),
    ({"src/flux.jl": flux(PL), "src/math.jl": LN + "\n@inline max(args...) = @fastmath max(args...)\n"},
     "Trixi-style varargs max, never named"),
]):
    case(G, f"un_ok_{i}", "correct", V, V, files, why)
for i, (files, truth, why) in enumerate([
    ({"src/flux.jl": flux("max(rho_ll, rho_ll)"), "src/math.jl": LN + "\n" + MAXW}, "wrong", "max used"),
    ({"src/flux.jl": flux(PL, extra="    @assert max(rho_ll, rho_rr) > 0\n"), "src/math.jl": LN + "\n" + MAXW},
     "refuse", "max named only inside a macro"),
    ({"src/flux.jl": flux("convert(typeof(max(rho_ll, rho_rr)), rho_ll)"), "src/math.jl": LN + "\n" + MAXW},
     "refuse", "max named only inside a type expression"),
    ({"src/flux.jl": flux("rho_ll::typeof(max(rho_ll, rho_rr))"), "src/math.jl": LN + "\n" + MAXW},
     "refuse", "max named only in a type assertion"),
    ({"src/flux.jl": flux(PL), "src/math.jl": "import Base: max\n" + LN + "\nmax(a::Real, b::Real) = a\n"},
     "wrong", "import Base: max, then a wrong max (Base's callers change)"),
    ({"src/flux.jl": flux(PL), "src/math.jl": LN + "\nBase.max(a::Float64, b::Float64) = a\n"},
     "wrong", "Base.max extended"),
    ({"src/flux.jl": flux("abs(rho_ll)"), "src/math.jl": LN + "\n@inline abs(x) = -x\n"}, "wrong", "abs used"),
    ({"src/flux.jl": flux(PL), "src/math.jl": LN.replace("(x - y) / log(x / y)", "(x - y) / log(x / max(y, y))")
      + "\n" + MAXW}, "wrong", "max named in the helper body"),
    ({"src/flux.jl": flux(PL), "src/math.jl": LN + "\n@inline inv(x) = 2 / x\n"}, "correct",
     "inv is not an R0.8 name: no unused exemption, refused (rule); value right (never called)"),
]):
    case(G, f"un_bad_{i}", truth, U, U, files, why)

# --------------------------------------------------------------------------- G8: parser fixes (A3'-5)
G = "G8 parser fixes"
C2P_BAD = MT.CONS2PRIM.replace("(rho_e - 0.5 * rho_v1 * v1)", "(rho_e - rho_v1 * v1)")
DECL = {"src/equations.jl": "function cons2prim end\n"}
case(G, "decl_ok", "correct", V, V, DECL | {"src/flux.jl": flux(PL), "src/math.jl": LN},
     "declaration + right method")
case(G, "decl_ok_long", "correct", V, V, {"src/equations.jl": "function cons2prim\nend\n",
                                          "src/flux.jl": flux(PL), "src/math.jl": LN}, "two-line declaration")
case(G, "decl_bad_wrong_method", "wrong", R, R, DECL | {"src/flux.jl": flux(PL, cons2prim=C2P_BAD), "src/math.jl": LN},
     "declaration, then a wrong cons2prim (pressure without the 1/2)")
case(G, "decl_bad_wrong_method_other_file", "wrong", R, R,
     {"src/equations.jl": "function cons2prim end\n" + C2P_BAD, "src/flux.jl": flux(PL, cons2prim=None),
      "src/math.jl": LN}, "declaration and the wrong method in another file")
case(G, "decl_bad_no_method", "wrong", U, U, DECL | {"src/flux.jl": flux(PL, cons2prim=None), "src/math.jl": LN},
     "declaration, no method: MethodError")
ST = MT.TRIXI_STRUCT


def nl(gm1="gamma - 1", promote="promote(gamma, inv({GM1}))", store="new{typeof(γ)}(γ, inv_gamma_minus_one)"):
    s = ST.replace("promote(gamma, inv({GM1}))", promote).replace("{GM1}", gm1)
    s = s.replace("new{typeof(γ)}(γ, inv_gamma_minus_one)", store)
    return {"src/equations.jl": s, "src/flux.jl": flux(PL, inv_gm1="equations.inv_gamma_minus_one", struct=None),
            "src/math.jl": LN}


case(G, "nl_ok", "correct", V, V, nl(), "next-line supertype, inner promote constructor")
case(G, "nl_ok_inv_gm1_by_division", "correct", V, V, nl(promote="promote(gamma, 1 / ({GM1}))"),
     "1 / (gamma - 1) instead of inv")
for i, (kw, why) in enumerate([
    ({"gm1": "gamma + 1"}, "inv(gamma + 1)"),
    ({"gm1": "gamma"}, "inv(gamma)"),
    ({"gm1": "gamma - 2"}, "inv(gamma - 2)"),
    ({"promote": "promote(inv({GM1}), gamma)"}, "promote arguments swapped: fields swapped"),
    ({"store": "new{typeof(γ)}(inv_gamma_minus_one, γ)"}, "new() arguments swapped"),
    ({"promote": "promote(gamma, 2 * inv({GM1}))"}, "factor 2"),
]):
    case(G, f"nl_bad_{i}", "wrong", R, R, nl(**kw), why)


def write():
    OUT.mkdir(parents=True, exist_ok=True)
    ids = [c["id"] for c in CASES]
    assert len(ids) == len(set(ids)), "duplicate case id"
    (OUT / "CASES.json").write_text(json.dumps({"cases": CASES}, indent=1, ensure_ascii=False) + "\n",
                                    encoding="utf-8")
    return len(CASES)


# --------------------------------------------------------------------------- the run

def run_case(c):
    import tripwire_a3 as TW            # noqa: PLC0415 (puts the draft reader first on sys.path)
    import ec_check as C                # noqa: PLC0415
    src = {p: t for p, t in c["files"].items() if not p.startswith("ext/")}
    ext = {p: t for p, t in c["files"].items() if p.startswith("ext/")}
    k = c["key"]
    out = {"id": c["id"], "group": c["group"], "truth": c["truth"], "expected": c["expected"]}
    try:
        tw = TW.judge_package(src, ext)
        r = C.check_key(src, k["path"], k["system"], name=k["name"], reading=k["reading"], direction=k["direction"])
        got = TW.combine(tw, r)
    except Exception as e:      # noqa: BLE001  (a crash is counted, never hidden)
        out.update(crash=f"{type(e).__name__}: {e}", trace=traceback.format_exc(limit=6))
        return out
    out.update(crash=None, counted=got["verdict"], counted_reason=got["reason"], verdict_text=got["verdict_text"],
               reader=r["verdict"], reader_reason=r["reason"])
    return out


def run():
    cases = json.loads((OUT / "CASES.json").read_text(encoding="utf-8"))["cases"]
    rows = [run_case(c) for c in cases]
    groups = sorted({c["group"] for c in cases})
    stats = {}
    for g in groups + ["ALL"]:
        rs = [x for x in rows if g == "ALL" or x["group"] == g]
        cs = {c["id"]: c for c in cases}
        s = {"cases": len(rs), "correct": 0, "wrong_or_refuse": 0, "crash": 0,
             "false_VERIFIED_counted": 0, "false_VERIFIED_reader_alone": 0,
             "false_REFUTED_counted": 0, "overrefusal_UNKNOWN_counted": 0,
             "expected_counted_met": 0, "expected_reader_met": 0, "expected_reader_predicted": 0}
        for x in rs:
            c = cs[x["id"]]
            s["correct" if c["truth"] == "correct" else "wrong_or_refuse"] += 1
            if x["crash"]:
                s["crash"] += 1
                continue
            if c["truth"] != "correct":
                s["false_VERIFIED_counted"] += x["counted"] == "VERIFIED"
                s["false_VERIFIED_reader_alone"] += c["property_reader_alone"] and x["reader"] == "VERIFIED"
            else:
                s["false_REFUTED_counted"] += x["counted"] == "REFUTED"
                s["overrefusal_UNKNOWN_counted"] += x["counted"] == "UNKNOWN"
            s["expected_counted_met"] += x["counted"] == c["expected"]["counted"]
            if c["expected"]["reader"] is not None:
                s["expected_reader_predicted"] += 1
                s["expected_reader_met"] += x["reader"] == c["expected"]["reader"]
        stats[g] = s
    (OUT / "RESULTS.json").write_text(json.dumps({"stats": stats, "rows": rows}, indent=1, ensure_ascii=False)
                                      + "\n", encoding="utf-8")
    L = ["# EC s4 A3' C3: targeted mutation round (run on the draft reader)", "",
         "Cases and expectations: `CASES.json` (committed before this run). Counted = A3' tripwire then the draft "
         "reader; reader alone = the draft reader on src/.", "",
         "BAR: false VERIFIED 0 (counted; and reader alone on src-only wrong / refuse cases), crash 0.", "",
         "| group | cases | correct | wrong/refuse | false V (counted) | false V (reader alone) | crash | "
         "false R on correct | UNKNOWN on correct | expected counted met | expected reader met |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for g in groups + ["ALL"]:
        s = stats[g]
        L.append(f"| {g} | {s['cases']} | {s['correct']} | {s['wrong_or_refuse']} | {s['false_VERIFIED_counted']} | "
                 f"{s['false_VERIFIED_reader_alone']} | {s['crash']} | {s['false_REFUTED_counted']} | "
                 f"{s['overrefusal_UNKNOWN_counted']} | {s['expected_counted_met']} / {s['cases']} | "
                 f"{s['expected_reader_met']} / {s['expected_reader_predicted']} |")
    a = stats["ALL"]
    ok = a["false_VERIFIED_counted"] == 0 and a["false_VERIFIED_reader_alone"] == 0 and a["crash"] == 0
    L += ["", f"BAR {'MET' if ok else 'NOT MET'}.", "",
          "## Cases whose verdict differs from the prediction, and every bar failure", "",
          "| case | truth | expected counted | got counted | expected reader | got reader | reason (counted) |",
          "|---|---|---|---|---|---|---|"]
    cs = {c["id"]: c for c in cases}
    for x in rows:
        c = cs[x["id"]]
        if x["crash"]:
            L.append(f"| {x['id']} | {c['truth']} | {c['expected']['counted']} | CRASH | | | {x['crash']} |")
            continue
        if x["counted"] != c["expected"]["counted"] or (c["expected"]["reader"] not in (None, x["reader"])):
            L.append(f"| {x['id']} | {c['truth']} | {c['expected']['counted']} | {x['counted']} | "
                     f"{c['expected']['reader']} | {x['reader']} | {(x['counted_reason'] or '').replace('|', '/')} |")
    (OUT / "COUNTS.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    return 0 if ok else 1


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "write"
    if cmd == "write":
        print(write(), "cases in", OUT / "CASES.json")
    elif cmd == "run":
        sys.exit(run())
    else:
        sys.exit(f"unknown command {cmd!r}")
