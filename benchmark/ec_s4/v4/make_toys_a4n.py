"""Reader v4, A4 amendment (a name-bound threshold): write benchmark/ec_s4/v4/toys/a4n/<id>/src/*.jl and MANIFEST.json.

The toys and their expected verdicts are those of the amendment entry
benchmark/prereg/20261211T134848Z-ec-s4-v4-a4-amendment-name-bound-threshold.md (part 7: P1-P8, X1-X16), written
before the amended code ran on any of them. The mini-package, the flux and the expectation format are the A4 toys'
(make_toys_a4.py, not edited); the label expectations may also name the fields of the amendment's part 4 (thr_name,
thr_assign, thr_assign_where, thr_value, thr_types), which run_toys_a4.checks compares when present. "frozen" is not
fixed for any of these toys.

Usage: uv run python benchmark/ec_s4/v4/make_toys_a4n.py   (rewrites the toy tree; the committed tree must match)
"""
from __future__ import annotations

import json
import shutil
import struct
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "toys" / "a4n"
ENTRY = "20261211T134848Z-ec-s4-v4-a4-amendment-name-bound-threshold.md"

sys.path.insert(0, str(HERE))
import make_toys_a4 as MT  # noqa: E402  (the A4 toys' package, flux and expectation helpers; not edited)

A2T = MT.A2T
T_LN, T_ILN = MT.T_LN, MT.T_ILN

SERIES = "        return (x + y) / (2 + 2 * u / 3 + 2 * u * u / 5)\n"
LOGB = "    return (x - y) / log(x / y)\n"


def helper(sig="ln_mean(x, y)", assign="    threshold = 1.0e-6\n", cond="u < threshold", near="", after="",
           series=SERIES, log=LOGB, extra=""):
    """LS of the A4 entry with the threshold bound to a name (P1 by default)."""
    return (f"@inline function {sig}\n{assign}    z = (x - y) / (x + y)\n    u = z * z\n    if {cond}\n"
            f"{near}{series}    end\n{after}{log}end\n{extra}")


P1 = helper()
F64_1EM6 = str(Fraction(float("1.0e-6")))
F64_1EM4 = str(Fraction(float("1.0e-4")))
F32_1EM4 = str(Fraction(struct.unpack("f", struct.pack("f", float("1.0e-4")))[0]))
TYPES_PARAM = "Float64 or BigFloat (another T is not covered)"

PAIR = """@inline function ln_mean(x, y)
    threshold = 1.0e-4
    z = (x - y) / (x + y)
    u = z * z
    if u < threshold
        return (x + y) / (2 * (1 + u / 3 + u * u / 5 + u * u * u / 7))
    else
        return (x - y) / log(x / y)
    end
end

@inline function inv_ln_mean(x, y)
    threshold = 1.0e-4
    z = (x - y) / (x + y)
    u = z * z
    if u < threshold
        return 2 * (1 + u / 3 + u * u / 5 + u * u * u / 7) / (x + y)
    else
        return log(x / y) / (x - y)
    end
end
"""


def HN(name="threshold", thr="1.0e-6", assign="1.0e-6", aline=2, sline=5, value=F64_1EM6, types="any",
       fn="ln_mean", text="((x - y)/(x + y))^2 >= "):
    return {"kind": fn, "text": [text + name], "function": fn, "file": "src/math.jl", "thr": thr,
            "thr_where": f"src/math.jl:{sline}", "thr_name": name, "thr_assign": assign,
            "thr_assign_where": f"src/math.jl:{aline}", "thr_value": value, "thr_types": types}


def V(id_, entry, fs, verdict, why, **kw):
    t = MT.T(id_, entry, fs, verdict, why, **kw)
    t["rule"] = "A4 amendment: name-bound threshold"
    return t


def X(id_, entry, math, why):
    t = MT.U(id_, entry, MT.files(math), why, frozen=None, kept=False)
    t["rule"] = "A4 amendment: name-bound threshold"
    return t


