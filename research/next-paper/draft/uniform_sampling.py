"""How often does a uniform random test see that Rusanov's scheme fails 1% above its bound?

    uv run python research/next-paper/draft/uniform_sampling.py

Burgers' equation, dt/dx = 1, left, middle and right states a, u, b drawn uniformly from [-c, c]. The CFL number is then
at most c. The bound for Rusanov's flux is 1/3; we take c = 1.01/3 and count the triples where raising u lowers the update

    H(a, u, b) = u - F(u, b) + F(a, u),    F(a, b) = (a^2 + b^2)/4 - max(|a|, |b|)*(b - a)/2.

The hand value of that share:

- Let u > 0 be the largest in size: |a|, |b| < u. The slope of H in u is 1 - 2u + (a + b)/2.
- Write a = -u + a', b = -u + b', with a', b' > 0. The slope is negative iff a' + b' < 6(u - 1/3).
- For one u this is a triangle of area 18(u - 1/3)^2. Integrated from 1/3 to c it gives the volume 6 e^3, e = c - 1/3.
- The symmetry (a, u, b) -> (-b, -u, -a) doubles it. The share is 12 e^3/(2c)^3.
- Nothing else counts: if u is not the largest in size, the slope is at least 1 - 2c > 0.
- The outer states cannot fail: raising a or b never lowers H. So these triples are the only failures.

The count below does not use the slope formula. It evaluates H at u - h and u + h. This is a calculation by hand and a
floating-point experiment, not a proof in Lean."""

import numpy as np

C = 1.01 / 3
STEP = 1e-7
BATCHES, BATCH = 20, 1_000_000
ROUNDING = 1e-13                                       # a smaller decrease could be rounding


def flux(a, b):
    return (a**2 + b**2) / 4 - np.maximum(abs(a), abs(b)) * (b - a) / 2


def update(a, u, b):
    return u - flux(u, b) + flux(a, u)


def failures(seed: int) -> int:
    rng = np.random.default_rng(seed)
    count = 0
    for _ in range(BATCHES):
        a, u, b = rng.uniform(-C, C, (3, BATCH))
        count += int((update(a, u + STEP, b) - update(a, u - STEP, b) < -ROUNDING).sum())
    return count


if __name__ == "__main__":
    share = 12 * (C - 1 / 3) ** 3 / (2 * C) ** 3
    print(f"share of failing triples, by hand: {share:.4g}")
    print(f"expected in {BATCHES * BATCH:,} triples: {share * BATCHES * BATCH:.1f}")
    for seed in range(3):
        print(f"seed {seed}: {failures(seed)} failing triples")
