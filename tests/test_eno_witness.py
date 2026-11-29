"""ENO jump ratio above order 3 (physverify/eno.py, `zigzag`, `zigzag_limit`, `zigzag_check`): the tapered
zigzag refutes a bound below the published constant and never verifies one; its values by direct evaluation;
the closed forms of J on it; the mirror symmetry of the two tie rules; and, at orders 2 and 3, the family
against the suprema the branch enumeration finds, an independent route to the same numbers.

The published upper bounds 1, 2, 3.5, 6, 10.375, 18.25 for orders 1..6 are those of Fjordholm, Mishra and
Tadmor, "ENO reconstruction and ENO interpolation are stable", Found. Comput. Math. 13 (2013) 139-159
(arXiv:1112.1131), Theorem 4.5 and Table 2. No verdict is taken from them: they are what the family's limits
are compared with here. Specs are in-test dicts; nothing is added under benchmark/. About 6 s."""

import random
from fractions import Fraction as F

import pytest

from physverify import eno

TIES = ("left", "right")
PUBLISHED = {2: F(2), 3: F(7, 2), 4: F(6), 5: F(83, 8), 6: F(73, 4)}
# J on the tapered zigzag (D = 1) is J0 + slope * eps for 0 < eps < 2 / (k - 1)
SLOPE = {2: F(-1, 2), 3: F(-2), 4: F(-23, 4), 5: F(-29, 2), 6: F(-547, 16)}
# J / D by direct evaluation at eps = 1/100, 1/10^4, 1/10^6
VALUES = {2: ("399/200", "39999/20000", "3999999/2000000"),
          3: ("87/25", "17499/5000", "1749999/500000"),
          4: ("2377/400", "239977/40000", "23999977/4000000"),
          5: ("1023/100", "207471/20000", "20749971/2000000"),
          6: ("28653/1600", "2919453/160000", "291999453/16000000")}


def ratio(k, eps, tie):
    w = eno.zigzag(k, eps)
    wp, wm = eno.eno_values(w, k, "eno", tie)
    return (wm - wp) / (w[1] - w[0])


def claim(k, tie, c):
    return eno.check_claim({"order": k, "selection": "eno", "tie": tie}, {"claim": "eno_jump_ratio_at_most", "c": c})


@pytest.mark.parametrize("tie", TIES)
@pytest.mark.parametrize("k", sorted(VALUES))
def test_zigzag_values_by_direct_evaluation(k, tie):
    assert tuple(str(ratio(k, F(1, 10 ** n), tie)) for n in (2, 4, 6)) == VALUES[k]


@pytest.mark.parametrize("tie", TIES)
@pytest.mark.parametrize("k", sorted(SLOPE))
def test_zigzag_closed_form_by_direct_evaluation(k, tie):
    """J = 2 - eps/2, 7/2 - 2 eps, 6 - (23/4) eps, 83/8 - (29/2) eps, 73/4 - (547/16) eps on 0 < eps < 2/(k-1):
    sampled here through `eno_values`, at points spread over the interval and close to both ends."""
    e1 = F(2, k - 1)
    for t in (F(1, 10 ** 9), F(1, 1000), F(1, 7), F(1, 3), F(1, 2), F(5, 8), F(9, 10), F(999, 1000), 1 - F(1, 10 ** 9)):
        w = eno.zigzag(k, t * e1)
        assert w[1] - w[0] == 1
        assert ratio(k, t * e1, tie) == PUBLISHED[k] + SLOPE[k] * t * e1


@pytest.mark.parametrize("k", range(2, eno.ZIGZAG_MAX_ORDER + 1))
def test_zigzag_limit_is_shown_on_the_whole_interval(k):
    """`zigzag_limit` does not sample: it raises unless every stencil choice has one strict sign on the open
    interval. Its stencils are the outermost ones, its affine form is the closed form above, and its J0 is the
    published constant for k <= 6 (for k = 7, 8 we know no published value; the numbers are pinned as run)."""
    (s0, s1), J0, J1, e1 = eno.zigzag_limit(k)
    assert (s0, s1, e1) == ((-k + 1, 0), (1, k), F(2, k - 1)) and J1 < J0
    if k in PUBLISHED:
        assert J0 == PUBLISHED[k] and (J1 - J0) / e1 == SLOPE[k]
    else:
        assert J0 == {7: F(523, 16), 8: F(119, 2)}[k]


def test_plain_zigzag_does_not_reach_the_constants():
    """At eps = 0 every comparison is a tie, both cells go to the same side, and J / D is far below the limit:
    the limit is approached by the family and is not the value at eps = 0."""
    for tie in TIES:
        assert [ratio(k, F(0), tie) for k in range(2, 7)] == [1, F(3, 2), F(5, 2), F(35, 8), F(63, 8)]


