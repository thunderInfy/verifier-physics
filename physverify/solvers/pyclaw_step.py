"""PyClaw's own classic 1D step, run on exact rationals and compared with the spec's Godunov update. Trust label:
exact (tested, not proven) for `exact_cases` and `spec_steps`; `float_study` is EMPIRICAL.

What runs. The pinned vendored files pyclaw/solver.py (Solver: evolve_to_time, get_dt, the boundary fill),
pyclaw/classic/solver.py (ClawSolver1D: step, setup, the `kernel_language == "Python"` branch of
step_hyperbolic), pyclaw/state.py (State), pyclaw/cfl.py (CFL, the Courant-number holder), pyclaw/limiters/tvd.py
(imported by the classic solver) and riemann/burgers_1D_py.py are executed from their text, checked against
PINS.json, without any edit. We call
`ClawSolver1D.evolve_to_time` as a PyClaw script would, with the Python kernel, a fixed dt and zero-order
extrapolation (BC.extrap) at both ends, so the step is PyClaw's: the Riemann solve over every interface of qbc, the
two fluctuation updates, the CFL number and its check, and PyClaw's own time bookkeeping. Order 1 by default (all of
`exact_cases`); `run(order=2, limiters=...)` also runs the `order == 2` branch, the second-order correction fluxes
with tvd.limit's wave limiter (tests/test_pyclaw_order2_exact.py checks it exactly against our own transcription
for limiters none, minmod and MC).

Exact values. In `exact_cases` every cell value, dt, dx and the time are `Exact`, a Fraction whose arithmetic with
a float lifts the float to its exact binary value (Fraction alone would turn the result into a float). The float
constants the run combines with exact values are 0.5, 0.0, 1e-10, 1e-5 and 1e-14 (compared with: 1.0, the CFL
limit, and the status's +-inf), at order 2 also 1.0, 2.0, the limiter's 0.0/1.0 masks and float64's smallest
normal (numpy.ma's domain test), so the run is the real-number value of the operations the float64 code rounds. After every step each cell must still be an
`Exact`, so no value went through a float. float() of an `Exact` raises except at one line: PyClaw's debug message
in evolve_to_time ("Step %i  CFL = %f ...", formatted before the logger sees it), whose string goes to an
unconfigured logger and is never read back.

Stand-ins: what replaces the PyClaw files that are not vendored, each with what it supplies and why it changes no
computed value. The vendored code imports them by name through an import table (nothing goes into sys.modules).
- numpy (exact run only): `empty`, `zeros` and `ones` are clawpack._exact_alloc (object arrays instead of float64,
  as in clawpack.py's flux link), here also taking `order="C"|"F"`, the memory layout, which no value depends on;
  `zeros` and `ones` hold the ints 0 and 1, the values the float arrays hold. `array`, `min`, `max`, `rollaxis`,
  `inf`, `abs`, `sum`, `square`, `minimum`, `maximum` and `ma` (numpy.ma) are numpy's own; on object arrays they
  apply Python's operators and comparisons to the Exact values. The float run gets numpy itself. The import table
  also answers `numpy._core._methods` with numpy's own module: numpy's C code imports it lazily the first time
  ndarray.any() runs (order 2: `(limiter > 0).any()`), and that import goes through the calling frame's
  __import__, which in a vendored file is the table's.
  Order 2 (tvd.limit), checked in tests/test_pyclaw_order2_exact.py with numpy 2.5.5: r = (upwind wave . wave) /
  |wave|^2 is numpy.ma's in-place division, which masks the entries where |numerator| * tiny >= |denominator|
  (tiny = float64's smallest normal, lifted exactly), divides by 1 there and fills them with the int 0. Exactly,
  that is the float test without its rounding; on our data the masked entries are those with a zero wave (the
  Fraction transcription in that test sets theta = 0 exactly there and agrees cell for cell). A masked r meets
  float constants inside the limiter (MC: (1.0 + 0)/2.0 and 2.0*0), which are exact in binary, and the limited
  wave keeps a zero wave zero (wave * wave_zero_mask, the 0.0/1.0 float masks lifted exactly), so no value
  depends on them.
- clawpack.riemann.static: the tables num_eqn, num_waves, fwave for "burgers_1D". num_eqn and num_waves are the
  values the vendored Riemann file defines (1, 1); fwave=False is the static table's entry for this solver, and it
  is read only at order 2.
- clawpack.pyclaw (the `claw_package`): `CFL` is the vendored pyclaw/cfl.py class itself; `geometry.Patch` and
  `geometry.Domain` are the classes State.__init__ tests its first argument against.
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
CFL_FILE = "pyclaw/cfl.py"
CASE_GRIDS, CASE_STEPS, LAM, X0 = (10, 20), 5, Fraction(2, 5), Fraction(1, 2)
# Float study: T*N/LAM = 5N/8 steps, a whole number for N divisible by 8; cells of width 1/N on [LO, LO + LENGTH],
# N cells each side of X0, more than the 5N/8 + 1 the boundary certificate asks for.
FLOAT_GRIDS, T, LO, LENGTH = (80, 160, 320, 640, 1280, 2560, 5120), Fraction(1, 4), Fraction(-1, 2), 2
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
    return _exec_source(vendored_source(rel), rel, table, name)


def _exec_source(source: str, rel: str, table: dict, name: str):
    """Execute the caller's already pin-checked text with the same restricted imports."""
    def importer(mod, globals=None, locals=None, fromlist=(), level=0):
        if level == 0 and mod in table:
            return table[mod]
        raise ImportError(f"vendored {rel} imports {mod!r}, which the bridge does not supply")
    env = dict(vars(builtins), __import__=importer)
    ns = {"__name__": name, "__builtins__": env}
    exec(compile(source, str(VENDOR / rel), "exec"), ns)
    return types.SimpleNamespace(**ns)


