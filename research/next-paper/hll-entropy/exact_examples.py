"""Exact rational examples where a middle state falls below both input entropies.

Every decision is made on Fractions. s = p/rho^(n/d), so s* < s is compared as
p*^d rho^n < p^d rho*^n. Decimals are printed for reading only.
PVRS takes a square root. Two examples have a rational root. In the third one
the root is replaced by a proved rational upper bound: enlarging a speed turns
the HLL state into a convex combination of the old state with UL or UR, so if
the state is below min(s) at the LARGER speeds it is below min(s) at the exact ones.
(If it were not below at the exact speeds, all three states would lie in the convex
set {rho > 0, p >= m rho^gamma}, and so would the state at the larger speeds.)
"""
from fractions import Fraction as F
from math import isqrt


def cons(g, r, u, p):
    return (r, r * u, p / (g - 1) + r * u * u / 2)


def flux(g, r, u, p):
    E = p / (g - 1) + r * u * u / 2
    return (r * u, r * u * u + p, u * (E + p))


def prim(g, U):
    r, m, E = U
    return r, m / r, (g - 1) * (E - m * m / r / 2)


def hll(g, L, R, sL, sR):
    UL, UR, FL, FR = cons(g, *L), cons(g, *R), flux(g, *L), flux(g, *R)
    return prim(g, tuple((sR * b - sL * a + c - d) / (sR - sL) for a, b, c, d in zip(UL, UR, FL, FR)))


def hllc(g, L, R, sL, sR):
    (rl, ul, pl), (rr, ur, pr) = L, R
    sm = (pr - pl + rl * ul * (sL - ul) - rr * ur * (sR - ur)) / (rl * (sL - ul) - rr * (sR - ur))
    assert sL < sm < sR
    out = []
    for W, s in ((L, sL), (R, sR)):
        U, G = cons(g, *W), flux(g, *W)
        r = W[0] * (s - W[1]) / (s - sm)
        p = W[2] + W[0] * (s - W[1]) * (sm - W[1])
        E = ((s - W[1]) * U[2] - W[2] * W[1] + p * sm) / (s - sm)
        star = (r, r * sm, E)
        # Rankine-Hugoniot across s, with flux of the star state (r sm, r sm^2+p, sm(E+p))
        fs = (r * sm, r * sm * sm + p, sm * (E + p))
        assert all(fs[k] - G[k] == s * (star[k] - U[k]) for k in range(3))
        out.append(prim(g, star))
    return sm, out


def below(g, A, B):
    """s(A) < s(B), exactly."""
    n, d = g.numerator, g.denominator
    assert A[0] > 0 and A[2] > 0
    return A[2]**d * B[0]**n < B[2]**d * A[0]**n


def ratio(g, A, L, R):
    s = lambda W: float(W[2]) / float(W[0])**float(g)
    return s(A) / min(s(L), s(R))


