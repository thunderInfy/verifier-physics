"""PyClaw's classic 1D step at ORDER 2 (Lax-Wendroff-LeVeque wave propagation with a wave limiter) run on exact
rationals through the bridge of physverify/solvers/pyclaw_step.py: the vendored `self.order == 2` branch of
ClawSolver1D.step_hyperbolic (pyclaw/classic/solver.py) and pyclaw/limiters/tvd.py `limit` with minmod (1), MC (4)
and no limiting (0), on four Riemann problems, with and without the entropy fix, at dt/dx = 1/2 and 9/10.

Checked: (a) every cell is still `Exact` after every step; (b) each exact value rounded to float64 is within a few
ulps of the same vendored code run in float64 with real numpy; (c) the exact run equals, cell for cell, `lw_steps`
below, our own Fraction transcription of the order-2 update written from the method (not from the vendored code's
array layout). Order 1 is untouched: tests/test_pyclaw_step.py still regenerates cases.json byte for byte."""
from __future__ import annotations

import struct
from fractions import Fraction
from pathlib import Path

import numpy
import pytest

from physverify.solvers import pyclaw_step as P
from physverify.solvers.clawpack import read_setup
from physverify.solvers.pyclaw_step import Exact

PROBLEMS = ((1, 0), (0, 1), (-1, 1), (1, -1))      # shock, rarefaction, transonic rarefaction, stationary shock
LIMITERS = {1: "minmod", 4: "MC", 0: "none"}
LAMS = (Fraction(1, 2), Fraction(9, 10))
N, STEPS = 16, 6
ABS_ULPS, VALUE_ULPS = 2, 8          # bounds; measured 1 and 4 (test_exact_rounds_to_the_float_run)


def _solve(uL, uR, n, lam, steps, limiter, efix, exact):
    """pyclaw_step.run at order 2 (the vendored ClawSolver1D, Python kernel, fixed dt = lam/n, BC.extrap,
    burgers_1D_py, uL left of x = 1/2): the cells after every step."""
    dt = Exact(lam) * Exact(1, n) if exact else float(Fraction(lam) / n)
    return P.run(uL, uR, n, dt, steps * dt, efix, exact, order=2, limiters=limiter)["steps"]


PHI = {1: lambda th: max(Fraction(0), min(Fraction(1), th)),
       4: lambda th: max(Fraction(0), min((1 + th) / 2, Fraction(2), 2 * th)),
       0: lambda th: Fraction(1)}


def lw_steps(u0, lam, steps, efix, phi):
    """Order-2 wave propagation for Burgers in Fractions, `steps` steps at dt/dx = lam, two ghost cells copying the
    end cells. At the interface between q_j and q_{j+1}: wave W = q_{j+1} - q_j, speed s = (q_j + q_{j+1})/2,
    Godunov fluctuations A-dq = min(s, 0) W, A+dq = max(s, 0) W (with the entropy fix, q_j < 0 < q_{j+1}:
    A-dq = -q_j^2/2, A+dq = q_{j+1}^2/2); limited wave phi(theta) W with theta = W_upwind / W (W_upwind the wave one
    interface to the left when s > 0, else to the right; theta = 0 when W = 0; the two outermost interfaces, ghost to
    ghost, are not limited); correction flux F = |s| (1 - |s| lam) phi W / 2. The cell between interfaces j-1 and j
    gets q - lam (A+dq_{j-1} + A-dq_j) - lam (F_j - F_{j-1})."""
    u, out = [Fraction(v) for v in u0], []
    for _ in range(steps):
        q = [u[0]] * 2 + u + [u[-1]] * 2
        W = [b - a for a, b in zip(q, q[1:])]
        s = [(a + b) / 2 for a, b in zip(q, q[1:])]
        am = [-a * a / 2 if efix and a < 0 < b else min(sj, 0) * w for a, b, sj, w in zip(q, q[1:], s, W)]
        ap = [b * b / 2 if efix and a < 0 < b else max(sj, 0) * w for a, b, sj, w in zip(q, q[1:], s, W)]
        Wl = list(W)
        for j in range(1, len(W) - 1):
            if W[j] != 0:
                up = W[j - 1] if s[j] > 0 else W[j + 1]
                Wl[j] = phi(up / W[j]) * W[j]
        F = [abs(sj) * (1 - abs(sj) * lam) * w / 2 for sj, w in zip(s, Wl)]
        u = [q[k] - lam * (ap[k - 1] + am[k]) - lam * (F[k] - F[k - 1]) for k in range(2, len(u) + 2)]
        out.append(u)
    return out


def _ordinal(x: float) -> int:
    b = struct.unpack("<Q", struct.pack("<d", x))[0]
    return b if b < 1 << 63 else -(b - (1 << 63))


CASES = [(uL, uR, lam, lim, efix) for uL, uR in PROBLEMS for lam in LAMS for lim in LIMITERS for efix in (True, False)]


def _id(c):
    return f"uL={c[0]},uR={c[1]},lam={c[2]},{LIMITERS[c[3]]},efix={c[4]}"


