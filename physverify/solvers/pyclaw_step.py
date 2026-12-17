"""PyClaw's own classic 1D step, run on exact rationals and compared with the spec's Godunov update. Trust label:
exact (tested, not proven) for `exact_cases` and `spec_steps`; `float_study` is EMPIRICAL.

What runs. The pinned vendored files pyclaw/solver.py (Solver: evolve_to_time, get_dt, the boundary fill),
pyclaw/classic/solver.py (ClawSolver1D: step, setup, the `kernel_language == "Python"` branch of
step_hyperbolic), pyclaw/state.py (State), pyclaw/limiters/tvd.py (imported by the classic solver) and
riemann/burgers_1D_py.py are executed from their text, checked against PINS.json, without any edit. We call
`ClawSolver1D.evolve_to_time` as a PyClaw script would, with order 1, the Python kernel, a fixed dt and zero-order
extrapolation (BC.extrap) at both ends, so the step is PyClaw's: the Riemann solve over every interface of qbc, the
two fluctuation updates, the CFL number and its check, and PyClaw's own time bookkeeping.

Exact values. In `exact_cases` every cell value, dt, dx and the time are `Exact`, a Fraction whose arithmetic with
a float lifts the float to its exact binary value (Fraction alone would turn the result into a float). The float
constants the run combines with exact values are 0.5, 0.0, 1e-10, 1e-5 and 1e-14 (compared with: 1.0, the CFL
limit, and the status's +-inf), so the run is the real-number value of the operations the float64 code rounds. After every step each cell must still be an
`Exact`, so no value went through a float. float() of an `Exact` raises except at one line: PyClaw's debug message
in evolve_to_time ("Step %i  CFL = %f ...", formatted before the logger sees it), whose string goes to an
unconfigured logger and is never read back.

Stand-ins: what replaces the PyClaw files that are not vendored, each with what it supplies and why it changes no
computed value. The vendored code imports them by name through an import table (nothing goes into sys.modules).
- numpy (exact run only): `empty` and `zeros` are clawpack._exact_alloc (object arrays instead of float64, as in
  clawpack.py's flux link), here also taking `order="C"|"F"`, the memory layout, which no value depends on; `array`,
  `min`, `max`, `rollaxis` and `inf` are numpy's own. The float run gets numpy itself.
- clawpack.riemann.static: the tables num_eqn, num_waves, fwave for "burgers_1D". num_eqn and num_waves are the
  values the vendored Riemann file defines (1, 1); fwave=False is the static table's entry for this solver, and it
  is read only at order 2.
- clawpack.pyclaw (the `claw_package`): `CFL`, a holder for one number, as pyclaw/cfl.py's CFL is on one process
  (set_global_max stores, get_cached_max and get_global_max return, update_global_max stores). The step calls
  update_global_max once, right after set_global_max(0.), with a value >= 0, so storing it and taking the max
  with the held 0 agree;
  `geometry.Patch` and `geometry.Domain`, the classes State.__init__ tests its first argument against.
- The patch: num_dim=1 and a grid with num_cells=[n], delta=[dx], dimensions=["x"], on_lower_boundary and
  on_upper_boundary [True] (one patch, both ends physical) and no gauges. These are exactly the grid attributes the
  step reads; cell centres are not read, the initial data are set here from the cell index.
- The solution: `state`, `states=[state]`, `t` (PyClaw's Solution.t forwards to state.t; here a plain attribute,
  and on this path state.t is read only by a custom boundary function, which extrapolation never calls) and
  `num_aux=0`, read by write_gauge_values (no gauges, so it records nothing).
- clawpack.pyclaw.util.add_parent_doc returns "" (it only extends a docstring); importlib.reload raises (it is
  used only by the Fortran path); `inspect` is empty (used only for user boundary functions, none set).
The boundary cells are filled by PyClaw's own _apply_bcs with BC.extrap; nothing of ours touches qbc.

The spec side. `spec_steps` applies u_i <- H(u_{i-2}, ..., u_{i+2}, lam), H = checks.update(spec) of the
`godunov` row (specs/generated/burgers/godunov.json), evaluated exactly by schemes/replay.value with the boundary
values copied twice past each end (convergence.transmissive), as convergence.py and scalar_riemann.run evaluate
it in floats."""
from __future__ import annotations

import builtins
import json
import logging
import math
import sys
import types
from fractions import Fraction
from pathlib import Path

import numpy

