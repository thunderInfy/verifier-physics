"""Exact observations of successive pinned HLL attempts for HISTORY.md."""

from fractions import Fraction as F
from math import inf
from types import SimpleNamespace as NS
from unittest.mock import Mock

import numpy as np

from attempts import Solution
from physverify.schemes import replay
from physverify.solvers import pyclaw_step as bridge
from physverify.solvers.pyclaw_step import Exact
from roe_cfl import FILES, corpus, read_spec, riemann_module


def rows(cells):
    return np.array([[cell[key] for cell in cells] for key in ("h", "m")], dtype=object)


def check(momenta, calls, *, depths=None, start=0, variable=True, budget=3):
    """Check the expected dt sequence per target and return cell 0 depths at rejection."""
    n = len(momenta)
    if depths is None:
        depths = (1,) * n
    updates, _ = read_spec(FILES["hll"])
    api, sw = bridge.pyclaw(exact=True), riemann_module()
    solver = api["ClawSolver1D"](claw_package="clawpack.pyclaw")
    solver.num_eqn, solver.num_waves, solver.fwave = sw.num_eqn, sw.num_waves, False
    solver.kernel_language, solver.order = "Python", 1
    solver.bc_lower[0] = solver.bc_upper[0] = api["BC"].periodic
    solver.dt_initial = solver.dt = Exact(calls[0][1][0])
    solver.dt_variable, solver.max_steps = variable, budget
    solver.dt_max = solver.cfl_desired = solver.cfl_max = Exact(1)

    # Grid, patch and clock-forwarding solution are stand-ins. State and CFL are pinned.
    grid = NS(num_cells=[n], delta=[Exact(1)], dimensions=["x"], gauges=[],
              on_lower_boundary=[True], on_upper_boundary=[True])
    state = api["State"](NS(num_dim=1, grid=grid), solver.num_eqn)
    state.problem_data.update(grav=Exact(1), efix=False)
    state.t = Exact(start)
    original = state.q
    original[0] = list(map(Exact, depths))
    original[1] = list(map(Exact, momenta))
    solution = Solution(state=state, states=[state], num_aux=state.num_aux, writes=[])

    # Independent accepted history, using only the specified inputs and parsed update.
    cells = [{"h": F(h), "m": F(m)} for h, m in zip(depths, momenta, strict=True)]
    initial = rows(cells)
    totals = (sum(depths), sum(momenta))
    clock, count, cflmax = F(start), 0, -inf
    views, writes, rejected_depths = [], [], []
    trial = accepted = None

    def boundary():
        # After the previous controller decision, before another fill (or at exit).
        assert type(solution.t) is Exact and solution.t == clock and solution.writes == writes
        assert solver.status["numsteps"] == count and solver.status["cflmax"] == cflmax
        assert np.array_equal(original, initial)
        if views:
            assert solver.accept_step is accepted
            assert np.array_equal(solver.qbc[:, 2:-2], trial)
            if accepted or not variable:
                assert state.q is views[-1]
            else:
                assert not np.shares_memory(state.q, solver.qbc)
                assert not np.shares_memory(state.q, original)
        if n == 1:
            assert np.array_equal(solver.qbc[:, [1, 3]], initial[:, [0, 0]])
        if accepted is False and not variable:
            assert np.array_equal(state.q, trial)
            return
        assert np.array_equal(state.q, rows(cells)) and min(state.q[0]) > 0
        assert all(type(x) is Exact for x in state.q.flat)
        assert tuple(map(sum, state.q)) == totals

    def observe_rp(left, right, aux_l, aux_r, data):
        padded = rows(cells)[:, np.arange(-2, n+2) % n]
        assert np.array_equal(solver.qbc, padded)
        assert np.array_equal(left, padded[:, :-1]) and np.array_equal(right, padded[:, 1:])
        assert all(type(x) is Exact for x in solver.qbc.flat)
        assert solver.cfl.get_cached_max() == 0
        return sw.shallow_hll_1D(left, right, aux_l, aux_r, data)

    step = solver.step
    solver.rp = Mock(wraps=observe_rp)
    local = Mock(wraps=solver.cfl.update_global_max)
    solver.cfl.update_global_max = local

    def observe_step(*args):
        nonlocal cells, clock, count, cflmax, trial, accepted
        boundary()
        index = len(views) - offset
        d = expected[index]
        nu = d * corpus.state_speed(*rows(cells))
        updated = replay.step(updates, cells, {"g": F(1), "lam": d})
        trial = rows(updated)
        result = step(*args)
        assert type(solver.dt) is Exact and solver.dt == d
        cached = solver.cfl.get_cached_max()
        assert type(cached) is Exact and cached == nu and result is (nu < 1)
        assert local.call_args.args == (nu,)
        views.append(state.q)
        assert local.call_count == solver.rp.call_count == len(views)
        assert all(type(x) is Exact for x in state.q.flat)
        assert tuple(map(sum, state.q)) == totals
        for view in views:
            assert np.shares_memory(view, solver.qbc[:, 2:-2]) and np.array_equal(view, trial)

        accepted = nu <= 1
        if accepted:
            assert min(trial[0]) > 0
            cells = updated
            clock = clock + d if variable else tstart + (index+1)*d
            count += 1
        else:
            rejected_depths.append(state.q[0, 0])
        if variable or accepted:
            writes.append(clock)
        if accepted or not variable:
            cflmax = max(cflmax, nu)
        print(f"  dt={d} CFL={nu} {'A' if accepted else 'R'} h[0]={trial[0,0]} m[0]={trial[1,0]}")
        return result

    solver.step = observe_step
    for target, expected in calls:
        offset, tstart = len(views), clock
        print(f"N={n} {'adaptive' if variable else 'fixed'} t={clock} target={target}")
        try:
            status = solver.evolve_to_time(solution, None if target is None else Exact(target))
        except Exception as exc:
            if variable or accepted is not False:
                raise
            if type(exc) is not Exception or str(exc) != "CFL too large, giving up!":
                raise
        else:
            assert status is solver.status and (variable or accepted)
        assert len(views) == offset + len(expected)
        boundary()
        print(f"  steps={count} t={clock} cflmax={cflmax} PASS")
    return rejected_depths


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    check((1,), [(1, [F(1), F(1, 2), F(1, 2)])])
    late = 3 * 10**13
    check((1,), [(late + F(3, 4), [F(1, 4), F(1, 2)])], start=late, variable=False)
    check((2, -2), [(F(19, 15), [F(1, 3), F(1, 3), F(3, 5)])])

    # At t=0 the speed rises from 7 to 36391/4805, causing a rejection and retry.
    check((0, 0, 0, 0), [(1, [F(66, 875), F(1, 7), F(4805, 36391)])], depths=(49, 49, 1, 1))

    # The near-target tolerance is about 99.99. The second attempt snaps to 100.
    late = 9999 * 10**12
    jump = (-24, -24, 24, 24)
    first = (late + 100 + F(1, 25), [F(1, 25), F(100)])
    adaptive = check(jump, [first, (None, [F(245, 3223)])], start=late, budget=2)
    fixed = check(jump, [first], start=late, variable=False)
    assert adaptive == fixed == [F(-13919, 10225)]
