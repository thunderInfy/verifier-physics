"""v5 S2c (prereg 20261212T141956Z): a proved bound |r| <= B on the log-mean series paths (VERIFIED-WITH-BOUND).
The Trixi 1D Ranocha key's IR as read (the coefficient term from the Float64 constants present, exact), a
synthetic shorter series with a known remainder (K = 2) cut from that IR, a mutated series the prover cannot bound
(-> the bound is UNKNOWN and S2b's verdict stands), no VERIFIED for any series path, the crossover enclosure, the
committed records and their report; the live Julia 1.13.4 BigFloat sanity run is registered in tests/SKIPS.md."""
from __future__ import annotations

import copy
import json
import struct
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
V5 = ROOT / "benchmark" / "ec_s4" / "v5"
_PATH_BEFORE = list(sys.path)
_MODS_BEFORE = set(sys.modules)
sys.path.insert(0, str(V5))

import export_ir as E  # noqa: E402
import export_lines as EL  # noqa: E402
import prove as P  # noqa: E402
import s2b as S2B  # noqa: E402
import s2c as S2C  # noqa: E402
import s2c_report as R  # noqa: E402
import series_bound as SB  # noqa: E402
import translate as T  # noqa: E402
import verdict as V  # noqa: E402

# Leave no trace for other test modules (as tests/test_ec_s4_v5_s2b.py).
sys.path[:] = _PATH_BEFORE
for _m in set(sys.modules) - _MODS_BEFORE:
    _f = getattr(sys.modules[_m], "__file__", None) or ""
    if "/benchmark/ec_s4/" in _f:
        del sys.modules[_m]

KEY = "compressible_euler_1d:L422:flux_ranocha"
F23, F25, F27 = Fraction(2 / 3), Fraction(2 / 5), Fraction(2 / 7)


def _hex(v: float) -> str:
    return "0x" + struct.pack(">d", v).hex()


def _export():
    p = next(q for q in S2B.S2.exports("trixi") if T.load_export(q)["job"]["id"] == KEY)
    return p, T.load_export(p)


def _diff(scale=1.0):
    rows = json.loads(S2B.TRIXI_JSON.read_text())["rows"]
    pts = copy.deepcopy(next(r for r in rows if r["key"] == KEY)["differential_points"])
    for x in pts:
        x["residual"] *= scale
    return {"outcome": "ran", "error": None, "points": pts, "bound": V.DIFF_BOUND, "point_set": "T"}


@pytest.fixture(scope="module")
def real():
    p, exp = _export()
    res = P.prove_key(exp, keep_ctx=True)
    return p, exp, res, SB.key_bounds(res)


def _true_residual(res, rec, pt):
    """|r| on the path at pt with the claim's logs taken as true logs (mpmath, 300 digits): what B must bound."""
    import mpmath as mp
    with mp.workdps(300):
        return _true_residual_at(mp, res, rec, pt)


def _true_residual_at(mp, res, rec, pt):
    rf =res["_ctx"].sc[rec["bound"]["residual_node"]].rf

    def val(a):
        if a.startswith("lam("):
            x = pt[a[4:-1]]
            return mp.log(mp.mpf(x.numerator) / x.denominator)
        return mp.mpf(pt[a].numerator) / pt[a].denominator

    def ev(p):
        s = mp.mpf(0)
        for mono, c in p.items():
            t = mp.mpf(Fraction(c).numerator) / Fraction(c).denominator
            for a, e in mono:
                t *= val(a) ** int(e)
            s += t
        return s
    r = ev(rf.num)
    for k, e in rf.den.items():
        r /= ev(dict(k)) ** e
    return abs(r)


def _pt(rho_r, p_r=Fraction(1)):
    return {"G": Fraction(1.4) - 1, "rho_L": Fraction(1), "rho_R": Fraction(rho_r), "p_L": Fraction(1),
            "p_R": Fraction(p_r), "w1_L": Fraction(1, 10), "w1_R": Fraction(3, 20)}


