"""Kernel mutation tests of physverify/rk_box.py: the order of a printed Runge-Kutta tableau under box semantics.

Every VERIFIED or REFUTED verdict below is also re-checked here by calling rk_box_recheck.recheck on its
certificate (order() already does so before printing; the tests make it visible). Verdicts and wall times of the
decimal cases are printed with -s (pytest -s tests/test_rk_box.py)."""

from __future__ import annotations

import copy
from fractions import Fraction
from math import isqrt

import pytest

from physverify import rk_box as R
from physverify import rk_box_recheck as RC
from physverify.schemes import ssp

DIGITS = 15


def _round_sqrt2(a: Fraction, b: Fraction, d: int = DIGITS) -> str:
    """a + b*sqrt(2), correctly rounded to d decimals, as text; computed exactly with integer square roots."""
    A, B = a * 10 ** d + Fraction(1, 2), b * 10 ** d     # floor(A + B sqrt 2) is the rounded value times 10^d
    N = 10 ** 40
    p, q = B.numerator, B.denominator
    r = isqrt(2 * p * p * N * N)                         # r <= sqrt(2) |p| N < r + 1
    lo = A + Fraction(r, q * N) if p >= 0 else A - Fraction(r + 1, q * N)
    hi = lo + Fraction(1, q * N)
    k = lo.__floor__()
    assert hi < k + 1, "too close to a rounding tie for this precision"
    sign = "-" if k < 0 else ""
    k = abs(k)
    return f"{sign}{k // 10 ** d}.{k % 10 ** d:0{d}d}"


def _rat(x: Fraction, d: int = DIGITS) -> str:
    k = (x * 10 ** d + Fraction(1, 2)).__floor__()
    sign = "-" if k < 0 else ""
    k = abs(k)
    return f"{sign}{k // 10 ** d}.{k % 10 ** d:0{d}d}"


H, Z = Fraction(1, 2), Fraction(0)
S2 = lambda a, b: _round_sqrt2(Fraction(a), Fraction(b))     # noqa: E731

# Gill's fourth-order method (exact entries a + b sqrt 2), every entry printed to 15 decimals
GILL = {"butcher": {
    "A": [["0", "0", "0", "0"],
          [_rat(H), "0", "0", "0"],
          [S2(-H, H), S2(1, -H), "0", "0"],
          [_rat(Z), S2(0, -H), S2(1, H), "0"]],
    "b": [_rat(Fraction(1, 6)), S2(Fraction(1, 3), Fraction(-1, 6)), S2(Fraction(1, 3), Fraction(1, 6)),
          _rat(Fraction(1, 6))]}}

# Kutta-Merson (5 stages, order 4, rational), every entry of the strict lower triangle and b printed to 15 decimals
_KM_A = [[], [Fraction(1, 3)], [Fraction(1, 6), Fraction(1, 6)], [Fraction(1, 8), Z, Fraction(3, 8)],
         [H, Z, Fraction(-3, 2), Fraction(2)]]
_KM_B = [Fraction(1, 6), Z, Z, Fraction(2, 3), Fraction(1, 6)]
KM = {"butcher": {"A": [[_rat(x) for x in row] + ["0"] * (5 - len(row)) for row in _KM_A],
                  "b": [_rat(x) for x in _KM_B]}}

TIMES: dict[str, float] = {}


def _run(name, method, p, **kw):
    r = R.order(method, p, **kw)
    TIMES[f"{name} p={p}"] = r["seconds"]
    print(f"\n{name} p={p}: {r['text'][:220]} [{r['seconds']:.2f} s]")
    if r["verdict"] in (R.VERIFIED, R.REFUTED):
        assert RC.recheck(r["certificate"]) == (True, "")
    return r


def _set(method, where, value):
    m = copy.deepcopy(method)
    obj = m["butcher"]
    for k in where[:-1]:
        obj = obj[k]
    obj[where[-1]] = value
    return m


def _digit(s: str, k: int) -> int:
    """index in s of the k-th digit after the point"""
    return s.index(".") + k


# ---------------------------------------------------------------- trees and forms

def test_tree_counts_are_1_2_4_8_17():
    assert [len(R.trees(p)) for p in range(1, 6)] == [1, 2, 4, 8, 17]
    assert [g for _, n, g in R.trees(3)] == [1, 2, 6, 3]
    assert {lab for lab, _, _ in R.trees(3)} == {"t", "[t]", "[[t]]", "[t,t]"}


