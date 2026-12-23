"""Checks of ROE_EFIX_BOUND.md: how much water one cell can lose in a step of Roe's scheme with a Harten-Hyman fix.

    uv run python -B research/milestone-sw/roe_efix_bound.py

g = 1, order 1, real arithmetic in the statements. The proofs are in the .md file. This script supports them: it tests
every inequality of the case analysis on random pairs (binary64, the tightest ones again in 60 digits), isolates the
constant of the second fix in exact arithmetic, and runs the families that show the limits cannot be raised.

Scaling: left depth 1, right depth t^2, left velocity u, right velocity v; c = sqrt((1 + t^2)/2), w = Roe velocity,
W = S - u, and F = u + M/2. The main inequality is M <= kappa W.
"""
import math
from fractions import Fraction as Q

import numpy as np

SEED, BATCH, BATCHES = 2668, 200000, 30
KAPPA = {"hh1": 1.5, "hh2": 1.1254155292770}  # hh2: rounded; see `kappa2`
TOL = 1e-9


def fluxes(hl, ul, hr, ur, fix, sqrt=math.sqrt):
    """Depth and momentum flux of one face, straight from the definition. Works for floats, mpmath numbers, and for
    Fractions if `sqrt` is exact."""
    x, y = sqrt(hl), sqrt(hr)
    w, c = (x * ul + y * ur) / (x + y), sqrt((hl + hr) / 2)
    f, g = hl * ul + hr * ur, hl * ul * ul + hl * hl / 2 + hr * ur * ur + hr * hr / 2
    for s in (-1, 1):
        a, al, ar = w + s * c, ul + s * x, ur + s * y
        delta, size = max(0, a - al, ar - a), abs(a)
        if size < delta:
            size = delta if fix == "hh1" else (a * a / delta + delta) / 2
        b = size * ((hr - hl) + s * x * y * (ur - ul) / c) / 2
        f, g = f - b, g - b * a
    return f / 2, g / 2


def flux(*args):
    return fluxes(*args)[0]


def exact_sqrt(z):
    z = Q(z)
    r = Q(math.isqrt(z.numerator), math.isqrt(z.denominator))
    assert r * r == z
    return r


def K(t, sqrt=math.sqrt):
    """8 kappa(t) for the second fix: its loss when both waves use the right cell and the speeds are huge."""
    c = sqrt((1 + t * t) / 2)
    return 9 + 5 * t**2 - 2 * t**3 - t**2 * (1 + t) * (3 - t) / c


# the constant of the second fix, exact arithmetic

