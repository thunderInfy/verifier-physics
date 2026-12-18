"""SSP time stepping (physverify/schemes/ssp.py): exact SSP coefficients, their two certificates, and the
claim `ssp_preserves` on the specs in schemes/ssp. No Lean (the class theorem is lean/PhysVerify/SSP.lean)."""

import re
from fractions import Fraction
from pathlib import Path

import pytest

from physverify import schemes
from physverify.schemes import checks, limiters, ssp
from physverify.schemes import univariate as U

ROOT = Path(__file__).resolve().parent.parent
S = ROOT / "schemes/ssp"
NEG = {"butcher": {"A": [["0", "0"], ["-20", "0"]], "b": ["41/40", "-1/40"]}}     # second order, negative b2
SSPRK33_BUTCHER = {"butcher": {"A": [["0", "0", "0"], ["1", "0", "0"], ["1/4", "1/4", "0"]],
                               "b": ["1/6", "1/6", "2/3"]}}


@pytest.mark.parametrize("method, C", [("forward_euler", 1), ("ssprk22", 1), ("ssprk33", 1), (SSPRK33_BUTCHER, 1),
                                       ("rk4", 0), (NEG, 0)])
def test_exact_coefficients(method, C):
    c = ssp.coefficient(method)
    assert c["C"] == c["lo"] == c["r"] == C
    assert c["hi"] > C or C == 0


def test_ssprk54_enclosure():
    """C of the printed SSPRK(5,4) is irrational as far as we can tell: an exact enclosure of width < 2^-64
    around 1.50818004918983, and the printed Shu-Osher form's ratio lies in it."""
    c = ssp.coefficient("ssprk54")
    assert c["C"] is None
    assert Fraction("1.508180049189") < c["lo"] < c["hi"] < Fraction("1.508180049190")
    assert c["hi"] - c["lo"] < ssp.EPS
    assert c["r"] <= c["lo"] and c["lo"] - c["r"] < Fraction(1, 10 ** 9)
    form = c["form"]
    assert form["admissible"] and form["c"] <= c["hi"]
    assert abs(float(form["c"]) - 1.50818004918983) < 1e-13


def test_ssprk54_is_fourth_order_to_rounding():
    """The eight order conditions of a fourth-order method hold to the 15 printed digits."""
    K, _, _ = ssp.method_K("ssprk54")
    s = len(K) - 1
    A = [[float(K[i][j]) for j in range(s)] for i in range(s)]
    b = [float(K[s][j]) for j in range(s)]
    c = [sum(row) for row in A]
    Ac = [sum(A[i][j] * c[j] for j in range(s)) for i in range(s)]
    Ac2 = [sum(A[i][j] * c[j] ** 2 for j in range(s)) for i in range(s)]
    AAc = [sum(A[i][j] * Ac[j] for j in range(s)) for i in range(s)]
    conds = [(sum(b), 1), (sum(bi * ci for bi, ci in zip(b, c)), 1 / 2),
             (sum(bi * ci ** 2 for bi, ci in zip(b, c)), 1 / 3), (sum(bi * x for bi, x in zip(b, Ac)), 1 / 6),
             (sum(bi * ci ** 3 for bi, ci in zip(b, c)), 1 / 4), (sum(bi * ci * x for bi, ci, x in zip(b, c, Ac)), 1 / 8),
             (sum(bi * x for bi, x in zip(b, Ac2)), 1 / 12), (sum(bi * x for bi, x in zip(b, AAc)), 1 / 24)]
    assert all(abs(got - want) < 1e-14 for got, want in conds), conds


def test_stability_polynomials():
    K, _, _ = ssp.method_K("rk4")
    assert ssp.stability_polynomial(K) == [1, 1, Fraction(1, 2), Fraction(1, 6), Fraction(1, 24)]
    K, _, _ = ssp.method_K(NEG)                     # second order: same R(z) as any two-stage second-order method
    assert ssp.stability_polynomial(K) == [1, 1, Fraction(1, 2)]


