"""Milestone 2B scope checks: depth positivity of PyClaw's first-order classic step for the 1D shallow-water
equations, with the vendored Python Riemann solvers riemann/shallow_1D_py.py (Clawpack riemann v5.15.0):
shallow_roe_1D and shallow_hll_1D. sympy is not a project dependency, so run it as
    uv run --with sympy==1.13.3 python research/milestone-sw/derive.py
from the repository root (it imports physverify to run the vendored solver itself).

Prints one PASS/FAIL line per check (and INFO lines that are reported, not checked). See SCOPE.md next to this file
for what each check stands for. Exit status 1 if any check fails.

Notation: cells j on a periodic grid of N cells, dx = 1, lambda = dt/dx = dt; interface j+1/2 between cells j and j+1;
g = problem_data['grav'] = 1 everywhere below (depths are perfect squares so every root is rational).
PyClaw's Courant number is nu = lambda * max over interfaces of |s| (classic/solver.py l.347-351).
"""
from __future__ import annotations

import math
import random
import sys
import types
import warnings
from fractions import Fraction as F

import numpy
import sympy as sp

from physverify.solvers import pyclaw_step as P

FAILS: list[str] = []
SW = "riemann/shallow_1D_py.py"


def check(name: str, ok: bool, detail: str = "") -> None:
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  [{detail}]" if detail else ""), flush=True)
    if not ok:
        FAILS.append(name)


def info(text: str) -> None:
    print(f"INFO  {text}", flush=True)


# ---------------------------------------------------------------------------------------------------------------
# 0. Exact roots. Every sqrt below is of a rational square; anything else raises (no rounding anywhere).
def rt(x) -> F:
    x = F(x)
    if x < 0:
        raise ValueError(f"sqrt of negative {x}")
    a, b = math.isqrt(x.numerator), math.isqrt(x.denominator)
    if a * a != x.numerator or b * b != x.denominator:
        raise ValueError(f"sqrt({x}) is irrational")
    return F(a, b)


# ---------------------------------------------------------------------------------------------------------------
# 1. The vendored step through PyClaw itself: pyclaw_step.pyclaw's import table, with the shallow-water Riemann
#    module in place of burgers_1D_py. Exact run: numpy's empty/zeros give object arrays of Exact values (as in the
#    bridge) and the Riemann module's np.sqrt is an exact rational root (raises on an irrational or negative
#    argument; that is the stand-in, not PyClaw). Float run: numpy itself.
def _exact_sqrt(a):
    return numpy.array([P.Exact(rt(v)) for v in numpy.ravel(a)], dtype=object).reshape(numpy.shape(a))


_BRIDGES: dict = {}


def bridge(name: str, exact: bool) -> dict:
    key = (name, exact)
    if key in _BRIDGES:
        return _BRIDGES[key]
    np_ = numpy if not exact else types.SimpleNamespace(
        empty=P._ordered(numpy.empty), zeros=P._ordered(numpy.zeros), ones=P._ordered(numpy.ones),
        **{k: getattr(numpy, k) for k in ("array", "min", "max", "rollaxis", "inf", "abs", "sum", "square",
                                          "minimum", "maximum", "ma")})
    np_rp = numpy if not exact else types.SimpleNamespace(
        empty=P._ordered(numpy.empty), zeros=P._ordered(numpy.zeros), min=numpy.min, max=numpy.max, sqrt=_exact_sqrt)
    mod = P._exec(SW, {"numpy": np_rp}, "clawpack.riemann.shallow_1D_py")
    rp = getattr(mod, name)
    static = types.SimpleNamespace(num_eqn={name: mod.num_eqn}, num_waves={name: mod.num_waves},
                                   fwave={name: False})
    pkg = types.SimpleNamespace(geometry=types.SimpleNamespace(Patch=types.SimpleNamespace,
                                                               Domain=types.SimpleNamespace))

    def no_reload(m):
        raise RuntimeError("importlib.reload is used by the Fortran path only")
    table = {"numpy": np_, "logging": P.logging, "sys": types.SimpleNamespace(modules={"clawpack.pyclaw": pkg}),
             "inspect": types.SimpleNamespace(), "clawpack": types.SimpleNamespace(
                 riemann=types.SimpleNamespace(static=static), pyclaw=pkg), "clawpack.pyclaw": pkg,
             "clawpack.pyclaw.util": types.SimpleNamespace(add_parent_doc=lambda cls: ""),
             "importlib": types.SimpleNamespace(reload=no_reload), "numpy._core._methods": numpy._core._methods}
    pkg.CFL = P._exec(P.CFL_FILE, {}, "clawpack.pyclaw.cfl").CFL
    table["clawpack.pyclaw.limiters"] = types.SimpleNamespace(tvd=P._exec(P.TVD, table, "clawpack.pyclaw.limiters.tvd"))
    base = table["clawpack.pyclaw.solver"] = P._exec(P.BASE, table, "clawpack.pyclaw.solver")
    classic = P._exec(P.CLASSIC, table, "clawpack.pyclaw.classic.solver")
    state = P._exec(P.STATE, table, "clawpack.pyclaw.state")
    _BRIDGES[key] = {"ClawSolver1D": classic.ClawSolver1D, "BC": base.BC, "State": state.State, "rp": rp}
    return _BRIDGES[key]