@pytest.fixture(scope="module")
def runs():
    return {c: (_solve(c[0], c[1], N, c[2], STEPS, c[3], c[4], True),
                _solve(c[0], c[1], N, c[2], STEPS, c[3], c[4], False)) for c in CASES}


def test_the_bridge_numpy_is_the_installed_one():
    """The masked division of tvd.limit (numpy.ma) was checked on object arrays of Exact with this numpy."""
    assert numpy.__version__.split(".")[0] == "2"


def test_masked_division_on_exact_values():
    """tvd.limit's r: numpy.ma's in-place division masks the zero denominators (it puts 1 there before dividing,
    so no ZeroDivisionError) and filled() writes fill_value 0 (the int) there; the other quotients stay Exact."""
    r = numpy.ma.array(numpy.array([Exact(3), Exact(0), Exact(-1, 3), Exact(0)], dtype=object))
    r /= numpy.ma.array(numpy.array([Exact(2), Exact(0), Exact(0), Exact(5)], dtype=object))
    r.fill_value = 0
    got = r.filled()
    assert list(got) == [Fraction(3, 2), 0, 0, 0]
    assert [type(v) for v in got] == [Exact, int, int, Exact]
    f = numpy.ma.array(numpy.array([3.0, 0.0, -1 / 3, 0.0]))
    f /= numpy.ma.array(numpy.array([2.0, 0.0, 0.0, 5.0]))
    f.fill_value = 0
    assert list(f.filled()) == [1.5, 0.0, 0.0, 0.0]


def test_masks_times_exact_stay_exact():
    """wave_zero_mask and its complement are float arrays of 0.0 and 1.0; Exact times either stays Exact."""
    m = numpy.array([0.0, 1.0])
    for prod in (m * numpy.array([Exact(1, 3)] * 2, dtype=object), Exact(1, 3) * m, (1.0 - m) * Exact(-2, 7)):
        assert all(type(v) is Exact for v in prod)
    assert list(m * Exact(1, 3)) == [0, Fraction(1, 3)]


@pytest.mark.parametrize("case", CASES, ids=_id)
def test_every_cell_stays_exact(runs, case):
    exact, _ = runs[case]
    assert len(exact) == STEPS
    assert all(type(v) is Exact for row in exact for v in row)


@pytest.mark.parametrize("case", CASES, ids=_id)
def test_exact_rounds_to_the_float_run(runs, case):
    """The float64 run's error against the exact value rounded, measured two ways (numpy 2.5.5, all 48 cases, every
    step). On the data's scale (|u| <= 1): within ABS_ULPS ulps of 1.0 (measured: at most 1 ulp of 1.0, 2^-52).
    Per value, for cells with |u| >= 1/4: within VALUE_ULPS ulps of the value itself (measured: at most 4). Smaller
    cells come from cancellation of O(1) terms and are off by many of their own ulps (measured: 10 ulps at
    |u| >= 2^-10; on cells of size 2e-55 and 3e-133 in the shock's MC runs the float value is off by the whole
    value), so a per-value bound there would not measure the float run's error."""
    exact, floats = runs[case]
    for ra, rb in zip(exact, floats):
        for a, b in zip(ra, rb):
            a = float(Fraction(a))
            assert abs(a - b) <= ABS_ULPS * numpy.spacing(1.0)
            if abs(a) >= 0.25:
                assert abs(_ordinal(a) - _ordinal(b)) <= VALUE_ULPS


