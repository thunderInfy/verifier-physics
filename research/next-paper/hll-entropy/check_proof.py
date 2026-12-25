"""Checks for PROOF.md. Part 1 is exact (Fractions); parts 2-4 are floating-point checks.

1. Large-gamma counterexamples for HLL with DAVIS and EINFELDT, exact.
2. Random test of the identity (1) and of every inequality used in Theorem 1.
3. The symmetric collision: smallest gamma at which each estimate fails (mpmath).
4. Smallest margin in the parts of the colliding case that are not proved.
Usage: uv run --with mpmath python check_proof.py
"""
from fractions import Fraction as F
import numpy as np
import mpmath as mp
from exact_examples import state, hll, below, davis, ratio

mp.mp.dps = 50


def exact_large_gamma():
    print("1. exact, symmetric collision rho=1, a=1, u=+d/-d")
    for g, d in ((F(12), F(1, 10)), (F(11), F(1, 10))):
        L, R = state(g, 1, d, 1), state(g, 1, -d, 1)
        sL, sR = davis(g, L, R, F(1), F(1))
        A = hll(g, L, R, sL, sR)
        print(f"   DAVIS    gamma={g} d={d} rho*={A[0]} p*={A[2]} s*/min(s)={ratio(g, A, L, R):.6f}"
              f" below (exact): {below(g, A, L)}")
        assert below(g, A, L) and below(g, A, R)
    # Roe averages of this pair: u=0, a^2 = 1 + (gamma-1)/2 d^2. gamma=7, d=8/47: a=49/47.
    for g, d, aroe in ((F(7), F(8, 47), F(49, 47)), (F(9), F(3, 8), F(5, 4))):
        assert aroe**2 == 1 + (g - 1) / 2 * d * d
        L, R = state(g, 1, d, 1), state(g, 1, -d, 1)
        s = max(1 - d, aroe)
        A = hll(g, L, R, -s, s)
        print(f"   EINFELDT gamma={g} d={d} rho*={A[0]} p*={A[2]} s*/min(s)={ratio(g, A, L, R):.6f}"
              f" below (exact): {below(g, A, L)}")
        assert below(g, A, L) and below(g, A, R)


def setup(g, a1, a2, p1, p2, W):
    """Side quantities with DAVIS speeds; W=uL-uR, both sides seen from the interface."""
    r1, r2 = g * p1 / a1**2, g * p2 / a2**2
    x1, x2 = np.maximum(a1, a2 + W), np.maximum(a2, a1 + W)
    M1, M2 = r1 * x1, r2 * x2
    Pi = (W + p1 / M1 + p2 / M2) / (1 / M1 + 1 / M2)
    return r1, r2, x1, x2, M1, M2, Pi, (Pi - p1) / M1, (Pi - p2) / M2


def draw(rng, n, g, sign, logmax=6):
    """sign -1: moving apart, +1: colliding. p1 <= p2 without loss (mirror symmetry)."""
    a2 = 10**(rng.uniform(-1, 1, n) * rng.choice([.01, .1, 1, logmax / 2], n))
    p2 = 10**(rng.uniform(0, 1, n) * rng.choice([.01, .1, 1, logmax], n))
    W = sign * (1 + a2) * 10**rng.uniform(-3, 1.5, n)
    return np.ones(n), a2, np.ones(n), p2, W


def checks():
    print("2. random test of the identity and of the steps of Theorem 1 (smallest slack, should be >= -1e-9)")
    rng = np.random.default_rng(3)
    n = 400_000
    for g in (1.05, 1.4, 5 / 3, 3., 5., 11.5, 30.):
        a1, a2, p1, p2, W = draw(rng, n, g, -1)
        r1, r2, x1, x2, M1, M2, Pi, d1, d2 = setup(g, a1, a2, p1, p2, W)
        # identity: direct HLL state (left = side 1 at rest, right = side 2 at u=-W)
        D = x1 + x2 - W
        r = (r1 * x1 + r2 * x2) / D
        mom = p1 - p2 - r2 * x2 * W
        E = p1 / (g - 1) * x1 + x2 * (p2 / (g - 1) + r2 * W * W / 2) + p2 * W
        e = (E / D - (mom / D)**2 / r / 2) / r
        ebar = (M1 * (p1 / r1 / (g - 1) + (Pi**2 - p1**2) / 2 / M1**2)
                + M2 * (p2 / r2 / (g - 1) + (Pi**2 - p2**2) / 2 / M2**2)) / (M1 + M2)
        tau = (M1 * (1 / r1 - d1 / M1) + M2 * (1 / r2 - d2 / M2)) / (M1 + M2)
        scale = (E / D + (mom / D)**2 / r) / r + (Pi**2 + p2**2) / np.minimum(M1, M2)**2
        ident = np.max(np.abs(e - ebar) / scale), np.max(np.abs(tau * r - 1))
        with np.errstate(over="ignore"):
            s1, s2 = p1 / r1**g, p2 / r2**g
        t1, t2, dl = d1 / x1, -d2 / x2, -d2
        two = Pi > p1                                 # else both sides expand
        A = two & (a1 <= a2)                          # Lemma 3
        B = two & (a1 > a2)                           # Lemma 4
        out = [np.min((p2 - Pi) / p2)]
        out.append(np.min(np.where(A, (t2 - t1) / np.maximum(t2, 1e-300), 1)))
        with np.errstate(all="ignore"):
            # Lemma 3 inequality, relative to t^2 because both sides are O(t^3)
            t = rng.uniform(1e-3, 1, n) / g
            K = lambda z: (1 + g * z) * (1 + z)**(1 - g)
            out.append(np.min((2 - g * (g - 1) * t * t - K(t) - K(-t)) / t**2))
            out.append(np.min(np.where(B, 1 - (1 - t1)**(1 - g) * np.minimum(s1, s2) / s1, 1)))
        with np.errstate(divide="ignore"):
            lr = np.log(e * (g - 1)) - (g - 1) * np.log(r) - np.log(np.minimum(s1, s2))
        print(f"   gamma {g:6.3f} identity err {ident[0]:.0e} {ident[1]:.0e}; Pi<=max p {out[0]:+.1e}; "
              f"t1<=t2 {out[1]:+.1e}; K {out[2]:+.1e}; side alone {out[3]:+.1e}; log ratio {lr.min():+.1e};"
              f" cases {A.sum()}/{B.sum()}")
        assert max(ident) < 1e-9 and min(out) > -1e-9 and lr.min() > -1e-9


