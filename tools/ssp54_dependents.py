"""What depends on the stored SSPRK(5,4) table, and would the 1e-15 edit move it?
DEVELOPMENT, NOT A RESULT: a one-off report (2026-12-02); it changes no kernel and does not touch
physverify/schemes/ssp.py.

    uv run python tools/ssp54_dependents.py           # print the numbers behind benchmark/ssp54_dependents.md
    uv run python tools/ssp54_dependents.py --json    # the same rows as JSON

ssp.METHODS["ssprk54"] stores the 15-digit Shu-Osher table with one edit: the last alpha entry,
printed 0.386708617503269, is stored as ...268 so that the row sums to exactly 1. Two tables are compared:

  STORED   ssp.METHODS["ssprk54"] as it is;
  PRINTED  the same with alpha[5][4] = 0.386708617503269 (the printed value).

PRINTED's last alpha row sums to 1 + 1e-15, so `ssp.shu_osher_K` refuses it (Unsupported). That refusal is what
the code would do with the printed table; every consumer would then get UNKNOWN (or an exception in the tests).
The script reports that literal outcome and, separately, the "K reading" of PRINTED: K built by the same
recursion K_ik = beta_ik + sum_{k<l<i} alpha_il K_lk without the row-sum check (alpha_i0 never enters K, so
this drops the stray (1 + 1e-15) u_0 term of the last stage). Every number for PRINTED below is that K reading,
computed by the unmodified ssp.py code with `ssp.shu_osher_K` swapped for an unchecked copy inside this process.

All values are exact (Fractions) or exact rational enclosures from ssp.coefficient; decimals are printed to 20
places (an enclosure's lo rounded down, hi rounded up).
"""

from __future__ import annotations

import contextlib
import copy
import json
import sys
from decimal import ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_EVEN, Decimal, localcontext
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from physverify import schemes  # noqa: E402
from physverify.schemes import ssp, ssp_class  # noqa: E402

STORED = copy.deepcopy(ssp.METHODS["ssprk54"])
PRINTED = copy.deepcopy(STORED)
assert PRINTED["shu_osher"]["alpha"][4][4] == "0.386708617503268"
PRINTED["shu_osher"]["alpha"][4][4] = "0.386708617503269"
SCHEME = ROOT / "schemes" / "ssp" / "advection-muscl-minmod-ssprk54.json"


def dec(q: Fraction, places: int = 20, rounding=ROUND_HALF_EVEN) -> str:
    with localcontext() as ctx:
        ctx.prec = 80
        x = Decimal(q.numerator) / Decimal(q.denominator)
        return str(x.quantize(Decimal(1).scaleb(-places), rounding=rounding))


def enc(lo: Fraction, hi: Fraction, places: int = 20) -> str:
    if lo == hi:
        return dec(lo, places)
    return f"[{dec(lo, places, ROUND_FLOOR)}, {dec(hi, places, ROUND_CEILING)}]"


def unchecked_shu_osher_K(alpha, beta) -> list:
    """ssp.shu_osher_K without the row-sum check (the K reading of an inconsistent form)."""
    alpha, beta = ssp._fr(alpha), ssp._fr(beta)
    s = len(alpha)
    K = [[Fraction(0)] * (s + 1) for _ in range(s + 1)]
    for i in range(1, s + 1):
        for k in range(i):
            K[i][k] = beta[i - 1][k] + sum((alpha[i - 1][l] * K[l][k] for l in range(k + 1, i)), Fraction(0))
    return K


@contextlib.contextmanager
def table(which: str):
    """Run ssp.py's own code with METHODS["ssprk54"] = STORED or PRINTED (K reading), restored afterwards."""
    saved_m, saved_k = ssp.METHODS["ssprk54"], ssp.shu_osher_K
    ssp.METHODS["ssprk54"] = STORED if which == "stored" else PRINTED
    if which == "printed":
        ssp.shu_osher_K = unchecked_shu_osher_K
    try:
        yield
    finally:
        ssp.METHODS["ssprk54"], ssp.shu_osher_K = saved_m, saved_k