def test_the_recheckers_trees_by_grafting_are_the_same():
    for p in range(1, 6):
        assert set(RC._all_trees(p)) == {lab for lab, _, _ in R.trees(p)}


def test_shu_osher_ssprk33_converts_to_its_butcher_tableau_exactly():
    P = R.Problem(ssp.METHODS["ssprk33"], 3)
    assert not P.names
    const = lambda poly: poly.get((), Fraction(0))     # noqa: E731
    assert [[const(a) for a in row] for row in P.A] == [[0, 0, 0], [1, 0, 0], [Fraction(1, 4), Fraction(1, 4), 0]]
    assert [const(x) for x in P.b] == [Fraction(1, 6), Fraction(1, 6), Fraction(2, 3)]
    assert R.order(ssp.METHODS["ssprk33"], 3)["text"] == "VERIFIED: this tableau has order 3"
    assert R.order(ssp.METHODS["ssprk33"], 4)["verdict"] == R.REFUTED


# ---------------------------------------------------------------- exact input

def test_exact_rk4_is_order_4_and_not_5():
    r4, r5 = _run("RK4 exact", ssp.METHODS["rk4"], 4), _run("RK4 exact", ssp.METHODS["rk4"], 5)
    assert r4["verdict"] == R.VERIFIED and r4["exact"]
    assert r4["text"] == "VERIFIED: this tableau has order 4"
    assert r5["verdict"] == R.REFUTED and r5["certificate"]["kind"] == "refuted"
    assert r5["text"].startswith("REFUTED: this tableau does not have order 5 (condition ")
    assert "printed precision" not in r4["text"] + r5["text"]


# ---------------------------------------------------------------- correctly rounded copies

def test_gill_rounded_to_15_digits_is_not_refuted_for_order_4():
    assert GILL["butcher"]["A"][3][1] == "-0.707106781186548"
    r = _run("Gill rounded", GILL, 4)
    assert r["verdict"] != R.REFUTED
    assert r["verdict"] == R.VERIFIED          # what it is today; a change here must be looked at
    c = r["certificate"]
    assert c["method"] == "Krawczyk"         # no simplest-rational point of Gill's box has order 4
    assert r["text"] == ("VERIFIED: a method in the box has order 4 (witness: a unique exact root in the "
                         "certificate's Krawczyk sub-box of " + ", ".join(c["free"])
                         + ", the other box entries at the certificate's 'fixed' values)")
    assert "this tableau has order" not in r["text"] and "printed method" not in r["text"]
    assert len(c["free"]) == 8 and len(c["conditions"]) == 8 and c["free_set_tried"] >= 1
    assert r["witness_search"] == {"points_tried": R.MAX_WITNESS_POINTS, "bound": R.MAX_WITNESS_POINTS,
                                   "bound_hit": True, "found": False}


def test_gill_rounded_is_refuted_for_order_5():
    r = _run("Gill rounded", GILL, 5)
    assert r["verdict"] == R.REFUTED
    assert r["text"].startswith("REFUTED: no method in the box has order 5 (condition ")
    # the half-width of every box entry is printed (one width class here: all 15 places)
    names = list(r["certificate"]["box"])
    assert r["text"].endswith(" excluded over the box; box per entry: +-5e-16 on " + ", ".join(names)
                              + "; every other entry exact)")


def test_kutta_merson_rounded_is_order_4_and_not_5():
    assert _run("Kutta-Merson rounded", KM, 4)["verdict"] == R.VERIFIED
    assert _run("Kutta-Merson rounded", KM, 5)["verdict"] == R.REFUTED   # five stages cannot reach order 5


def test_gill_with_c_given_as_decimals():
    m = copy.deepcopy(GILL)
    m["butcher"]["c"] = [_rat(Z), _rat(H), _rat(H), _rat(Fraction(1))]
    r = _run("Gill rounded, c given", m, 4)
    assert r["verdict"] == R.VERIFIED
    assert sum(l.startswith("c[") for l in r["certificate"]["conditions"]) == 4
    bad = copy.deepcopy(m)
    bad["butcher"]["c"][1] = "0.500000000300000"
    r = _run("Gill rounded, c[2] typo", bad, 4)
    assert r["verdict"] == R.REFUTED and r["certificate"]["condition"] == "c[2] = sum_j A[2][j]"


