"""Fidelity of lean/PhysVerify/BurgersOrder2.lean: its coefficients C_j, D_j (`burgersC`, `burgersD`), put into
Harten's incremental form (`hartenStep`, lean/PhysVerify/Harten.lean), give exactly the vendored PyClaw order-2 step
for Burgers (Roe speeds, efix off) on a periodic grid, on seeded rational data, for minmod, MC and phi = 1.

The Lean side is transcribed below in Fractions, each function next to the Lean definition it copies. Lean's
`x / 0 = 0` is `_div`. The step it is compared with, `vendored_step`, is the exact-arithmetic transcription of
classic/solver.py step_hyperbolic (Python branch) with riemann/burgers_1D_py.py and limiters/tvd.py `limit`, copied
from the order-2 scope study (research/milestone-order2/derive.py) and cut down to the periodic boundary.

phi = 1 has phi(0) = 1, outside `burgersStep_form`'s hypothesis `φ 0 = 0`: there the form holds when no nonzero wave
has a zero upwind wave, and `test_burgers_o2_phi1_needs_phi0` shows it fails otherwise (so the hypothesis is needed)."""
from __future__ import annotations

import random
from fractions import Fraction as F

import pytest


def minmod(r):
    """BurgersOrder2.lean `minmod` (l.366): max 0 (min 1 r); tvd.py minmod_limiter."""
    return max(F(0), min(F(1), r))


def mc(r):
    """BurgersOrder2.lean `mc` (l.369): max 0 (min (min (2 r) ((1 + r)/2)) 2); tvd.py mc_limiter."""
    return max(F(0), min(min(2 * r, (1 + r) / 2), F(2)))


def one(r):
    return F(1)


LIMITERS = {"minmod": minmod, "mc": mc, "phi=1": one}


# ---------------------------------------------------------------------------------------------------------------
# The vendored step (periodic), copied from derive.py `ghost_fill` / `vendored_step`.
def vendored_step(u: list, nu: F, phi) -> list:
    ng, mx = 2, len(u)
    q = list(u[-ng:]) + list(u) + list(u[:ng])                        # BC.periodic
    ql, qr = q[:-1], q[1:]
    wave = [b - a for a, b in zip(ql, qr)]                            # burgers_1D_py: wave = q_r - q_l
    s = [(a + b) / 2 for a, b in zip(ql, qr)]                         #   s = 0.5 (q_r + q_l)
    amdq = [min(x, 0) * w for x, w in zip(s, wave)]                   #   efix off
    apdq = [max(x, 0) * w for x, w in zip(s, wave)]
    LL, UL = ng - 1, ng + mx + 1
    qn = list(q)
    for i in range(LL, UL):
        qn[i] -= nu * apdq[i - 1]
    for i in range(LL - 1, UL - 1):
        qn[i] -= nu * amdq[i]
    lw = list(wave)
    for k in range(1, len(wave) - 1):                                 # tvd.py l.116-137
        n2 = wave[k] * wave[k]
        if n2 == 0:                                                   # masked, r = 0, wave kept (it is 0)
            continue
        dot = wave[k - 1] * wave[k] if s[k] > 0 else wave[k + 1] * wave[k]
        lw[k] = phi(dot / n2) * wave[k]
    wave = lw
    f = [F(0)] * (mx + 2 * ng)
    for i in range(LL, UL):
        sabs = abs(s[i - 1])
        f[i] += F(1, 2) * sabs * (1 - sabs * nu) * wave[i - 1]
    for i in range(LL, UL - 1):
        qn[i] -= nu * (f[i + 1] - f[i])
    return qn[ng:ng + mx]


# ---------------------------------------------------------------------------------------------------------------
# The Lean definitions, on ZMod N (index arithmetic mod N).
def _div(x, d):
    return F(0) if d == 0 else x / d                                  # Lean: x / 0 = 0


