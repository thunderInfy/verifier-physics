"""Class-quantified SSP claims and the value of the SSP coefficient (physverify/schemes/ssp_class.py),
with the exact LP behind them (exactlp.py). No Lean."""

from fractions import Fraction

import pytest

from physverify import schemes
from physverify.schemes import exactlp, ssp_class as SC

SSPRK33 = ["alpha_10 = 1", "beta_10 = 1", "alpha_20 = 3/4", "alpha_21 = 1/4", "beta_20 = 0", "beta_21 = 1/4",
           "alpha_30 = 1/3", "alpha_31 = 0", "alpha_32 = 2/3", "beta_30 = 0", "beta_31 = 0", "beta_32 = 2/3"]
ALL = ["alpha_nonneg", "beta_nonneg", "alpha_row_sums_1", "ratio_c"]
RK4 = {"butcher": {"A": [["0", "0", "0", "0"], ["1/2", "0", "0", "0"], ["0", "1/2", "0", "0"], ["0", "0", "1", "0"]],
                   "b": ["1/6", "1/3", "1/3", "1/6"]}}


def cls(**cfg):
    return SC.ssp_class({"claims": {"ssp_class": cfg}})


def coef(**cfg):
    return SC.ssp_coefficient({"claims": {"ssp_coefficient": cfg}})


def _replay_counterexample(r, s):
    """Recompute the stages of the counterexample from its own arrays and F, in Fractions."""
    ce = r["witness"]["counterexample"]
    alpha = [[Fraction(x) for x in row] for row in ce["alpha"]]
    beta = [[Fraction(x) for x in row] for row in ce["beta"]]
    c, u0 = Fraction(ce["dt/dt_FE"]), Fraction(ce["u0"])
    if ce["S"].startswith("{1}"):
        u = SC.so_stages(alpha, beta, lambda v: Fraction(0), u0, c)
        assert u0 == 1 and any(x != 1 for x in u[1:])
        return
    table = {Fraction(k): Fraction(v) for k, v in ce["F"].items() if k != "elsewhere"}
    F = lambda y: table.get(y, -y)                                  # noqa: E731
    assert u0 >= 0 and all(x < 0 or x + F(x) >= 0 for x in table)   # forward Euler keeps [0, inf) on t in [0, 1]
    u = SC.so_stages(alpha, beta, F, u0, c)
    assert [str(x) for x in u] == ce["stages"] and min(u[1:]) < 0
    assert len(alpha) == s


def test_ssprk33_coefficients_as_a_class_verify_at_c_1():
    r = cls(stages=3, c="1", conditions=SSPRK33)
    assert r["status"] == "VERIFIED"
    assert len(r["witness"]["farkas"]) == 3 * 2 + 6 * 3


def test_ssprk33_class_refuted_above_its_coefficient():
    r = cls(stages=3, c="2", conditions=SSPRK33)
    assert r["status"] == "REFUTED"
    _replay_counterexample(r, 3)


def test_the_standard_family_verifies_with_its_c():
    for c in ("1/3", "1", "5/2"):
        assert cls(stages=3, c=c, families=ALL)["status"] == "VERIFIED", c


def test_farkas_certificates_replay():
    s, c = 2, Fraction(1)
    conds = [q for f in ALL for q in SC.family(f, s, c)]
    vs = SC.names(s)
    for label, tgt in SC.targets(s, c):
        cert = exactlp.farkas(conds, tgt, vs)
        assert cert is not None and exactlp.replay(conds, tgt, vs, cert["multipliers"]) is not None, label


def test_without_beta_nonneg_refuted_with_exact_counterexample():
    conds = ["beta_10 >= 0", "beta_20 >= 0", "beta_30 >= 0", "beta_31 >= 0", "beta_32 >= 0", "beta_21 = -1/2"]
    r = cls(stages=3, c="1/2", families=["alpha_nonneg", "alpha_row_sums_1", "ratio_c"], conditions=conds)
    assert r["status"] == "REFUTED"
    assert r["witness"]["counterexample"]["beta"][1][1] == "-1/2"
    _replay_counterexample(r, 3)