# ------------------------------------------------------------------------------------------------ the IR as read
def test_series_paths_bounded_with_the_float64_coefficient_term(real):
    _, _, res, kb = real
    assert kb["all_bounded"] and len(kb["paths"]) == 3
    assert all(r["check"] == "tadmor" and r["status"] == "proved" for r in kb["paths"])
    js = sorted(tuple(t["j"] for t in r["bound"]["terms"]) for r in kb["paths"])
    assert js == [(0,), (0, 1), (1,)]                       # rho series, second series, both
    for r in kb["paths"]:
        for t in r["bound"]["terms"]:
            lm = r["bound"]["means"][t["j"]]
            assert lm["q"] == [2, F23, F25, F27]          # the IR's Float64 constants, exactly, never 2/3, 2/5, 2/7
            assert lm["V"] == Fraction(1e-4) and t["K"] == 4 and SB.s_k(4) == Fraction(2, 9)
            assert t["coef_diff"] == [0, Fraction(2, 3) - F23, F25 - Fraction(2, 5), Fraction(2, 7) - F27]
            assert t["coef_diff"][1] == Fraction(1, 3 * 2 ** 53) and all(c > 0 for c in t["coef_diff"][1:])
    text = "\n".join(SB.path_text(res["_ctx"], kb["paths"][0]))
    assert "B_trunc" in text and "B_coef" in text and "1/27021597764222976*U0^1" in text
    assert "0x15555555555555/2^53" in text                  # fl(2/3) printed as its bits


def test_bound_holds_and_is_tight_against_the_true_residual(real):
    _, _, res, kb = real
    ctx = res["_ctx"]
    for rho_r, p_r in ((Fraction(1001, 1000), 1), (Fraction(100001, 100000), Fraction(3, 2)), (Fraction(101, 100), 1)):
        pt = _pt(rho_r, p_r)
        rec = S2C.find_path(ctx, kb, 1, pt)
        e = SB.evaluate(ctx, rec, pt)
        r = _true_residual(res, rec, pt)
        assert 0 < r <= e["B_hi"] < 2 * r, (rho_r, p_r)


def test_crossover_enclosure():
    coef = [Fraction(0), Fraction(2, 3) - F23, F25 - Fraction(2, 5), Fraction(2, 7) - F27]
    lo, hi = SB.crossover(4, coef, Fraction(1e-4))

    def T_(u):
        return Fraction(2, 9) * u ** 4 / (1 - u)

    def C_(u):
        return sum(c * u ** k for k, c in enumerate(coef))
    assert T_(lo) < C_(lo) and T_(hi) >= C_(hi) and hi - lo <= SB.CROSS_REL_WIDTH * lo
    assert 5.50e-6 < float(lo) < 5.51e-6
    assert SB.crossover(4, [0, 0, 0, 0], Fraction(1e-4)) is None     # rational coefficients: no crossover


# ------------------------------------------------------------------------------------------------ synthetic IR
def _mutate(exp, stmt: int, args: list):
    e = copy.deepcopy(exp)
    e["ir"]["root"]["code"][stmt - 1]["args"] = args
    return e


def test_synthetic_shorter_series_known_remainder():
    """ROOT stmt 99 evaluated 2 + u (fl(2/3) + u (...)); cut to Q(u) = 2 + fl(2/3) u: K = 2, the remainder is
    (2/3 - fl(2/3)) u + sum_{k>=2} 2 u^k/(2k+1), bounded by C = (2/3 - fl(2/3)) u and T = (2/5) u^2/(1 - u)."""
    _, exp = _export()
    code = exp["ir"]["root"]["code"]
    assert code[98]["f"] == ["intrinsic", "muladd_float"] and code[98]["args"][2] == ["f64", _hex(2.0)]
    e = _mutate(exp, 99, [["ssa", 93], ["f64", _hex(2 / 3)], ["f64", _hex(2.0)]])
    res = P.prove_key(e, keep_ctx=True)
    kb = SB.key_bounds(res)
    assert kb["all_bounded"]
    rec = next(r for r in kb["paths"] if [t["j"] for t in r["bound"]["terms"]] == [0])
    (t,) = rec["bound"]["terms"]
    assert rec["bound"]["means"][0]["q"] == [2, F23] and t["K"] == 2 and SB.s_k(2) == Fraction(2, 5)
    assert t["coef_diff"] == [0, Fraction(1, 3 * 2 ** 53)]
    pt = _pt(Fraction(1001, 1000), Fraction(3, 2))
    assert S2C.find_path(res["_ctx"], kb, 1, pt) is rec
    ev = SB.evaluate(res["_ctx"], rec, pt)
    r = _true_residual(res, rec, pt)
    assert r <= ev["B_hi"] < 2 * r
    assert ev["B_trunc"][1] > 1e6 * ev["B_coef"][1]        # at U ~ 2.5e-7 the u^2 truncation dominates here


