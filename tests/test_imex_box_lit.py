"""imex_box.imex_order_box_lit (box variables = the source's decimal literals) and the rank-deficient UNKNOWN reason.

Stage 1 tables only, written in literal form here: ARS343 built on the stage 1 SD3 implicit table (g3 = root of
6x^3 - 18x^2 + 9x - 1, benchmark/prereg/20261209T084957Z-prereg-imex-s1-ladder.md) with an explicit half derived in
this file (a42 = a43 = 1/2 exactly, a31 and a32 polynomials in g3 reduced modulo the cubic, checked exactly below),
ARS222 with its two constants as named literals, and synthetic pairs. No stage 2 table is read or run. n (every
literal variable: listed ones used and unnamed occurrences, addendum (c) item 3), n_in_conditions (those in some
expanded condition), n_named (listed) and m are checked against hand counts written beside each test."""
import copy
import re
from decimal import Decimal
from fractions import Fraction as F

import pytest

from physverify import imex_box as IB
from physverify import imex_box_recheck as IBR
from physverify import rk_box

from test_imex_box import (ARS222, MID_Q, SSP2_Q, ARS443_E, ARS443_I, R2, ars443, decimal_pair, exact_text,
                           kutta3_sqrt2, printed, sig)

lit = IB.imex_order_box_lit


def run(literals, pair, p, **kw):
    v = lit(literals, *pair, p, **kw)
    if v["certificate"] is not None and v["m"] is not None:
        c = v["certificate"]
        keys = ("n", "n_in_conditions", "n_named", "m")
        assert all(type(c[k]) is int for k in keys)
        assert {k: c[k] for k in keys} == {k: v[k] for k in keys}
        inp = {k: c["input"][k] for k in ("literals", "A_E", "b_E", "A_I", "b_I")}
        assert IBR.lit_counts(inp, p) == {k: v[k] for k in keys}
        assert IBR.counts(inp, p) == (v["n"], v["m"])
    return v


def _with_k(reason: str, k: int) -> str:
    """An entry-wise reason with the literal reader's counts: "(n = N, m = M)" -> "(n = N, n_in_conditions = k,
    m = M)" (also "; n = N, m = M" of a limit reason)."""
    head, sep, tail = reason.rpartition(", m = ")
    assert sep and re.search(r"n = \d+$", head), reason
    return f"{head}, n_in_conditions = {k}{sep}{tail}"


def rounded(x: Decimal, places: int) -> str:
    """x rounded (half-even, not truncated) to `places` digits after the point."""
    return format(x.quantize(Decimal(1).scaleb(-places)), "f")


# ---------------------------------------------------------------- ARS343 in literal form (stage 1 field g3)

# g3 = 0.43586652150845899941601945... (root of 6x^3 - 18x^2 + 9x - 1 in [43/100, 11/25]), printed to 16 places
G3 = "0.4358665215084590"
_B1 = "-3/2*γ^2 + 4*γ - 1/4"           # SD3: b1 = -(6 g3^2 - 16 g3 + 1)/4
_B2 = "3/2*γ^2 - 5*γ + 5/4"            # SD3: b2 = (6 g3^2 - 20 g3 + 5)/4
# explicit half: c_E = c_I = (0, g, (1 + g)/2, 1), b_E = b_I; a42 = a43 = 1/2 chosen here, a41 = 1 - a42 - a43 = 0,
# a32 from b . A_E c = 1/6 (divided by b2 g, reduced mod the cubic), a31 = (1 + g)/2 - a32
_A31 = "-13/8 + 11/2*γ - 15/8*γ^2"
_A32 = "17/8 - 5*γ + 15/8*γ**2"
ARS343_L = ([["0", "0", "0", "0"], ["γ", "0", "0", "0"], [_A31, _A32, "0", "0"], ["0", "1/2", "1/2", "0"]],
            ["0", _B1, _B2, "γ"],
            [["0", "0", "0", "0"], ["0", "γ", "0", "0"], ["0", "(1 - γ)/2", "γ", "0"], ["0", _B1, _B2, "γ"]],
            ["0", _B1, _B2, "γ"])