from ..schemes import checks, replay
from ..schemes.scalar_riemann import burgers_riemann_averages, certificate
from .clawpack import (BASE, BURGERS, CLASSIC, STATE, TVD, VENDOR, _exact_alloc, load_function, vendored_burgers,
                       vendored_source)

ROOT = Path(__file__).resolve().parent.parent.parent
GODUNOV = ROOT / "specs" / "generated" / "burgers" / "godunov.json"
PROBLEMS = ((Fraction(1), Fraction(0)), (Fraction(0), Fraction(1)), (Fraction(-1, 2), Fraction(1)),
            (Fraction(1), Fraction(-1)))
CASE_GRIDS, CASE_STEPS, LAM, X0 = (10, 20), 5, Fraction(2, 5), Fraction(1, 2)
FLOAT_GRIDS, T = (100, 200, 400, 800), Fraction(1, 4)
_LOG_LINES = range(633, 635)                # pyclaw/solver.py: the "Step %i  CFL = %f ..." debug message


class Exact(Fraction):
    """A Fraction that stays exact against floats: a float operand is lifted to its exact binary value."""
    __slots__ = ()

    @staticmethod
    def _lift(x):
        if isinstance(x, (float, numpy.floating)):
            if not math.isfinite(x):
                raise ValueError(f"non-finite constant {x} in the vendored code")
            return Fraction(float(x))
        if isinstance(x, (int, numpy.integer, Fraction)):
            return Fraction(int(x)) if isinstance(x, numpy.integer) else Fraction(x)
        return NotImplemented

    def _op(self, other, f, swap=False):
        o = self._lift(other)
        if o is NotImplemented:
            return o
        return Exact(f(o, Fraction(self)) if swap else f(Fraction(self), o))

    def __add__(self, o): return self._op(o, Fraction.__add__)
    def __radd__(self, o): return self._op(o, Fraction.__add__, True)
    def __sub__(self, o): return self._op(o, Fraction.__sub__)
    def __rsub__(self, o): return self._op(o, Fraction.__sub__, True)
    def __mul__(self, o): return self._op(o, Fraction.__mul__)
    def __rmul__(self, o): return self._op(o, Fraction.__mul__, True)
    def __truediv__(self, o): return self._op(o, Fraction.__truediv__)
    def __rtruediv__(self, o): return self._op(o, Fraction.__truediv__, True)
    def __neg__(self): return Exact(-Fraction(self))
    def __pos__(self): return self
    def __abs__(self): return Exact(abs(Fraction(self)))

    def __pow__(self, k):
        if not isinstance(k, (int, numpy.integer)):
            return NotImplemented
        return Exact(Fraction(self) ** int(k))

    def __float__(self):
        f = sys._getframe(1)
        if f.f_code.co_filename == str(VENDOR / BASE) and f.f_code.co_name == "evolve_to_time" \
                and f.f_lineno in _LOG_LINES:
            return self.numerator / self.denominator
        raise TypeError("float() of an exact value outside PyClaw's debug message")


def _exec(rel: str, table: dict, name: str):
    """The pinned vendored file `rel` executed as module `name`, its imports answered from `table` only."""
    def importer(mod, globals=None, locals=None, fromlist=(), level=0):
        if level == 0 and mod in table:
            return table[mod]
        raise ImportError(f"vendored {rel} imports {mod!r}, which the bridge does not supply")
    env = dict(vars(builtins), __import__=importer)
    ns = {"__name__": name, "__builtins__": env}
    exec(compile(vendored_source(rel), str(VENDOR / rel), "exec"), ns)
    return types.SimpleNamespace(**ns)


def _cfl(cfl_desired):
    """pyclaw/cfl.py's serial CFL holder (that file is not vendored)."""
    box = {"v": cfl_desired}
    return types.SimpleNamespace(get_cached_max=lambda: box["v"], get_global_max=lambda: box["v"],
                                 set_global_max=lambda v: box.update(v=v), update_global_max=lambda v: box.update(v=v))


def _ordered(make):
    def alloc(shape, order="C"):
        if order not in ("C", "F"):
            raise ValueError(f"order={order!r}")
        return _exact_alloc(make)(shape)
    return alloc