def _ordered(make):
    def alloc(shape, order="C"):
        if order not in ("C", "F"):
            raise ValueError(f"order={order!r}")
        return _exact_alloc(make)(shape)
    return alloc


def pyclaw(exact: bool) -> dict:
    """The vendored classic solver, base solver, State and BC, executed against the stand-ins listed above."""
    np_ = numpy if not exact else types.SimpleNamespace(empty=_ordered(numpy.empty), zeros=_ordered(numpy.zeros),
        ones=_ordered(numpy.ones), **{k: getattr(numpy, k) for k in ("array", "min", "max", "rollaxis", "inf", "abs",
                                                                   "sum", "square", "minimum", "maximum", "ma")})
    rp = vendored_burgers(True) if exact else load_function(vendored_source(BURGERS), False)
    g = rp.__globals__
    static = types.SimpleNamespace(num_eqn={"burgers_1D": g["num_eqn"]}, num_waves={"burgers_1D": g["num_waves"]},
                                   fwave={"burgers_1D": False})
    pkg = types.SimpleNamespace(geometry=types.SimpleNamespace(Patch=types.SimpleNamespace,
                                                               Domain=types.SimpleNamespace))

    def no_reload(m):
        raise RuntimeError("importlib.reload is used by the Fortran path only")
    table = {"numpy": np_, "logging": logging, "sys": types.SimpleNamespace(modules={"clawpack.pyclaw": pkg}),
             "inspect": types.SimpleNamespace(), "clawpack": types.SimpleNamespace(
                 riemann=types.SimpleNamespace(static=static), pyclaw=pkg), "clawpack.pyclaw": pkg,
             "clawpack.pyclaw.util": types.SimpleNamespace(add_parent_doc=lambda cls: ""),
             "importlib": types.SimpleNamespace(reload=no_reload), "numpy._core._methods": numpy._core._methods}
    pkg.CFL = _exec(CFL_FILE, {}, "clawpack.pyclaw.cfl").CFL
    table["clawpack.pyclaw.limiters"] = types.SimpleNamespace(tvd=_exec(TVD, table, "clawpack.pyclaw.limiters.tvd"))
    base = table["clawpack.pyclaw.solver"] = _exec(BASE, table, "clawpack.pyclaw.solver")
    classic = _exec(CLASSIC, table, "clawpack.pyclaw.classic.solver")
    state = _exec(STATE, table, "clawpack.pyclaw.state")
    return {"ClawSolver1D": classic.ClawSolver1D, "BC": base.BC, "State": state.State, "rp": rp, "CFL": pkg.CFL}


