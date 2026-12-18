"""Milestone 2B scope (research/milestone-sw/SCOPE.md): the vendored riemann/shallow_1D_py.py is the pinned file, and
two of derive.py's results replay exactly through the vendored PyClaw step. The witness R3 is replayed through Roe and
the same data through HLL at its own Courant number 1. Tests must not import research/, so the small bridge below is
a copy of derive.py's (pyclaw_step.pyclaw's import table with the shallow-water Riemann module)."""
from __future__ import annotations

import hashlib
import json
import math
import types
from fractions import Fraction as F

import numpy

from physverify.solvers import pyclaw_step as P

SW = "riemann/shallow_1D_py.py"
# Witness R3 (SCOPE.md section c): g = 1, dx = 1, periodic, 4 cells, dt = 2/189 (state CFL exactly 1).
R3_H = (49, 289, 961, 289)
R3_HU = (F(-7595, 2), F(-44795, 2), F(29791, 2), 0)
R3_DT = F(2, 189)
R3_ROE_H = (F(15487, 63), F(-121, 400), F(751420171, 907200), F(466475057, 907200))


def _sqrt(a):
    """Exact root of a rational square (our stand-in for np.sqrt; raises on anything else)."""
    def rt(v):
        x = F(v)
        p, q = math.isqrt(x.numerator), math.isqrt(x.denominator)
        if x < 0 or p * p != x.numerator or q * q != x.denominator:
            raise ValueError(f"sqrt({x}) is not rational")
        return P.Exact(F(p, q))
    return numpy.array([rt(v) for v in numpy.ravel(a)], dtype=object).reshape(numpy.shape(a))


def _step(name: str, h, hu, dt) -> dict:
    """One fixed-dt step of the vendored ClawSolver1D (order 1, Python kernel, periodic) in exact arithmetic."""
    np_ = types.SimpleNamespace(
        empty=P._ordered(numpy.empty), zeros=P._ordered(numpy.zeros), ones=P._ordered(numpy.ones),
        **{k: getattr(numpy, k) for k in ("array", "min", "max", "rollaxis", "inf", "abs", "sum", "square",
                                          "minimum", "maximum", "ma")})
    np_rp = types.SimpleNamespace(empty=P._ordered(numpy.empty), zeros=P._ordered(numpy.zeros), min=numpy.min,
                                  max=numpy.max, sqrt=_sqrt)
    mod = P._exec(SW, {"numpy": np_rp}, "clawpack.riemann.shallow_1D_py")
    static = types.SimpleNamespace(num_eqn={name: mod.num_eqn}, num_waves={name: mod.num_waves}, fwave={name: False})
    pkg = types.SimpleNamespace(geometry=types.SimpleNamespace(Patch=types.SimpleNamespace,
                                                               Domain=types.SimpleNamespace))

    def no_reload(m):
        raise RuntimeError("importlib.reload is used by the Fortran path only")
    table = {"numpy": np_, "logging": P.logging, "sys": types.SimpleNamespace(modules={"clawpack.pyclaw": pkg}),
             "inspect": types.SimpleNamespace(),
             "clawpack": types.SimpleNamespace(riemann=types.SimpleNamespace(static=static), pyclaw=pkg),
             "clawpack.pyclaw": pkg, "clawpack.pyclaw.util": types.SimpleNamespace(add_parent_doc=lambda cls: ""),
             "importlib": types.SimpleNamespace(reload=no_reload), "numpy._core._methods": numpy._core._methods}
    pkg.CFL = P._exec(P.CFL_FILE, {}, "clawpack.pyclaw.cfl").CFL
    table["clawpack.pyclaw.limiters"] = types.SimpleNamespace(tvd=P._exec(P.TVD, table, "clawpack.pyclaw.limiters.tvd"))
    base = table["clawpack.pyclaw.solver"] = P._exec(P.BASE, table, "clawpack.pyclaw.solver")
    classic = P._exec(P.CLASSIC, table, "clawpack.pyclaw.classic.solver")
    State = P._exec(P.STATE, table, "clawpack.pyclaw.state").State

    grid = types.SimpleNamespace(num_cells=[len(h)], delta=[P.Exact(1)], dimensions=["x"], on_lower_boundary=[True],
                                 on_upper_boundary=[True], gauges=[])
    solver = classic.ClawSolver1D(riemann_solver=getattr(mod, name), claw_package="clawpack.pyclaw")
    solver.kernel_language, solver.order, solver.dt_variable = "Python", 1, False
    solver.dt_initial = solver.dt = P.Exact(dt)
    solver.bc_lower[0] = solver.bc_upper[0] = base.BC.periodic
    state = State(types.SimpleNamespace(num_dim=1, grid=grid), solver.num_eqn)
    state.problem_data["grav"] = P.Exact(1)
    state.problem_data["efix"] = False
    state.q[0, :] = [P.Exact(F(x)) for x in h]
    state.q[1, :] = [P.Exact(F(x)) for x in hu]
    solver.evolve_to_time(types.SimpleNamespace(state=state, states=[state], t=state.t, num_aux=state.num_aux))
    assert all(type(v) is P.Exact for v in state.q.ravel())
    return {"h": [F(v) for v in state.q[0]], "cflmax": F(solver.status["cflmax"])}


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
