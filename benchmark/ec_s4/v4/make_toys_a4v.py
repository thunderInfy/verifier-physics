"""Reader v4, A4 amendment (the threshold is the value the comparison executes with; no rebound argument): write
benchmark/ec_s4/v4/toys/a4v/<id>/src/*.jl and MANIFEST.json.

The toys and their expected verdicts are those of the amendment entry
benchmark/prereg/20261211T165642Z-ec-s4-v4-a4-amendment-executed-threshold.md (part 6: V1-V8, W1-W8), written before
the amended code ran on any of them. The mini-package, the flux and the expectation format are the A4 toys'
(make_toys_a4.py) and the helper text the name-bound amendment's (make_toys_a4n.py), neither edited. Label
expectations may also name thr_exact, thr_literal_type, thr_q_types and thr_cmp (part 4), and an UNKNOWN toy's
expectation names "a4_refusal", a substring the A4 refusal cause must contain; run_toys_a4.checks compares them when
present. The exact values below are computed here from the decimal text (Fraction and IEEE rounding by Python's own
float / struct), not by overload_a4.py. "frozen" is not fixed for any of these toys.

Usage: uv run python benchmark/ec_s4/v4/make_toys_a4v.py   (rewrites the toy tree; the committed tree must match)
"""
from __future__ import annotations

import decimal
import json
import shutil
import struct
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "toys" / "a4v"
ENTRY = "20261211T165642Z-ec-s4-v4-a4-amendment-executed-threshold.md"

sys.path.insert(0, str(HERE))
import make_toys_a4 as MT  # noqa: E402  (package, flux and expectation helpers; not edited)
import make_toys_a4n as MN  # noqa: E402  (the LS helper with a name-bound threshold; not edited)

T_LN = MT.T_LN
RULE = "A4 amendment: executed threshold value"


def f64(text):
    return Fraction(float(text))


def f32(text):
    return Fraction(struct.unpack("f", struct.pack("f", float(text)))[0])


def exact(v: Fraction) -> str:
    with decimal.localcontext() as ctx:
        ctx.prec = 2000
        d = decimal.Decimal(v.numerator) / decimal.Decimal(v.denominator)
        s = format(d.normalize(), "E") if d else "0"
    return f"{s} = {float(v).hex()}"


ALL = "Float16, Float32, Float64 or BigFloat"
F64_1EM4, F32_1EM4 = f64("1.0e-4"), f32("1.0e-4")
assert F64_1EM4 > Fraction(1, 10 ** 4) > F32_1EM4


def LS(sig="ln_mean(x, y)", cond="u < 1.0e-4", **kw):
    """LS of the A4 entry (inline threshold unless `assign` is given)."""
    return MN.helper(sig=sig, assign=kw.pop("assign", ""), cond=cond, **kw)


def HV(thr, value, ltype, qtypes, cmp, text=None, line=4, fn="ln_mean", q="((x - y)/(x + y))^2", op=">="):
    """One inline H_L expectation with the fields of the entry's part 4."""
    return {"kind": fn, "function": fn, "file": "src/math.jl", "thr": thr, "thr_where": f"src/math.jl:{line}",
            "text": [text or f"{q} {op} {thr} ({ltype} literal; exactly {exact(value)}; compared in {cmp})"],
            "thr_value": str(value), "thr_exact": exact(value), "thr_literal_type": ltype, "thr_q_types": qtypes,
            "thr_cmp": cmp}


def V(id_, entry, math, why, label, **kw):
    t = MT.T(id_, entry, MT.files(math), "VERIFIED-UNDER", why, tags=(T_LN,), absent=(MT.T_SQ,), label=(label,),
             label_exact=1, **kw)
    t["rule"] = RULE
    return t


def W(id_, entry, math, why, cause, flux_text=None):
    t = MT.U(id_, entry, MT.files(math, flux_text), why, frozen=None, kept=False)
    t["rule"] = RULE
    t["expected"]["a4_refusal"] = cause
    return t


W8_MATH = ("@inline function ln_mean(x, y)\n    z = (x - y) / (x + y)\n    u = z * z\n    y = 2 * y\n"
           "    if u < 1.0e-6\n" + MN.SERIES + "    end\n" + MN.LOGB + "end\n")
MYREAL = "struct MyReal <: Real\n    v::Float64\nend\n\n"
P1_NB = MN.HN() | {"thr_literal_type": "Float64", "thr_cmp": "Float64 or BigFloat", "thr_q_types": ALL,
                   "text": ["((x - y)/(x + y))^2 >= threshold (threshold = 1.0e-6 at src/math.jl:2; exactly",
                            "compared in Float64 or BigFloat)"]}