def run(uL, uR, n: int, dt, tend, efix: bool = True, exact: bool = True, x0=X0, lo=Fraction(0), length=1,
        keep_steps: bool = True, order: int = 1, limiters=1) -> dict:
    """evolve_to_time(tend) of the vendored ClawSolver1D (`order` 1 or 2, Python kernel, fixed dt, BC.extrap at both
    ends, burgers_1D with problem_data efix) on [lo, lo + length] with dx = 1/n (length*n cells), from u = uL in the
    cells i with lo + i/n < x0, uR elsewhere. `limiters` is solver.limiters, read only at order 2 (tvd.limit's
    numbering; the default 1 is minmod, PyClaw's default; 0 is no limiting). In the exact run, limiters 0 (none),
    1 (minmod) and 4 (MC) are checked (tests/test_pyclaw_order2_exact.py); a limiter that needs a numpy function the
    stand-in lacks raises AttributeError, and one whose result leaves exact arithmetic raises TypeError below.
    Returns the cells after every step (`steps`, recorded by a before_step hook and once at the end; with
    keep_steps=False only the final cells, plus `ends`, the two boundary cells after every step), PyClaw's status
    and final time. Anything evolve_to_time raises propagates (e.g. PyClaw's refusal of a fixed dt that does not
    divide tend). Any order other than 1 or 2 is refused: the Python kernel would run it as order 1."""
    if type(order) is not int or order not in (1, 2):
        raise ValueError(f"order {order!r}: PyClaw's Python kernel runs order 1 or 2")
    P = pyclaw(exact)
    num = Exact if exact else float
    dx = Exact(1, n) if exact else float(Fraction(1, n))
    cells, k0 = Fraction(length) * n, (x0 - lo) * n
    if cells.denominator != 1:
        raise ValueError(f"length*n = {cells} is not a whole number of cells")
    cells = int(cells)
    grid = types.SimpleNamespace(num_cells=[cells], delta=[dx], dimensions=["x"], on_lower_boundary=[True],
                                 on_upper_boundary=[True], gauges=[])
    solver = P["ClawSolver1D"](riemann_solver=P["rp"], claw_package="clawpack.pyclaw")
    solver.kernel_language, solver.order, solver.dt_variable = "Python", order, False
    solver.limiters = limiters
    solver.dt_initial = solver.dt = dt
    solver.bc_lower[0] = solver.bc_upper[0] = P["BC"].extrap
    state = P["State"](types.SimpleNamespace(num_dim=1, grid=grid), solver.num_eqn)
    state.problem_data["efix"] = efix
    state.q[0, :] = [num(uL) if i < k0 else num(uR) for i in range(cells)]
    solution = types.SimpleNamespace(state=state, states=[state], t=state.t, num_aux=state.num_aux)
    seen = []
    solver.before_step = lambda s, st: seen.append(list(st.q[0]) if keep_steps else (st.q[0, 0], st.q[0, -1]))
    solver.evolve_to_time(solution, tend)
    final = list(state.q[0])
    steps, ends = (seen[1:] + [final], None) if keep_steps else ([final], seen[1:] + [(final[0], final[-1])])
    if exact and any(type(v) is not Exact for row in steps for v in row):
        raise TypeError("a cell left exact arithmetic")
    return {"steps": steps, "ends": ends, "t": solution.t, "status": dict(solver.status)}


def _limiter_number(config: dict) -> tuple:
    """(number, how) for the setup's solver.limiters, read with clawpack.py's readers: an int as written, or a name
    resolved to its number in the vendored tvd.py (pyclaw_defaults()["tvd"]); unset is PyClaw's default (minmod); a
    one-item list is that item. The number must be 0 (no limiting) or one of tvd.py's named limiters. (None, why)
    for anything else: unresolved, a longer list, an unknown name or number."""
    from . import clawpack as K
    st, lim, how = K._effective(config, "limiters")
    one = lim[0] if isinstance(lim, list) and len(lim) == 1 else lim
    tvd = K.pyclaw_defaults()["tvd"]
    num = one if type(one) is int else tvd.get(K._dotted_tail(one, "tvd")) if st == "ok" else None
    if st == "ok" and num in (0, *tvd.values()):
        return num, f"{one!r} = {num} ({how})"
    return None, f"{one!r} ({how}); needs 0 or one of tvd.py's named limiters"


