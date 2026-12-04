"""physverify/rk_round2.py: table kinds and stage-time verdicts on synthetic tables only (no harvested record)."""

import math
from fractions import Fraction as F

import pytest

from physverify import rk_box as R
from physverify import rk_round2 as K

ZERO = K.intended(0)


def lower(rows, make):
    """A from its strictly lower rows (row i has i entries), entries built by make."""
    s = len(rows)
    return [[make(rows[i][j]) if j < i else ZERO for j in range(s)] for i in range(s)]


def dec(x: F, d: int) -> str:
    """x rounded to d places after the point, as text."""
    q = round(x * 10 ** d)
    sign = "-" if q < 0 else ""
    q = abs(q)
    return f"{sign}{q // 10 ** d}.{q % 10 ** d:0{d}d}"


RK4_A = [[], [F(1, 2)], [0, F(1, 2)], [0, 0, 1]]
RK4_B = [F(1, 6), F(1, 3), F(1, 3), F(1, 6)]
RK4_C = [0, F(1, 2), F(1, 2), 1]
SSP33_A = [[], [1], [F(1, 4), F(1, 4)]]
SSP33_B = [F(1, 6), F(1, 6), F(2, 3)]

DP_A = [[], [F(1, 5)], [F(3, 40), F(9, 40)], [F(44, 45), F(-56, 15), F(32, 9)],
        [F(19372, 6561), F(-25360, 2187), F(64448, 6561), F(-212, 729)],
        [F(9017, 3168), F(-355, 33), F(46732, 5247), F(49, 176), F(-5103, 18656)],
        [F(35, 384), 0, F(500, 1113), F(125, 192), F(-2187, 6784), F(11, 84)]]
DP_B = [F(35, 384), 0, F(500, 1113), F(125, 192), F(-2187, 6784), F(11, 84), 0]


def labels(v, which="autonomous"):
    return {p: o[which]["label"] for p, o in v["orders"].items()}


# ---------------------------------------------------------------- INTENDED: exact

def test_rk4_intended_consistent_c():
    A = lower(RK4_A, K.intended)
    v = K.verdicts(A, [K.intended(x) for x in RK4_B], [K.intended(x) for x in RK4_C])
    assert v["table_kind"] == K.INTENDED
    assert labels(v) == {1: "VERIFIED", 2: "VERIFIED", 3: "VERIFIED", 4: "VERIFIED", 5: "REFUTED"}
    assert labels(v, "nonautonomous") == labels(v)
    assert all(r["label"] == K.CONSISTENT for r in v["stage_times"])
    assert v["nonautonomous_order"]["order"] == 4
    assert v["orders"][5]["autonomous"]["text"].startswith("REFUTED: this tableau does not have order 5")


def test_ssprk33_zero_stage_times():
    """The shape of a correct SSPRK(3,3) A and b whose code passes t_n to every stage (synthetic)."""
    A = lower(SSP33_A, K.intended)
    v = K.verdicts(A, [K.intended(x) for x in SSP33_B], [ZERO, ZERO, ZERO])
    assert labels(v) == {1: "VERIFIED", 2: "VERIFIED", 3: "VERIFIED", 4: "REFUTED", 5: "REFUTED"}
    assert [r["label"] for r in v["stage_times"]] == [K.CONSISTENT, K.INCONSISTENT, K.INCONSISTENT]
    non = v["orders"][3]["nonautonomous"]
    assert non["label"] == K.NOT_CERTIFIED
    assert non["text"].startswith("order 3 certified for autonomous problems only; non-autonomous order NOT "
                                  "CERTIFIED")
    assert v["orders"][4]["nonautonomous"]["text"].startswith("non-autonomous order NOT CERTIFIED (the autonomous "
                                                              "verdict is REFUTED)")
    ext = v["nonautonomous_order"]
    assert ext["order"] == 1 and ext["first_failing_condition"] == "[w]"


def test_c_not_observed():
    A = lower(SSP33_A, K.intended)
    v = K.verdicts(A, [K.intended(x) for x in SSP33_B], orders=[3])
    assert v["orders"][3]["nonautonomous"]["label"] == K.C_NOT_OBSERVED
    assert v["stage_times"] is None and "nonautonomous_order" not in v


