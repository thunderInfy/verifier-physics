"""Exact finite checks for ROE_WET.md. Run with uv run python research/milestone-sw/roe_wet.py."""

import sys
from fractions import Fraction as F
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from physverify.solvers import pyclaw_step as bridge

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests"))
import sw_corpus as corpus

WAVE = F(213, 500)
STATE = F(177, 200)
ROE = corpus.SOLVERS["roe"]


def certificates():
    """Four points determine each polynomial of degree at most three."""
    for limit, a, b, c, d in ((WAVE, 168270, 118428, -157151, 91741),
                              (STATE, 139830, 98412, 84621, 78489)):
        assert a > 0 and b > 0 and 4*b*d > c*c
        p, q = limit.as_integer_ratio()
        for r in range(4):
            if limit == WAVE:
                poly = (2*q - p + p*r*r)*(47 + 79*r) - 260*p*r*(1 + r)
            else:
                poly = (q - p + p*r*r)*(47 + 79*r) + 130*(q*(1 + 2*r) - 2*p*r*(1 + r))
            t = 10*r - 17
            assert 1000*poly == (a*r + b)*t*t + c*t + d
            assert 130**2*(1 + r*r) == 2*(47 + 79*r)**2 + 2*(79 - 47*r)**2


def riemann():
    # The full step exposes only cflmax. Inspect waves and both fluctuations
    # separately using the same exact array and root adapters as corpus.step.
    adapter = SimpleNamespace(empty=bridge._ordered(np.empty), zeros=bridge._ordered(np.zeros),
                              min=np.min, max=np.max, sqrt=corpus.sqrt_exact)
    module = bridge._exec(corpus.SW, {"numpy": adapter}, "clawpack.riemann.shallow_1D_py")
    return getattr(module, ROE)


def loss(r, b, d, u, s1, s2, left, coverage):
    """Loss per target depth in physical speed units. u points out of the target, in units of c."""
    assert r > 0 and 2*b*b == 1 + r*r and d < 2*(1 + r)
    z = b*b - r*d/(2*b)
    assert z > b*b - r*(1 + r)/b >= b*b - 2*r >= F(-3, 2)
    coverage.add(("middle", (z > 0) - (z < 0)))
    if left:
        value = (max(s1, 0) - max(s2, 0))*z + max(s2, 0) - max(s1, 0)*r*r
    else:
        value = (min(s1, 0) - min(s2, 0))*z - min(s1, 0) + min(s2, 0)*r*r
    speed = max(abs(s1), abs(s2))
    assert value < F(5, 2)*speed

    # Independent reflected form used for the stronger bounds.
    c = (s2 - s1)/(2*b)
    x = r*d/(1 + r)
    w = u + x
    k = (1 + r)/(2*b)
    assert c > 0 and x < 2*r and k <= 1 and z == b*b - k*x
    assert (w - b, w + b) == ((-s2/c, -s1/c) if left else (s1/c, s2/c))
    face_factor = b*(2 - r)
    D = value/c
    if w <= -b:
        assert D == (1 + r)*(r*w - u)
    elif w >= b:
        assert D == 0
    else:
        assert D == k*(b - w)*(face_factor - u - (b - w))
    assert D <= k*max(face_factor - u, 0)**2/4
    W = (1 - r*r)/2 + r*(1 + r)/b
    T = 2*b*W/(1 + b + 2*r)
    assert 1 - z < W < 1/WAVE and T < 1/STATE
    if u*u <= 2:
        assert value <= speed*max(1, F(1, 2) - min(u, 0))
    elif u > 0:
        assert D <= 0
    else:
        assert D <= max(1, T)*(1 - u)
    return z, value