def step_log_params(config: dict, order: int = 1) -> tuple:
    """(params, reasons): what `logged_run` needs, read from a read_setup configuration (clawpack.py's own readers
    and PyClaw's defaults), with a reason for each thing not resolved or outside what logged_run runs: PyClaw's
    ClawSolver1D at `order` (1 by default: a setup at any other order is refused) with the Python kernel and
    burgers_1D_py, BC.extrap at both ends, no before_step, step_source or capacity index, Riemann data on a resolved
    grid, efix resolved, tfinal with output style 1. At order 2 also the limiter, resolved to one number: 0 (none)
    or one of tvd.py's named limiters (unset: PyClaw's minmod; a one-item list is that item); at order 1 it is not
    read (the step reads it only under order == 2) and params carry minmod, PyClaw's default."""
    from . import clawpack as K
    reasons = []
    st, cls, how = K._effective(config, "solver")
    if not (st == "ok" and isinstance(cls, dict) and cls["name"].startswith("clawpack.")
            and cls["name"].endswith(".ClawSolver1D")):
        reasons.append(f"solver: {how}; only PyClaw's ClawSolver1D is run")
    for field, want in (("order", order), ("kernel_language", "Python"), ("before_step", None),
                        ("step_source", None), ("index_capa", -1)):
        st, v, how = K._effective(config, field)
        if not (st == "ok" and v == want and not isinstance(v, bool)):
            reasons.append(f"{field}: {v!r} ({how}); the logged run needs {want!r}")
    st, rs, how = K._effective(config, "riemann_solver")
    if not (st == "ok" and K._riemann_name(rs) == "burgers_1D_py"):
        reasons.append(f"riemann_solver: {how}; only burgers_1D_py is run")
    reasons += [f"{side}: {K._bc_name(config, side)}; the logged run needs extrap (ghost cells copy the end cells)"
                for side in ("bc_lower", "bc_upper") if K._bc_name(config, side) != "extrap"]
    (est, efix, ehow), (vst, variable, vhow) = K.efix_value(config), K._variable(config)
    lim, lwhy = _limiter_number(config)
    reasons += [w for ok, w in ((est == "ok", f"efix: {ehow}"), (vst == "ok", f"dt_variable: {vhow}"),
                                (order == 1 or lim is not None, f"limiters: {lwhy}")) if not ok]
    got = {f: K._effective(config, f) for f in ("dt_initial", "dt_max", "cfl_max", "cfl_desired")}
    nums = {f: float(v) for f, (st, v, _) in got.items() if st == "ok" and K._exact(v) is not None and K._exact(v) > 0}
    reasons += [f"{f}: {v!r} ({how})" for f, (st, v, how) in got.items() if f not in nums]
    t_end, why = K._end_time(config)
    k, kwhy = K._outputs(config)
    reasons += [w for w in (why, kwhy) if w]
    g, q = config.get("grid", {"status": "unset"}), config.get("q0", {"status": "unset"})
    reasons += [f"{name}: {e.get('why', 'not read')}" for name, e in (("grid", g), ("initial data", q))
                if e["status"] != "set"]
    if reasons:
        return None, reasons
    return {"lower": g["value"]["lower"], "upper": g["value"]["upper"], "num_cells": g["value"]["num_cells"],
            "x0": q["value"]["x0"], "left": q["value"]["left"], "right": q["value"]["right"], "efix": efix,
            "t_end": t_end, "outputs": k, "dt_variable": variable, "order": order, "limiters": lim if order == 2 else 1,
            **nums}, []


