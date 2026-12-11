"""Reader v4, STEP 1, A4 [overload:package-math] with discharge and the L1 label VERIFIED-UNDER: write
benchmark/ec_s4/v4/toys/a4/<id>/{src,ext}/*.jl and MANIFEST.json.

The toys and their expected verdicts are those of the prereg entry
benchmark/prereg/20261211T103408Z-ec-s4-v4-step1-entry-a4.md (part 9: S1-S10, L1-L23, M1-M8), written before A4 ran on
any of them. They are written from the plan's A4 line and the family "package-level overload: sqrt 3, ln_mean 2" of
benchmark/ec_s4/score14/UNKNOWN_REASONS.md, not from batch D's text or its run-14 output.

Every toy is a mini-package as for A2 (the A2 toys' module, equations and Chandrashekar-type flux, imported from
make_toys_a2.py, which is not edited): src/ToyPkg.jl, src/math.jl (the helper and the package sqrt), src/equations.jl,
src/flux.jl (key `flux_toy`, Euler 1D, orientation).

Expected fields: counted / reader verdict and reason code (None: code not fixed); tags (must be present), tags_absent;
label (one record per undischarged hypothesis the label must hold: kind, and substrings of its text), label_exact
(the number of label records, when fixed), discharged (kinds and substrings beside a VERIFIED); frozen (the frozen
reader alone, None: not fixed); frozen_reason_kept (the counted reason text equals the frozen run's counted one);
point (L10, L11: the named point P of the entry, checked by A4's evaluator and by Julia).

Usage: uv run python benchmark/ec_s4/v4/make_toys_a4.py   (rewrites the toy tree; the committed tree must match)
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "toys" / "a4"
ENTRY = "20261211T103408Z-ec-s4-v4-step1-entry-a4.md"

import sys  # noqa: E402

sys.path.insert(0, str(HERE))
import make_toys_a2 as A2T  # noqa: E402  (the A2 toys' module text, equations and flux; not edited)

LX = "@inline ln_mean(x, y) = x == y ? x : (x - y) / log(x / y)\n"
LS = """@inline function ln_mean(x, y)
    z = (x - y) / (x + y)
    u = z * z
    if u < 1.0e-6
        return (x + y) / (2 + 2 * u / 3 + 2 * u * u / 5)
    end
    return (x - y) / log(x / y)
end
"""
ILS = """@inline function inv_ln_mean(x, y)
    z = (x - y) / (x + y)
    u = z * z
    if u < 1.0e-6
        return (2 + 2 * u / 3 + 2 * u * u / 5) / (x + y)
    end
    return log(x / y) / (x - y)
end
"""
L_ABS_RATIO = """@inline function ln_mean(x, y)
    if abs(x / y - 1) < 1.0e-3
        return (x + y) / 2
    end
    return (x - y) / log(x / y)
end
"""
L_ABS_DIFF = """@inline function ln_mean(x, y)
    if abs(x - y) < 1.0e-8
        return x
    end
    return (x - y) / log(x / y)
end
"""
L_LOOP = """@inline function ln_mean(x, y)
    z = (x - y) / (x + y)
    u = z * z
    if u < 1.0e-6
        s = 0.0
        for k in 0:2
            s = s + 2 * u^k / (2 * k + 1)
        end
        return (x + y) / s
    end
    return (x - y) / log(x / y)
