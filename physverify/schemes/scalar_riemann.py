"""Scalar Burgers Riemann problems through the shock: exact cell averages of the entropy solution.

For u_t + (u^2/2)_x = 0 with u = uL for x < x0 and u = uR for x > x0 at t = 0, the entropy solution is
- uL > uR: a shock at the Rankine-Hugoniot speed s = (uL + uR)/2;
- uL < uR: the centred rarefaction u = (x - x0)/t on [x0 + uL t, x0 + uR t], constant outside;
- uL = uR: the constant.
It is piecewise constant and piecewise linear in x, so its integral over a cell has a closed form. Fed Fractions,
`burgers_riemann_averages` is exact.

`study` is the scalar `riemann_l1` check (systems.riemann_studies is the shallow-water one, and the pattern): the
spec's update, built and evaluated as in convergence.combined, runs on Riemann data at fixed dt/dx on [0, 1] with
transmissive boundaries, and its L1 error at T against these exact cell averages decides the row as
systems._l1_verdict does. Before each run a certificate in exact arithmetic says that the run equals the
whole-line run (`certificate`); after it, the two boundary cells must hold the far-field values exactly.
"""

from __future__ import annotations

import math
from fractions import Fraction

import numpy as np

from ..defined import denominators
from ..expr import parse, variables as expr_variables
from . import checks, poly as P
from .convergence import (EMPIRICAL, NOT_REFUTED, REFUTED_EMPIRICALLY, UNKNOWN, UndefinedState, evaluator,
                          transmissive, unknown_row)


def burgers_riemann_primitive(x, t, uL, uR, x0=0):
    """A primitive G(x) of the entropy solution u(., t) in x: G' = u and G is continuous, so
    G(b) - G(a) is the integral of u(., t) over [a, b]. Closed form on each piece."""
    xi = x - x0
    if t == 0 or uL == uR:
        return uL * xi if xi <= 0 else uR * xi
    if uL > uR:
        p = (uL + uR) / 2 * t                    # the shock's displacement
        return uL * xi if xi <= p else uL * p + uR * (xi - p)
    a, b = uL * t, uR * t                         # the fan's edges, relative to x0
    if xi <= a:
        return uL * xi
    if xi <= b:
        return uL * a + (xi * xi - a * a) / (2 * t)
    return uL * a + (b * b - a * a) / (2 * t) + uR * (xi - b)


def burgers_riemann_averages(edges, t, uL, uR, x0=0) -> list:
    """The exact cell average of the entropy solution at time t >= 0 over each cell [edges[j], edges[j+1]]
    (edges increasing, any spacing): (G(edges[j+1]) - G(edges[j])) / (edges[j+1] - edges[j]) with G the closed-form
    primitive above. No point values, no quadrature: with Fraction inputs the averages are exact rationals."""
    if t < 0:
        raise ValueError("t must be >= 0")
    G = [burgers_riemann_primitive(x, t, uL, uR, x0) for x in edges]
    return [(G[j + 1] - G[j]) / (edges[j + 1] - edges[j]) for j in range(len(edges) - 1)]


# ---------------------------------------------------------------- the riemann_l1 study (numpy floats; evidence, not proof)

ORDER = 0.3
GRIDS = (100, 200, 400, 800)
LAMS = ("2/5", "37/100")
LABEL = ("scalar Burgers Riemann problem on [0, 1], jump at the cell interface x0, transmissive (constant-extrapolation) "
         "boundaries, fixed dt/dx; L1 error at T against the exact cell averages of the entropy solution (shock or "
         "centred rarefaction, closed form in exact rationals)")


def _not_burgers(spec: dict) -> str | None:
    """None when the PDE flux is Burgers' u^2/2, defined at every state; else why the study cannot run."""
    try:
        same = not P.add(P.from_expr(checks.pde_flux(spec)), P.from_expr(parse("u^2/2")), -1)
    except P.Undecided:                       # a flux outside the polynomial fragment is not u^2/2
        same = False
    if not same:
        return "the exact entropy solution is implemented for Burgers' flux u^2/2 only"
    dens = denominators(checks.pde_flux(spec))
    if dens:                                  # (u^2/2)*(u/u) normalises to u^2/2 and has no value at u = 0
        return f"the exact solution is for u^2/2 defined at every state; this flux divides by {', '.join(dens)}"
    return None


def radius(H) -> int:
    """How many cells information moves per step: the largest |k| of a u_{i+k} the update reads."""
    return max((abs(checks.OFFSET5[v]) for v in expr_variables(H) if v in checks.OFFSET5), default=0)


