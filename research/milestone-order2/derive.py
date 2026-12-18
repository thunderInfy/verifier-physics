"""Order-2 scope checks for PyClaw's wave-propagation Lax-Wendroff-LeVeque step on Burgers (Roe speeds, efix off,
Python kernel, minmod / MC / no limiter). sympy is not a project dependency, so run it as
    uv run --with sympy==1.13.3 python research/milestone-order2/derive.py
from the repository root (it imports physverify to run the vendored solver itself).

Prints one PASS/FAIL line per check (and INFO lines that are reported, not checked). See SCOPE.md next to this file
for what each check stands for. Exit status 1 if any check fails.

Notation (interface j = j+1/2, between cells j and j+1; nu = dt/dx):
  Delta_j = u_{j+1} - u_j, s_j = (u_j + u_{j+1})/2, sigma_j = [s_j > 0], c_j = nu |s_j|, k_j = c_j (1 - c_j)/2,
  r_j = Delta_{j-1}/Delta_j if sigma_j else Delta_{j+1}/Delta_j (0 if Delta_j = 0), phi_j = phi(r_j),
  p_j = phi_j / r_j = phi_j Delta_j / Delta_up(j).
  C_j = (1-sigma_j)(c_j - k_j phi_j) + (1-sigma_{j-1}) k_{j-1} p_{j-1}
  D_j = sigma_j (c_j - k_j phi_j) + sigma_{j+1} k_{j+1} p_{j+1}
  and the step is hartenStep: v_i = u_i + C_i Delta_i - D_{i-1} Delta_{i-1}.
"""
from __future__ import annotations

import random
import sys
import types
from fractions import Fraction as F

import sympy as sp

FAILS: list[str] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  [{detail}]" if detail else ""), flush=True)
    if not ok:
        FAILS.append(name)


def info(text: str) -> None:
    print(f"INFO  {text}", flush=True)


# ---------------------------------------------------------------------------------------------------------------
# Limiters, as pyclaw/limiters/tvd.py computes them (minmod_limiter l.141-152, mc_limiter l.172-185); `None` is
# limiter 0: classic/solver.py l.359 calls tvd.limit only if some limiter is > 0, so every wave is used unlimited.
def minmod(r):
    return max(F(0), min(F(1), r))


def mc(r):
    return max(F(0), min((1 + r) / 2, F(2), 2 * r))


LIMITERS = {"minmod": minmod, "mc": mc, "phi=1": None}
TVD_CODE = {"minmod": 1, "mc": 4, "phi=1": 0}           # tvd.py l.74 (minmod = 1), l.77 (MC = 4)
SUP_PHI = {"minmod": F(1), "mc": F(2)}                  # P = sup phi = sup phi(r)/r (both limiters are symmetric)


# ---------------------------------------------------------------------------------------------------------------
# 1. The vendored step, transcribed line by line in exact arithmetic.
def ghost_fill(u: list, bc: str, ng: int = 2) -> list:
    """pyclaw/solver.py: BC.extrap l.458-460 / l.499-501 copy the edge cell; BC.periodic l.463 / l.504 wrap."""
    if bc == "extrap":
        return [u[0]] * ng + list(u) + [u[-1]] * ng
    if bc == "periodic":
        return list(u[-ng:]) + list(u) + list(u[:ng])
    raise ValueError(bc)


