"""Calculations behind section 8 of ROE_PRIOR_ART.md (g = 1, flat bottom). They are ours, not the paper's.

Run: python3 research/next-paper/derived-cfl/roe_murillo2010_check.py      (standard library only, a few seconds)
Everything is in exact fractions except `search`, a random floating-point search that proves nothing.
"""
import random
from fractions import Fraction as Q
from math import inf, isqrt, sqrt


def root(x):
    """Exact square root of a rational square."""
    n, d = isqrt(x.numerator), isqrt(x.denominator)
    assert n*n == x.numerator and d*d == x.denominator, x
    return Q(n, d)


def face(L, R, rt=root):
    """Roe speeds and depth jumps (l1, l2, a1, a2) between two states (depth, velocity)."""
    (hl, vl), (hr, vr) = L, R
    a, b, c = rt(hl), rt(hr), rt((hl + hr)/2)
    u = (a*vl + b*vr)/(a + b)
    a2 = (hr - hl + a*b*(vr - vl)/c)/2
    return u - c, u + c, hr - hl - a2, a2


def limits(L, R, rt=root):
    """The paper's limits on dt/dx at one face: Courant (74), then (76) and (77) (inf where they do not apply)."""
    l1, l2, a1, a2 = face(L, R, rt)
    if l1*l2 < 0 and L[0] + a1 < 0:          # subcritical, negative middle depth
        return 1/max(-l1, l2), R[0]/(2*l2*a2), L[0]/(2*l1*a1)
    return 1/max(abs(l1), abs(l2)), inf, inf


def step83(cells, rt=root):
    """Rule (83), the smallest over all faces."""
    return min(min(limits(L, R, rt)) for L, R in zip(cells, cells[1:]))


def new_depth(L, C, R, dt, rt=root):
    """Depth of C after one step of Roe's scheme without entropy fix."""
    l1, l2, a1, a2 = face(L, C, rt)
    m1, m2, b1, b2 = face(C, R, rt)
    return C[0] - dt*(max(l1, 0)*a1 + max(l2, 0)*a2 + min(m1, 0)*b1 + min(m2, 0)*b2)


def wet(L, R, rt=root):
    return R[1] - L[1] < 2*(rt(L[0]) + rt(R[0]))


def speed(cells, rt=root):
    return max(abs(v) + rt(h) for h, v in cells)


def pair76(eps=Q(1, 10**6)):
    """A wet subcritical face close to the least value of (76). Returns the state CFL number (76) allows there."""
    t = Q(1407, 2500)                        # rational points of 2r^2 = a^2 + 1, a close to 1.6872
    a = (2*t*t - 4*t + 1)/(2*t*t - 1)
    r = 1 + t*(a - 1)
    dv = 2*(a + 1)*(1 - eps)
    vl = r - eps - dv/(a + 1)                # first Roe speed is -eps
    L, R = (a*a, vl), (Q(1), vl + dv)
    l1, l2, a1, a2 = face(L, R)
    assert wet(L, R) and l1 == -eps and L[0] + a1 < 0
    dq = R[1] - a*a*vl
    assert l1*a1 + l2*a2 == dq and l2*a2 < dq
    return limits(L, R)[1]*speed([L, R])


def cubic(c):
    return 864*c**3 - 1161*c**2 + 738*c - 343


def supercritical_row():
    """Four cells, each supercritical to the right, for which (83) leaves only the Courant step (74)."""
    a, r = Q(31, 49), Q(41, 49)              # 2r^2 = a^2 + 1
    e = Q(1, 1000)
    vl = a + e
    vc = vl + 2*(a + 1) - e
    vn = 2*r - a
    return [(a*a, vl), (Q(1), vc), (Q(1), vn), (Q(1), vn)]


def search(n=150000, seed=1):
    """Smallest new depth found under (83) for a cell of depth 1 whose two faces are wet and subcritical."""
    rnd = random.Random(seed)
    def draw():
        return [rnd.uniform(-3, 3), rnd.uniform(-3, 3), rnd.uniform(-3, 3), rnd.uniform(-1, 1), rnd.uniform(-1, 1)]
    def value(p):
        a, b = 2.718281828**p[0], 2.718281828**p[1]
        if max(abs(p[3]), abs(p[4])) >= 1:
            return inf
        L, C, R = (a*a, p[2] - 2*(a + 1)*p[3]), (1.0, p[2]), (b*b, p[2] + 2*(b + 1)*p[4])
        f, g = face(L, C, sqrt), face(C, R, sqrt)
        if f[0]*f[1] >= 0 or g[0]*g[1] >= 0:
            return inf
        return new_depth(L, C, R, step83([L, C, R], sqrt), sqrt)
    pool = sorted((value(p), p) for p in (draw() for _ in range(n)))[:30]
    for k in range(60):                      # local refinement of the 30 best
        w = 0.3*0.85**k
        pool = sorted(pool + [(value(q), q) for _, p in pool for q in ([x + rnd.gauss(0, w) for x in p] for _ in range(20))])[:30]
    return pool[0]


if __name__ == "__main__":
    c = pair76()
    assert cubic(2*c) > 0 and cubic(2*c - Q(1, 10**4)) < 0
    print("(76) near its least value, as a state CFL number:", float(c), "| twice that:", float(2*c))

    row = supercritical_row()
    dt = step83(row)
    h = new_depth(*row[:3], dt)
    assert all(v > root(d) for d, v in row) and all(wet(*p) for p in zip(row, row[1:])) and h < 0
    print("supercritical row:", [(str(d), str(v)) for d, v in row])
    print("  dt/dx", dt, "| state CFL", float(dt*speed(row)), "| new depth", h, float(h))

    row = [(Q(1), Q(-1)), (Q(1), Q(5, 2)), (Q(1), Q(-1))]
    dt = step83(row)
    print("section 7's row: dt/dx", dt, "| state CFL", dt*speed(row), "| new depth", new_depth(*row, dt))

    print("search, both faces subcritical: smallest new depth", search()[0])