def test_one_ulp_outside_the_box_gets_a_verdict_its_certificate_supports():
    # a42 printed one unit of the last digit higher than its correct rounding: the true entry is now outside
    # the box, but other entries may compensate (the order-4 tableaux form a manifold); no verdict is assumed
    m = _set(GILL, ["A", 3, 1], "-0.707106781186547")
    r = _run("Gill, a42 one ulp off", m, 4)
    if r["verdict"] in (R.VERIFIED, R.REFUTED):
        assert RC.recheck(r["certificate"]) == (True, "")
    else:
        assert r["reason"]
    s = GILL["butcher"]["b"][1]                    # b2 one unit of the last digit lower
    m = _set(GILL, ["b", 1], s[:-1] + str(int(s[-1]) - 1))
    r = _run("Gill, b2 one ulp off", m, 4)
    if r["verdict"] in (R.VERIFIED, R.REFUTED):
        assert RC.recheck(r["certificate"]) == (True, "")
    else:
        assert r["reason"]


# ---------------------------------------------------------------- typos

@pytest.mark.parametrize("k", [3, 8, 12])
def test_a_single_digit_typo_is_refuted(k):
    s = GILL["butcher"]["A"][3][1]
    i = _digit(s, k)
    typo = s[:i] + str((int(s[i]) + 5) % 10) + s[i + 1:]
    r = _run(f"Gill, a42 typo at digit {k} ({typo})", _set(GILL, ["A", 3, 1], typo), 4)
    assert r["verdict"] == R.REFUTED
    c = r["certificate"]
    assert c["condition"] and c["enclosure"] and c["box"]["A[4][2]"]


@pytest.mark.parametrize("k", [3, 8, 12])
def test_a_single_digit_typo_in_b_is_refuted(k):
    s = GILL["butcher"]["b"][2]
    i = _digit(s, k)
    typo = s[:i] + str((int(s[i]) + 3) % 10) + s[i + 1:]
    r = _run(f"Gill, b3 typo at digit {k}", _set(GILL, ["b", 2], typo), 4)
    assert r["verdict"] == R.REFUTED


def test_an_adjacent_transposition_of_different_digits_is_refuted():
    s = GILL["butcher"]["A"][3][1]          # -0.707106781186548
    i = _digit(s, 1)
    assert s[i] != s[i + 1]
    t = s[:i] + s[i + 1] + s[i] + s[i + 2:]
    r = _run(f"Gill, a42 transposed digits 1-2 ({t})", _set(GILL, ["A", 3, 1], t), 4)
    assert r["verdict"] == R.REFUTED
    i = _digit(s, 13)
    assert s[i] != s[i + 1]
    t = s[:i] + s[i + 1] + s[i] + s[i + 2:]
    r = _run(f"Gill, a42 transposed digits 13-14 ({t})", _set(GILL, ["A", 3, 1], t), 4)
    assert r["verdict"] == R.REFUTED


def test_an_adjacent_transposition_of_equal_digits_changes_nothing():
    s = GILL["butcher"]["A"][3][1]
    i = _digit(s, 9)
    assert s[i] == s[i + 1] == "1"
    t = s[:i] + s[i + 1] + s[i] + s[i + 2:]
    assert t == s
    assert _run("Gill, a42 transposed equal digits 9-10", _set(GILL, ["A", 3, 1], t), 4)["verdict"] != R.REFUTED


# ---------------------------------------------------------------- Krawczyk failure is UNKNOWN, never a fall-through

def test_a_singular_free_set_gives_unknown_with_its_reason():
    # eight A entries and no b: the row of the condition sum_i b_i = 1 is zero, the Jacobian singular
    bad = ["A[2][1]", "A[3][1]", "A[3][2]", "A[4][1]", "A[4][2]", "A[4][3]", "A[5][1]", "A[5][2]"]
    r = _run("Kutta-Merson, one singular free set", KM, 4, free_sets=[bad], witness=False)
    assert r["verdict"] == R.UNKNOWN
    assert "Krawczyk failed for all tried free sets" in r["reason"]
    assert "singular" in r["reason"]
    assert r["text"] == "UNKNOWN: " + r["reason"]
    r = R.order(KM, 4, witness=False)
    assert r["verdict"] == R.VERIFIED and r["certificate"]["method"] == "Krawczyk"   # the default sets certify it
    assert r["witness_search"] is None


def test_too_few_decimal_entries_is_unknown():
    m = copy.deepcopy(GILL)
    m["butcher"]["c"] = ["0", "1/2", "1/2", "1"]       # exact c: 11 conditions, 10 decimal entries
    r = _run("Gill rounded, exact c", m, 4)
    assert r["verdict"] == R.UNKNOWN and "fewer decimal entries" in r["reason"]