def vendored_step(u: list, nu: F, lim: str, bc: str) -> list:
    """classic/solver.py step_hyperbolic, Python branch (l.304-380), num_eqn = num_waves = 1, constant dtdx = nu,
    with riemann/burgers_1D_py.py (efix off) and tvd.limit (l.81-139)."""
    ng, mx = 2, len(u)
    q = ghost_fill(u, bc, ng)
    ql, qr = q[:-1], q[1:]                                            # l.320-321
    wave = [b - a for a, b in zip(ql, qr)]                            # burgers_1D_py: wave = q_r - q_l
    s = [(a + b) / 2 for a, b in zip(ql, qr)]                         #   s = 0.5 (q_r + q_l)
    amdq = [min(x, 0) * w for x, w in zip(s, wave)]                   #   efix off
    apdq = [max(x, 0) * w for x, w in zip(s, wave)]
    LL, UL = ng - 1, ng + mx + 1                                      # l.338-339
    qn = list(q)
    for i in range(LL, UL):                                           # l.343
        qn[i] -= nu * apdq[i - 1]
    for i in range(LL - 1, UL - 1):                                   # l.344
        qn[i] -= nu * amdq[i]
    phi = LIMITERS[lim]
    if phi is not None:                                               # l.359-360: tvd.limit
        nrp = len(wave)
        lw = list(wave)
        for k in range(1, nrp - 1):                                   # tvd.py l.116-137 act on waves 1..nrp-2
            n2 = wave[k] * wave[k]                                    # l.106 wave_norm2
            if n2 == 0:                                               # l.107, l.123-126: masked, r = 0, wave kept
                continue
            dot = wave[k - 1] * wave[k] if s[k] > 0 else wave[k + 1] * wave[k]   # l.113, l.116, l.121
            r = dot / n2                                              # l.124
            lw[k] = phi(r) * wave[k]                                  # l.136-137
        wave = lw
    f = [F(0)] * (mx + 2 * ng)                                        # l.356
    for i in range(LL, UL):                                           # l.372-376 (fwave False), dtdxave = nu
        sabs = abs(s[i - 1])
        om = 1 - sabs * nu
        f[i] += F(1, 2) * sabs * om * wave[i - 1]
    for i in range(LL, UL - 1):                                       # l.379-380
        qn[i] -= nu * (f[i + 1] - f[i])
    return qn[ng:ng + mx]


# ---------------------------------------------------------------------------------------------------------------
# 2. The incremental-form coefficients, on the line (a padded array: periodic wrap or constant extension).
def interface(e: list, j: int, nu: F, lim: str) -> dict:
    """Quantities of interface j (between e[j], e[j+1]); needs e[j-1..j+2]."""
    d = e[j + 1] - e[j]
    s = (e[j] + e[j + 1]) / 2
    sig = 1 if s > 0 else 0
    c = nu * abs(s)
    k = c * (1 - c) / 2
    phi = LIMITERS[lim]
    out = dict(d=d, s=s, sig=sig, c=c, k=k, phi=F(0), p=F(0), upwind=True)
    if d == 0:                       # the wave is 0: no correction flux at all (T_j = 0)
        return out
    up = (e[j] - e[j - 1]) if sig else (e[j + 2] - e[j + 1])
    r = up / d
    ph = F(1) if phi is None else phi(r)
    out["phi"] = ph
    if up != 0:
        out["p"] = ph / r            # T_j = k phi d = k p up
    else:
        out["upwind"] = False        # up = 0 and phi(0) != 0 (only phi = 1): T_j stays on its own jump
    return out


def coefficients(e: list, i: int, nu: F, lim: str) -> tuple:
    """C_i and D_{i-1}, the two coefficients that act on cell i (interfaces i-1 and i)."""
    a, b = interface(e, i - 1, nu, lim), interface(e, i, nu, lim)
    C = (1 - b["sig"]) * b["c"]
    D = a["sig"] * a["c"]
    # -T_i in cell i: on Delta_{i-1} (D) if sigma_i and the upwind jump is nonzero, else on Delta_i (C)
    if b["sig"] and b["upwind"]:
        D += b["k"] * b["p"]
    else:
        C -= b["k"] * b["phi"]
    # +T_{i-1} in cell i: on Delta_i (C) if not sigma_{i-1} and the upwind jump is nonzero, else on Delta_{i-1} (D)
    if not a["sig"] and a["upwind"]:
        C += a["k"] * a["p"]
    else:
        D -= a["k"] * a["phi"]
    return C, D


def padded(u: list, bc: str, pad: int = 3) -> list:
    return ghost_fill(u, bc, pad)


def harten_step(u: list, nu: F, lim: str, bc: str) -> tuple:
    """hartenStep with the coefficients above; returns (v, C, D) with C[i] = C_i, D[i] = D_{i-1} for each cell."""
    e, pad = padded(u, bc), 3
    v, Cs, Ds = [], [], []
    for i in range(pad, pad + len(u)):
        C, D = coefficients(e, i, nu, lim)
        v.append(e[i] + C * (e[i + 1] - e[i]) - D * (e[i] - e[i - 1]))
        Cs.append(C)
        Ds.append(D)
    return v, Cs, Ds