# ---------------------------------------------------------------- WRITTEN-DECIMAL

def test_exact_decimals_verified_not_within():
    """Heun, explicit midpoint and SSPRK(2,2) written in finite decimals: the exact pass VERIFIES them."""
    for rows, b, c in (([[], ["1.0"]], ["0.5", "0.5"], ["0.0", "1.0"]),
                       ([[], ["0.5"]], ["0.0", "1.0"], ["0.0", "0.5"])):
        A = lower(rows, K.written)
        v = K.verdicts(A, [K.written(x) for x in b], [K.written(x) for x in c], orders=[1, 2, 3])
        assert v["table_kind"] == K.WRITTEN
        assert labels(v) == {1: "VERIFIED", 2: "VERIFIED", 3: K.NOT_WITHIN_WRITTEN}
        assert labels(v, "nonautonomous") == labels(v)
        assert v["orders"][2]["autonomous"]["text"].startswith("VERIFIED (WRITTEN-DECIMAL): the table as written")


def test_mixed_exact_decimals_and_fractions_verified():
    """RK4 with A in exact decimals and b as INTENDED fractions: entry-wise exact, VERIFIED at p = 4."""
    A = lower([[], ["0.5"], ["0", "0.5"], ["0", "0", "1.0"]], lambda t: K.written(t) if "." in t else K.intended(t))
    v = K.verdicts(A, [K.intended(x) for x in RK4_B], orders=[4, 5])
    assert v["table_kind"] == K.WRITTEN
    assert labels(v) == {4: "VERIFIED", 5: K.NOT_WITHIN_WRITTEN}


def test_ssprk33_ten_digit_weights_within():
    A = lower([[], ["1.0"], ["0.25", "0.25"]], K.written)
    b = [K.written(t) for t in ("0.1666666667", "0.1666666667", "0.6666666667")]
    v = K.verdicts(A, b, [K.written(t) for t in ("0.0", "1.0", "0.5")], orders=[3, 4])
    a3 = v["orders"][3]["autonomous"]
    assert a3["exact_pass"] == "REFUTED" and a3["label"] == K.WITHIN_WRITTEN
    assert a3["residual_within_bound"] is True
    assert "a method in the box has order 3" in a3["text"]
    assert v["orders"][3]["nonautonomous"]["label"] == K.WITHIN_WRITTEN
    assert v["orders"][4]["autonomous"]["label"] == K.NOT_WITHIN_WRITTEN


def test_rk4_ten_digit_within():
    A = lower(RK4_A, lambda x: K.written(dec(F(x), 10)))
    b = [K.written(dec(x, 10)) for x in RK4_B]
    v = K.verdicts(A, b, orders=[4])
    assert v["orders"][4]["autonomous"]["label"] == K.WITHIN_WRITTEN


def test_dormand_prince_ten_digit_within_at_order_5():
    A = lower(DP_A, lambda x: K.written(dec(F(x), 10)))
    b = [K.written(dec(x, 10)) for x in DP_B]
    v = K.verdicts(A, b, orders=[5])
    a5 = v["orders"][5]["autonomous"]
    assert a5["exact_pass"] == "REFUTED"
    assert a5["label"] == K.WITHIN_WRITTEN, a5["text"]


def test_perturbed_decimal_not_within():
    """RK4 to 10 digits with b[1] off by 1e-6, far outside its half-unit 5e-11: order 1 is already excluded."""
    A = lower(RK4_A, lambda x: K.written(dec(F(x), 10)))
    b = [K.written(t) for t in ("0.1666676667", dec(F(1, 3), 10), dec(F(1, 3), 10), dec(F(1, 6), 10))]
    v = K.verdicts(A, b, orders=[1, 4])
    for p in (1, 4):
        o = v["orders"][p]["autonomous"]
        assert o["label"] == K.NOT_WITHIN_WRITTEN and o["residual_within_bound"] is False
        assert "no method in the box" in o["text"]


