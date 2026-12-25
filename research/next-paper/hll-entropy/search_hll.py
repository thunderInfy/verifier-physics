"""Search for an entropy violation of the HLL middle state with DAVIS or EINFELDT speeds.

Reduced variables (frame uL=0, scaled rhoL=pL=1): w=uR-uL, rhoR, pR, and gamma.
Floats only guide the search. The reported minima are recomputed with 50 digits.
Every sample with sR > sL counts, also when 0 lies outside (sL, sR).
Usage: uv run --with mpmath python search_hll.py GAMMA SEED
"""
import sys
import numpy as np
import mpmath as mp

mp.mp.dps = 50


def parts(g, w, rR, pR, kind, xp=np):
    """x=uL-sL, y=sR-uR."""
    mx = np.maximum if xp is np else max
    aL, aR = xp.sqrt(g), xp.sqrt(g * pR / rR)
    if kind == "davis":
        return mx(aL, aR - w), mx(aR, aL - w)
    k = xp.sqrt(rR)                      # Roe averages with rhoL=1, uL=0
    u = k * w / (1 + k)
    a = xp.sqrt((aL**2 + k * aR**2) / (1 + k) + (g - 1) / 2 * k * w * w / (1 + k)**2)
    return mx(aL, a - u), mx(aR, u + a - w)


def excess(g, w, rR, pR, kind, xp=np):
    """log of (entropy of U*) / (smaller input entropy); r of U*; D=sR-sL."""
    x, y = parts(g, w, rR, pR, kind, xp)
    D = x + y + w
    r = (x + rR * y) / D
    # v = u of U*; pressure written as a sum of the two sides around v
    M = 1 + rR * y * w - pR
    v = M / (D * r)
    c = g - 1
    p = c / D * (x / c + rR * y * pR / rR / c - pR * w + rR * y * w * w / 2) - c * r * v * v / 2
    if xp is np:
        with np.errstate(all="ignore"):
            f = np.log(p) - g * np.log(r) - np.minimum(0, np.log(pR) - g * np.log(rR))
        return np.where(p > 0, f, -99.0), r, D
    f = mp.log(p) - g * mp.log(r) - min(mp.mpf(0), mp.log(pR) - g * mp.log(rR)) if p > 0 else mp.mpf(-99)
    return f, r, D


def unpack(q):
    lr, lp, t = q
    return t, 10.0**lr, 10.0**lp


def main():
    gam, seed = sys.argv[1], int(sys.argv[2])
    num, den = (gam.split("/") + ["1"])[:2]
    gm = mp.mpf(num) / mp.mpf(den)
    g = float(gm)
    rng = np.random.default_rng(seed)
    for kind in ("davis", "einfeldt"):
        for box in (1, 6):
            # w in units of the sum of sound speeds, signed log scale
            def draw(n):
                lr, lp = rng.uniform(-box, box, (2, n))
                a = np.sqrt(g) + np.sqrt(g * 10.0**(lp - lr))
                t = np.sign(rng.uniform(-1, 1, n)) * 10.0**rng.uniform(-5, 2, n) * a
                return np.array([lr, lp, t])

            def val(q):
                f, r, D = excess(g, *unpack(q), kind)
                return np.where(D > 0, f, np.inf), r
            q = np.hstack([draw(1_000_000) for _ in range(4)])
            f, r = val(q)
            raw = f.min()

            def dist(q):
                return abs(q[0]) + abs(q[1]) + abs(q[2]) / np.sqrt(g)

            # The bound is an equality at equal states and the margin there turned out to
            # vanish to fourth order, so minimise margin / min(dist,1)^4, dist > 0.02.
            # "open" keeps only r above the smaller input density (the unproved half).
            def score(q, tag):
                f, r = val(q)
                d = dist(q)
                ok = d > 0.02
                if tag == "open":
                    ok &= r > np.minimum(1, 10.0**q[0]) * (1 + 1e-9)
                return np.where(ok, f / np.minimum(d, 1)**4, np.inf)
            for tag in ("all", "open"):
                Q = q[:, np.argsort(score(q, tag))[:300]]
                for k in range(120):
                    Y = np.repeat(Q, 30, 1)
                    z = 0.3 * 0.9**k * rng.normal(size=Y.shape)
                    z[2] *= np.abs(Y[2]) + 1e-3
                    z *= np.minimum(1, dist(Y))
                    Y = Y + z
                    Y[:2] = np.clip(Y[:2], -box, box)
                    Y = np.hstack([Q, Y])
                    Q = Y[:, np.argsort(score(Y, tag))[:300]]
                best = None
                for j in range(100):
                    lr, lp, t = (mp.mpf(float(z)) for z in Q[:, j])
                    e, rm, D = excess(gm, t, mp.mpf(10)**lr, mp.mpf(10)**lp, kind, mp)
                    n = e / min(mp.mpf(1), abs(lr) + abs(lp) + abs(t) / mp.sqrt(gm))**4
                    if D > 0 and (best is None or n < best[0]):
                        best = (n, e, lr, lp, t, rm)
                n, e, lr, lp, t, rm = best
                print(f"gamma {gam:5} {kind:8} box 1e{box} {tag:4} float min {raw:+.1e}  50-digit: "
                      f"min margin/dist^4 {mp.nstr(n, 5):>11} (margin {mp.nstr(e, 4):>10}) at rhoR "
                      f"{float(10**lr):.5g} pR {float(10**lp):.5g} w {float(t):.5g} r {float(rm):.5g}"
                      f"{'  VIOLATION' if e < -mp.mpf(10)**-35 else ''}", flush=True)

main()