def b_speed(u, j):
    """`bSpeed` (l.43): (u j + u (j + 1)) / 2."""
    n = len(u)
    return (u[j % n] + u[(j + 1) % n]) / 2


def b_ratio(u, j):
    """`bRatio` (l.46-48): upwind jump over own jump, left if 0 < bSpeed, else right."""
    n = len(u)
    d = u[(j + 1) % n] - u[j % n]
    if 0 < b_speed(u, j):
        return _div(u[j % n] - u[(j - 1) % n], d)
    return _div(u[(j + 2) % n] - u[(j + 1) % n], d)


def bk(c):
    """`bk` (l.60): c (1 - c) / 2."""
    return c * (1 - c) / 2


def b_cour(nu, u, j):
    """`bCour` (l.63): ν |bSpeed u j|."""
    return nu * abs(b_speed(u, j))


def b_p(phi, u, j):
    """`bP` (l.66): φ (bRatio u j) / bRatio u j."""
    r = b_ratio(u, j)
    return _div(phi(r), r)


def burgers_c(phi, nu, u, j):
    """`burgersC` (l.69-71)."""
    a = F(0) if 0 < b_speed(u, j) else b_cour(nu, u, j) - bk(b_cour(nu, u, j)) * phi(b_ratio(u, j))
    b = F(0) if 0 < b_speed(u, j - 1) else bk(b_cour(nu, u, j - 1)) * b_p(phi, u, j - 1)
    return a + b


def burgers_d(phi, nu, u, j):
    """`burgersD` (l.74-76)."""
    a = b_cour(nu, u, j) - bk(b_cour(nu, u, j)) * phi(b_ratio(u, j)) if 0 < b_speed(u, j) else F(0)
    b = bk(b_cour(nu, u, j + 1)) * b_p(phi, u, j + 1) if 0 < b_speed(u, j + 1) else F(0)
    return a + b


def b_corr(phi, nu, u, j):
    """`bCorr` (l.51-52): ν|s|(1 - ν|s|)/2 · (φ (bRatio u j) · (u (j+1) - u j))."""
    n = len(u)
    c = nu * abs(b_speed(u, j))
    return c * (1 - c) / 2 * (phi(b_ratio(u, j)) * (u[(j + 1) % n] - u[j % n]))


def burgers_step(phi, nu, u):
    """`burgersStep` (l.55-57)."""
    n = len(u)
    return [u[i] - nu * (max(b_speed(u, i - 1), 0) * (u[i] - u[(i - 1) % n])
                         + min(b_speed(u, i), 0) * (u[(i + 1) % n] - u[i]))
            - (b_corr(phi, nu, u, i) - b_corr(phi, nu, u, i - 1)) for i in range(n)]


def harten_step(phi, nu, u):
    """Harten.lean `hartenStep` with C = burgersC, D = burgersD: u i + C i Δ_i - D (i-1) Δ_{i-1}."""
    n = len(u)
    return [u[i] + burgers_c(phi, nu, u, i) * (u[(i + 1) % n] - u[i])
            - burgers_d(phi, nu, u, i - 1) * (u[i] - u[(i - 1) % n]) for i in range(n)]


def tv(u):
    n = len(u)
    return sum(abs(u[(j + 1) % n] - u[j]) for j in range(n))


# ---------------------------------------------------------------------------------------------------------------
def random_data(rng: random.Random, n: int) -> list:
    """derive.py `random_data`: small rationals with forced ties (zero waves) and zero speeds (u_{j+1} = -u_j)."""
    den = rng.choice([1, 2, 3, 4, 8])
    u = [F(rng.randint(-3 * den, 3 * den), den) for _ in range(n)]
    for _ in range(rng.randint(0, 2)):
        k = rng.randrange(n)
        u[k] = u[k - 1] if rng.random() < 0.5 else -u[k - 1]
    return u


def max_speed(u):
    return max(abs(b_speed(u, j)) for j in range(len(u)))