@pytest.mark.parametrize("method", ["ssprk22", "ssprk33", "ssprk54", SSPRK33_BUTCHER])
def test_certificate_is_an_admissible_form_of_the_same_method(method):
    c = ssp.coefficient(method)
    cert, K = c["certificate"], ssp.method_K(method)[0]
    assert ssp.shu_osher_K(cert["alpha"], cert["beta"]) == K
    ratio = ssp.shu_osher_ratio(cert["alpha"], cert["beta"])
    assert ratio["admissible"] and ratio["c"] >= c["r"] > 0
    with pytest.raises(AssertionError):           # above C there is no such form
        ssp.shu_osher_certificate(K, c["hi"])


def test_every_entry_is_nonneg_up_to_C_and_one_fails_above():
    """The root isolation against direct decisions: every entry of v(r), P(r) is >= 0 on [0, lo]
    (square-free + Sturm), and some entry is < 0 at hi."""
    for m in ("ssprk22", "ssprk33", "ssprk54"):
        c = ssp.coefficient(m)
        K = ssp.method_K(m)[0]
        assert all(U.nonneg_on(p, 0, c["lo"])["nonneg"] for _, p in ssp._entries(K)), m
        v, Pm = ssp.am_at(K, c["hi"])
        assert min(v + [x for row in Pm for x in row]) < 0, m


def _check_witness(K, w):
    """Recompute the class witness from K alone: F is forward-Euler admissible on [0, inf) with tau = 1,
    and one step with dt = w["dt/tau"] from u0 >= 0 has a negative stage."""
    table = {Fraction(x): Fraction(f) for x, f in w["F at the stage points"].items()}
    F = lambda x: table.get(x, -x)
    assert w["u0"] >= 0
    for x, f in table.items():                      # x + t F(x) >= 0 for t in [0, 1] wherever x >= 0
        assert x < 0 or (x + f >= 0 and x >= 0)
    Y = ssp.butcher_stages(K, F, w["u0"], w["dt/tau"])
    assert Y == w["stages"] and min(Y) < 0
    return Y


@pytest.mark.parametrize("method", ["rk4", NEG, "ssprk33", "ssprk54"])
def test_class_witness(method):
    """Above C (at dt = hi tau; for C = 0 at some small dt) an explicit admissible F breaks positivity,
    of the new step itself for these methods."""
    K = ssp.method_K(method)[0]
    w = ssp.coefficient(method)["witness"]
    Y = _check_witness(K, w)
    assert w["is the new step"] and Y[-1] < 0


def test_negative_beta_form():
    """A Shu-Osher form with a negative beta is not admissible for the lemma, and the method has C = 0."""
    so = {"shu_osher": {"alpha": [["1"], ["1", "0"]], "beta": [["-20"], ["41/40", "-1/40"]]}}
    K, _, _ = ssp.method_K(so)
    assert K == ssp.method_K(NEG)[0]
    c = ssp.coefficient(so)
    assert not c["form"]["admissible"] and "beta" in c["form"]["reason"]
    assert c["C"] == 0


def test_malformed_methods():
    with pytest.raises(ssp.Unsupported, match="implicit"):
        ssp.butcher_K([["1/2"]], ["1"])
    with pytest.raises(ssp.Unsupported, match="sums to"):
        ssp.shu_osher_K([["1"], ["1/2", "1/4"]], [["1"], ["0", "1/2"]])


def test_simplest_between():
    assert ssp._simplest_between(Fraction(1, 3), Fraction(1, 2)) == Fraction(2, 5)
    assert ssp._simplest_between(Fraction(0), Fraction(1, 2)) == Fraction(1, 3)
    assert ssp._simplest_between(Fraction(3, 2), Fraction(7, 2)) == 2


def test_first_sign_change():
    f = ssp.first_sign_change([Fraction(1), Fraction(-1)])                       # 1 - r
    assert f["exact"] == f["lo"] == 1 < f["hi"]
    assert ssp.first_sign_change([Fraction(0), Fraction(-1)])["kind"] == "zero"
    assert ssp.first_sign_change([Fraction(1), Fraction(0), Fraction(1)])["kind"] == "never"
    # (1 - r)^2 touches 0 at 1 without changing sign; (2 - r) does at 2
    f = ssp.first_sign_change(U.mul(U.power([Fraction(1), Fraction(-1)], 2), [Fraction(2), Fraction(-1)]))
    assert f["exact"] == 2
    f = ssp.first_sign_change([Fraction(2), Fraction(0), Fraction(-1)])          # sqrt 2
    assert f["exact"] is None and f["lo"] ** 2 < 2 < f["hi"] ** 2


