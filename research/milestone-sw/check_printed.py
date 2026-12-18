"""Replay PRINTED.md against the pinned Riemann functions, without taking a grid step."""

import json
import sys
from fractions import Fraction as F
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from physverify.solvers import pyclaw_step as bridge

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests"))
from sw_corpus import SW, root, sqrt_exact

SHA = "e49b57ac99af993b6aec3ae734d8d675fdfe1437fa631e38daf2bce4b89c741c"
# First line and consecutive lines, ignoring indentation only.
QUOTES = {
    6: """The available solvers are:
 * Roe - Use Roe averages to calculate the solution to the Riemann problem
 * HLL - Use a HLL solver
 * Exact - Use a newton iteration to calculate the exact solution to the
        Riemann problem""",
    37: "Roe shallow water solver in 1d::",
    39: """ubar = (sqrt(u_l) + sqrt(u_r)) / (sqrt(h_l) + sqrt(h_r))
        cbar = sqrt( 0.5 * g * (h_l + h_r))""",
    42: """W_1 = |      1      |  s_1 = ubar - cbar
              | ubar - cbar |

        W_2 = |      1      |  s_1 = ubar + cbar
              | ubar + cbar |""",
    48: """a1 = 0.5 * ( - delta_hu + (ubar + cbar) * delta_h ) / cbar
        a2 = 0.5 * (   delta_hu - (ubar - cbar) * delta_h ) / cbar""",
    51: """*problem_data* should contain:
     - *g* - (float) Gravitational constant
     - *efix* - (bool) Boolean as to whether a entropy fix should be used, if
       not present, false is assumed""",
    101: "HLL shallow water solver ::",
    104: """W_1 = Q_hat - Q_l    s_1 = min(u_l-c_l,u_l+c_l,lambda_roe_1,lambda_roe_2)
        W_2 = Q_r - Q_hat    s_2 = max(u_r-c_r,u_r+c_r,lambda_roe_1,lambda_roe_2)

        Q_hat = ( f(q_r) - f(q_l) - s_2 * q_r + s_1 * q_l ) / (s_1 - s_2)""",
    109: """*problem_data* should contain:
     - *g* - (float) Gravitational constant""",
    240: """Exact shallow water Riemann solver

    .. warning::
        This solver has not been implemented.""",
}


def check_source():
    pins = json.loads((bridge.VENDOR / "PINS.json").read_text())
    pin = pins["files"][SW]
    assert pins["release"] == "clawpack 5.15.0" and pin["sha256"] == SHA
    lines = bridge.vendored_source(SW).splitlines()  # checks actual bytes against PINS
    for start, block in QUOTES.items():
        for n, quote in enumerate(block.splitlines(), start):
            assert lines[n - 1].lstrip() == quote.lstrip(), (SW, n, quote)
    print(pins["release"], SW, SHA, "docstring lines located")
    return pin["module"]


def solve(fn, left, right, g):
    def column(q):
        return np.array([[bridge.Exact(x)] for x in q], dtype=object)

    wave, s, *_ = fn(column(left), column(right), None, None, {"grav": bridge.Exact(g), "efix": False})
    assert all(type(x) is bridge.Exact for x in (*wave.flat, *s.flat))
    return wave[:, :, 0], tuple(s[:, 0])


