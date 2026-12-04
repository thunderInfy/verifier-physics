"""physverify/stepmap/forms.py: LinearForm algebra, the Opaque value, raise classes and raise sites, ExactNum,
ProbeArray (benchmark/ARTIFACT_PREREG.md s13.3)."""
from fractions import Fraction as F

import numpy as np
import pytest

from physverify.stepmap import forms as M
from physverify.stepmap.probe import probe_once


def _run():
    return M.Run()


def _y(run):
    return M.LinearForm({"y": F(1)}, run)


def _k(run, j):
    return M.LinearForm({("k", j): F(1)}, run)


def _line_of(marker):
    lines = open(__file__).read().splitlines()
    return next(i for i, line in enumerate(lines, 1) if marker in line and "_line_of" not in line)


def test_linear_ops_are_exact():
    r = _run()
    y, k = _y(r), _k(r, 1)
    f = (3 * y + k - y / 2) * F(2, 3) - (-k) / 4
    assert f.coef == {"y": F(5, 3), ("k", 1): F(2, 3) + F(1, 4)}
    assert not f.inexact and not r.used_float
    assert (y + 0).coef == y.coef and (0.0 + y).coef == y.coef      # exact zero is the identity
    assert (y - y).coef == {}


def test_float_scalars_exact_rational_and_inexact_flag():
    r = _run()
    y = _y(r)
    g = 0.75 * y            # repr(0.75) is exactly the double: exact
    assert g.coef["y"] == F(3, 4) and not g.inexact and r.used_float
    h = (1.0 / 6.0) * y     # the double nearest 1/6: its exact rational, marked inexact
    assert h.coef["y"] == F(1.0 / 6.0) and h.coef["y"] != F(1, 6) and h.inexact == {"y"}


def test_nonlinear_ops_give_opaque_with_origin():
    r = _run()
    y, k = _y(r), _k(r, 1)
    for v, op in ((y * k, "multiply"), (y / k, "divide"), (y ** 2, "power"), (abs(y), "abs"), (1 / y, "divide")):
        assert isinstance(v, M.Opaque) and v.origin["class"] == M.NONLINEAR, op
    o = y * y + k          # the first nonlinear op names the value
    assert isinstance(o, M.Opaque) and o.origin["op"] == "multiply"
    assert isinstance(y + 1, M.Opaque) and (y + 1).origin["class"] == M.OTHER    # a nonzero constant offset


def test_ydiff_marks_differences_of_states():
    r = _run()
    y, k = _y(r), _k(r, 1)
    assert abs((y + k) - y).ydiff is True
    assert abs(y + k).ydiff is False


def test_branch_on_form_raises_with_site_in_caller():
    r = _run()
    y = _y(r)
    with pytest.raises(M.ProbeRaise) as e:
        if y > 0:  # SITE-A
            pass
    assert e.value.cls == M.BRANCH
    assert e.value.site == f"{__file__}:{_line_of('# SITE-A')}"
    for fn in (bool, lambda v: v == 1, lambda v: v <= 0):
        with pytest.raises(M.ProbeRaise) as e:
            fn(y)
        assert e.value.cls == M.BRANCH


def test_conversion_to_number_is_other():
    r = _run()
    with pytest.raises(M.ProbeRaise) as e:
        float(_y(r))
    assert e.value.cls == M.OTHER and "converted to a number" in e.value.detail


def test_probe_raise_is_not_an_exception():
    assert not issubclass(M.ProbeRaise, Exception) and issubclass(M.ProbeRaise, BaseException)


def test_swallowed_raise_still_counts():
    def step(t, y, h, f):
        try:
            if y > 0:
                pass
        except BaseException:        # noqa: BLE001 (a repository that swallows everything)
            pass
        return y + h * f(t, y)
    res = probe_once(step, F(1, 2), F(1, 8))
    assert res["raise"] is not None and res["raise"].cls == M.BRANCH


def test_state_leak_between_runs():
    a, b = _run(), _run()
    with pytest.raises(M.ProbeRaise) as e:
        _y(a) + _y(b)
    assert e.value.cls == M.OTHER and "state leak" in e.value.detail


def test_exactnum_keeps_float_products_exact():
    r = _run()
    t, h = M.ExactNum(F(1, 2), r), M.ExactNum(F(1, 8), r)
    c = 2006345519317.0 / 3224310063776.0     # a non-dyadic double
    tau = t + c * h
    assert isinstance(tau, M.ExactNum) and F(tau) == F(1, 2) + F(c) / 8 and tau.inexact
    assert (t + h / 2).inexact is False and F(t + h / 2) == F(9, 16)
    assert float(t) == 0.5 and t + h > t        # comparisons and float() behave as for a Fraction


def test_probearray_linear_and_nonlinear_ufuncs():
    r = _run()
    a = np.empty(2, dtype=object)
    a[0] = M.LinearForm({("y", 0): F(1)}, r)
    a[1] = M.LinearForm({("y", 1): F(1)}, r)
    y = M.ProbeArray(a)
    z = 2 * y + np.array([0.0, 0.0]) - y / 4
    assert isinstance(z, M.ProbeArray) and z[0].coef == {("y", 0): F(7, 4)}
    m = np.maximum(y, 0.0)
    assert isinstance(m[0], M.Opaque) and m[0].origin["op"] == "numpy maximum"
    n = np.linalg.norm(y)
    assert isinstance(n, M.Opaque) and n.origin["class"] == M.NONLINEAR
    with pytest.raises(M.ProbeRaise) as e:
        np.allclose(y, 0)
    assert e.value.cls == M.BRANCH
    s = np.sum(y)
    assert s.coef == {("y", 0): F(1), ("y", 1): F(1)}
    y2 = y.copy()
    y2 += y
    assert y2[1].coef == {("y", 1): F(2)} and y[1].coef == {("y", 1): F(1)}


def test_numpy_float64_times_form():
    r = _run()
    v = np.float64(0.5) * _y(r)
    assert isinstance(v, M.LinearForm) and v.coef == {"y": F(1, 2)}


def test_linear_solve_with_numeric_matrix_is_exact_and_form_matrix_is_implicit():
    r = _run()
    a = np.empty(2, dtype=object)
    a[0] = M.LinearForm({("k", 1, 0): F(1)}, r)
    a[1] = M.LinearForm({("k", 1, 1): F(1)}, r)
    x = np.linalg.solve(np.array([[2.0, 0.0], [0.0, 4.0]]), M.ProbeArray(a))
    assert x[0].coef == {("k", 1, 0): F(1, 2)} and x[1].coef == {("k", 1, 1): F(1, 4)}
    Mx = np.empty((2, 2), dtype=object)
    Mx[...] = [[a[0], 0], [0, 1]]
    o = np.linalg.solve(M.ProbeArray(Mx), M.ProbeArray(a))
    assert isinstance(o[0], M.Opaque) and o[0].origin["class"] == M.IMPLICIT
