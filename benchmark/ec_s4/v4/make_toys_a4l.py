"""Reader v4, A4 amendment (the helper body is read by an allowlist): write benchmark/ec_s4/v4/toys/a4l/<id>/src/*.jl
and MANIFEST.json.

The toys and their expected verdicts are those of the amendment entry
benchmark/prereg/20261211T201116Z-ec-s4-v4-a4-amendment-body-allowlist.md (part 5: Z1-Z12), written before the
amended code ran on any of them. The mini-package, the flux and the expectation format are the A4 toys'
(make_toys_a4.py), the expectation helpers the executed-value amendment's (make_toys_a4v.py), neither edited. A refused
toy's expectation names "a4_refusal", a substring the A4 refusal cause must contain. "frozen" is not fixed.

Usage: uv run python benchmark/ec_s4/v4/make_toys_a4l.py   (rewrites the toy tree; the committed tree must match)
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "toys" / "a4l"
ENTRY = "20261211T201116Z-ec-s4-v4-a4-amendment-body-allowlist.md"

sys.path.insert(0, str(HERE))
import make_toys_a4 as MT  # noqa: E402  (package, flux and expectation helpers; not edited)
import make_toys_a4v as MV  # noqa: E402  (H_L expectation with the executed-value fields; not edited)

RULE = "A4 amendment: body allowlist"
SERIES = "        return (x + y) / (2 + 2 * u / 3 + 2 * u * u / 5)\n"
LOGB = "    return (x - y) / log(x / y)\n"
LOG_D = "    return d / log(x / y)\n"


def LS(lead="", sig="ln_mean(x, y)", near="", series=SERIES, log=LOGB):
    """LS of the A4 entry (`if u < 1.0e-6`), with statements before z, on the series side, or another log side."""
    return (f"@inline function {sig}\n{lead}    z = (x - y) / (x + y)\n    u = z * z\n    if u < 1.0e-6\n"
            f"{near}{series}    end\n{log}end\n")


def ABS(cond="abs(x - y) < 1.0e-8", lead=""):
    return (f"@inline function ln_mean(x, y)\n{lead}    if {cond}\n        return x\n    end\n"
            "    return (x - y) / log(x / y)\nend\n")


HL6 = MV.HV("1.0e-6", MV.f64("1.0e-6"), "Float64", MV.ALL, "Float64 or BigFloat")


def V(id_, entry, math, why):
    t = MT.T(id_, entry, MT.files(math), "VERIFIED-UNDER", why, tags=(MT.T_LN,), absent=(MT.T_SQ,), label=(HL6,),
             label_exact=1)
    t["rule"] = RULE
    return t


def W(id_, entry, math, why, cause, julia=None):
    t = MT.U(id_, entry, MT.files(math), why, frozen=None, kept=False)
    t["rule"] = RULE
    t["expected"]["a4_refusal"] = cause
    t["julia"] = julia or "refusal-only"
    return t


TOYS = [
    W("closure_ref_counter", "Z1",
      LS(lead="    r = Ref(0.0)\n    bump = () -> (r[] += 1.0)\n    t = bump()\n"),
      "A Ref and a closure that bumps it before the switch; nothing the log side reads changes.", "call to Ref"),
    W("closure_rebinds_local", "Z2",
      LS(lead="    d = x - y\n    bump = () -> (d = 2 * d)\n    t = bump()\n", log=LOG_D),
      "The closure assigns the enclosing local d, which the log side reads: Julia's log branch is 2(x - y)/log(x/y).",
      "lambda at line", julia="J1"),
    W("mutating_call_local_array", "Z3", LS(lead="    a = [x, y]\n    t = reverse!(a)\n"),
      "A local array and a mutating call on it; the array holds copies of the numbers.", "vect at line"),
    W("let_rebinds_local", "Z4",
      LS(lead="    d = x - y\n    t = let\n        d = 2 * d\n    end\n", log=LOG_D),
      "Assigning d inside `let` assigns the enclosing local: Julia's log branch is 2(x - y)/log(x/y).",
      "let at line", julia="J2"),
    W("nested_function_rebinds_arg", "Z5",
      LS(lead="    bump = function ()\n        y = 2 * y\n    end\n    t = bump()\n"),
      "An anonymous function (not opened by the parser) assigns the argument y: the log branch is the log mean of "
      "(x, 2y).", "innerfunction at line", julia="J3"),
    W("rettype_int", "Z6", LS(sig="ln_mean(x, y)::Int"),
      "The return value is converted to Int: InexactError at every non-integer value.", "return type", julia="J4"),
    W("package_abs", "Z7", "abs(v) = v\n\n" + ABS(),
      "The package's own abs is the identity: every x < y takes the series branch and returns x.", "abs",
      julia="J5"),
    V("evalpoly_series", "Z8", LS(series="        return (x + y) / @evalpoly(u, 2, 2 / 3, 2 / 5)\n"),
      "@evalpoly on the series side: modelled exactly (a polynomial), no effect; admitted."),
    V("local_chain_log_side", "Z9", LS(log="    num = x - y\n    den = log(x / y)\n    return num / den\n"),
      "Single-assignment locals on the log side: read by the environment; admitted."),
    W("thr_name_int64_call", "Z10", ABS(cond="abs(x - y) < threshold", lead="    threshold = Int64(1.0)\n"),
      "Int64 is not a float type (N2); with N2's type test off, Int64 has a rank, so the mutant nb_type_open gives "
      "VERIFIED-UNDER here instead of crashing.", "Int64 is neither a type parameter nor a concrete float type"),
    W("local_rebound_log_side", "Z11",
      LS(log="    num = x - y\n    num = num / log(x / y)\n    return num\n"),
      "A local assigned twice on the log side: the reading would be right; refused by the single-assignment rule (a "
      "coverage cost).", "assigned twice"),
    W("series_side_ref", "Z12",
      LS(near="        s = Ref(u)\n", series="        return (x + y) / (2 + 2 * s[] / 3)\n"),
      "A Ref on the series side: outside the series side's allowlist (its value is not read).", "call to Ref"),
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
