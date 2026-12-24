"""research/milestone-sw/ROE_EFIX.md: the numbers of section 2 and the hand proofs, in a few seconds. No Fortran."""
import importlib.util
import math
from fractions import Fraction as Q
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parents[1] / "research" / "milestone-sw"
TEXT = (HERE / "ROE_EFIX.md").read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def efix():
    spec = importlib.util.spec_from_file_location("roe_efix_under_test", HERE / "roe_efix.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def pairs(efix):
    return efix.sample()


def test_middle_depth_at_the_start(efix):
    h1, m1, h2, m2 = efix.START
    got = efix.roe_middle_depth(h1, m1 / h1, h2, m2 / h2)
    assert abs(got - (5 / 8 - 29 * math.sqrt(10) / 100)) < 1e-15
    assert f"5/8 − 29√10/100 = −{-got:.6f}" in TEXT


def test_depth_ratios_with_a_negative_middle_depth(efix):
    def lowest(ratio):  # the middle depth at the largest jump a wet pair may have
        return efix.roe_middle_depth(1.0, 0.0, ratio, 2 * (1 + math.sqrt(ratio)))
    assert lowest(0.0959) > 0 > lowest(0.0960) and lowest(10.42) < 0 < lowest(10.43)
    assert "between 0.0959 and 10.43" in TEXT


@pytest.mark.parametrize("fix", ["hh1", "hh2"])
@pytest.mark.parametrize("cfl", ["1/2", "1/10", "1/50"])
def test_the_start_is_saved(efix, fix, cfl):
    r = efix.run([efix.START], cfl, fix)
    assert r["how"][0] == "end" and r["time"][0] == efix.T2
    assert f"| {fix} | {cfl} | {r['step'][0]} | {r['depth'][0]:.3e} |" in TEXT


def test_the_start_fails_without_a_fix(efix):
    r = efix.run([efix.START], "1/2", "none")
    assert (r["how"][0], r["step"][0]) == ("empty", 6)
    assert abs(r["depth"][0] + 1.054e-4) < 5e-8 and abs(r["time"][0] - 0.4381) < 5e-5
    assert "| 1/2 | 6 | −1.054e-4 | 0.4381 |" in TEXT


def counts(r, end):
    return " + ".join(str(int(((r["how"] == how) & (r["time"] <= end)).sum())) for how in ("empty", "collapse"))


def test_sample_table(efix, pairs):
    failed = {}
    for cfl, label in (("1/2", "1/2"), ("1/4", "1/4"), ("1/10", "1/10, 1/20, 1/50")):
        r = {fix: efix.run(pairs, cfl, fix) for fix in ("none", "hh1", "hh2")}
        assert (r["hh1"]["how"] == "end").all()
        a, b, c, d = (counts(r[fix], t) for fix in ("none", "hh2") for t in (efix.T1, efix.T2))
        assert f"| {label} | {a} | {b} | 0 | {c} | {d} |" in TEXT
        failed[cfl] = set(np.flatnonzero(r["hh2"]["how"] != "end").tolist())
    assert len(failed["1/2"]) == 36 and failed["1/2"] <= failed["1/4"] and failed["1/2"] <= failed["1/10"]


def test_failures_at_one_half_also_fail_at_one_fiftieth(efix, pairs):
    bad = np.flatnonzero(efix.run(pairs, "1/2", "hh2")["how"] != "end")
    assert len(bad) == 36
    assert (efix.run([pairs[i] for i in bad], "1/50", "hh2")["how"] == "collapse").all()


def test_fifty_digits_agree(efix, pairs):
    how, step, time, depth = efix.precise(pairs[5], "1/2", "hh2")
    r = efix.run([pairs[5]], "1/2", "hh2")
    assert (how, step) == (r["how"][0], r["step"][0]) == ("collapse", 37)
    assert abs(time / r["time"][0] - 1) < 1e-5 and abs(depth / r["depth"][0] - 1) < 1e-5
    assert "(0.3228, −0.1074)" in TEXT and f"near time {time:.2f} at 1/2" in TEXT


def step_of_equal_depths(c, V, C, fix):
    """One exact step of the left cell from (c^2, -c^2 V), (c^2, c^2 V): the new depth, the new V, and lambda."""
    h, lam = c * c, C / (V + c)
    delta = max(Q(0), -c - (-V - c), (V - c) - (-c))
    size = c
    if size < delta:
        size = delta if fix == "hh1" else (c * c / delta + delta) / 2
    left, right = -h * V / c, h * V / c  # strengths of the waves with speeds -c and c
    f0 = -(size * left + size * right) / 2
    f1 = h * V * V + h * h / 2 - (size * left * -c + size * right * c) / 2
    h1 = h - lam * (f0 + h * V)
    m1 = -h * V - lam * (f1 - h * V * V - h * h / 2)
    return h1, -m1 / h1, lam


def test_identities_for_equal_depths():
    for c in (Q(1), Q(2, 3), Q(5, 4)):
        for V in (c * Q(11, 10), c * Q(3, 2), c * Q(19, 10), 7 * c):
            for C in (Q(1, 50), Q(1, 2), Q(99, 100)):
                h1, V1, lam = step_of_equal_depths(c, V, C, "hh1")
                assert h1 == c * c * (1 - lam * V) > 0 and V1 == V
                h1, V1, lam = step_of_equal_depths(c, V, C, "hh2")
                assert h1 == c * c * (1 - lam * V) > 0
                assert V1 == V + lam * (V * V - c * c) / (2 * (1 - lam * V))
                assert V1 - c >= (1 + C / 2) * (V - c)
                assert lam <= 2 * (1 / (V - c) - 1 / (V1 - c))  # with c in place of the new c, which is smaller


def test_equal_depths_collapse_at_every_limit(efix):
    for cfl in efix.CFLS:
        assert efix.run([efix.MIRROR], cfl, "hh2")["how"][0] == "collapse"
        assert efix.run([efix.MIRROR], cfl, "hh1")["how"][0] == "end"
