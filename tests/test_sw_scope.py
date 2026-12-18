"""Milestone 2B scope (research/milestone-sw/SCOPE.md): the vendored riemann/shallow_1D_py.py is the pinned file, and
two of derive.py's results replay exactly through the vendored PyClaw step. The witness R3 is replayed through Roe and
the same data through HLL at its own Courant number 1. Tests must not import research/, so the bridge (a copy of
derive.py's: pyclaw_step.pyclaw's import table with the shallow-water Riemann module) and the data are in
tests/sw_corpus.py. The wet-start replays use ordinary NumPy binary64."""
from __future__ import annotations

import hashlib
import json
import math
from fractions import Fraction as F
from types import SimpleNamespace

import numpy as np
import pytest
from sw_corpus import R3, R3_ROE_H, SOLVERS, SW, _Solution, setup_solver
from sw_corpus import step as _step

from physverify.solvers import pyclaw_step as P

# Witness R3 (SCOPE.md section c): g = 1, dx = 1, periodic, 4 cells, dt = 2/189 (state CFL exactly 1).
R3_H, R3_HU, R3_DT = R3["h"], R3["m"], R3["lam"]


def test_sw_scope_pins():
    data = (P.VENDOR / SW).read_bytes()
    pin = json.loads((P.VENDOR / "PINS.json").read_text())["files"][SW]
    assert hashlib.sha256(data).hexdigest() == pin["sha256"] == \
        "e49b57ac99af993b6aec3ae734d8d675fdfe1437fa631e38daf2bce4b89c741c"
    assert hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() == pin["git_blob"] == \
        "64285ec283332a3f5f0447318bab3819cf437a97"


def test_sw_scope_r3_state_cfl_one():
    roots = [math.isqrt(x) for x in R3_H]
    u = [F(m) / x for m, x in zip(R3_HU, R3_H)]
    assert max(abs(v) + r for v, r in zip(u, roots)) * R3_DT == 1


def test_sw_scope_roe_witness_r3():
    out = _step("shallow_roe_1D", R3_H, R3_HU, R3_DT)
    assert out["cflmax"] == F(181, 189)              # accepted: PyClaw's Courant number < 1
    assert tuple(out["h"]) == R3_ROE_H
    assert out["h"][1] < 0


def test_sw_scope_hll_positive_r3():
    # HLL's PyClaw Courant number equals the state CFL (SCOPE.md section b), so this step is at nu = 1 exactly.
    out = _step("shallow_hll_1D", R3_H, R3_HU, R3_DT)
    assert out["cflmax"] == 1
    assert all(x > 0 for x in out["h"])


@pytest.mark.parametrize("rotation", range(3))
@pytest.mark.parametrize("adaptive", [False, True], ids=["fixed", "adaptive"])
def test_periodic_hll_rejection_and_retry(rotation, adaptive):
    # At rest with g = 1, HLL flux for depths L,R and speeds a,b is
    # (a*b*(R-L), (b*L^2-a*R^2)/2)/(b-a). The mixed faces have mean depth 25.
    # For 49->1, 1->1, 1->49 the speed pairs (-7,5), (-1,1), (-5,7) give
    # (140,1001/2), (0,1/2), (-140,1001/2). Subtract dt times right minus left.
    def cells(h, m):
        return [row[rotation:] + row[:rotation] for row in (h, m)]

    initial = cells([49, 1, 1], [0, 0, 0])
    rejected = cells([-231, 141, 141], [0, 500, -500])
    accepted = cells([9, 21, 21], [0, F(500, 7), F(-500, 7)])
    solver, solution = setup_solver("shallow_hll_1D", *initial, dt=1)
    solver.dt_variable, solver.max_steps = adaptive, 2
    solver.dt_max = solver.cfl_desired = solver.cfl_max = P.Exact(1)
    assert solver.num_ghost == 2
    state, step = solution.state, solver.step
    trials = []

    def observe_step(*args):
        assert state.t == solution.t == 0 and solver.status["numsteps"] == 0
        assert state.q.tolist() == initial
        if trials:
            # Rollback restored the state, but the next boundary fill has yet to replace scratch.
            assert solver.accept_step is False
            assert solver.qbc[:, 2:-2].tolist() == rejected
        result = step(*args)
        cfl = solver.cfl.get_cached_max()
        assert type(solver.dt) is type(cfl) is P.Exact
        assert all(type(x) is P.Exact for x in state.q.flat)
        trials.append((solver.dt, cfl, state.q.tolist()))  # Copy values before scratch reuse.
        assert result is False  # Even at equality, where evolve_to_time accepts.
        return result

    solver.step = observe_step
    if adaptive:
        status = solver.evolve_to_time(solution, P.Exact(1))
        assert trials == [(1, 7, rejected), (F(1, 7), 1, accepted)]
        assert status["numsteps"] == 1 and solver.accept_step is True
        assert state.t == solution.t == F(1, 7)
        assert state.q.tolist() == accepted
        assert tuple(map(sum, state.q)) == (51, 0)
    else:
        with pytest.raises(Exception, match=r"^CFL too large, giving up!$"):
            solver.evolve_to_time(solution, P.Exact(1))
        assert trials == [(1, 7, rejected)]
        assert solver.status["numsteps"] == 0 and solver.accept_step is False
        assert state.t == solution.t == 0
        assert state.q.tolist() == rejected