def zero_upwind_at_nonzero_wave(u):
    n = len(u)
    for j in range(n):
        d = u[(j + 1) % n] - u[j]
        up = (u[j] - u[(j - 1) % n]) if 0 < b_speed(u, j) else (u[(j + 2) % n] - u[(j + 1) % n])
        if d != 0 and up == 0:
            return True
    return False


THRESHOLD = {"minmod": F(7, 8), "mc": F(3, 4), "phi=1": F(1)}
SEED, CASES = 20261218, 300


def _cases(lim):
    """Seeded (u, nu) pairs, N in 3..9, nu such that nu max|s| is THRESHOLD or a random fraction of it."""
    rng = random.Random(f"{SEED}-{lim}")
    out = []
    while len(out) < CASES:
        u = random_data(rng, rng.randint(3, 9))
        m = max_speed(u)
        if m == 0:
            continue
        top = THRESHOLD[lim] / m
        nu = top if rng.random() < 0.3 else top * F(rng.randint(1, 20), 20)
        out.append((u, nu))
    return out


@pytest.mark.parametrize("lim", ["minmod", "mc"])
def test_burgers_o2_lean_form_equals_vendored_step(lim):
    """For minmod and MC (φ 0 = 0): Lean's burgersStep and hartenStep with burgersC/burgersD both equal the vendored
    step, the coefficients satisfy burgers_coeff_bounds at ν max|s| <= 7/8 (minmod) or 3/4 (MC), and TV does not
    rise (tvd_burgers_minmod / tvd_burgers_mc)."""
    phi = LIMITERS[lim]
    for u, nu in _cases(lim):
        v = vendored_step(u, nu, phi)
        assert burgers_step(phi, nu, u) == v, (lim, u, nu)
        assert harten_step(phi, nu, u) == v, (lim, u, nu)
        for j in range(len(u)):
            C, D = burgers_c(phi, nu, u, j), burgers_d(phi, nu, u, j)
            assert C >= 0 and D >= 0 and C + D <= 1, (lim, u, nu, j, C, D)
        assert tv(v) <= tv(u), (lim, u, nu)


def test_burgers_o2_phi1_form_where_upwind_nonzero():
    """φ = 1 (no limiting): burgersStep equals the vendored step always, and the incremental form holds on every
    dataset where no nonzero wave has a zero upwind wave (the only place φ 0 enters)."""
    phi, used = one, 0
    for u, nu in _cases("phi=1"):
        v = vendored_step(u, nu, phi)
        assert burgers_step(phi, nu, u) == v, (u, nu)
        if not zero_upwind_at_nonzero_wave(u):
            used += 1
            assert harten_step(phi, nu, u) == v, (u, nu)
    assert used >= CASES // 2, used


def test_burgers_o2_phi1_needs_phi0():
    """With φ(0) ≠ 0 the incremental form can differ from the step: here u = [0, 1, 1] has zero upwind waves at
    nonzero waves. So `burgersStep_form`'s hypothesis φ 0 = 0 is not removable for this C, D."""
    u, nu = [F(0), F(1), F(1)], F(1, 2)
    assert zero_upwind_at_nonzero_wave(u)
    assert burgers_step(one, nu, u) == vendored_step(u, nu, one)
    assert harten_step(one, nu, u) != vendored_step(u, nu, one)


def test_burgers_o2_minmod_counterexample_above_threshold():
    """The scope study's example: one minmod step at ν = 18/35 from u = [-1/2, -1/2, -3/2, -2] (ν max|s| = 9/10 > 7/8)
    raises TV from 3 to 7411/2450, so the minmod bound cannot reach 9/10."""
    u = [F(-1, 2), F(-1, 2), F(-3, 2), F(-2)]
    nu = F(18, 35)
    assert nu * max_speed(u) == F(9, 10)
    v = vendored_step(u, nu, minmod)
    assert burgers_step(minmod, nu, u) == v == harten_step(minmod, nu, u)
    assert tv(u) == 3 and tv(v) == F(7411, 2450)
