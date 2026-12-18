"""Exact shallow-water data for PyClaw's order-1 Roe and HLL steps, and the bridge that runs them.

Shared by tests/test_sw_scope.py, tests/test_sw_spec_fidelity.py and later tests that need the vendored step on
exact data (a seam test reuses the corpus). It is a test helper rather than a physverify module because nothing in
the checker reads it: a module under physverify/ would add TRUST rows and, under schemes/, move the Lean key.
research/ is not importable from tests, so the data of research/milestone-sw (SCOPE.md section c, derive.py) is
copied here as numbers.

Every state has g = 1, dx = 1, periodic boundaries and depths h_j > 0 such that h_j and (h_j + h_{j+1})/2 are
squares of rationals at every interface j, j+1 (periodic). Both solvers take square roots of exactly those numbers
(sqrt(h_l), sqrt(h_r), sqrt(g (h_l + h_r)/2), and HLL's sqrt(g h)), so with g = 1 the whole step is rational and
`sqrt_exact` is a faithful stand-in for numpy.sqrt: it returns the exact root and raises on anything else, so a
non-square cannot be rounded silently.
"""
from __future__ import annotations

import math
import types
from fractions import Fraction as F

import numpy

from physverify.solvers import pyclaw_step as P

SW = "riemann/shallow_1D_py.py"
SOLVERS = {"roe": "shallow_roe_1D", "hll": "shallow_hll_1D"}


def root(x) -> F:
    """The exact square root of a rational square; ValueError otherwise."""
    x = F(x)
    p, q = math.isqrt(abs(x.numerator)), math.isqrt(x.denominator)
    if x < 0 or p * p != x.numerator or q * q != x.denominator:
        raise ValueError(f"sqrt({x}) is not rational")
    return F(p, q)


def sqrt_exact(a):
    """Our stand-in for numpy.sqrt on the object arrays of the bridge: the exact root of every entry."""
    return numpy.array([P.Exact(root(v)) for v in numpy.ravel(a)], dtype=object).reshape(numpy.shape(a))


class _Solution(types.SimpleNamespace):
    @property
    def t(self):
        return self.state.t

    @t.setter
    def t(self, value):
        self.state.t = value


def setup_solver(name: str, h, hu, dt):
    """Build the exact periodic solver and its one-state solution, ready for evolve_to_time.

    The stand-ins are pyclaw_step.pyclaw's (its docstring argues each): Exact lifts every float the source writes
    (0.5 is dyadic) to its exact Fraction, `_ordered` allocates object arrays, and numpy.min / numpy.max over object
    arrays compare Fractions exactly. The Riemann module sees numpy with sqrt replaced by `sqrt_exact`; it uses no
    other numpy function. The source is executed as pinned (`_exec` checks the vendored sha), unedited."""
    np_ = types.SimpleNamespace(
        empty=P._ordered(numpy.empty), zeros=P._ordered(numpy.zeros), ones=P._ordered(numpy.ones),
        **{k: getattr(numpy, k) for k in ("array", "min", "max", "rollaxis", "inf", "abs", "sum", "square",
                                          "minimum", "maximum", "ma")})
    np_rp = types.SimpleNamespace(empty=P._ordered(numpy.empty), zeros=P._ordered(numpy.zeros), min=numpy.min,
                                  max=numpy.max, sqrt=sqrt_exact)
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
    state.t = P.Exact(0)
    return solver, _Solution(state=state, states=[state], num_aux=state.num_aux)


def step(name: str, h, hu, dt) -> dict:
    """One fixed-dt step of the vendored ClawSolver1D (order 1, Python kernel, periodic, grav 1, efix off) in exact
    arithmetic, with the Riemann solver `name` of riemann/shallow_1D_py.py. Returns {"h", "m", "cflmax"}."""
    solver, solution = setup_solver(name, h, hu, dt)
    solver.evolve_to_time(solution)
    state = solution.state
    assert all(type(v) is P.Exact for v in state.q.ravel())
    return {"h": [F(v) for v in state.q[0]], "m": [F(v) for v in state.q[1]], "cflmax": F(solver.status["cflmax"])}


def square_means(h) -> bool:
    """Every h_j and every periodic (h_j + h_{j+1})/2 is a positive rational square."""
    try:
        return all(F(x) > 0 for x in h) and all(root(h[j]) + root((F(h[j]) + F(h[(j + 1) % len(h)])) / 2) >= 0
                                               for j in range(len(h)))
    except ValueError:
        return False


def state_speed(h, m) -> F:
    """max_j |u_j| + sqrt(g h_j) with g = 1 (the verifier's CFL number is lam times this)."""
    return max(abs(F(x) / F(y)) + root(y) for x, y in zip(m, h))