def test_wrong_constant_term_is_a_large_coefficient_term_not_hidden():
    """The series constant 2 changed to 2.5 (rho mean): the code still computes (x+y)/Q(U), the log mean with
    f Q(U) in place of ln(y/x), so the Tadmor bound is proved, honestly: C carries |2 - 2.5| = 1/2 at k = 0 (B does
    not go to 0 with U). Consistency (ln_mean(x, x) = 2x/2.5 != x, no branch) is not a series path: no VWB."""
    _, exp = _export()
    e = _mutate(exp, 99, [["ssa", 93], ["ssa", 98], ["f64", _hex(2.5)]])
    res = P.prove_key(e, keep_ctx=True)
    kb = SB.key_bounds(res)
    tad = [r for r in kb["paths"] if r["check"] == "tadmor"]
    assert tad and all(r["status"] == "proved" for r in tad)
    for r in tad:
        for t in r["bound"]["terms"]:
            assert t["coef_diff"][0] == (Fraction(1, 2) if t["j"] == 0 else 0)
    assert [r["reason"].split("]")[0] + "]" for r in kb["paths"] if r["check"] == "consistency"] == \
        ["[not a series path]"]
    assert not kb["all_bounded"]


def test_prover_cannot_bound_gives_unknown_and_s2b_verdict_stands(real):
    """The rho mean's series value changed from (x+y)/Q(U) (ROOT stmt 100, div_float(%96, %99)) to x/Q(U): it is
    not the log mean with any f Q(U) in place of ln(y/x), (m5) fails, the bound is UNKNOWN and S2b's verdict is
    kept."""
    _, exp = _export()
    e = _mutate(exp, 100, [["ssa", 3], ["ssa", 99]])
    res = P.prove_key(e, keep_ctx=True)
    kb = SB.key_bounds(res)
    assert not kb["all_bounded"]
    bad = [r for r in kb["paths"] if r["status"] != "proved"]
    tad = [r for r in bad if r["check"] == "tadmor"]
    assert tad and all(r["reason"].startswith("[residual not zero at e = 0]") for r in tad)
    s2b = V.verdict(res, _diff())
    out = V.verdict_s2c(res, s2b, kb, _diff())
    assert out["verdict"] == s2b["verdict"] != "VERIFIED-WITH-BOUND"
    assert out["s2b_verdict"] == s2b["verdict"]
    assert any(p["status"] == "UNKNOWN" for p in out["series_bounds"]["paths"])


def test_never_verified_on_a_series_path(real):
    p, exp, res, kb = real
    s2b = V.verdict(res, _diff(), lines=EL.load_lines(p))
    assert s2b["verdict"] == "VERIFIED-UNDER"
    out = V.verdict_s2c(res, s2b, kb, _diff())
    assert out["verdict"] == "VERIFIED-WITH-BOUND" and out["reason"] is None and out["s2b_verdict"] == "VERIFIED-UNDER"
    assert "hypothesis" not in out                          # the key is covered on every path, no H
    worse = V.verdict_s2c(res, s2b, kb, _diff(scale=1e12))   # Float64 far off: UNKNOWN, never VERIFIED
    assert worse["verdict"] == "UNKNOWN" and worse["reason"] == "[float diverges from the proved real scheme]"
    assert V.verdict_s2c(res, s2b, kb, None)["verdict"] == "UNKNOWN"
    assert "is not VERIFIED" in SB.VWB_SENTENCE and "not a floating-point error bound" in SB.VWB_SENTENCE


