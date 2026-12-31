"""Paths of the estimator that random states miss: the scan, the proof that a path is empty, and what stays open.

The three estimators are ours: "min/max" of `own_estimates.py` with one more branch. The last tests are about `reals.power`,
which the proofs use.
"""
import os
import sys
from fractions import Fraction as Q

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import empties  # noqa: E402
import judge_join as jj  # noqa: E402
import mapping  # noqa: E402
import own_estimates as own  # noqa: E402
import reading  # noqa: E402
import reals as R  # noqa: E402
import scan  # noqa: E402
import wiring as w  # noqa: E402
sys.path[:] = before


def joined(folder, branch):
    """(ii-a) for "min/max" with this statement before S*; the paths where its condition holds; the readings."""
    m = mapping.load(str(own.solver(folder, own.c_file("min/max", ("/* before S* */", branch)))))
    J, S = w.reading_of(m, 0, str(folder)), reading.read(m, 0)
    given = jj.states_for(J, 60)
    out = w.as_joined(J, given, S, True)
    print(out["verdict"], out["reason"])
    return out, J, S, given


def hits(J, given):
    """The paths of the estimator that these states hit."""
    return {k for env, _, _ in given for piece, _, k in w.joined(J, env)["hits"] if piece == "estimator"}


# the scan and the proof -------------------------------------------------------------------------------------------------
SLIVER = ("  if (pl < pr && pr < 1.000001f * pl && ur - ul > 0.7310f * (al + ar) && ur - ul < 0.7311f * (al + ar))\n"
          "    right = right + al;")


def test_the_scan_hits_a_sliver(tmp_path):
    """pR a few numbers above pL and du between 0.7310 and 0.7311 of aL + aR: the other states, aimed at one condition at a
    time, are never there. The scan starts from nearly equal pressures and finds du by bisection."""
    out, J, _, given = joined(tmp_path, SLIVER)
    missing = out["scan"]["missing"]
    assert missing and set(out["scan"]["hit"]) == set(missing)
    assert not set(missing) & hits(J, given)
    assert out["verdict"] == "TESTED" and not out["open"]


def test_an_empty_path_is_proved_empty(tmp_path, monkeypatch):
    """The mean of the pressures is never above both. The proof is about real numbers, and the report says so."""
    monkeypatch.setattr(scan, "QUIET", 2)
    out, _, S, _ = joined(tmp_path, "  if (0.5f * (pl + pr) > pl && 0.5f * (pl + pr) > pr) right = right + al;")
    assert out["verdict"] == "TESTED" and out["scan"]["empty"] and not out["open"]
    assert "over the reals, which does not cover rounding, underflow, overflow, nor states where a formula is undefined" in out["reason"]
    e = S["est"][0]
    shown = {k for k in range(len(e["paths"])) if empties.no_state(S, e, k)}
    assert shown and shown <= set(out["scan"]["empty"]) and len(shown) < len(e["paths"])


def test_a_path_with_neither_stays_open(tmp_path, monkeypatch):
    """x^4 + 1 < x^3 with x = pL/pR holds for no x, but we have no proof of it: UNKNOWN, with the conditions."""
    monkeypatch.setattr(scan, "QUIET", 2)
    out, *_ = joined(tmp_path, "  if (pl * pl * pl * pl + pr * pr * pr * pr < pl * pl * pl * pr) right = right + al;")
    assert out["verdict"] == "UNKNOWN" and out["open"] and not set(out["scan"]["hit"]) & set(out["open"])
    for k, conds in out["open"].items():
        assert f"estimator path {k}: a proof that no state reaches it was not found" in out["reason"]
        assert conds and any("line" in c for c in conds)


def test_scan_and_reading_agree_on_the_path(tmp_path):
    """Every state the scan keeps for a path takes that path when the whole file is run."""
    _, J, _, _ = joined(tmp_path, SLIVER)
    s = scan.Scan(J, w._at(J, "estimator", 0))
    s.run(range(len(s.paths)), seconds=60)
    assert s.found
    for k, states in s.found.items():
        assert hits(J, w.inputs_for(J, states)) == {k}


def test_neighbours_are_adjacent():
    for kind, step in (("float", 2.0**-23), ("double", 2.0**-52)):
        assert scan.number(scan.order(1.0, kind) + 1, kind) == 1 + step
        assert scan.number(scan.order(0.0, kind) - 1, kind) < 0 < scan.number(scan.order(0.0, kind) + 1, kind)
        for x in (-3.5, 0.0, 2.0**-140, 7.25):
            assert scan.number(scan.order(x, kind), kind) == x


# reals.power ------------------------------------------------------------------------------------------------------------
A, B = R.G["uL"], R.G["uR"]                         # two letters of any sign


def test_root_of_a_product_with_a_factor_zero():
    """sqrt(sqrt(A) B) at A = 0, B = -1 is 0: a state that exists, so B < 0 must not be excluded."""
    ctx = R.context()
    root = R.power(ctx, A, Q(1, 2))
    x = R.power(ctx, root * B, Q(1, 2))
    assert not R.impossible(ctx, [(A, ">="), (root * B, ">="), (x, ">="), (-B, ">")])


def test_root_of_a_product_with_a_positive_factor():
    """Where sqrt(A) > 0 is known, sqrt(sqrt(A) B) exists only for B >= 0, and that is still proved."""
    ctx = R.context()
    root = R.power(ctx, A, Q(1, 2))
    x = R.power(ctx, root * B, Q(1, 2), [(root, ">")])
    assert R.impossible(ctx, [(A, ">="), (root, ">"), (x, ">="), (-B, ">")])


@pytest.mark.parametrize("fact", ["the factor is positive", "the rest is not negative"])
def test_root_of_a_product_is_taken_apart_where_that_is_right(fact):
    ctx = R.context()
    root = R.power(ctx, A, Q(1, 2))
    facts = [(root, ">")] if fact == "the factor is positive" else [(B, ">=")]
    apart = R.power(ctx, root * B, Q(1, 2), facts)
    assert apart == R.power(ctx, root, Q(1, 2), facts) * R.power(ctx, B, Q(1, 2), facts)


def test_root_of_a_product_is_kept_whole_where_nothing_is_known():
    ctx = R.context()
    root = R.power(ctx, A, Q(1, 2))
    whole = R.power(ctx, root * B, Q(1, 2))
    assert R.reduced(ctx, whole**2) == root * B
