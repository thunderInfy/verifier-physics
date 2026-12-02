"""SSPRK(5,4): is the box kernel's UNKNOWN at order 4 about our transcription or about the source?
DEVELOPMENT, NOT A RESULT: a one-off report (benchmark/ssp54_source_check.md); no kernel or ssp.py change.

    uv run python tools/ssp54_source_check.py          # print the run table (markdown) to stdout
    uv run python tools/ssp54_source_check.py --json   # the same rows as JSON

Inputs (every number a string, read exactly; see the report for where each digit comes from):
  (a)  ssp.METHODS["ssprk54"] as stored (Shu-Osher, last alpha entry lowered by 1e-15 to ...268);
  (b)  the same form with the last alpha entry as printed, 0.386708617503269 (that row then sums to 1 + 1e-15;
       the kernel's row-sum condition sum_k alpha[5][k] = 1 is part of the system);
  (c)  NodePy's 30-significant-digit method (canonical Shu-Osher form r, a10, ..., a54; beta = a/r), rewritten
       exactly into the Shu-Osher layout of ssp.py (`nodepy_exact`) and rounded to 25 places (our rounding);
  (d)  the same, correctly rounded to 15 places (what a correct 15-digit printing of that layout would be).

Checkers:
  rk_box     physverify/rk_box.order (box semantics; certificates re-checked by physverify/rk_box_recheck.py
             inside order()). Also printed: the linearized shift, i.e. the optimum of the kernel's own starting LP
             min max_i |u_i| s.t. J_u u = -g(m) (u in half-widths), computed with the kernel's _Search.lp_start,
             and max |g(m)| at the printed values.
  second     secondmethod/secondmethod_rk.py (run as a subprocess on a JSON file). It takes Butcher input only,
             so both checkers are also run on DERIVED Butcher tableaux: (a-exact) the exact Butcher tableau of the
             stored rationals (a point), (a-15) that tableau rounded to 15 places (a box of the same printed
             precision, but a different box from the Shu-Osher one), (c-25) / (d-15) NodePy's exact Butcher
             tableau rounded to 25 / 15 places. Input (b) has no Butcher form (its last row is not consistent),
             so the second method is not run on it.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from physverify import rk_box as R                    # noqa: E402
from physverify.schemes import ssp                    # noqa: E402

SECOND = ROOT / "secondmethod" / "secondmethod_rk.py"
ORDERS = (3, 4)

# (c) NodePy, nodepy/runge_kutta_method.py, loadRKM, RK['SSP54'] (master, read 2026-12-02), digits verbatim.
NODEPY = {"r": "1.50818004918983792280394238804",
          "a10": "0.590832892341420170957903537198",
          "a21": "0.555629506348767435446866746921",
          "a32": "0.379898148511596956060493398669",
          "a43": "0.821920045606868811779872375082",
          "a51": "0.287389178564962746518285272323",
          "a53": "0.133743627067130938349876555961",
          "a54": "0.340859977185510849934857861978"}


def dec(x: Fraction, places: int) -> str:
    """x rounded half-even to `places` decimals, as a string with exactly that many places."""
    n = round(x * 10 ** places)
    sign = "-" if n < 0 else ""
    ip, fp = divmod(abs(n), 10 ** places)
    return f"{sign}{ip}.{str(fp).zfill(places)}"


def stored():
    return ssp.METHODS["ssprk54"]


def printed():
    m = json.loads(json.dumps(stored()))
    assert m["shu_osher"]["alpha"][4][4] == "0.386708617503268"
    m["shu_osher"]["alpha"][4][4] = "0.386708617503269"
    return m


def nodepy_exact():
    """NodePy's method rewritten, exactly in rationals, in the Shu-Osher layout of ssp.py (the 2002 layout).

    NodePy's canonical form: u1 = u0 + (a10/r) dt F(u0); u_i = (1 - a_i,i-1) u0 + a_i,i-1 (u_{i-1} + dt/r
    F(u_{i-1})) for i = 2, 3, 4; u5 = c0 u0 + a51 (u1 + dt/r F(u1)) + a53 (u3 + ...) + a54 (u4 + ...), with
    c0 = 1 - a51 - a53 - a54. Rows 1-4 are already in the 2002 layout. In row 5, a51 (u1 + dt/r F(u1)) =
    (a51/a21) (u2 - (1 - a21) u0) (from the u2 row), which leaves u0 with c0' = c0 - a51 (1 - a21)/a21; that u0 is
    removed with the u4 row, u0 = (u4 - a43 u3 - a43 dt/r F(u3)) / (1 - a43). With d = c0' / (1 - a43):
    alpha5 = (0, 0, a51/a21, a53 - d a43, a54 + d), beta5 = (0, 0, 0, (a53 - d a43)/r, a54/r). The same method
    (same Butcher tableau): checked in main() by comparing ssp.shu_osher_K of both forms."""
    a = {k: Fraction(v) for k, v in NODEPY.items()}
    r = a["r"]
    c0 = 1 - a["a51"] - a["a53"] - a["a54"]
    d = (c0 - a["a51"] * (1 - a["a21"]) / a["a21"]) / (1 - a["a43"])
    z = Fraction(0)
    alpha = [[Fraction(1)], [1 - a["a21"], a["a21"]], [1 - a["a32"], z, a["a32"]], [1 - a["a43"], z, z, a["a43"]],
             [z, z, a["a51"] / a["a21"], a["a53"] - d * a["a43"], a["a54"] + d]]
    beta = [[a["a10"] / r], [z, a["a21"] / r], [z, z, a["a32"] / r], [z, z, z, a["a43"] / r],
            [z, z, z, (a["a53"] - d * a["a43"]) / r, a["a54"] / r]]
    return alpha, beta


def nodepy_canonical_K():
    """Butcher K of NodePy's canonical form taken literally (alpha_ij = a_ij, beta_ij = a_ij / r, u0 terms)."""
    a = {k: Fraction(v) for k, v in NODEPY.items()}
    nz = {(1, 0): "a10", (2, 1): "a21", (3, 2): "a32", (4, 3): "a43", (5, 1): "a51", (5, 3): "a53", (5, 4): "a54"}
    alpha = [[a[nz[(i, j)]] if (i, j) in nz else Fraction(0) for j in range(i)] for i in range(1, 6)]
    beta = [[x / a["r"] for x in row] for row in alpha]
    for i, row in enumerate(alpha):
        row[0] += 1 - sum(row)
    return ssp.shu_osher_K(alpha, beta)