def test_printed_abs_ratio_condition_refuted():
    """|beta| c <= alpha, alpha >= 0, unit row sums: the conditions as printed with no beta >= 0."""
    r = cls(stages=2, c="2", families=["alpha_nonneg", "alpha_row_sums_1", "abs_ratio_c"])
    assert r["status"] == "REFUTED"
    _replay_counterexample(r, 2)


def test_missing_row_sums_refuted_with_the_point_set():
    r = cls(stages=2, c="1", families=["alpha_nonneg", "beta_nonneg", "ratio_c"])
    assert r["status"] == "REFUTED" and r["witness"]["counterexample"]["S"].startswith("{1}")
    _replay_counterexample(r, 2)


@pytest.mark.parametrize("cfg", [dict(c="1", families=ALL),                       # no stage count
                                 dict(stages="s", c="1", families=ALL),
                                 dict(stages=2, c="1", conditions=["alpha_10*beta_10 >= 0"]),  # nonlinear
                                 dict(stages=2, c="1", conditions=["gamma_10 >= 0"])])         # unknown variable
def test_unstatable_classes_are_unknown(cfg):
    assert cls(**cfg)["status"] == "UNKNOWN"


def test_an_empty_class_is_ill_posed():
    """Conditions with no solution: UNKNOWN ("vacuous") up to the key-path batch, MALFORMED now."""
    r = cls(stages=2, c="1", families=ALL, conditions=["alpha_10 = 2"])
    assert r["status"] == "MALFORMED" and r["detail"].startswith("ill-posed: empty class"), r["detail"]


def test_rk4_coefficient():
    assert coef(method=RK4, relation="=", value="0")["status"] == "VERIFIED"
    assert coef(method="rk4", relation=">=", value="1/2")["status"] == "REFUTED"


def test_coefficient_values_and_comparisons():
    assert coef(method="ssprk33", relation="=", value="1")["status"] == "VERIFIED"
    assert coef(method="ssprk33", relation=">", value="1")["status"] == "REFUTED"
    assert coef(method="ssprk22", relation=">=", other="rk4")["status"] == "VERIFIED"
    assert coef(method="rk4", relation="=", other="ssprk22")["status"] == "REFUTED"
    # SSPRK(5,4): C is irrational-looking and known in an enclosure of width < 2^-64 near 1.508
    assert coef(method="ssprk54", relation=">=", value="3/2")["status"] == "VERIFIED"
    assert coef(method="ssprk54", relation="<=", value="3/2")["status"] == "REFUTED"


def test_decide_on_enclosures():
    pt, iv = (Fraction(1), Fraction(1)), (Fraction(1), Fraction(2))      # 1, and some x in [1, 2)
    assert SC._decide(">=", iv, pt) is True and SC._decide(">", iv, pt) is None
    assert SC._decide("<", pt, (Fraction(2), Fraction(3))) is True
    assert SC._decide("=", iv, pt) is None and SC._decide("=", iv, (Fraction(2), Fraction(2))) is False