def certificate(n: int, x0: Fraction, T: Fraction, lam: Fraction, r: int) -> dict:
    """Exact certificate that the run on [0, 1] with transmissive boundaries equals the whole-line run.

    With steps = ceil(T*n/lam) and an update of radius r, cell i after k steps of the whole-line run depends only
    on the data in cells i - r*k, ..., i + r*k. If at least r*steps + 1 cells on each side of x0 hold the far-field
    value, then at every step k <= steps the boundary cells and the whole-line cells just outside the domain still
    hold uL (left) and uR (right). A transmissive ghost copies the boundary cell, so it holds exactly what the
    whole-line run has there, and by induction on k the two runs agree cell for cell, bit for bit, up to T.
    `ok` is that condition; `why` says what fails."""
    k = x0 * n
    out = {"N": n, "ok": False, "why": ""}
    if k.denominator != 1 or not 0 < k < n:
        out["why"] = f"x0 = {x0} is not an interior cell interface at N = {n}"
        return out
    steps = math.ceil(T * n / lam)
    left, right = int(k), n - int(k)
    out.update(steps=steps, lam_used=T * n / steps, reach=r * steps, left=left, right=right)
    out["ok"] = min(left, right) >= r * steps + 1
    if not out["ok"]:
        out["why"] = (f"at N = {n}, {steps} steps of a radius-{r} update can carry the jump {r * steps} cells, and "
                      f"only {left} cells lie left and {right} right of x0: a boundary would be reached")
    return out


def run(H, uL: Fraction, uR: Fraction, x0: Fraction, T: Fraction, cert: dict) -> dict:
    """The spec's update from the Riemann data to T on the certificate's grid, and its L1 error against the exact
    cell averages. `ends_exact`: both boundary cells still hold uL and uR exactly (the certificate says they must)."""
    f, n, steps = evaluator(H), cert["N"], cert["steps"]
    lam = float(cert["lam_used"])
    u = np.where(np.arange(n) < int(x0 * n), float(uL), float(uR))
    cfl, finite = 0.0, True
    with np.errstate(all="ignore"):
        for _ in range(steps):
            cfl = max(cfl, lam * float(np.max(np.abs(u))))      # lam*max|f'(u)|, f'(u) = u
            u = np.broadcast_to(f(transmissive(u).with_lam(lam)), u.shape).astype(float)
            if not np.all(np.isfinite(u)):                     # stop: a NaN tells nothing about the limit
                finite = False
                break
    exact = np.array([float(v) for v in burgers_riemann_averages([Fraction(j, n) for j in range(n + 1)], T, uL, uR, x0)])
    return {"N": n, "steps": steps, "lam_used": cert["lam_used"], "cfl": cfl, "finite": finite, "u": u,
            "L1": float(np.sum(np.abs(u - exact)) / n) if finite else float("nan"),
            "ends_exact": finite and u[0] == float(uL) and u[-1] == float(uR)}


def _l1_verdict(rows: list) -> tuple[str, str]:
    """systems._l1_verdict's rule on the last two grids: falling at observed order >= ORDER is NOT_REFUTED, settled
    within 10% at a non-zero value is REFUTED_EMPIRICALLY, anything else UNKNOWN."""
    a, b = rows[-2:]
    e1, e2 = a["L1"], b["L1"]
    if not (math.isfinite(e1) and math.isfinite(e2)) or e1 <= 0 or e2 <= 0:
        return UNKNOWN, "error vanished or is not finite"
    p = math.log(e1 / e2) / math.log(b["N"] / a["N"])
    msg = f"L1 error {e1:.3e} at N = {a['N']}, {e2:.3e} at N = {b['N']} (observed order {p:.2f})"
    if p >= ORDER:
        return NOT_REFUTED, msg
    if abs(e2 - e1) < 0.1 * e2:
        return REFUTED_EMPIRICALLY, msg + " (settled at a non-zero value: the limit is not the entropy solution)"
    return UNKNOWN, msg + " (inconclusive)"


def _emp(status, claim, detail, witness=None, assumptions=()) -> dict:
    r = checks.result("riemann_l1", status, claim, detail, witness, assumptions)
    r["guarantee"] = EMPIRICAL
    return r


def _waves(uL, uR, x0, T) -> str:
    if uL > uR:
        return f"shock at speed {(uL + uR) / 2}, at x = {x0 + (uL + uR) / 2 * T}"
    if uL < uR:
        return f"centred rarefaction on [{x0 + uL * T}, {x0 + uR * T}]"
    return "constant"


