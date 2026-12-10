"""recheck_algebra's polynomials over Q (q_*), used by phi_box_recheck.py and stencil_box_recheck.py, against brute
force: polynomials built from known rational roots with multiplicities (times x^2 + 1 or a positive constant, which
add no real root), so the root count on any interval and the sign on any interval follow from the root list alone.
"""

from __future__ import annotations

import random
from fractions import Fraction as F

import pytest

from physverify import recheck_algebra as A


def _build(c, roots, extra):
    """c * prod (x - r)^m * (x^2 + 1)^extra, low -> high."""
    p = [F(c)]
    for r, m in roots:
        for _ in range(m):
            p = A.q_mul(p, [-F(r), F(1)])
    for _ in range(extra):
        p = A.q_mul(p, [F(1), F(0), F(1)])
    return p


def _inside(x, a, b, closed):
    lo = a is None or (x >= a if closed else x > a)
    hi = b is None or (x <= b if closed else x < b)
    return lo and hi


def _brute_nonneg(c, roots, lo, hi):
    """Sign of p only changes at roots: test lo, hi, every root inside and every midpoint between them."""
    pts = sorted({lo, hi} | {F(r) for r, _ in roots if lo < r < hi})
    probes = pts + [(x + y) / 2 for x, y in zip(pts, pts[1:])]
    p = _build(c, roots, 0)
    return all(A.q_eval(p, x) >= 0 for x in probes)


def _random_case(rng):
    k = rng.randint(0, 4)
    roots = {}
    for _ in range(k):
        roots[F(rng.randint(-12, 12), rng.choice([1, 1, 2, 3, 4]))] = rng.randint(1, 3)
    c = F(rng.choice([-3, -1, 1, 2, 5]), rng.choice([1, 2, 7]))
    return c, sorted(roots.items()), rng.randint(0, 1)


def _ends(rng, roots):
    cands = [F(r) for r, _ in roots] + [F(rng.randint(-15, 15), rng.choice([1, 2, 3]))] * 2
    a, b = rng.choice(cands + [None]), rng.choice(cands + [None])
    return a, b


@pytest.mark.parametrize("seed", range(6))
def test_q_roots_against_the_root_list(seed):
    rng = random.Random(seed)
    for _ in range(80):
        c, roots, extra = _random_case(rng)
        p = _build(c, roots, extra)
        a, b = _ends(rng, roots)
        for closed in (False, True):
            want = sum(1 for r, _ in roots if _inside(F(r), a, b, closed))
            if a is not None and b is not None and b < a:
                want = 0
            assert A.q_roots(p, a, b, closed) == want, (roots, extra, a, b, closed)


@pytest.mark.parametrize("seed", range(6))
def test_q_nonneg_on_against_the_root_list(seed):
    rng = random.Random(100 + seed)
    for _ in range(80):
        c, roots, _ = _random_case(rng)
        cands = [F(r) for r, _ in roots] + [F(rng.randint(-15, 15), rng.choice([1, 2, 3])) for _ in range(2)]
        lo, hi = sorted(rng.sample(cands, 2)) if len(cands) >= 2 else (cands[0], cands[0])
        p = _build(c, roots, 0)
        assert A.q_nonneg_on(p, lo, hi) == _brute_nonneg(c, roots, lo, hi), (c, roots, lo, hi)
        assert A.q_nonneg_on(A.q_mul(p, [F(1), F(0), F(1)]), lo, hi) == _brute_nonneg(c, roots, lo, hi)


def test_double_roots_at_the_ends_and_inside():
    sq = _build(1, [(F(1, 2), 2)], 0)                       # (x - 1/2)^2
    assert A.q_nonneg_on(sq, 0, 1) and A.q_nonneg_on(sq, F(1, 2), 1) and A.q_nonneg_on(sq, 0, F(1, 2))
    assert not A.q_nonneg_on([-x for x in sq], 0, 1)
    assert A.q_nonneg_on([-x for x in sq], F(1, 2), F(1, 2))  # the single point where -(x - 1/2)^2 = 0
    cube = _build(1, [(0, 3)], 0)                           # x^3: >= 0 on [0, 1], not on [-1, 0]
    assert A.q_nonneg_on(cube, 0, 1) and not A.q_nonneg_on(cube, -1, 0)
    # x^2 (x - 1)^2 (2 - x): double roots at 0 (an end) and 1 (inside), a simple root at the end 2
    p = _build(-1, [(0, 2), (1, 2), (2, 1)], 0)
    assert A.q_nonneg_on(p, 0, 2) and not A.q_nonneg_on(p, 0, F(5, 2)) and not A.q_nonneg_on(p, F(3, 2), 3)
    assert A.q_roots(p, 0, 2) == 1 and A.q_roots(p, 0, 2, closed=True) == 3 and A.q_roots(p) == 3
    assert A.q_roots(p, None, 0) == 0 and A.q_roots(p, None, 0, closed=True) == 1


def test_degree_0_and_1_and_empty_intervals():
    assert A.q_nonneg_on([], 0, 1) and A.q_nonneg_on([F(3)], -5, 5) and not A.q_nonneg_on([F(-1)], 0, 0)
    assert A.q_nonneg_on([F(0), F(1)], 0, 7) and not A.q_nonneg_on([F(0), F(1)], F(-1, 9), 7)
    assert A.q_nonneg_on([F(1), F(-1)], 0, 1) and not A.q_nonneg_on([F(1), F(-1)], 0, F(11, 10))
    assert A.q_roots([F(5)]) == 0 and A.q_roots([F(1), F(2)]) == 1 and A.q_roots([F(1), F(2)], 0, None) == 0
    assert A.q_roots([F(0), F(1)], 0, 0) == 0 and A.q_roots([F(0), F(1)], 0, 0, closed=True) == 1
    assert A.q_roots([F(0), F(1)], 1, -1) == 0
    with pytest.raises(A.Undecided):
        A.q_nonneg_on([F(1)], 1, 0)
    with pytest.raises(ValueError):
        A.q_roots([])


def test_arithmetic_gcd_square_free():
    p, q = _build(2, [(1, 2), (F(-1, 3), 1)], 1), _build(-1, [(1, 1), (5, 1)], 0)
    assert A.q_gcd(p, q) == [F(-1), F(1)]                   # x - 1, monic
    quo, rem = A.q_divmod(p, q)
    assert A.q_add(A.q_mul(quo, q), rem) == p and len(rem) < len(q)
    assert A.q_square_free(p) == _build(1, [(1, 1), (F(-1, 3), 1)], 1)
    assert A.q_pow([F(1), F(1)], 3) == [1, 3, 3, 1] and A.q_pow([], 0) == [1] and A.q_pow([], 2) == []
    assert A.q_add([F(1), F(2)], [F(1), F(2)], -1) == [] and A.q_gcd([], []) == []