CUBIC = [F(-1), F(9), F(-18), F(6)]          # coefficients of g^0..g^3


def _mod_cubic(poly):
    """A univariate rk_box polynomial (variable index 0) reduced modulo 6g^3 - 18g^2 + 9g - 1: [c0, c1, c2]."""
    c = [F(0)] * (1 + max([e for m in poly for _i, e in m] + [0]))
    for m, v in poly.items():
        c[sum(e for _i, e in m)] += v
    for k in range(len(c) - 1, 2, -1):
        q, c[k] = c[k] / CUBIC[3], F(0)
        for j in range(3):
            c[k - 3 + j] -= q * CUBIC[j]
    return (c + [F(0)] * 3)[:3]


def test_ars343_literal_table_is_exactly_order_3_at_the_root():
    """The test table itself: every coloured residual up to order 3, as a polynomial in g, is 0 modulo the cubic
    (so the exact pair at g = g3 has IMEX order 3), and the order-4 claim is outside the stage-1 cap."""
    prob = IB.LitProblem({"γ": G3}, *ARS343_L, 3)
    assert prob.names == ["γ"] and len(prob.conditions) == 20
    assert all(_mod_cubic(g) == [0, 0, 0] for _lab, g, _r in prob.conditions)


def test_ars343_literal_one_variable():
    """Hand count: one listed literal, γ (n_named = 1, n = 1); every entry is a polynomial in it. p = 1: E and I
    are b . 1 - 1 = (b1 + b2 + g) - 1 = 0 identically, so m = 0, n_in_conditions = 0 (γ appears in no expanded
    condition), route exact over the box. p = 2: the trees E[E], E[I], I[E], I[I] (b . c - 1/2) involve γ: m = 4,
    n_in_conditions = 1. p = 3: m = 18 (E and I stay identically 0), n_in_conditions = 1. With n < m and no
    rational witness (γ's box holds no root of the cubic), UNKNOWN with rk_box's n < m reason (the search variable
    is γ alone). A γ printed to 4 places (0.4358, box +-5e-5 missing the root) is REFUTED box-wide."""
    v = run({"γ": G3}, ARS343_L, 1)
    assert (v["verdict"], v["route"], v["n"], v["n_in_conditions"], v["m"], v["n_named"]) == \
        ("VERIFIED", "exact", 1, 0, 0, 1)
    assert v["text"].startswith("VERIFIED: every pair in the box has IMEX order 1")
    for p, m in ((2, 4), (3, 18)):
        v = run({"γ": G3}, ARS343_L, p)
        assert (v["verdict"], v["route"], v["n"], v["n_in_conditions"], v["m"], v["n_named"]) == \
            ("UNKNOWN", None, 1, 1, m, 1)
        assert f"fewer decimal entries (1) than conditions that involve them ({m}): no square system" in v["reason"]
        assert v["witness_search"]["found"] is False
        assert [F(x) for x in v["certificate"]["printed_box"]["γ"]] == [F("0.43586652150845895"),
                                                                         F("0.43586652150845905")]
    v = run({"γ": "0.4358"}, ARS343_L, 3)
    assert (v["verdict"], v["route"], v["n"], v["m"]) == ("REFUTED", "box_wide", 1, 18)
    assert IBR.recheck(v) == (True, "")


