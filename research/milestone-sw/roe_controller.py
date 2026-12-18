"""Observe one adaptive binary64 call per solver. See ROE_CONTROLLER.md."""

from math import isclose
from types import SimpleNamespace

import numpy as np

from physverify.solvers import pyclaw_step as bridge

TARGET = 1 / 11 + 1 / 13 + 1 / 24
# Expected Roe dt and bounds on 1000 times the maximum absolute speed.
ROE = ((1 / 11, 2999, 3001), (1 / 13, 3284, 3285), (1 / 24, 4130, 4131))


class Solution(SimpleNamespace):
    @property
    def t(self):
        return self.state.t

    @t.setter
    def t(self, value):
        self.state.t = value
        # Both acceptance and adaptive rollback write the clock. The count
        # still excludes this attempt, and the interior view may change later.
        s = self.solver
        self.attempts.append((value, s.dt, s.cfl.get_cached_max(), s.accept_step,
                              s.status.copy(), self.state.q.copy()))


def replay(method):
    api = bridge.pyclaw(exact=False)
    sw = bridge._exec("riemann/shallow_1D_py.py", {"numpy": np}, "clawpack.riemann.shallow_1D_py")
    solver = api["ClawSolver1D"](claw_package="clawpack.pyclaw")
    solver.rp = getattr(sw, f"shallow_{method}_1D")
    solver.num_eqn, solver.num_waves, solver.fwave = sw.num_eqn, sw.num_waves, False
    solver.kernel_language, solver.order, solver.dt_variable = "Python", 1, True
    solver.bc_lower[0] = solver.bc_upper[0] = api["BC"].periodic
    solver.dt_initial = solver.dt = 1 / 11
    solver.cfl_desired, solver.cfl_max = 3 / 13, 1 / 2
    solver.dt_max, solver.max_steps = 1.0, 10

    grid = SimpleNamespace(num_cells=[3], delta=[1.0], dimensions=["x"], gauges=[],
                           on_lower_boundary=[True], on_upper_boundary=[True])
    state = api["State"](SimpleNamespace(num_dim=1, grid=grid), solver.num_eqn)
    state.problem_data.update(grav=1.0, efix=False)
    state.q[:] = ((1, 1, 3), (0, -4, 4))
    solution = Solution(state=state, states=[state], num_aux=state.num_aux, solver=solver, attempts=[])
    assert solution.t == 0 and solver.dt_old is None
    q = state.q.copy()
    status = solver.evolve_to_time(solution, TARGET)

    count = 3 if method == "roe" else 4
    assert len(solution.attempts) == status["numsteps"] == count
    assert solution.t == TARGET and solver.accept_step
    assert np.shares_memory(state.q, solver.qbc[:, 2:-2])
    assert np.isfinite(solver.qbc).all()

    print(method, "accepted dt, wave CFL, input state CFL, time, output depths")
    time, peak, proposal = 0.0, 0.0, 1 / 11
    proposals = []
    for i, (t, dt, wave, accepted, info, cells) in enumerate(solution.attempts):
        assert accepted and info["numsteps"] == i
        assert isclose(dt, min(proposal, TARGET - time), rel_tol=1e-13)
        assert isclose(t, time + dt, rel_tol=1e-13)
        peak = max(peak, wave)
        assert 0 < wave < 0.5 and info["cflmax"] == peak

        h, m = q
        assert (h > 0).all()
        state_cfl = dt * np.max(np.abs(m / h) + np.sqrt(h))
        assert 0 < state_cfl < 0.5
        if method == "roe":
            expected, lower, upper = ROE[i]
            assert isclose(dt, expected, rel_tol=1e-13)
            assert lower < 1000 * wave / dt < upper
        else:
            assert isclose(wave, state_cfl, rel_tol=1e-13)

        assert cells.dtype == np.float64 and np.isfinite(cells).all()
        np.testing.assert_allclose(cells.sum(axis=1), (5, 0), rtol=0, atol=1e-13)
        print(f"  {dt:.9f} {wave:.9f} {state_cfl:.9f} {t:.9f}", cells[0])
        time, q = t, cells
        if i + 1 < count:
            proposal = min(1.0, dt * (3 / 13) / wave)
            proposals.append(proposal)

    assert status["cflmax"] == peak and solver.cfl.get_cached_max() == wave
    assert isclose(status["dtmin"], min(proposals), rel_tol=1e-13)
    assert isclose(status["dtmax"], max(proposals), rel_tol=1e-13)
    np.testing.assert_array_equal(state.q, q)
    if method == "roe":
        assert q[0, 0] > 0 and -0.029 < q[0, 1] < -0.028 and q[0, 2] > 0
    else:
        assert (q[0] > 0).all()


if __name__ == "__main__":
    replay("roe")
    replay("hll")
    print("PASS")