def test_non_log_mean_branch_is_not_a_series_path():
    """S2b's synthetic Burgers flux branching on (u_L - u_R)^2 < 1e-4 has no log mean: no bound, S2b's verdict."""
    sys.path.insert(0, str(ROOT / "tests"))
    try:
        import test_ec_s4_v5_s2b as TB
    finally:
        sys.path.remove(str(ROOT / "tests"))
    res = P.prove_key(TB.two_branch(), keep_ctx=True)
    kb = SB.key_bounds(res)
    assert not kb["all_bounded"] and all(r["reason"].startswith("[not a series path]") for r in kb["paths"])
    s2b = V.verdict(res, TB.diff_burgers(TB.FAR_PAIRS))
    assert V.verdict_s2c(res, s2b, kb, TB.diff_burgers(TB.FAR_PAIRS))["verdict"] == s2b["verdict"] == "VERIFIED-UNDER"


# ------------------------------------------------------------------------------------------------ the records
def _trixi():
    return json.loads(S2C.TRIXI_JSON.read_text())


def _dev():
    return json.loads(S2C.DEV_JSON.read_text())


def test_report_renders():
    assert S2C.REPORT_MD.read_text() == R.render(_trixi(), _dev())


def test_trixi_record():
    t = _trixi()
    rows = t["rows"]
    assert len(rows) == 13 and t["ln_check"]["constants_are_the_float64_values"]
    for r in rows:
        v = r["verdict"]
        assert v["verdict"] != "VERIFIED" or not r["paths"]
        if r["key"].startswith("inviscid_burgers"):
            assert r["s2b_verdict"] == v["verdict"] == "VERIFIED"
            continue
        assert (r["s2b_verdict"], v["verdict"]) == ("VERIFIED-UNDER", "VERIFIED-WITH-BOUND"), r["key"]
        assert r["paths"] and all(p["status"] == "proved" and p["terms"] for p in r["paths"])
        for p in r["paths"]:
            for tm in p["terms"]:
                assert tm["K"] == 4 and tm["coef_diff"][1] == str(Fraction(1, 3 * 2 ** 53))
                assert "ln_mean" in tm["site"] and 5.50e-6 < tm["crossover"]["lo_float"] < 5.51e-6
        checks = [s for s in r["sanity"] if "B" in s]
        assert checks and all(s["bigfloat_below_B"] for s in checks), r["key"]


def test_trixi_1d_record_regenerates_without_julia(real):
    p, exp, res, kb = real
    row = next(r for r in _trixi()["rows"] if r["key"] == KEY)
    s2b = V.verdict(res, _diff(), lines=EL.load_lines(p))
    out = V.verdict_s2c(res, s2b, kb, _diff())
    assert out["verdict"] == row["verdict"]["verdict"]
    assert [S2C.path_json(res["_ctx"], r, res, EL.load_lines(p))["text"] for r in kb["paths"]] == \
        [x["text"] for x in row["paths"]]


def test_dev_record_no_not_ec_toy_bounded_everywhere():
    rows = _dev()["rows"]
    assert rows
    assert not [r["id"] for r in rows if r["julia_label_110"] == "not EC" and r["outcome"] ==
                "bound on every failing path"]


# ------------------------------------------------------------------------------------------------ live Julia
needs_julia113 = pytest.mark.skipif(E.RVS.available() is not None,
                                    reason="no Julia 1.13.4 / h3 Trixi.jl environment (see real_vs_slice.available)")


@needs_julia113
def test_julia113_live_bigfloat_sanity_reproduces(real):
    p, exp, res, kb = real
    with tempfile.TemporaryDirectory() as td:
        got = S2C.run_sanity_julia([exp], Path(td))
    assert S2C.ln_check(got["got"])["constants_are_the_float64_values"]
    row = S2C.one_key(exp, _diff(), EL.load_lines(p), got)
    want = next(r for r in _trixi()["rows"] if r["key"] == KEY)["sanity"]
    assert json.loads(json.dumps(row["sanity"], default=str)) == want
