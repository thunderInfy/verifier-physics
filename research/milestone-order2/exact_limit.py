"""Exact checks for EXACT_LIMIT.md: one step of PyClaw classic, order 2, on Burgers, is safe up to
lam = dt/dx max|u| = L = 1 - P/8, and not above. Run from the repo root (about a minute):

    uv run python research/milestone-order2/exact_limit.py

Fractions throughout, except the hill climbs of `overshoot`, whose best data are re-evaluated in fractions. `step` is
our own copy of the step on periodic cells; `against_pyclaw` compares it with the vendored PyClaw code (`exact_step`).
Every function raises AssertionError on a failure; `main` prints what was checked. Seeds are fixed."""
from __future__ import annotations

import random
import sys
from collections import Counter
from fractions import Fraction as Fr
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# name: (PyClaw's number or None, P, phi for r > 0). phi(r) = 0 for r <= 0 is applied in `coefficients`.
LIMITERS = {
    "minmod": (1, 1, lambda r: min(1, r)),
    "PyClaw's Python superbee": (2, 2, lambda r: min(1, 2 * r)),
    "van Leer": (3, 2, lambda r: 2 * r / (1 + r)),
    "MC": (4, 2, lambda r: min((1 + r) / 2, 2, 2 * r)),
    "textbook superbee": (None, 2, lambda r: max(min(1, 2 * r), min(2, r))),
}


def limit(P) -> Fr:
    return 1 - Fr(P) / 8


def tv(u) -> Fr:
    return sum(abs(u[i] - u[i - 1]) for i in range(len(u)))


def interfaces(u, nu, phi):
    """Per interface j (between cells j and j+1, periodic): s_j, c_j, k_j, phi_j, p_j = phi_j / r_j."""
    n, out = len(u), []
    for j in range(n):
        d = u[(j + 1) % n] - u[j]
        s = (u[(j + 1) % n] + u[j]) / 2
        up = u[j] - u[j - 1] if s > 0 else u[(j + 2) % n] - u[(j + 1) % n]
        r = up / d if d != 0 else 0
        f = phi(r) if r > 0 else 0
        c = nu * abs(s)
        out.append((s, c, c * (1 - c) / 2, f, f / r if r > 0 else 0))
    return out


def step(u, nu, phi, efix):
    """One periodic step written as PyClaw does it: fluctuations plus the limited correction flux."""
    n, I = len(u), interfaces(u, nu, phi)
    minus, plus, F = [], [], []
    for j in range(n):
        ql, qr, (s, c, k, f, _) = u[j], u[(j + 1) % n], I[j]
        minus.append(min(s, 0) * (qr - ql))
        plus.append(max(s, 0) * (qr - ql))
        if efix and ql < 0 < qr:
            minus[j], plus[j] = -ql * ql / 2, qr * qr / 2
        F.append(abs(s) * (1 - c) / 2 * f * (qr - ql))
    return [u[i] - nu * (plus[i - 1] + minus[i]) - nu * (F[i] - F[i - 1]) for i in range(n)]


def coefficients(u, nu, phi, efix):
    """C_j and D_j of the note: v_i = u_i + C_i (u_{i+1} - u_i) - D_{i-1} (u_i - u_{i-1})."""
    n, I, C, D = len(u), interfaces(u, nu, phi), [], []
    for j in range(n):
        s, c, k, f, _ = I[j]
        sl, _, kl, _, pl = I[j - 1]
        sr, _, kr, _, pr = I[(j + 1) % n]
        cm, cp = (c, 0) if s <= 0 else (0, c)
        if efix and u[j] < 0 < u[(j + 1) % n]:
            a, b = -nu * u[j], nu * u[(j + 1) % n]
            cm, cp = a * a / (2 * (a + b)), b * b / (2 * (a + b))
        C.append(cm - (k * f if s <= 0 else 0) + (kl * pl if sl <= 0 else 0))
        D.append(cp - (k * f if s > 0 else 0) + (kr * pr if sr > 0 else 0))
    return C, D