def vendored(name: str, h, hu, dt, exact: bool = True, efix=False, grav=1, q_float=None) -> dict:
    """One evolve_to_time (tend None: one step of the fixed dt) of the vendored ClawSolver1D, order 1, Python kernel,
    BC.periodic both ends, dx = 1, problem_data {'grav': grav, 'efix': efix} ('efix' left out if efix is None).
    q_float: float64 initial cells given directly (float run only). Returns the cells, the status and warnings."""
    B = bridge(name, exact)
    num = P.Exact if exact else float
    n = len(h) if q_float is None else q_float.shape[1]
    grid = types.SimpleNamespace(num_cells=[n], delta=[num(1)], dimensions=["x"], on_lower_boundary=[True],
                                 on_upper_boundary=[True], gauges=[])
    solver = B["ClawSolver1D"](riemann_solver=B["rp"], claw_package="clawpack.pyclaw")
    solver.kernel_language, solver.order, solver.dt_variable = "Python", 1, False
    solver.dt_initial = solver.dt = num(dt)
    solver.bc_lower[0] = solver.bc_upper[0] = B["BC"].periodic
    state = B["State"](types.SimpleNamespace(num_dim=1, grid=grid), solver.num_eqn)
    state.problem_data["grav"] = num(grav)
    if efix is not None:
        state.problem_data["efix"] = efix
    if q_float is not None:
        state.q[:, :] = q_float
    else:
        state.q[0, :] = [num(F(x)) for x in h]
        state.q[1, :] = [num(F(x)) for x in hu]
    solution = types.SimpleNamespace(state=state, states=[state], t=state.t, num_aux=state.num_aux)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        solver.evolve_to_time(solution)
    q = state.q.copy()
    if exact and any(type(v) is not P.Exact for v in q.ravel()):
        raise TypeError("a cell left exact arithmetic")
    return {"h": [F(v) if exact else v for v in q[0]], "hu": [F(v) if exact else v for v in q[1]], "q": q,
            "status": dict(solver.status), "warnings": [str(x.message) for x in w]}


# ---------------------------------------------------------------------------------------------------------------
# 2. Our own transcription of the two Riemann solvers and the order-1 update, in Fractions.
def iface(kind: str, hl, hul, hr, hur, g=F(1)):
    """shallow_1D_py.py: Roe l.69-95, HLL l.126-163. Returns speeds (s1, s2), waves (W1, W2), amdq, apdq."""
    ub = (hul / rt(hl) + hur / rt(hr)) / (rt(hl) + rt(hr))          # l.69-70 / l.126-127
    cb = rt(F(1, 2) * g * (hl + hr))                                  # l.71 / l.128
    if kind == "roe":
        dh, dhu = hr - hl, hur - hul
        a1 = F(1, 2) * (-dhu + (ub + cb) * dh) / cb                   # l.75
        a2 = F(1, 2) * (dhu - (ub - cb) * dh) / cb                    # l.76
        s = (ub - cb, ub + cb)                                        # l.81, l.85
        W = ((a1, a1 * (ub - cb)), (a2, a2 * (ub + cb)))              # l.79-84
    else:
        ur, cr = hur / hr, rt(g * hr)                                 # l.129-130
        ul, cl = hul / hl, rt(g * hl)                                 # l.131-132
        s = (min(ub + cb, ub - cb, ul + cl, ul - cl),                 # l.135-140
             max(ub + cb, ub - cb, ur + cr, ur - cr))                 # l.141-143
        s1, s2 = s
        qh0 = (hur - hul - s2 * hr + s1 * hl) / (s1 - s2)             # l.147-148
        qh1 = ((hur ** 2 / hr + F(1, 2) * g * hr ** 2 - (hul ** 2 / hl + F(1, 2) * g * hl ** 2)
                - s2 * hur + s1 * hul) / (s1 - s2))                   # l.149-151
        W = ((qh0 - hl, qh1 - hul), (hr - qh0, hur - qh1))            # l.154-155
    amdq = tuple(sum(min(s[p], 0) * W[p][m] for p in range(2)) for m in range(2))
    apdq = tuple(sum(max(s[p], 0) * W[p][m] for p in range(2)) for m in range(2))
    return s, W, amdq, apdq


