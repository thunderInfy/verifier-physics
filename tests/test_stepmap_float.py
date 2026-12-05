"""s13.3 amendment of 2026-12-04 (floating-point coefficients) in the Python probe: EXACT / FLOATING per coefficient,
n roundings counted from the trace, bound gamma_n * S, CONSISTENT-WITHIN-BOUND, table_kind COMPUTED-WITHIN-BOUND and
no VERIFIED. The cases the brief names: moose's ssprk33 (1.0/3.0, 0, 2.0/3.0), a decimal-literal table, dyadic
0.5 / 0.375, and an alpha edit of +1/7."""
from fractions import Fraction as F

from physverify.stepmap import forms as M
from physverify.stepmap.recognise import ABI, CWB, RK_FORM, recognise

U = F(1, 2 ** 53)


def shu_osher(a, b, c):
    """moose's SSPRK.solveStep loop, same statement order (u[i+1] accumulates a[i][k] u[k], then b[i] dt f)."""
    s = len(b)

    def step(t, y, h, f):
        u = [0.0] * (s + 1)
        u[0] = y
        for i in range(s):
            for k in range(i + 1):
                u[i + 1] += a[i][k] * u[k]
            u[i + 1] += b[i] * h * f(t + c[i] * h, u[i])
        return u[s]
    return step


SSPRK33 = ([[1.0, 0, 0], [3.0 / 4.0, 1.0 / 4.0, 0], [1.0 / 3.0, 0, 2.0 / 3.0]], [1.0, 1.0 / 4.0, 2.0 / 3.0],
           [0, 1.0, 0.5])


def _out(r):
    return r["y_rule"][-1]


def test_gamma_and_meta_rules():
    assert M.gamma(0) == 0 and M.gamma(1) == U / (1 - U) and M.gamma(None) is None
    assert M.float_meta(F(0.5)) == (0, F(1, 2), True) and M.float_meta(F(0.375)).n == 0
    assert M.float_meta(F(2 ** -20)).n == 0 and M.float_meta(F(2 ** -21 + 1)).n == 1
    assert M.float_meta(F(0.3333333333333333)).n == 1 and M.float_meta(F(0.1)).n == 1
    a, b = M.float_meta(F(1 / 3)), M.float_meta(F(2 / 3))
    v = F(1 / 3) + F(2 / 3)                             # 1 - 2^-54, not a double: one more rounding
    assert v == 1 - F(1, 2 ** 54) and M.meta_add(a, b, v).n == 2
    assert M.meta_add(M.exact_meta(F(1, 3)), M.exact_meta(F(2, 3)), F(1)).n == 0     # exact rationals never round
    assert M.meta_mul(a, b, F(1 / 3) * F(2 / 3)).n == 3 and M.meta_mul(a, M.exact_meta(2), F(2 / 3)).n == 1


def test_moose_ssprk33_is_rk_form_computed_within_bound():
    r = recognise(shu_osher(*SSPRK33))
    assert r["verdict"] == RK_FORM and r["table_kind"] == CWB
    o = _out(r)
    assert o["kind"] == "FLOATING" and o["n"] == 2 and o["status"] == "CONSISTENT-WITHIN-BOUND"
    assert F(o["gap"]) == F(1, 2 ** 54) and F(o["gap"]) <= F(o["bound"]) == M.gamma(2) * F(o["S"])
    assert all(x["kind"] == "EXACT" for x in r["y_rule"][:-1])
    labels = [v for o in r["rk_round2"]["orders"].values() for v in o.values()]
    assert "VERIFIED" not in labels and r["rk_round2"]["orders"][3]["autonomous"] == CWB


def test_decimal_literal_table_is_floating_not_exact():
    a = [[1.0, 0, 0], [0.75, 0.25, 0], [0.3333333333333333, 0, 0.6666666666666666]]
    r = recognise(shu_osher(a, [1.0, 0.25, 0.6666666666666666], [0, 1.0, 0.5]))
    assert _out(r)["kind"] == "FLOATING" and r["verdict"] == RK_FORM and r["table_kind"] == CWB


def test_dyadic_literals_stay_exact():
    r = recognise(shu_osher([[1.0, 0], [0.5, 0.5]], [1.0, 0.5], [0, 1.0]))     # SSPRK(2,2) in 0.5s
    assert r["verdict"] == RK_FORM and r["table_kind"] == "COMPUTED"
    assert all(x["kind"] == "EXACT" for x in r["y_rule"])
    assert r["radius"]["b"] == ["0", "0"]
    assert all(o["autonomous"] == "VERIFIED" for p, o in r["rk_round2"]["orders"].items() if p <= 2)

    def step(t, y, h, f):
        k1 = f(t, y)
        return 0.375 * y + 0.625 * y + h * k1          # 0.375 and 0.625 are dyadic: y-coefficient exactly 1, EXACT
    r = recognise(step)
    assert _out(r)["kind"] == "EXACT" and r["table_kind"] == "COMPUTED"


def test_alpha_edit_stays_affine_but_inconsistent():
    a = [[1.0, 0, 0], [3.0 / 4.0, 1.0 / 4.0, 0], [float(F(1 / 3) + F(1, 7)), 0, 2.0 / 3.0]]
    r = recognise(shu_osher(a, SSPRK33[1], SSPRK33[2]))
    o = _out(r)
    assert r["verdict"] == ABI and o["kind"] == "FLOATING" and o["status"] == "INCONSISTENT"
    assert F(o["gap"]) / F(o["bound"]) > 10 ** 14


def test_exact_rule_unchanged_when_all_exact():
    def step(t, y, h, f):
        k1 = f(t, y)
        return F(1, 3) * y + F(1, 3) * y + F(1, 3) * y + h * k1 + F(1, 10 ** 30) * y     # exact, off by 1e-30
    r = recognise(step, verdicts=False)
    assert r["verdict"] == ABI and _out(r)["kind"] == "EXACT"


def test_entry_radius_dominates_half_ulp():
    import math
    r = recognise(shu_osher(*SSPRK33))
    for x, rad in zip(r["b"], r["radius"]["b"]):
        assert F(rad) >= F(math.ulp(float(F(x)))) / 2


def test_c_radius_from_stage_time():
    def step(t, y, h, f):
        k1 = f(t, y)
        k2 = f(t + (1.0 / 3.0) * h, y + (1.0 / 3.0) * h * k1)
        return y + h * k2
    r = recognise(step, verdicts=False)
    assert r["radius"]["c"][0] == "0" and F(r["radius"]["c"][1]) > 0