def _wet_start_binary64(method, *, adaptive=False):
    api = P.pyclaw(exact=False)
    sw = P._exec(SW, {"numpy": np}, "clawpack.riemann.shallow_1D_py")
    solver = api["ClawSolver1D"](claw_package="clawpack.pyclaw")
    # The bridge's static Riemann metadata covers only Burgers.
    solver.rp = getattr(sw, SOLVERS[method])
    solver.num_eqn, solver.num_waves, solver.fwave = sw.num_eqn, sw.num_waves, False
    solver.kernel_language, solver.order, solver.dt_variable = "Python", 1, adaptive
    solver.bc_lower[0] = solver.bc_upper[0] = api["BC"].periodic
    grid = SimpleNamespace(num_cells=[3], delta=[1.0], dimensions=["x"], on_lower_boundary=[True],
                           on_upper_boundary=[True], gauges=[])
    state = api["State"](SimpleNamespace(num_dim=1, grid=grid), solver.num_eqn)
    state.problem_data.update(grav=1.0, efix=False)
    state.q[:] = ((1, 1, 3), (0, -4, 4))
    assert state.q.dtype == np.float64
    assert state.index_capa == -1 and solver.step_source is None
    return solver, _Solution(state=state, states=[state], num_aux=state.num_aux)


# Lower endpoints of open depth intervals of width 0.001, in cell order.
# Roe uses the published real-arithmetic bounds. HLL records the binary64 control.
@pytest.mark.parametrize("method,depth_lower", [
    ("roe", ((1.736, 0.581, 2.682), (2.214, 0.222, 2.562), (2.406, -0.029, 2.622))),
    ("hll", ((1.736, 0.894, 2.368), (2.071, 0.849, 2.078), (2.172, 0.850, 1.976))),
])
def test_wet_start_three_prescribed_steps_binary64(method, depth_lower):
    """Finite binary64 observation for these prescribed steps only."""
    solver, solution = _wet_start_binary64(method)
    state = solution.state

    time = 0.0
    assert state.t == pytest.approx(time, abs=1e-15)
    max_wave_cfl = 0.0
    for step, dt in enumerate((1 / 11, 1 / 13, 1 / 24), start=1):
        h, m = state.q
        assert (h > 0).all()
        state_cfl = dt * np.max(np.abs(m / h) + np.sqrt(h))
        assert 0 < state_cfl < 0.5

        solver.dt = dt
        status = solver.evolve_to_time(solution)
        time += dt
        assert solver.accept_step and status["numsteps"] == step
        assert solver.dt == pytest.approx(dt, abs=1e-15)
        assert state.t == pytest.approx(time, abs=1e-15)

        # The classic step resets the cache each call. Status accumulates across calls.
        wave_cfl = solver.cfl.get_cached_max()
        assert 0 < wave_cfl < solver.cfl_max
        if method == "roe":
            assert wave_cfl == pytest.approx((0.272727, 0.252690, 0.172094)[step - 1], abs=5e-7)
        else:
            assert wave_cfl == pytest.approx(state_cfl, rel=1e-13)
        max_wave_cfl = max(max_wave_cfl, wave_cfl)
        assert status["cflmax"] == pytest.approx(max_wave_cfl, rel=1e-13)

        assert state.q.dtype == np.float64 and np.isfinite(state.q).all()
        np.testing.assert_allclose(state.q.sum(axis=1), (5, 0), rtol=0, atol=1e-13)
        lower = np.array(depth_lower[step - 1])
        assert (lower < state.q[0]).all() and (state.q[0] < lower + 0.001).all()


# Absolute target, cumulative accepted steps, last dt, cached wave CFL, cell 1 depth interval.
@pytest.mark.parametrize("schedule", [
    [(41 / 200, 3, 0.03716783, 0.15351290, (-0.001772, -0.001771))],
    [(41 / 400, 2, 0.01159091, 0.03807573, (0.527195, 0.527196)),
     (41 / 200, 4, 0.03224986, 0.13864622, (0.001658, 0.001659))],
], ids=["direct", "split"])
def test_adaptive_roe_output_targets_binary64(schedule):
    """An intermediate output target reverses the final depth sign in these binary64 runs."""
    solver, solution = _wet_start_binary64("roe", adaptive=True)
    solver.dt_initial = solver.dt = 1 / 11
    solver.dt_max, solver.max_steps = 1.0, 10
    solver.cfl_desired, solver.cfl_max = 3 / 13, 0.5

    for target, steps, dt, wave_cfl, (lower, upper) in schedule:
        status = solver.evolve_to_time(solution, target)
        assert solution.t == pytest.approx(target, abs=1e-15)
        assert solver.accept_step and status["numsteps"] == steps
        assert solver.dt == pytest.approx(dt, abs=1e-8)
        # The next call uses the last step's CFL. The first step still holds the maximum.
        assert solver.cfl.get_cached_max() == pytest.approx(wave_cfl, abs=1e-8)
        assert status["cflmax"] == pytest.approx(0.27272727, abs=1e-8)
        q = solution.state.q
        assert q.dtype == np.float64 and np.isfinite(q).all()
        np.testing.assert_allclose(q.sum(axis=1), (5, 0), rtol=0, atol=1e-13)
        assert lower < q[0, 1] < upper
