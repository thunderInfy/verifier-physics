"""ENO sign property and jump bound (physverify/eno.py): the bench's pre-committed verdicts, Fourier–Motzkin on
small systems, and the VERIFIED claims against random data (a test oracle only; the verdicts do not sample).
About 15 s, most of it the cover test at the end."""

import json
import random
from fractions import Fraction as F
from pathlib import Path

import pytest

from physverify import eno, reconstruction

BENCH = Path(__file__).resolve().parent.parent / "benchmark" / "reconstruction" / "eno"
SPECS = {p.stem: json.loads(p.read_text()) for p in sorted(BENCH.glob("*.json"))}
CASES = [(name, i) for name, s in SPECS.items() for i in range(len(s["claims"]))]
RESULTS = {(name, i): r for name, s in SPECS.items() for i, r in enumerate(eno.check(s)["claims"])}


@pytest.mark.parametrize("name,i", CASES)
def test_bench_verdicts_are_the_committed_ones(name, i):
    assert RESULTS[name, i]["verdict"] == SPECS[name]["claims"][i]["expect"], RESULTS[name, i]


def test_reconstruction_layer_dispatches_here():
    s = SPECS["eno2-tie-left"]
    assert reconstruction.check_claim(s["reconstruction"], s["claims"][0])["verdict"] == "VERIFIED"


def test_fourier_motzkin_tracks_strictness():
    one = (F(1),)
    assert eno.fm_solve([(one, F(0), True), ((F(-1),), F(0), True)], 1) is None        # x > 0, x < 0
    assert eno.fm_solve([(one, F(0), False), ((F(-1),), F(0), False)], 1) == [0]       # x >= 0, x <= 0
    x = eno.fm_solve([((F(1), F(-1)), F(0), True), ((F(0), F(1)), F(1), False)], 2)     # x > y >= 1
    assert x[0] > x[1] >= 1
    assert eno.fm_max([((F(-1), F(-1)), F(-2), False), ((F(1), F(0)), F(0), False), ((F(0), F(1)), F(0), False)],
                      (F(1), F(0)), 2) == 2                                               # max x on x + y <= 2


def test_strict_sign_fails_on_linear_data():
    """Why the claim is the weak form: on linear data the ENO jump is 0 while the difference is not."""
    w = {j: F(j) for j in range(-2, 4)}
    wp, wm = eno.eno_values(w, 3, "eno", "left")
    assert wm - wp == 0 and w[1] - w[0] == 1


@pytest.mark.parametrize("k,tie", [(2, "left"), (2, "right"), (3, "left")])
def test_verified_claims_hold_on_random_data(k, tie):
    sup = F(eno.sup_ratio(k, "eno", tie))
    rnd = random.Random(k)
    for _ in range(2000):
        w = {j: F(rnd.choice([rnd.randint(-3, 3), rnd.randint(-40, 40)]), rnd.randint(1, 4)) for j in range(-k + 1, k + 1)}
        wp, wm = eno.eno_values(w, k, "eno", tie)
        J, D = wm - wp, w[1] - w[0]
        assert J * D >= 0 and (D != 0 or J == 0)
        if D:
            assert J / D <= sup


def test_refuting_data_are_reported_with_their_jump():
    for (name, i), r in RESULTS.items():
        if r["verdict"] == "REFUTED":
            rec = SPECS[name]["reconstruction"]
            w = {int(k[2:]): F(v) for k, v in r["data"].items()}
            wp, wm = eno.eno_values(w, rec["order"], rec["selection"], rec.get("tie", "left"))
            assert (str(wm - wp), str(w[1] - w[0])) == (r["jump"], r["difference"])


def test_sup_ratios():
    assert [eno.sup_ratio(1, "eno", "left"), eno.sup_ratio(2, "eno", "left"), eno.sup_ratio(3, "eno", "left")] == \
        ["1", "2", "7/2"]


def test_order_four_is_not_attempted():
    out = eno.check_claim({"order": 4, "selection": "eno"}, {"claim": "eno_sign_property"})
    assert out["verdict"] == "UNKNOWN"


# ---- exact witnesses for holes found in the second batch of the mutation run's survivors
# (benchmark/mutation/survivors_posthoc.json, post hoc)


