"""Does an entropy fix save a Roe run? The numbers of ROE_EFIX.md, question 2 (binary64, then 50 digits with mpmath).

Order 1, g = dx = 1, two cells with ghost copies. The step is dt = C / max(|u| + sqrt(h)) over the two cells.
Fixes: "none"; "hh1" replaces |a| by delta where |a| < delta; "hh2" replaces it by (a*a/delta + delta)/2 there,
with delta = max(0, a - aL, aR - a) and aL, aR the same characteristic speed in the left and right cell.

    uv run python -B research/milestone-sw/roe_efix.py

A run ends in one of three ways: at the final time; "empty", a depth <= 0; or "collapse", a speed above 10^4 while
both depths are positive. Beyond that speed rounding decides the sign of the depths, so we stop there.
"""
import math
from fractions import Fraction as Q

import numpy as np

SEED, SIZE = 2640, 1000
T1, T2 = 10.0, 40.0  # the final time, and some way beyond it
CFLS = ("1/2", "1/4", "1/10", "1/20", "1/50")
FAST = 1e4
START = (0.25, -0.7, 1.0, 0.1)  # h1, m1, h2, m2 of ROE_RUN.md
MIRROR = (1.0, -1.5, 1.0, 1.5)  # equal depths, opposite velocities, faster than the wave speed


def middle_flux(h, m, k, n, fix):
    """Flux between the arrays of states (h, m) and (k, n)."""
    r, s = np.sqrt(h), np.sqrt(k)
    u, v = m / h, n / k
    w, c = (r * u + s * v) / (r + s), np.sqrt((h + k) / 2)
    dh, dm = k - h, n - m
    f0, f1 = m + n, m * u + h * h / 2 + n * v + k * k / 2
    for sign, al, ar in ((-1, u - r, v - s), (1, u + r, v + s)):
        a = w + sign * c
        alpha = sign * (dm - (w - sign * c) * dh) / (2 * c)
        size = np.abs(a)
        if fix != "none":
            delta = np.maximum(0, np.maximum(a - al, ar - a))
            with np.errstate(divide="ignore", invalid="ignore"):
                inside = delta if fix == "hh1" else (a * a / delta + delta) / 2
            size = np.where(size < delta, inside, size)
        f0 = f0 - size * alpha
        f1 = f1 - size * alpha * a
    return f0 / 2, f1 / 2


def run(starts, cfl, fix="hh1", end=T2):
    """Run every start to time `end`. Arrays, one entry per start: how it ended ("end", "empty", "collapse"), after
    which step, at what time, the smaller depth there, and the largest speed |u| before that step."""
    q = np.array(starts, dtype=float).reshape(-1, 4)
    size = len(q)
    out = {"how": np.full(size, "end", dtype="<U8"), "step": np.zeros(size, int), "time": np.zeros(size),
           "depth": np.zeros(size), "speed": np.zeros(size)}
    live, t, i = np.arange(size), np.zeros(size), 0
    h, m, k, n = q.T
    while len(live):
        i += 1
        u, v = np.abs(m / h), np.abs(n / k)
        out["speed"][live] = np.maximum(out["speed"][live], np.maximum(u, v))
        lam = float(Q(cfl)) / np.maximum(u + np.sqrt(h), v + np.sqrt(k))
        last = t + lam >= end
        lam = np.where(last, end - t, lam)
        f0, f1 = middle_flux(h, m, k, n, fix)
        h, m, k, n = (h - lam * (f0 - m), m - lam * (f1 - m * m / h - h * h / 2),
                      k - lam * (n - f0), n - lam * (n * n / k + k * k / 2 - f1))
        t = t + lam
        d = np.minimum(h, k)
        assert not np.isnan(d).any()
        empty = d <= 0
        fast = ~empty & (np.maximum(np.abs(m), np.abs(n)) > 0)
        fast[fast] = np.maximum(np.abs(m[fast] / h[fast]), np.abs(n[fast] / k[fast])) > FAST
        out["how"][live[empty]], out["how"][live[fast]] = "empty", "collapse"
        out["step"][live], out["time"][live], out["depth"][live] = i, t, d
        go = ~(empty | fast | last)
        live, t, h, m, k, n = (z[go] for z in (live, t, h, m, k, n))
    return out


def precise(q, cfl, fix, end=T2, digits=50):
    """One run in `digits`-digit arithmetic, written separately from `run`: (how, step, time, smaller depth)."""
    from mpmath import mp, mpf, sqrt
    with mp.workdps(digits):
        q = [(mpf(q[0]), mpf(q[1])), (mpf(q[2]), mpf(q[3]))]
        c0, t, i = mpf(Q(cfl).numerator) / Q(cfl).denominator, mpf(0), 0
        while True:
            i += 1
            (h, m), (k, n) = q
            speed = [(a[1] / a[0] - sqrt(a[0]), a[1] / a[0] + sqrt(a[0])) for a in q]
            flux = [(a[1], a[1]**2 / a[0] + a[0]**2 / 2) for a in q]
            lam = min(c0 / max(abs(z) for pair in speed for z in pair), end - t)
            w = (m / sqrt(h) + n / sqrt(k)) / (sqrt(h) + sqrt(k))
            c = sqrt((h + k) / 2)
            a = (w - c, w + c)
            strength = (((w + c) * (k - h) - (n - m)) / (2 * c), ((n - m) - (w - c) * (k - h)) / (2 * c))
            size = []
            for j in (0, 1):
                delta = max(0, a[j] - speed[0][j], speed[1][j] - a[j])
                z = abs(a[j])
                if fix != "none" and z < delta:
                    z = delta if fix == "hh1" else (z * z / delta + delta) / 2
                size.append(z)
            mid = [(flux[0][e] + flux[1][e] - sum(size[j] * strength[j] * a[j]**e for j in (0, 1))) / 2 for e in (0, 1)]
            q = [(h - lam * (mid[0] - flux[0][0]), m - lam * (mid[1] - flux[0][1])),
                 (k - lam * (flux[1][0] - mid[0]), n - lam * (flux[1][1] - mid[1]))]
            t += lam
            d = min(q[0][0], q[1][0])
            how = "empty" if d <= 0 else "collapse" if max(abs(b / a) for a, b in q) > FAST else "end"
            if how != "end" or t >= end:
                return how, i, float(t), float(d)


