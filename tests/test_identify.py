"""physverify/identify.py: reading (b) of the IMEX stage 2 entry (addendum (b), items (2)-(5)), and the committed
pre-run checks of item (7) (benchmark/imex_s2/out/B_PRERUN.json; that run is not repeated here: it took 710 s on
the 2-CPU VM, about 0.7 s per literal at 16 digits, see its "seconds" field). Known answers use the stage 1 constants only (the cubic
6x^3 - 18x^2 + 9x - 1 and 2x^2 - 4x + 1 of benchmark/imex_s1/run_ladder.py); no stage 2 table is read."""
import json
import random
from fractions import Fraction as F
from pathlib import Path

import pytest

from physverify import identify as I
from physverify.schemes.checks import REFUTED, UNKNOWN, VERIFIED

ROOT = Path(__file__).resolve().parents[1]
G3_16 = "0.4358665215084590"        # root of 6x^3 - 18x^2 + 9x - 1 in [43/100, 11/25], 16 significant digits
G3_10 = "0.4358665215"
G2_16 = "0.2928932188134525"        # 1 - sqrt(2)/2, root of 2x^2 - 4x + 1 (stage 1 g2)
D2_16 = "-0.7071067811865475"       # -sqrt(2)/2 = g2 - 1 (stage 1 ARS222's d = 1 - 1/(2 g2))


# ---------------------------------------------------------------- D, H_max, box

@pytest.mark.parametrize("text, D", [("0.4300", 4), ("0.43", 2), ("0.000", 0), ("-12.50", 4), ("0.0012", 2),
                                     ("1.0", 2), (G3_16, 16), ("-0.43000000000000", 14)])
def test_significant_digits_trailing_zeros_counted(text, D):
    assert I.significant_digits(text) == D


def test_h_max_matches_entry_examples():
    assert [I.h_max(d, 16) for d in (1, 2, 3, 4)] == [100, 100, 100, 100]
    assert I.h_max(3, 11) >= 18 > I.h_max(3, 10)            # the stage 1 cubic needs D >= 11
    assert I.h_max(4, 16) == 100 and I.h_max(4, 15) < 100     # quartics need D >= 16 for H = 100
    assert all(I.h_max(d, D) == 0 for d in (1, 2, 3, 4) for D in range(0, 5))
    for d in (1, 2, 3, 4):                                    # the closed form of item (3), checked in floats
        for D in range(5, 20):
            H = I.h_max(d, D)
            assert (2 * H + 1) ** (d + 1) <= 10 ** (D - 4)
            assert H == 100 or (2 * H + 3) ** (d + 1) > 10 ** (D - 4)


def test_d_at_most_4_admits_nothing():
    r = I.identify_literal("0.5000")                          # exactly 1/2, D = 4
    assert r["status"] == UNKNOWN and r["count"] == 0 and r["reason"] == "no admissible candidate"
    assert r["H_max"] == {"1": 0, "2": 0, "3": 0, "4": 0}


def test_not_a_decimal_literal_refused():
    for t in ("1e-3", ".5", "5.", "1/2", "abc"):
        r = I.identify_literal(t)
        assert r["status"] == UNKNOWN and r["reason"].startswith("not a decimal literal")


def test_box_is_rk_box_printed_box():
    v, lo, hi = I.printed_box("0.4300")
    assert (v, lo, hi) == (F(43, 100), F(42995, 100000), F(43005, 100000))


# ---------------------------------------------------------------- known answers

def test_kat_stage1_cubic_16_digits():
    r = I.identify_literal(G3_16)
    assert r["status"] == "identified"
    assert r["coeffs"] == [-1, 9, -18, 6] and r["polynomial"] == "6x^3 - 18x^2 + 9x - 1"
    assert r["root_index"] == 2 and r["real_roots"] == 3 and r["D"] == 16
    assert r["isolating_interval"] == r["box"]


def test_kat_stage1_cubic_10_digits_unknown():
    r = I.identify_literal(G3_10)
    assert r["status"] == UNKNOWN and r["count"] == 0 and r["reason"] == "no admissible candidate"


def test_degree_one_hit_reported_as_b_rational():
    r = I.identify_literal("0.3333333333333333")
    assert r["status"] == "identified" and r["degree"] == 1 and r["rational"] == "1/3"
    r = I.identify_literal("-0.5000000000")
    assert r["status"] == "identified" and r["rational"] == "-1/2" and r["coeffs"] == [1, 2]


# ---------------------------------------------------------------- uniqueness (item (4))