def logged_run(p: dict, flux: str = "u^2/2", keep_cells: bool = False) -> dict:
    """PyClaw's run of a Riemann problem in float64 (the vendored ClawSolver1D, Python kernel, BC.extrap, burgers_1D
    with problem_data efix; p["order"] 1 or 2 and p["limiters"], defaults 1 and minmod), with the step log of
    hypotheses.per_step_cfl. `p` is step_log_params' dict. What is ours and assumed, beyond the stand-ins of the module docstring:
    - The Controller (upstream controller.py, not vendored): output style 1 evolves to each of
      numpy.linspace(0, t_end, outputs + 1)[1:] in turn, starting from dt = dt_initial.
    - The cells: dx = (upper - lower)/num_cells in float, as PyClaw's Dimension; cell k holds `left` when its centre
      lower + (k + 1/2) dx is below x0 and `right` when above. A float centre is within dx/4 of that exact value,
      so a run whose x0 lies within dx/4 of a centre is refused (whether that cell is left or right depends on <=
      or <, which the reader does not keep).
    The log. PyClaw's evolve_to_time calls before_step before each attempt and write_gauge_values only after it
    accepted the step (pyclaw/solver.py:614-636). Fixed-step rejection raises. Adaptive rejection restores q and t
    and consumes an attempt. PyClaw can return short after exhausting attempts because its final check counts
    accepts. Even a fixed dt can be clipped at an output, changing the time PyClaw reports. `complete` requires
    solution.t to equal every binary64 target on return. `missed_outputs` records each mismatch in output order.
    We record the cells at each before_step call (u^n, the values the attempt reads; the ghost cells copy the end
    cells under extrap, so the hull is the same) and, at each write_gauge_values call, append (dt_n, s_n): dt_n =
    Fraction(solver.dt), the dt of the step just accepted (get_dt sets it at the start of the step,
    classic/solver.py:123, and nothing changes it before the accept), and s_n = sup|f'| over the hull of u^n,
    in Fraction arithmetic on the float cell values (hypotheses.flux_speed). Attempts minus accepted steps =
    rejected. Nothing of the dt proposal is logged. `s0` is the initial-hull speed s_0* = sup|f'| over [min u^0,
    max u^0], u^0 the cells as set before the first step (for Burgers and linear advection it equals sup|f'| over
    |u| <= max|u^0|, the set a CFL condition stated over ||u^0||_inf ranges over). With keep_cells=True also
    `cells`, u^n of each accepted step (the before_step record of the attempt that was accepted, as Fractions of the
    floats), and `final`, the cells after the last step; the log is the same either way."""
    from . import hypotheses as H
    speed, why = H.flux_speed(flux)
    if speed is None or p.get("order", 1) not in (1, 2):
        raise ValueError(why if speed is None else f"order {p['order']!r}: PyClaw's Python kernel runs order 1 or 2")
    lower, upper, cells = Fraction(p["lower"]), Fraction(p["upper"]), p["num_cells"]
    dx_exact = (upper - lower) / cells
    place = H.cell_place(lower, upper, cells, Fraction(p["x0"]), dx_exact / 4)
    if place["where"] == "centre":
        raise ValueError(f"x0 = {p['x0']} lies within dx/4 of the centre of cell {place['cell']}")
    P = pyclaw(False)
    dx = (float(upper) - float(lower)) / cells
    grid = types.SimpleNamespace(num_cells=[cells], delta=[dx], dimensions=["x"], on_lower_boundary=[True],
                                 on_upper_boundary=[True], gauges=[])
    solver = P["ClawSolver1D"](riemann_solver=P["rp"], claw_package="clawpack.pyclaw")
    solver.kernel_language, solver.order, solver.limiters = "Python", p.get("order", 1), p.get("limiters", 1)
    solver.dt_variable, solver.cfl_max, solver.cfl_desired = p["dt_variable"], p["cfl_max"], p["cfl_desired"]
    solver.dt_max = p["dt_max"]
    solver.dt_initial = solver.dt = p["dt_initial"]
    solver.bc_lower[0] = solver.bc_upper[0] = P["BC"].extrap
    state = P["State"](types.SimpleNamespace(num_dim=1, grid=grid), solver.num_eqn)
    state.problem_data["efix"] = p["efix"]
    x0 = Fraction(p["x0"])
    state.q[0, :] = [float(p["left"]) if lower + (k + Fraction(1, 2)) * dx_exact < x0 else float(p["right"])
                     for k in range(cells)]
    solution = types.SimpleNamespace(state=state, states=[state], t=state.t, num_aux=state.num_aux)
    seen, log, attempts = [None], [], [0]

    def before(s, st):
        attempts[0] += 1
        seen[0] = [Fraction(float(v)) for v in st.q[0]]

    def accepted(sol, _write=solver.write_gauge_values):
        log.append((Fraction(float(solver.dt)), speed(seen[0])))
        if keep_cells:
            kept.append(seen[0])
        return _write(sol)
    solver.before_step, solver.write_gauge_values, kept = before, accepted, []
    s0 = speed([Fraction(float(v)) for v in state.q[0]])
    missed = []
    targets = numpy.linspace(0.0, float(p["t_end"]), p["outputs"] + 1)[1:]
    for i, target in enumerate(map(float, targets), 1):
        solver.evolve_to_time(solution, target)
        if solution.t != target:
            missed.append({"output": i, "target": target, "returned": float(solution.t)})
    out = {"log": log, "dx": Fraction(dx), "s0": s0, "accepted": len(log), "rejected": attempts[0] - len(log),
           "t": solution.t, "status": dict(solver.status), "complete": not missed, "missed_outputs": missed}
    if missed:
        first = missed[0]
        out["incomplete_reason"] = (f"incomplete evolution at output {first['output']} (target {first['target']!r}, "
                                    f"returned {first['returned']!r}). Evidence covers only logged accepted steps")
    if keep_cells:
        out.update(cells=kept, final=[Fraction(float(v)) for v in state.q[0]])
    return out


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


