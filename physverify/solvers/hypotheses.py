"""Exact decisions for hypotheses of the cited convergence theorems on one run of a first-order scheme with a
three-point stencil (research/milestone-burgers/CONVERGENCE_SCOPE.md, H7 with H6 at the data, H11, and the parts of
H10 that are arithmetic: where x0 sits on the grid, and the two dependence cones of
research/milestone-burgers/H10_REDUCTION.md; H10: hypothesis wording as cited in [S]; [CM] Theorem 1 (read on page images) has the convergence part, not the rate),
from values a setup reader has already resolved to rationals. Nothing here knows a particular code: solvers/clawpack.py reads
the values, decides whether they are resolved, and says what of the code each step rests on. Trust label: exact
(tested, not proven). Every decision is in Fraction arithmetic; floating-point rounding of the run is not modelled.

Fixed ratio (H7, H6). With a fixed step dt on a uniform grid, lam = dt/dx is fixed. If lam * max|f'(u0)| <= c <= 1
and the scheme is monotone for lam * max|f'(u)| <= c (H5, certified on the spec), one step keeps every value in
[min u0, max u0] (the discrete maximum principle of a monotone scheme in conservation form), so by induction the
same bound holds at every step. That induction is our argument, not a check; `fixed_ratio` decides the inequality
at the data.

Boundary (H11), a discrete domain-of-dependence certificate. Let an update set cell i at step n + 1 from cells
i - 1, i, i + 1 at step n only, by the same floating-point operations at every cell, and leave a cell bit for bit
unchanged when its three inputs are equal. Take the bounded run B on cells 0..M-1 whose ghost cells copy the
nearest interior cell (extrapolation), and the whole-line run W on all integers with W^0 = B^0 on 0..M-1, W^0_i =
B^0_0 for i < 0 and W^0_i = B^0_{M-1} for i >= M. If B^0 is constant on its first `left` cells and on its last
`right` cells, then B^n = W^n on 0..M-1 for every n <= min(left, right). Proof: in W, cells i <= left - 1 - n
still hold B^0_0 at step n (their three inputs at step n - 1 lie at indices <= left - 1 - (n - 1)). Suppose B^n =
W^n on 0..M-1 with n < left. B's left ghost is B^n_0 = W^n_0 = B^0_0 (as 0 <= left - 1 - n), and W^n_{-1} = B^0_0
too, so cell 0 is updated from the same three values in both runs; cells 1..M-2 have the same inputs anyway; the
right end is the mirror image (n < right). So B^{n+1} = W^{n+1} on 0..M-1. Nothing is claimed past min(left, right)
steps: one step later the ghost value may already differ from W's cell.

Boundary (H11) without a count, for Burgers with the Godunov flux and a jump a | b: if a <= 0 or b >= 0 and lam_n *
max(|a|, |b|) <= 1 at every step, the signs of the end cells make the bounded run the whole-line run at every step
(research/milestone-burgers/NOTEBOOK_RUNS_STATEMENT.md, step 3; in Lean, `windowRun_eq_run`). `end_signs` decides the inequalities.

Per-step CFL (H7v), exact on the logged accepted steps. A run's step log holds, for each step the code accepted, its
time step dt_n and s_n = sup|f'| over the hull [min u^n, max u^n] of the values the step read, both exact rationals
of the recorded floats. `per_step_cfl` decides c_n = dt_n/dx * s_n <= c_max and c_n < c_mono at every logged step.
The log also holds s_0* = sup|f'| over the hull [min u^0, max u^0] of the initial cells; `per_step_cfl(..., s0=)`
decides the same bounds for c_n* = dt_n/dx * s_0*. A theorem whose CFL condition takes its speed over the initial
data for all n is checked by the starred form: c_n passing does not imply c_n* passing (s_n < s_0* is possible,
and s_n > s_0* when the max principle fails). Nothing is said about rejected attempts (their result was thrown
away) or about rounding inside a step."""
from __future__ import annotations

import re
from fractions import Fraction
from math import ceil, floor


def fixed_ratio(dt: Fraction, dx: Fraction, max_speed: Fraction, bound: Fraction) -> dict:
    """lam = dt/dx and lam * max_speed <= bound, decided exactly (dt, dx > 0 and bound <= 1 are the caller's)."""
    lam = Fraction(dt) / Fraction(dx)
    courant = lam * Fraction(max_speed)
    return {"holds": courant <= Fraction(bound), "lam": lam, "courant": courant, "bound": Fraction(bound)}


def step_count(t_end: Fraction, dt: Fraction) -> int | None:
    """N = t_end/dt when it is a positive integer (a fixed step reaching t_end exactly), else None."""
    n = Fraction(t_end) / Fraction(dt)
    return int(n) if n.denominator == 1 and n > 0 else None