def test_mutation_one_stage_class_with_printed_abs_ratio_is_refuted_at_its_only_stage():
    """Exact witness for a hole of the mutation run (benchmark/mutation/survivors_posthoc.json, post hoc).
    One stage, u_1 = alpha u_0 + dt beta F(u_0), with alpha >= 0, alpha = 1 (row sum) and |beta| c <= alpha at
    c = 2: beta = -1/2 is in the class. Derived by hand: S = [0, inf), F(1) = 5 and F(x) = -x elsewhere; forward
    Euler keeps S for t in [0, 1] (1 + 5t >= 0, and (1 - t) x >= 0); with u_0 = 1 and dt = 2 dt_FE,
    u_1 = 1 + 2 (-1/2) 5 = -4 < 0. So the class claim is false: REFUTED, and the stage that leaves S is the last
    (and only) one. The checker's own counterexample is recomputed from its fields, and the stage it names in
    `leaves S` is checked to be negative."""
    assert SC.so_stages([[Fraction(1)]], [[Fraction(-1, 2)]], lambda y: Fraction(5) if y == 1 else -y, Fraction(1),
                        Fraction(2)) == [1, -4]
    r = cls(stages=1, c="2", families=["alpha_nonneg", "alpha_row_sums_1", "abs_ratio_c"])
    assert r["status"] == "REFUTED"
    _replay_counterexample(r, 1)
    for s in (1, 2):
        ce = cls(stages=s, c="2", families=["alpha_nonneg", "alpha_row_sums_1", "abs_ratio_c"])["witness"]["counterexample"]
        name, value = ce["leaves S"].removesuffix(" < 0").split(" = ")
        assert ce["stages"][int(name.removeprefix("u_"))] == value and Fraction(value) < 0, ce["leaves S"]


def test_mutation_exact_value_against_an_enclosure_that_starts_at_it():
    """Exact witness for a hole of the mutation run (post hoc). x = 2/5 exactly, y somewhere in [2/5, 1/2).
    Derived: y >= 2/5 = x for every such y, so x <= y is true and x > y is false; x >= y and x < y depend on
    whether y = 2/5, so they are undecided; x = y likewise. And with y in [1/2, 3/5): x < y surely."""
    x, y = (Fraction(2, 5), Fraction(2, 5)), (Fraction(2, 5), Fraction(1, 2))
    assert SC._decide("<=", x, y) is True and SC._decide(">", x, y) is False
    assert SC._decide(">=", x, y) is None and SC._decide("<", x, y) is None and SC._decide("=", x, y) is None
    far = (Fraction(1, 2), Fraction(3, 5))
    assert SC._decide("<", x, far) is True and SC._decide(">=", x, far) is False and SC._decide("=", x, far) is False


def test_mutation_first_sign_change_ends_where_the_polynomial_is_negative():
    """Exact witness for a hole of the mutation run (post hoc); a function-level test, no tableau was found
    that shows the hole through a verdict. p = (1 - r)(r - 3/2)^2 = 9/4 - 21/4 r + 4 r^2 - r^3. Derived: p > 0
    on [0, 1), p(1) = 0, p < 0 on (1, 3/2), p(3/2) = 0 (a double root, no sign change), p < 0 beyond. So
    sup {r : p >= 0 on [0, r]} is the rational root 1, and the function's contract (its docstring) asks for
    lo = exact = 1 and an upper end hi > 1 with p(hi) < 0 and no other root of p in (1, hi]: hi < 3/2. The value
    of hi itself is not pinned."""
    from physverify.schemes import ssp, univariate
    p = [Fraction(9, 4), Fraction(-21, 4), Fraction(4), Fraction(-1)]
    assert [univariate.ev(p, Fraction(x)) for x in ("0", "1", "5/4", "3/2", "2")] == [Fraction(9, 4), 0, Fraction(-1, 64), 0, Fraction(-1, 4)]
    out = ssp.first_sign_change(p)
    assert (out["kind"], out["lo"], out["exact"]) == ("root", 1, 1)
    assert 1 < out["hi"] < Fraction(3, 2) and univariate.ev(p, out["hi"]) < 0


def test_through_the_scheme_checker():
    rep = schemes.check({"name": "class", "named_claims": ["ssp_class_preserves"],
                         "claims": {"ssp_class": {"stages": 3, "c": "1", "conditions": SSPRK33}}})
    assert [v["verdict"] for v in rep["claims"]] == ["VERIFIED"]
    rep = schemes.check({"name": "rk4", "named_claims": ["ssp_coefficient"],
                         "claims": {"ssp_coefficient": {"method": "rk4", "relation": ">=", "value": "1/2"}}})
    assert [v["verdict"] for v in rep["claims"]] == ["REFUTED"]