def sqrt_enclosure(z, digits=30):
    """Rational lo <= sqrt(z) <= hi, equal when z is the square of a rational."""
    n, d = isqrt(z.numerator), isqrt(z.denominator)
    if n * n == z.numerator and d * d == z.denominator:
        return F(n, d), F(n, d)
    T = 10**digits
    k = isqrt(z.numerator * T * T // z.denominator)
    lo, hi = F(k, T), F(k + 1, T)
    assert lo * lo <= z <= hi * hi
    return lo, hi


def state(g, rho, u, a):
    return (F(rho), F(u), F(rho) * F(a)**2 / g)


def show(g, name, L, R, sL, sR, A):
    good = below(g, A, L) and below(g, A, R)
    print(f"  {name}: state rho={A[0]} u={A[1]} p={A[2]}")
    print(f"     rho*={float(A[0]):.6g}  p*={float(A[2]):.6g}  sL={float(sL):.6g} sR={float(sR):.6g}  "
          f"s*/min(s)={ratio(g, A, L, R):.6f}  below both inputs (exact): {good}")
    assert good
    assert A[0] <= 10 * max(L[0], R[0])


# HLLC with DAVIS speeds: (gamma, rhoR, aR, w); left state rho=1, a=1.
HLLC_DAVIS = [(F(7, 5), 5, F(7, 5), F(2, 5)), (F(5, 3), 3, F(3, 2), F(1, 2))]
# HLL with PVRS speeds, same layout.
HLL_PVRS = [(F(7, 5), 1, F(1), F(-25, 12)),       # symmetric, root = 3/2
            (F(5, 3), 1, F(1), F(-252, 121)),     # symmetric, root = 17/11
            (F(7, 5), F(5, 2), F(6, 5), F(-4))]   # irrational roots, enclosed


def davis(g, L, R, aL, aR):
    return min(L[1] - aL, R[1] - aR), max(L[1] + aL, R[1] + aR)


def pvrs(g, L, R, aL, aR):
    """Enclosures of the two speeds: (sL_lo, sL_hi), (sR_lo, sR_hi)."""
    ps = max(F(0), (L[2] + R[2]) / 2 - (R[1] - L[1]) * (L[0] + R[0]) * (aL + aR) / 8)
    q = [sqrt_enclosure(1 + (g + 1) / (2 * g) * max(ps / W[2] - 1, F(0))) for W in (L, R)]
    return (L[1] - aL * q[0][1], L[1] - aL * q[0][0]), (R[1] + aR * q[1][0], R[1] + aR * q[1][1])


def main():
    for g, rR, aR, w in HLLC_DAVIS:
        # Frame: contact at rest, so the left cell sees only the left star state.
        L, R = state(g, 1, 0, 1), state(g, rR, w, aR)
        sm, _ = hllc(g, L, R, *davis(g, L, R, F(1), aR))
        L, R = state(g, 1, -sm, 1), state(g, rR, w - sm, aR)
        sL, sR = davis(g, L, R, F(1), aR)
        sm, stars = hllc(g, L, R, sL, sR)
        assert sL < 0 < sR and sm == 0
        print(f"HLLC DAVIS gamma={g}  L(rho,u,p)=({', '.join(map(str, L))})  R=({', '.join(map(str, R))})"
              f"  pR/pL={float(R[2] / L[2]):.4g}")
        show(g, "left star", L, R, sL, sR, stars[0])
        v = hll(g, L, R, sL, sR)
        print(f"     HLL state with the same speeds: s*/min(s)={ratio(g, v, L, R):.6f}")
        assert not (below(g, v, L) and below(g, v, R))
    for g, rR, aR, w in HLL_PVRS:
        L, R = state(g, 1, 0, 1), state(g, rR, w, aR)
        (a, _), (_, b) = pvrs(g, L, R, F(1), aR)
        shift = -(a + b) / 2                       # frame with |sL| = sR, rounded
        shift = F(round(shift * 100), 100)
        L, R = state(g, 1, shift, 1), state(g, rR, w + shift, aR)
        (lo, lo2), (hi2, hi) = pvrs(g, L, R, F(1), aR)
        assert lo2 < 0 < hi2                       # true also for the exact speeds
        exact = lo == lo2 and hi == hi2
        print(f"HLL PVRS gamma={g}  L(rho,u,p)=({', '.join(map(str, L))})  R=({', '.join(map(str, R))})"
              f"  roots {'rational' if exact else 'enclosed to 1e-30, state below is at the outer ends'}")
        A = hll(g, L, R, lo, hi)
        if exact:
            show(g, "middle state", L, R, lo, hi, A)
        else:
            assert below(g, A, L) and below(g, A, R)
            print(f"     rho*={float(A[0]):.6g} p*={float(A[2]):.6g} sL={float(lo):.6g} sR={float(hi):.6g} "
                  f"s*/min(s)={ratio(g, A, L, R):.6f}  below both inputs (exact, by convexity): True")
            assert A[0] <= 10 * max(L[0], R[0])


if __name__ == "__main__":
    main()