def nodepy(nplaces: int):
    """nodepy_exact() rounded half-even to `nplaces` places (exact zeros and the leading 1 kept exact)."""
    alpha, beta = nodepy_exact()
    f = lambda x: "0" if x == 0 else ("1" if x == 1 else dec(x, nplaces))   # noqa: E731
    return {"shu_osher": {"alpha": [[f(x) for x in row] for row in alpha],
                          "beta": [[f(x) for x in row] for row in beta]}}


def digit_diff():
    """Per decimal entry of ssp.py: stored, printed (2002, as recorded in ssp.py's comment), NodePy-derived value
    to 22 places, its correct 15-place rounding, and (stored - derived) in half-units of the 15th place."""
    alpha, beta = nodepy_exact()
    st, pr = stored()["shu_osher"], printed()["shu_osher"]
    out = []
    for key, ex in (("alpha", alpha), ("beta", beta)):
        for i, row in enumerate(ex):
            for k, x in enumerate(row):
                s = st[key][i][k]
                if "." not in s:
                    continue
                out.append({"entry": f"{key}[{i + 1}][{k}]", "stored": s, "printed_2002": pr[key][i][k],
                            "nodepy_22": dec(x, 22), "nodepy_15": dec(x, 15),
                            "stored_minus_nodepy_halfulps": float((Fraction(s) - x) / Fraction(5, 10 ** 16)),
                            "printed_minus_nodepy_halfulps": float((Fraction(pr[key][i][k]) - x)
                                                                   / Fraction(5, 10 ** 16))})
    return out


def butcher_exact(method):
    """Exact Butcher (A, b) of a consistent Shu-Osher form (ssp.shu_osher_K checks the row sums)."""
    so = method["shu_osher"]
    K = ssp.shu_osher_K(so["alpha"], so["beta"])
    s = len(so["alpha"])
    return [row[:s] for row in K[:s]], K[s][:s]


def butcher_strings(A, b, nplaces=None):
    f = (lambda x: f"{x.numerator}/{x.denominator}") if nplaces is None else (lambda x: dec(x, nplaces))
    s = len(b)
    return ([[f(A[i][j]) if j < i else "0" for j in range(s)] for i in range(s)], [f(x) for x in b])


def shift_and_residual(method, p):
    """(LP optimum = linearized shift in half-widths, max |g(m)| over conditions with box variables)."""
    prob = R.Problem(method, p)
    srch = R._Search(prob, float("inf"))
    rows = [k for k, (_, g, _) in enumerate(prob.conditions) if R._pvars(g)]
    if not rows:                        # an exact input: no box, no shift
        return None, max(abs(R._peval(g, [])) for _, g, _ in prob.conditions)
    _, t = srch.lp_start(rows)
    res = max(abs(R._peval(prob.conditions[k][1], prob.center)) for k in rows)
    return t, res