# ---------------------------------------------------------------- the claim on the specs

EXPECTED = {
    "advection-upwind-ssprk33": ("VERIFIED", {"ssp": "VERIFIED", "ssp_linear": "VERIFIED"}),
    # C = 0, so the class theorem says nothing; for a linear scheme the exact decision verifies it anyway
    "advection-upwind-rk4": ("VERIFIED", {"ssp": "NOT_APPLICABLE", "ssp_linear": "VERIFIED"}),
    "broken-advection-upwind-ssprk33-wide-cfl": ("REFUTED", {"ssp": "UNKNOWN", "ssp_linear": "REFUTED",
                                                            "ssp_violation": "REFUTED"}),
    "advection-muscl-minmod-ssprk33": ("VERIFIED", {"ssp": "VERIFIED", "ssp_linear": "NOT_APPLICABLE"}),
    "advection-muscl-minmod-ssprk54": ("VERIFIED", {"ssp": "VERIFIED"}),
    "advection-muscl-minmod-ssprk33-max-principle": ("VERIFIED", {"ssp": "VERIFIED"}),
    # not SSP and nonlinear: no theorem applies and the exact search finds no violating step
    "advection-muscl-minmod-rk4": ("UNKNOWN", {"ssp": "NOT_APPLICABLE", "ssp_violation": "UNKNOWN"}),
    "advection-muscl-minmod-negative-weights": ("UNKNOWN", {"ssp": "NOT_APPLICABLE", "ssp_violation": "UNKNOWN"}),
}


def test_the_spec_set():
    assert {p.stem for p in S.glob("*.json")} == set(EXPECTED)


@pytest.mark.parametrize("stem", sorted(EXPECTED))
def test_spec_verdicts(stem):
    rep = schemes.check(schemes.load(S / f"{stem}.json"))
    verdict = {v["claim"]: v for v in rep["claims"]}["ssp_preserves"]
    status = {r["check"]: r for r in rep["checks"]}
    want, checks_want = EXPECTED[stem]
    assert verdict["verdict"] == want
    assert {k: status[k]["status"] for k in checks_want} == checks_want
    if status["ssp"]["status"] == "NOT_APPLICABLE":
        assert "C = 0" in status["ssp"]["detail"]
    if status["ssp"]["status"] == "VERIFIED":
        assert ssp.LEAN in status["ssp"]["detail"]


def test_refutation_data_are_exact():
    rep = schemes.check(schemes.load(S / "broken-advection-upwind-ssprk33-wide-cfl.json"))
    r = {r["check"]: r for r in rep["checks"]}["ssp_violation"]
    w = r["witness"]
    spec = schemes.load(S / "broken-advection-upwind-ssprk33-wide-cfl.json")
    v = ssp.rk_step(spec, ssp.method_K("ssprk33")[0], [Fraction(x) for x in w["periodic state u^n"]], Fraction(w["lam"]))
    assert [str(x) for x in v] == w["u^{n+1}"] and min(v) < 0


@pytest.mark.parametrize("method", sorted(ssp.METHODS))
def test_rk_stages_helper_ends_in_rk_step_for_every_tableau(method):
    """`ssp.rk_stages` gives every stage Y_0 = u^n, ..., Y_s; `rk_step` is its last one, for each tableau of
    ssp.METHODS (on upwind, exact Fractions). The helper only: no verdict is asserted here."""
    spec = schemes.load(S / "advection-upwind-rk4.json")
    K = ssp.method_K(method)[0]
    u = [Fraction(x) for x in (0, 1, 3, -2, 5, 0, 0, 1, 2)]
    for lam in (Fraction(3, 7), Fraction(1)):
        Y = ssp.rk_stages(spec, K, u, lam)
        assert len(Y) == len(K) and Y[0] == u
        assert Y[-1] == ssp.rk_step(spec, K, u, lam)
        assert all(isinstance(x, Fraction) for y in Y for x in y)


