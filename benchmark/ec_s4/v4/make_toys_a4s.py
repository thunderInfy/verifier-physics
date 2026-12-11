"""Reader v4, A4 amendment (mutation survivors closed; an unranked type refused): write
benchmark/ec_s4/v4/toys/a4s/<id>/src/*.jl and MANIFEST.json.

The toys and their expected verdicts are those of the amendment entry
benchmark/prereg/20261211T220131Z-ec-s4-v4-a4-amendment-survivors-rank-refusal.md (part 2: Y1-Y6), written before
the amended code ran on any of them. The mini-package, the flux and the expectation format are the A4 toys'
(make_toys_a4.py, not edited). A refused toy names "a4_refusal" (a substring of the A4 refusal cause) and, Y2 only,
"a3_refusal" (a substring of the A3' refusal kept in the certificate's static.package_math_refused). "frozen" is not
fixed.

Usage: uv run python benchmark/ec_s4/v4/make_toys_a4s.py   (rewrites the toy tree; the committed tree must match)
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "toys" / "a4s"
ENTRY = "20261211T220131Z-ec-s4-v4-a4-amendment-survivors-rank-refusal.md"

sys.path.insert(0, str(HERE))
import make_toys_a2 as A2T  # noqa: E402  (the wrong f2; not edited)
import make_toys_a4 as MT  # noqa: E402  (package, flux and expectation helpers; not edited)

RULE = "A4 amendment: survivors closed"
SERIES = "        return (x + y) / (2 + 2 * u / 3 + 2 * u * u / 5)\n"
LS_BODY = ("    z = (x - y) / (x + y)\n    u = z * z\n    if u < 1.0e-6\n" + SERIES + "    end\n"
           "    return (x - y) / log(x / y)\nend\n")
WRONG = MT.flux(f2=A2T.F2_WRONG)

Q_LIST = ("@inline function ln_mean(x, y)\n    z = x - y\n    u = z * z\n    if u < 1.0e-12\n" + SERIES
          + "    end\n    return (x - y) / log(x / y)\nend\n")
REGION = MT.LS.replace("u < 1.0e-6", "u < 0.8")
MARGIN = ("@inline function ln_mean(x, y)\n    u = (x - y)^2 / (x + y)^2\n    if u <= 0.7511111111111111\n" + SERIES
          + "    end\n    return (x - y) / log(x / y)\nend\n")
MPMATH = MT.LS.replace("    return (x - y) / log(x / y)\n",
                       "    return (x - y) / log(x / y) + 1.0e20 - 1.0e20 + 1.0e-45\n")
MACRO = ("macro twice(ex)\n    return esc(:(ln_mean(x, y) = 2 * (x - y) / log(x / y)))\nend\n\n"
         "@twice function ln_mean(x, y)\n" + LS_BODY)
assert REGION != MT.LS and MPMATH != MT.LS


def _rule(t, julia=None):
    t["rule"] = RULE
    t["julia"] = julia or "refusal-only"
    return t


def W(id_, entry, fs, why, cause, reason=None, a3=None, julia=None):
    t = MT.U(id_, entry, fs, why, reason=reason, frozen=None, kept=False)
    if cause:
        t["expected"]["a4_refusal"] = cause
    if a3:
        t["expected"]["a3_refusal"] = a3
    return _rule(t, julia)


TOYS = [
    _rule(MT.T("narrow_domain_no_allowance", "Y1", MT.files(MT.LX), "VERIFIED-UNDER",
               "No A4 helper or package sqrt, but the key states pressure of any sign: the reading's p > 0 is listed "
               "(H_D), VERIFIED-UNDER.", tags=(MT.SV, MT.HM, MT.PM), absent=MT.A4_TAGS, label=(MT.HD,),
               label_exact=1, domain=MT.NARROW), julia="none"),
    W("switch_not_in_q_list", "Y2", MT.files(Q_LIST),
      "The switch quantity is (x - y)^2, not in the closed list: refused; the A3' refusal text is kept.",
      "the switch quantity is not ((x - y)/(x + y))^2",
      a3="is neither x == y nor ((x - y)/(x + y))^2 < K"),
    W("region_series_branch_witness", "Y3", MT.files(REGION, WRONG),
      "Wrong f2 and thr 0.8: at every L2 candidate some helper call is in its series branch: UNKNOWN 'series "
      "branch'.", None, reason="series branch", julia="JR"),
    W("margin_boundary_witness", "Y4", MT.files(MARGIN, WRONG),
      "Wrong f2 and thr the Float64 just below 169/225 (op <=): the one candidate whose calls are all above thr is "
      "above it by less than 2^-50 (relative): UNKNOWN 'series branch'.", None, reason="series branch", julia="JM"),
    W("mpmath_disagrees", "Y5", MT.files(MPMATH),
      "A wrong log branch (log mean + 10^-45): the interval witness's residual excludes 0, mpmath at 60 digits loses "
      "the 10^-45 and disagrees: UNKNOWN 're-check failed'.", None, reason="re-check failed", julia="JP"),
    W("package_macro_on_definition", "Y6", MT.files(MACRO),
      "A package macro on the definition (it replaces the method by 2 (x - y)/log(x/y)): refused.",
      "macro @twice on the definition", julia="JD"),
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