def ifaces(kind, h, hu, g=F(1)):
    n = len(h)
    return [iface(kind, h[j], hu[j], h[(j + 1) % n], hu[(j + 1) % n], g) for j in range(n)]


def smax(kind, h, hu) -> F:
    return max(abs(x) for I in ifaces(kind, h, hu) for x in I[0])


def step(kind, h, hu, lam):
    """classic/solver.py l.342-344: cell i loses lambda*apdq(i-1/2) and lambda*amdq(i+1/2)."""
    n, I = len(h), ifaces(kind, h, hu)
    hn = [h[i] - lam * (I[i - 1][3][0] + I[i][2][0]) for i in range(n)]
    hun = [hu[i] - lam * (I[i - 1][3][1] + I[i][2][1]) for i in range(n)]
    return hn, hun, lam * smax(kind, h, hu)


def threshold(h, hu, i, kind="roe"):
    """h_i^{n+1} = h_i - lambda * D_i is linear in lambda: the PyClaw nu where it reaches 0 (None if D_i <= 0)."""
    I = ifaces(kind, h, hu)
    D = I[i - 1][3][0] + I[i][2][0]
    return h[i] * smax(kind, h, hu) / D if D > 0 else None


def wet(h, u) -> bool:
    """Every interface's exact Riemann solution keeps h > 0 in the middle: u_r - u_l < 2 (c_l + c_r) (g = 1)."""
    n = len(h)
    return all(u[(j + 1) % n] - u[j] < 2 * (rt(h[j]) + rt(h[(j + 1) % n])) for j in range(n))


def state_cfl(h, u, lam) -> F:
    """The verifier's Courant number (docs/systems.md): lambda * max_j (|u_j| + sqrt(g h_j))."""
    return lam * max(abs(a) + rt(b) for a, b in zip(u, h))


def mul(h, u):
    return [a * b for a, b in zip(h, u)]


# ---------------------------------------------------------------------------------------------------------------
# 3. Random exact data: depths from a chain whose neighbours have square means, so ubar and cbar are rational.
CHAIN = [F(1), F(49), F(289), F(961), F(2401)]        # 1^2 7^2 17^2 31^2 49^2; means 5^2 13^2 25^2 41^2


def chain_ok():
    return all(rt((CHAIN[k] + CHAIN[k + 1]) / 2) is not None for k in range(len(CHAIN) - 1))


def random_case(rng: random.Random, n: int):
    while True:
        idx = [rng.randrange(len(CHAIN))]
        for _ in range(n - 1):
            idx.append(min(len(CHAIN) - 1, max(0, idx[-1] + rng.choice((-1, 0, 1)))))
        if abs(idx[-1] - idx[0]) <= 1:
            break
    h = [CHAIN[k] for k in idx]
    top = int(rt(max(h)))
    u = [F(rng.randint(-3 * top, 3 * top), rng.choice((1, 2, 4))) for _ in range(n)]
    return h, u