@pytest.mark.parametrize("case", CASES, ids=_id)
def test_exact_run_equals_the_fraction_transcription(runs, case):
    uL, uR, lam, lim, efix = case
    exact, _ = runs[case]
    u0 = [uL if i < N // 2 else uR for i in range(N)]
    want = lw_steps(u0, lam, STEPS, efix, PHI[lim])
    for k, (a, b) in enumerate(zip(exact, want), 1):
        assert a == b, f"step {k}: first differing cell {next(i for i, (x, y) in enumerate(zip(a, b)) if x != y)}"


def test_the_order2_branch_ran():
    """Order 2 is not order 1: on the shock with minmod the vendored order-2 result differs from the order-1 path
    of the same code and from lw_steps with phi = 0 (the Godunov step), and lw_steps at phi = 0 is the order-1 run."""
    o2 = _solve(1, 0, N, LAMS[0], STEPS, 1, True, True)
    o1 = P.run(1, 0, N, Exact(LAMS[0]) * Exact(1, N), STEPS * Exact(LAMS[0]) * Exact(1, N))["steps"]
    u0 = [1 if i < N // 2 else 0 for i in range(N)]
    assert o1 == lw_steps(u0, LAMS[0], STEPS, True, lambda th: Fraction(0))
    assert o2 != o1


def test_transcription_catches_a_changed_limiter(runs):
    """lw_steps is sharp enough to tell minmod from MC on the rarefaction-shock cases."""
    uL, uR, lam = 1, 0, LAMS[0]
    exact, _ = runs[(uL, uR, lam, 1, True)]
    u0 = [uL if i < N // 2 else uR for i in range(N)]
    assert lw_steps(u0, lam, STEPS, True, PHI[4]) != exact


def test_limiter_none_is_refused_by_the_python_kernel():
    """limiters=None is not 'no limiting' in PyClaw's Python kernel: np.array([None]) > 0 raises in
    step_hyperbolic, in float64 as in the exact run. No limiting is limiter 0."""
    for exact in (False, True):
        with pytest.raises(TypeError):
            _solve(1, 0, 8, LAMS[0], 1, None, True, exact)


# ---------------------------------------------------------------- the plumbing: order and limiters through run,
# step_log_params and logged_run

FIXED = Path(__file__).resolve().parent / "fixtures/clawpack/setup_fixed_step.py"     # order 1, limiters 0, fixed dt


def _config(**fields):
    """read_setup of FIXED with fields replaced (a value: set at line 17; None: unset)."""
    c = read_setup(FIXED)
    for k, v in fields.items():
        if v is None:
            c.pop(k)
        else:
            c[k] = {"status": "set", "value": v, "line": 17}
    return c


def test_run_refuses_orders_the_python_kernel_does_not_have():
    """The Python kernel runs anything but order 2 as order 1, so run refuses every order but 1 and 2."""
    for order in (0, 3, True, 2.0):
        with pytest.raises(ValueError):
            P.run(1, 0, 8, Exact(1, 16), Exact(1, 16), order=order)


def test_run_defaults_are_order_1_and_limiters_are_inert_there():
    dt = Exact(1, 16)
    base = P.run(1, 0, 8, dt, 3 * dt)["steps"]
    assert P.run(1, 0, 8, dt, 3 * dt, order=1, limiters=4)["steps"] == base
    assert P.run(1, 0, 8, dt, 3 * dt, order=2, limiters=0)["steps"] != base


def test_step_log_params_order_defaults_to_1():
    """Unchanged by default: a setup at order 2 is refused unless the caller asks for order 2, and a setup at
    order 1 is refused when the caller asks for order 2."""
    p, why = P.step_log_params(_config())
    assert why == [] and p["order"] == 1 and p["limiters"] == 1
    p, why = P.step_log_params(_config(order=2))
    assert p is None and why == ["order: 2 (set at line 17); the logged run needs 1"]
    p, why = P.step_log_params(_config(), order=2)
    assert p is None and why == ["order: 1 (set at line 17); the logged run needs 2"]


@pytest.mark.parametrize("lim, want", [(0, 0), (4, 4), ([2], 2), ({"name": "clawpack.pyclaw.limiters.tvd.MC"}, 4),
                                       (None, 1)])
def test_step_log_params_reads_the_limiter_at_order_2(lim, want):
    """A number, a one-item list, tvd.<name>, or unset (PyClaw's minmod)."""
    p, why = P.step_log_params(_config(order=2, limiters=lim), order=2)
    assert why == [] and p["order"] == 2 and p["limiters"] == want


@pytest.mark.parametrize("lim", [[1, 2], 7, True, {"name": "mylimiter"}])
def test_step_log_params_refuses_other_limiters_at_order_2(lim):
    p, why = P.step_log_params(_config(order=2, limiters=lim), order=2)
    assert p is None and len(why) == 1 and why[0].startswith("limiters: ")
    p, why = P.step_log_params(_config(limiters=lim))          # order 1: not read
    assert why == [] and p["limiters"] == 1


@pytest.mark.parametrize("lim, want", [(0, 0), (1, 1), (4, 4), ([4], 4), (None, 1),
                                       ({"name": "clawpack.pyclaw.limiters.tvd.minmod"}, 1),
                                       ([1, 2], None), (7, None), (True, None), ({"name": "mylimiter"}, None)])
def test_limiter_number_is_the_shared_reader(lim, want):
    """_limiter_number (shared by step_log_params and the order-2 spec selection) reads the setup's limiter whatever
    the order; None comes with the reason step_log_params reports."""
    num, how = P._limiter_number(_config(limiters=lim))
    assert num == want
    if want is None:
        assert how.endswith("needs 0 or one of tvd.py's named limiters")


def test_logged_run_passes_order_and_limiters_to_the_solver():
    """The Python kernel reads solver.limiters only at order 2, where np.array([None]) > 0 raises: limiters None
    runs at order 1 and raises at order 2, so both values reach the solver. Order 2 with MC runs the setup's 100
    fixed steps; order 3 is refused."""
    p, _ = P.step_log_params(_config(order=2, limiters=4), order=2)
    r = P.logged_run(p)
    assert r["accepted"] == 100 and r["rejected"] == 0
    assert P.logged_run(p | {"order": 1, "limiters": None})["accepted"] == 100
    with pytest.raises(TypeError):
        P.logged_run(p | {"limiters": None})
    with pytest.raises(ValueError):
        P.logged_run(p | {"order": 3})