def test_the_printed_ssp54_shu_osher_form_gets_a_supported_verdict():
    for p in (4, 5):
        r = _run("SSPRK(5,4) Shu-Osher as printed", ssp.METHODS["ssprk54"], p)
        if p == 5:
            assert r["verdict"] == R.REFUTED       # five stages cannot reach order 5
        elif r["verdict"] == R.UNKNOWN:
            assert r["reason"]


# ---------------------------------------------------------------- the re-check

def test_a_tampered_certificate_fails_the_recheck():
    r = R.order(GILL, 4)
    c = r["certificate"]
    t = copy.deepcopy(c)
    n = t["free"][0]
    t["subbox"][n] = [t["center"][n], t["center"][n]]
    assert RC.recheck(t)[0] is False
    t = copy.deepcopy(c)
    t["Y"] = [[str(2 * Fraction(v)) for v in row] for row in t["Y"]]      # 2Y: I - 2YJ is near -I, no contraction
    assert RC.recheck(t)[0] is False
    t = copy.deepcopy(c)
    t["conditions"] = t["conditions"][1:] + ["t"]
    t["conditions"][-1] = t["conditions"][0]
    assert RC.recheck(t)[0] is False
    t = copy.deepcopy(c)
    k = next(iter(t["fixed"]))
    t["fixed"][k] = "5"
    assert RC.recheck(t)[0] is False
    t = copy.deepcopy(c)
    t["box"] = {k: [v[0], v[0]] for k, v in t["box"].items()}      # a shrunk box
    assert RC.recheck(t)[0] is False
    r = R.order(GILL, 5)
    t = copy.deepcopy(r["certificate"])
    t["input"]["A"][3][1] = "-0.70710678118654752"                  # same name, wider claim of precision
    assert RC.recheck(t)[0] is False
    t = copy.deepcopy(r["certificate"])
    t["enclosure"] = ["100", "101"]
    assert RC.recheck(t)[0] is False
    t = copy.deepcopy(r["certificate"])
    t["condition"] = "[t]"                                           # order-2 condition holds: not excluded
    assert RC.recheck(t)[0] is False
    assert RC.recheck({"garbage": 1}) == (False, RC.recheck({"garbage": 1})[1])


def test_a_failed_recheck_makes_the_verdict_unknown(monkeypatch):
    monkeypatch.setattr(RC, "recheck", lambda cert: (False, "forced"))
    for m, p in ((GILL, 4), (GILL, 5), (ssp.METHODS["rk4"], 4)):
        r = R.order(m, p)
        assert r["verdict"] == R.UNKNOWN and r["reason"] == "certificate failed re-check: forced"
        assert r["text"] == "UNKNOWN: certificate failed re-check: forced"


# ---------------------------------------------------------------- the exact-witness step

# RK4 with A written exactly and b printed to 15 places: 4 box entries, 8 order-4 conditions (no square system)
RK4_B15 = {"butcher": {"A": [["0", "0", "0", "0"], ["1/2", "0", "0", "0"], ["0", "1/2", "0", "0"],
                             ["0", "0", "1", "0"]],
                       "b": [_rat(Fraction(1, 6)), _rat(Fraction(1, 3)), _rat(Fraction(1, 3)), _rat(Fraction(1, 6))]}}
# SSPRK(3,3) in Shu-Osher form with the thirds printed to 12 places (the cross-check's 12-place printing)
SSP33_D12 = {"shu_osher": {"alpha": [["1"], ["3/4", "1/4"], ["0.333333333333", "0", "0.666666666667"]],
                           "beta": [["1"], ["0", "1/4"], ["0", "0", "0.666666666667"]]}}


def test_simplest_rational_of_an_interval():
    F = Fraction
    assert R._simplest(F(1, 7) - F(1, 10 ** 6), F(1, 7) + F(1, 10 ** 6)) == F(1, 7)
    assert R._simplest(F(-1, 3), F(1, 2)) == 0
    assert R._simplest(F(-3, 4), F(-2, 3)) == F(-2, 3)
    assert R._simplest(F(0), F(1), False, False) == F(1, 2)
    assert R._simplest(F(1), F(2), False, True) == 2 and R._simplest(F(1), F(2)) == 1
    assert R._simplest(F(1), F(2), False, False) == F(3, 2)
    assert R._simplest(F(5, 2), F(5, 2)) == F(5, 2)
    # by brute force over small denominators: the first q with a numerator in [lo, hi]
    for lo, hi in ((F(31, 100), F(32, 100)), (F(-707, 1000), F(-706, 1000)), (F(1, 3), F(1, 3) + F(1, 10 ** 9))):
        q = next(q for q in range(1, 10 ** 6) if -((-lo * q).__floor__()) <= (hi * q).__floor__())
        assert R._simplest(lo, hi).denominator == q