def main() -> int:
    rng = random.Random(20261218)
    check("depth chain: every neighbour pair has a rational sqrt((h_l + h_r)/2)", chain_ok())

    # ---- a. the vendored step equals our transcription, exactly -------------------------------------------
    print("\n# a. vendored PyClaw step (exact) == transcription")
    for kind, name in (("roe", "shallow_roe_1D"), ("hll", "shallow_hll_1D")):
        bad, n_cases = 0, 30
        for _ in range(n_cases):
            n = rng.choice((3, 4, 5))
            h, u = random_case(rng, n)
            hu = mul(h, u)
            S = smax(kind, h, hu)
            lam = F(rng.randint(1, 10), 10) / S
            hn, hun, nu = step(kind, h, hu, lam)
            if nu > 1:
                continue
            r = vendored(name, h, hu, lam)
            if r["h"] != hn or r["hu"] != hun or F(r["status"]["cflmax"]) != nu:
                bad += 1
        check(f"{name}: 30 random periodic cases, cells and cflmax equal the transcription exactly", bad == 0,
              f"{bad} mismatches")

    # ---- b. HLL positivity ---------------------------------------------------------------------------------
    print("\n# b. HLL positivity (sympy identities, then the vendored run)")
    hl, hr, ul, ur, s1, s2, g = sp.symbols("h_l h_r u_l u_r s_1 s_2 g", real=True)
    hstar = (hr * ur - hl * ul - s2 * hr + s1 * hl) / (s1 - s2)                         # q_hat[0], l.147-148
    W1, W2 = hstar - hl, hr - hstar
    check("h* = (h_r (s2 - u_r) + h_l (u_l - s1)) / (s2 - s1)",
          sp.simplify(hstar - (hr * (s2 - ur) + hl * (ul - s1)) / (s2 - s1)) == 0)
    check("conservation, h: s1 W1 + s2 W2 = h_r u_r - h_l u_l",
          sp.simplify(s1 * W1 + s2 * W2 - (hr * ur - hl * ul)) == 0)
    fl, fr = hl * ul ** 2 + g * hl ** 2 / 2, hr * ur ** 2 + g * hr ** 2 / 2
    mstar = (fr - fl - s2 * hr * ur + s1 * hl * ul) / (s1 - s2)                         # q_hat[1], l.149-151
    check("conservation, hu: s1 W1 + s2 W2 = f_r - f_l",
          sp.simplify(s1 * (mstar - hl * ul) + s2 * (hr * ur - mstar) - (fr - fl)) == 0)

    MIN = {"R": (0, 0), "L": (1, 1), "S": (1, 0)}   # R: s1 >= 0, L: s2 <= 0, S: s1 < 0 < s2; min(s_p, 0) = s_p or 0

    def Fh(case, a_h, a_u, b_h, b_u, t1, t2):
        hs = (b_h * b_u - a_h * a_u - t2 * b_h + t1 * a_h) / (t1 - t2)
        m1, m2 = MIN[case]
        return a_h * a_u + m1 * t1 * (hs - a_h) + m2 * t2 * (b_h - hs)

    check("h-flux, s1 >= 0: F = h_l u_l", sp.simplify(Fh("R", hl, ul, hr, ur, s1, s2) - hl * ul) == 0)
    check("h-flux, s2 <= 0: F = h_r u_r", sp.simplify(Fh("L", hl, ul, hr, ur, s1, s2) - hr * ur) == 0)
    check("h-flux, s1 < 0 < s2: F = (s2 h_l u_l - s1 h_r u_r + s1 s2 (h_r - h_l)) / (s2 - s1)",
          sp.simplify(Fh("S", hl, ul, hr, ur, s1, s2)
                      - (s2 * hl * ul - s1 * hr * ur + s1 * s2 * (hr - hl)) / (s2 - s1)) == 0)

    h0, h1, h2, u0, u1, u2, lam = sp.symbols("h0 h1 h2 u0 u1 u2 lambda", real=True)
    aL, bL, aR, bR = sp.symbols("s1L s2L s1R s2R", real=True)
    out_L = {"R": 0, "L": -u1, "S": -aL * (bL - u1) / (bL - aL)}
    alpha = {"R": u0, "L": 0, "S": bL * (u0 - aL) / (bL - aL)}
    out_R = {"R": u1, "L": 0, "S": bR * (u1 - aR) / (bR - aR)}
    gamma = {"R": 0, "L": -u2, "S": -aR * (bR - u2) / (bR - aR)}
    ok = True
    for cl in "RLS":
        for cr in "RLS":
            FL = Fh(cl, h0, u0, h1, u1, aL, bL)
            FR = Fh(cr, h1, u1, h2, u2, aR, bR)
            lhs = h1 - lam * (FR - FL)
            rhs = (1 - lam * (out_R[cr] + out_L[cl])) * h1 + lam * alpha[cl] * h0 + lam * gamma[cr] * h2
            ok &= sp.simplify(lhs - rhs) == 0
    check("9 interface-case pairs: h1' = (1 - lambda K) h1 + lambda alpha h0 + lambda gamma h2, K = out_R + out_L",
          ok)

    a, b, p, m, S, u = sp.symbols("a b p m S u", nonnegative=True)
    # alpha >= 0 and gamma >= 0 under s1 <= u_l, s2 >= u_r (parametrised by nonnegative a, b, p, m):
    alpha_R = alpha["R"].subs({u0: a + b, aL: a})                           # 0 <= s1L <= u0
    pp, mp = sp.symbols("p_+ m_+", positive=True)                          # subsonic: s1 = -m_+ < 0 < s2 = p_+
    alpha_S = alpha["S"].subs({u0: -mp + b, aL: -mp, bL: pp})               # s1L = -m_+ <= u0, s2L = p_+
    gamma_L = gamma["L"].subs({u2: -a - b, bR: -a})                         # u2 <= s2R <= 0
    gamma_S = gamma["S"].subs({u2: pp - b, aR: -mp, bR: pp})                # u2 <= s2R = p_+
    check("alpha >= 0 and gamma >= 0 in every case (nonnegative parametrisation)",
          all(sp.simplify(x).is_nonnegative for x in (alpha_R, alpha_S, gamma_L, gamma_S)),
          f"{sp.simplify(alpha_S)}, {sp.simplify(gamma_S)}")
    E = sp.expand((S + u) * (p + m) - 2 * p * (u + m))
    check("subsonic out_R: (S + u)/2 - out_R = E / (2 (p + m)), E = p (S - u) + m (S + u) - 2 p m "
          "(p = s2R, m = -s1R)",
          sp.simplify((S + u) / 2 - out_R["S"].subs({aR: -m, bR: p, u1: u}) - E / (2 * (p + m))) == 0
          and sp.expand(E - (p * (S - u) + m * (S + u) - 2 * p * m)) == 0)
    check("subsonic out_L: (S - u)/2 - out_L = E / (2 (p + m)), the same E with p = s2L, m = -s1L",
          sp.simplify((S - u) / 2 - out_L["S"].subs({aL: -m, bL: p, u1: u}) - E / (2 * (p + m))) == 0)
    verts = [E.subs({p: x, m: y}) for x in (0, S) for y in (0, S)]
    check("E is bilinear in (p, m); vertex values 0, S(S+u), S(S-u), 0",
          sp.degree(E, p) == 1 and sp.degree(E, m) == 1
          and [sp.expand(v) for v in verts] == [0, sp.expand(S * (S + u)), sp.expand(S * (S - u)), 0],
          str(verts))
    info("with |u| <= S the vertex values are >= 0, so E >= 0 on [0,S]^2; supersonic cases: out_R in {u, 0} <= "
         "(S+u)/2 and out_L in {0, -u} <= (S-u)/2 iff |u| <= S. Hence K <= S and 1 - lambda K >= 1 - nu.")

    # PyClaw's Einfeldt speeds satisfy the hypotheses (from the vendored rp's own output):
    hyp_bad = 0
    for _ in range(200):
        h, u = random_case(rng, 2)
        s, W, am, ap = iface("hll", h[0], h[0] * u[0], h[1], h[1] * u[1])
        hyp_bad += not (s[0] <= u[0] - rt(h[0]) and s[1] >= u[1] + rt(h[1]) and s[0] < s[1])
    check("200 random interfaces: s1 <= u_l - c_l, s2 >= u_r + c_r, s1 < s2", hyp_bad == 0)
    s, *_ = iface("hll", F(1), F(3), F(1), F(-3))
    check("s1 <= u_r is NOT implied (h = 1, 1; u = 3, -3): s1 = -1 > u_r = -3", s[0] == -1, f"s = {s}")

    # The vendored HLL at nu = 1 exactly: always accepted, all depths > 0; how often the convex-combination weight
    # 1 - lambda (s2L^+ + |s1R^-|) is negative (it is >= 0 whenever nu <= 1/2).
    neg, accepted, weight_neg, cells = 0, 0, 0, 0
    for _ in range(60):
        n = rng.choice((3, 4, 5))
        h, u = random_case(rng, n)
        hu = mul(h, u)
        lam = 1 / smax("hll", h, hu)
        r = vendored("shallow_hll_1D", h, hu, lam)
        accepted += F(r["status"]["cflmax"]) == 1
        neg += any(x <= 0 for x in r["h"])
        I = ifaces("hll", h, hu)
        for i in range(n):
            cells += 1
            weight_neg += 1 - lam * (max(I[i - 1][0][1], 0) + max(-I[i][0][0], 0)) < 0
    check("vendored HLL, 60 random periodic cases at nu = 1 exactly: cflmax = 1 (accepted), every h' > 0",
          accepted == 60 and neg == 0, f"accepted {accepted}, cases with some h' <= 0: {neg}")
    info(f"in those cases the convex-combination weight was < 0 in {weight_neg} of {cells} cells")
    # HLL's PyClaw nu vs the verifier's state Courant number lambda max_j (|u_j| + c_j) (periodic grid):
    # s1(j+1/2) <= u_j - c_j and s2(j-1/2) >= u_j + c_j, so max|s| >= |u_j| + c_j for every j.
    # Upper bound: with w = c_l/(c_l + c_r) (= sqrt(h_l)/(sqrt(h_l) + sqrt(h_r)) for any g > 0) and
    # cbar^2 = (c_l^2 + c_r^2)/2, w c_l + (1-w) c_r = (c_l^2 + c_r^2)/(c_l + c_r) >= cbar, hence
    # ubar + cbar <= w (u_l + c_l) + (1-w)(u_r + c_r) and ubar - cbar >= w (u_l - c_l) + (1-w)(u_r - c_r).
    ca, cb_ = sp.symbols("c_l c_r", positive=True)
    wl = ca / (ca + cb_)
    check("w c_l + (1-w) c_r = (c_l^2 + c_r^2)/(c_l + c_r), w = c_l/(c_l + c_r)",
          sp.simplify(wl * ca + (1 - wl) * cb_ - (ca ** 2 + cb_ ** 2) / (ca + cb_)) == 0)
    check("((c_l^2 + c_r^2)/(c_l + c_r))^2 - (c_l^2 + c_r^2)/2 = (c_l^2 + c_r^2)(c_l - c_r)^2 / (2 (c_l + c_r)^2) >= 0",
          sp.simplify(((ca ** 2 + cb_ ** 2) / (ca + cb_)) ** 2 - (ca ** 2 + cb_ ** 2) / 2
                      - (ca ** 2 + cb_ ** 2) * (ca - cb_) ** 2 / (2 * (ca + cb_) ** 2)) == 0)
    eq_bad, roe_bad = 0, 0
    for _ in range(300):
        h, u = random_case(rng, rng.choice((3, 4, 5)))
        state = max(abs(x) + rt(y) for x, y in zip(u, h))
        eq_bad += smax("hll", h, mul(h, u)) != state
        roe_bad += smax("roe", h, mul(h, u)) > state
        n = len(h)
        for j, I in enumerate(ifaces("hll", h, mul(h, u))):
            loc = max(abs(u[j]) + rt(h[j]), abs(u[(j + 1) % n]) + rt(h[(j + 1) % n]))
            eq_bad += max(abs(x) for x in I[0]) > loc
    check("300 random periodic cases: HLL max|s| = max_j (|u_j| + c_j) exactly (PyClaw nu = state Courant number), "
          "each interface's |s| <= its two cells' max(|u| + c), and Roe max|s| <= max_j (|u_j| + c_j)",
          eq_bad == 0 and roe_bad == 0, f"{eq_bad} HLL, {roe_bad} Roe exceptions")
    # Consequence (with section b's theorem): HLL keeps h > 0 under the verifier's state CFL <= 1 too. Samples:
    worst, beyond, n_st = None, 0, 0
    for _ in range(3000):
        h, u = random_case(rng, 3)
        hu = mul(h, u)
        I = ifaces("hll", h[:2], hu[:2])[:1] + ifaces("hll", h[1:], hu[1:])[:1]     # stencil interfaces only
        lam = 1 / max(abs(x) + rt(y) for x, y in zip(u, h))
        hn = h[1] - lam * (I[0][3][0] + I[1][2][0])
        nu = lam * max(abs(x) for J in I for x in J[0])
        n_st += 1
        beyond += nu > 1
        if worst is None or hn / h[1] < worst[0]:
            worst = (hn / h[1], h, u, nu)
    check("3000 random 3-cell stencils, HLL at state CFL = 1: stencil PyClaw nu <= 1 and every h'_1 > 0",
          worst[0] > 0 and beyond == 0,
          f"min h'_1/h_1 = {float(worst[0]):.4f}; stencil PyClaw nu > 1 in {beyond} of {n_st}")
    h, hu = [F(1)] * 3, [F(0)] * 3
    I = ifaces("hll", h, hu)
    Kr =out_R["S"].subs({aR: I[1][0][0], bR: I[1][0][1], u1: 0}) + out_L["S"].subs({aL: I[0][0][0], bL: I[0][0][1],
                                                                                     u1: 0})
    check("rest state h = 1, u = 0 at nu = 1: weight 1 - (s2L + |s1R|) = -1, K = S = 1 (bound attained), h' = 1",
          1 - (I[0][0][1] - I[1][0][0]) == -1 and Kr == 1 and step("hll", h, hu, F(1))[0] == h)

    # ---- c. Roe witnesses ----------------------------------------------------------------------------------
    print("\n# c. Roe witnesses (exact, vendored)")
    # R1: the data of L02 Fig 15.3(b) (h = 1, u = -/+1.8, g = 1). The Roe middle state is negative, but on any grid
    # the equal-state interfaces carry speeds |u| + c = 14/5, so PyClaw's nu is 14/5 lambda and the cell update
    # stays positive at every accepted Courant number: R1 is NOT a cell witness.
    R1h, R1u = [F(1)] * 4, [F(-9, 5), F(-9, 5), F(9, 5), F(9, 5)]
    R1hu = mul(R1h, R1u)
    s, W, *_ = ifaces("roe", R1h, R1hu)[1]
    check("R1 (L02 Fig 15.3(b) data): Roe speeds -/+1 at the jump, middle state h_m = h_l + alpha1 = -4/5",
          s == (-1, 1) and R1h[1] + W[0][0] == F(-4, 5), f"alpha1 = {W[0][0]}")
    check("R1 exact Riemann solution is wet (u_r - u_l = 18/5 < 4)", wet(R1h, R1u))
    t1 = threshold(R1h, R1hu, 1)
    check("R1 on a periodic grid: max|s| = 14/5 (equal-state interfaces), cell threshold nu* = 14/9 > 1",
          smax("roe", R1h, R1hu) == F(14, 5) and t1 == F(14, 9))
    r = vendored("shallow_roe_1D", R1h, R1hu, F(5, 14))
    check("R1 vendored Roe at nu = 1: accepted, every h' > 0, min h' = 5/14",
          F(r["status"]["cflmax"]) == 1 and min(r["h"]) == F(5, 14), ", ".join(str(x) for x in r["h"]))
    try:
        vendored("shallow_roe_1D", R1h, R1hu, F(9, 10))
        got = None
    except Exception as e:
        got = str(e)
    check("R1 at lambda = 9/10 (where h'_1 would be -31/50; nu = 63/25): PyClaw refuses the step",
          got == "CFL too large, giving up!", repr(got))
    check("R1 under the state CFL: state Courant number = PyClaw's nu here (14/5 lambda)",
          state_cfl(R1h, R1u, t1 / smax("roe", R1h, R1hu)) == F(14, 9))
    R2h, R2u = [F(961), F(2401), F(2401)], [F(138), F(-21), F(-21)]
    R2hu = mul(R2h, R2u)
    t2 = threshold(R2h, R2hu, 0)
    S2 = smax("roe", R2h, R2hu)
    check("R2 (unequal depths 31^2, 49^2; wet): threshold nu* = 257249129/591050529 < 1/2",
          t2 == F(257249129, 591050529) and wet(R2h, R2u), f"{float(t2):.6f}, wet margin u_r-u_l = 159 < 160")
    r = vendored("shallow_roe_1D", R2h, R2hu, F(1, 2) / S2)
    check("R2 vendored Roe at nu = 1/2: accepted, h'_0 < 0", F(r["status"]["cflmax"]) == F(1, 2) and r["h"][0] < 0,
          f"h'_0 = {r['h'][0]} = {float(r['h'][0]):.4f}")
    r = vendored("shallow_roe_1D", R2h, R2hu, t2 / S2)
    check("R2 vendored h'_0 = 0 exactly at nu*", r["h"][0] == 0)
    info(f"R2 state-CFL threshold: {state_cfl(R2h, R2u, t2 / S2)} = {float(state_cfl(R2h, R2u, t2 / S2)):.4f}")

    R3h, R3u = [F(49), F(289), F(961), F(289)], [F(-155, 2), F(-155, 2), F(31, 2), F(0)]
    R3hu, lam3 = mul(R3h, R3u), F(2, 189)
    r = vendored("shallow_roe_1D", R3h, R3hu, lam3)
    check("R3 (state CFL exactly 1, wet): lambda = 2/189, max_j(|u_j| + c_j) lambda = 1",
          state_cfl(R3h, R3u, lam3) == 1 and wet(R3h, R3u))
    check("R3 vendored Roe: accepted with cflmax = 181/189, h'_1 = -121/400",
          F(r["status"]["cflmax"]) == F(181, 189) and r["h"][1] == F(-121, 400), str(r["h"]))

    # D: dry middle state (u_r - u_l > 2 (c_l + c_r) at the witness interface), under the state CFL = 1.
    Dh, Du = [F(1), F(49), F(289), F(49)], [F(-102), F(-102), F(51, 2), F(0)]
    Dhu, lamD = mul(Dh, Du), F(1, 109)
    r = vendored("shallow_roe_1D", Dh, Dhu, lamD)
    check("D (dry middle state, state CFL exactly 1): vendored Roe accepted with cflmax = 107/109, "
          "h'_1 = -5077763/90688",
          state_cfl(Dh, Du, lamD) == 1 and not wet(Dh, Du) and F(r["status"]["cflmax"]) == F(107, 109)
          and r["h"][1] == F(-5077763, 90688),
          f"cflmax {F(r['status']['cflmax'])}, h' = {', '.join(str(x) for x in r['h'])}, "
          f"h'_1/h_1 = {float(r['h'][1] / Dh[1]):.4f}")

    # HLL on the same data, at HLL's own nu = 1 (its speeds are at least Roe's, so its dt is smaller):
    for tag, h, u in (("R1", R1h, R1u), ("R2", R2h, R2u), ("R3", R3h, R3u), ("D", Dh, Du)):
        hu = mul(h, u)
        r = vendored("shallow_hll_1D", h, hu, 1 / smax("hll", h, hu))
        check(f"{tag}: vendored HLL at nu = 1 keeps every h' > 0", all(x > 0 for x in r["h"]),
              ", ".join(f"{float(x):.6g}" for x in r["h"]))

    # efix
    for efix, exc in ((True, NotImplementedError), (None, KeyError)):
        try:
            vendored("shallow_roe_1D", R2h, R2hu, F(1, 2) / S2, efix=efix)
            got = None
        except Exception as e:
            got = type(e)
        check(f"Roe with efix {'True' if efix else 'missing from problem_data'} raises {exc.__name__}", got is exc,
              str(got))
    r = vendored("shallow_hll_1D", R2h, R2hu, 1 / smax("hll", R2h, R2hu), efix=None)
    check("HLL does not read efix (runs with it missing)", len(r["h"]) == 3)

    # float64 run of the same data
    print("\n# c'. float64 runs of the vendored solver on the witnesses")
    for tag, h, u, dt, cell in (("R2 nu=1/2", R2h, R2u, F(1, 2) / S2, 0), ("R3", R3h, R3u, lam3, 1),
                                ("D", Dh, Du, lamD, 1)):
        hu = mul(h, u)
        ex = vendored("shallow_roe_1D", h, hu, dt)
        fl = vendored("shallow_roe_1D", h, hu, dt, exact=False)
        e = ex["h"][cell]
        check(f"{tag}: float64 h'_{cell} < 0 and within 1e-12 relative of the exact {e}",
              fl["h"][cell] < 0 and abs(fl["h"][cell] - float(e)) <= 1e-12 * max(1, abs(float(e))),
              f"float {fl['h'][cell]!r}, cflmax {fl['status']['cflmax']!r}, warnings {len(fl['warnings'])}")

    # ---- d. dry states -------------------------------------------------------------------------------------
    print("\n# d. dry states (h = 0) and a step after h < 0")
    Zh, Zhu = [F(1), F(0), F(1), F(1)], [F(0)] * 4
    for name in ("shallow_roe_1D", "shallow_hll_1D"):
        try:
            vendored(name, Zh, Zhu, F(1, 2))
            got = None
        except ZeroDivisionError:
            got = ZeroDivisionError
        check(f"{name} exact, one dry cell: 0/sqrt(0) raises ZeroDivisionError", got is ZeroDivisionError)
        for dt in (F(1, 2), F(100)):
            fl = vendored(name, Zh, Zhu, dt, exact=False)
            nan = [bool(numpy.isnan(x)) for x in fl["h"]]
            check(f"{name} float64, one dry cell, dt = {dt}: no exception, step accepted with cflmax = 0.0, "
                  "NaN cells", fl["status"]["cflmax"] == 0.0 and any(nan),
                  f"h' = {[float(x) for x in fl['h']]}, warnings: {sorted(set(fl['warnings']))}")
    fl1 = vendored("shallow_roe_1D", R2h, R2hu, F(1, 2) / S2, exact=False)
    fl2 = vendored("shallow_roe_1D", None, None, F(1, 2) / S2, exact=False, q_float=fl1["q"].astype(float))
    check("R2 float64: a second step from h' (with h'_0 < 0) runs without exception and returns NaN cells",
          any(numpy.isnan(x) for x in fl2["h"]),
          f"h'' = {[float(x) for x in fl2['h']]}, cflmax {fl2['status']['cflmax']!r}, "
          f"warnings: {sorted(set(fl2['warnings']))}")

    print()
    if FAILS:
        print(f"{len(FAILS)} check(s) FAIL: {FAILS}")
        return 1
    print("all checks PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
