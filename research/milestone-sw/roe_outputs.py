"""One extra target in adaptive periodic Roe. See ROE_OUTPUTS.md."""

from contextlib import redirect_stdout
from fractions import Fraction as Q
from math import ceil, floor
from types import SimpleNamespace

import numpy as np

from physverify.solvers import pyclaw_step as bridge
from roe_later import Interval, point, step

H, M = (1, 1, 3), (0, -4, 4)
FIRST, DESIRED, LIMIT = Q(1, 11), Q(3, 13), Q(1, 2)
END = Q(41, 200)
# Target and expected number of attempts per call.
CASES = {"A": [(END, 3)], "B": [(END / 2, 2), (END, 2)]}


def outward(x, scale=2**64):
    return Interval(Q(floor(x.lo * scale), scale), Q(ceil(x.hi * scale), scale))


def magnitude(x):
    return Interval(max(0, x.lo, -x.hi), max(-x.lo, x.hi))


def maximum(xs):
    return Interval(max(x.lo for x in xs), max(x.hi for x in xs))


def real_step(grid, dt, initial):
    # For fixed input the update is affine in dt. Enclose both endpoints
    # with the original point-step verifier, including all its input checks.
    with redirect_stdout(None):
        left = step(grid, dt.lo, initial)
        right = step(grid, dt.hi, initial)
    result = [[outward(Interval(min(a.lo, b.lo), max(a.hi, b.hi)))
               for a, b in zip(cell_l, cell_r)] for cell_l, cell_r in zip(left, right)]

    states, waves = [], []
    for i, (h, m) in enumerate(grid):
        hr, mr = grid[(i + 1) % 3]
        c, cr = h.sqrt(), hr.sqrt()
        states.append(magnitude(m / h) + c)
        w = (m / c + mr / cr) / (c + cr)
        b = ((h + hr) / point(2)).sqrt()
        waves.append(magnitude(w) + b)  # max(|w-b|, |w+b|)
    return result, dt * maximum(states), outward(dt * maximum(waves))


def bounds(x):
    return f"[{floor(10**6 * x.lo)},{ceil(10**6 * x.hi)}]"


def certify(case, calls):
    grid = [(point(h), point(m)) for h, m in zip(H, M)]
    t, dt, wave = point(0), point(FIRST), None
    for target, expected in calls:
        assert t.hi < target
        for attempt in range(1, 11):
            initial = wave is None
            proposal = dt if initial else dt * point(DESIRED) / wave
            assert 0 < proposal.lo <= proposal.hi < 1  # cap inactive
            remaining = point(target) - t
            assert remaining.lo > 0
            gap = remaining - proposal
            clipped = gap.hi < 0
            if clipped:
                # After clipping, remaining - dt is identically zero.
                assert t.lo > 0  # tolerance test repeats the assignment
            else:
                assert gap.lo > t.hi / 10**13  # dominates 1.e-14 * t

            dt = remaining if clipped else proposal
            grid, state, wave = real_step(grid, dt, initial)
            assert 0 < state.lo <= state.hi < LIMIT
            assert 0 < wave.lo <= wave.hi < LIMIT
            t = point(target) if clipped else t + dt
            print(case, "clip" if clipped else "keep",
                  *map(bounds, (proposal, dt, t, state, wave, *(h for h, m in grid))))
            if clipped:
                break
            assert t.hi < target
        assert t == point(target) and attempt == expected
    assert grid[0][0].lo > 0 and grid[2][0].lo > 0
    assert grid[1][0].hi < 0 if case == "A" else grid[1][0].lo > 0


class Solution(SimpleNamespace):
    """Forward the single state clock and snapshot every adaptive decision."""

    @property
    def t(self):
        return self.state.t

    @t.setter
    def t(self, value):
        s = self.solver
        assert s.accept_step and s.status["numsteps"] == len(self.rows)
        assert value == self.t + s.dt and s.dt_old == float(FIRST)
        assert np.shares_memory(self.state.q, s.qbc[:, 2:-2])
        assert np.array_equal(self.state.q, s.qbc[:, 2:-2])
        self.rows.append((s.dt, value, s.cfl.get_cached_max(), self.state.q.copy()))
        self.state.t = value


