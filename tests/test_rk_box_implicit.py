"""rk_box.py and rk_box_recheck.py on implicit tableaux (order only; the implicit box checker, build part A).

Own small tables only (none is a row of the registered ladder in benchmark/prereg/; nothing here is tuned to it).
Each expectation is derived by hand in the comment above it. The explicit regression compares every verdict, text,
reason, witness search and certificate of the explicit tables of tests/test_rk_box.py with the outputs recorded
from rk_box.py as it was before the implicit extension (tests/fixtures/rk_box_explicit_regression.json)."""

from __future__ import annotations

import copy
import hashlib
import json
from fractions import Fraction
from pathlib import Path

import pytest

from physverify import rk_box as R
from physverify import rk_box_recheck as RC
from physverify.schemes import ssp

from test_rk_box import GILL, KM, RK4_B15, SSP33_D12, _rat, _set

F = Fraction
FIXTURE = Path(__file__).parent / "fixtures" / "rk_box_explicit_regression.json"


# ---------------------------------------------------------------- the explicit regression

def _gill_c():
    m = copy.deepcopy(GILL)
    m["butcher"]["c"] = [_rat(F(0)), _rat(F(1, 2)), _rat(F(1, 2)), _rat(F(1))]
    return m


def _gill_c_typo():
    m = _gill_c()
    m["butcher"]["c"][1] = "0.500000000300000"
    return m


def _gill_c_exact():
    m = copy.deepcopy(GILL)
    m["butcher"]["c"] = ["0", "1/2", "1/2", "1"]
    return m


_KM_BAD = ["A[2][1]", "A[3][1]", "A[3][2]", "A[4][1]", "A[4][2]", "A[4][3]", "A[5][1]", "A[5][2]"]

# (name, method, p, keyword arguments): the explicit inputs of tests/test_rk_box.py
EXPLICIT_CASES = [
    ("gill p4", lambda: GILL, 4, {}),
    ("gill p5", lambda: GILL, 5, {}),
    ("gill p4 no witness", lambda: GILL, 4, {"witness": False}),
    ("km p4", lambda: KM, 4, {}),
    ("km p5", lambda: KM, 5, {}),
    ("km p4 no witness", lambda: KM, 4, {"witness": False}),
    ("km p4 singular free set", lambda: KM, 4, {"witness": False, "free_sets": [_KM_BAD]}),
    ("rk4_b15 p4", lambda: RK4_B15, 4, {}),
    ("rk4_b15 p5", lambda: RK4_B15, 5, {}),
    ("rk4_b15 p4 no witness", lambda: RK4_B15, 4, {"witness": False}),
    ("ssp33_d12 p2", lambda: SSP33_D12, 2, {}),
    ("ssp33_d12 p3", lambda: SSP33_D12, 3, {}),
    ("ssp33_d12 p4", lambda: SSP33_D12, 4, {}),
    ("ssprk33 exact p3", lambda: ssp.METHODS["ssprk33"], 3, {}),
    ("ssprk33 exact p4", lambda: ssp.METHODS["ssprk33"], 4, {}),
    ("rk4 exact p4", lambda: ssp.METHODS["rk4"], 4, {}),
    ("rk4 exact p5", lambda: ssp.METHODS["rk4"], 5, {}),
    ("ssprk54 p4", lambda: ssp.METHODS["ssprk54"], 4, {}),
    ("ssprk54 p5", lambda: ssp.METHODS["ssprk54"], 5, {}),
    ("gill c given p4", _gill_c, 4, {}),
    ("gill c typo p4", _gill_c_typo, 4, {}),
    ("gill c exact p4", _gill_c_exact, 4, {}),
    ("gill a42 typo p4", lambda: _set(GILL, ["A", 3, 1], "-0.757106781186548"), 4, {}),
    ("gill a42 one ulp p4", lambda: _set(GILL, ["A", 3, 1], "-0.707106781186547"), 4, {}),
]


