"""The binary64 oscillator behind `lean/PhysVerify/MidpointRounding.lean`, checked against the running code.

The Lean theorem is about `midpointProg` executed with every operation rounded to a nearest double. These tests
check, on examples, that the literal is the JSON program, that Python's and the compiled C's operations are of that
kind, and that an observed drift is below the proved bound. They are tests: the bound itself is proved in Lean."""
from __future__ import annotations

import math
import random
import re
import shutil
from fractions import Fraction
from pathlib import Path

import pytest

from physverify.kernel import load_kernel, run_float
from physverify.kernel_c import emit
from physverify.pipeline import c_compile, c_states, drifts, eps

ROOT = Path(__file__).resolve().parents[1]
K = load_kernel(ROOT / "benchmark/kernels/oscillator-implicit-midpoint.json")
CC = shutil.which("cc")
# the run with the largest steady drift we saw
WORST = {"q": 1.0, "p": 0.0, "h": 0.5243195694118027, "w": 3.890329528554307}


def test_lean_literal_is_the_json_program():
    text = (ROOT / "lean/PhysVerify/MidpointProgram.lean").read_text()
    body = re.search(r"def midpointProg : Prog :=\n(.*?)\n\nend PhysVerify", text, re.S)[1]

    assert "".join(body.split()) == "".join(K.lean_prog().split())


def test_eps_is_the_lean_bound():
    text = (ROOT / "lean/PhysVerify/MidpointRounding.lean").read_text()
    assert "def driftBound (N : ℕ) : ℝ := N * (2 : ℝ) ^ (-47 : ℤ)" in text
    assert Fraction(71, 10 ** 10) < eps(10 ** 6) <= Fraction(72, 10 ** 10)      # the pipeline prints 7.2e-9
    assert eps(10 ** 6) <= Fraction(1, 10 ** 8)


def _is_nearest(exact: Fraction, y: float) -> bool:
    """No double is closer to `exact` than `y` (its two neighbours are not, so none is)."""
    d = abs(exact - Fraction(y))
    return all(d <= abs(exact - Fraction(math.nextafter(y, s))) for s in (-math.inf, math.inf))


def _traced(e, env, log):
    """`kernel.fvalue`, with (exact result of the operation, its double result) logged for each operation."""
    a = e.args
    if e.kind == "var":
        return env[e.name]
    if e.kind == "lit":
        n, d = float(e.q.numerator), float(e.q.denominator)
        assert (Fraction(n), Fraction(d)) == (e.q.numerator, e.q.denominator)
        log.append((Fraction(n) / Fraction(d), n / d))
        return n / d
    if e.kind == "powi":
        x, r = _traced(a[0], env, log), 1.0
        for _ in range(int(e.q)):
            log.append((Fraction(r) * Fraction(x), r * x))
            r = r * x
        return r
    x, y = (_traced(b, env, log) for b in a)
    X, Y = Fraction(x), Fraction(y)
    exact, got = {"add": lambda: (X + Y, x + y), "sub": lambda: (X - Y, x - y),
                  "mul": lambda: (X * Y, x * y), "div": lambda: (X / Y, x / y)}[e.kind]()
    log.append((exact, got))
    return got


def _check_step(env):
    log, cur = [], dict(env)
    for x, e in K.program:
        cur[x] = _traced(e, cur, log)
    assert cur == run_float(K.program, env)          # the traced operations are run_float's
    for exact, got in log:
        assert _is_nearest(exact, got), (env, exact, got)
    return log


def test_run_float_rounds_to_nearest():
    rng = random.Random(2724)
    for _ in range(300):
        env = {"q": rng.uniform(-3, 3), "p": rng.uniform(-3, 3), "h": rng.uniform(2 ** -10, 1), "w": rng.uniform(.25, 4)}
        log = _check_step(env)
    assert any(exact != Fraction(got) for exact, got in log)


def test_run_float_rounds_to_nearest_at_subnormals():
    tiny = 2.0 ** -1022
    log = _check_step({"q": 0.7 * tiny, "p": 12345 * 2.0 ** -1074, "h": 0.0123, "w": 0.3})
    # there are operations with an inexact subnormal result, where the relative bound alone fails
    assert any(0 < abs(got) < tiny and exact != Fraction(got) for exact, got in log)


@pytest.mark.skipif(CC is None, reason="no C compiler (cc) on PATH")
def test_compiled_c_is_run_float_bit_for_bit(tmp_path):
    rows, cur = c_states(K, c_compile(K, emit(K), tmp_path), WORST, 5000), dict(WORST)
    assert len(rows) == 5000
    for z in rows:
        cur = run_float(K.program, cur)
        assert (z["q"].hex(), z["p"].hex()) == (cur["q"].hex(), cur["p"].hex())


@pytest.mark.skipif(CC is None, reason="no C compiler (cc) on PATH")
def test_observed_drift_is_below_the_proved_bound(tmp_path):
    """A million steps of the worst run we know, energies evaluated exactly. A test of one run, not evidence of
    the proof."""
    drift = drifts(K, c_compile(K, emit(K), tmp_path), WORST, 10 ** 6, 1000)
    assert [k for k, _ in drift] == list(range(1000, 10 ** 6 + 1, 1000))
    for k, d in drift:
        assert d <= eps(k)
    # the drift is real and steady, about 4.3e-10 after 10^6 steps: the bound is not beaten by a trivial zero
    assert Fraction(4, 10 ** 10) < drift[-1][1] < Fraction(5, 10 ** 10)