def riemann_constant_cells(lower: Fraction, upper: Fraction, num_cells: int, x0: Fraction) -> tuple:
    """(left, right): the number of cells of the uniform grid on [lower, upper] that lie wholly at or left of x0,
    and wholly at or right of x0. Cell edges are compared, not centres, so a centre rounded by less than half a
    cell cannot carry a cell across x0: those cells hold the left and the right state whichever way the code
    compares its centres with x0."""
    dx = (Fraction(upper) - Fraction(lower)) / num_cells
    s = (Fraction(x0) - Fraction(lower)) / dx           # x0 in cell widths from the lower edge
    left = min(max(floor(s), 0), num_cells)
    right = min(max(num_cells - ceil(s), 0), num_cells)
    return left, right


def cell_place(lower: Fraction, upper: Fraction, num_cells: int, x0: Fraction, tol: Fraction) -> dict:
    """Where x0 sits on the uniform grid on [lower, upper], decided on the faces lower + k*dx, exactly: 'centre'
    (within tol of the nearest cell centre, checked first), 'outside' (x0 < lower or x0 > upper), 'face' (x0 on a
    face, the two ends included), else 'inside' cell k off its centre, with `share` = the part of cell k between
    x0 and its nearer face, in cell widths (< 1/2: the part a centre comparison puts on the wrong side)."""
    lower, upper, x0 = Fraction(lower), Fraction(upper), Fraction(x0)
    dx = (upper - lower) / num_cells
    s = (x0 - lower) / dx                               # x0 in cell widths from the lower edge
    k = min(max(floor(s), 0), num_cells - 1)            # the cell holding x0, or the end cell nearest it
    gap = abs(x0 - (lower + (k + Fraction(1, 2)) * dx))
    where = "centre" if gap <= tol else "outside" if x0 < lower or x0 > upper else \
        "face" if s.denominator == 1 else "inside"
    return {"where": where, "cell": k, "gap": gap, "share": min(s - k, k + 1 - s) if where == "inside" else None}


def dependence_cones(x0: Fraction, t_end: Fraction, steps: int, dx: Fraction, max_speed: Fraction,
                     lower: Fraction, upper: Fraction) -> dict:
    """The two dependence cones of H10_REDUCTION.md at the end time, as half-widths around x0: the PDE's,
    max|f'| * T, and the scheme's, one cell per step, N * dx (= T/lam), each with whether [x0 - w, x0 + w] lies in
    [lower, upper]."""
    pde, scheme = Fraction(max_speed) * Fraction(t_end), steps * Fraction(dx)
    inside = lambda w: Fraction(lower) <= Fraction(x0) - w and Fraction(x0) + w <= Fraction(upper)
    return {"pde": pde, "scheme": scheme, "pde_inside": inside(pde), "scheme_inside": inside(scheme)}


def family_condition(x0: Fraction, t_end: Fraction, max_speed: Fraction, kappa: Fraction,
                     lower: Fraction, upper: Fraction) -> dict:
    """T * max|u0| / kappa < distance from x0 to the nearer end, strictly (VARIABLE_DT_STATEMENT.md, C3): then a step
    control that aims at Courant number kappa takes fewer steps than there are constant cells on every fine grid."""
    width = Fraction(t_end) * Fraction(max_speed) / Fraction(kappa)
    room = min(Fraction(x0) - Fraction(lower), Fraction(upper) - Fraction(x0))
    return {"holds": width < room, "width": width, "room": room}


def end_signs(left: Fraction, right: Fraction, x0: Fraction, t_end: Fraction, kappa: Fraction,
              lower: Fraction, upper: Fraction) -> dict:
    """Hypotheses (E) and (R) of NOTEBOOK_RUNS_STATEMENT.md's second route, on a Burgers jump `left` | `right` at x0:
    the way through H11 that counts no steps. (E): left <= 0 or right >= 0. (R), for left < right only: kappa < 1 and width =
    T * M * (1 + kappa)/2 < room, strictly, M = max(|left|, |right|), room = the distance from x0 to the right end if
    right = M, to the left end if -left = M, the larger if both. `why` names the first one that fails."""
    left, right, x0, t_end, kappa, lower, upper = map(Fraction, (left, right, x0, t_end, kappa, lower, upper))
    out = {"holds": False, "shock": left > right, "width": None, "room": None, "side": None}
    if left == right or not lower < x0 < upper:
        return {**out, "why": "the argument is for a jump inside the window"}
    if left > 0 > right:
        return {**out, "why": f"a = {left} > 0 > b = {right}: neither a <= 0 nor b >= 0"}
    if left > right:
        return {**out, "holds": True, "why": ""}
    top = max(abs(left), abs(right))
    room, side = max([(upper - x0, "right")] * (right == top) + [(x0 - lower, "left")] * (-left == top))
    out.update(width=t_end * top * (1 + kappa) / 2, room=room, side=side)
    if kappa >= 1:
        return {**out, "why": f"a < b needs cfl_desired < 1, and it is {kappa}"}
    if out["width"] >= room:
        return {**out, "why": f"a < b needs T * max|u0| * (1 + cfl_desired)/2 = {out['width']} (about "
                              f"{float(out['width']):.6g}) < {room}, the distance from the jump to the {side} end"}
    return {**out, "holds": True, "why": ""}