end
"""
L_TWO = (LS.replace("ln_mean(x, y)", "ln_mean(x::Float64, y::Float64)") + "\n"
         + L_ABS_RATIO.replace("ln_mean(x, y)", "ln_mean(x::Real, y::Real)"))
L_NO_BRANCH = "@inline ln_mean(x, y) = (x - y) / log(x / y)\n"

PS = "sqrt(x::Real) = x < zero(x) ? oftype(x, NaN) : Base.sqrt(x)\n"
PS_LE = "sqrt(x::Real) = x <= 0 ? oftype(x, NaN) : Base.sqrt(x)\n"
PS_GT = "sqrt(x::Real) = x > 0 ? Base.sqrt(x) : oftype(x, NaN)\n"
PS_INTR = 'sqrt(x::Float64) = ccall("llvm.sqrt.f64", llvmcall, Float64, (Float64,), x)\n'
PS_FWD = "sqrt(x) = Base.sqrt(x)\n"
PS_UNREAD = "sqrt(x::Real) = x < 0 ? oftype(x, NaN) : x^(1 // 2)\n"
PS_SHIFT = "sqrt(x::Real) = x < 1 ? oftype(x, NaN) : Base.sqrt(x)\n"
PS_GT_WRONG = "sqrt(x::Real) = x > 0 ? oftype(x, NaN) : Base.sqrt(x)\n"
PS_SCALED = "sqrt(x::Real) = x < 0 ? oftype(x, NaN) : 2 * Base.sqrt(x)\n"
EXT_SQRT = "module ToyExt\n\nusing ToyPkg\n\nToyPkg.sqrt(x::Float64) = 2 * Base.sqrt(x)\n\nend # module\n"

BETA = "    beta_ll = 0.5 * rho_ll / p_ll\n    beta_rr = 0.5 * rho_rr / p_rr\n"
BETA_SQRT = ("    s_ll = sqrt(rho_ll / p_ll)\n    s_rr = sqrt(rho_rr / p_rr)\n"
             "    beta_ll = 0.5 * s_ll^2\n    beta_rr = 0.5 * s_rr^2\n")


def flux(sqrt_beta=False, f2=A2T.F2, inv=False):
    t = A2T.flux(f2=f2)
    assert BETA in t
    if sqrt_beta:
        t = t.replace(BETA, BETA_SQRT)
    if inv:
        a = "    beta_mean = ln_mean(beta_ll, beta_rr)\n"
        b = "    f3 = f1 * 0.5 * (1 / (equations.gamma - 1) / beta_mean - velocity_square_avg) + f2 * v1_avg\n"
        assert a in t and b in t
        t = t.replace(a, "    inv_beta_mean = inv_ln_mean(beta_ll, beta_rr)\n").replace(
            b, "    f3 = f1 * 0.5 * (1 / (equations.gamma - 1) * inv_beta_mean - velocity_square_avg) + f2 * v1_avg\n")
    return t


def files(math, flux_text=None, using="using StaticArrays", ext=None):
    fs = {"src/math.jl": math, "src/equations.jl": A2T.EQUATIONS.replace("{PRIM}", "SVector(rho, v1, p)"),
          "src/flux.jl": flux_text if flux_text is not None else flux(),
          "src/ToyPkg.jl": A2T.pkg(using)}
    for k, v in (ext or {}).items():
        fs[k] = v
    return fs


SV, HM, PM, MM = "ctor:SVector", "helper:math", "overload:package-math", "macro:muladd"
T_SQ, T_LN, T_ILN = "overload:package-math:sqrt", "overload:package-math:ln_mean", "overload:package-math:inv_ln_mean"
A4_TAGS = (T_SQ, T_LN, T_ILN)
NARROW = {"positive": ["rho", "G"]}          # pressure of any sign stated (S2)
P_NAMED = {"rho_L": "1", "p_L": "1", "w1_L": "0", "rho_R": "2", "p_R": "3/2", "w1_R": "1/4", "G": "2/5"}

HS0 = {"kind": "sqrt", "text": ["every sqrt argument >= 0"], "function": "sqrt", "file": "src/math.jl"}
HS1 = {"kind": "sqrt", "text": ["every sqrt argument > 0"], "function": "sqrt", "file": "src/math.jl"}
HD = {"kind": "domain", "text": ["p_L > 0", "p_R > 0"]}


def HL(text, thr, line, fn="ln_mean"):
    return {"kind": fn, "text": [text], "function": fn, "file": "src/math.jl", "thr": thr,
            "thr_where": f"src/math.jl:{line}"}


HL_LS = HL("((x - y)/(x + y))^2 >= 1.0e-6", "1.0e-6", 4)


def T(id_, entry, fs, verdict, why, reason=None, tags=(), absent=(), label=(), label_exact=None, discharged=(),
      frozen=None, frozen_reason_kept=False, reading="PRIMARY", claim="reals", domain=None, point=None):
    key = {"path": "src/flux.jl", "name": "flux_toy", "system": "euler1d", "direction": "orientation",
           "reading": reading, "claim": claim}
    if domain is not None:
        key["domain"] = domain
    return {"id": id_, "rule": "A4 [overload:package-math] + L1", "entry": entry, "files": fs, "key": key,
            "expected": {"counted": verdict, "counted_reason_code": reason, "reader": verdict,
                         "reader_reason_code": reason, "tags": list(tags), "tags_absent": list(absent),
                         "label": list(label), "label_exact": label_exact, "discharged": list(discharged),
                         "frozen": frozen, "frozen_reason_kept": frozen_reason_kept, "point": point},
            "why": why}


def U(id_, entry, fs, why, reason=None, frozen="UNKNOWN", kept=True, **kw):
    return T(id_, entry, fs, "UNKNOWN", why, reason=reason, absent=A4_TAGS, frozen=frozen, frozen_reason_kept=kept,
             label_exact=0, **kw)


SQ = files(PS + LX, flux(sqrt_beta=True))
TOYS = [
    # ---------------------------------------------------------------- sqrt
    T("sqrt_m3_discharged", "S1", SQ, "VERIFIED",
      "The pair (b): package sqrt (NaN below 0, M3) on sqrt(rho/p); positive density and pressure discharge H_S.",
      tags=(T_SQ, PM, SV, HM), absent=(T_LN, T_ILN), label_exact=0, discharged=(HS0,), frozen="VERIFIED"),
    T("sqrt_m3_undischarged", "S2", SQ, "VERIFIED-UNDER",
      "The pair (a): S1's files; the key states pressure of any sign, so H_S is not discharged (and H_D is listed).",
      tags=(T_SQ, PM, SV, HM), absent=(T_LN, T_ILN), label=(HS0, HD), label_exact=2, frozen="VERIFIED",
      domain=NARROW),
    T("sqrt_guard_le", "S3", files(PS_LE + LX, flux(sqrt_beta=True)), "VERIFIED",
      "Guard x <= 0, decided on x > 0 only (A4 coverage): H_S '> 0', discharged.",
      tags=(T_SQ, PM, SV, HM), label_exact=0, discharged=(HS1,), frozen="UNKNOWN"),
    T("sqrt_guard_gt", "S4", files(PS_GT + LX, flux(sqrt_beta=True)), "VERIFIED",
      "Guard x > 0 true on x > 0: Base.sqrt; H_S '> 0', discharged.",
      tags=(T_SQ, PM, SV, HM), label_exact=0, discharged=(HS1,), frozen="UNKNOWN"),
    T("sqrt_guard_le_undischarged", "S5", files(PS_LE + LX, flux(sqrt_beta=True)), "VERIFIED-UNDER",
      "S3 under the narrower stated domain.", tags=(T_SQ,), label=(HS1, HD), label_exact=2, frozen="UNKNOWN",
      domain=NARROW),
    T("sqrt_intrinsic", "S6", files(PS_INTR + PS + LX, flux(sqrt_beta=True)), "VERIFIED",
      "llvm.sqrt.f64 (M2, NaN below 0) beside the M3 Real method: H_S '>= 0', discharged.",
      tags=(T_SQ, PM), label_exact=0, discharged=(HS0,), frozen="VERIFIED"),
    T("sqrt_forward_only", "S7", files(PS_FWD + LX, flux(sqrt_beta=True)), "VERIFIED",
      "A plain Base forward (M1) is Base.sqrt: no hypothesis, A4 not used.", tags=(PM,), absent=A4_TAGS,
      label_exact=0, frozen="VERIFIED"),
    T("sqrt_wrong_flux", "S8", files(PS + LX, flux(sqrt_beta=True, f2=A2T.F2_WRONG)), "REFUTED",
      "S1 with the wrong pressure sign in f2.", tags=(T_SQ,), label_exact=0, frozen="REFUTED"),
    T("sqrt_wrong_flux_undischarged", "S9", files(PS + LX, flux(sqrt_beta=True, f2=A2T.F2_WRONG)), "REFUTED",
      "S8 under the narrower stated domain: the witness has p > 0, inside it.", tags=(T_SQ,), label_exact=0,
      frozen="REFUTED", domain=NARROW),
    T("sqrt_plain_base", "S10", files(LX, flux(sqrt_beta=True)), "VERIFIED",
      "Base's own sqrt (no same-source method): A4 not used.", tags=(SV, HM), absent=A4_TAGS, label_exact=0,
      frozen="VERIFIED"),
    # ---------------------------------------------------------------- helpers
    T("lnmean_series", "L1", files(LS), "VERIFIED-UNDER",
      "Tightening: the M5 series is no longer read as the log mean; the log branch gives H_L.",
      tags=(T_LN, SV, HM), absent=(T_SQ,), label=(HL_LS,), label_exact=1, frozen="VERIFIED"),
    T("lnmean_series_le", "L2", files(LS.replace("u < 1.0e-6", "u <= 1.0e-6")), "VERIFIED-UNDER",
      "`<=` at thr: the log branch is q > thr.", tags=(T_LN,),
      label=(HL("((x - y)/(x + y))^2 > 1.0e-6", "1.0e-6", 4),), label_exact=1, frozen="VERIFIED"),
    T("lnmean_abs_ratio", "L3", files(L_ABS_RATIO), "VERIFIED-UNDER", "Coverage: switch on |x/y - 1|.",
      tags=(T_LN,), label=(HL("|x/y - 1| >= 1.0e-3", "1.0e-3", 2),), label_exact=1, frozen="UNKNOWN"),
    T("lnmean_abs_diff", "L4", files(L_ABS_DIFF), "VERIFIED-UNDER", "Coverage: switch on |x - y|.",
      tags=(T_LN,), label=(HL("|x - y| >= 1.0e-8", "1.0e-8", 2),), label_exact=1, frozen="UNKNOWN"),
    T("lnmean_wide_switch", "L5", files(LS.replace("u < 1.0e-6", "u < 0.25")), "VERIFIED-UNDER",
      "Switch point far from the diagonal: H_L with thr 0.25.", tags=(T_LN,),
      label=(HL("((x - y)/(x + y))^2 >= 0.25", "0.25", 4),), label_exact=1, frozen="UNKNOWN"),
    T("lnmean_wrong_series", "L6",
      files(LS.replace("(2 + 2 * u / 3 + 2 * u * u / 5)", "(2 + u / 3)")), "VERIFIED-UNDER",
      "A wrong series: not read; the log branch is exact, so VERIFIED-UNDER H_L (entry 8).", tags=(T_LN,),
      label=(HL_LS,), label_exact=1, frozen="UNKNOWN"),
    T("lnmean_exact_diag", "L7", files(LX), "VERIFIED", "M5 exact (x == y branch): A4 not used.",
      tags=(SV, HM, PM), absent=A4_TAGS, label_exact=0, frozen="VERIFIED"),
    T("inv_lnmean_series", "L8", files(LS + "\n" + ILS, flux(inv=True)), "VERIFIED-UNDER",
      "ln_mean and inv_ln_mean, both with a series: two H_L.", tags=(T_LN, T_ILN),
      label=(HL_LS, HL("((x - y)/(x + y))^2 >= 1.0e-6", "1.0e-6", 13, fn="inv_ln_mean")), label_exact=2,
      frozen="VERIFIED"),
    T("sqrt_and_lnmean", "L9", files(PS + LS, flux(sqrt_beta=True)), "VERIFIED-UNDER",
      "Package sqrt and a series helper: label H_L, H_S discharged beside it.", tags=(T_SQ, T_LN),
      label=(dict(HL_LS, thr_where="src/math.jl:5"),), label_exact=1, discharged=(HS0,), frozen="VERIFIED"),
    T("lnmean_series_wrong_flux", "L10", files(LS, flux(f2=A2T.F2_WRONG)), "REFUTED",
      "L1 with the wrong f2: a witness with every helper call in its log branch.", tags=(T_LN,), label_exact=0,
      frozen="REFUTED", point=P_NAMED),
    T("lnmean_wrong_log_branch", "L11", files(LS.replace("return (x - y) / log(x / y)", "return 2 * (x - y) / log(x / y)")),
      "REFUTED", "A wrong log branch: refuted by A4's witness in the log-branch region (L2), never VERIFIED-UNDER.",
      tags=(T_LN,), label_exact=0, frozen="UNKNOWN", point=P_NAMED),
    U("lnmean_reversed_switch", "L12", files(LS.replace("u < 1.0e-6", "u > 1.0e-6")),
      "The exact formula on the side containing the diagonal: refused."),
    U("lnmean_thr_not_literal", "L13", files("const LN_EPS = 1.0e-6\n\n" + LS.replace("u < 1.0e-6", "u < LN_EPS")),
      "The threshold is a name, not a literal: refused."),
    U("lnmean_shadowed_log", "L14", files(LS + "\nlog(x::Real) = 2 * Base.log(x)\n"),
      "The helper's log is the package's log, 2 ln x: refused."),
    U("lnmean_float_claim", "L15", files(LS), "A4 used under a float claim: G0.", reason="G0", frozen="VERIFIED",
      kept=False, claim="float"),
    U("lnmean_thr_zero", "L16", files(LS.replace("u < 1.0e-6", "u < 0.0")), "thr = 0: refused."),
    U("lnmean_f2_thr_ge_one", "L17", files(LS.replace("u < 1.0e-6", "u < 1.5")),
      "f2 < 1 always: the log branch is never taken; refused."),
    T("lnmean_two_methods", "L18", files(L_TWO), "VERIFIED-UNDER",
      "Two number methods, two switches: both hypotheses listed.", tags=(T_LN,),
      label=(HL_LS, HL("|x/y - 1| >= 1.0e-3", "1.0e-3", 11)), label_exact=2, frozen="UNKNOWN"),
    U("lnmean_series_loop", "L19", files(L_LOOP), "A loop on the series side: refused."),
    T("lnmean_series_reading_s", "L20", files(LS), "VERIFIED-UNDER", "L1 under reading S.", tags=(T_LN,),
      label=(HL_LS,), label_exact=1, frozen="VERIFIED", reading="S"),
    T("lnmean_series_muladd", "L21", files(LS, A2T.wrap(flux()), using=A2T.MUL), "VERIFIED-UNDER",
      "A1 and A4 on one key.", tags=(MM, T_LN, SV), label=(HL_LS,), label_exact=1, frozen="UNKNOWN"),
    U("lnmean_series_no_staticarrays", "L22", files(LS, using=""),
      "A2 refuses (no StaticArrays import); A4 not applied.", reason="external call", frozen="VERIFIED", kept=False),
    T("lnmean_and_sqrt_undischarged", "L23", files(PS + LS, flux(sqrt_beta=True)), "VERIFIED-UNDER",
      "L9 under the narrower domain: H_L, H_S and H_D.", tags=(T_SQ, T_LN),
      label=(dict(HL_LS, thr_where="src/math.jl:5"), HS0, HD), label_exact=3, domain=NARROW),
    # ---------------------------------------------------------------- mutants
    U("sqrt_unread_body", "M1", files(PS_UNREAD + LX, flux(sqrt_beta=True)),
      "A sqrt body the reader cannot reduce: refused, the frozen reason."),
    U("sqrt_differs_on_domain", "M2", files(PS_SHIFT + LX, flux(sqrt_beta=True)), "NaN on [0, 1): refused."),
    U("sqrt_guard_gt_wrong_side", "M3", files(PS_GT_WRONG + LX, flux(sqrt_beta=True)),
      "x > 0 takes the NaN branch: refused."),
    U("sqrt_scaled", "M4", files(PS_SCALED + LX, flux(sqrt_beta=True)), "2 sqrt(x): refused."),
    U("sqrt_float_claim", "M5", SQ, "A4 used under a float claim: G0.", reason="G0", frozen="VERIFIED", kept=False,
      claim="float"),
    U("sqrt_ext_override_wrong", "M6", files(PS + LX, flux(sqrt_beta=True), ext={"ext/ToyExt.jl": EXT_SQRT}),
      "A CPU method in ext/ (2 sqrt(x) for Float64): the A3' tripwire's hit stays.", kept=False),
    U("lnmean_no_branch", "M7", files(L_NO_BRANCH), "No switch: 0/0 at x = y; refused."),
    T("lnmean_wrong_log_branch_undischarged", "M8",
      files(PS + LS.replace("return (x - y) / log(x / y)", "return 2 * (x - y) / log(x / y)"), flux(sqrt_beta=True)),
      "REFUTED", "L11 with the package sqrt under the narrower domain: never VERIFIED-UNDER.", tags=(T_LN,),
      label_exact=0, domain=NARROW),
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
    (OUT / "MANIFEST.json").write_text(json.dumps({"entry": ENTRY, "toys": manifest}, indent=1, ensure_ascii=False)
                                       + "\n", encoding="utf-8")
    return len(manifest)


if __name__ == "__main__":
    print(write(), "toys in", OUT)