def _digest(out: dict) -> dict:
    """What must not move: verdict, text, reason, exact flag, witness search, and the certificate byte for byte
    (json.dumps keeps the key order, so a reordered or added key changes the hash)."""
    return {"verdict": out["verdict"], "text": out["text"], "reason": out["reason"], "exact": out["exact"],
            "witness_search": out["witness_search"],
            "certificate_sha256": hashlib.sha256(json.dumps(out["certificate"]).encode()).hexdigest()}


def explicit_outputs() -> dict:
    return {name: _digest(R.order(make(), p, **kw)) for name, make, p, kw in EXPLICIT_CASES}


def test_explicit_tables_give_the_recorded_outputs_byte_for_byte():
    want = json.loads(FIXTURE.read_text())
    got = explicit_outputs()
    assert sorted(got) == sorted(want)
    for name in want:
        assert got[name] == want[name], name


def test_explicit_certificates_carry_no_implicit_key():
    for name, make, p, kw in EXPLICIT_CASES[:3]:
        c = R.order(make(), p, **kw)["certificate"]
        assert not {"implicit", "extra", "assumptions", "table_at_witness", "table_over_X", "det_A"} & set(c)


# ---------------------------------------------------------------- own implicit tables

def _run(method, p, **kw):
    r = R.order(method, p, **kw)
    if r["verdict"] in (R.VERIFIED, R.REFUTED):
        assert RC.recheck(r["certificate"]) == (True, "")
    return r


def _bt(A, b, c=None):
    body = {"A": A, "b": b}
    if c is not None:
        body["c"] = c
    return {"butcher": body}


# implicit midpoint at 2 places: A = (1/2), b = (1); boxes [0.495, 0.505] and [0.995, 1.005]
IM2 = _bt([["0.50"]], ["1.00"])
# trapezoid (2-stage Lobatto IIIA) at 1 place; the first row is printed "0", "0": two structural zeros
TRAP = _bt([["0", "0"], ["0.5", "0.5"]], ["0.5", "0.5"])
# 2-stage Radau IIA, A = [[5/12, -1/12], [3/4, 1/4]], b = (3/4, 1/4), at 8 places
R2_8 = _bt([["0.41666667", "-0.08333333"], ["0.75000000", "0.25000000"]], ["0.75000000", "0.25000000"])
# a 2-stage DIRK with rational entries, A = [[1/4, 0], [1/2, 1/4]], b = (1/2, 1/2), at 3 places
DIRK = _bt([["0.250", "0"], ["0.500", "0.250"]], ["0.500", "0.500"])
# 2-stage Gauss, A = [[1/4, 1/4 - sqrt3/6], [1/4 + sqrt3/6, 1/4]], b = (1/2, 1/2), at 8 places
GAUSS2_8 = _bt([["0.25000000", "-0.03867513"], ["0.53867513", "0.25000000"]], ["0.50000000", "0.50000000"])


def test_box_variables_are_row_major_over_all_of_A_then_b():
    assert R.Problem(R2_8, 1).names == ["A[1][1]", "A[1][2]", "A[2][1]", "A[2][2]", "b[1]", "b[2]"]
    P = R.Problem(DIRK, 1)
    assert P.names == ["A[1][1]", "A[2][1]", "A[2][2]", "b[1]", "b[2]"] and P.implicit
    assert P.assumptions == [{"entry": "A[1][2]", "printed": "0", "value": "0"}]
    # a printed "0.000" ABOVE the diagonal is an exact structural zero too (and listed as printed)
    P = R.Problem(_bt([["0.250", "0.000"], ["0.500", "0.250"]], ["0.500", "0.500"]), 1)
    assert "A[1][2]" not in P.names and P.assumptions[0]["printed"] == "0.000"
    # below the diagonal and in b a printed "0.000" stays a box entry, as for explicit tables
    P = R.Problem(_bt([["0.500", "0"], ["0.000", "0.500"]], ["0.000", "1.000"]), 1)
    assert P.names == ["A[1][1]", "A[2][1]", "A[2][2]", "b[1]", "b[2]"]