def test_ars343_every_entry_own_literal():
    """The same table with every entry printed to 16 places as its own unnamed literal (no names): n counts the
    unnamed literals, the entry-wise reader's n (A_E: 3 decimals below the diagonal, a41 = 0 and a42 = a43 = 1/2
    exact; b_E: 3; A_I: 6 on/below the diagonal outside column 1; b_I: 3 -> n = 15 at p = 3, all of them in some
    condition, n_in_conditions = 15, m = 20). n < m and no exact witness: UNKNOWN; the literal and the entry-wise
    readers agree word for word but for the n_in_conditions in the reason's counts."""
    prob = IB.LitProblem({"γ": G3}, *ARS343_L, 3)
    from mpmath import findroot, mp, mpf

    def txt(P):
        """An entry polynomial in g as text: exact constants as themselves, the rest at g3 rounded to 16 places."""
        if not P or list(P) == [()]:
            return str(P.get((), 0))
        v = sum(mpf(c.numerator) / c.denominator * r ** sum(e for _i, e in mono) for mono, c in P.items())
        return rounded(Decimal(mp.nstr(v, 30)), 16)

    with mp.workdps(40):
        r = findroot(lambda x: 6 * x ** 3 - 18 * x ** 2 + 9 * x - 1, mpf("0.4358"))
        (AE, bE), (AI, bI) = prob.tabs["E"], prob.tabs["I"]
        pair = ([[txt(x) for x in r_] for r_ in AE], [txt(x) for x in bE], [[txt(x) for x in r_] for r_ in AI],
                [txt(x) for x in bI])
    assert pair[0][3] == ["0", "1/2", "1/2", "0"]
    v = run({}, pair, 3)
    w = IB.imex_order_box(*pair, 3)
    assert (v["verdict"], v["n"], v["n_in_conditions"], v["m"], v["n_named"]) == ("UNKNOWN", 15, 15, 20, 0)
    assert (w["verdict"], w["n"], w["m"]) == ("UNKNOWN", 15, 20)
    assert w["reason"].endswith(" (n = 15, m = 20)")
    assert v["reason"] == _with_k(w["reason"], 15) and v["jacobian_rank"] == w["jacobian_rank"]


# ---------------------------------------------------------------- ARS222 with named literals; tying changes n

_g = 1 - 1 / R2                  # stage 1 g2 = 1 - 1/sqrt 2 (root of 2x^2 - 4x + 1)
_d = 1 - 1 / (2 * _g)            # = -1/sqrt 2
GAM, DEL = rounded(_g, 16), rounded(_d, 16)
ARS222_L = ([["0", "0", "0"], ["γ", "0", "0"], ["δ", "1 - δ", "0"]], ["δ", "1 - δ", "0"],
            [["0", "0", "0"], ["0", "γ", "0"], ["0", "1 - γ", "γ"]], ["0", "1 - γ", "γ"])


def test_ars222_named_literals():
    """δ, γ named (n_named = 2, n = 2). p = 1: E = δ + (1 - δ) - 1 and I = (1 - γ) + γ - 1 are identically 0:
    m = 0, n_in_conditions = 0, route exact (every pair in the box). p = 2: E[E] = E[I] = (1 - δ)γ - 1/2 and I[E] =
    I[I] = (1 - γ)γ + γ - 1/2 involve γ and δ: m = 4, n = n_in_conditions = 2 < m, no rational witness: UNKNOWN.
    p = 3: refuted box-wide (ARS222 is a second-order pair). Mis-rounded literals (16 places truncated instead of
    rounded) are refuted at p = 2."""
    assert (GAM, DEL) == ("0.2928932188134525", "-0.7071067811865475")
    lits = {"δ": DEL, "γ": GAM}
    v = run(lits, ARS222_L, 1)
    assert (v["verdict"], v["route"], v["n"], v["n_in_conditions"], v["m"], v["n_named"]) == \
        ("VERIFIED", "exact", 2, 0, 0, 2)
    v = run(lits, ARS222_L, 2)
    assert (v["verdict"], v["route"], v["n"], v["n_in_conditions"], v["m"], v["n_named"]) == \
        ("UNKNOWN", None, 2, 2, 4, 2)
    assert "fewer decimal entries (2) than conditions that involve them (4): no square system" in v["reason"]
    assert list(v["certificate"]["variables"]) == ["δ", "γ"]
    assert v["certificate"]["variables"]["γ"]["in"] == ["A_E[2][1]", "A_I[2][2]", "A_I[3][2]", "A_I[3][3]",
                                                         "b_I[2]", "b_I[3]"]
    v = run(lits, ARS222_L, 3)
    assert (v["verdict"], v["route"], v["n"], v["n_in_conditions"], v["m"]) == ("REFUTED", "box_wide", 2, 2, 16)
    v = run({"δ": "-0.7071067811865476", "γ": "0.2928932188134524"}, ARS222_L, 2)
    assert (v["verdict"], v["route"]) == ("REFUTED", "box_wide")