def order_residuals(K) -> list[Fraction]:
    """The eight fourth-order conditions (as in tests/test_ssp.py), got - want, exactly."""
    s = len(K) - 1
    A = [K[i][:s] for i in range(s)]
    b = K[s][:s]
    c = [sum(r, Fraction(0)) for r in A]
    mv = lambda M, x: [sum((M[i][j] * x[j] for j in range(s)), Fraction(0)) for i in range(s)]
    dot = lambda x, y: sum((p * q for p, q in zip(x, y)), Fraction(0))
    Ac, Ac2 = mv(A, c), mv(A, [x * x for x in c])
    AAc = mv(A, Ac)
    one = [Fraction(1)] * s
    got = [dot(b, one), dot(b, c), dot(b, [x * x for x in c]), dot(b, Ac), dot(b, [x ** 3 for x in c]),
           dot(b, [x * y for x, y in zip(c, Ac)]), dot(b, Ac2), dot(b, AAc)]
    want = [Fraction(1), Fraction(1, 2), Fraction(1, 3), Fraction(1, 6), Fraction(1, 4), Fraction(1, 8),
            Fraction(1, 12), Fraction(1, 24)]
    return [g - w for g, w in zip(got, want)]


def measure(which: str) -> dict:
    with table(which):
        K = ssp.method_K("ssprk54")[0]
        c = ssp.coefficient("ssprk54")
        out = {"K": K, "C": c["C"], "lo": c["lo"], "hi": c["hi"], "r": c["r"], "binding": c["binding"],
               "form_ratio": c["form"]["c"], "form_admissible": c["form"]["admissible"],
               "cert_ratio": c["certificate"]["ratio"],
               "cert_same_method": ssp.shu_osher_K(c["certificate"]["alpha"], c["certificate"]["beta"]) == K,
               "witness_new_step_negative": bool(c["witness"] and c["witness"]["is the new step"]
                                                 and c["witness"]["stages"][-1] < 0),
               "witness_dt": c["witness"]["dt/tau"]}
        res = order_residuals(K)
        out["order_residuals"] = res
        out["order_max"] = max(abs(x) for x in res)
        out["stab_poly"] = ssp.stability_polynomial(K)
        # tests/test_ssp_class.py:116-117
        coef = lambda rel: ssp_class.ssp_coefficient(
            {"claims": {"ssp_coefficient": {"method": "ssprk54", "relation": rel, "value": "3/2"}}})["status"]
        out["C>=3/2"], out["C<=3/2"] = coef(">="), coef("<=")
        # schemes/ssp/advection-muscl-minmod-ssprk54.json, the whole check as the scheme pipeline runs it
        rep = schemes.check(schemes.load(SCHEME))
        out["claim"] = {v["claim"]: v["verdict"] for v in rep["claims"]}
        out["checks"] = {r["check"]: r["status"] for r in rep["checks"]}
        ssp_row = {r["check"]: r for r in rep["checks"]}["ssp"]
        out["ssp_detail"] = ssp_row["detail"]
        out["fe_range"] = Fraction(ssp_row["witness"]["forward-Euler range"][1])
        out["printed_C"] = f"{float(c['lo']):.15g}"     # what the ssp detail prints ("C ~ ...")
    return out


def same_C(S: dict, P: dict) -> dict:
    """Why C is the same number, not just the same enclosure: K rows 0..4 are identical (alpha[5][4] enters
    only row 5), so the entries v_i, P_ik with i <= 4, the binding ones among them, are the same polynomials;
    and every row-5 entry of either table is >= 0 on [0, hi] (decided exactly), so none of them can move the
    first sign change below hi. C is the first sign change of the same polynomials in both."""
    from physverify.schemes import univariate as U
    rows_equal = all(S["K"][i] == P["K"][i] for i in range(5))
    out = {"K rows 0..4 equal": rows_equal}
    for name, m in (("stored", S), ("printed", P)):
        ents = [(lab, p) for lab, p in ssp._entries(m["K"]) if lab == "v_5" or lab.startswith("P_5")]
        out[f"row-5 entries >= 0 on [0, hi] ({name})"] = all(U.nonneg_on(p, 0, m["hi"])["nonneg"] for _, p in ents)
    out["binding in rows <= 4"] = all(int(b.split("_")[1][0]) <= 4 for b in S["binding"] + P["binding"])
    return out