def range_case(x, y, z, lam, P, efix):
    """Step 2 for the cell y between x and z: (case, bound on C_i + D_{i-1})."""
    P, sl, sr = Fr(P), x + y, y + z
    if efix and (y < 0 < z or x < 0 < y):
        far = sl if y < 0 else -sr
        return ("fix, neighbour same way", lam / 2 + P / 4) if far <= 0 else ("fix, neighbour opposed", lam / 2 + P / 8)
    if sl > 0 >= sr:
        return "speeds meet", lam
    if sl <= 0 < sr:
        return "speeds part", P / 4
    return "speeds agree", lam + P / 8


def tv_case(w, x, y, z, lam, P, efix):
    """Step 3 for the interface between x and y (outer neighbours w, z): (case, bound on C_j + D_j)."""
    P = Fr(P)
    if efix and x < 0 < y:
        return "fix", lam / 2 + P / 4
    if x + y <= 0:                                      # mirror image: u -> -u, left <-> right
        w, x, y, z = -z, -y, -x, -w
    if not (w + x <= 0 and y + z > 0):
        return "at most one neighbour", lam + P / 8
    return ("both neighbours, u_j >= 0", lam + P / 8) if x >= 0 else ("both neighbours, u_j < 0", lam / 2 + P / 4)


def sample(rng, top):
    """Random periodic rational data with max|u| = top: 5 to 9 cells from one of four generators."""
    n, kind = rng.randint(5, 9), rng.randrange(4)
    if kind == 0:
        u = [Fr(rng.randint(-9, 9)) for _ in range(n)]
    elif kind == 1:                                     # small set: sonic points, equal speeds, flat pieces
        u = [Fr(rng.choice((-4, -2, -1, 0, 1, 2, 4))) for _ in range(n)]
    elif kind == 2:                                     # near-flat pieces: ratios r near 0
        base = [rng.choice((-20, -5, 5, 20)) for _ in range(3)]
        u = [base[i * 3 // n] + Fr(rng.randint(-10, 10), 10) for i in range(n)]
    else:                                               # near the sharp family, either orientation
        e, B = Fr(1, rng.randint(5, 400)), Fr(rng.randint(-10, 60), 100)
        u = [Fr(1), Fr(1), 1 - e] + [B] * (n - 3)
        if rng.random() < 0.5:
            u = [-x for x in reversed(u)]
    m = max(map(abs, u))
    return [x * top / m for x in u] if m else sample(rng, top)


def in_range(u, v) -> bool:
    n = len(u)
    return all(min(t) <= x <= max(t) for i, x in enumerate(v) for t in [(u[i - 1], u[i], u[(i + 1) % n])])


def limiter_conditions():
    """0 <= phi <= 2, phi/r <= P on a grid of r > 0, and phi(r)/r close to P at r = 1/10^6. (The proof is by hand.)"""
    for name, (_, P, phi) in LIMITERS.items():
        for i in range(1, 2001):
            r = Fr(i, 137)
            assert 0 <= phi(r) <= 2 and phi(r) <= P * r, name
        assert P - phi(Fr(1, 10**6)) * 10**6 <= Fr(1, 10**5), name


def against_pyclaw(samples=60, seed=1) -> int:
    """step == the vendored PyClaw step (periodic data padded by three wrapped cells), limiters 1-4, efix off and on."""
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from physverify.solvers.order2 import exact_step
    rng, cells = random.Random(seed), 0
    for name, (number, _, phi) in LIMITERS.items():
        if number is None:
            continue
        for efix in (False, True):
            for nu in (Fr(3, 4), Fr(7, 5)):
                data = [sample(rng, Fr(1)) for _ in range(samples)]
                assert any(x < 0 < y for u in data for x, y in zip(u, u[1:]))
                row = [x for u in data for x in u[-3:] + u + u[:3]]
                out, at = exact_step(row, nu, number, efix), 0
                for u in data:
                    assert out[at + 3:at + 3 + len(u)] == step(u, nu, phi, efix), (name, efix, nu, u)
                    at += len(u) + 6
                    cells += len(u)
    return cells


def sufficiency(samples=1500, seed=2) -> Counter:
    """At lam = L: the incremental form, C, D >= 0, every case bound of steps 2 and 3, (R) and (T)."""
    rng, seen = random.Random(seed), Counter()
    for name, (_, P, phi) in LIMITERS.items():
        L = limit(P)
        for _ in range(samples):
            nu = Fr(rng.randint(1, 30), 10)
            u = sample(rng, L / nu)
            n = len(u)
            for efix in (False, True):
                v, (C, D) = step(u, nu, phi, efix), coefficients(u, nu, phi, efix)
                assert min(C) >= 0 and min(D) >= 0, (name, u)
                for i in range(n):
                    x, y, z, w = u[i - 1], u[i], u[(i + 1) % n], u[(i + 2) % n]
                    assert v[i] == y + C[i] * (z - y) - D[i - 1] * (y - x), (name, u)
                    case, bound = range_case(x, y, z, L, P, efix)
                    assert C[i] + D[i - 1] <= bound <= 1, (name, case, u)
                    seen["R", efix, case] += 1
                    case, bound = tv_case(x, y, z, w, L, P, efix)
                    assert C[i] + D[i] <= bound <= 1, (name, case, u)
                    seen["T", efix, case] += 1
                assert in_range(u, v) and tv(v) <= tv(u), (name, u)
    return seen


def family(nu, e, B=None, ones=2, tail=3):
    """1, ..., 1, 1 - e, B, ..., B with B = 1/nu - 1 unless given."""
    return [Fr(1)] * ones + [1 - e] + [1 / Fr(nu) - 1 if B is None else B] * tail


def sharpness() -> list:
    """Above L with e = nu - L: cell 1 - e ends above 1 and the periodic TV rises, efix off and on."""
    rows = []
    for name, (_, P, phi) in LIMITERS.items():
        L = limit(P)
        for nu in [L + Fr(1, 10**6), L + Fr(1, 1000), L + Fr(1, 100), (L + 1) / 2, Fr(99, 100), Fr(1)]:
            e = nu - L
            u = family(nu, e)
            v = step(u, nu, phi, False)
            assert v == step(u, nu, phi, True)
            assert max(u) == 1 < v[2] and v[-2:] == u[-2:] and tv(v) > tv(u), (name, nu)
            assert nu * max(s for s, *_ in interfaces(u, nu, phi)) == nu       # the wave Courant number is nu too
            if nu == L + Fr(1, 100):
                rows.append((name, nu, e, v[2] - 1, tv(v) - tv(u)))
    return rows


def control(samples=300, seed=3) -> dict:
    """The same random test at lam = 1 has to fail for every limiter: how often a cell or the TV breaks."""
    out = {}
    for name, (_, _, phi) in LIMITERS.items():
        rng, r, t = random.Random(seed), 0, 0
        for _ in range(samples):
            u = sample(rng, Fr(1))
            v = step(u, Fr(1), phi, False)
            r, t = r + (not in_range(u, v)), t + (tv(v) > tv(u))
        assert r and t, name
        out[name] = (r, t)
    return out


def excess(u, v):
    """Largest distance of a new cell outside the range of its three old cells (<= 0: inside)."""
    n = len(u)
    return max(max(x - max(t), min(t) - x) for i, x in enumerate(v) for t in [(u[i - 1], u[i], u[(i + 1) % n])])


def excess_bound(samples=600, seed=4) -> None:
    """For L < lam <= 1 no cell leaves the range by more than (lam - L)^2 / (2 nu), and the data attain it when
    phi(r) = P r near 0 (all but van Leer)."""
    rng = random.Random(seed)
    for name, (_, P, phi) in LIMITERS.items():
        L = limit(P)
        for _ in range(samples):
            nu, lam = Fr(rng.randint(1, 30), 10), L + (1 - L) * Fr(rng.randint(1, 20), 20)
            u = sample(rng, lam / nu)
            for efix in (False, True):
                assert excess(u, step(u, nu, phi, efix)) <= (lam - L) ** 2 / (2 * nu), (name, u)
        if name != "van Leer":
            nu = L + Fr(1, 40)
            e = (nu - L) / nu
            u = family(nu, e, B=1 / nu - 1 + e)
            assert excess(u, step(u, nu, phi, False)) == (nu - L) ** 2 / (2 * nu), name


def excess_at_nine_tenths() -> dict:
    """nu = lam = 9/10, one data set for the P = 2 limiters: how far the third cell ends above 1, its old maximum. The
    fix off and on give the same; for the limiters PyClaw has, the vendored step is compared as well."""
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from physverify.solvers.order2 import exact_step
    nu, out = Fr(9, 10), {}
    u = [Fr(1), Fr(1), Fr(5, 6), Fr(5, 18), Fr(5, 18), Fr(5, 18)]
    assert u == family(nu, Fr(1, 6), B=1 / nu - 1 + Fr(1, 6))       # the data of `excess_bound`, e = (nu - 3/4)/nu
    for name, (number, P, phi) in LIMITERS.items():
        if P != 2:
            continue
        for efix in (False, True):
            v = step(u, nu, phi, efix)
            if number is not None:
                assert exact_step(u[-3:] + u + u[:3], nu, number, efix)[3:-3] == v, (name, efix)
            assert excess(u, v) == v[2] - 1 == out.setdefault(name, v[2] - 1), (name, efix)
    bound = (nu - limit(2)) ** 2 / (2 * nu)
    assert bound == Fr(1, 80)
    assert out == {name: Fr(3, 1040) if name == "van Leer" else bound for name in out} and len(out) == 4
    return out


def wave_courant() -> dict:
    """Step 5's data at wave Courant number 3/4, efix off: max(C_j + D_j), and TV before and after."""
    u = [Fr(x, 1000) for x in (0, 305, 195, -1695, 695, 705, 795, 705, 300)]
    out = {}
    for name in ("PyClaw's Python superbee", "textbook superbee"):
        phi = LIMITERS[name][2]
        nu = Fr(3, 4) / max(abs(s) for s, *_ in interfaces(u, Fr(1), phi))
        C, D = coefficients(u, nu, phi, False)
        out[name] = (max(c + d for c, d in zip(C, D)), tv(u), tv(step(u, nu, phi, False)))
    assert out["PyClaw's Python superbee"][0] == Fr(413, 400)
    assert out["textbook superbee"][0] == Fr(159999, 160000)
    assert all(after < before for _, before, after in out.values())
    return out


def wave_courant_search(samples=4000, seed=5) -> tuple:
    """PyClaw's Python superbee at wave Courant number 3/4, efix off: (data tried, TV rises, max(C_j + D_j) > 1)."""
    rng, phi, rises, over, tried = random.Random(seed), LIMITERS["PyClaw's Python superbee"][2], 0, 0, 0
    base = [0, 305, 195, -1695, 695, 705, 795, 705, 300]
    for i in range(samples):
        u = sample(rng, Fr(1)) if i % 2 else [Fr(x + rng.randint(-60, 60), 1000) for x in base]
        top = max(abs(s) for s, *_ in interfaces(u, Fr(1), phi))
        if not top:
            continue
        nu, tried = Fr(3, 4) / top, tried + 1
        C, D = coefficients(u, nu, phi, False)
        over += max(c + d for c, d in zip(C, D)) > 1
        rises += tv(step(u, nu, phi, False)) > tv(u)
    return tried, rises, over


def measures() -> tuple:
    """Why max|u| and not the wave speed: two data sets."""
    phi, u = LIMITERS["minmod"][2], [Fr(x) for x in (-1, 2, -1, 0)]
    top = max(abs(s) for s, *_ in interfaces(u, Fr(1), phi))
    v = step(u, Fr(7, 8) / top, phi, False)
    assert max(v) == Fr(5, 2) and tv(v) < tv(u)
    w = [Fr(1), Fr(-1)]
    assert all(s == 0 for s, *_ in interfaces(w, Fr(1), phi))
    assert step(w, Fr(10), phi, True) == [-4, 4]
    return v, tv(u), tv(v)


def superbee_difference() -> tuple:
    """SUPERBEE.md's data, with a ratio r = 2: (data, PyClaw's Python superbee, textbook superbee) at nu = 1/4."""
    u, both = [Fr(x) for x in (0, 0, 2, 3, 3, 0, 0)], ("PyClaw's Python superbee", "textbook superbee")
    return (u, *(step(u, Fr(1, 4), LIMITERS[name][2], False) for name in both))


def climb(score, start, rng, rounds) -> list:
    """Hill climb in floats from `start`: change one cell at a time, keep improvements, shrink the move."""
    best, at, size = score(start), start, 0.3
    for _ in range(rounds):
        u = list(at)
        u[rng.randrange(len(u))] += rng.gauss(0, size)
        got = score(u)
        if got > best:
            best, at = got, u
        else:
            size = max(size * 0.995, 1e-4)
    return at


def overshoot(rounds=2500, starts=12, seed=6) -> dict:
    """Minmod at 0.9, efix off: the largest effect found, as a fraction of max|u|. 'lam' fixes nu max|u| = 0.9;
    'wave' fixes nu max|s_j| = 0.9, the number PyClaw controls (range: data of one sign only)."""
    phi, C9 = LIMITERS["minmod"][2], Fr(9, 10)

    def measure(u, by, what):
        nine = C9 if isinstance(u[0], Fr) else 0.9
        top = max(map(abs, u))
        speed = top if by == "lam" else max(abs(u[i] + u[i - 1]) / 2 for i in range(len(u)))
        if speed == 0 or (what == "range" and by == "wave" and min(u) < 0):
            return -1
        v = step(u, nine / speed, phi, False)
        return (excess(u, v) if what == "range" else tv(v) - tv(u)) / top

    out = {}
    for by in ("lam", "wave"):
        for what in ("range", "TV"):
            rng, best = random.Random(seed), (Fr(-1), None)
            for k in range(starts):
                start = ([1.0, 1.0, 0.97, 0.14, 0.14, 0.14] if k == 0 else [0.8, 1.2, 0.78, 0.34, 0.3, 0.3] if k == 1
                         else [rng.uniform(-1 if what == "TV" else 0, 1) for _ in range(rng.randint(5, 8))])
                u = climb(lambda x: measure(x, by, what), start, rng, rounds)
                exact = [Fr(round(x * 10**5), 10**5) for x in u]
                best = max(best, (measure(exact, by, what), exact), key=lambda t: t[0])
            out[by, what] = best
    assert out["lam", "range"][0] <= Fr(1, 2880)
    return out


def main() -> None:
    limiter_conditions()
    print("limiter conditions: hold on the grid, five limiters")
    print(f"our step = PyClaw's step on {against_pyclaw()} cells (limiters 1-4, efix off and on)")
    seen = sufficiency()
    print("at lam = L: form, C, D >= 0, bounds, range and TV hold. Cases met:")
    for (what, efix, case), n in sorted(seen.items()):
        print(f"  ({what}) efix {'on ' if efix else 'off'} {case}: {n}")
    for name, nu, e, up, rise in sharpness():
        print(f"above L: {name}, nu = {nu}, e = {e}: cell ends {float(up):.3e} above 1, TV rises {float(rise):.3e}")
    for name, (r, t) in control().items():
        print(f"control lam = 1: {name}: range broken in {r}, TV in {t} of 300")
    excess_bound()
    print("range excess <= (lam - L)^2/(2 nu) for L < lam <= 1, attained by all but van Leer")
    for name, x in excess_at_nine_tenths().items():
        print(f"lam = 9/10, data 1, 1, 5/6, 5/18, 5/18, 5/18: {name}: third cell 1 + {x}, efix off and on")
    for name, (m, before, after) in wave_courant().items():
        print(f"wave Courant 3/4: {name}: max(C + D) = {m}, TV {float(before)} -> {float(after)}")
    print("wave Courant 3/4, Python superbee: %d data sets, %d TV rises, %d with max(C + D) > 1" % wave_courant_search())
    v, before, after = measures()
    print(f"[-1, 2, -1, 0] at wave Courant 7/8, minmod: {', '.join(map(str, v))}; TV {before} -> {after}")
    print("[1, -1], efix on, nu = 10: -4, 4")
    for title, w in zip(("data", "PyClaw's Python superbee", "textbook superbee"), superbee_difference()):
        print(f"superbee, nu = 1/4: {title}: {', '.join(map(str, w))}")
    for (by, what), (x, u) in overshoot().items():
        print(f"minmod at 0.9 by {by}: {what} excess {float(x):.4e} of max|u| at {[float(c) for c in u]}")


if __name__ == "__main__":
    main()
