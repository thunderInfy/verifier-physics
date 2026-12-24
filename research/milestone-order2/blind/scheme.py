"""One step of a limited second-order scheme for Burgers' equation, periodic cells. Exact on Fractions."""
from fractions import Fraction as F


def phi(name, r):
    if name == "minmod":
        return max(F(0), min(F(1), r))
    if name == "superbee":
        return max(F(0), min(F(1), 2 * r), min(F(2), r))
    if name == "vanleer":
        return (r + abs(r)) / (1 + abs(r))
    if name == "mc":
        return max(F(0), min((1 + r) / 2, F(2), 2 * r))
    raise ValueError(name)


def step(u, nu, limiter, efix):
    n = len(u)
    # interface j lies between cells j and j+1
    W = [u[(j + 1) % n] - u[j] for j in range(n)]
    s = [(u[(j + 1) % n] + u[j]) / 2 for j in range(n)]
    left, right, corr = [], [], []  # left/right-going parts, second-order correction
    for j in range(n):
        a, b = u[j], u[(j + 1) % n]
        if efix and a < 0 < b:
            left.append(-a * a / 2)
            right.append(b * b / 2)
        else:
            left.append(min(s[j], F(0)) * W[j])
            right.append(max(s[j], F(0)) * W[j])
        if W[j] == 0:
            corr.append(F(0))
            continue
        upwind = W[j - 1] if s[j] > 0 else W[(j + 1) % n]
        corr.append(abs(s[j]) * (1 - nu * abs(s[j])) / 2 * phi(limiter, upwind / W[j]) * W[j])
    return [u[i] - nu * (right[i - 1] + left[i]) - nu * (corr[i] - corr[i - 1]) for i in range(n)]