def test_two_roots_of_one_polynomial_unknown():
    lo, hi = F(1, 5), F(4, 5)
    assert I.roots_in_box([1, -5, 5], lo, hi) == 2           # 5x^2 - 5x + 1: roots 0.276.., 0.723..
    r = I.uniqueness([{"coeffs": [1, -5, 5], "roots": 2}], lo, hi)
    assert r["status"] == UNKNOWN and r["count"] == 1 and "2 roots of one candidate" in r["reason"]
    # and through the enumeration: in [0.27, 0.73] at degree 2, height 5, it is counted with both roots
    found = I.candidates(F(1, 2), F(27, 100), F(73, 100), 2, 5)
    assert {"coeffs": [1, -5, 5], "roots": 2} in found


def test_two_polynomials_unknown():
    r = I.identify_box(F(1, 2), F(2, 5), F(3, 5), {1: 5, 2: 0})       # 2/5, 1/2, 3/5
    assert r["status"] == UNKNOWN and r["count"] > 1 and len(r["candidates"]) <= I.MAX_REPORTED
    r = I.identify_box(F(1, 2), F(49, 100), F(51, 100), {1: 3})        # only 1/2
    assert r["status"] == "identified" and r["rational"] == "1/2"


def test_candidates_capped_at_ten():
    r = I.identify_box(F(1, 2), F(0), F(1), {1: 20, 2: 3})
    assert r["status"] == UNKNOWN and r["count"] > 10 and len(r["candidates"]) == 10


def test_reducible_and_imprimitive_not_candidates():
    found = I.candidates(F(1, 2), F(49, 100), F(51, 100), 2, 6)
    polys = [tuple(c["coeffs"]) for c in found]
    assert (-1, 0, 4) not in polys and (-2, 0, 8) not in polys and (0, -1, 2) not in polys


# ---------------------------------------------------------------- pruned == exhaustive

BOXES = [("0.4", None), ("0.43", None), ("-0.7", None), ("1.7", None), ("-2.35", None), ("0.05", None),
         ("0.618", None), ("3.1", None)]


@pytest.mark.parametrize("d, H", [(1, 12), (2, 6), (3, 3), (4, 2)])
@pytest.mark.parametrize("text", [b[0] for b in BOXES])
def test_pruned_equals_brute_force(text, d, H):
    v, lo, hi = I.printed_box(text)
    assert I.candidates(v, lo, hi, d, H, "pruned") == I.candidates(v, lo, hi, d, H, "brute")


def test_pruned_equals_brute_force_random_boxes():
    rng = random.Random(7)
    hits = 0
    for _ in range(12):
        digits = rng.choice([2, 3, 4])
        v = F(rng.randrange(-3 * 10 ** digits, 3 * 10 ** digits), 10 ** digits)
        h = F(rng.choice([1, 5, 50]), 10 ** (digits + 1))
        for d, H in ((2, 4), (3, 2)):
            a = I.candidates(v, v - h, v + h, d, H, "pruned")
            assert a == I.candidates(v, v - h, v + h, d, H, "brute")
            hits += len(a)
    assert hits > 0


def test_screen_tolerance_bound_attained_near_box_edge():
    # a root just inside the box edge must survive: sqrt(2) - 1 = 0.41421356..., box of a 6-digit literal whose
    # upper end is just above the root
    lo, hi = F(414203, 10 ** 6), F(4142136, 10 ** 7)
    v = (lo + hi) / 2
    found = I.candidates(v, lo, hi, 2, 2)
    assert {"coeffs": [-1, 2, 1], "roots": 1} in found


# ---------------------------------------------------------------- the pair, conditional (item (5))

ARS222 = dict(
    A_E=[["0", "0", "0"], ["g", "0", "0"], ["d", "1 - d", "0"]], b_E=["d", "1 - d", "0"],
    A_I=[["0", "0", "0"], ["0", "g", "0"], ["0", "1 - g", "g"]], b_I=["0", "1 - g", "g"])


def pair(t, p, lits):
    return I.decide_imex_b(lits, t["A_E"], t["b_E"], t["A_I"], t["b_I"], p)


def test_pair_ars222_conditional_verified_order_2():
    r = pair(ARS222, 2, {"g": G2_16, "d": D2_16})
    assert r["verdict"] == VERIFIED and r["conditional"] and r["assumption"] == I.ASSUMPTION
    c = r["certificate"]
    assert [a["variable"] for a in c["assumed"]] == ["g", "d"]
    assert c["assumed"][0]["polynomial"] == "2x^2 - 4x + 1" and c["assumed"][1]["polynomial"] == "2x^2 - 1"
    assert all(k in c["assumed"][0] for k in ("literal", "root_index", "isolating_interval", "D", "H_max"))
    assert c["field"]["generator"] == "g"
    assert c["field"]["members"][0]["coordinates"] == ["-1", "1"]          # d = g - 1
    assert "conditional on the assumption" in r["text"]