def test_witness_candidates_come_in_order_of_denominator_then_the_written_decimal():
    F = Fraction
    c = R._candidates(F(1, 3) - F(1, 100), F(1, 3) + F(1, 100), F(333, 1000))
    assert c == [F(1, 3), F(11, 34), F(12, 35), F(333, 1000)]
    assert [x.denominator for x in c[:3]] == sorted(x.denominator for x in c[:3])
    c = R._candidates(F(1, 6) - F(1, 10 ** 15), F(1, 6) + F(1, 10 ** 15), F(1, 6), k=2)
    assert c[0] == F(1, 6) and len(c) == 2                  # the written value is already a candidate
    assert list(R._points([2, 3]))[:4] == [(0, 0), (0, 1), (1, 0), (0, 2)]
    assert len(list(R._points([2, 3, 4]))) == 24


def test_rounded_rk4_with_exact_short_entries_is_verified_by_an_exact_witness():
    r = _run("RK4, b at 15 places, A exact", RK4_B15, 4)
    assert r["verdict"] == R.VERIFIED
    c = r["certificate"]
    assert c["method"] == "exact witness"
    assert c["witness"] == {"b[1]": "1/6", "b[2]": "1/3", "b[3]": "1/3", "b[4]": "1/6"}
    assert r["text"] == ("VERIFIED: a method in the box has order 4 "
                         "(witness: b[1] = 1/6, b[2] = 1/3, b[3] = 1/3, b[4] = 1/6)")
    assert "printed method" not in r["text"] and "this tableau" not in r["text"]
    assert r["witness_search"] == {"points_tried": 1, "bound": R.MAX_WITNESS_POINTS, "bound_hit": False,
                                   "found": True}
    # without the witness step there is no square system: UNKNOWN, with that reason
    r = R.order(RK4_B15, 4, witness=False)
    assert r["verdict"] == R.UNKNOWN and "fewer decimal entries (4) than conditions" in r["reason"]
    # order 5 is still refuted, with the width of every box entry printed
    r = _run("RK4, b at 15 places, A exact", RK4_B15, 5)
    assert r["verdict"] == R.REFUTED
    assert r["text"].endswith("box per entry: +-5e-16 on b[1], b[2], b[3], b[4]; every other entry exact)")


def test_the_witness_bound_is_a_limit_that_only_costs_an_answer(monkeypatch):
    monkeypatch.setattr(R, "MAX_WITNESS_POINTS", 0)
    r = R.order(RK4_B15, 4)
    assert r["verdict"] == R.UNKNOWN
    assert "no exact witness among 0 candidate points (bound MAX_WITNESS_POINTS = 0 reached)" in r["reason"]
    assert r["witness_search"]["bound_hit"] is True


def test_shu_osher_12_places_is_verified_by_an_exact_witness_with_the_row_sums():
    for p in (2, 3):
        r = _run("SSPRK(3,3) Shu-Osher, 12 places", SSP33_D12, p)
        assert r["verdict"] == R.VERIFIED and r["certificate"]["method"] == "exact witness"
        assert r["certificate"]["witness"] == {"alpha[3][0]": "1/3", "alpha[3][2]": "2/3", "beta[3][2]": "2/3"}
        assert "sum_k alpha[3][k] = 1" in r["certificate"]["conditions"]
    assert _run("SSPRK(3,3) Shu-Osher, 12 places", SSP33_D12, 4)["verdict"] == R.REFUTED