def test_tying_changes_n():
    """The IMEX midpoint pair with its two 1/2 entries (A_E[2][1], A_I[2][2]) printed 0.5: one named literal h used
    twice gives n = 1, the same digits written twice unnamed give n = 2 (identical unnamed strings are NOT tied); m = 4
    both ways (E[E], E[I], I[E], I[I]), and the witness 1/2 decides both (exact_witness). ARS222 with every entry its
    own literal (no names) is the entry-wise reading: n = 10 at p = 2, Krawczyk VERIFIED; tied through δ and γ (above)
    n = 2 and UNKNOWN."""
    tied = run({"h": "0.5"}, ([["0", "0"], ["h", "0"]], ["0", "1"], [["0", "0"], ["0", "h"]], ["0", "1"]), 2)
    loose = run({}, ([["0", "0"], ["0.5", "0"]], ["0", "1"], [["0", "0"], ["0", "0.5"]], ["0", "1"]), 2)
    assert (tied["verdict"], tied["route"], tied["n"], tied["n_in_conditions"], tied["m"], tied["n_named"]) == \
        ("VERIFIED", "exact_witness", 1, 1, 4, 1)
    assert (loose["verdict"], loose["route"], loose["n"], loose["n_in_conditions"], loose["m"], loose["n_named"]) == \
        ("VERIFIED", "exact_witness", 2, 2, 4, 0)
    assert tied["certificate"]["search"]["witness"] == {"h": "1/2"}
    assert loose["certificate"]["search"]["witness"] == {"A_E[2][1]": "1/2", "A_I[2][2]": "1/2"}
    v = run({}, ARS222, 2)
    assert (v["verdict"], v["route"], v["n"], v["m"]) == ("VERIFIED", "krawczyk", 10, 6)


def test_several_literals_in_one_entry_and_negative_literals():
    """An entry holding two unnamed literals gives two variables, entry#1 and entry#2 (left to right); a minus
    written directly before a literal belongs to it ("-0.25" has the box of -0.25 +- 5e-3). Midpoint pair with
    A_E[2][1] = "0.25 + 0.25" and A_I[2][2] = "1 - -0.5 - 1" (= 0.5): n = 3, m = 4; the witness decides."""
    pair = ([["0", "0"], ["0.25 + 0.25", "0"]], ["0", "1"], [["0", "0"], ["0", "1 - -0.5 - 1"]], ["0", "1"])
    v = run({}, pair, 2)
    assert (v["verdict"], v["route"], v["n"], v["n_in_conditions"], v["m"]) == ("VERIFIED", "exact_witness", 3, 3, 4)
    box = v["certificate"]["printed_box"]
    assert set(box) == {"A_E[2][1]#1", "A_E[2][1]#2", "A_I[2][2]"}
    assert box["A_I[2][2]"] == ["-11/20", "-9/20"]


# ---------------------------------------------------------------- the literal API = the entry-wise API, entry by entry

_PAIRS = [(ARS222, (1, 2, 3)), (ars443(4), (2, 3)), (decimal_pair(MID_Q, 1), (1, 2)),
          (decimal_pair(SSP2_Q, 6), (2, 3)), (printed(*kutta3_sqrt2()) * 2, (2, 3)),
          (exact_text(SSP2_Q), (2, 3)), (exact_text(ARS443_E + ARS443_I), (1, 3)), (SSP2_Q, (2,)),
          (([["0", "0"], ["0", "0"]], ["0.5", "0.5"], [["0", "0"], ["0", "0"]], ["0.5", "0.5"]), (1, 2)),
          (([["0", "0"], ["1", "0"]], ["1/2", "1/2"], [["0", "0"], ["0.3", "0"]], ["1/2", "1/2"]), (1,)),
          (([["0", "0"], ["1", "0"]], ["1/2", "1/2"], [["0", "0"], ["1", "-1"]], ["0.5", "0.5"]), (2,)),
          (([["0.0", "0"], ["0.5", "0.000"]], ["0", "1"], decimal_pair(MID_Q, 1)[2], ["0", "1"]), (2,))]


def _wrong_digit():
    pair = ars443(6)
    pair[0][2][0] = "0.611211"
    return pair