def test_lp_basics():
    # min x + y subject to x >= 1, y >= 2, x - y = 0: 4 at (2, 2)
    conds = [(Fraction(-1), {"x": Fraction(1)}, ">="), (Fraction(-2), {"y": Fraction(1)}, ">="),
             (Fraction(0), {"x": Fraction(1), "y": Fraction(-1)}, "=")]
    m = exactlp.minimize_affine(conds, (Fraction(0), {"x": Fraction(1), "y": Fraction(1)}), ["x", "y"])
    assert m["status"] == "optimal" and m["value"] == 4 and m["point"] == {"x": 2, "y": 2}
    m = exactlp.minimize_affine(conds, (Fraction(0), {"x": Fraction(-1)}), ["x", "y"])
    assert m["status"] == "unbounded"
    bad = conds + [(Fraction(1), {"x": Fraction(-1)}, ">=")]                                # x <= 1 and x = y >= 2
    assert exactlp.minimize_affine(bad, (Fraction(0), {}), ["x", "y"])["status"] == "infeasible"


# ---- exact witnesses for holes found in the second batch of the mutation run's survivors
# (benchmark/mutation/survivors_posthoc.json, post hoc)


def test_mutation_one_stage_class_without_the_ratio_condition_is_refuted():
    """One stage, c = 1, conditions beta_10 >= 0 and alpha_10 = 1 only: the class contains alpha_10 = 1,
    beta_10 = 2, i.e. u_1 = u_0 + 2 dt F(u_0). With F(1) = -1 (and F(x) = -x elsewhere) forward Euler keeps
    [0, inf) for steps in [0, 1] (x + t F(x) = (1 - t) x >= 0), and from u_0 = 1 at dt = 1 the method gives
    u_1 = 1 - 2 = -1 < 0. So the class claim is REFUTED. Derived by hand; the reported counterexample is
    replayed with the same arithmetic. (The violated hypothesis is unbounded below on the class, so the witness
    comes from a ray of the LP.)"""
    from fractions import Fraction
    from physverify.schemes import ssp_class as SC
    r = SC.ssp_class({"claims": {"ssp_class": {"stages": 1, "c": "1", "families": ["beta_nonneg", "alpha_row_sums_1"]}}})
    assert r["status"] == "REFUTED"
    ce = r["witness"]["counterexample"]
    a, b, u0, dt = (Fraction(x) for x in (ce["alpha"][0][0], ce["beta"][0][0], ce["u0"], ce["dt/dt_FE"]))
    Fu0 = Fraction(ce["F"][str(u0)]) if str(u0) in ce["F"] else -u0
    assert a == 1 and b > 1 and dt == 1 and u0 >= 0 and u0 + Fu0 >= 0
    assert a * u0 + dt * b * Fu0 == Fraction(ce["stages"][1]) < 0


