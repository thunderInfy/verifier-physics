"""Exact observations of pinned evolve_to_time for ATTEMPTS.md. Run from the repo root."""

from math import inf
from types import SimpleNamespace as NS
from unittest.mock import Mock

import numpy as np

from physverify.solvers import pyclaw_step as bridge
from physverify.solvers.pyclaw_step import Exact
from roe_cfl import riemann_module


class Solution(NS):
    """One-state stand-in. Forward the clock and record every assignment."""

    @property
    def t(self):
        return self.state.t

    @t.setter
    def t(self, value):
        self.writes.append(value)
        self.state.t = value


def cells(d):
    # Independent periodic HLL fluxes in face order: (-1/2, 0), (1/2, 0), (0, 13/2).
    return [[1 + d/2, 1 - d, 1 + d/2], [-2 + 13*d/2, Exact(0), 2 - 13*d/2]]


ZERO, TWO = Exact(0), Exact(2)
THIRD, SIXTH, EIGHTH = Exact(1, 3), Exact(1, 6), Exact(1, 8)
# Expected (used dt, cached CFL, step return, acceptance) for each trial.
EQUAL = THIRD, Exact(1), False, True
REJECT = TWO, Exact(6), False, False
RETRY = SIXTH, Exact(1, 2), True, True
CAPPED = EIGHTH, Exact(3, 8), True, True


def check(label, trials, *, dt=TWO, start=ZERO, tend=None, variable=True, budget=2,
          cap=TWO, proposal=None, advance=ZERO, cflmax=-inf, error=None):
    api, sw = bridge.pyclaw(exact=True), riemann_module()
    solver = api["ClawSolver1D"](claw_package="clawpack.pyclaw")
    solver.num_eqn, solver.num_waves, solver.fwave = sw.num_eqn, sw.num_waves, False
    solver.kernel_language, solver.order, solver.rp = "Python", 1, sw.shallow_hll_1D
    solver.bc_lower[0] = solver.bc_upper[0] = api["BC"].periodic
    solver.dt_initial = solver.dt = dt
    solver.dt_variable, solver.dt_max, solver.max_steps = variable, cap, budget
    solver.cfl_desired, solver.cfl_max = Exact(1, 2), Exact(1)
    grid = NS(num_cells=[3], delta=[Exact(1)], dimensions=["x"], gauges=[],
              on_lower_boundary=[True], on_upper_boundary=[True])
    state = api["State"](NS(num_dim=1, grid=grid), solver.num_eqn)
    state.problem_data.update(grav=Exact(1), efix=False)
    state.t, original = start, state.q
    original[:] = cells(ZERO)
    solution = Solution(state=state, states=[state], num_aux=state.num_aux, writes=[])

    # Observe the real methods, including the proposal before get_dt adjusts for tend.
    step, get_dt_new = solver.step, solver.get_dt_new
    used, decisions, proposals, views = [], [], [], []
    local = Mock(wraps=solver.cfl.update_global_max)
    solver.cfl.update_global_max = local

    def restored():
        assert solution.t == start and np.array_equal(state.q, cells(ZERO))
        assert all(type(x) is Exact for x in state.q.flat)
        assert not np.shares_memory(state.q, original)
        assert not np.shares_memory(state.q, solver.qbc)
        assert np.array_equal(solver.qbc[:, 2:-2], cells(TWO))
        assert solver.cfl.get_cached_max() == 6 and solver.accept_step is False
        assert solver.status["numsteps"] == 0 and solver.status["cflmax"] == -inf

    def observe_step(*args):
        if used:
            decisions.append(solver.accept_step)
            restored()
        result = step(*args)
        d, cfl = solver.dt, solver.cfl.get_cached_max()
        assert type(d) is type(cfl) is Exact
        assert np.shares_memory(state.q, solver.qbc)
        assert all(type(x) is Exact for x in state.q.flat)
        assert np.array_equal(state.q, cells(d))
        views.append(state.q)
        used.append((d, cfl, result))
        print(f"  dt={d} CFL={cfl} step={result} h[1]={state.q[0, 1]}")
        return result

    def observe_proposal():
        get_dt_new()
        assert type(solver.dt) is Exact
        proposals.append(solver.dt)

    solver.step, solver.get_dt_new = observe_step, observe_proposal
    print(label)
    try:
        status = solver.evolve_to_time(solution, tend)
    except Exception as exc:
        if type(exc) is not Exception or str(exc) != error:
            raise
        status = solver.status
    else:
        assert error is None and status is solver.status

    decisions.append(solver.accept_step)
    assert [(*trial, ok) for trial, ok in zip(used, decisions, strict=True)] == trials
    assert [call.args[0] for call in local.call_args_list] == [trial[1] for trial in trials]
    assert proposals == ([] if proposal is None else [proposal])
    assert status["dtmin"] == (inf if proposal is None else proposal)
    assert status["dtmax"] == (-inf if proposal is None else proposal)
    assert status["numsteps"] == sum(decisions) and status["cflmax"] == cflmax
    assert type(solution.t) is Exact and solution.t == start + advance
    # Only the last trial can be accepted here. Fixed rejection never writes the clock.
    writes = [start] * (len(trials) - 1) + [start + advance]
    assert solution.writes == (writes if variable or decisions[-1] else [])
    assert np.array_equal(original, cells(ZERO))
    assert solver.dt == trials[-1][0] and solver.cfl.get_cached_max() == trials[-1][1]
    # Retained trial views follow scratch reuse, including across a retry.
    for view in views:
        assert np.shares_memory(view, solver.qbc) and np.array_equal(view, cells(solver.dt))
    if variable and not decisions[-1]:
        restored()
    else:
        assert state.q is views[-1]
    print(f"  accepted={decisions} proposal={proposal} t={solution.t} steps={status['numsteps']} "
          f"cflmax={cflmax} {error or 'returned'} PASS")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    check("clip to equality", [EQUAL], tend=THIRD, advance=THIRD, cflmax=1)
    check("fixed", [REJECT], variable=False, cflmax=6, error="CFL too large, giving up!")
    check("fixed within divisibility tolerance", [EQUAL], variable=False, dt=THIRD,
          tend=THIRD + Exact(1, 10**6), advance=THIRD, cflmax=1)
    check("single attempt", [REJECT])
    check("no slot for retry", [REJECT], tend=TWO, budget=1)
    check("retry", [REJECT, RETRY], tend=TWO, proposal=SIXTH, advance=SIXTH, cflmax=Exact(1, 2))
    check("capped retry", [REJECT, CAPPED], tend=TWO, cap=EIGHTH, proposal=EIGHTH,
          advance=EIGHTH, cflmax=Exact(3, 8))
    late = Exact(10**15)
    check("snap back to target", [REJECT, REJECT], start=late, tend=late+TWO, cap=EIGHTH, proposal=EIGHTH)
    check("all slots accepted", [EQUAL], dt=THIRD, tend=TWO, budget=1, advance=THIRD, cflmax=1,
          error="Maximum number of timesteps have been taken")