@pytest.mark.parametrize("pair,ps", _PAIRS + [(_wrong_digit(), (3,))])
def test_every_entry_its_own_literal_matches_entry_wise(pair, ps):
    """With no names, every decimal entry is its own unnamed literal named by its position, so the literal reader's
    search is the entry-wise one: verdict, route, m, text, certificate search, printed box, assumptions, witness
    statistics, jacobian_rank and n agree; the reason agrees but for the n_in_conditions in its counts.
    n_in_conditions is the number of box entries that appear in some condition (the re-check's count), e.g. ARS222
    at p = 1: 4 (b_E[1], b_E[2], b_I[2], b_I[3]) of n = 10."""
    for p in ps:
        a = IB.imex_order_box(*pair, p)
        b = run({}, pair, p)
        for k in ("verdict", "route", "n", "m", "witness_search", "jacobian_rank", "refused"):
            assert a[k] == b[k], (k, p)
        assert b["text"] == (a["text"] if a["verdict"] != "UNKNOWN" else f"UNKNOWN: {b['reason']}")
        ca, cb = a["certificate"], b["certificate"]
        for k in ("search", "printed_box", "assumptions", "conditions_exact", "route", "box", "failing"):
            assert ca.get(k) == cb.get(k), (k, p)
        appear = {nm for _lab, g, _r in IB.ImexProblem(*pair, p).conditions for nm in rk_box._pvars(g)}
        assert b["n_in_conditions"] == len(appear) and b["n"] == len(ca["printed_box"]) and b["n_named"] == 0
        if a["reason"] is None or a["reason"].startswith("irk_imex"):
            assert a["reason"] == b["reason"]
        else:
            assert b["reason"] == _with_k(a["reason"], len(appear)), (a["reason"], b["reason"])
    if pair is ARS222:
        v = run({}, pair, 1)
        assert (IB.imex_order_box(*pair, 1)["n"], v["n"], v["n_in_conditions"]) == (10, 10, 4)


# ---------------------------------------------------------------- rank-deficient reason (both APIs)

def test_rank_reason_entry_wise_and_literal():
    """ARS443 at 6 places, order 3, witness skipped: n = 28 >= m = 20 but the coloured system is dependent (exact
    Jacobian rank 14, tests/test_imex_box.py): the reason names it, with the numerical rank at the Newton point,
    and jacobian_rank = 14; same in the literal API. Kutta's order-3 table on both sides at p = 2 (n = 12, m = 6,
    E[E] - E[I] - I[E] + I[I] stationary): rank 5. A certified verdict carries jacobian_rank None."""
    for f in (lambda pr, p, **k: IB.imex_order_box(*pr, p, **k), lambda pr, p, **k: run({}, pr, p, **k)):
        v = f(ars443(6), 3, witness=False)
        assert (v["verdict"], v["n"], v["m"], v["jacobian_rank"]) == ("UNKNOWN", 28, 20, 14)
        assert v["reason"].startswith("no condition excluded over the box; coloured conditions dependent: Jacobian "
                                      "rank 14 < m = 20 at the Newton point (numerical rank), no square regular "
                                      "system; Krawczyk failed")
        v = f(printed(*kutta3_sqrt2()) * 2, 2)
        assert (v["verdict"], v["n"], v["m"], v["jacobian_rank"]) == ("UNKNOWN", 12, 6, 5)
        assert "coloured conditions dependent: Jacobian rank 5 < m = 6" in v["reason"]
        v = f(ARS222, 2)
        assert v["verdict"] == "VERIFIED" and v["jacobian_rank"] is None
        v = f(ars443(6), 2, witness=False)
        assert v["verdict"] == "VERIFIED" and v["jacobian_rank"] is None