def test_implicit_midpoint():
    # order 2: sum b = 1, b a = 1/2; the all-simplest point (1/2, 1) satisfies both: points_tried 1
    r = _run(IM2, 2)
    assert r["text"] == "VERIFIED: a method in the box has order 2 (witness: A[1][1] = 1/2, b[1] = 1)"
    assert r["witness_search"]["points_tried"] == 1
    c = r["certificate"]
    assert c["implicit"] is True and c["assumptions"] == [] and c["extra"] is None
    assert c["table_at_witness"] == {"A": [["1/2"]], "b": ["1"]}
    # order 3: [[t]] = b a^2 is in [0.995 * 0.495^2, 1.005 * 0.505^2] = [0.2438, 0.2563], 1/6 excluded; [[t]]
    # comes before [t,t] in tree order
    r = _run(IM2, 3)
    assert r["verdict"] == R.REFUTED and r["certificate"]["condition"] == "[[t]]"
    # route (ii): two box entries, two conditions, no fixed entry
    r = _run(IM2, 2, witness=False)
    c = r["certificate"]
    assert r["verdict"] == R.VERIFIED and c["method"] == "Krawczyk" and sorted(c["free"]) == ["A[1][1]", "b[1]"]
    assert c["fixed"] == {}
    assert c["table_over_X"] == {"A": [[c["subbox"]["A[1][1]"]]], "b": [c["subbox"]["b[1]"]]}
    # R(inf) = 0: det(A - 1 b^T) = a - b, about -1/2 over the box (R(inf) = -1 at the midpoint rule): refuted
    # box-wide on that row, named r_inf
    r = _run(IM2, 2, extra="r_inf_zero")
    assert r["verdict"] == R.REFUTED and r["certificate"]["condition"] == R.R_INF
    assert r["certificate"]["stability_condition"] == "r_inf"
    assert r["text"].startswith("REFUTED: no method in the box has order 2 and R(inf) = 0 (condition R(inf) = 0 ")


def test_trapezoid_with_a_zero_first_row():
    # the two zeros of row 1 are structural; c = (0, a21 + a22); order 2 at (1/2, 1/2, 1/2, 1/2), points_tried 1
    r = _run(TRAP, 2)
    assert r["verdict"] == R.VERIFIED and r["witness_search"]["points_tried"] == 1
    assert [a["entry"] for a in r["certificate"]["assumptions"]] == ["A[1][1]", "A[1][2]"]
    assert r["certificate"]["table_at_witness"] == {"A": [["0", "0"], ["1/2", "1/2"]], "b": ["1/2", "1/2"]}
    # order 3: [[t]] = b2 a22 c2 in [0.45^2 * 0.9, 0.55^2 * 1.1] = [0.182, 0.333], 1/6 excluded
    r = _run(TRAP, 3)
    assert r["verdict"] == R.REFUTED and r["certificate"]["condition"] == "[[t]]"
    # det A = 0 for every table with a zero first row: deg Q < s, so R(inf) = 0 is refused
    with pytest.raises(R.Unsupported, match="det A is 0 for every table"):
        R.order(TRAP, 2, extra="r_inf_zero")