def set4_specs() -> list[dict]:
    """The set-4 and dev specs carry their own arrays (not the stored method). Their recorded verdict, and
    what the same spec would give with ...269 (literal code path, and K reading)."""
    out = []
    for f, k in (("benchmark/later_readings/specs_v4_r1.json", "ssp54-printed-coefficient"),
                 ("benchmark/later_readings/specs_dev_v4_r1.json", "ssp-coefficient-5stage-4th-order-printed")):
        spec = json.load(open(ROOT / f))["specs"][k]
        so = spec["claims"]["ssp_coefficient"]["method"]["shu_osher"]
        same = ssp.shu_osher_K(so["alpha"], so["beta"]) == ssp.method_K(STORED)[0]
        as_given = ssp_class.ssp_coefficient(spec)
        s269 = copy.deepcopy(spec)
        s269["claims"]["ssp_coefficient"]["method"]["shu_osher"]["alpha"][4][4] = "0.386708617503269"
        lit = ssp_class.ssp_coefficient(s269)
        with table("printed"):
            kr = ssp_class.ssp_coefficient(s269)
        out.append({"file": f, "spec": k, "same rationals as stored": same, "as given": as_given["status"],
                    "with ...269, literal": f"{lit['status']} ({lit['detail'][:60]}...)",
                    "with ...269, K reading": kr["status"]})
    return out


def literal_printed() -> str:
    """What the unmodified code does with the printed table."""
    try:
        ssp.method_K(PRINTED)
    except ssp.Unsupported as ex:
        return f"Unsupported: {ex}"
    return "accepted"


def rows(S: dict, P: dict) -> list[dict]:
    R = []

    def add(consumer, where, s, p, diff, recorded, moves):
        R.append({"consumer": consumer, "where": where, "stored": s, "printed": p, "difference": diff,
                  "recorded": recorded, "moves": moves})

    dlo = P["lo"] - S["lo"]
    add("C of SSPRK(5,4) (ssp.coefficient enclosure, width < 2^-64)", "physverify/schemes/ssp.py:281",
        enc(S["lo"], S["hi"]), enc(P["lo"], P["hi"]), f"{float(dlo):+.3e} (lo to lo)",
        "not recorded as a number; see the rows below", "-")
    add("ratio of the stored Shu-Osher form (min alpha/beta)", "physverify/schemes/ssp.py:155",
        dec(S["form_ratio"]), dec(P["form_ratio"]), f"{float(P['form_ratio'] - S['form_ratio']):+.3e}",
        "not recorded", "-")
    add("test_ssprk54_enclosure: 1.508180049189 < lo < hi < 1.508180049190, width < 2^-64, |form - 1.50818004918983| < 1e-13",
        "tests/test_ssp.py:29", "passes", _enclosure_test(P), "-", "pass", "no" if _enclosure_test(P) == "passes" else "YES")
    add("test_ssprk54_is_fourth_order_to_rounding: 8 order conditions to 1e-14 (max |got - want|)",
        "tests/test_ssp.py:42", dec(S["order_max"], 20), dec(P["order_max"], 20),
        f"{float(P['order_max'] - S['order_max']):+.3e}", "pass (< 1e-14)",
        "no" if P["order_max"] < Fraction(1, 10 ** 14) else "YES")
    add("certificate is an admissible form of the same method, none above C", "tests/test_ssp.py:66",
        f"ratio {dec(S['cert_ratio'])}, same method {S['cert_same_method']}",
        f"ratio {dec(P['cert_ratio'])}, same method {P['cert_same_method']}", "-", "pass",
        "no" if P["cert_same_method"] else "YES")
    add("class witness above C: the new step is negative at dt = hi", "tests/test_ssp.py:101",
        f"negative new step: {S['witness_new_step_negative']}", f"negative new step: {P['witness_new_step_negative']}",
        "-", "pass", "no" if P["witness_new_step_negative"] else "YES")
    add("ssp_class: C(ssprk54) >= 3/2 and <= 3/2", "tests/test_ssp_class.py:116",
        f"{S['C>=3/2']} / {S['C<=3/2']}", f"{P['C>=3/2']} / {P['C<=3/2']}", "-", "VERIFIED / REFUTED",
        "no" if (P["C>=3/2"], P["C<=3/2"]) == ("VERIFIED", "REFUTED") else "YES")
    add("MUSCL-minmod + SSPRK(5,4), TVD to nu = 3/4: forward-Euler range cfl / r", SCHEME.relative_to(ROOT).as_posix(),
        dec(S["fe_range"]), dec(P["fe_range"]), f"{float(P['fe_range'] - S['fe_range']):+.3e}",
        "forward Euler (MUSCL minmod) TVD up to 1/2; range ~0.4973 < 1/2", "no" if P["fe_range"] < Fraction(1, 2) else "YES")
    add("same scheme: claim ssp_preserves and checks ssp / ssp_linear / ssp_violation", SCHEME.relative_to(ROOT).as_posix(),
        _claim(S), _claim(P), "-",
        "VERIFIED; ssp VERIFIED, ssp_linear NOT_APPLICABLE, ssp_violation UNKNOWN (tests/test_ssp.py:155; "
        "papers/scheme-claims/quantifier_rule_measured.json:2547, :7488; lean_measured_*.json)",
        "no" if _claim(P) == _claim(S) else "YES")
    add("printed C in the ssp detail ('C ~ %.15g')", "physverify/schemes/ssp.py:515", S["printed_C"], P["printed_C"],
        "-", "in the detail text only (not stored in verdict files)", "no" if P["printed_C"] == S["printed_C"] else "YES")
    add("docs: C 'around 1.50818004918983' (14 places) and 'TVD up to nu = 3/4'", "docs/class-theorems.md:130, :150",
        dec(S["lo"], 14), dec(P["lo"], 14), "-", "1.50818004918983; 3/4",
        "no" if dec(P["lo"], 14) == dec(S["lo"], 14) == "1.50818004918983" else "YES")
    return R