def test_mutation_fixed_selection_with_another_key_or_a_non_integer_shift_is_a_bad_spec():
    """Exact witness for a hole of the mutation run (post hoc, second batch). The selection is "eno" or
    {"fixed": r} with r an integer (the spec format): a dict with a further key, or a shift that is not an
    integer, names no reconstruction, so no claim about it has a verdict: UNKNOWN, bad spec. In particular
    {"fixed": 1, "typo": 0} must not be read as {"fixed": 1}. Expected value: from the spec format, not from a
    run. That {"fixed": 1} at order 2 is decided, and REFUTED, is derived by hand: both cells use their left
    neighbour, so the two values at x_{i+1/2} are (3 w_i - w_{i-1})/2 and (w_i + w_{i+1})/2, their difference
    is +-(w_{i+1} - 2 w_i + w_{i-1})/2, and with w_i = 0, w_{i+1} = 1 it is +-(1 + w_{i-1})/2, of either sign
    (w_{i-1} = 3 or -3) while w_{i+1} - w_i = 1 > 0: the sign property fails."""
    from physverify import eno
    claim = {"claim": "eno_sign_property"}
    for sel in ({"fixed": 1, "typo": 0}, {"fixed": 1.0}, {"fixed": "1"}):
        r = eno.check_claim({"order": 2, "selection": sel}, claim)
        assert r == {"verdict": "UNKNOWN", "reason": "bad spec: selection is 'eno' or {'fixed': r}"}, sel
    assert eno.check_claim({"order": 2, "selection": {"fixed": 1}}, claim)["verdict"] == "REFUTED"


@pytest.mark.parametrize("k", (2, 3, 4, 6))
def test_a_bound_c_that_divides_by_zero_is_a_bad_spec(k):
    """c = "1/0" is no number: Fraction raises ZeroDivisionError (a ValueError subclass it is not), which the
    parse of c did not catch, at any order. Expected from the spec format: UNKNOWN, bad spec."""
    r = eno.check_claim({"order": k, "selection": "eno"}, {"claim": "eno_jump_ratio_at_most", "c": "1/0"})
    assert r["verdict"] == "UNKNOWN" and r["reason"].startswith("bad spec: "), r


# ---- the cover the enumeration's verdicts rest on

COVER_N = 6000  # data sets per (k, tie) case; 24000 in all


@pytest.mark.parametrize("k,tie", [(2, "left"), (2, "right"), (3, "left"), (3, "right")])
def test_branches_cover_the_data_and_carry_the_real_jump(k, tie):
    """Every data vector lies in at least one piece of `branches()`, and on every piece that contains it the
    piece's linear forms J and D are the real jump and difference (`eno_values`, plain comparisons). By
    construction, checked here on COVER_N exact data sets per case, half of them small integers (ties
    |A| = |B|, zeros and repeated values are common, so many lie on the boundary of several pieces) and half
    multiples of 1/16; not proven in Lean. The constraints have integer coefficients (asserted), so each
    distinct constraint form is evaluated once per data set, on 16 w in integers, and a piece is a list of
    lookups; J and D are evaluated with `eno._dot` in fractions."""
    g = eno.Grid(k)
    forms, pieces = {}, []
    for _, _, J, D, cons in eno.branches(g, "eno", tie):
        assert all(x.denominator == 1 for f, _ in cons for x in f)
        look = [2 * forms.setdefault(tuple(int(x) for x in f), len(forms)) + strict for f, strict in cons]
        pieces.append((J, D, look))
    assert len(pieces) == 16 ** (k - 1)
    rnd = random.Random(1000 * k + (tie == "right"))
    multi = 0
    for n in range(COVER_N):
        if n % 2 == 0:
            w16 = [16 * rnd.randint(-2, 2) for _ in g.idx]
        else:
            w16 = [rnd.randint(-64, 64) for _ in g.idx]
        w = [F(x, 16) for x in w16]
        wd = dict(zip(g.idx, w))
        wp, wm = eno.eno_values(wd, k, "eno", tie)
        ok = []  # ok[2 i] : form i . w >= 0, ok[2 i + 1] : form i . w > 0
        for f in forms:
            v = sum(a * b for a, b in zip(f, w16))
            ok += [v >= 0, v > 0]
        inside = 0
        for J, D, look in pieces:
            if all(ok[t] for t in look):
                inside += 1
                assert eno._dot(J, w) == wm - wp and eno._dot(D, w) == wd[1] - wd[0], (k, tie, wd)
        assert inside >= 1, (k, tie, wd)
        multi += n % 2 == 0 and inside > 1
    assert multi >= 100, multi  # the integer half does land on shared boundaries (A = B = 0 at some step)