def interface_bounds(u: list, nu: F, lim: str, bc: str) -> list:
    """(C_j, D_j) per interface j of the padded line that touches a real cell (for the class bounds)."""
    e, pad = padded(u, bc), 3
    out = []
    for j in range(pad - 1, pad + len(u)):
        C, _ = coefficients(e, j, nu, lim)          # C_j: from cell j
        _, D = coefficients(e, j + 1, nu, lim)      # D_j: from cell j+1
        out.append((C, D))
    return out


def tv(u: list, bc: str) -> F:
    n = len(u)
    if bc == "periodic":
        return sum(abs(u[(j + 1) % n] - u[j]) for j in range(n))
    return sum(abs(u[j + 1] - u[j]) for j in range(n - 1))


def max_courant(u: list, nu: F, bc: str) -> F:
    """max over interfaces of nu |s| (PyClaw's cfl, classic/solver.py l.347-351, also counts ghost interfaces,
    which with these two BCs carry no other speeds)."""
    q = ghost_fill(u, bc)
    return max(nu * abs(a + b) / 2 for a, b in zip(q[:-1], q[1:]))


def random_data(rng: random.Random, n: int) -> list:
    den = rng.choice([1, 2, 3, 4, 8])
    u = [F(rng.randint(-3 * den, 3 * den), den) for _ in range(n)]
    for _ in range(rng.randint(0, 2)):          # ties (zero waves) and zero speeds (u_{j+1} = -u_j)
        k = rng.randrange(n)
        u[k] = u[k - 1] if rng.random() < 0.5 else -u[k - 1]
    return u


def nu_for(u: list, numax: F, bc: str, rng: random.Random, exact_max: bool) -> F | None:
    m = max_courant(u, F(1), bc)
    if m == 0:
        return None
    nu = numax / m
    if not exact_max:
        nu *= F(rng.randint(1, 16), 16)
    return nu


# ---------------------------------------------------------------------------------------------------------------
def section1() -> None:
    print("\n== 1. Incremental form ==")
    # sympy identity, per sign pattern of (sigma_{i-1}, sigma_i), with phi_{i-1}, phi_i free symbols
    um2, um1, u0, u1, u2, nu, phm, ph0 = sp.symbols("u_m2 u_m1 u_0 u_1 u_2 nu phi_m phi_0")
    ok_all = True
    for sa in (0, 1):
        for sb in (0, 1):
            da, db = u0 - um1, u1 - u0
            sa_, sb_ = (um1 + u0) / 2, (u0 + u1) / 2
            ca = nu * (sa_ if sa else -sa_)
            cb = nu * (sb_ if sb else -sb_)
            ka, kb = ca * (1 - ca) / 2, cb * (1 - cb) / 2
            # the code: u0 - nu max(s_a,0) da - nu min(s_b,0) db - (T_b - T_a), T = k phi Delta
            code = u0 - nu * (sa * sa_) * da - nu * ((1 - sb) * sb_) * db - kb * ph0 * db + ka * phm * da
            up_a = (um1 - um2) if sa else db
            up_b = da if sb else (u2 - u1)
            pa, pb = phm * da / up_a, ph0 * db / up_b
            C = (1 - sb) * (cb - kb * ph0) + (1 - sa) * ka * pa
            D = sa * (ca - ka * phm) + sb * kb * pb
            diff = sp.cancel(sp.together(code - (u0 + C * db - D * da)))
            ok_all &= diff == 0
            check(f"sympy: step == hartenStep, sign pattern (sigma_i-1, sigma_i) = ({sa}, {sb})", diff == 0)
    # random rationals: the transcription equals hartenStep exactly
    rng = random.Random(20261218)
    for lim in LIMITERS:
        for bc in ("periodic", "extrap"):
            bad, n_done, zero_s, sign_change, zero_up = 0, 0, 0, 0, 0
            for _ in range(600):
                n = rng.randint(3, 8)
                u = random_data(rng, n)
                nu = nu_for(u, F(rng.randint(1, 12), 8), bc, rng, exact_max=rng.random() < 0.5)
                if nu is None:
                    continue
                v1 = vendored_step(u, nu, lim, bc)
                v2, _, _ = harten_step(u, nu, lim, bc)
                bad += v1 != v2
                n_done += 1
                e = padded(u, bc)
                ss = [(e[j] + e[j + 1]) / 2 for j in range(len(e) - 1)]
                zero_s += any(x == 0 for x in ss)
                sign_change += any(a * b < 0 for a, b in zip(ss, ss[1:]))
                zero_up += any(not interface(e, j, nu, lim)["upwind"] for j in range(1, len(e) - 2))
            check(f"Fractions: vendored step == hartenStep, {lim}, {bc}", bad == 0,
                  f"{n_done} datasets, {bad} mismatches; with s=0: {zero_s}, sign change: {sign_change}, "
                  f"zero upwind jump under phi(0)!=0: {zero_up}")
    # the bounded (extrap) step is the whole-line step on the constant extension, and TV is the interior TV
    rng = random.Random(7)
    bad = 0
    for _ in range(300):
        u = random_data(rng, rng.randint(3, 7))
        nu = nu_for(u, F(1), "extrap", rng, exact_max=False)
        if nu is None:
            continue
        ext = [u[0]] * 6 + u + [u[-1]] * 6
        line = vendored_step(ext, nu, "mc", "extrap")
        bad += line[6:-6] != vendored_step(u, nu, "mc", "extrap") or any(x != u[0] for x in line[:5]) \
            or any(x != u[-1] for x in line[-5:])
    check("extrap: step == step on a wider constant extension (cells beyond stay constant)", bad == 0, f"{bad} bad")