def wet(h, m) -> bool:
    """Every interface's exact Riemann solution has a positive middle depth: u_r - u_l < 2 (c_l + c_r)."""
    n = len(h)
    return all(F(m[(j + 1) % n]) / F(h[(j + 1) % n]) - F(m[j]) / F(h[j]) < 2 * (root(h[j]) + root(h[(j + 1) % n]))
               for j in range(n))


# The witnesses of research/milestone-sw (SCOPE.md section c). lam is dt/dx; "solvers" are those whose step PyClaw
# accepts at that lam (R2 is at Roe's Courant number 1/2, where HLL's is 6760/6529 > 1 and PyClaw refuses).
def _hu(h, u):
    return tuple(F(x) * F(y) for x, y in zip(h, u))


WITNESSES = (
    {"label": "R1 (Fig. 15.3(b) data, nu = 1)", "h": (1, 1, 1, 1), "m": _hu((1, 1, 1, 1), (F(-9, 5), F(-9, 5), F(9, 5), F(9, 5))),
     "lam": F(5, 14), "solvers": ("roe", "hll")},
    {"label": "R2 (Roe nu = 1/2)", "h": (961, 2401, 2401), "m": _hu((961, 2401, 2401), (138, -21, -21)),
     "lam": F(40, 6529), "solvers": ("roe",)},
    {"label": "R2 (state CFL 1)", "h": (961, 2401, 2401), "m": _hu((961, 2401, 2401), (138, -21, -21)),
     "lam": F(1, 169), "solvers": ("roe", "hll")},
    {"label": "R3 (state CFL 1)", "h": (49, 289, 961, 289), "m": (F(-7595, 2), F(-44795, 2), F(29791, 2), 0),
     "lam": F(2, 189), "solvers": ("roe", "hll")},
    {"label": "D (dry exact middle state, state CFL 1)", "h": (1, 49, 289, 49),
     "m": _hu((1, 49, 289, 49), (-102, -102, F(51, 2), 0)), "lam": F(1, 109), "solvers": ("roe", "hll")},
)
# R3 exactly as SCOPE.md states it, and the Roe step's depths there (h'_1 < 0).
R3 = WITNESSES[3]
R3_ROE_H = (F(15487, 63), F(-121, 400), F(751420171, 907200), F(466475057, 907200))

# Square roots of the generated depths: every adjacent pair (a, b) has a^2 + b^2 = 2 c^2 for an integer c, or a = b
# (1-7-17-31-49 is a chain of such pairs; so are 7-23-47, 1-41, 14-34-62, 3-21-51). The last two are scaled by 1/2
# and 2/3 (squares of rationals stay squares).
ROOTS = (
    (5, 5, 5), (1, 7, 7), (1, 7, 17, 7), (7, 17, 31, 17), (17, 31, 49, 31), (7, 17, 31, 49), (7, 23, 47, 23),
    (1, 41, 1, 7), (7, 23, 7, 49), (14, 34, 62, 34), (3, 21, 51, 21), (1, 7, 17, 31, 49, 7, 1),
    (F(7, 2), F(17, 2), F(31, 2), F(17, 2)), (F(2, 3), F(14, 3), F(34, 3), F(14, 3)),
)


def _velocities(c: list) -> dict:
    """Momentum patterns by velocity u_j, in units of the sound speeds c_j = sqrt(h_j) (g = 1)."""
    n = len(c)
    return {
        "at rest": [F(0)] * n,
        "uniform subsonic": [min(c) / 2] * n,
        "sign changes": [(-1) ** j * x / 2 for j, x in enumerate(c)],
        "transonic": [x * (F(3, 2) if j % 2 == 0 else F(1, 2)) for j, x in enumerate(c)],
        "transonic left": [-x * (F(3, 2) if j % 2 else F(1, 2)) for j, x in enumerate(c)],
        "supersonic left": [-F(3, 2) * x - 1 for x in c],
        "shear": [F(j % 3 - 1) * max(c) / 3 for j in range(n)],
    }


THETAS = (F(1), F(1, 2), F(1, 7))      # state CFL numbers: lam = theta / max_j (|u_j| + sqrt(h_j))


def generated() -> list[dict]:
    """The generated wet states, each at three state CFL numbers (PyClaw accepts both solvers there: HLL's
    Courant number equals the state CFL, Roe's is at most it)."""
    out = []
    for rs in ROOTS:
        h = tuple(F(r) ** 2 for r in rs)
        assert square_means(h), rs
        for name, u in _velocities(list(map(F, rs))).items():
            m = _hu(h, u)
            if not wet(h, m):
                continue
            s = state_speed(h, m)
            out += [{"label": f"roots {[str(r) for r in rs]}, {name}, state CFL {t}", "h": h, "m": m, "lam": t / s,
                     "solvers": ("roe", "hll")} for t in THETAS]
    return out


def corpus() -> list[dict]:
    """The witnesses, then the generated states."""
    return list(WITNESSES) + generated()