def lemmas_4_5():
    print("2b. Lemma 4 for colliding states and Lemma 5: smallest slack of the inequality that is used")
    rng = np.random.default_rng(4)
    for g in (1.05, 1.4, 5 / 3, 3., 5., 11.5):
        a1, a2, p1, p2, W = draw(rng, 400_000, g, 1)
        r1, r2, x1, x2, M1, M2, Pi, d1, d2 = setup(g, a1, a2, p1, p2, W)
        use = (Pi <= p2) & (a2 <= a1)
        t, b, c, q = d1 / x1, x1 / a1, a2 / a1, -d2 / a2
        slack = (1 - t) * (1 + g * b * b * t) - (1 - g * q * x2 / a2) * c**(2 * g / (g - 1))
        line = f"   gamma {g:6.3f} Lemma 4 {slack[use].min():+.1e} ({use.sum()} cases)"
        assert slack[use].min() > -1e-9 and t[use].max() < 1
        if g <= 3:
            v, n = 10**rng.uniform(-2, 4, 400_000), g - 1
            f = (1 + n * v / (1 + v) + n * (n + 1) / 2 * v * v - (1 + v)**n) / v**2
            line += f"  Lemma 5 {f.min():+.1e}"
            assert f.min() > -1e-9
        print(line)


def thresholds():
    print("3. symmetric collision, z = rho/rho* in (0,1): smallest gamma with a negative margin")

    def margin(kind, g, z):
        if kind == "davis":                           # x = a + 2d, d = (1-z)x
            if z <= mp.mpf(1) / 2:
                return mp.mpf(1)
            x = mp.sqrt(g) / (2 * z - 1)
        else:                                         # x = d + sqrt(a^2+(g-1)/2 d^2): z x = sqrt(..)
            q = z * z - (g - 1) / 2 * (1 - z)**2
            if q <= 0:
                return mp.mpf(1)
            x = mp.sqrt(g / q)
        t = 1 - z
        return (1 / (g - 1) + t + t * t * x * x / 2 - z**(1 - g) / (g - 1)) / t**3
    zs = [1 - mp.mpf(10)**(-6 + 6 * mp.mpf(k) / 400) for k in range(400)]
    for kind, lo, hi in (("davis", 5, 12), ("einfeldt", 3, 8)):
        lo, hi = mp.mpf(lo), mp.mpf(hi)
        for _ in range(30):
            mid = (lo + hi) / 2
            if min(margin(kind, mid, z) for z in zs) < 0:
                hi = mid
            else:
                lo = mid
        z = min(zs, key=lambda z: margin(kind, hi, z))
        print(f"   {kind:8} gamma0 = {mp.nstr(hi, 8)} at rho/rho* = {mp.nstr(z, 5)}")


def open_part():
    print("4. colliding case, DAVIS: smallest margin (log ratio)/min(dist,1)^4 over 4e6 draws")
    rng = np.random.default_rng(5)
    for g in (1.05, 1.4, 5 / 3, 3., 5., 8., 10.):
        lo = {}
        for _ in range(4):
            a1, a2, p1, p2, W = draw(rng, 1_000_000, g, 1)
            r1, r2, x1, x2, M1, M2, Pi, d1, d2 = setup(g, a1, a2, p1, p2, W)
            tau = (M1 / r1 - d1 + M2 / r2 - d2) / (M1 + M2)
            ebar = ((p1 / r1 * M1 + p2 / r2 * M2) / (g - 1) + (Pi**2 - p1**2) / 2 / M1
                    + (Pi**2 - p2**2) / 2 / M2) / (M1 + M2)
            m = np.minimum(p1 / r1**g, p2 / r2**g)
            f = np.log((g - 1) * ebar) + (g - 1) * np.log(tau) - np.log(m)
            dist = np.abs(np.log10(p2)) + np.abs(np.log10(r2 / r1)) + W
            f = np.where(dist > .02, f / np.minimum(dist, 1)**4, 9)
            good = (x1 >= a1 + d1) & (x2 >= a2 + d2) & (g <= 3)          # Lemma 5
            lem4 = (Pi <= p2) & (a2 < a1)
            R1 = (Pi <= p2) & (a2 >= a1) & ~good
            R2 = (Pi > p2) & ~good
            for k, v in (("Lemma 4", lem4), ("Lemma 5", good & ~lem4), ("open R1", R1), ("open R2", R2)):
                lo[k] = min(lo.get(k, 9), np.min(np.where(v, f, 9)))
        print(f"   gamma {g:6.3f}  " + "  ".join(f"{k} {v:.2e}" for k, v in lo.items()) + "   (9 = empty)")


exact_large_gamma()
checks()
lemmas_4_5()
thresholds()
open_part()