# ---------------------------------------------------------------------------------------------------------------
class _NumpyInternals(dict):
    """An import table that also answers numpy's own lazy imports. With real numpy, `(limiter > 0).any()` in
    classic/solver.py l.359 imports numpy._core._methods through the calling frame's __import__, which the
    bridge's importer (pyclaw_step._exec) refuses; the order-1 path never reaches that line."""
    def __contains__(self, mod):
        return super().__contains__(mod) or mod.startswith("numpy.")

    def __getitem__(self, mod):
        if mod.startswith("numpy.") and not super().__contains__(mod):
            import importlib
            importlib.import_module(mod)
            return __import__(mod)
        return super().__getitem__(mod)


_PYCLAW = None


def _float_pyclaw() -> dict:
    global _PYCLAW
    if _PYCLAW is None:
        from physverify.solvers import pyclaw_step as ps
        orig = ps._exec
        ps._exec = lambda rel, table, name: orig(rel, _NumpyInternals(table), name)
        try:
            _PYCLAW = ps.pyclaw(False)
        finally:
            ps._exec = orig
    return _PYCLAW


def vendored_float_run(u: list, nu: F, lim: str, bc: str, steps: int = 1) -> list:
    """The vendored ClawSolver1D itself (real numpy, float64), order 2, Python kernel, fixed dt = nu (dx = 1)."""
    P = _float_pyclaw()
    grid = types.SimpleNamespace(num_cells=[len(u)], delta=[1.0], dimensions=["x"], on_lower_boundary=[True],
                                 on_upper_boundary=[True], gauges=[])
    solver = P["ClawSolver1D"](riemann_solver=P["rp"], claw_package="clawpack.pyclaw")
    solver.kernel_language, solver.order, solver.dt_variable = "Python", 2, False
    solver.limiters = TVD_CODE[lim]
    solver.cfl_max = 2.0                                   # read only by accept_reject_step; no value depends on it
    solver.dt_initial = solver.dt = float(nu)
    solver.bc_lower[0] = solver.bc_upper[0] = P["BC"].periodic if bc == "periodic" else P["BC"].extrap
    state = P["State"](types.SimpleNamespace(num_dim=1, grid=grid), solver.num_eqn)
    state.problem_data["efix"] = False
    state.q[0, :] = [float(x) for x in u]
    solution = types.SimpleNamespace(state=state, states=[state], t=state.t, num_aux=state.num_aux)
    solver.evolve_to_time(solution, float(nu) * steps)
    if solver.status["numsteps"] != steps:
        raise RuntimeError(f"took {solver.status['numsteps']} steps, wanted {steps}")
    return [float(x) for x in state.q[0]]


def section1_vendored() -> None:
    print("\n== 1b. Transcription against the vendored code (float64) ==")
    rng = random.Random(42)
    for lim in LIMITERS:
        for bc in ("periodic", "extrap"):
            worst, n_done = 0.0, 0
            for _ in range(40):
                u = [F(rng.randint(-24, 24), 8) for _ in range(rng.randint(3, 8))]
                if rng.random() < 0.5:
                    k = rng.randrange(len(u))
                    u[k] = -u[k - 1]
                m = max_courant(u, F(1), bc)
                if m == 0:
                    continue
                nu = F(float(F(rng.randint(1, 16), 16) / m))      # the float dt, read back exactly
                got = vendored_float_run(u, nu, lim, bc)
                want = vendored_step(u, nu, lim, bc)
                worst = max(worst, max(abs(g - float(w)) for g, w in zip(got, want)))
                n_done += 1
            check(f"vendored ClawSolver1D (float64) == exact transcription, {lim}, {bc}", worst < 1e-12,
                  f"{n_done} runs, max |diff| = {worst:.2e}")