def test_rk_stages_helper_third_stage_of_rk4_on_three_cells():
    """Upwind + classical RK4 at nu = 1 on three periodic cells from (0, 0, 1): the helper's third stage is
    (3/4, -1/4, 1/2) exactly."""
    F = Fraction
    spec = schemes.load(S / "advection-upwind-rk4.json")
    Y = ssp.rk_stages(spec, ssp.method_K("rk4")[0], [F(0), F(0), F(1)], F(1))
    assert Y[3] == [F(3, 4), F(-1, 4), F(1, 2)] and len(Y) == 5


def test_rk_step_matches_the_stability_polynomial():
    """Stage by stage, RK4 on upwind is R(nu D) applied to the data."""
    spec = schemes.load(S / "advection-upwind-rk4.json")
    u = [Fraction(x) for x in (0, 1, 3, -2, 5, 0, 0, 1, 2)]
    nu = Fraction(3, 7)
    v = ssp.rk_step(spec, ssp.method_K("rk4")[0], u, nu)
    acc, p = list(u), list(u)
    for g in (1, Fraction(1, 2), Fraction(1, 6), Fraction(1, 24)):
        p = [-nu * (p[i] - p[i - 1]) for i in range(len(u))]                 # (nu D)^j u, D the upwind difference
        acc = [a + g * x for a, x in zip(acc, p)]
    assert v == acc


def test_rk4_upwind_three_cells_a_stage_is_negative_and_the_new_step_is_not():
    """The claim `ssp_preserves` is about the new step u^{n+1}, not the intermediate stages. Upwind with
    classical RK4 at nu = 1 on three periodic cells, from u = (0, 0, 1): the third stage has a negative
    cell, the new step has none, and the spec (positivity up to nu = 1) is VERIFIED by `ssp_linear`, which
    decides the one-step operator R(nu D). The class theorem behind `ssp` would give every stage, but RK4
    has C = 0, so it does not apply.

    The stages are computed here, from the tableau in ssp.METHODS and the spec's own update, the way
    `ssp.rk_step` does it (G(v) = H(v, lam = 1) - v, stage Y_i = u + lam sum_{k<i} K_ik G(Y_k)); `rk_step`
    returns only the last one, which is compared."""
    from physverify.expr import intern
    F = Fraction
    spec = schemes.load(S / "advection-upwind-rk4.json")
    assert spec["claims"]["ssp"] == {"method": "rk4", "property": "positivity", "cfl": "1"}
    tab = ssp.METHODS["rk4"]["butcher"]
    K = ssp.butcher_K(tab["A"], tab["b"])             # rows: the four stages, then the weights b
    assert K == ssp.method_K("rk4")[0]
    H, flux = intern(checks.update(spec)), checks.numerical_flux(spec)
    flux = None if flux is None else intern(flux)
    u, lam = [F(0), F(0), F(1)], F(1)                 # a = 1, so lam = nu = 1
    Y, Gs = [], []
    for i in range(len(K)):
        y = list(u)
        for k in range(i):
            y = [x + lam * K[i][k] * g for x, g in zip(y, Gs[k])]
        Y.append(y)
        w = limiters._step(H, y, F(1), flux)
        assert w is not None
        Gs.append([x - z for x, z in zip(w, y)])
    assert Y == [u,
                 [F(1, 2), F(0), F(1, 2)],
                 [F(0), F(1, 4), F(3, 4)],
                 [F(3, 4), F(-1, 4), F(1, 2)],
                 [F(3, 8), F(1, 4), F(3, 8)]]
    assert min(Y[3]) < 0 <= min(Y[4])
    assert ssp.rk_step(spec, K, u, lam) == Y[-1]
    rep = schemes.check(spec)
    status = {r["check"]: r["status"] for r in rep["checks"]}
    assert status["ssp_linear"] == "VERIFIED" and status["ssp"] == "NOT_APPLICABLE"
    assert {v["claim"]: v["verdict"] for v in rep["claims"]}["ssp_preserves"] == "VERIFIED"


