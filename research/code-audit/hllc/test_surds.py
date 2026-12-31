"""Sums of square roots decide "exactly 0" (surds.py; PROPERTIES.md, H13, 31 December 2026).

    uv run --with pycparser --with sympy==1.13.3 python -m pytest -v -rs research/code-audit/hllc/test_surds.py
"""
import os
import random
import sys
from fractions import Fraction as Q

import pytest

pytest.importorskip("pycparser")
sympy = pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import surds as s  # noqa: E402
from cvalues import Irrational  # noqa: E402
sys.path[:] = before


def known(x):
    return sum((sympy.Rational(c.numerator, c.denominator) * sympy.sqrt(d) for d, c in x.items()), sympy.Integer(0))


def test_split():
    for n in [*range(1, 3000), 2**40, 3**7 * 5**4 * 7, 1009**2, 1009**2 * 6, 1009 * 1013, 2 * 10007**2, 999983**2 * 12]:
        a, d = s.split(n)
        assert a * a * d == n and all(k == 1 for k in sympy.factorint(d).values())


def test_a_number_too_large_to_factor_is_not_decided(monkeypatch):
    monkeypatch.setattr(s, "LARGEST", 100)
    with pytest.raises(Irrational):
        s.split(10007 * 10009 * 10037 * 3 + 0)


def test_a_division_factors_nothing(monkeypatch):
    """Products of two large primes, alone and with a common factor: trial division would take 10^12 steps."""
    def no(n):
        raise AssertionError("factored")
    monkeypatch.setattr(s, "split", no)
    p, q, r = 10**12 + 39, 10**12 + 61, 10**12 + 63
    assert all(sympy.isprime(k) for k in (p, q, r))
    for y in ({1: Q(1), p * q: Q(2)}, {p * q: Q(1), q * r: Q(-3)}, {1: Q(5), p * q: Q(1), q * r: Q(1), p * r: Q(1, 7)},
              {p * q * r: Q(1), p: Q(1), 2: Q(1)}):
        assert s.times(s.over({1: Q(3), 2: Q(1)}, y), y) == {1: Q(3), 2: Q(1)}


def test_against_sympy():
    rnd = random.Random(1)
    some = lambda: s.root(s.number(Q(rnd.randint(1, 60), rnd.randint(1, 60))))  # noqa: E731
    for _ in range(60):
        x, y = s.add(some(), some(), -1), s.add(some(), s.number(Q(rnd.randint(-9, 9), 7)))
        assert sympy.simplify(known(s.times(x, y)) - sympy.expand(known(x) * known(y))) == 0
        assert s.sign(x) == sympy.sign(known(x).evalf(60)) and s.sign(s.add(x, x, -1)) == 0
        if y:
            assert s.times(s.over(x, y), y) == x                  # division and its check, without sympy


def test_zero_and_nearly_zero():
    a = s.root(s.number(Q(2, 3)))
    assert s.add(s.times(a, a), s.number(Q(2, 3)), -1) == {}
    near = s.add(s.times(a, a), s.number(Q(2, 3) - Q(1, 10**60)), -1)
    assert s.sign(near) == 1
    close = s.add(s.root(s.number(2)), s.number(Q(sympy.floor(sympy.sqrt(2) * 10**80).p, 10**80)), -1)
    assert close and s.sign(close) == 1                           # 80 digits agree, and it is not 0
    with pytest.raises(ZeroDivisionError):
        s.over(a, {})


def test_refused():
    with pytest.raises(Irrational):
        s.root(s.add(s.number(1), s.root(s.number(2))))           # sqrt(1 + sqrt 2)
    with pytest.raises(ValueError):
        s.root(s.number(-1))
    many = {}
    with pytest.raises(Irrational):
        for p in sympy.primerange(2, 200):
            many = s.add(many, s.root(s.number(p)))
