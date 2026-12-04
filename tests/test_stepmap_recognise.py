"""physverify/stepmap/recognise.py on hand-built step maps (s13.3): RK4, SSPRK(3,3) in Butcher and Shu-Osher form, a
2N low-storage (Williamson) step, the increment contract, path instability, h dependence, the c fit, components."""
from fractions import Fraction as F

import numpy as np

from physverify.stepmap.recognise import ABI, H_DEPENDENT, REJECTED, RK_FORM, read_table, recognise

SSPRK3 = ([["0", "0", "0"], ["1", "0", "0"], ["1/4", "1/4", "0"]], ["1/6", "1/6", "2/3"], ["0", "1", "1/2"])


def rk4(t, y, h, f):
    k1 = f(t, y)
    k2 = f(t + h / 2, y + h / 2 * k1)
    k3 = f(t + h / 2, y + h / 2 * k2)
    k4 = f(t + h, y + h * k3)
    return y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)


def ssprk3_butcher(t, y, h, f):
    k1 = f(t, y)
    k2 = f(t + h, y + h * k1)
    k3 = f(t + h / 2, y + h / 4 * (k1 + k2))
    return y + h * (k1 / 6 + k2 / 6 + 2 * k3 / 3)


def ssprk3_shu_osher(t, y, h, f):
    u1 = y + h * f(t, y)
    u2 = 3 * y / 4 + (u1 + h * f(t + h, u1)) / 4
    return y / 3 + 2 * (u2 + h * f(t + h / 2, u2)) / 3


WA = [F(0), F(-5, 9), F(-153, 128)]
WB = [F(1, 3), F(15, 16), F(8, 15)]
WC = [F(0), F(1, 3), F(3, 4)]


def williamson_2n(t, y, h, f):
    q = 0
    u = y
    for i in range(3):
        q = WA[i] * q + h * f(t + WC[i] * h, u)
        u = u + WB[i] * q
    return u


def test_rk4():
    r = recognise(rk4)
    assert r["verdict"] == RK_FORM
    assert r["A"] == [["0"] * 4, ["1/2", "0", "0", "0"], ["0", "1/2", "0", "0"], ["0", "0", "1", "0"]]
    assert r["b"] == ["1/6", "1/3", "1/3", "1/6"] and r["c"] == ["0", "1/2", "1/2", "1"]
    assert all(o["autonomous"] == "VERIFIED" and o["nonautonomous"] == "VERIFIED"
               for o in r["rk_round2"]["orders"].values())


def test_ssprk3_butcher_and_shu_osher_read_the_same_table():
    for step in (ssprk3_butcher, ssprk3_shu_osher):
        r = recognise(step, verdicts=False)
        assert r["verdict"] == RK_FORM, step.__name__
        assert (r["A"], r["b"], r["c"]) == SSPRK3, step.__name__


def test_williamson_2n_low_storage():
    # independent 2N -> Butcher by the recurrence on coefficient vectors (q, u over h*k_j)
    s = 3
    q, u, rows = [F(0)] * s, [F(0)] * s, []
    for i in range(s):
        rows.append(list(u))
        q = [WA[i] * x for x in q]
        q[i] += 1
        u = [u[j] + WB[i] * q[j] for j in range(s)]
    r = recognise(williamson_2n)
    A, b, c, gamma, gout = read_table(r)
    assert r["verdict"] == RK_FORM
    assert A == rows and b == u and c == WC and gamma == [1, 1, 1] and gout == 1
    assert [sum(row) for row in A] == WC                     # consistent stage times
    assert r["rk_round2"]["orders"][3]["autonomous"] == "VERIFIED"
    assert r["rk_round2"]["orders"][4]["autonomous"] != "VERIFIED"
    # the same tableau written in Butcher form reads identically
    def butcher(t, y, h, f):
        ks = []
        for i in range(s):
            arg = y
            for j in range(i):
                arg = arg + h * rows[i][j] * ks[j]
            ks.append(f(t + WC[i] * h, arg))
        out = y
        for j in range(s):
            out = out + h * u[j] * ks[j]
        return out
    assert recognise(butcher, verdicts=False)["A"] == r["A"]


def test_increment_contract():
    def inc(t, y, h, f):
        return ssprk3_butcher(t, y, h, f) - y
    r = recognise(inc, contract="increment", verdicts=False)
    assert r["verdict"] == RK_FORM and (r["A"], r["b"], r["c"]) == SSPRK3
    r = recognise(inc, contract="state", verdicts=False)
    assert r["verdict"] == ABI and r["gamma_out"] == "0"
    r = recognise(ssprk3_butcher, contract="increment", verdicts=False)
    assert r["verdict"] == ABI and r["gamma_out"] == "1"


def test_stage_y_coefficient_not_one_is_candidate():
    def bad(t, y, h, f):
        k1 = f(t, y)
        k2 = f(t + h, 2 * y + h * k1)
        return y + h / 2 * (k1 + k2)
    r = recognise(bad, verdicts=False)
    assert r["verdict"] == ABI and r["gamma"] == ["1", "2"]


def test_path_instability():
    state = {"n": 0}

    def step(t, y, h, f):
        state["n"] += 1
        k1 = f(t, y)
        if state["n"] == 2:     # a branch on a counter, not on the state
            f(t, y)
        return y + h * k1
    r = recognise(step, verdicts=False)
    assert r["verdict"] == REJECTED and r["class"] == "data-dependent branch" and r["site"] is None


def test_h_dependent():
    def step(t, y, h, f):
        k1 = f(t, y)
        return y + h * h * k1
    r = recognise(step, verdicts=False)
    assert r["verdict"] == REJECTED and r["class"] == H_DEPENDENT


def test_c_fit_needs_alpha_one():
    def step(t, y, h, f):
        k1 = f(h / 2, y)            # the time argument ignores t
        return y + h * k1
    r = recognise(step)
    assert r["verdict"] == RK_FORM and r["c"] is None and "alpha" in r["c_note"] and r["c_read"] == ["1/2"]
    assert r["rk_round2"]["orders"][1]["nonautonomous"] == "c not observed"


def test_not_componentwise():
    def step(t, y, h, f):
        return y + h * f(t, y)[::-1]
    r = recognise(step, shape=(2,), verdicts=False)
    assert r["verdict"] == REJECTED and r["detail"] == "not componentwise"


def test_array_state_rk4():
    r = recognise(rk4, shape=(3,), verdicts=False)
    assert r["verdict"] == RK_FORM and r["b"] == ["1/6", "1/3", "1/3", "1/6"]


def test_map_that_cannot_run_on_forms_is_unknown():
    def step(t, y, h, f):
        return y + h * f(t, y).nonexistent
    assert recognise(step, verdicts=False)["verdict"] == "UNKNOWN"


def test_float_coefficients_are_computed_with_radius():
    def step(t, y, h, f):
        k1 = f(t, y)
        k2 = f(t + h / 2, y + h / 2 * k1)
        return y + (1.0 / 3.0) * h * k1 + (2.0 / 3.0) * h * k2      # b as doubles: not exactly order 1
    r = recognise(step)
    assert r["inexact"]["b"] == [True, True]
    assert r["rk_round2"]["orders"][1]["autonomous"] == "COMPUTED-WITHIN-BOUND"
    assert np.isclose(float(F(r["b"][0])), 1 / 3)