@pytest.mark.parametrize("stem", ["advection-muscl-minmod-rk4", "advection-muscl-minmod-negative-weights"])
def test_readme_search_count_is_what_ssp_violation_prints(stem):
    """The count of (state, nu) pairs in docs/class-theorems.md is parsed from the check's own detail, so it cannot
    drift:
    every candidate state of limiters._candidates times 10 values of nu <= cfl = 1/2."""
    spec = schemes.load(S / f"{stem}.json")
    assert (spec["claims"]["ssp"]["property"], spec["claims"]["ssp"]["cfl"]) == ("tvd", "1/2")
    r = ssp.ssp_violation(spec)
    m = re.fullmatch(r"no violation among (\d+) \(state, nu\) pairs; a failed search proves nothing", r["detail"])
    assert r["status"] == "UNKNOWN" and m
    tried = int(m.group(1))
    states = [tuple(Fraction(x) for x in data) for data in limiters._candidates()]
    assert tried == len(states) * 10
    readme = " ".join((ROOT / "docs" / "class-theorems.md").read_text().split("## SSP time stepping", 1)[1]
                      .split("\n## ", 1)[0].split())
    assert len(set(states)) == len(states)
    assert (f"`ssp_violation` tried {tried} (state, ν) pairs ({len(states)} periodic rational states from the "
            "candidate list, all distinct, 10 values of ν ≤ 1/2)") in readme
    assert "9,000" not in readme
    # the three-cell example of test_rk4_upwind_three_cells_... as docs/class-theorems.md states it
    assert "the third stage is (3/4, −1/4, 1/2), with a negative cell, and the new step is (3/8, 1/4, 3/8)" in readme


def _probe(update: str, prop: str, cfl: str = "1/2") -> dict:
    """SSPRK(3,3) on a linear advection update (a = 1), the probe of docs/claims-necessity-sweep.md, row 41."""
    spec = {"name": "probe", "pde": {"flux": "a*u"}, "params": {"a": "1"}, "scheme": {"update": update},
            "named_claims": ["ssp_preserves"], "claims": {"ssp": {"method": "ssprk33", "property": prop, "cfl": cfl}}}
    rep = schemes.check(spec)
    return {"checks": {r["check"]: r for r in rep["checks"]}, "verdict": rep["claims"][0]["verdict"]}


GROW, DAMP, FLUX = "u0 - lam*a*(u0 - um1) + lam*u0/10", "u0 - lam*a*(u0 - um1) - lam*u0/10", "u0 - lam*a*(u0 - um1)"


@pytest.mark.parametrize("update, prop, linear, violation, verdict", [
    # sum_k R_k(nu) = R(nu/10) > 1: the constant state 1 grows, so ssp_linear refutes max_principle; it does not
    # decide tvd (constant data have TV 0); ssp_violation refutes both
    (GROW, "max_principle", "REFUTED", "REFUTED", "REFUTED"),
    (GROW, "tvd", "UNKNOWN", "REFUTED", "REFUTED"),
    # sum_k R_k(nu) = R(-nu/10) < 1: a constant state is not kept (-1 goes up), so no maximum principle ...
    (DAMP, "max_principle", "REFUTED", "REFUTED", "REFUTED"),
    # ... but TV(u^{n+1}) <= S TV(u^n) <= TV(u^n): a damped TVD step is TVD
    (DAMP, "tvd", "VERIFIED", "UNKNOWN", "VERIFIED"),
    (DAMP, "positivity", "VERIFIED", "UNKNOWN", "VERIFIED"),
    # flux form, sum_k R_k = 1
    (FLUX, "max_principle", "VERIFIED", "UNKNOWN", "VERIFIED"),
    (FLUX, "tvd", "VERIFIED", "UNKNOWN", "VERIFIED"),
    (FLUX, "positivity", "VERIFIED", "UNKNOWN", "VERIFIED"),
])
def test_ssp_linear_guards_the_coefficient_sum(update, prop, linear, violation, verdict):
    """Non-negative R_k keep max_principle only if sum_k R_k = 1 and tvd only if sum_k R_k <= 1 (positivity
    needs nothing). Before the guard the first three rows were VERIFIED by ssp_linear and REFUTED by
    ssp_violation, an INCONSISTENT claim; the guard made ssp_linear UNKNOWN on them, and since 2026-12-18
    max_principle with a sum other than 1 is REFUTED by constant data."""
    got = _probe(update, prop)
    st = got["checks"]
    assert (st["ssp_linear"]["status"], st["ssp_violation"]["status"], got["verdict"]) == (linear, violation, verdict)
    detail = st["ssp_linear"]["detail"]
    if update == FLUX:
        assert "sum_k R_k = 1" in detail and st["ssp_linear"]["witness"]["sum_k R_k(nu)"] == "1"
    elif linear == "REFUTED":
        assert "the constant periodic state" in detail
    elif linear == "UNKNOWN":
        assert "needs the sum <= 1" in detail
    elif prop == "tvd":
        assert "<= 1 on [0, 1/2]" in detail
    else:
        assert "which positivity does not need" in detail