TOYS = [
    # ---------------------------------------------------------------- admitted: the executed value
    V("thr_lit_bigfloat_sliver", "V1", LS(sig="ln_mean(x::BigFloat, y::BigFloat)"),
      "BigFloat q against the Float64 literal 1.0e-4: compared exactly with fl64(1.0e-4), above 1/10000; the sliver "
      "point x = 101/99, y = 1 (q = 1/10000) is outside the label's region and in the code's series branch.",
      HV("1.0e-4", F64_1EM4, "Float64", "BigFloat", "BigFloat")),
    V("thr_lit_f64_untyped", "V2", LS(), "Unannotated helper, Float64 literal: V = fl64(1.0e-4).",
      HV("1.0e-4", F64_1EM4, "Float64", ALL, "Float64 or BigFloat")),
    V("thr_lit_f32_untyped", "V3", LS(cond="u < 1.0f-4"), "Unannotated helper, Float32 literal: V = fl32(1.0e-4).",
      HV("1.0f-4", F32_1EM4, "Float32", ALL, "Float32, Float64 or BigFloat")),
    V("thr_lit_all_float32", "V4", LS(sig="ln_mean(x::Float32, y::Float32)", cond="u < 1.0f-4"),
      "Both sides Float32: the comparison is done in Float32 at fl32(1.0e-4).",
      HV("1.0f-4", F32_1EM4, "Float32", "Float32", "Float32")),
    V("thr_lit_f64_float32_args", "V5", LS(sig="ln_mean(x::Float32, y::Float32)"),
      "Float32 q against a Float64 literal: q is promoted, the literal keeps fl64(1.0e-4) (not fl32).",
      HV("1.0e-4", F64_1EM4, "Float64", "Float32", "Float64")),
    V("thr_lit_exact_half", "V6", LS(cond="u < 0.5"), "A literal exact in binary: V = 1/2, as the decimal.",
      HV("0.5", Fraction(1, 2), "Float64", ALL, "Float64 or BigFloat")),
    V("thr_lit_int_diff", "V7",
      "@inline function ln_mean(x, y)\n    if abs(x - y) < 1\n        return x\n    end\n"
      "    return (x - y) / log(x / y)\nend\n",
      "An integer literal against |x - y|: compared exactly, V = 1.",
      HV("1", Fraction(1), "Int64", ALL, ALL, line=2, q="|x - y|")),
    V("thr_name_cmp", "V8", MN.P1, "The amendment's P1: the name-bound record gains the comparison type.", P1_NB),
    # ---------------------------------------------------------------- refused
    W("thr_lit_rounds_to_one", "W1", LS(cond="u < 0.99999999999999999"),
      "The literal is the Float64 1.0: f2 < 1, the log branch is never taken.", "never taken"),
    W("thr_type_unreadable", "W2",
      MYREAL + LS(sig="ln_mean(x::MyReal, y::MyReal)") + "\n" + LS(sig="ln_mean(x::Real, y::Real)"),
      "A package number type: its promotion and `<` cannot be read.", "cannot be read"),
    W("thr_name_foo_call", "W3", "Foo(v) = 2 * v\n\n" + MN.helper(assign="    threshold = Foo(1.0e-6)\n"),
      "Foo is neither a type parameter nor a float type (closes nb_type_open).",
      "neither a type parameter nor a concrete float type"),
    W("thr_name_global_decl", "W4", MN.helper(near="        global threshold\n"),
      "`global threshold` in the series side makes the name the module's global (closes nb_scope_off).",
      "global at line"),
    W("thr_name_is_argument", "W5", MN.helper(assign="    y = 1.0e-6\n", cond="u < y"),
      "The threshold name is an argument (closes nb_param_off).", "is an argument"),
    W("thr_name_opassign_series", "W6", MN.helper(near="        threshold *= 2\n"),
      "An op-assignment of the name on the series side.", "op-assignment at line"),
    W("arg_rebound_before_switch", "W7", LS(cond="u < 1.0e-6", assign="    y = 2 * y\n"),
      "The helper rebinds its argument y: its log branch is the log mean of (x, 2y).", "argument y is rebound"),
    W("arg_rebound_after_q", "W8", W8_MATH, "y rebound after q, before the switch: the log branch uses 2y.",
      "argument y is rebound"),
]
TOYS[0]["expected"]["sliver_point"] = {"x": "101/99", "y": "1", "q": "1/10000"}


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