def test_written_stage_times_within_bound():
    """Ralston's second-order method: A exact 2/3, c written 0.6666666667: consistent within the bound only."""
    A = lower([[], [F(2, 3)]], K.intended)
    b = [K.intended(F(1, 4)), K.intended(F(3, 4))]
    v = K.verdicts(A, b, [ZERO, K.written("0.6666666667")], orders=[2])
    assert [r["label"] for r in v["stage_times"]] == [K.CONSISTENT, K.CONSISTENT_WITHIN]
    assert v["orders"][2]["autonomous"]["label"] == "VERIFIED"
    assert v["orders"][2]["nonautonomous"]["label"] == K.WITHIN_WRITTEN
    v = K.verdicts(A, b, [ZERO, K.written("0.6667")], orders=[2])
    assert v["stage_times"][1]["label"] == K.CONSISTENT_WITHIN    # |2/3 - 0.6667| = 3.3e-5 <= 5e-5
    v = K.verdicts(A, b, [ZERO, K.written("0.6670")], orders=[2])
    assert v["stage_times"][1]["label"] == K.INCONSISTENT         # |2/3 - 0.6670| = 3.3e-4 > 5e-5
    assert v["orders"][2]["nonautonomous"]["text"].startswith("order 2 certified for autonomous problems only")


# ---------------------------------------------------------------- COMPUTED

def test_computed_rk4_doubles():
    """RK4 as the doubles 1.0/6.0, 1.0/3.0, 0.5, 1.0: the exact pass fails (1/6 is not a double), the residual is
    within the half-ulp bound up to p = 4 and excluded at p = 5."""
    A = lower(RK4_A, lambda x: K.computed(float(x)))
    b = [K.computed(1.0 / 6.0), K.computed(1.0 / 3.0), K.computed(1.0 / 3.0), K.computed(1.0 / 6.0)]
    v = K.verdicts(A, b, [K.computed(float(x)) for x in RK4_C])
    assert v["table_kind"] == K.COMPUTED
    assert labels(v) == {1: K.WITHIN_BOUND, 2: K.WITHIN_BOUND, 3: K.WITHIN_BOUND, 4: K.WITHIN_BOUND,
                         5: K.OUTSIDE_BOUND}
    for p in range(1, 5):
        o = v["orders"][p]["autonomous"]
        assert o["exact_pass"] == "REFUTED" and F(o["max_abs_residual"]) > 0
    assert labels(v, "nonautonomous") == labels(v)
    assert all(r["label"] == K.CONSISTENT for r in v["stage_times"])
    assert "necessary condition only" in v["orders"][4]["autonomous"]["text"]


def test_computed_within_bound_never_called_certified():
    """RK4 as doubles with c_4 = 0.5 instead of 1.0: COMPUTED-WITHIN-BOUND is a necessary condition only, so the
    non-autonomous text must not call the autonomous order certified."""
    A = lower(RK4_A, lambda x: K.computed(float(x)))
    b = [K.computed(1.0 / 6.0), K.computed(1.0 / 3.0), K.computed(1.0 / 3.0), K.computed(1.0 / 6.0)]
    v = K.verdicts(A, b, [K.computed(x) for x in (0.0, 0.5, 0.5, 0.5)], orders=[4])
    assert [r["label"] for r in v["stage_times"]] == [K.CONSISTENT] * 3 + [K.INCONSISTENT]
    assert v["orders"][4]["autonomous"]["label"] == K.WITHIN_BOUND
    non = v["orders"][4]["nonautonomous"]
    assert non["label"] == K.NOT_CERTIFIED
    assert "certified for autonomous" not in non["text"] and "not certified" in non["text"]
    assert non["text"] == ("autonomous order-4 residuals within the rounding bound (necessary condition, not "
                           "certified); non-autonomous order NOT CERTIFIED (stage times inconsistent in rows [4])")
    assert "not certified" in v["orders"][4]["autonomous"]["text"]