def sample(size=SIZE, seed=SEED):
    """Wet pairs: depths log-uniform in [1/100, 1], velocities uniform in [-3, 3], kept if u2 - u1 < 2(c1 + c2)."""
    rng, out = np.random.default_rng(seed), []
    while len(out) < size:
        h, k = (10.0 ** rng.uniform(-2, 0, 2)).tolist()
        u, v = rng.uniform(-3, 3, 2).tolist()
        if v - u < 2 * (math.sqrt(h) + math.sqrt(k)):
            out.append((h, h * u, k, k * v))
    return out


def edge_sample(size, seed=SEED + 1):
    """Harder wet pairs: larger depth 1, ratio down to 1e-6, u2 - u1 between 50% and 100% of 2(c1 + c2)."""
    rng = np.random.default_rng(seed)
    h, k = 10.0 ** rng.uniform(-6, 0, size), np.ones(size)
    swap = rng.random(size) < 0.5
    h, k = np.where(swap, k, h), np.where(swap, h, k)
    jump = 2 * (np.sqrt(h) + np.sqrt(k)) * rng.uniform(0.5, 1, size)
    u = rng.uniform(-4, 4, size) - jump / 2
    return np.array([h, h * u, k, k * (u + jump)]).T


def roe_middle_depth(hl, ul, hr, ur):
    """hL + alpha1 = (hL + hR)/2 - sqrt(hL hR)(uR - uL)/(2 c), c = sqrt((hL + hR)/2), g = 1."""
    return (hl + hr) / 2 - math.sqrt(hl * hr) * (ur - ul) / (2 * math.sqrt((hl + hr) / 2))


def tables(say=print):
    for name, start in (("ROE_RUN.md", START), ("mirror", MIRROR)):
        say(f"Start {name} {start}: how the run ends, step, time, smaller depth there")
        for fix, c in ((f, c) for f in ("none", "hh1", "hh2") for c in ("1/2", "1/10", "1/50")):
            r = run([start], c, fix)
            say(f"| {fix} | {c} | {r['how'][0]} | {r['step'][0]} | {r['time'][0]:.4f} | {r['depth'][0]:.3e} |")
    pairs, ends = sample(), {}
    say(f"\nSample of {SIZE}: runs that do not reach the time, by {T1:g} and by {T2:g} (empty + collapse)")
    for fix in ("none", "hh1", "hh2"):
        for c in CFLS:
            r = ends[fix, c] = run(pairs, c, fix)
            bad = r["how"] != "end"
            by = [(int((bad & (r["time"] <= t) & (r["how"] == "empty")).sum()),
                   int((bad & (r["time"] <= t) & (r["how"] == "collapse")).sum())) for t in (T1, T2)]
            top = r["speed"][~bad].max()
            say(f"| {fix} | {c} | {by[0][0]} + {by[0][1]} | {by[1][0]} + {by[1][1]} | {top:.1f} |")
    bad = [set(np.flatnonzero(ends["hh2", c]["how"] != "end").tolist()) for c in CFLS]
    for c, b in zip(CFLS[1:], bad[1:]):
        say(f"hh2: of the {len(bad[0])} that fail at 1/2, {len(bad[0] & b)} fail at {c}; {len(b - bad[0])} new")
    plain = set(np.flatnonzero(ends["none", "1/10"]["how"] != "end").tolist())
    say(f"at 1/10, {len(bad[2] & plain)} of the {len(bad[2])} hh2 failures also fail with no fix")
    return pairs, ends, sorted(bad[0])


def edges(size=100000, say=print):
    pairs = edge_sample(size)
    for c in ("1/2", "1/10"):
        r = run(pairs, c, "hh1", 3.0)
        say(f"hh1, {size} harder pairs to time 3, CFL {c}: {int((r['how'] != 'end').sum())} fail, "
            f"largest speed {r['speed'].max():.1f}")


def confirm(pairs, ends, which, say=print):
    """Repeat in 50 digits every failing hh2 run of the starts that fail at 1/2, and print them."""
    rows = {i: [] for i in which}
    for c in CFLS:
        r, same, gap = ends["hh2", c], 0, 0.0
        todo = [i for i in which if r["how"][i] != "end"]
        for i in todo:
            how, step, t, d = precise(pairs[i], c, "hh2")
            same += (how, step) == (r["how"][i], r["step"][i])
            gap = max(gap, abs(t / r["time"][i] - 1), abs(d / r["depth"][i] - 1))
            rows[i].append(f"{step} {t:.4f} {d:.1e}")
        say(f"50 digits, hh2, CFL {c}: {same} of {len(todo)} end the same way at the same step; largest relative "
            f"gap in time or depth {gap:.0e}")
    say("\nThese starts (number, h1 m1 h2 m2), then step, time, smaller depth in 50 digits at " + ", ".join(CFLS))
    for i in which:
        say(f"{i}: " + " ".join(repr(z) for z in pairs[i]) + "\n    " + " | ".join(rows[i]))


if __name__ == "__main__":
    edges()
    confirm(*tables())