def test_radau_iia_two_stage_at_8_places():
    # the all-simplest point is the exact table (no rational of denominator < 12 within 5e-9 of 0.41666667, ...)
    r = _run(R2_8, 3)
    assert r["certificate"]["witness"] == {"A[1][1]": "5/12", "A[1][2]": "-1/12", "A[2][1]": "3/4",
                                           "A[2][2]": "1/4", "b[1]": "3/4", "b[2]": "1/4"}
    assert r["witness_search"]["points_tried"] == 1 and r["certificate"]["assumptions"] == []
    # row 2 of A equals b (stiffly accurate), so det(A - 1 b^T) = 0; det A = 5/48 + 3/48 = 1/6 != 0
    r = _run(R2_8, 3, extra="r_inf_zero")
    assert r["verdict"] == R.VERIFIED and r["certificate"]["det_A"] == "1/6"
    assert r["certificate"]["conditions"][-1] == R.R_INF
    assert r["text"].startswith("VERIFIED: a method in the box has order 3 and R(inf) = 0 (witness: A[1][1] = 5/12")
    # order 4: b A A c = 1/36 at the exact table against 1/24 (c = (1/3, 1), Ac = (1/18, 1/2), AAc = (-1/54, 1/6))
    r = _run(R2_8, 4)
    assert r["verdict"] == R.REFUTED and r["certificate"]["condition"] == "[[[t]]]"
    # route (ii): n = 6 box entries, m = 4 conditions; with R(inf) = 0, m = 5 and det A excludes 0 over X
    r = _run(R2_8, 3, witness=False)
    c = r["certificate"]
    assert c["method"] == "Krawczyk" and len(c["free"]) == 4 and len(c["fixed"]) == 2
    for name, (lo, hi) in c["subbox"].items():
        i, j = (int(name[2]) - 1, int(name[5]) - 1) if name[0] == "A" else (None, int(name[2]) - 1)
        assert (c["table_over_X"]["A"][i][j] if i is not None else c["table_over_X"]["b"][j]) == [lo, hi]
    r = _run(R2_8, 3, witness=False, extra="r_inf_zero")
    c = r["certificate"]
    assert r["verdict"] == R.VERIFIED and len(c["free"]) == 5 and R.R_INF in c["conditions"]
    lo, hi = (Fraction(v) for v in c["det_A"])
    assert 0 < lo <= Fraction(1, 6) + Fraction(1, 10 ** 6) and hi < Fraction(1, 6) + Fraction(1, 10 ** 6)


def test_dirk_with_rational_entries():
    # c = (1/4, 3/4); b.c = 1/8 + 3/8 = 1/2: order 2 at the all-simplest point
    r = _run(DIRK, 2)
    assert r["text"] == ("VERIFIED: a method in the box has order 2 (witness: A[1][1] = 1/4, A[2][1] = 1/2, "
                         "A[2][2] = 1/4, b[1] = 1/2, b[2] = 1/2)")
    # order 3: Ac = (1/16, 5/16), b.Ac = 3/16 against 1/6 (residual 1/48, box half-widths 5e-4): [[t]] first
    r = _run(DIRK, 3)
    assert r["verdict"] == R.REFUTED and r["certificate"]["condition"] == "[[t]]"
    # R(inf): A^-1 = [[4, 0], [-8, 4]], b^T A^-1 1 = 2 - 2 = 0, R(inf) = 1; det(A - 1 b^T) = det A * 1 = 1/16,
    # and its enclosure over the whole box excludes 0: REFUTED box-wide, named r_inf
    r = _run(DIRK, 2, extra="r_inf_zero")
    c = r["certificate"]
    assert r["verdict"] == R.REFUTED and c["condition"] == R.R_INF and c["stability_condition"] == "r_inf"
    assert Fraction(c["enclosure"][0]) < Fraction(1, 16) < Fraction(c["enclosure"][1])
    # Q10: det A = 1/16 must exclude 0 over the box as well, and its enclosure is in the certificate
    assert Fraction(c["det_A"][0]) < Fraction(1, 16) < Fraction(c["det_A"][1]) and Fraction(c["det_A"][0]) > 0


# A = [[a11, a12], [a21, a22]] at 1 place around [[1/2, 1/2], [1/10, 1/10]] (half-widths 1/20), b = (1, 0) exact.
# det A = a11 a22 - a12 a21 is 0 at the printed values and its natural enclosure is [-0.06, 0.06]: it holds 0.
# det(A - 1 b^T) = (a11 - 1) a22 - a12 (a21 - 1) = a11 a22 - a22 - a12 a21 + a12, natural enclosure
# [0.0225 - 0.15 - 0.0825 + 0.45, 0.0825 - 0.05 - 0.0225 + 0.55] = [0.24, 0.56]: it excludes 0.
Q10_ONLY_P = _bt([["0.5", "0.5"], ["0.1", "0.1"]], ["1", "0"])