def test_ssp_linear_tvd_below_one_with_a_negative_coefficient_is_not_a_bug():
    """sum_k R_k <= 1 but not 1 and a negative R_k: the box data need not raise the total variation, so
    ssp_linear says UNKNOWN without calling it a bug; ssp_violation still finds a step that does."""
    st = _probe("u0 - lam*a*(u0 - um1) - lam*u0", "tvd", "2")["checks"]
    assert st["ssp_linear"]["status"] == "UNKNOWN" and "not identically 1" in st["ssp_linear"]["detail"]
    assert "bug" not in st["ssp_linear"]["detail"] and st["ssp_violation"]["status"] == "REFUTED"
    st = _probe(DAMP, "tvd", "2")["checks"]          # here the box data do raise it
    assert st["ssp_linear"]["status"] == st["ssp_violation"]["status"] == "REFUTED"


@pytest.mark.parametrize("update, s, c", [(GROW, "50461/48000", "1"), (DAMP, "45659/48000", "-1")])
def test_ssp_linear_refutes_max_principle_with_constant_data(update, s, c):
    """S(nu) = sum_k R_k(nu) != 1 at nu = cfl = 1/2: the constant periodic state c (1 if S > 1, -1 if S < 1)
    goes to S(nu) c, above c. The witness is exact: every number a Fraction string."""
    sl = _probe(update, "max_principle")["checks"]["ssp_linear"]
    assert sl["status"] == "REFUTED" and "periodic grid" in sl["assumptions"]
    wit = sl["witness"]
    S = Fraction(s)
    assert wit["constant"] == {"S(nu)": wit["sum_k R_k(nu)"], "nu": "1/2", "S at nu": s, "c": c}
    ce = wit["counterexample"]
    n = len(ce["periodic state u^n"])
    assert n >= 1 and ce["periodic state u^n"] == [c] * n and ce["nu"] == "1/2" and ce["lam"] == "1/2"
    assert ce["u^{n+1}"] == [str(S * Fraction(c))] * n and max(Fraction(x) for x in ce["u^{n+1}"]) > Fraction(c)
    for x in [*ce["periodic state u^n"], *ce["u^{n+1}"], ce["nu"], ce["lam"], s]:
        assert re.fullmatch(r"-?\d+(/\d+)?", x), x                 # exact rationals, no decimal point
    assert f"S(nu) = {wit['sum_k R_k(nu)']} is {s} != 1 at nu = 1/2" in sl["detail"]


