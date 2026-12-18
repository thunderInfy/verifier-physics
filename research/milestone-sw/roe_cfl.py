"""Exact checks for ROE_CFL.md. Run from the repository root with uv run python research/milestone-sw/roe_cfl.py."""

import sys
from fractions import Fraction as F
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from physverify import schemes
from physverify.expr import intern
from physverify.schemes import replay, systems
from physverify.solvers import pyclaw_step as bridge

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests"))
import sw_corpus as corpus

FILES = {"roe": "broken-shallow-water-roe-order1.json", "hll": "shallow-water-hll-order1.json"}


def read_spec(filename):
    spec = schemes.load(ROOT / "specs/shallow-water" / filename)
    system = systems.read(spec)
    assert system["state"] == ["h", "m"] and system["domain"] == {"h"} and system["params"] == {"g"}
    updates = dict(zip(system["state"], map(intern, system["update"]), strict=True))
    return updates, [intern(e) for e in system["nf"]]


def riemann_module():
    # corpus.step reports only the maximum Courant number. Use the same exact
    # adapter to inspect every speed and fluctuation directly in the pinned solver.
    adapter = SimpleNamespace(empty=bridge._ordered(np.empty), zeros=bridge._ordered(np.zeros),
                              min=np.min, max=np.max, sqrt=corpus.sqrt_exact)
    return bridge._exec(corpus.SW, {"numpy": adapter}, "clawpack.riemann.shallow_1D_py")


def parameters(r, b):
    assert r >= 7 and 0 < b < r and r*r + 1 == 2*b*b, (r, b)
    U = r*b*(r - 1)
    D = F((r + 1)*U - b*(r*r - 1), 2)
    assert D == F(U*(r*r - 1), 2*r) > 0
    assert 2*(U + 1)/D < F(4, r - 1)
    return U, D


def witness(bound):
    """A rational step with depth -1, using at most bit_length(q) recurrence steps for bound p/q."""
    assert bound > 0
    r, b = 7, 5
    for _ in range(bound.denominator.bit_length() + 1):
        U, D = parameters(r, b)
        if 2*(U + 1)/D <= min(bound, 1):
            return r, b, 2/D
        r, b = 3*r + 4*b, 2*r + 3*b
    raise AssertionError(f"construction exceeded its bound for {bound}")


def check(specs, rp, r, b, lam, bound, expected):
    U, D = parameters(r, b)
    h, m = (1, 1, r*r), (-U, -U, r*U)
    u = [F(x, y) for x, y in zip(m, h)]
    S, T = U + 1, F(U, r) + r
    assert corpus.square_means(h) and min(h) > 0
    assert u[2] - u[1] > 2*(1 + r) and not corpus.wet(h, m)
    assert b < T < S == corpus.state_speed(h, m)
    assert 0 < lam*S <= min(bound, 1), (r, lam, bound)
    assert 1 - lam*D == expected, (r, lam, expected)

    state = [{"h": F(x), "m": F(y)} for x, y in zip(h, m)]
    env = {"g": F(1), "lam": lam}
    q = np.array([[bridge.Exact(x) for x in row] for row in (h, m)], dtype=object)
    repeat = (-S, 1 - U)
    speeds = {"roe": [repeat, (-b, b), (-b, b)], "hll": [repeat, (-S, T), (-b, b)]}
    targets = {}
    for solver, (updates, flux) in specs.items():
        tag = (solver, r, b, lam)
        name = corpus.SOLVERS[solver]
        _, s, am, ap = getattr(rp, name)(q, np.roll(q, -1, axis=1), None, None,
                                        {"grav": bridge.Exact(1), "efix": False})
        assert list(map(tuple, s.T)) == speeds[solver], (tag, s)
        assert all(x == 0 for x in (*am[:, 0], *ap[:, 0])), tag
        for j, (lo, hi) in enumerate(s.T):
            k = (j + 1) % 3
            assert lo < hi and lam*max(abs(lo), abs(hi)) <= min(bound, 1), (tag, j)
            if solver == "hll":
                assert lo < u[j] and u[k] < hi, (tag, j)
            pt = dict(env, hL=h[j], mL=m[j], hR=h[k], mR=m[k])
            physical = (m[j], F(m[j]**2, h[j]) + F(h[j]**2, 2))
            for i, e in enumerate(flux):
                assert replay.value(e, pt) == physical[i] + am[i, j], (tag, j, i)

        got = corpus.step(name, h, m, lam)
        assert got["cflmax"] == lam*max(map(abs, s.flat)) == lam*S, (tag, got)
        cells = replay.step(updates, state, env)
        for key in ("h", "m"):
            row = [cell[key] for cell in cells]
            assert row == got[key], (tag, key, row, got[key])
        targets[solver] = got["h"][1]
        if solver == "roe":
            E = (r + 1)*U - D
            assert am[0, 1] == D and ap[0, 2] == -E, tag
            assert got["h"] == [1 + lam*E, expected, r*r - lam*(E - D)], (tag, got)
            assert got["m"] == [-U + lam*b*E, -U + lam*b*D, r*U - lam*b*(E + D)], (tag, got)
        else:
            hat = (r**3 + 1)/(S + T)
            assert got["h"][1] == 1 + lam*S*(hat - 1) and min(got["h"]) > 0, (tag, got)
    return targets


def main():
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    specs = {name: read_spec(path) for name, path in FILES.items()}
    rp = riemann_module()
    half = check(specs, rp, 7, 5, F(1, 422), F(1, 2), F(-149, 211))
    assert half == {"roe": F(-149, 211), "hll": F(37, 31)}, half
    print(f"r=7 CFL=1/2: Roe h'[1]={half['roe']}, HLL h'[1]={half['hll']}")
    eps = F(1, 10**6)
    for r, b in ((7, 5), (41, 29), (239, 169)):
        U, D = parameters(r, b)
        for offset in (-eps, F(0), eps):
            check(specs, rp, r, b, (1 + offset)/D, F(1), -offset)
        print(f"r={r} threshold CFL={(U + 1)/D}: below, at, above PASS")
    for bound in map(F, ("2", "1/2", "1/10", "1/100", "1/1000", "1/1000000")):
        r, b, lam = witness(bound)
        check(specs, rp, r, b, lam, bound, F(-1))
        U, _ = parameters(r, b)
        print(f"C={bound} r={r} lam={lam} CFL={lam*(U + 1)} Roe h'[1]=-1")
    print("PASS: both solvers, all speeds, CFL, depths and momenta")


if __name__ == "__main__":
    main()
