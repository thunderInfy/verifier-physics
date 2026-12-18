"""Exact first-step observations for PERIODIC_STEP.md. Run from the repository root."""

from fractions import Fraction as F
from types import SimpleNamespace as NS
from unittest.mock import Mock, patch

import numpy as np

from physverify.schemes import replay
from physverify.solvers import pyclaw_step as bridge
from physverify.solvers.pyclaw_step import Exact
from roe_cfl import FILES, read_spec, riemann_module

# Prefixes give N = 1, 2, 3 and 6. Each entry is (depth, velocity).
CELLS = [(1, F(2, 3)), (49, F(-3, 2)), (1, F(1, 4)), (1, F(-5, 3)), (49, F(4, 7)), (49, F(9, 2))]


def rows(q):
    return " / ".join(" ".join(map(str, row)) for row in q)


def check(sw, kind, updates, n, dt):
    api = bridge.pyclaw(exact=True)
    solver = api["ClawSolver1D"](claw_package="clawpack.pyclaw")
    # Supply the shallow-water metadata directly, bypassing the Burgers table.
    solver.num_eqn, solver.num_waves, solver.fwave = sw.num_eqn, sw.num_waves, False
    solver.kernel_language, solver.order, solver.dt = "Python", 1, Exact(dt)
    solver.bc_lower[0] = solver.bc_upper[0] = api["BC"].periodic
    dx = Exact(2, 3)
    grid = NS(num_cells=[n], delta=[dx], dimensions=["x"], on_lower_boundary=[True], on_upper_boundary=[True])
    state = api["State"](NS(num_dim=1, grid=grid), solver.num_eqn)
    state.problem_data.update(grav=Exact(1), efix=False)
    solution = NS(state=state, states=[state])
    cells = [{"h": F(h), "m": h*u} for h, u in CELLS[:n]]
    q = np.array([[Exact(c[k]) for c in cells] for k in ("h", "m")], dtype=object)
    state.q[:] = q
    lam = F(dt) / F(dx)

    # Independent of qbc, solve once on exactly the n physical periodic pairs.
    rp = getattr(sw, f"shallow_{kind}_1D")
    speeds = rp(q, np.roll(q, -1, axis=1), None, None, state.problem_data)[1]
    padded = q[:, np.arange(-2, n+2) % n]
    faces = speeds[:, np.arange(-2, n+1) % n]

    def observe(left, right, aux_l, aux_r, data):
        print("  solve", rows(solver.qbc))
        assert np.array_equal(solver.qbc, padded)
        assert np.shares_memory(left, solver.qbc) and np.shares_memory(right, solver.qbc)
        assert np.array_equal(left, padded[:, :-1]) and np.array_equal(right, padded[:, 1:])
        result = rp(left, right, aux_l, aux_r, data)
        assert np.array_equal(result[1], faces)
        assert all(type(x) is Exact for x in result[1].flat)
        return result

    solver.rp = Mock(wraps=observe)
    solver.setup(solution)
    print(f"{kind} N={n} dt={dt} setup", rows(solver.qbc))
    expected = padded.copy()
    if n == 1:
        expected[:, [0, -1]] = 0
    assert np.array_equal(solver.qbc, expected)

    # The base and classic modules share this bridge-local NumPy adapter.
    adapter = solver._allocate_bc_arrays.__globals__["np"]
    with patch.object(adapter, "max", wraps=np.max) as reductions, \
            patch.object(solver.cfl, "update_global_max", wraps=solver.cfl.update_global_max) as local:
        solver.step_hyperbolic(solution)
    solver.rp.assert_called_once()
    products = [sign * lam * row[:-1] for row in faces for sign in (1, -1)]
    for call, product in zip(reductions.call_args_list, products, strict=True):
        assert np.array_equal(call.args[0], product)
    local.assert_called_once_with(lam * max(map(abs, speeds.flat)))

    new = replay.step(updates, cells, {"g": F(1), "lam": lam})
    assert all(type(x) is Exact for x in state.q.flat)
    assert np.array_equal(state.q, [[c[k] for c in new] for k in ("h", "m")])
    print(f"  local CFL={local.call_args.args[0]}  h,m PASS")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    sw = riemann_module()
    for kind, filename in FILES.items():
        updates, _ = read_spec(filename)
        for n in (1, 2, 3, 6):
            check(sw, kind, updates, n, F(1, 30))
        check(sw, kind, updates, 3, F(0))