def test_pair_ars222_refuted_order_3():
    r = pair(ARS222, 3, {"g": G2_16, "d": D2_16})
    assert r["verdict"] == REFUTED and r["conditional"]


def test_pair_inline_literals_each_a_variable():
    t = {k: [list(x) for x in v] if k.startswith("A") else list(v) for k, v in ARS222.items()}
    t["A_E"][1][0] = G2_16                     # inline literal: its own variable, same number as g
    r = pair(t, 2, {"g": G2_16, "d": D2_16})
    assert r["verdict"] == VERIFIED
    names = [a["variable"] for a in r["certificate"]["assumed"]]
    assert "A_E[2][1]#1" in names and r["certificate"]["n_variables"] == 3


def test_pair_unidentified_literal_unknown():
    r = pair(ARS222, 2, {"g": "0.292893", "d": D2_16})          # D = 6: 2x^2 - 4x + 1 needs D >= 7
    assert r["verdict"] == UNKNOWN and "not identified" in r["reason"]
    assert r["certificate"]["unidentified"][0]["variable"] == "g"


def test_pair_compositum_limit_field():
    t = {k: [list(x) for x in v] if k.startswith("A") else list(v) for k, v in ARS222.items()}
    t["b_E"] = ["d", "1 - d - s + s", "0"]
    r = pair(t, 2, {"g": G2_16, "d": D2_16, "s": "1.732050807568877"})    # sqrt(3): not in Q(sqrt(2))
    assert r["verdict"] == UNKNOWN and r["reason"].startswith("limit: field")


def test_pair_rationals_only():
    t = dict(A_E=[["0", "0"], ["0.5000000000", "0"]], b_E=["0", "1"],
             A_I=[["0", "0"], ["0", "0.5000000000"]], b_I=["0", "1"])
    r = pair(t, 2, {})
    assert r["verdict"] == VERIFIED and r["certificate"]["field"] is None
    assert {a["rational"] for a in r["certificate"]["assumed"]} == {"1/2"}


def test_pair_decimal_zero_below_diagonal_is_a_variable():
    t = dict(A_E=[["0.000", "0"], ["0.5000000000", "0"]], b_E=["0.000", "1"],
             A_I=[["0", "0.0"], ["0", "0.5000000000"]], b_I=["0", "1"])
    r = pair(t, 2, {})
    assert r["verdict"] == UNKNOWN and "b_E[1]#1" in r["reason"]          # D = 0 there; structural zeros exact


# ---------------------------------------------------------------- the committed pre-run checks (item (7))

def test_b_prerun_committed_output_consistent():
    out = json.loads((ROOT / "benchmark/imex_s2/out/B_PRERUN.json").read_text())
    assert out["seed"] == 20261209
    k16, k10 = out["kat"]["16"], out["kat"]["10"]
    assert k16["literal"] == G3_16 and k16["status"] == "identified" and k16["coeffs"] == [-1, 9, -18, 6]
    assert k10["literal"] == G3_10 and k10["status"] == UNKNOWN and k10["count"] == 0
    assert out["kat_pass"] is True
    for D in ("16", "12"):
        c = out["control"][D]
        assert len(c["literals"]) == 1000 and len(set(c["literals"])) == 1000
        assert all(I.significant_digits(x) == int(D) and -1 < F(x) < 1 for x in c["literals"])
        assert c["identified"] == len(c["hits"])
        assert c["heuristic"] == "heuristic, predicts about 0.1"
    stop = any(out["control"][D]["identified"] > 5 for D in ("16", "12"))
    assert out["stop"] is stop and out["pass"] is (out["kat_pass"] and not stop)
    # the generator reproduces the committed literals (seed recorded, not rerun with another)
    import importlib.util
    spec = importlib.util.spec_from_file_location("b_prerun", ROOT / "benchmark/imex_s2/b_prerun.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    lits = mod.control_literals()
    assert lits["16"] == out["control"]["16"]["literals"] and lits["12"] == out["control"]["12"]["literals"]
    # spot re-identification: every hit, and the first literal at each length
    for D in ("16", "12"):
        c = out["control"][D]
        for h in c["hits"]:
            assert I.identify_literal(h["literal"])["coeffs"] == h["coeffs"]
        assert I.identify_literal(c["literals"][0])["status"] == (
            "identified" if c["literals"][0] in {h["literal"] for h in c["hits"]} else UNKNOWN)