def test_ssprk33_doubles_zero_stage_times_theory_vs_measurement():
    """The pyGIMLi shape (benchmark/artifact_harvest/findings/pygimli_rk3_stage_time): SSPRK(3,3) A and b as the
    doubles the code uses, every stage at t_n (c = 0). The measured convergence order of that stepper on
    y' = cos t was 1.00; the extended conditions within the rounding bound give 1 too, while the exact check at the
    doubles gives 0 (sum b = 1 - 2^-54), true about the doubles and useless about the code."""
    A = lower(SSP33_A, lambda x: K.computed(float(x)))
    b = [K.computed(1.0 / 6.0), K.computed(1.0 / 6.0), K.computed(2.0 / 3.0)]
    assert sum((e.value for e in b), F(0)) == 1 - F(1, 2 ** 54)
    v = K.verdicts(A, b, [K.computed(0.0)] * 3)
    assert v["table_kind"] == v["table_kind_with_c"] == K.COMPUTED
    assert [r["label"] for r in v["stage_times"]] == [K.CONSISTENT, K.INCONSISTENT, K.INCONSISTENT]
    assert labels(v) == {1: K.WITHIN_BOUND, 2: K.WITHIN_BOUND, 3: K.WITHIN_BOUND, 4: K.OUTSIDE_BOUND,
                         5: K.OUTSIDE_BOUND}            # p = 3 not VERIFIED: 1/6 is not a double
    assert v["orders"][3]["autonomous"]["exact_pass"] == "REFUTED"
    assert "condition [[[t]]] excluded" in v["orders"][4]["autonomous"]["text"]
    non = v["orders"][3]["nonautonomous"]
    assert non["label"] == K.NOT_CERTIFIED
    assert non["text"] == ("autonomous order-3 residuals within the rounding bound (necessary condition, not "
                           "certified); non-autonomous order NOT CERTIFIED (stage times inconsistent in rows [2, 3])")
    ext = v["nonautonomous_order"]
    assert ext["exact_order"] == ext["order"] == 0 and ext["exact_first_failing_condition"] == "t"
    assert ext["within_bound_order"] == 1 and ext["within_bound_first_failing_condition"] == "[w]"
    assert ext["within_bound_enclosure"]["required"] == "1/2"
    assert "necessary condition only, not certified" in ext["text"]


def test_ssprk33_intended_zero_stage_times_extended_orders():
    A = lower(SSP33_A, K.intended)
    v = K.verdicts(A, [K.intended(x) for x in SSP33_B], [ZERO, ZERO, ZERO])
    assert all(labels(v)[p] == "VERIFIED" for p in (1, 2, 3))
    ext = v["nonautonomous_order"]
    assert ext["exact_order"] == ext["within_bound_order"] == 1
    assert ext["exact_first_failing_condition"] == ext["within_bound_first_failing_condition"] == "[w]"


def test_within_bound_order_written_box():
    """SSPRK(3,3) to 10 digits with c written 0.0, 1.0, 0.5: the exact order of those rationals is 0 (the
    weights sum to 1.0000000001), the written-precision box contains SSPRK(3,3), so within_bound_order is 3 and
    order 4 is excluded ([[[t]]] holds for no table of the box: sum b_i a_ij a_jk is 0 for 3 stages, 1/24 needed)."""
    A = lower([[], ["1.0"], ["0.25", "0.25"]], K.written)
    b = [K.written(t) for t in ("0.1666666667", "0.1666666667", "0.6666666667")]
    ext = K.nonautonomous_order(A, b, [K.written(t) for t in ("0.0", "1.0", "0.5")])
    assert ext["exact_order"] == 0 and ext["within_bound_order"] == 3
    assert ext["within_bound_first_failing_condition"] == "[[[t]]]"
    assert "written-precision box" in ext["text"]


def test_computed_exact_doubles_verified():
    A = lower([[], [1.0]], K.computed)
    v = K.verdicts(A, [K.computed(0.5), K.computed(0.5)], orders=[2, 3])
    assert labels(v) == {2: "VERIFIED", 3: K.OUTSIDE_BOUND}
    assert "the table as computed" in v["orders"][2]["autonomous"]["text"]


def test_computed_perturbed_outside_and_radius():
    """A weight off by 2^-40 is outside the half-ulp box at p = 1, inside a caller's radius of 2^-30."""
    A = lower(RK4_A, lambda x: K.computed(float(x)))
    b1 = 1.0 / 6.0 + 2.0 ** -40
    rest = [K.computed(1.0 / 3.0), K.computed(1.0 / 3.0), K.computed(1.0 / 6.0)]
    v = K.verdicts(A, [K.computed(b1)] + rest, orders=[1])
    o = v["orders"][1]["autonomous"]
    assert o["label"] == K.OUTSIDE_BOUND and o["certificate"]["kind"] == "refuted"   # rk_box.order, re-checked
    assert "re-checked" in o["text"]
    v = K.verdicts(A, [K.computed(b1, radius=F(1, 2 ** 30))] + rest, orders=[1])
    assert v["orders"][1]["autonomous"]["label"] == K.WITHIN_BOUND