def test_q10_needs_both_z_s_coefficients_to_exclude_0():
    # Order 1 has one condition, b1 + b2 = 1, exact and true here, so the R(inf) row is the only one that could
    # refute. Q10 as registered needs det(A - 1 b^T) AND det A excluded from 0 over the whole box; det A's
    # enclosure holds 0, so there is no box-wide refutation. The verdict is UNKNOWN: the R(inf) row stays in the
    # system and is nonzero over the whole box, so no exact witness exists (all 144 candidate points miss) and the
    # route (ii) linear program cannot reach the row's zero inside the box (the linearized row moves by at most
    # 0.1 for |u| <= 1 against 0.4 at the printed values: max |u| = 4), so it stops there. Never VERIFIED: the row
    # is never 0 in the box.
    r = R.order(Q10_ONLY_P, 1, extra="r_inf_zero")
    assert r["verdict"] == R.UNKNOWN, r["text"]
    assert r["witness_search"] == {"points_tried": 144, "bound": 512, "bound_hit": False, "found": False}
    assert r["reason"].startswith("no condition excluded over the box; ")
    assert "need max |u| = 4.000 > 1" in r["reason"]
    # the same table with det A's enclosure moved off 0 (a22 = 0.3: det A in [0.0925, 0.2075] - [0.0225, 0.0825]
    # = [0.01, 0.185]; det(A - 1 b^T) in [0.01, 0.185] - [0.25, 0.35] + [0.45, 0.55] = [0.11, 0.485]) is refuted
    r = _run(_bt([["0.5", "0.5"], ["0.1", "0.3"]], ["1", "0"]), 1, extra="r_inf_zero")
    c = r["certificate"]
    assert r["verdict"] == R.REFUTED and c["condition"] == R.R_INF and c["stability_condition"] == "r_inf"
    assert Fraction(c["det_A"][0]) > 0 and Fraction(c["enclosure"][0]) > 0

    # a forged refutation of Q10_ONLY_P on the R(inf) row: the row's enclosure is honest and excludes 0, but
    # det A's (true or forged) enclosure does not save it: the re-check computes det A over the box itself
    P = R.Problem(Q10_ONLY_P, 1, extra="r_inf_zero")
    box = dict(zip(P.names, P.box()))
    forged = {"form": "butcher", "input": Q10_ONLY_P["butcher"], "p": 1,
              "box": {n: [str(lo), str(hi)] for n, (lo, hi) in box.items()},
              "implicit": True, "extra": "r_inf_zero", "assumptions": [], "kind": "refuted",
              "condition": R.R_INF, "required": "0", "enclosure": ["6/25", "14/25"], "interval_form": "natural",
              "stability_condition": "r_inf"}
    for det_a in (["-3/50", "3/50"], ["1/100", "1/10"]):
        ok, why = RC.recheck({**forged, "det_A": det_a})
        assert not ok and "det A is not excluded from 0 over the box" in why


def test_gauss_two_stage_order_4_is_overdetermined():
    # 6 box entries, 8 order-4 conditions: no square system; the order-4 2-stage table is irrational, so no
    # rational witness exists, and the 4^6 candidate points exceed the bound: UNKNOWN (overdetermined)
    r = _run(GAUSS2_8, 4)
    assert r["verdict"] == R.UNKNOWN
    assert "overdetermined: fewer decimal entries (6) than conditions that involve them (8)" in r["reason"]
    assert r["witness_search"] == {"points_tried": 512, "bound": 512, "bound_hit": True, "found": False}
    # order 3 (4 conditions): no witness either; certified by Krawczyk (observed: the route is not hand-derived)
    r = _run(GAUSS2_8, 3)
    assert r["verdict"] == R.VERIFIED and r["certificate"]["method"] == "Krawczyk"