_LINEAR = re.compile(r"(?:([-+]?\d+(?:/\d+)?)\*)?u")


def flux_speed(flux: str):
    """(speed, reason) for the PDE flux written as in a spec's system.pde.flux: speed(values) = sup|f'| over the
    hull [min u, max u] of `values` (Fractions), exactly, for Burgers ('u^2/2') and linear advection ('a*u' with a
    rational a, or 'u'); (None, reason) for any other flux, whose sup is not decided here."""
    text = flux.replace(" ", "")
    if text == "u^2/2":
        # f'(u) = u, and |u| is convex, so its sup over the hull [min u, max u] is taken at an end:
        # max(|min u|, |max u|), which is max_i |u_i| exactly.
        return (lambda values: max(abs(v) for v in values)), None
    m = _LINEAR.fullmatch(text)
    if m:
        a = abs(Fraction(m.group(1) or 1))
        return (lambda values: a), None          # f' = a everywhere
    return None, f"not decided: no exact sup|f'| for the flux {flux!r} (only Burgers u^2/2 and linear advection)"


def per_step_cfl(steps: list, dx: Fraction, c_max: Fraction, c_mono: Fraction, s0: Fraction | None = None) -> dict:
    """The per-step CFL check on a step log: `steps` = [(dt_n, s_n)] for the accepted steps in order, dx the cell
    width, c_max the code's own acceptance bound, c_mono the bound below which the scheme is monotone (H5's range).
    Holds iff every c_n = dt_n/dx * s_n satisfies c_n <= c_max and c_n < c_mono (strictly). Returns k_minus = min
    dt_n, k_plus = max dt_n, max_c = max c_n, eps = c_mono - max_c and, when it fails, the first failing step as
    `witness` (n counted from 0). Every input must be a Fraction (TypeError otherwise): no float enters.
    With `s0` (the initial-hull speed s_0* = sup|f'| over [min u^0, max u^0]), every s_n is replaced by s0: the
    check is then on c_n* = dt_n/dx * s_0*, the form whose speed is fixed by the initial data for all n."""
    if s0 is not None:
        steps = [(dt, s0) for dt, _ in steps]
    for x in (dx, c_max, c_mono, *([] if s0 is None else [s0]), *(v for st in steps for v in st)):
        if type(x) is not Fraction:
            raise TypeError(f"per_step_cfl takes Fractions only, got {type(x).__name__} {x!r}")
    if not steps:
        return {"holds": None, "why": "no accepted step logged", "accepted": 0}
    witness, cs = None, []
    for n, (dt, s) in enumerate(steps):
        c = dt / dx * s
        cs.append(c)
        if witness is None and not (c <= c_max and c < c_mono):
            witness = {"n": n, "dt": dt, "s": s, "c": c, "c_max": c_max, "c_mono": c_mono,
                       "fails": f"c_n > c_max = {c_max}" if c > c_max else f"c_n >= c_mono = {c_mono}"}
    dts = [dt for dt, _ in steps]
    out = {"holds": witness is None, "k_minus": min(dts), "k_plus": max(dts), "max_c": max(cs),
           "eps": c_mono - max(cs), "accepted": len(steps), "witness": witness}
    assert all(type(out[k]) is Fraction for k in ("k_minus", "k_plus", "max_c", "eps"))
    return out


def dependence_certificate(steps: int, left: int, right: int, constant: bool) -> dict:
    """The boundary certificate of the module docstring: CERTIFIED when the data are constant or steps <= left
    and steps <= right (cells, see riemann_constant_cells), else not certified; the numbers either way."""
    ok = constant or (steps <= left and steps <= right)
    why = "the initial data are constant" if constant else (
        f"N = {steps} steps <= {left} constant cells at the lower boundary and <= {right} at the upper" if ok else
        f"N = {steps} steps > " + " and ".join(
            f"{k} constant cells at the {side} boundary" for k, side in ((left, "lower"), (right, "upper"))
            if steps > k))
    return {"certified": ok, "steps": steps, "left": left, "right": right, "why": why}
