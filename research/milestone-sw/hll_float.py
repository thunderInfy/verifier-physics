"""Offline binary64 replay for HLL_FLOAT.md. Run from the repository root."""

import math
import platform
import sys
import warnings
from fractions import Fraction as F
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np

from physverify.solvers import pyclaw_step as bridge

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests"))
import sw_corpus as corpus

U = 3 * 2**53 - 256
H = (F(1, 2**56), F(9))
M = tuple(U * h for h in H)
DT = F(6004799503160717, 2**107)


def step(sw, q, dt):
    """One fixed step through the pinned Python solver, including its acceptance check."""
    api = bridge.pyclaw(exact=False)
    solver = api["ClawSolver1D"](claw_package="clawpack.pyclaw")
    # Supply the shallow-water entries directly. The bridge's static table only has Burgers.
    solver.rp = sw.shallow_hll_1D
    solver.num_eqn, solver.num_waves, solver.fwave = sw.num_eqn, sw.num_waves, False
    solver.kernel_language, solver.order, solver.dt_variable = "Python", 1, False
    solver.dt_initial = solver.dt = dt
    solver.bc_lower[0] = solver.bc_upper[0] = api["BC"].periodic
    grid = NS(num_cells=[2], delta=[1.0], dimensions=["x"], on_lower_boundary=[True],
              on_upper_boundary=[True], gauges=[])
    state = api["State"](NS(num_dim=1, grid=grid), solver.num_eqn)
    state.problem_data.update(grav=1.0, efix=False)
    state.q[:] = q
    assert state.q.dtype == np.float64 and np.array_equal(state.q, q)
    assert state.index_capa == -1 and solver.step_source is None
    solution = NS(state=state, states=[state], t=state.t, num_aux=state.num_aux)
    status = solver.evolve_to_time(solution)
    assert solver.accept_step and status["numsteps"] == 1 and solution.t == solver.dt == dt
    assert 0 < status["cflmax"] == solver.cfl.get_cached_max() < solver.cfl_max == 1
    return state.q, float(status["cflmax"])


def replay():
    sw = bridge._exec(corpus.SW, {"numpy": np}, "clawpack.riemann.shallow_1D_py")
    q = np.array([H, M], dtype=np.float64, order="F")
    assert np.isfinite(q).all() and (q > 0).all()
    assert tuple(map(F, q[0])) == H and tuple(map(F, q[1])) == M
    assert corpus.wet(H, M) and corpus.state_speed(H, M) == U + 3

    # Inspect both distinct periodic faces separately, then compare with the full step below.
    w, s, am, ap = sw.shallow_hll_1D(q, q[:, ::-1], None, None, {"grav": 1.0})
    assert all(np.isfinite(x).all() for x in (w, s, am, ap))
    assert (s[0] == U - 4).all() and (s[1] == U + 4).all() and (am == 0).all()
    # Follow the pinned evaluation order at face 0 -> 1 and match both returned waves.
    jump = q[1, 1] - q[1, 0]
    right = s[1, 0] * q[0, 1]
    assert F(jump) == M[1] and F(right) == M[1] + 32
    hat = (jump - right + s[0, 0] * q[0, 0]) / (s[0, 0] - s[1, 0])
    assert F(hat) == F(253, 64) + F(1, 2**51)
    assert hat == hat - q[0, 0] == w[0, 0, 0]
    assert q[0, 1] - hat == w[0, 1, 0] == 323 / 64
    products = s[:, 0] * w[0, :, 0]
    assert tuple(map(F, products)) == (106819753661692944, 136374626216311568)
    assert F(ap[0, 0]) == sum(map(F, products)) == M[1] + 32
    print(f"face 0 -> 1: waves={w[0, :, 0].tolist()} apdq_h={int(ap[0, 0])}")

    for k, label in enumerate(("witness", "control")):
        dt = float(DT) if k == 0 else math.nextafter(float(DT), 0.0)
        t = F(dt)
        assert t == DT - F(k, 2**107) and 0 < t * (U + 3) < 1
        exact = H[1] - t * (M[1] - M[0])  # Both exact speeds are positive at each face.
        assert exact > 0
        out, cfl = step(sw, q, dt)
        assert cfl == dt * s.max() == 1 - (k + 1) * 2.0**-53
        assert np.isfinite(out).all() and np.array_equal(out, q - dt * ap[:, ::-1] - dt * am)
        assert out[0, 0] > 0 and out[0, 1] == k * 2.0**-49
        if k == 0:
            assert 0 < H[1] - t * F(ap[0, 0]) < F(1, 2**50) < H[1] - t * M[1]
            assert dt * ap[0, 0] == 9.0
        print(f"{label} dt={dt.hex()} state CFL slack={1 - t * (U + 3)}")
        print(f"  exact h'[1]={exact} (~{float(exact):.17g})")
        print(f"  accepted=1 wave CFL={cfl} h'={out[0].tolist()} m'={out[1].tolist()}")


if __name__ == "__main__":
    print(platform.python_implementation(), platform.python_version(), "NumPy", np.__version__,
          platform.system(), platform.machine())
    with warnings.catch_warnings(), np.errstate(all="raise"):
        warnings.simplefilter("error")
        replay()