TOYS = [
    # ---------------------------------------------------------------- admitted
    V("thr_name_literal", "P1", MT.files(P1), "VERIFIED-UNDER",
      "`threshold = 1.0e-6` once, before the switch: thr read from the name, V = the Float64 value.",
      tags=(T_LN,), absent=(MT.T_SQ,), label=(HN(),), label_exact=1),
    V("thr_name_convert_param", "P2",
      MT.files(helper(sig="ln_mean(x::RealT, y::RealT) where {RealT <: Real}",
                      assign="    epsilon_f2 = convert(RealT, 1.0e-6)\n", cond="u < epsilon_f2")),
      "VERIFIED-UNDER", "convert(T, literal), T a type parameter: V for T = Float64 or BigFloat.", tags=(T_LN,),
      label=(HN(name="epsilon_f2", assign="convert(RealT, 1.0e-6)", types=TYPES_PARAM),), label_exact=1),
    V("thr_name_T_call_param", "P3",
      MT.files(helper(sig="ln_mean(x::RealT, y::RealT) where {RealT <: Real}",
                      assign="    epsilon_f2 = RealT(1.0e-6)\n", cond="u < epsilon_f2")),
      "VERIFIED-UNDER", "T(literal), T a type parameter.", tags=(T_LN,),
      label=(HN(name="epsilon_f2", assign="RealT(1.0e-6)", types=TYPES_PARAM),), label_exact=1),
    V("thr_name_float32_concrete", "P4", MT.files(helper(assign="    threshold = Float32(1.0e-4)\n")),
      "VERIFIED-UNDER", "Float32(literal): V = fl32(fl64(1.0e-4)).", tags=(T_LN,),
      label=(HN(thr="1.0e-4", assign="Float32(1.0e-4)", value=F32_1EM4, types="Float32"),), label_exact=1),
    V("thr_name_f32_literal", "P5", MT.files(helper(assign="    threshold = 1.0f-4\n")),
      "VERIFIED-UNDER", "A Float32 literal: V = fl32(1.0e-4).", tags=(T_LN,),
      label=(HN(thr="1.0f-4", assign="1.0f-4", value=F32_1EM4),), label_exact=1),
    V("thr_name_if_else_pair", "P6", MT.files(PAIR, MT.flux(inv=True)), "VERIFIED-UNDER",
      "The frozen toy helpers' form, ln_mean and inv_ln_mean: two name-bound H_L.", tags=(T_LN, T_ILN),
      label=(HN(thr="1.0e-4", assign="1.0e-4", value=F64_1EM4),
             HN(thr="1.0e-4", assign="1.0e-4", value=F64_1EM4, aline=13, sline=16, fn="inv_ln_mean")),
      label_exact=2),
    V("thr_name_wrong_flux", "P7", MT.files(P1, MT.flux(f2=A2T.F2_WRONG)), "REFUTED",
      "P1 with the wrong f2.", tags=(T_LN,), label_exact=0),
    V("thr_name_wrong_log_branch", "P8", MT.files(helper(log="    return 2 * (x - y) / log(x / y)\n")), "REFUTED",
      "P1 with a wrong log branch: never VERIFIED-UNDER.", tags=(T_LN,), label_exact=0),
    # ---------------------------------------------------------------- refused
    X("thr_name_reassigned_in_branch", "X1", helper(near="        threshold = 0.5\n"),
      "Reassigned on the series side."),
    X("thr_name_reassigned_before", "X2", helper(assign="    threshold = 1.0e-6\n    threshold = 0.25\n"),
      "A second assignment before the switch."),
    X("thr_name_opassign", "X3", helper(assign="    threshold = 1.0e-6\n    threshold *= 2\n"),
      "An op-assignment."),
    X("thr_name_assigned_after", "X4", helper(assign="", after="    threshold = 1.0e-6\n"),
      "The only assignment stands after the switch."),
    X("thr_name_from_eps", "X5", helper(assign="    threshold = eps() * 4500\n"), "Assigned from an expression."),
    X("thr_name_oftype", "X6", helper(assign="    threshold = oftype(x, 1.0e-6)\n"),
      "oftype is not one of the admitted forms."),
    X("thr_name_convert_typeof", "X7", helper(assign="    threshold = convert(typeof(x), 1.0e-6)\n"),
      "convert to a type that is neither a type parameter nor a concrete float type."),
    X("thr_name_global_const", "X8", "const threshold = 1.0e-6\n\n" + helper(assign=""), "A const global."),
    X("thr_name_global_plain", "X9", "threshold = 1.0e-6\n\n" + helper(assign=""), "A non-const global."),
    X("thr_name_argument_default", "X10", helper(sig="ln_mean(x, y, threshold = 1.0e-6)", assign=""),
      "An argument default."),
    X("thr_name_keyword_default", "X11", helper(sig="ln_mean(x, y; threshold = 1.0e-6)", assign=""),
      "A keyword default."),
    X("thr_name_let_shadow", "X12",
      helper(series="        return let threshold = 0.5\n            (x + y) / (2 + 2 * u / 3 + 2 * u * u / 5)\n"
                    "        end\n"),
      "The name rebound by an inner let."),
    X("thr_name_field", "X13", "const LN = (thr = 1.0e-6,)\n\n" + helper(assign="", cond="u < LN.thr"),
      "Field access, not an identifier."),
    X("thr_name_closure_assign", "X14", helper(near="        bump = () -> threshold = 0.5\n"),
      "A closure assigns the name."),
    X("thr_name_inner_function", "X15",
      helper(near="        function bump()\n            threshold = 0.5\n        end\n"),
      "A nested function in the body (opaque to the parser)."),
    X("thr_name_int_literal", "X16",
      "@inline function ln_mean(x, y)\n    threshold = 1\n    if abs(x - y) < threshold\n        return x\n    end\n"
      "    return (x - y) / log(x / y)\nend\n",
      "An integer literal is not admitted."),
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