def audit(rp, h, m, coverage):
    """Compare both orientations at every interface, then reconstruct all cell updates."""
    h, m = tuple(map(F, h)), tuple(map(F, m))
    assert corpus.square_means(h) and corpus.wet(h, m)
    n = len(h)
    c = list(map(corpus.root, h))
    u = [v/y for v, y in zip(m, h)]
    q = np.array([[bridge.Exact(v) for v in row] for row in (h, m)], dtype=object)
    waves, speeds, am, ap = rp(q, np.roll(q, -1, axis=1), None, None,
                               {"grav": bridge.Exact(1), "efix": False})
    M = corpus.state_speed(h, m)
    S = F(0)
    rates = [F(0)]*n
    for j in range(n):
        nxt = (j + 1) % n
        mean = (c[j]*u[j] + c[nxt]*u[nxt])/(c[j] + c[nxt])
        cb = corpus.root((h[j] + h[nxt])/2)
        s1, s2 = mean - cb, mean + cb
        assert (s1, s2) == tuple(speeds[:, j]) and s1 < s2
        coverage.add(("speeds", (s1 > 0) - (s1 < 0), (s2 > 0) - (s2 < 0)))
        assert cb <= (h[j] + h[nxt])/(c[j] + c[nxt])
        S = max(S, abs(s1), abs(s2))
        du = u[nxt] - u[j]
        assert m[nxt] - m[j] - mean*(h[nxt] - h[j]) == c[j]*c[nxt]*du
        zr, right = loss(c[nxt]/c[j], cb/c[j], du/c[j], u[j]/c[j], s1, s2, False, coverage)
        zl, left = loss(c[j]/c[nxt], cb/c[nxt], du/c[nxt], -u[nxt]/c[nxt], s1, s2, True, coverage)
        middle = zr*h[j]
        assert middle == zl*h[nxt] == h[j] + waves[0, 0, j] == h[nxt] - waves[0, 1, j]
        assert right*h[j] == am[0, j] and left*h[nxt] == ap[0, j]
        assert right*h[j] + left*h[nxt] == m[nxt] - m[j]
        rates[j] += right
        rates[nxt] += left

    assert 0 < S <= M
    for i, rate in enumerate(rates):
        assert rate*WAVE < S and rate*STATE < M
        if u[i]**2 <= 2*h[i]:
            assert rate <= 2*S and rate <= c[i] + abs(u[i])

    def step(lam):
        out = corpus.step(ROE, h, m, lam)
        assert out["cflmax"] == lam*S
        assert out["h"] == [y*(1 - lam*rate) for y, rate in zip(h, rates)]
        if lam*S <= WAVE or lam*M <= STATE:
            assert min(out["h"]) > 0
        return out["h"]

    for lam in (F(1, 5)/S, F(1, 5)/M, WAVE/S, STATE/M, F(1, 2)/M):
        step(lam)
    return S, M, step


def data(roots, velocities):
    h = tuple(F(r)**2 for r in roots)
    return h, tuple(y*v for y, v in zip(h, velocities, strict=True))


def main():
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    certificates()
    rp = riemann()
    coverage = set()
    cases = {(row["h"], row["m"]) for row in corpus.generated()}
    cases.update([data((1,), (2,)), data((1, 1), (-1, 1)), data((1, 1), (-2, 0)),
                  data((1, 1), (0, 2)), data((1, 1), (-2, 2 - F(1, 10**9)))])
    assert not corpus.wet(*data((1, 1), (-2, 2)))
    for h, m in sorted(cases):
        audit(rp, h, m, coverage)
    assert all(("speeds", *pair) in coverage for pair in [(-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1)])
    assert all(("middle", sign) in coverage for sign in [-1, 0, 1])
    print(f"PASS certificates, both fluctuations and CFL endpoints on {len(cases)} wet grids")

    r2 = corpus.WITNESSES[1]
    S, M, step = audit(rp, r2["h"], r2["m"], coverage)
    assert (S, M) == (F(6529, 80), 169)
    assert r2["lam"]*S == F(1, 2) and r2["lam"]*M == F(6760, 6529) > 1
    assert step(r2["lam"])[0] == F(-76552271, 535378)
    assert step(F(1, 338))[0] == F(474352511, 1108640)
    threshold = F(532701520, 591050529)/M
    assert threshold*S == F(257249129, 591050529) and step(threshold)[0] == 0
    r3 = corpus.R3
    S, M, step = audit(rp, r3["h"], r3["m"], coverage)
    assert r3["lam"]*M == 1 and r3["lam"]*S == F(181, 189)
    assert tuple(step(r3["lam"])) == corpus.R3_ROE_H
    print("PASS R2 wave vs state half, zero threshold, R3 state one")

    r, b = F(79, 47), F(65, 47)
    W = (1 - r*r)/2 + r*(1 + r)/b
    assert 2*b*b == 1 + r*r and W == F(336798, 143585) > 2
    assert 2*b*W/(1 + b + 2*r) == F(12474, 11045) > 1
    a = F(9999, 10000)
    h, m = data((47, 79), (-65 - 158*a, -65 + 94*a))
    jump = m[1]/h[1] - m[0]/h[0]
    assert -252 < jump == 252*a < 252
    S, M, step = audit(rp, h, m, coverage)
    assert S == 130 and M == 112 + 158*a
    assert step(F(427, 1000)/S)[0] == F(-1038846587, 325000000)
    assert step(F(886, 1000)/M)[0] == F(-410071633, 337480250)
    print("PASS two wet cells, negative depth at wave 0.427 and separately at state 0.886")


if __name__ == "__main__":
    main()