def test_points_tried_on_a_hand_counted_case():
    # A exact (implicit), box entries b1 in [0.295, 0.305] and b2 in [0.65, 0.75]; order 1 needs b1 + b2 = 1.
    # Candidates: b1: 3/10 (nothing of denominator < 10 in the box), 7/23, 8/27 (the written 3/10 is already
    # one); b2: 2/3, 3/4, 5/7, then the written 7/10. Ranks by sum, ties lexicographic: (0,0) (0,1) (1,0) (0,2)
    # (1,1) (2,0) (0,3); the sums 29/30, 21/20, 67/69, 71/70, 97/92, 26/27 miss 1, and (0,3) = 3/10 + 7/10 hits
    m = _bt([["1/2", "0"], ["1/2", "1/2"]], ["0.30", "0.7"])
    r = _run(m, 1)
    assert r["certificate"]["witness"] == {"b[1]": "3/10", "b[2]": "7/10"}
    assert r["witness_search"]["points_tried"] == 7


def test_c_condition_sums_over_all_of_the_row():
    # c1 = a11 + a12 = 1/3 for Radau IIA: a sum over j < 1 only would give 0 and refute c1 = 1/3
    m = copy.deepcopy(R2_8)
    m["butcher"]["c"] = ["1/3", "1"]
    r = _run(m, 3)
    assert r["verdict"] == R.VERIFIED and "c[1] = sum_j A[1][j]" in r["certificate"]["conditions"]
    m["butcher"]["c"] = ["0.34", "1"]          # [0.335, 0.345] misses 1/3 +- 1e-8
    r = _run(m, 3)
    assert r["verdict"] == R.REFUTED and r["certificate"]["condition"] == "c[1] = sum_j A[1][j]"


def test_an_exact_implicit_table():
    # backward Euler: order 1; R(inf) = 1 - 1 = 0 and det A = 1
    r = _run(_bt([["1"]], ["1"]), 1, extra="r_inf_zero")
    assert r["text"] == "VERIFIED: this tableau has order 1 and R(inf) = 0" and r["certificate"]["det_A"] == ["1", "1"]
    # a 4-stage implicit table is inside the limit
    r = _run(_bt([["1/2" if i == j else "0" for j in range(4)] for i in range(4)], ["1/4"] * 4), 1)
    assert r["text"] == "VERIFIED: this tableau has order 1"


# ---------------------------------------------------------------- refusals

def test_refusals():
    assert (R.MAX_STAGES_IMPLICIT, R.MAX_STAGES, R.MAX_WITNESS_POINTS) == (4, 8, 512)
    five = _bt([["1/2" if i == j else "0" for j in range(5)] for i in range(5)], ["1/5"] * 5)
    with pytest.raises(R.Unsupported, match="implicit stage limit MAX_STAGES_IMPLICIT = 4"):
        R.order(five, 1)
    with pytest.raises(R.Unsupported, match="implicit Shu-Osher"):
        R.order({"shu_osher": {"alpha": [["1", "0"]], "beta": [["0", "1"]]}}, 1)
    with pytest.raises(R.Unsupported, match="binary float"):
        R.order(_bt([["0.50", 0.25], ["0.50", "0.50"]], ["0.5", "0.5"]), 1)
    with pytest.raises(R.Unsupported, match="explicit table"):
        R.order(RK4_B15, 4, extra="r_inf_zero")
    with pytest.raises(R.Unsupported, match="extra"):
        R.order(IM2, 2, extra="a_stable")


# ---------------------------------------------------------------- the re-check

def test_the_rechecks_laplace_determinant_agrees_with_the_forward_leibniz_one():
    vals = [[F(3, 7), F(-1, 5), F(2), F(0)], [F(1, 9), F(4, 3), F(-5, 2), F(1, 11)],
            [F(0), F(7, 8), F(1, 6), F(-3)], [F(2, 5), F(0), F(9, 4), F(-1, 7)]]
    for n in (1, 2, 3, 4):
        M = [row[:n] for row in vals[:n]]
        fwd = R._pdet([[R._pconst(v) for v in row] for row in M]).get((), F(0))
        own = RC._det([[RC.D.c(v) if v else None for v in row] for row in M])
        assert own.lo == own.hi == fwd