def test_literal_reason_when_unused_literals_hide_n_below_m():
    """b_E = b_I = (t*t, 1/2) with t = 1/sqrt 2 to 16 places, and decimals in A_E[2][1], A_I[2][2] that no order-1
    condition contains: n = 3 literal variables (t and the two unnamed), n_in_conditions = 1 (t), m = 2 (E and I,
    both t^2 - 1/2), so rk_box's n < m test does not fire; the reason states it in literal terms, and the Jacobian
    (two equal rows) has rank 1."""
    t = rounded(1 / R2, 16)
    v = run({"t": t}, ([["0", "0"], ["0.3", "0"]], ["t*t", "1/2"], [["0", "0"], ["0", "0.7"]], ["t*t", "1/2"]), 1)
    assert (v["verdict"], v["n"], v["n_in_conditions"], v["m"], v["n_named"], v["jacobian_rank"]) == \
        ("UNKNOWN", 3, 1, 2, 1, 1)
    assert len(v["certificate"]["printed_box"]) == 3
    assert ("fewer literal variables in the conditions (n_in_conditions = 1) than conditions that involve them "
            "(m = 2): no square system") in v["reason"]
    assert v["reason"].endswith("(n = 3, n_in_conditions = 1, m = 2)")
    assert "coloured conditions dependent" not in v["reason"]


# ---------------------------------------------------------------- refusals

@pytest.mark.parametrize("literals,entry,why", [
    ({"γ": "0.5"}, "sqrt(2)/2", "function sqrt(...) refused"),
    ({"γ": "0.5"}, "1/γ", "division by a decimal literal"),
    ({"γ": "0.5"}, "2γ", "implicit multiplication"),
    ({"γ": "0.5"}, "2^γ", "an exponent with a decimal literal"),
    ({"γ": "0.5"}, "1e-3", "implicit multiplication"),
    ({"γ": "0.5"}, "β", "not a listed literal"),
    ({"γ": "0.5"}, "√2", "cannot read"),
    ({"γ": "0.5"}, "(γ", "unbalanced"),
    ({"γ": "0.5"}, 0.5, "binary float"),
    ({"γ": "1/2"}, "γ", "not a decimal literal"),
    ({"γ": "0.5"}, "1/0", "division by zero"),
    ({"γ": "0.5"}, "γ^17", "exponent 17"),
])
def test_refusals(literals, entry, why):
    pair = ([["0", "0"], [entry, "0"]], ["0", "1"], [["0", "0"], ["0", "1/2"]], ["0", "1"])
    v = lit(literals, *pair, 2)
    assert v["verdict"] == "UNKNOWN" and v["refused"] and why in v["reason"], v["reason"]
    assert (v["n"], v["n_in_conditions"], v["m"]) == (None, None, None)


def test_structure_and_order_refusals():
    """A_E on or above the diagonal must read 0; an A_I diagonal literal printing zero is a structural zero
    (recorded; z, used only there, is listed but not a box variable: n = 1, n_named = 2); order 4 is refused with
    n counted (h) and n_in_conditions and m not counted."""
    v = lit({"z": "0.000"}, [["0", "γ"], ["γ", "0"]], ["0", "1"], [["0", "0"], ["0", "1/2"]], ["0", "1"], 2)
    assert v["refused"] and "name 'γ'" in v["reason"]
    v = lit({"γ": "0.5"}, [["0", "γ"], ["γ", "0"]], ["0", "1"], [["0", "0"], ["0", "1/2"]], ["0", "1"], 2)
    assert v["refused"] and "strictly lower" in v["reason"]
    v = run({"z": "0.000", "h": "0.5"}, ([["0", "0"], ["h", "0"]], ["0", "1"], [["z", "0"], ["0", "h"]], ["0", "1"]), 2)
    assert (v["verdict"], v["n"], v["n_in_conditions"], v["m"], v["n_named"]) == ("VERIFIED", 1, 1, 4, 2)
    assert v["certificate"]["assumptions"] == [{"entry": "A_I[1][1]", "printed": "z", "value": "0"}]
    assert list(v["certificate"]["printed_box"]) == ["h"]
    v = lit({"h": "0.5"}, [["0", "0"], ["h", "0"]], ["0", "1"], [["0", "0"], ["0", "h"]], ["0", "1"], 4)
    assert v["refused"] and (v["n"], v["n_in_conditions"], v["m"], v["n_named"]) == (1, None, None, 1)
    assert IBR.recheck(v) == (True, "")
    assert IBR.lit_counts(v["certificate"]["input"], 4) == {"n": 1, "n_in_conditions": None, "n_named": 1, "m": None}
    assert not _forged(v, lambda c: c.update(n=2))[0]
    assert not _forged(v, lambda c: c.update(n_in_conditions=1))[0]
    assert not _forged(v, lambda c: c.update(n_named=2))[0]