# ---------------------------------------------------------------- entries, kinds, extended conditions

def test_entries():
    assert K.written("0.1666666667").radius == F(5, 10 ** 11)
    assert K.written("0.5").value == F(1, 2)
    assert K.intended("1/6").value == F(1, 6) and K.intended("1/6").radius == 0
    e = K.computed(1.0 / 6.0)
    assert e.value == F(1.0 / 6.0) and e.radius == F(math.ulp(1.0 / 6.0)) / 2
    assert abs(e.value - F(1, 6)) <= e.radius
    for bad in (lambda: K.written(0.5), lambda: K.written("1/6"), lambda: K.intended(0.5),
                lambda: K.intended("0.5"), lambda: K.computed("0.5"), lambda: K.computed(float("nan")),
                lambda: K.computed(0.5, radius=-1)):
        with pytest.raises(R.Unsupported):
            bad()


def test_enclosing_text_contains_the_computed_box():
    for x, r in ((1.0 / 6.0, None), (-2.0 / 3.0, None), (0.1, F(1, 10 ** 9)), (1e-30, None)):
        e = K.computed(x, radius=r)
        v, h = R.entry(K._enclosing_text(e))
        assert v - h <= e.value - e.radius and e.value + e.radius <= v + h
        assert h <= 100 * e.radius        # measured on these inputs (1/6: 5e-16 against r = 1.4e-17); no general bound
    assert K._enclosing_text(K.written("0.125")) == "0.125"
    with pytest.raises(R.Unsupported):
        K._enclosing_text(K.computed(0.5, radius=F(1, 10)))


def test_shape_and_kind():
    with pytest.raises(R.Unsupported):
        K.verdicts([[ZERO, K.intended(1)], [ZERO, ZERO]], [K.intended(1), ZERO])
    with pytest.raises(R.Unsupported):
        K.verdicts([[ZERO]], [F(1)])
    mixed = [K.intended(1), K.written("0.5"), K.computed(0.5)]
    assert K._kind(mixed) == K.COMPUTED and K._kind(mixed[:2]) == K.WRITTEN and K._kind(mixed[:1]) == K.INTENDED


def test_bicoloured_tree_counts():
    """Black root, leaves below it black or white, counted by hand per shape (k equal leaves under one node give
    k + 1 colourings): order 2: [t] 2. Order 3: [t,t] 3, [[t]] 2. Order 4: [t,t,t] 4, [t,[t]] 2*2, [[t,t]] 3,
    [[[t]]] 2. Order 5: [t,t,t,t] 5, [t,t,[t]] 3*2, [t,[t,t]] 2*3, [t,[[t]]] 2*2, [[t],[t]] 3, [[t,t,t]] 4,
    [[t,[t]]] 4, [[[t,t]]] 3, [[[[t]]]] 2: 37."""
    got = [sum(1 for t in K._bicoloured(5) if t[1] == n) for n in range(1, 6)]
    assert got == [1, 2, 5, 13, 37]


def test_extended_conditions_with_consistent_c_match_autonomous():
    """With c the row sums the extended conditions coincide with the autonomous ones: DP gives 5."""
    A = lower(DP_A, K.intended)
    c = [K.intended(sum((F(x) for x in r), F(0))) for r in DP_A]
    assert K.nonautonomous_order(A, [K.intended(x) for x in DP_B], c)["order"] == 5
    v = K.nonautonomous_order(lower(RK4_A, K.intended), [K.intended(x) for x in RK4_B],
                              [K.intended(x) for x in (0, F(1, 2), F(1, 2), F(1, 2))])
    assert v["order"] == 1 and v["first_failing_condition"] == "[w]"   # c_4 = 1/2: sum b_i c_i = 5/12 != 1/2
