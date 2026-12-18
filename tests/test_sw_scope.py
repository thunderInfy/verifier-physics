"""Milestone 2B scope (research/milestone-sw/SCOPE.md): the vendored riemann/shallow_1D_py.py is the pinned file, and
two of derive.py's results replay exactly through the vendored PyClaw step. The witness R3 is replayed through Roe and
the same data through HLL at its own Courant number 1. Tests must not import research/, so the bridge (a copy of
derive.py's: pyclaw_step.pyclaw's import table with the shallow-water Riemann module) and the data are in
tests/sw_corpus.py."""
from __future__ import annotations

import hashlib
import json
import math
from fractions import Fraction as F

import pytest
from sw_corpus import R3, R3_ROE_H, SW, setup_solver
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