@pytest.mark.parametrize("tie", TIES)
@pytest.mark.parametrize("k,below", [(4, "59/10"), (5, "10"), (6, "18")])
def test_a_bound_below_the_published_constant_is_refuted_by_a_witness(k, below, tie):
    r = claim(k, tie, below)
    assert r["verdict"] == "REFUTED"
    w = {int(key[2:]): F(v) for key, v in r["data"].items()}
    assert w == eno.zigzag(k, F(r["eps"]))
    wp, wm = eno.eno_values(w, k, "eno", tie)
    assert (str(wp), str(wm)) == (r["values"]["w^+_i"], r["values"]["w^-_(i+1)"])
    assert (str(wm - wp), str(w[1] - w[0])) == (r["jump"], r["difference"])
    assert w[1] != w[0] and (wm - wp) / (w[1] - w[0]) == F(r["ratio"]) > F(below)


@pytest.mark.parametrize("tie", TIES)
@pytest.mark.parametrize("k", (4, 5, 6))
def test_a_bound_just_below_the_constant_is_still_refuted(k, tie):
    """Closer to the constant than any eps of the fixed list reaches: the eps is computed from the affine form."""
    c = PUBLISHED[k] - F(1, 10 ** 12)
    r = claim(k, tie, str(c))
    assert r["verdict"] == "REFUTED" and c < F(r["ratio"]) < PUBLISHED[k]
    assert F(r["ratio"]) == ratio(k, F(r["eps"]), tie)


@pytest.mark.parametrize("tie", TIES)
@pytest.mark.parametrize("k", (4, 5, 6))
def test_a_bound_at_or_above_the_constant_is_unknown_never_verified(k, tie):
    for c in (PUBLISHED[k], PUBLISHED[k] + F(1, 10 ** 12), PUBLISHED[k] + 1, F(10 ** 6)):
        r = claim(k, tie, str(c))
        assert r["verdict"] == "UNKNOWN" and r["sup_ratio_at_least"] == str(PUBLISHED[k])
        assert f"sup J/D >= {PUBLISHED[k]}, approached as eps -> 0, not attained by it" in r["reason"]
        assert f"reaches J/D = {ratio(k, F(1, 10 ** 6), tie)} and does not exceed {c}" in r["reason"]


def test_where_the_witness_path_does_not_fire():
    """Above ZIGZAG_MAX_ORDER, for a fixed stencil and for the sign property the answer is UNKNOWN as before."""
    r = claim(9, "left", "0")
    assert r["verdict"] == "UNKNOWN" and "up to order 8 only" in r["reason"]
    plain = {"verdict": "UNKNOWN", "reason": "order 4 > 3: the branch enumeration is not attempted"}
    assert eno.check_claim({"order": 4, "selection": {"fixed": 1}}, {"claim": "eno_jump_ratio_at_most", "c": 0}) == plain
    assert eno.check_claim({"order": 4, "selection": "eno"}, {"claim": "eno_sign_property"}) == plain


@pytest.mark.parametrize("k", (2, 3))
def test_enumerated_suprema_against_the_zigzag(k):
    """Two routes to one number. The enumeration's exact supremum (2 and 7/2) is the same for both tie rules,
    equals the zigzag's limit J0, and every member of the family stays strictly below it while coming within
    10^-5 of it. The orders 2 and 3 do not use the family for their verdicts."""
    sups = {eno.sup_ratio(k, "eno", tie) for tie in TIES}
    assert sups == {str(PUBLISHED[k])} == {str(eno.zigzag_limit(k)[1])}
    for tie in TIES:
        vals = [ratio(k, eps, tie) for eps in eno.ZIGZAG_EPS]
        assert all(v < PUBLISHED[k] for v in vals) and vals == sorted(vals) and PUBLISHED[k] - vals[-1] < F(1, 10 ** 5)
        for c, verdict in ((PUBLISHED[k], "VERIFIED"), (vals[-1], "REFUTED")):
            assert eno.decide(k, "eno", tie, {"claim": "eno_jump_ratio_at_most", "c": str(c)})["verdict"] == verdict


@pytest.mark.parametrize("k", (2, 3, 4, 5))
def test_mirror_swaps_the_cells_and_the_tie_rules(k):
    """w'_j = w_(1-j): the values of the mirrored data under the other tie rule are the two values swapped, so
    J and D both change sign and J / D is unchanged. Hence sup J / D is the same for both tie rules at every
    order. Half of the data are small integers, where ties are common and the tie rule matters."""
    rnd = random.Random(k)
    for n in range(400):
        w = {j: F(rnd.randint(-2, 2)) if n % 2 else F(rnd.randint(-64, 64), 16) for j in range(-k + 1, k + 1)}
        mirror = {j: w[1 - j] for j in w}
        for tie, other in (TIES, TIES[::-1]):
            wp, wm = eno.eno_values(w, k, "eno", tie)
            assert eno.eno_values(mirror, k, "eno", other) == (wm, wp)