def check_math(mod, label, left, right, g):
    left, right = np.array(left, dtype=object), np.array(right, dtype=object)
    hl, hr = left[0], right[0]
    ul, ur = F(left[1], hl), F(right[1], hr)
    dh, dm = right - left
    denom = root(hl) + root(hr)
    u = (root(hl) * ul + root(hr) * ur) / denom
    c = root(F(g * (hl + hr), 2))
    wave, (lo, hi) = solve(mod.shallow_roe_1D, left, right, g)
    recovered = (lo + hi) / 2
    assert recovered == u and (hi - lo) / 2 == c
    assert (lo, hi) == (u - c, u + c) and lo < hi

    def strengths(avg):
        return ((-dm + (avg + c) * dh) / (2 * c), (dm - (avg - c) * dh) / (2 * c))

    a = strengths(u)
    assert tuple(wave[0]) == a and all(a)
    assert tuple(wave[1]) == (a[0] * (u - c), a[1] * (u + c))
    assert all(x != 1 for x in a)  # the printed directions aren't the returned waves

    def bounds(x, y):
        cl, cr = root(g * hl), root(g * hr)
        return min(ul - cl, ul + cl, x, y), max(ur - cr, ur + cr, x, y)

    def flux(h, m):
        return np.array([m, F(m * m, h) + F(g * h * h, 2)], dtype=object)

    waves, speeds = solve(mod.shallow_hll_1D, left, right, g)
    s1, s2 = bounds(lo, hi)  # lambda_roe from the other call
    assert speeds == (s1, s2) and s1 < s2
    middle = (flux(*right) - flux(*left) - s2 * right + s1 * left) / (s1 - s2)

    def matches_middle(q):
        return np.array_equal(left + waves[:, 0], q) and np.array_equal(right - waves[:, 1], q)

    assert matches_middle(middle)
    assert not matches_middle(middle + [0, 1])  # corrupt only momentum

    if label == "A":
        assert min(ul, ur) > 0
        printed = (root(ul) + root(ur)) / denom
        assert printed == F(1, 2) and recovered == 2
        # Negative control: run the literal average through both families.
        wrong = (printed - c, printed + c)
        assert wrong == (F(-9, 2), F(11, 2)) and (lo, hi) == (-3, 7)
        for j, b in enumerate(strengths(printed)):
            assert b != wave[0, j] and b * wrong[j] != wave[1, j]
        assert bounds(*wrong) != speeds
        print("A R literal", printed, "speeds", *wrong, "a", *strengths(printed),
              "HLL if propagated", *bounds(*wrong))
    else:
        assert max(ul, ur) < 0
        with np.testing.assert_raises(ValueError):
            root(ul)
        print("B R literal undefined over reals for", ul, ur)
    print(label, "R recovered", recovered, "c", c, "speeds", lo, hi, "a", *a, "wave momenta", *wave[1])
    print(label, "H speeds", *speeds, "Q_hat", *middle, "W1", *waves[:, 0], "W2", *waves[:, 1])


def check_api(mod):
    args = (np.array([[1.], [9.]]), np.array([[49.], [49.]]), None, None)
    roe = mod.shallow_roe_1D
    for fn, flags in [(roe, {"efix": False}), (mod.shallow_hll_1D, {})]:
        with np.testing.assert_raises(KeyError) as err:
            fn(*args, dict(flags, g=1.))
        assert err.exception.args == ("grav",)
        result = fn(*args, dict(flags, grav=1.))
        both = fn(*args, dict(flags, grav=1., g=4.))
        assert all(np.array_equal(x, y) for x, y in zip(result, both, strict=True))
        assert not np.array_equal(result[1], fn(*args, dict(flags, grav=4.))[1])
        print(fn.__name__, "g alone: KeyError('grav'), grav controls speeds, conflicting g ignored")
    with np.testing.assert_raises(KeyError) as err:
        roe(*args, {"grav": 1.})
    assert err.exception.args == ("efix",)
    with np.testing.assert_raises_regex(NotImplementedError, "Entropy fix has not been implemented"):
        roe(*args, {"grav": 1., "efix": True})
    with np.testing.assert_raises_regex(NotImplementedError, "exact swe solver has not been implemented"):
        mod.shallow_exact_1D(*args, {"grav": 1.})
    print("R efix absent: KeyError('efix'), False: returns, True: NotImplementedError")
    print("Exact: NotImplementedError")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Replay requires assertions")
    name = check_source()
    adapter = SimpleNamespace(empty=bridge._ordered(np.empty), zeros=bridge._ordered(np.zeros),
                              min=np.min, max=np.max, sqrt=sqrt_exact)
    solver = bridge._exec(SW, {"numpy": adapter}, name)
    check_math(solver, "A", (1, 9), (49, 49), 1)
    check_math(solver, "B", (49, -49), (1, -9), 4)
    check_api(bridge._exec(SW, {"numpy": np}, name))