def observed_cfl(q, dt, wave):
    h, m = q
    assert q.dtype == np.float64 and np.isfinite(q).all() and (h > 0).all()
    c = np.sqrt(h)
    w = (m / c + np.roll(m / c, -1)) / (c + np.roll(c, -1))
    b = np.sqrt(0.5 * (h + np.roll(h, -1)))
    assert wave == dt * np.max(np.abs(w) + b)
    state = dt * np.max(np.abs(m / h) + c)
    assert 0 < state < 0.5 and 0 < wave < 0.5
    return state


def observe(case, calls):
    api = bridge.pyclaw(exact=False)
    sw = bridge._exec("riemann/shallow_1D_py.py", {"numpy": np}, "clawpack.riemann.shallow_1D_py")
    solver = api["ClawSolver1D"](claw_package="clawpack.pyclaw")
    solver.num_eqn, solver.num_waves, solver.fwave = sw.num_eqn, sw.num_waves, False
    solver.kernel_language, solver.order, solver.rp = "Python", 1, sw.shallow_roe_1D
    solver.bc_lower[0] = solver.bc_upper[0] = api["BC"].periodic
    solver.dt_variable, solver.dt_max, solver.max_steps = True, 1.0, 10
    solver.dt_initial = solver.dt = float(FIRST)
    solver.cfl_desired, solver.cfl_max = float(DESIRED), float(LIMIT)
    grid = SimpleNamespace(num_cells=[3], delta=[1.0], dimensions=["x"], gauges=[],
                           on_lower_boundary=[True], on_upper_boundary=[True])
    state = api["State"](SimpleNamespace(num_dim=1, grid=grid), solver.num_eqn)
    state.problem_data.update(grav=1.0, efix=False)
    state.q[:] = (H, M)
    assert state.t == 0 and state.index_capa == -1 and solver.num_ghost == 2
    assert solver.step_source is solver.before_step is solver.dt_old is None
    solution = Solution(state=state, states=[state], num_aux=state.num_aux, solver=solver, rows=[])

    q, t = state.q.copy(), state.t
    previous_dt, previous_wave = solver.dt, None
    proposals = []
    for target, expected in calls:
        end = float(target)
        start, scratch = len(solution.rows), solver.qbc
        status = solver.evolve_to_time(solution, end)
        assert scratch is None or scratch is solver.qbc
        assert len(solution.rows) == status["numsteps"] == start + expected
        assert solution.t == state.t == end
        assert status["cflmax"] == max(row[2] for row in solution.rows)
        for dt, clock, wave, output in solution.rows[start:]:
            proposal = previous_dt
            if previous_wave is not None:
                proposal = previous_dt * solver.cfl_desired / previous_wave
                proposals.append(proposal)  # status tracks adaptive proposals before clipping
            assert 0 < proposal < solver.dt_max and t < end and dt > 0
            if t + proposal > end:
                assert dt == end - t and end - t - dt < 1.e-14 * t and clock == end
            else:
                assert dt == proposal and end - t - dt > 1.e-14 * t and clock < end
            state_cfl = observed_cfl(q, dt, wave)
            assert output.dtype == np.float64 and np.isfinite(output).all()
            print(case, *[f"{x:.12f}" for x in (dt, clock, state_cfl, wave, *output[0])])
            q, t = output, clock
            previous_dt, previous_wave = dt, wave
        assert status["dtmin"] == min(proposals) and status["dtmax"] == max(proposals)
        assert t == end and np.array_equal(q, state.q)
        assert solver.dt == previous_dt and solver.cfl.get_cached_max() == previous_wave
    assert q[0, 0] > 0 and q[0, 2] > 0
    assert q[0, 1] < 0 if case == "A" else q[0, 1] > 0


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    print("Real enclosures in millionths: case action proposal dt clock state_CFL wave_CFL h0 h1 h2")
    for name, schedule in CASES.items():
        certify(name, schedule)
    print("Binary64 observations: case dt clock state_CFL wave_CFL h0 h1 h2")
    with np.errstate(all="raise"):
        for name, schedule in CASES.items():
            observe(name, schedule)
    print("PASS")