def test_ssp_linear_max_principle_off_one_fallback():
    """S(cfl) = 1 but S is not identically 1: SSPRK(2,2) on a forward-Euler step with sum_k d_k = -1 has
    S(nu) = R(-nu) = 1 - nu + nu^2/2, S(2) = 1; the check takes the simplest rational of (0, 2) off the roots,
    nu = 1 (S(1) = 1/2), and refutes with c = -1."""
    spec = {"name": "probe", "pde": {"flux": "a*u"}, "params": {"a": "1"},
            "scheme": {"update": "u0 - lam*a*(u0 - um1) - lam*u0"}, "named_claims": ["ssp_preserves"],
            "claims": {"ssp": {"method": "ssprk22", "property": "max_principle", "cfl": "2"}}}
    sl = {r["check"]: r for r in schemes.check(spec)["checks"]}["ssp_linear"]
    assert sl["status"] == "REFUTED", sl["detail"]
    assert sl["witness"]["constant"] == {"S(nu)": "1 + -nu + (1/2)*nu^2", "nu": "1", "S at nu": "1/2", "c": "-1"}
    assert set(sl["witness"]["counterexample"]["u^{n+1}"]) == {"-1/2"}
    # the walk itself: S - 1 = nu (nu - 1)(nu - 2) vanishes at cfl = 2 and at the simplest candidate 1
    S = U.add([Fraction(1)], U.mul(U.mul([Fraction(0), Fraction(1)], [Fraction(-1), Fraction(1)]),
                                   [Fraction(-2), Fraction(1)]))
    assert U.ev(S, Fraction(2)) == U.ev(S, Fraction(1)) == 1
    assert ssp._off_one(S, Fraction(2)) == Fraction(1, 2)
    for cfl in (Fraction(1), Fraction(1, 2), Fraction(2, 3), Fraction(7, 3), Fraction(1, 1000)):
        # S - 1 = nu^2 (nu - cfl): S(cfl) = 1, and the first candidate, the simplest rational of (0, cfl), is no root
        T = U.add([Fraction(1)], U.mul([Fraction(0), Fraction(0), Fraction(1)], [-cfl, Fraction(1)]))
        assert ssp._off_one(T, cfl) == ssp._simplest_between(Fraction(0), cfl)
    assert ssp._off_one([Fraction(1), Fraction(1)], Fraction(3, 7)) == Fraction(3, 7)      # S(cfl) != 1: cfl itself


@pytest.mark.parametrize("update", [GROW, DAMP])
def test_ssp_linear_max_principle_refutation_edges(update):
    """cfl = 0 keeps VERIFIED (dt = 0); tvd on the same schemes is not refuted by constant data."""
    assert _probe(update, "max_principle", "0")["checks"]["ssp_linear"]["status"] == "VERIFIED"
    tvd = _probe(update, "tvd")["checks"]["ssp_linear"]
    assert "constant" not in tvd["witness"]
    assert tvd["status"] == ("UNKNOWN" if update == GROW else "VERIFIED")


def test_constant_refutation_has_no_float():
    """The refute path is exact: no float, no tolerance in the helper or the nu rule."""
    import inspect
    for f in (ssp._constant_refutation, ssp._off_one):
        src = inspect.getsource(f)
        assert "float(" not in src and "1e-" not in src and "math." not in src and "isclose" not in src


def test_forward_euler_form():
    assert ssp.forward_euler_form(schemes.load(ROOT / "schemes/advection-upwind.json")) == ""
    assert "lam" in ssp.forward_euler_form(schemes.load(ROOT / "schemes/limiters/advection-minmod.json"))
    assert ssp.forward_euler_form(schemes.load(ROOT / "schemes/advection-lax-wendroff.json"))
    spec = {"pde": {"flux": "u"}, "scheme": {"update": "u0 - lam*(u0 - um1)"}}
    assert ssp.forward_euler_form(spec) == ""
    spec = {"pde": {"flux": "u"}, "scheme": {"update": "u0 - lam*(u0 - um1) + lam^2*(up1 - 2*u0 + um1)/2"}}
    assert ssp.forward_euler_form(spec)


def test_not_a_forward_euler_step_is_not_applicable():
    spec = schemes.load(ROOT / "schemes/limiters/advection-minmod.json")
    spec = {**spec, "named_claims": ["ssp_preserves"],
            "claims": {**spec["claims"], "ssp": {"method": "ssprk33", "property": "tvd", "cfl": "1/2"}}}
    rep = schemes.check(spec)
    st = {r["check"]: r["status"] for r in rep["checks"]}
    assert st["ssp"] == st["ssp_linear"] == st["ssp_violation"] == checks.NOT_APPLICABLE
    assert rep["claims"][0]["verdict"] == "UNKNOWN"
