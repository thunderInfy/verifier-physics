"""Exact test of every inequality in PROOF.md at lam*M = 2/3, and of the failing data just above 2/3.
Usage: python3 -I check.py grid | random SEED | need"""
import itertools, random, sys
from fractions import Fraction as Q


def mm(p, q):
    return 0 if p * q <= 0 else (min(p, q) if p > 0 else max(p, q))


def F(a, b):
    return Q(a * a + b * b) / 4 - Q(max(abs(a), abs(b)) * (b - a)) / 2


def faces(w):  # five cells, the middle one is updated: a, b, a', b'
    s = [0] + [mm(w[i] - w[i - 1], w[i + 1] - w[i]) for i in (1, 2, 3)]
    return Q(w[2]) + Q(s[2]) / 2, Q(w[3]) - Q(s[3]) / 2, Q(w[1]) + Q(s[1]) / 2, Q(w[2]) - Q(s[2]) / 2


def need(ok, what, w):
    if not ok:
        sys.exit(f"FAILS: {what} {w}")


def check(w):
    M, u = max(map(abs, w)), w[2]
    if not M:
        return
    a, b, a1, b1 = faces(w)
    P, N = F(a, b1) - F(a1, b1), F(a, b1) - F(a, b)
    dm, dp = u - w[1], w[3] - u
    if dm * dp > 0:
        g = 1 if dm > 0 else -1
        need(a1 * g <= b1 * g <= a * g <= b * g, "order", w)
        need(0 <= g * P <= M * g * (a - a1) <= M * Q(3, 2) * g * dm, "left", w)
        need(0 <= g * N <= M * g * (b - b1) <= M * Q(3, 2) * g * dp, "right", w)
    else:
        need(a == b1 == u, "flat", w)
        g = 1 if dm >= 0 and dp <= 0 else -1
        need(g * P >= 0 and -g * N >= 0 and g * (P - N) <= Q(3, 2) * M * max(abs(dm), abs(dp)), "extremum", w)
    v = u - Q(2, 3) / M * (P - N)
    need(min(w[1:4]) <= v <= max(w[1:4]), "range", w)


n = 0
if sys.argv[1] == "grid":
    for w in itertools.product(range(-4, 5), repeat=5):
        check(w)
        n += 1
elif sys.argv[1] == "random":
    random.seed(int(sys.argv[2]))
    for _ in range(100000):
        B = random.choice((9, 100, 10**6))
        c = random.choice((0, B, -B))
        check([c + random.randint(-B, B) for _ in range(5)])
        n += 1
else:
    for nu in (Q(667, 1000), Q(66667, 100000), Q(2, 3) + Q(1, 10**9)):
        for e in range(60):
            K = 2**e
            w = [K, K, K + 1, K + 2, K + 2]
            a, b, a1, b1 = faces(w)
            if w[2] - nu / (K + 2) * (F(a, b) - F(a1, b1)) < K:
                print(f"nu = {nu}: third cell falls below K at K = {K}")
                break
        else:
            sys.exit(f"no failure found at nu = {nu}")
print(sys.argv[1:], "checked:", n, "no failure" if n else "")