# ---------------------------------------------------------------------------------------------------------------
def section2() -> None:
    print("\n== 2. Bounds ==")
    # (a) the sharp coefficient example: phi_i = 0, c_i = numax, c_{i+1} = 1/2, p_{i+1} = P gives C_i + D_i = numax+P/8
    for lim, P in SUP_PHI.items():
        # positive speeds, nu = 1, cells (i-1, i, i+1, i+2) = (b, a, b, d) with a = numax + delta, b = numax - delta:
        # Delta_{i-1} > 0 > Delta_i so r_i < 0 and phi_i = 0; s_{i-1} = s_i = numax; s_{i+1} = (b + d)/2 = 1/2;
        # r_{i+1} = Delta_i / Delta_{i+1} must give p = P: minmod r <= 1, MC r <= 1/3 (delta = 1/8 resp. 1/16 does it)
        for numax in (1 - P / 8, F(1)):
            delta = F(1, 8) if lim == "minmod" else F(1, 16)
            a, b = numax + delta, numax - delta
            d = 1 - b
            u = [b, a, b, d]                       # periodic: the wrap interface (d, b) has speed 1/2
            nu = F(1)
            cfl = max_courant(u, nu, "periodic")
            e = padded(u, "periodic")
            C1, _ = coefficients(e, 4, nu, lim)       # C_i for cell i = index 1 of u (padded index 4)
            _, D1 = coefficients(e, 5, nu, lim)       # D_i from cell i+1
            info(f"{lim}: u = {[str(x) for x in u]} periodic, nu = 1, max Courant {cfl}: "
                 f"C_i + D_i = {C1 + D1} (numax + P/8 = {numax + P / 8})")
            ok = C1 + D1 == numax + P / 8 and cfl <= numax
            check(f"{lim}: C_i + D_i = numax + P/8 = {numax + P / 8} attained at max Courant {numax}", ok)
            if numax == 1:
                # the bound C + D <= 1 fails here, yet TV falls: a violated bound is no TV rise (for a rise see (d)
                # and Lean's minmod_above_bound_raises_tv: u = [-1/2, -1/2, -3/2, -2], nu = 18/35, TV 3 -> 7411/2450)
                v = vendored_step(u, nu, lim, "periodic")
                t0, t1 = tv(u, "periodic"), tv(v, "periodic")
                want = {"minmod": (F(2), F(11, 8)), "mc": (F(2), F(5, 4))}[lim]
                check(f"{lim}: on that dataset C_i + D_i > 1 but TV falls {t0} -> {t1}", C1 + D1 > 1 and (t0, t1) == want and t1 < t0)
    # (b) random exact sampling at the threshold numax = 1 - P/8: bounds hold, TV does not rise
    rng = random.Random(1)
    for lim, P in SUP_PHI.items():
        numax = 1 - P / 8
        for bc in ("periodic", "extrap"):
            viol, rise, n_done, tight = 0, 0, 0, 0
            for _ in range(1500):
                u = random_data(rng, rng.randint(3, 7))
                nu = nu_for(u, numax, bc, rng, exact_max=rng.random() < 0.7)
                if nu is None:
                    continue
                n_done += 1
                for C, D in interface_bounds(u, nu, lim, bc):
                    viol += not (C >= 0 and D >= 0 and C + D <= 1)
                    tight += C + D == 1
                rise += tv(vendored_step(u, nu, lim, bc), bc) > tv(u, bc)
            check(f"{lim}, {bc}, max Courant <= {numax}: 0<=C, 0<=D, C+D<=1 and no TV rise (random exact)",
                  viol == 0 and rise == 0, f"{n_done} datasets, {viol} bound violations, {rise} TV rises, "
                  f"{tight} interfaces with C+D = 1")
    # (c) structured windows: c_i, c_{i+1} on a grid, at the threshold, both sign orders
    for lim, P in SUP_PHI.items():
        numax = 1 - P / 8
        viol, n_done = 0, 0
        grid = [F(k, 4) for k in range(-8, 9)]
        for w in ((x, y, z, t, q) for x in grid[::2] for y in grid for z in grid for t in grid[::2] for q in grid[::4]):
            u = list(w)
            nu = nu_for(u, numax, "extrap", rng, exact_max=True)
            if nu is None:
                continue
            n_done += 1
            e = padded(u, "extrap")
            C, _ = coefficients(e, 5, nu, lim)
            _, D = coefficients(e, 6, nu, lim)
            viol += not (C >= 0 and D >= 0 and C + D <= 1)
        check(f"{lim}: grid of 5-cell windows at max Courant {numax}: C_j, D_j bounds hold at the middle interface",
              viol == 0, f"{n_done} windows, {viol} violations")
    # (d) exact datasets above the threshold where TV rises in one step (periodic)
    rises = [
        ("minmod", [0, 0, -1, -2], F(2, 3), F(1)),
        ("minmod", [F(-1, 2), F(-1, 2), F(-3, 2), -2], F(18, 35), F(9, 10)),
        ("mc", [0, 0, F(-3, 2), -2], F(4, 7), F(1)),
        ("mc", [0, 0, F(-3, 2), -2], F(16, 35), F(4, 5)),
    ]
    for lim, u, nu, numax in rises:
        u = [F(x) for x in u]
        v = vendored_step(u, nu, lim, "periodic")
        cfl = max_courant(u, nu, "periodic")
        bounds = interface_bounds(u, nu, lim, "periodic")
        worst = max(C + D for C, D in bounds)
        t0, t1 = tv(u, "periodic"), tv(v, "periodic")
        check(f"{lim}: TV rises at max Courant {numax}: u = {[str(x) for x in u]}, nu = {nu}",
              cfl == numax and t1 > t0, f"TV {t0} -> {t1} (+{t1 - t0}); v = {[str(x) for x in v]}; "
                                       f"max C+D = {worst}")
        fl = vendored_float_run(u, nu, lim, "periodic")
        check(f"  ... and the vendored float64 run agrees", max(abs(a - float(b)) for a, b in zip(fl, v)) < 1e-12)
    # near-threshold rises from a float hill-climb, rounded to rationals (minmod 0.88, MC 0.76)
    near = [
        ("minmod", F(22, 25), [F(x, 10000) for x in (-23124, -57681, -92234, -57414, -57072, 31662)]),
        ("mc", F(19, 25), [F(x, 10000) for x in (14132, -15252, -34885, -41321, 40201, 36005)]),
    ]
    for lim, numax, u in near:
        nu = numax / max_courant(u, F(1), "periodic")
        v = vendored_step(u, nu, lim, "periodic")
        t0, t1 = tv(u, "periodic"), tv(v, "periodic")
        check(f"{lim}: TV rises at max Courant {numax} (just above {1 - SUP_PHI[lim] / 8})", t1 > t0,
              f"TV gain {float(t1 - t0):.3e}")
    # (e) phi = 1 (no limiter): an exact periodic dataset where TV rises at max Courant 1/2
    u, nu = [F(2), F(0), F(-2)], F(1, 2)
    v = vendored_step(u, nu, "phi=1", "periodic")
    check("phi=1: u = (2, 0, -2) periodic, nu = 1/2 (max Courant 1/2): TV rises",
          max_courant(u, nu, "periodic") == F(1, 2) and tv(v, "periodic") > tv(u, "periodic"),
          f"TV {tv(u, 'periodic')} -> {tv(v, 'periodic')}; v = {[str(x) for x in v]}")
    fl = vendored_float_run(u, nu, "phi=1", "periodic")
    check("  ... and the vendored float64 run agrees", max(abs(a - float(b)) for a, b in zip(fl, v)) < 1e-12,
          f"{fl}")
    _, C, D = harten_step(u, nu, "phi=1", "periodic")
    info(f"phi=1 on that dataset: C_i = {[str(x) for x in C]}, D_(i-1) = {[str(x) for x in D]}")
    # a smaller-Courant phi = 1 rise
    u2, nu2 = [F(1), F(0), F(0)], F(1, 10)
    v2 = vendored_step(u2, nu2, "phi=1", "periodic")
    info(f"phi=1: u = (1, 0, 0), nu = 1/10 (max Courant {max_courant(u2, nu2, 'periodic')}): "
         f"TV {tv(u2, 'periodic')} -> {tv(v2, 'periodic')}")
    # (f) the algebra of the proof
    c, P_ = sp.symbols("c P")
    k = c * (1 - c) / 2
    check("sympy: c - k*2 = c^2 (so c - k phi >= 0 for 0 <= phi <= 2)", sp.expand(c - 2 * k - c ** 2) == 0)
    check("sympy: 1 - c - P k = (1 - c)(1 - P c / 2) (so c + P k <= 1 for c <= 1, P <= 2)",
          sp.expand(1 - c - P_ * k - (1 - c) * (1 - P_ * c / 2)) == 0)
    check("sympy: max of k on [0, 1] is 1/8 at c = 1/2",
          sp.solve(sp.diff(k, c), c) == [F(1, 2)] and k.subs(c, sp.Rational(1, 2)) == sp.Rational(1, 8))