def poly_mul(p, q):
    out = [Q(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            out[i + j] += a * b
    return out


def poly_at(p, t):
    return sum(a * t**i for i, a in enumerate(p))


def critical_polynomial():
    """2 (1 + t^2)^3 (5 - 3t)^2 - (6 + 6t - t^2 + 4t^3 - 3t^4)^2, lowest power first: zero where K' = 0, t > 0."""
    one = [Q(1), Q(0), Q(1)]
    a = poly_mul(poly_mul(poly_mul(one, one), one), poly_mul([Q(5), Q(-3)], [Q(5), Q(-3)]))
    b = [Q(6), Q(6), Q(-1), Q(4), Q(-3)]
    b = poly_mul(b, b) + [Q(0)] * len(a)
    return [2 * x - y for x, y in zip(a, b)]


def roots_in(p, lo, hi):
    """Number of distinct real roots in (lo, hi], by Sturm's theorem."""
    def trim(z):
        while z and z[-1] == 0:
            z = z[:-1]
        return z
    chain = [trim(p), trim([i * a for i, a in enumerate(p)][1:])]
    while len(chain[-1]) > 1:
        r, d = chain[-2], chain[-1]
        while len(r) >= len(d):
            k, shift = r[-1] / d[-1], len(r) - len(d)
            r = trim([a - (k * d[i - shift] if i >= shift else 0) for i, a in enumerate(r[:-1])])
        if not r:
            break
        chain.append([-a for a in r])

    def changes(t):
        s = [z > 0 for z in (poly_at(q, t) for q in chain) if z != 0]
        return sum(a != b for a, b in zip(s, s[1:]))
    return changes(lo) - changes(hi)


def kappa2(bits=60):
    """(t*, lower and upper bound of kappa2) as Fractions. t* is the only zero of K' in (0, 1), so the maximum."""
    p = critical_polynomial()
    assert roots_in(p, Q(0), Q(1)) == 1 and poly_at(p, Q(0)) > 0 > poly_at(p, Q(1))
    lo, hi = Q(0), Q(1)
    for _ in range(bits):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if poly_at(p, mid) > 0 else (lo, mid)
    big = 10**40

    def c(t, up):  # sqrt((1 + t^2)/2) rounded down or up
        return Q(math.isqrt(math.floor((1 + t * t) / 2 * big * big)) + up, big)
    # t^2 (1+t)(3-t) and c increase on [0, 1]
    top = 9 + 5 * hi**2 - 2 * lo**3 - lo**2 * (1 + lo) * (3 - lo) / c(hi, 1)
    low = 9 + 5 * lo**2 - 2 * hi**3 - hi**2 * (1 + hi) * (3 - hi) / c(lo, 0)
    return lo, low / 8, top / 8


# the case analysis, on random pairs

def draw(rng, n=BATCH):
    """t, u, v: half of the pairs spread over many sizes, the others near the families that are nearly sharp."""
    t = np.exp(rng.normal(size=n) * rng.choice([0.3, 1, 3], n))
    size = np.exp(rng.uniform(-3, 8, n))
    u = rng.uniform(-1, 1, n) * size
    v = np.where(rng.random(n) < 0.5, rng.uniform(-1, 1, n) * size, u * rng.normal(size=n) + rng.normal(size=n))
    near = rng.random(n) < 0.4
    v = np.where(near, 1 + np.abs(u) - t, v)
    return np.where(near & (rng.random(n) < 0.5), 0.3 * rng.random(n), t), u, v


def cases(t, u, v):
    """{(fix, case): (mask, left side, right side)}: every bound on M used in the proof, by the proof's own cases."""
    c, w, d = np.sqrt((1 + t * t) / 2), (u + t * v) / (1 + t), v - u
    e, E, z = d / (1 + t), t * d / (1 + t), t * d / c
    W = np.maximum(1 + np.abs(u), t + np.abs(v)) - u
    k, n, N, j = c - t, 2 * c - t, e - w, 1 - 2 * t + t * t / c
    l1, l2 = w - c, w + c
    d1 = np.maximum(0, np.maximum(l1 - (u - 1), (v - t) - l1))
    d2 = np.maximum(0, np.maximum(l2 - (u + 1), (v + t) - l2))
    out = {}
    up, down = (d > 0) & (t >= 1), (d > 0) & (t < 1)
    left1, left2, right2 = l1 <= -d1, l2 <= -d2, l2 >= d2
    for fix in ("hh1", "hh2"):
        m = []
        for l, dl in ((l1, d1), (l2, d2)):
            with np.errstate(divide="ignore", invalid="ignore"):
                q = np.where(np.abs(l) < dl, dl if fix == "hh1" else (l * l / dl + dl) / 2, np.abs(l))
            m.append((q - l) / 2)
        M = m[0] * (1 - t * t + z) + m[1] * (1 - t * t - z)
        top = KAPPA[fix]
        out[fix, "all: M <= kappa W"] = (np.ones(len(t), bool), M, top * W)
        out[fix, "1: d <= 0"] = (d <= 0, M, W)
        out[fix, "2a: t >= 1, wave 1 to the left"] = (up & left1, M, W)
        out[fix, "2b: t >= 1, wave 1 fixed"] = (up & ~left1, M, (math.sqrt(2) if fix == "hh1" else 1) * W)
        out[fix, "3a: t < 1, both to the left"] = (down & left2, M, W)
        out[fix, "3b: t < 1, wave 2 to the right, wave 1 to the left"] = (down & right2 & left1, M, W)
        out[fix, "3c: t < 1, wave 2 to the right, wave 1 fixed"] = (
            down & right2 & ~left1, M, (1.5 if fix == "hh1" else 9 / 8) * W)
        both = down & ~left2 & ~right2
        out[fix, "3d: t < 1, wave 2 fixed, wave 1 to the left"] = (both & left1, 2 * u + M, np.full(len(t), 0.25))
        rate = 1.5 - t * t * (1 / c - 0.5) if fix == "hh1" else np.maximum(9 / 8, K(t, np.sqrt) / 8)
        out[fix, "3e: t < 1, both fixed"] = (both & ~left1, M, rate * W)
        # the closed form of M in case 3e
        with np.errstate(divide="ignore", invalid="ignore"):
            if fix == "hh1":
                form = N * (1 - t * t) + n * z
            else:
                form = (1 + t) * (t * n * N / c + j / 4 * ((N + n)**2 / (e + k) + (N - n)**2 / (e - k)))
        out[fix, "3e: closed form"] = (both & ~left1, np.abs(M - form), 1e-6 * W)
    # which cell gives delta (section 3)
    out["", "delta, d > 0, t >= 1: left cell"] = (
        up, np.abs(d1 - np.maximum(0, E + 1 - c)) + np.abs(d2 - (E + c - 1)), 1e-6 * W)
    out["", "delta, d > 0, t < 1: right cell"] = (
        down, np.abs(d1 - (e + k)) + np.abs(d2 - np.maximum(0, e - k)), 1e-6 * W)
    return out, W


def sweep(batches=BATCHES, size=BATCH, seed=SEED):
    """For each case: how many pairs, the largest (left - right)/W, the largest left/W, and the pair of the latter."""
    rng, best = np.random.default_rng(seed), {}
    for _ in range(batches):
        t, u, v = draw(rng, size)
        found, W = cases(t, u, v)
        for name, (mask, left, right) in found.items():
            if mask.any():
                gap, ratio = np.where(mask, (left - right) / W, -np.inf), np.where(mask, left / W, -np.inf)
                i, old = int(np.argmax(ratio)), best.get(name, (0, -np.inf, -np.inf, None))
                where = (float(t[i]), float(u[i]), float(v[i])) if ratio[i] > old[2] else old[3]
                best[name] = (old[0] + int(mask.sum()), max(old[1], float(gap.max())), max(old[2], float(ratio[i])),
                              where)
    return best


def precise_ratio(point, fix, digits=60):
    """M/W = 2 (F - u)/(S - u) in 60 digits, from the definition of the flux."""
    from mpmath import mp, mpf, sqrt
    with mp.workdps(digits):
        t, u, v = map(mpf, point)
        S = max(1 + abs(u), t + abs(v))
        return float(2 * (flux(mpf(1), u, t * t, v, fix, sqrt) - u) / (S - u))


# the families

def loss(t, V, fix, sqrt=math.sqrt):
    """Cells (1, -V), (1, -V), (t^2, V + 1 - t): the loss of the middle one, divided by S = V + 1 and its depth."""
    right = flux(1, -V, t * t, V + 1 - t, fix, sqrt)
    return (right - flux(1, -V, 1, -V, fix, sqrt)) / (V + 1)


def random_rows(fix, cfl, steps=150, rows=2000, cells=6, seed=SEED):
    """Smallest (new depth)/(old depth) over random periodic rows, and how many rows ran all the steps. A row is
    dropped once some depth is below (S/10^5)^2: wave strengths are of size S sqrt(h), fluxes of size S h, so rounding
    then costs about five more digits, and further on it decides the sign."""
    rng = np.random.default_rng(seed)
    h = np.exp(rng.uniform(-9, 0, (rows, cells)))
    m = h * rng.uniform(-1, 1, (rows, cells)) * np.exp(rng.uniform(-1, 3, (rows, 1)))
    low = np.inf
    for _ in range(steps):
        S = (np.abs(m / h) + np.sqrt(h)).max(1)
        keep = h.min(1) > (S / 1e5)**2
        h, m, S = h[keep], m[keep], S[keep, None]
        u, x = m / h, np.sqrt(h)
        k, v, y = (np.roll(q, -1, 1) for q in (h, u, x))
        w, c = (x * u + y * v) / (x + y), np.sqrt((h + k) / 2)
        f0, f1 = h * u + k * v, h * u * u + h * h / 2 + k * v * v + k * k / 2
        for s in (-1, 1):
            a = w + s * c
            delta, q = np.maximum(0, np.maximum(a - u - s * x, v + s * y - a)), np.abs(a)
            with np.errstate(divide="ignore", invalid="ignore"):
                q = np.where(q < delta, delta if fix == "hh1" else (a * a / delta + delta) / 2, q)
            b = q * ((k - h) + s * x * y * (v - u) / c) / 2
            f0, f1 = f0 - b, f1 - b * a
        lam = cfl / S
        new = h - lam * (f0 - np.roll(f0, 1, 1)) / 2
        low = min(low, float((new / h).min()))
        h, m = new, m - lam * (f1 - np.roll(f1, 1, 1)) / 2
    return low, len(h)


def growth(fix, cfl="1/2", starts=48, steps=120, digits=200, seed=SEED):
    """Rows of 2 to 4 cells with ghost copies, in many digits: for each start, the largest S over its start value.
    If this grows without bound the time steps shrink; if it stays bounded time does not stop."""
    from mpmath import mp, mpf, sqrt
    rng, out = np.random.default_rng(seed), []
    with mp.workdps(digits):
        for i in range(starts):
            n = 2 + i % 3
            h = [mpf(z) for z in np.exp(rng.uniform(-5, 0, n)).tolist()]
            u = [mpf(z) for z in (rng.uniform(-1, 1, n) * np.exp(rng.uniform(-0.5, 2))).tolist()]
            first, top, size = None, mpf(1), mpf(Q(cfl).numerator) / Q(cfl).denominator
            for _ in range(steps):
                S = max(abs(b) + sqrt(a) for a, b in zip(h, u))
                first = first or S
                top = max(top, S / first)
                hh, uu = h[:1] + h + h[-1:], u[:1] + u + u[-1:]
                f = [fluxes(hh[j], uu[j], hh[j + 1], uu[j + 1], fix, sqrt) for j in range(n + 1)]
                new = [h[j] - size / S * (f[j + 1][0] - f[j][0]) for j in range(n)]
                assert min(new) > 0
                u = [(h[j] * u[j] - size / S * (f[j + 1][1] - f[j][1])) / new[j] for j in range(n)]
                h = new
            out.append(float(top))
    return out


def main(say=print):
    t, low, top = kappa2()
    say(f"second fix: t* = {float(t):.10f}, kappa2 = {float(low):.12f}, limit 1/kappa2 = {float(1 / top):.10f}")
    say(f"            certified to {float(top - low):.0e}; larger than 9/8: {low > Q(9, 8)}")
    say(f"\n{BATCH * BATCHES} random pairs, binary64: case, pairs, largest (left - right)/W, largest left/W, 60 digits")
    for (fix, name), (count, gap, ratio, where) in sweep().items():
        assert gap <= TOL, (fix, name, gap)
        again = f"{precise_ratio(where, fix):.9f}" if fix and "form" not in name and "3d" not in name else ""
        say(f"| {fix} | {name} | {count} | {gap:.2e} | {ratio:.9f} | {again} |")
    say("\nCells (1, -V), (1, -V), (t^2, V + 1 - t): loss of the middle cell / (S h)")
    for fix, s in (("hh1", 0.01), ("hh1", 0.001), ("hh2", float(t))):
        say(f"| {fix} | t = {s:.4f} | " + " | ".join(f"V = {V:.0e}: {loss(s, V, fix):.8f}" for V in (1e2, 1e4, 1e6)))
    V = Q(10)**4
    h = 1 - Q(8, 9) * loss(Q(1, 7), V, "hh2", exact_sqrt)
    say(f"exact, hh2, t = 1/7, V = 10^4, CFL 8/9: new depth {float(h):.4e}, negative: {h < 0}")
    say("\nRandom periodic rows of 6 cells, 150 steps: smallest new depth / old depth, rows never dropped of 2000")
    for fix, cfl in (("hh1", 0.5), ("hh1", 2 / 3), ("hh2", 0.5), ("hh2", 0.88856)):
        low_h, left = random_rows(fix, cfl)
        say(f"| {fix} | {cfl:.5f} | {low_h:.4f} | {left} |")
    say("\n48 random rows of 2 to 4 cells, 200 digits, CFL 1/2, 120 steps: largest growth of S, rows above 10")
    for fix in ("hh1", "hh2"):
        g = growth(fix)
        say(f"| {fix} | {max(g):.4g} | {sum(z > 10 for z in g)} |")


if __name__ == "__main__":
    main()