def test_mutation_class_certificate_replays_against_the_hypothesis_it_is_printed_under():
    """One stage, c = 1, conditions alpha_10 >= 0, beta_10 >= 0, alpha_10 = 1, alpha_10 - beta_10 >= 0. The
    hypothesis 'beta_10 >= 0' is the second condition itself. A certificate y (y_3 free, the others >= 0) needs
    y_2 - y_4 = 1 and y_1 + y_3 + y_4 = 0 and has remainder y_3 = -(y_1 + y_4) <= 0, so the one with the largest
    remainder is y = (0, 1, 0, 0) with remainder 0: multiplier 1 on beta_10 >= 0 and nothing else. Derived by
    hand. Then every printed certificate is replayed against the hypothesis named by its label."""
    from fractions import Fraction
    from physverify.schemes import exactlp, ssp_class as SC
    fams = ["alpha_nonneg", "beta_nonneg", "alpha_row_sums_1", "ratio_c"]
    r = SC.ssp_class({"claims": {"ssp_class": {"stages": 1, "c": "1", "families": fams}}})
    assert r["status"] == "VERIFIED"
    assert r["witness"]["farkas"]["beta_10 >= 0"] == {"remainder": "0", "multipliers": {"1*beta_10 >= 0": "1"}}
    conds = [q for f in fams for q in SC.family(f, 1, Fraction(1))]
    hyp = {"sum_k alpha_1k >= 1": (-1, {"alpha_10": 1}), "sum_k alpha_1k <= 1": (1, {"alpha_10": -1}),
           "alpha_10 >= 0": (0, {"alpha_10": 1}), "beta_10 >= 0": (0, {"beta_10": 1}),
           "1 * beta_10 <= alpha_10": (0, {"alpha_10": 1, "beta_10": -1})}
    assert set(r["witness"]["farkas"]) == set(hyp)
    for label, cert in r["witness"]["farkas"].items():
        y = [Fraction(cert["multipliers"].get(SC._show(q), 0)) for q in conds]
        t0, t = hyp[label]
        for v in ("alpha_10", "beta_10"):
            assert sum(yj * q[1].get(v, 0) for yj, q in zip(y, conds)) == t.get(v, 0), (label, v)
        assert t0 - sum(yj * q[0] for yj, q in zip(y, conds)) == Fraction(cert["remainder"]) >= 0, label


def test_mutation_shu_osher_stages_are_the_stages():
    """One stage with alpha_10 = beta_10 = 1 is forward Euler: u_1 = u_0 + dt F(u_0) = 1 + (1/2)(-1) = 1/2 for
    F(y) = -y, u_0 = 1, dt = 1/2. Two stages with alpha = [[1], [1/2, 1/2]], beta = [[1], [0, 1/2]], F = -y,
    dt = 1: u_1 = 1 - 1 = 0, u_2 = 1/2 + 0 + (1/2)(-0) = 1/2. And the class with only alpha >= 0 contains
    alpha_10 = 0, whose stage from u_0 = 1 with F = 0 is u_1 = 0, not 1. Computed by hand."""
    from fractions import Fraction as Fr
    from physverify.schemes import ssp_class as SC
    assert SC.so_stages([[Fr(1)]], [[Fr(1)]], lambda y: -y, Fr(1), Fr(1, 2)) == [1, Fr(1, 2)]
    assert SC.so_stages([[Fr(1)], [Fr(1, 2), Fr(1, 2)]], [[Fr(1)], [Fr(0), Fr(1, 2)]], lambda y: -y, Fr(1), Fr(1)) == [1, 0, Fr(1, 2)]
    r = SC.ssp_class({"claims": {"ssp_class": {"stages": 1, "c": "1/2", "families": ["alpha_nonneg"]}}})
    ce = r["witness"]["counterexample"]
    assert r["status"] == "REFUTED" and ce["alpha"] == [["0"]] and ce["stages"] == ["1", "0"]
    assert ce["leaves S"].startswith("u_1 = 0 != 1")