def waves_inside(uL, uR, x0=X0, t=T, lo=0, hi=1) -> tuple:
    """(a, b, inside): the exact extent at time t of the entropy solution's non-constant part (shock position, or
    the fan's edges), and whether it lies strictly inside (lo, hi), so the exact solution is uL, uR near the ends."""
    a, b = (x0 + (uL + uR) / 2 * t,) * 2 if uL > uR else (x0 + uL * t, x0 + uR * t)
    return a, b, lo < a and b < hi


def boundary_certificate(n: int, t=T, lam=LAM, x0=X0, lo=LO, length=LENGTH) -> dict:
    """scalar_riemann.certificate for cells of width 1/n on [lo, lo + length]. That certificate is written for
    [0, 1] with dx = 1/n' and uses only counts: the cells left and right of x0, and steps = ceil(t*n'/lam), against
    the reach r*steps of a radius-r update. Our grid has the same counts as its grid with n' = length*n,
    x0' = (x0 - lo)/length and t' = t/length (our problem scaled by 1/length in x and in t, which keeps dt/dx):
    (x0 - lo)*n cells left, (lo + length - x0)*n right, ceil(t*n/lam) steps. So its `ok` is the condition on our
    grid. r = 1: PyClaw's order-1 step changes a cell by the fluctuations at its two faces, each computed from the
    two cells beside that face, and with BC.extrap the ghost next to an end cell is a copy of it."""
    return certificate(int(Fraction(length) * n), (x0 - lo) / length, t / length, lam, 1)


def float_study(grids=FLOAT_GRIDS, lam=LAM, t=T, lo=LO, length=LENGTH) -> list:
    """EMPIRICAL. Each problem in float64 on each grid (cells of width 1/n on [lo, lo + length]) at dt = float(lam/n)
    to tend = float(t), and the L1 error sum |u_i - a_i| / n against the exact cell averages a_i on the same cells.
    t*n/lam must be a whole number of steps (else ValueError; PyClaw would refuse the fixed dt). `certificate` is
    boundary_certificate's verdict: when True, this bounded run equals the whole-line run cell for cell. `ends` is
    the largest distance of the two boundary cells from uL, uR after any step (0.0: they held uL, uR exactly)."""
    rows = []
    for uL, uR in PROBLEMS:
        prev = None
        for n in grids:
            if (t * n / lam).denominator != 1:
                raise ValueError(f"t*N/(dt/dx) = {t * n / lam} steps at N = {n} is not a whole number")
            cert = boundary_certificate(n, t, lam, X0, lo, length)
            r = run(uL, uR, n, float(lam / n), float(t), exact=False, lo=lo, length=length, keep_steps=False)
            u = r["steps"][-1]
            exact = burgers_riemann_averages([lo + Fraction(j, n) for j in range(len(u) + 1)], t, uL, uR, X0)
            l1 = sum(abs(a - float(b)) for a, b in zip(u, exact)) / n
            rows.append({"case": f"uL={uL},uR={uR}", "N": n, "cells": len(u), "certificate": cert["ok"],
                         "why": cert["why"], "cert_steps": cert["steps"], "reach": cert["reach"],
                         "side": min(cert["left"], cert["right"]), "waves": waves_inside(uL, uR, X0, t, lo, lo + length),
                         "steps": r["status"]["numsteps"], "t_final": r["t"], "cflmax": float(r["status"]["cflmax"]),
                         "ends": max(max(abs(a - float(uL)), abs(b - float(uR))) for a, b in r["ends"]), "L1": l1,
                         "order": None if prev is None or not (prev > 0 and l1 > 0) else math.log2(prev / l1)})
            prev = l1
    return rows


def table(rows: list) -> str:
    out = ["| problem | N | cells | steps | t final | max CFL | certificate (reach < cells each side) | "
           "end cells off by | L1 error | order |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        o = "" if r["order"] is None else f"{r['order']:.3f}"
        c = f"yes ({r['reach']} < {r['side']})" if r["certificate"] else f"NO ({r['why']})"
        out.append(f"| {r['case']} | {r['N']} | {r['cells']} | {r['steps']} | {r['t_final']!r} | {r['cflmax']:.4f} | "
                   f"{c} | {r['ends']:.1e} | {r['L1']:.6e} | {o} |")
    return "\n".join(out) + "\n"