def cert_summary(r):
    c = r.get("certificate") or {}
    if r["verdict"] == R.REFUTED:
        enc = [dec(Fraction(x), 20) for x in c.get("enclosure", [])]
        return (f"condition {c.get('condition')} (required {c.get('required')}): enclosure {enc} "
                f"({c.get('interval_form')}, to 20 places), re-checked")
    if r["verdict"] == R.VERIFIED:
        return (f"Krawczyk on free set {c.get('free')} (set {c.get('free_set_tried')} of "
                f"{c.get('free_sets_total')}), re-checked")
    return "-"


def run_box(label, method, p):
    r = R.order(method, p)
    t, res = shift_and_residual(method, p)
    return {"input": label, "checker": "rk_box", "p": p, "verdict": r["verdict"],
            "reason": r.get("reason") or r["text"], "certificate": cert_summary(r),
            "shift": None if t is None else float(t), "max_residual": float(res), "seconds": round(r["seconds"], 1)}


def run_second(label, A, b, p):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
        json.dump({"A": A, "b": b, "c": None, "property": {"order": p}}, fh)
        path = fh.name
    out = subprocess.run([sys.executable, "-I", str(SECOND), path], capture_output=True, text=True, check=True)
    Path(path).unlink()
    o = json.loads(out.stdout)
    c = o.get("certificate") or {}
    if o["verdict"] == "REFUTED":
        encs = [p["enclosure"] for p in c.get("pieces", [])]
        enc = [dec(Fraction(x), 20) for x in encs[0]] if len(encs) == 1 else f"{len(encs)} pieces"
        summ = f"condition {c.get('condition')}: enclosure {enc} (to 20 places)"
    elif o["verdict"] == "VERIFIED":
        summ = o.get("reason", "")
    else:
        summ = "-"
    return {"input": label, "checker": "second", "p": p, "verdict": o["verdict"],
            "reason": o.get("reason", ""), "certificate": summ, "shift": None, "max_residual": None,
            "seconds": None}


def main(argv):
    alpha, beta = nodepy_exact()
    Kn = ssp.shu_osher_K(alpha, beta)
    assert Kn == nodepy_canonical_K(), "the rewritten NodePy form is not the same method"
    rows = []
    so_inputs = [("(a) ssp.py as stored", stored()), ("(b) 2002 digits as printed", printed()),
                 ("(c) NodePy-derived, 25 places", nodepy(25)),
                 ("(d) NodePy-derived, correctly rounded to 15 places", nodepy(15))]
    for p in ORDERS:
        for label, m in so_inputs:
            rows.append(run_box(label, m, p))
    Aa, ba = butcher_exact(stored())
    s = len(alpha)
    An, bn = [row[:s] for row in Kn[:s]], Kn[s][:s]
    bt_inputs = [("(a-exact) stored, its exact Butcher tableau (a point)", *butcher_strings(Aa, ba)),
                 ("(a-15) stored, Butcher rounded to 15 places", *butcher_strings(Aa, ba, 15)),
                 ("(c-25) NodePy, Butcher rounded to 25 places", *butcher_strings(An, bn, 25)),
                 ("(d-15) NodePy, Butcher rounded to 15 places", *butcher_strings(An, bn, 15))]
    for p in ORDERS:
        for label, A, b in bt_inputs:
            rows.append(run_box(label, {"butcher": {"A": A, "b": b}}, p))
            rows.append(run_second(label, A, b, p))
    diff = digit_diff()
    if "--json" in argv:
        print(json.dumps({"rows": rows, "digit_diff": diff, "nodepy_15": nodepy(15)["shu_osher"],
                          "nodepy_25": nodepy(25)["shu_osher"], "C_nodepy_r": NODEPY["r"]}, indent=1))
        return 0
    print("| entry | ssp.py stored | 2002 printed | NodePy-derived (22 places) | correct 15-place rounding | "
          "stored - NodePy (half-ulps) | printed - NodePy (half-ulps) |")
    print("|---|---|---|---|---|---|---|")
    for d in diff:
        print(f"| {d['entry']} | {d['stored']} | {d['printed_2002']} | {d['nodepy_22']} | {d['nodepy_15']} | "
              f"{d['stored_minus_nodepy_halfulps']:+.2f} | {d['printed_minus_nodepy_halfulps']:+.2f} |")
    print()
    print("| input | checker | p | verdict | linearized shift (half-widths) | max abs g at printed values | "
          "certificate / reason |")
    print("|---|---|---|---|---|---|---|")
    for r in rows:
        sh = "-" if r["shift"] is None else f"{r['shift']:.3f}"
        res = "-" if r["max_residual"] is None else f"{r['max_residual']:.2e}"
        why = r["certificate"] if r["verdict"] != "UNKNOWN" else r["reason"]
        print(f"| {r['input']} | {r['checker']} | {r['p']} | {r['verdict']} | {sh} | {res} | {why} |")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