# ---------------------------------------------------------------- the re-check of literal certificates: forgeries

def _forged(v, edit):
    c = copy.deepcopy(v["certificate"])
    edit(c)
    return IBR.recheck({"verdict": v["verdict"], "certificate": c})


def test_literal_recheck_forgeries():
    tied = run({"h": "0.5"}, ([["0", "0"], ["h", "0"]], ["0", "1"], [["0", "0"], ["0", "h"]], ["0", "1"]), 2)
    kv = run({}, ARS222, 2)                                     # krawczyk, unnamed literals
    rv = run({"γ": "0.4358"}, ARS343_L, 3)                       # box_wide REFUTED, a named literal
    uv = run({"γ": G3}, ARS343_L, 3)                             # UNKNOWN with counts
    ev = run({"γ": G3}, ARS343_L, 1)                             # exact route, n = 1 > n_in_conditions = 0
    hv = run({"t": rounded(1 / R2, 16)},                         # UNKNOWN, n = 3 > n_in_conditions = 1
             ([["0", "0"], ["0.3", "0"]], ["t*t", "1/2"], [["0", "0"], ["0", "0.7"]], ["t*t", "1/2"]), 1)
    for v in (tied, kv, rv, uv, ev, hv):
        assert IBR.recheck(v) == (True, "")
        for k in ("n", "n_in_conditions", "n_named", "m"):
            c0 = v["certificate"][k]
            for bad in (c0 + 1, c0 - 1, None, True, float(c0), str(c0)):
                ok, why = _forged(v, lambda c: c.update({k: bad}))
                assert not ok and why.startswith(f"{k} = "), (k, bad, why)
        if v is ev or v is hv:                                   # the two n's swapped: the old meaning rejected
            ok, why = _forged(v, lambda c: c.update(n=c["n_in_conditions"], n_in_conditions=c["n"]))
            assert not ok and why.startswith("n = ")
            ok, why = _forged(v, lambda c: c.update(n=c["n_in_conditions"]))
            assert not ok and why.startswith("n = ")
    assert (ev["n"], ev["n_in_conditions"], hv["n"], hv["n_in_conditions"]) == (1, 0, 3, 1)
    # an entry map edited: the witness 1/2 no longer solves the conditions, or the counts move
    ok, why = _forged(tied, lambda c: c["input"]["A_I"][1].__setitem__(1, "h + 1/100"))
    assert not ok and "does not hold exactly" in why
    ok, why = _forged(uv, lambda c: c["input"]["b_E"].__setitem__(3, "1/2"))
    assert not ok
    # the literal's text changed (its box moves): the certificate's printed box is not the input's
    ok, why = _forged(rv, lambda c: c["input"]["literals"].__setitem__("γ", "0.43587"))
    assert not ok and "printed_box" in why
    # an unnamed literal tied to a name by the forger (the box changes shape)
    ok, why = _forged(kv, lambda c: c["input"].update(literals={"g": "0.29289321881345248"}))
    assert not ok
    # a box widened, a witness outside its box, a refutation naming a tree that is not excluded
    nm = kv["certificate"]["search"]["free"][0]
    ok, why = _forged(kv, lambda c: c["printed_box"].__setitem__(nm, ["0", "1"]))
    assert not ok and "printed_box" in why
    ok, why = _forged(kv, lambda c: c["search"]["subbox"].__setitem__(
        nm, [str(F(c["printed_box"][nm][0]) - F(1, 10 ** 20)), c["search"]["subbox"][nm][1]]))
    assert not ok and "not inside the printed box" in why
    ok, why = _forged(tied, lambda c: c["search"]["witness"].__setitem__("h", "3/5"))
    assert not ok and "outside its box" in why
    ok, why = _forged(rv, lambda c: c["search"].__setitem__("condition", "E"))
    assert not ok