def pyclaw(exact: bool) -> dict:
    """The vendored classic solver, base solver, State and BC, executed against the stand-ins listed above."""
    np_ = numpy if not exact else types.SimpleNamespace(
        empty=_ordered(numpy.empty), zeros=_ordered(numpy.zeros), array=numpy.array, min=numpy.min, max=numpy.max,
        rollaxis=numpy.rollaxis, inf=numpy.inf)
    rp = vendored_burgers(True) if exact else load_function(vendored_source(BURGERS), False)
    g = rp.__globals__
    static = types.SimpleNamespace(num_eqn={"burgers_1D": g["num_eqn"]}, num_waves={"burgers_1D": g["num_waves"]},
                                   fwave={"burgers_1D": False})
    pkg = types.SimpleNamespace(CFL=_cfl, geometry=types.SimpleNamespace(Patch=types.SimpleNamespace,
                                                                         Domain=types.SimpleNamespace))

    def no_reload(m):
        raise RuntimeError("importlib.reload is used by the Fortran path only")
    table = {"numpy": np_, "logging": logging, "sys": types.SimpleNamespace(modules={"clawpack.pyclaw": pkg}),
             "inspect": types.SimpleNamespace(), "clawpack": types.SimpleNamespace(
                 riemann=types.SimpleNamespace(static=static), pyclaw=pkg), "clawpack.pyclaw": pkg,
             "clawpack.pyclaw.util": types.SimpleNamespace(add_parent_doc=lambda cls: ""),
             "importlib": types.SimpleNamespace(reload=no_reload)}
    table["clawpack.pyclaw.limiters"] = types.SimpleNamespace(tvd=_exec(TVD, table, "clawpack.pyclaw.limiters.tvd"))
    base = table["clawpack.pyclaw.solver"] = _exec(BASE, table, "clawpack.pyclaw.solver")
    classic = _exec(CLASSIC, table, "clawpack.pyclaw.classic.solver")
    state = _exec(STATE, table, "clawpack.pyclaw.state")
    return {"ClawSolver1D": classic.ClawSolver1D, "BC": base.BC, "State": state.State, "rp": rp}


def run(uL, uR, n: int, dt, tend, efix: bool = True, exact: bool = True, x0=X0) -> dict:
    """evolve_to_time(tend) of the vendored ClawSolver1D (order 1, Python kernel, fixed dt, BC.extrap at both ends,
    burgers_1D with problem_data efix) from u = uL in cells i < n*x0, uR elsewhere, on [0, 1] with dx = 1/n.
    Returns the cells after every step (`steps`, recorded by a before_step hook and once at the end), PyClaw's
    status and final time, or `refused` with PyClaw's exception text if evolve_to_time raises."""
    P = pyclaw(exact)
    num = Exact if exact else float
    dx = Exact(1, n) if exact else float(Fraction(1, n))
    grid = types.SimpleNamespace(num_cells=[n], delta=[dx], dimensions=["x"], on_lower_boundary=[True],
                                 on_upper_boundary=[True], gauges=[])
    solver = P["ClawSolver1D"](riemann_solver=P["rp"], claw_package="clawpack.pyclaw")
    solver.kernel_language, solver.order, solver.dt_variable = "Python", 1, False
    solver.dt_initial = solver.dt = dt
    solver.bc_lower[0] = solver.bc_upper[0] = P["BC"].extrap
    state = P["State"](types.SimpleNamespace(num_dim=1, grid=grid), solver.num_eqn)
    state.problem_data["efix"] = efix
    state.q[0, :] = [num(uL) if i < x0 * n else num(uR) for i in range(n)]
    solution = types.SimpleNamespace(state=state, states=[state], t=state.t, num_aux=state.num_aux)
    seen = []
    solver.before_step = lambda s, st: seen.append(list(st.q[0]))
    try:
        solver.evolve_to_time(solution, tend)
    except Exception as ex:                 # PyClaw refuses the run (e.g. dt does not divide tend)
        if exact:                           # an exact run has no refusal to report: anything raised is a failure
            raise
        return {"refused": str(ex), "steps": []}
    steps = seen[1:] + [list(state.q[0])]
    if exact and any(type(v) is not Exact for row in steps for v in row):
        raise TypeError("a cell left exact arithmetic")
    return {"refused": None, "steps": steps, "t": solution.t, "status": dict(solver.status)}


def spec_steps(spec: dict, u0: list, lam, steps: int) -> list:
    """`steps` applications of the spec's update H = checks.update(spec), exactly, with transmissive ends."""
    H, out, u = checks.update(spec), [], list(u0)
    for _ in range(steps):
        pad = [u[0]] * 2 + u + [u[-1]] * 2
        u = [replay.value(H, {name: pad[2 + i + k] for name, k in checks.OFFSET5.items()} | {"lam": lam})
             for i in range(len(u))]
        out.append(u)
    return out


def case_name(uL, uR, n) -> str:
    return f"uL={uL},uR={uR},n={n}"