# ---------------------------------------------------------------------------------------------------------------
def section5() -> None:
    print("\n== 5. Expansion shock, efix off ==")
    u0 = [F(-1)] * 4 + [F(1)] * 4
    for lim in LIMITERS:
        u = list(u0)
        for _ in range(10):
            u = vendored_step(u, F(1, 2), lim, "extrap")
        check(f"{lim}: Riemann (-1, 1), 8 cells, extrap, nu = 1/2: unchanged after 10 exact steps", u == u0)
        fl = vendored_float_run(u0, F(1, 2), lim, "extrap", steps=10)
        check(f"  ... and after 10 steps of the vendored float64 run", fl == [float(x) for x in u0], f"{fl}")
    # with efix on (order-1 part changes at the transonic interface) the jump does move: shown for contrast
    info("efix on is not run here (the brief fixes efix off); the order-1 milestone covers the efix-on Godunov path")


def section5b() -> None:
    """LeVeque 2002, Section 12.3 / Fig. 12.2(c): Riemann (-1, 2), MC, no entropy fix. With dx = 1 and a fixed
    nu, n steps on Riemann data are the grid-refinement sequence at a fixed t (the scheme is scale invariant)."""
    print("\n== 5b. Transonic rarefaction (-1, 2), efix off, nu = 1/3 (max Courant 2/3), vendored float64 ==")
    half, nu = 150, F(1, 3)
    u0 = [F(-1)] * half + [F(2)] * half
    for lim in LIMITERS:
        ex = list(u0)
        for _ in range(4):
            ex = vendored_step(ex, nu, lim, "extrap")
        fl4 = vendored_float_run(u0, nu, lim, "extrap", steps=4)
        check(f"{lim}: vendored float64 == exact transcription after 4 steps", max(abs(a - float(b)) for a, b in zip(fl4, ex)) < 1e-12)
    runs = {(lim, n): vendored_float_run(u0, nu, lim, "extrap", steps=n) for lim in LIMITERS for n in (60, 120)}

    def jump(u):
        i = max(range(len(u) - 1), key=lambda k: abs(u[k + 1] - u[k]))
        return i, u[i], u[i + 1]
    for n in (60, 120):
        i, a, b = jump(runs[("minmod", n)])
        check(f"minmod, {n} steps: a stationary expansion shock at the initial interface, |jump| > 1.6, u_l + u_r ~ 0",
              i == half - 1 and b - a > 1.6 and abs(a + b) < 1e-6, f"u_l = {a:.6f}, u_r = {b:.6f}")
    j60, j120 = (jump(runs[("mc", n)]) for n in (60, 120))
    check("mc: largest jump < 0.1 after 60 steps and shrinks by 120 (the expansion shock is gone)",
          j60[2] - j60[1] < 0.1 and j120[2] - j120[1] < j60[2] - j60[1],
          f"{j60[2] - j60[1]:.4f} -> {j120[2] - j120[1]:.4f}")
    i, a, b = jump(runs[("phi=1", 120)])
    info(f"phi=1 (no limiter), 120 steps: largest jump {b - a:.4f} at interface offset {i - (half - 1)}")


if __name__ == "__main__":
    section1()
    section1_vendored()
    section2()
    section5()
    section5b()
    print()
    if FAILS:
        print(f"{len(FAILS)} check(s) FAILED:")
        for f in FAILS:
            print("  " + f)
        sys.exit(1)
    print("all checks PASS")