def study(spec: dict, grids=None) -> dict:
    """The scalar riemann_l1 row for claims.riemann = {cfl, x0?, lams?, cases: [{name?, uL, uR, T, lams?}]}.
    Each case runs at every dt/dx in `lams` (default 2/5 and 37/100, one deliberately incommensurate), each with
    dt/dx * max(|uL|, |uR|) <= cfl checked exactly (outside it: UNKNOWN). UNKNOWN, with the reason and nothing
    run, when the flux is not Burgers' or a run would reach a boundary (`certificate`); UNKNOWN when a run blows
    up, reaches a state where a written denominator is 0, exceeds the claimed CFL number, or ends with a boundary
    cell off its far-field value. Otherwise per case and dt/dx `_l1_verdict`, combined as in systems: any
    REFUTED_EMPIRICALLY refutes, all NOT_REFUTED is NOT_REFUTED, else UNKNOWN."""
    c = spec["claims"]["riemann"]
    grids = tuple(GRIDS if grids is None else grids)
    x0 = Fraction(c.get("x0", "1/2"))
    lams = [Fraction(v) for v in c.get("lams", LAMS)]
    cases = c["cases"]
    desc = ", ".join(f"{k.get('name', 'case')} (uL, uR) = ({k['uL']}, {k['uR']}) to T = {k['T']}" for k in cases)
    claim = f"converges in L1 to the exact entropy Riemann solution on {desc}"
    why = _not_burgers(spec) or ("" if "cfl" in c else "no CFL number claimed (claims.riemann.cfl)")
    if why:
        return _emp(UNKNOWN, claim, why)
    cfl, H = Fraction(c["cfl"]), checks.update(spec)
    stray = sorted(expr_variables(H) - set(checks.OFFSET5) - {"lam"})
    if stray:
        return _emp(UNKNOWN, claim, f"the update reads {stray}, which are not stencil values or dt/dx")
    r = radius(H)
    table, verdicts = [], []
    for k in cases:
        uL, uR, T = (Fraction(k[v]) for v in ("uL", "uR", "T"))
        for lam in [Fraction(v) for v in k["lams"]] if "lams" in k else lams:
            name = f"{k.get('name', 'case')}, dt/dx = {lam}"
            if not (T > 0 and lam > 0 and lam * max(abs(uL), abs(uR)) <= cfl):
                return _emp(UNKNOWN, claim, f"{name}: needs T > 0 and 0 < dt/dx * max|u0| = "
                            f"{lam * max(abs(uL), abs(uR))} <= {cfl}, the claimed CFL number")
            certs = [certificate(n, x0, T, lam, r) for n in grids]
            bad = [x for x in certs if not x["ok"]]
            if bad:
                return _emp(UNKNOWN, claim, f"{name}: boundary certificate fails, nothing run: {bad[0]['why']}")
            try:
                rows = [run(H, uL, uR, x0, T, x) for x in certs]
            except UndefinedState as ex:
                return unknown_row("riemann_l1", claim, ex, name) | {"guarantee": EMPIRICAL}
            st, d = _l1_verdict(rows)
            over = [x["N"] for x in rows if x["cfl"] > cfl]
            lost = [x["N"] for x in rows if not x["ends_exact"]]
            if over:
                st, d = UNKNOWN, f"observed CFL number above {cfl} at N = {over}, outside the claim"
            elif lost:
                st, d = UNKNOWN, (f"blew up, or a boundary cell left its far-field value (which the certificate "
                                  f"excludes) at N = {lost}")
            verdicts.append((st, f"{name}: {d}"))
            table.append(f"{name}: x0 = {x0}, T = {T}, (uL, uR) = ({uL}, {uR}); exact: {_waves(uL, uR, x0, T)}; "
                         f"boundary certificate: radius {r}, cells per side >= {max(x['reach'] for x in certs) + 1}")
            table.append(f"{'N':>6} {'steps':>6} {'dt/dx used':>10} {'L1 error':>12} {'order':>6} {'max CFL':>8}")
            prev = None
            for x in rows:
                o = "" if prev is None or not prev > 0 or not x["L1"] > 0 else f"{math.log2(prev / x['L1']):.2f}"
                table.append(f"{x['N']:>6} {x['steps']:>6} {float(x['lam_used']):10.6f} {x['L1']:12.5e} {o:>6} "
                             f"{x['cfl']:8.4f}")
                prev = x["L1"]
    status = (REFUTED_EMPIRICALLY if any(s == REFUTED_EMPIRICALLY for s, _ in verdicts)
              else NOT_REFUTED if all(s == NOT_REFUTED for s, _ in verdicts) else UNKNOWN)
    return _emp(status, claim, "; ".join(d for _, d in verdicts),
                {"study": LABEL + f" (each case at dt/dx {', '.join(map(str, lams))} unless it lists its own)",
                 "table": table},
                ["observed on these runs only; a falling L1 error on finite grids does not prove convergence",
                 "each run certified before it started, in exact arithmetic, to equal the whole-line run (no cell "
                 "within reach of the jump touches a boundary), and checked after it: both boundary cells exactly "
                 "uL and uR"])