def exact_cases(efix: bool = True) -> list:
    """The fixed cases: every problem on n = 10, 20, dt/dx = 2/5, five steps, as PyClaw computes them."""
    out = []
    for uL, uR in PROBLEMS:
        for n in CASE_GRIDS:
            dt = Exact(LAM) * Exact(1, n)
            r = run(uL, uR, n, dt, CASE_STEPS * dt, efix=efix)
            out.append({"case": case_name(uL, uR, n), "u0": [uL if i < X0 * n else uR for i in range(n)],
                        "steps": r["steps"], "status": r["status"], "t": r["t"]})
    return out


def first_mismatch(cases: list, spec: dict) -> str | None:
    """None when every step of every case equals the spec's update cell for cell; else the first difference."""
    for c in cases:
        for k, (a, b) in enumerate(zip(c["steps"], spec_steps(spec, c["u0"], LAM, len(c["steps"]))), 1):
            for i, (x, y) in enumerate(zip(a, b)):
                if x != y:
                    return f"{c['case']}: step {k}, cell {i}: PyClaw {x}, spec {y}"
    return None


def cases_json(cases: list) -> str:
    rows = [{"case": c["case"], "steps": [[f"{v.numerator}/{v.denominator}" for v in s] for s in c["steps"]]}
            for c in cases]
    return json.dumps(rows, sort_keys=True, indent=1) + "\n"


def waves_inside(uL, uR, x0=X0, t=T) -> tuple:
    """(lo, hi, inside): the exact extent at time t of the entropy solution's non-constant part (shock position, or
    the fan's edges), and whether it lies strictly inside (0, 1), so the exact solution is uL, uR near the ends."""
    lo, hi = (x0 + (uL + uR) / 2 * t,) * 2 if uL > uR else (x0 + uL * t, x0 + uR * t)
    return lo, hi, 0 < lo and hi < 1


def float_study(grids=FLOAT_GRIDS, lam=LAM, t=T) -> list:
    """EMPIRICAL. Each problem in float64 on each grid at dt = float(lam/n) to tend = float(t), and the L1 error
    against the exact cell averages. A grid where PyClaw refuses the fixed dt is reported, then rerun at the
    scalar_riemann certificate's lam_used = t*n/ceil(t*n/lam) (`dt/dx used` says which). `ends` is the largest
    distance of the two boundary cells from uL, uR after any step (0.0: they held uL, uR exactly throughout)."""
    rows = []
    for uL, uR in PROBLEMS:
        prev = None
        for n in grids:
            cert = certificate(n, X0, t, lam, 1)
            row = {"case": f"uL={uL},uR={uR}", "N": n, "certificate": cert["ok"], "why": cert["why"],
                   "waves": waves_inside(uL, uR, X0, t)}
            used = lam
            r = run(uL, uR, n, float(lam / n), float(t), exact=False)
            if r["refused"]:
                row["refused"], used = r["refused"], cert["lam_used"]
                r = run(uL, uR, n, float(used / n), float(t), exact=False)
            u = r["steps"][-1]
            exact = burgers_riemann_averages([Fraction(j, n) for j in range(n + 1)], t, uL, uR, X0)
            l1 = sum(abs(a - float(b)) for a, b in zip(u, exact)) / n
            row.update(lam_used=used, steps=r["status"]["numsteps"], t_final=r["t"], cflmax=float(r["status"]["cflmax"]),
                       ends=max(max(abs(s[0] - float(uL)), abs(s[-1] - float(uR))) for s in r["steps"]), L1=l1,
                       order=None if prev is None or not (prev[0] > 0 and l1 > 0) else math.log2(prev[0] / l1),
                       order_mixes_lam=prev is not None and prev[1] != used)
            row.setdefault("refused", None)
            rows.append(row)
            prev = (l1, used)
    return rows


def table(rows: list) -> str:
    out = ["| problem | N | dt/dx used | steps | t final | max CFL | end cells off by | L1 error | order |",
           "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        used = str(r["lam_used"]) + (" (2/5 refused)" if r["refused"] else "")
        o = "" if r["order"] is None else f"{r['order']:.3f}" + (" (dt/dx differs)" if r["order_mixes_lam"] else "")
        out.append(f"| {r['case']} | {r['N']} | {used} | {r['steps']} | {r['t_final']!r} | {r['cflmax']:.4f} | "
                   f"{r['ends']:.1e} | {r['L1']:.6e} | {o} |")
    return "\n".join(out) + "\n"