def _enclosure_test(m: dict) -> str:
    ok = (m["C"] is None and Fraction("1.508180049189") < m["lo"] < m["hi"] < Fraction("1.508180049190")
          and m["hi"] - m["lo"] < ssp.EPS and m["r"] <= m["lo"] and m["lo"] - m["r"] < Fraction(1, 10 ** 9)
          and m["form_admissible"] and m["form_ratio"] <= m["hi"]
          and abs(float(m["form_ratio"]) - 1.50818004918983) < 1e-13)
    return "passes" if ok else "fails"


def _claim(m: dict) -> str:
    c = m["checks"]
    return (f"{m['claim']['ssp_preserves']}; ssp {c['ssp']}, ssp_linear {c['ssp_linear']}, "
            f"ssp_violation {c['ssp_violation']}")


def main() -> None:
    S, P = measure("stored"), measure("printed")
    lit = literal_printed()
    R = rows(S, P)
    moved = [r["consumer"] for r in R if r["moves"] == "YES"]
    sc, s4 = same_C(S, P), set4_specs()
    if "--json" in sys.argv:
        print(json.dumps({"literal_printed": lit, "same_C": sc, "set4_specs": s4, "rows": R, "moved": moved},
                         indent=1))
        return
    print("Literal printed table through ssp.method_K:", lit)
    print()
    print("Why C is identical:", sc)
    print()
    print("Set-4 / dev specs with their own arrays (not consumers):")
    for x in s4:
        print("  ", x)
    print()
    print("Exact values (K reading for PRINTED):")
    print("  C stored  in", enc(S["lo"], S["hi"], 22), " binding", S["binding"])
    print("  C printed in", enc(P["lo"], P["hi"], 22), " binding", P["binding"])
    print("  C printed - C stored, lo - lo =", dec(P["lo"] - S["lo"], 30), "; hi - hi =", dec(P["hi"] - S["hi"], 30))
    print("  form ratio stored  =", S["form_ratio"], "=", dec(S["form_ratio"]))
    print("  form ratio printed =", P["form_ratio"], "=", dec(P["form_ratio"]))
    print("  K[5][k] printed - stored:", [str(P["K"][5][k] - S["K"][5][k]) for k in range(5)])
    print("  order residuals stored :", [f"{float(x):+.3e}" for x in S["order_residuals"]])
    print("  order residuals printed:", [f"{float(x):+.3e}" for x in P["order_residuals"]])
    print("  stability polynomial gamma_j stored  :", [dec(g) for g in S["stab_poly"]])
    print("  stability polynomial gamma_j printed :", [dec(g) for g in P["stab_poly"]])
    print("  forward-Euler range stored  =", S["fe_range"])
    print("  forward-Euler range printed =", P["fe_range"])
    print()
    print("| consumer | file:line | stored | printed entry (K reading) | difference | recorded output | moves? |")
    print("|---|---|---|---|---|---|---|")
    for r in R:
        print(f"| {r['consumer']} | `{r['where']}` | {r['stored']} | {r['printed']} | {r['difference']} | "
              f"{r['recorded']} | {r['moves']} |")
    print()
    print(f"the 1e-15 edit moves {len(moved)} recorded outputs" + (": " + "; ".join(moved) if moved else ""))


if __name__ == "__main__":
    main()
