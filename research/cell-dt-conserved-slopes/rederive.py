"""Exact check of the one-step failure (rational arithmetic, no third-party packages).

    python3 rederive.py

Shallow water, g = 1.  Five cells: h = (M, M, 1, M, M), u = (-U, -U, 0, U, U) with M = r^2 and
U = F r, so F is the Froude number of the outer cells.  minmod slopes on (h, hu), HLL flux with
Davis speeds, forward Euler.  Two choices of dt:
    cell:  nu dx / max over cells of (|u| + sqrt h)
    face:  nu dx / max over face states of (|u| + sqrt h)
Every depth that occurs is 1 or r^2, so every square root is exact.
"""
from fractions import Fraction as Q
from math import isqrt
import random


def root(x):
    x = Q(x)
    a, b = isqrt(x.numerator), isqrt(x.denominator)
    assert a * a == x.numerator and b * b == x.denominator, x
    return Q(a, b)


def minmod(a, b):
    return Q(0) if a * b <= 0 else (min(a, b) if a > 0 else max(a, b))


def hll(hl, ql, hr, qr):
    """Mass flux, HLL with Davis speeds, g = 1."""
    ul, ur, cl, cr = ql / hl, qr / hr, root(hl), root(hr)
    sl, sr = min(ul - cl, ur - cr), max(ul + cl, ur + cr)
    if sl >= 0:
        return ql
    if sr <= 0:
        return qr
    return (sr * ql - sl * qr + sl * sr * (hr - hl)) / (sr - sl)


def middle(r, F, nu, speed):
    M, U = Q(r) ** 2, Q(F) * r
    h = [M, M, Q(1), M, M]
    q = [-M * U, -M * U, Q(0), M * U, M * U]
    s = lambda v, i: minmod(v[i] - v[i - 1], v[i + 1] - v[i])
    face = {}
    for i in (1, 2, 3):
        for sign in (-1, 1):
            face[i, sign] = (h[i] + sign * s(h, i) / 2, q[i] + sign * s(q, i) / 2)
    cells = max(abs(b / a) + root(a) for a, b in zip(h, q))
    faces = max(abs(b / a) + root(a) for a, b in face.values())
    lam = Q(nu) / (cells if speed == "cell" else faces)
    return 1 - lam * (hll(*face[2, 1], *face[3, -1]) - hll(*face[1, 1], *face[2, -1]))


def hancock(r, F, nu):
    """Same data and slopes, MUSCL-Hancock: face states of each cell moved half a step by the cell's own flux
    difference, then HLL; dt from cells.  Returns (depth of the middle predictor, new middle depth); the new
    depth is None when the predicted middle depth is not positive.  For F >= 1 the outer states do not change
    and the predicted middle momentum is q (h slope 0 gives equal and opposite pressure terms: no change)."""
    M, U = Q(r) ** 2, Q(F) * r
    lam = Q(nu) / (U + r)
    flux = lambda h, q: (q, q * q / h + h * h / 2)
    lo, hi = (Q(1), -M * U / 2), (Q(1), M * U / 2)
    d = [lam / 2 * (a - b) for a, b in zip(flux(*lo), flux(*hi))]
    lo, hi = (lo[0] + d[0], lo[1] + d[1]), (hi[0] + d[0], hi[1] + d[1])
    if lo[0] <= 0:
        return lo[0], None
    # supersonic on both faces (checked), so HLL is the upwind flux and no square root of h is needed
    assert (hi[1] / hi[0]) ** 2 >= hi[0] and hi[1] > 0 and F >= 1
    return lo[0], 1 - lam * (hi[1] - lo[1])


nu = Q(9, 20)
print("M = 16, F = 1, nu = 9/20, dt from cells:", middle(4, 1, nu, "cell"))
print("M = 16, F = 1, nu = 9/20, dt from faces:", middle(4, 1, nu, "face"))

n = 0
for r in range(2, 21):
    for F in (Q(1), Q(3, 2), Q(2), Q(5), Q(20)):
        for v in (Q(1, 100), Q(9, 20), Q(1)):
            assert middle(r, F, v, "cell") == 1 - v * r * r * F / (F + 1)
            n += 1
print(f"new depth = 1 - nu M F/(F+1) for F >= 1: {n} exact cases agree")

n = m = 0
for k in range(51, 301):
    for F in (Q(1), Q(3, 2), Q(2), Q(5), Q(20)):
        r = Q(k, 50)
        if r ** 3 * F / 2 < 1:           # middle face not supersonic: skipped
            continue
        pre, new = hancock(r, F, nu)
        assert pre == 1 - nu * r * r * F / (2 * (F + 1))
        if new is None:
            m += 1
        else:
            assert new == middle(r, F, nu, "cell")
            n += 1
print(f"MUSCL-Hancock, F >= 1: {n} exact cases give the same new depth as forward Euler; in {m} more the predictor depth is already <= 0")

n = 0
for r in range(2, 60):
    for F in (Q(1, 2), Q(2, 3), Q(3, 4), Q(1), Q(2), Q(20)):
        assert middle(r, F, Q(1, 2), "face") > 0
        n += 1
print(f"dt from faces, nu = 1/2: depth stays positive in {n} exact cases of the family")

# Any face states, any slopes: outflow <= 2 a h when a bounds the face speeds.  The faces of one cell
# average to h; outer states are arbitrary.  (Proof in SURVEY.md; this is a check of it.)
rng = random.Random(1)
n, worst = 0, Q(10)
sq = lambda: Q(rng.randint(1, 40), rng.randint(1, 12)) ** 2
vel = lambda: Q(rng.randint(-60, 60), rng.randint(1, 6))
for _ in range(40000):
    a, b, c, d = sq(), sq(), sq(), sq()           # left neighbour, own left, own right, right neighbour
    st = [(x, x * vel()) for x in (a, b, c, d)]
    speed = max(abs(y / x) + root(x) for x, y in st)
    out = hll(*st[2], *st[3]) - hll(*st[0], *st[1])
    new = (b + c) / 2 - Q(1, 2) / speed * out
    assert new >= 0
    worst = min(worst, new / ((b + c) / 2))
    n += 1
print(f"dt from faces, nu = 1/2: {n} random exact cases, smallest new/old depth {float(worst):.4f}")

print("\nsmallest failing M = r^2 on a grid r = k/50, dt from cells, nu = 9/20")
for F in (Q(1, 2), Q(2, 3), Q(7, 10), Q(3, 4), Q(1), Q(2), Q(5), Q(20)):
    hit = next((Q(k, 50) for k in range(51, 5001) if middle(Q(k, 50), F, nu, "cell") <= 0), None)
    law = float((F + 1) / (F * nu)) if F >= 1 else None
    print(f"  F = {str(F):>4}: M = {'none up to 10000' if hit is None else round(float(hit * hit), 3)}",
          "" if law is None else f"  (F+1)/(F nu) = {law:.3f}")
print("For F < 1 and large M the new depth tends to 1 - nu M (3F-2)/(F+1), so the family needs F > 2/3:")
for F in (Q(1, 2), Q(2, 3), Q(3, 4), Q(9, 10)):
    M = Q(1000) ** 2
    print(f"  F = {F}: (1 - depth)/(nu M) = {float((1 - middle(1000, F, nu, 'cell')) / (nu * M)):+.5f},",
          f"formula {float((3 * F - 2) / (F + 1)):+.5f}")