def test_forged_implicit_certificates_fail_the_recheck():
    c = R.order(R2_8, 3)["certificate"]                                   # exact witness
    t = copy.deepcopy(c)
    t["witness"]["A[1][1]"] = str(F(5, 12) + F(1, 10 ** 12))             # in its box; conditions off
    ok, why = RC.recheck(t)
    assert not ok and "does not hold exactly at the witness" in why
    t = copy.deepcopy(c)
    t["table_at_witness"]["A"][0][1] = "0"                                # the table is not the witness's
    assert RC.recheck(t) == (False, "table_at_witness is not the table under the certificate's values")
    t = copy.deepcopy(c)
    t["implicit"] = False
    assert RC.recheck(t)[0] is False

    c = R.order(R2_8, 3, witness=False)["certificate"]                    # Krawczyk
    n = c["free"][0]
    t = copy.deepcopy(c)
    t["subbox"][n] = [t["center"][n], t["center"][n]]                     # a wrong X
    assert RC.recheck(t)[0] is False
    t = copy.deepcopy(c)
    lo, hi = (F(v) for v in t["subbox"][n])
    t["subbox"][n] = [str(lo + (hi - lo) / 4), str(hi)]                   # X shrunk on one side
    assert RC.recheck(t)[0] is False
    t = copy.deepcopy(c)
    t["table_over_X"]["b"][0] = ["3/4", "3/4"]                            # not the table over X x {fixed}
    assert RC.recheck(t) == (False, "table_over_X is not the table under the certificate's values")

    c = R.order(DIRK, 2)["certificate"]
    t = copy.deepcopy(c)                                                  # the printed zero A[1][2] as a variable
    t["box"]["A[1][2]"] = ["-1/2000", "1/2000"]
    t["witness"]["A[1][2]"] = "0"
    assert RC.recheck(t) == (False, "the certificate's box is not the printed box")
    t = copy.deepcopy(c)
    t["assumptions"] = []                                                 # the structural zero not listed
    assert RC.recheck(t) == (False, "the assumptions are not the printed zeros on or above the diagonal")
    t = copy.deepcopy(c)
    t["input"]["A"][0][1] = "0.001"                                       # the input changed under the witness
    assert RC.recheck(t)[0] is False

    c = R.order(R2_8, 3, extra="r_inf_zero")["certificate"]
    t = copy.deepcopy(c)
    t["det_A"] = "1/5"
    assert RC.recheck(t) == (False, "the certificate's det_A does not meet the re-computed one")
    t = copy.deepcopy(c)
    t["p"] = 2                                                            # still a valid certificate (weaker)
    assert RC.recheck(t) == (True, "")
    c = R.order(DIRK, 2)["certificate"]
    t = copy.deepcopy(c)
    t["extra"] = "r_inf_zero"                                             # R(inf) = 1 at the witness
    ok, why = RC.recheck(t)
    assert not ok and "R(inf) = 0 does not hold exactly at the witness" in why

    c = R.order(DIRK, 2, extra="r_inf_zero")["certificate"]               # box-wide R(inf) refutation
    t = copy.deepcopy(c)
    del t["stability_condition"]
    assert RC.recheck(t)[0] is False
    t = copy.deepcopy(c)
    t["condition"], t["required"] = "t", "1"
    t["enclosure"] = ["999/1000", "1001/1000"]
    assert RC.recheck(t)[0] is False

    t = copy.deepcopy(c)
    t["det_A"] = ["1", "2"]                                               # det A = 1/16 +- 2e-4, not in [1, 2]
    assert RC.recheck(t) == (False, "the certificate's det_A does not meet the re-computed one")
    t = copy.deepcopy(c)
    del t["det_A"]                                                        # Q10 needs det A's enclosure too
    assert RC.recheck(t)[0] is False

    t = {"form": "shu_osher", "input": {"alpha": [["1", "0"]], "beta": [["0", "1"]]}, "p": 1, "box": {},
         "kind": "verified", "free": [], "fixed": {}, "conditions": [], "center": {}, "subbox": {}, "Y": []}
    ok, why = RC.recheck(t)
    assert not ok and "implicit Shu-Osher" in why