def test_a_damaged_witness_fails_the_recheck():
    c = R.order(RK4_B15, 4)["certificate"]
    assert RC.recheck(c) == (True, "")
    t = copy.deepcopy(c)
    t["witness"]["b[1]"] = "1/5"                                         # outside the box of b[1]
    assert RC.recheck(t) == (False, "witness value of b[1] outside its box")
    t = copy.deepcopy(c)
    t["witness"]["b[1]"] = str(Fraction(1, 6) + Fraction(1, 10 ** 17))   # inside the box, conditions off
    ok, why = RC.recheck(t)
    assert not ok and "does not hold exactly at the witness" in why
    t = copy.deepcopy(c)
    del t["witness"]["b[4]"]                                             # an entry missing
    assert RC.recheck(t) == (False, "the witness does not name exactly the box entries")
    t = copy.deepcopy(c)
    t["witness"]["A[2][1]"] = "1/2"                                      # an exact entry is not a box entry
    assert RC.recheck(t) == (False, "the witness does not name exactly the box entries")
    t = copy.deepcopy(c)
    t["input"]["A"][3][2] = "1/2"                                        # the input changed under the witness
    assert RC.recheck(t)[0] is False
    t = copy.deepcopy(c)
    t["p"] = 5                                                           # a higher order: a condition fails
    assert RC.recheck(t)[0] is False
    t = copy.deepcopy(c)
    t["box"]["b[1]"] = ["1/5", "1/5"]                                    # a box that is not the printed one
    assert RC.recheck(t) == (False, "the certificate's box is not the printed box")
    t = copy.deepcopy(c)
    t["method"] = "Krawczyk"                                             # no Krawczyk fields: malformed
    assert RC.recheck(t)[0] is False
    c = R.order(SSP33_D12, 3)["certificate"]
    t = copy.deepcopy(c)
    t["witness"]["alpha[3][0]"] = "333333333333/1000000000000"           # in its box; the row sum is off
    ok, why = RC.recheck(t)
    assert not ok and "does not hold exactly at the witness" in why


def test_a_failed_witness_recheck_makes_the_verdict_unknown(monkeypatch):
    monkeypatch.setattr(RC, "_recheck_witness", lambda cert, point, box: (False, "forced"))
    r = R.order(RK4_B15, 4)
    assert r["verdict"] == R.UNKNOWN and r["reason"] == "certificate failed re-check: forced"


# ---------------------------------------------------------------- inputs and limits

def test_a_binary_float_entry_is_refused():
    with pytest.raises(R.Unsupported):
        R.order(_set(GILL, ["b", 0], 1 / 6), 4)
    with pytest.raises(R.Unsupported):
        R.order(_set(GILL, ["A", 0, 1], 0.5), 4)         # above the diagonal too (test_rk_box_implicit.py)
    with pytest.raises(R.Unsupported):
        R.order(GILL, 6)


def test_the_step_limit_gives_unknown():
    r = R.order(KM, 4, steps=0)
    assert r["verdict"] == R.UNKNOWN and r["reason"].startswith("limit: more than 0 steps (")
    assert r["reason"].endswith("; physverify/rk_box.py MAX_STEPS)")


def _no_time(r):
    return {k: v for k, v in r.items() if k != "seconds"}       # "seconds" is measured, informational only


def test_the_step_limit_is_deterministic():
    """The limit counts search steps (MAX_STEPS), not time: Gill at order 4 is decided with the default budget, and
    with a budget of 20 steps it stops at the same place, with the same output, every time."""
    assert R.order(GILL, 4)["verdict"] == R.VERIFIED
    a, b = R.order(GILL, 4, steps=20), R.order(GILL, 4, steps=20)
    assert a["reason"] == "limit: more than 20 steps (exact witness; physverify/rk_box.py MAX_STEPS)"
    assert a["verdict"] == R.UNKNOWN and _no_time(a) == _no_time(b)


def test_verdicts_do_not_depend_on_the_clock(monkeypatch):
    """A clock that jumps 1e6 s at every reading (a very loaded machine) changes no verdict, reason or certificate."""
    cases = [(GILL, 4), (GILL, 5), (KM, 4)]
    before = [_no_time(R.order(m, p)) for m, p in cases]
    assert [r["verdict"] for r in before] == [R.VERIFIED, R.REFUTED, R.VERIFIED]
    t = [0.0]

    def jump():
        t[0] += 1e6
        return t[0]
    monkeypatch.setattr(R.time, "monotonic", jump)
    after = [R.order(m, p) for m, p in cases]
    assert all(r["seconds"] >= 1e6 for r in after)              # the clock did jump
    assert [_no_time(r) for r in after] == before


LIMIT_SECONDS = 30.0    # stated bound for one verdict on a 4- or 5-stage tableau at p = 4 on this 2-CPU VM


def test_wall_time_of_4_and_5_stage_tableaux_at_order_4():
    for name, m in (("Gill (4 stages)", GILL), ("Kutta-Merson (5 stages)", KM),
                    ("SSPRK(5,4) Shu-Osher (5 stages)", ssp.METHODS["ssprk54"])):
        r = _run(name, m, 4)
        assert r["seconds"] < LIMIT_SECONDS
    print("\nwall times:", {k: round(v, 2) for k, v in TIMES.items()})