def test_mutation_ssp_enclosure_is_narrower_than_eps_when_the_bisection_width_meets_it_exactly():
    """Pins behaviour (found by the mutation run, post hoc): the enclosure of an irrational C is narrower than
    EPS = 2^-64, also when a bisection interval has width exactly EPS. Witness: the two-stage tableau
    A = [[0, 0], [1/4, 0]], b = [3/4, 1]. Derived by hand: the stages of one step with F(y) = (w - y) are
    y_1 = u0 + r/4 (w_0 - u0), so v_1 = 1 - r/4, and u^{n+1} = u0 + r (3/4 (w_0 - u0) + (w_1 - y_1)); the
    coefficient of u0 is v_2(r) = 1 - 3r/4 - r (1 - r/4) = 1 - 7r/4 + r^2/4, whose first root is
    (7 - sqrt(33))/2 = 0.62771867..., irrational, and below the first sign changes of the other entries
    (v_1 = 1 - r/4 at 4, P_20 = 3r/4 - r^2/4 at 3; P_10 = r/4 and P_21 = r have none). The Cauchy bound of v_2 is 1 + max(4, 7) = 8, so the bisection intervals have widths 8/2^n and one
    of them is EPS exactly. Both ends are checked by sign: v_2(lo) > 0 > v_2(hi). The value compared, lo +
    3/2^66 with lo = 5789682889972055863/2^63 (pinned from the code's output, then checked by the signs
    below: v_2 < 0 there, so C < x is true)."""
    from fractions import Fraction
    from physverify.schemes import ssp, ssp_class
    from physverify.schemes import univariate as U
    method = {"butcher": {"A": [["0", "0"], ["1/4", "0"]], "b": ["3/4", "1"]}}
    v2 = [Fraction(1), Fraction(-7, 4), Fraction(1, 4)]
    c = ssp.coefficient(method)
    assert c["C"] is None and c["binding"] == ["v_2"]
    assert U.ev(v2, c["lo"]) > 0 > U.ev(v2, c["hi"]) and 0 < c["hi"] - c["lo"] < ssp.EPS
    x = Fraction(5789682889972055863, 2 ** 63) + Fraction(3, 2 ** 66)
    assert U.ev(v2, x) < 0 < U.ev(v2, Fraction(5789682889972055863, 2 ** 63)) and x < 1    # the first root is below x
    claim = lambda rel: ssp_class.ssp_coefficient({"claims": {"ssp_coefficient": {"method": method, "relation": rel,
                                                                                "value": str(x)}}})["status"]
    assert (claim("<"), claim(">=")) == ("VERIFIED", "REFUTED")


def test_mutation_ssp_class_witness_pushed_to_the_new_step_makes_it_negative_not_zero():
    """Pins behaviour (found by the mutation run, post hoc): when the class witness has a negative inner stage
    and F there is lowered until the new step leaves S = [0, inf) too, the reported new step is < 0, not 0.
    Witness: A = [[0, 0], [2, 0]], b = [1, 1/2] at dt/tau = 1. Derived by hand: with F(y) = w - y at the
    stage points, y_1 = (1 - 2r) u0 + 2r w_0 and u^{n+1} = (1 - 3r/2 + r^2) u0 + (r - r^2) w_0 + (r/2) w_1.
    v_1 = 1 - 2r changes sign at 1/2, the other entries are >= 0 on [0, 1], so C = 1/2, and at r = 1 only
    v_1 = -1 is negative: u0 = 1, w = 0 gives the stage y_1 = -1 < 0 and the new step 1 - 1 + 1/2 = 1/2 >= 0.
    Lowering F(-1) = 1 by M changes the new step to 1/2 - M/2: exactly 0 at M = 1 (still inside S), -9/2 at
    M = 10. So the witness must be the one with F(-1) = 1 - 10 = -9 and stages [1, -1, -9/2]."""
    from fractions import Fraction
    from physverify.schemes import ssp
    method = {"butcher": {"A": [["0", "0"], ["2", "0"]], "b": ["1", "1/2"]}}
    c = ssp.coefficient(method)
    assert (c["C"], c["hi"]) == (Fraction(1, 2), 1)
    w = c["witness"]
    assert w["is the new step"] and w["u0"] == 1 and w["dt/tau"] == 1
    assert w["stages"] == [1, -1, Fraction(-9, 2)] and w["stages"][-1] < 0
    assert w["F at the stage points"] == {"1": "-1", "-1": "-9"}
    # the witness replays from the tableau alone: Y_1 = u0 + 2 F(u0), u^{n+1} = u0 + F(u0) + F(Y_1)/2
    F = {Fraction(k): Fraction(v) for k, v in w["F at the stage points"].items()}
    y1 = 1 + 2 * F[Fraction(1)]
    assert [Fraction(1), y1, 1 + F[Fraction(1)] + F[y1] / 2] == w["stages"]
