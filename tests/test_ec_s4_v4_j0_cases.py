"""J0's results counted in cases (a case is a set and a key id), as the papers count them:
benchmark/ec_s4/v4/j0_cases.py on out/j0/j0_results.json and out/r2_stored/run/j0/gated.json."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V4 = ROOT / "benchmark" / "ec_s4" / "v4"


def _mod():
    spec = importlib.util.spec_from_file_location("t_j0_cases", V4 / "j0_cases.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


J = _mod()


def test_retroactive_counts_in_cases():
    c = J.retro()
    # (cases, rows)
    assert c["yes"] == (1302, 2436) and c["kept"] == (259, 358) and c["refused"] == (1043, 2078)
    assert c["r2"] == (963, 1939)                                    # round 2's first run: not materialisable
    assert c["rest"] == (339, 497) and c["rest kept"] == (259, 358) and c["rest refused"] == (80, 139)
    assert (c["kept verified only"], c["kept under only"], c["kept both"]) == (135, 43, 81)
    assert (c["reason threw"][0], c["reason differential"][0], c["reason no points"][0],
            c["reason too few points"][0]) == (56, 14, 6, 4)
    assert (c["reason threw"][1], c["reason differential"][1], c["reason no points"][1],
            c["reason too few points"][1]) == (97, 26, 12, 4)
    # ids are not unique across sets: counting by id alone gives other numbers
    assert (c["ids with a yes"], c["ids kept"], c["ids in several sets"]) == (1129, 252, 165)


def test_false_yes_and_cited_in_cases():
    c = J.retro()
    assert (c["false f5"], c["false a7"], c["false blind1"]) == ((18, 34), (13, 22), (26, 47))
    assert c["false"] == (57, 103) and c["false after"] == 0
    assert (c["kept f5"], c["kept a7"], c["kept blind1"]) == ((7, 14), (19, 36), (10, 18))
    assert c["cited cases"] == 82 and c["cited"] == (79, 104)
    assert c["cited refused"] == (77, 102) and c["cited kept"] == (2, 2)
    # Z8 and Z9 of the A4L toys, in the A4 stack only (the paper does not call them false)
    assert c["cited kept names"] == ["a4l evalpoly_series (a4)", "a4l local_chain_log_side (a4)"]
    toys = (V4 / "make_toys_a4l.py").read_text()
    assert 'V("evalpoly_series", "Z8"' in toys and 'V("local_chain_log_side", "Z9"' in toys
    assert c["cited ec refused"] == (5, 5) and c["over refusals"] == 0
    assert c["no load"] == (11, 19) and c["depot"] == (34, 34) and c["kept not ec"] == (4, 6)


def test_per_set_moves_in_cases():
    c = J.retro()
    assert c["moved"] == [("a2", 14, 13), ("a3prime", 16, 13), ("a4", 22, 21), ("a4v", 8, 3), ("a7", 32, 19),
                          ("blind1", 36, 10), ("c3", 72, 66), ("f5", 25, 7), ("frozen-toys", 10, 3)]
    assert c["same sets"] == 12
    assert sum(b for b, _ in c["per set"].values()) == 339 and sum(a for _, a in c["per set"].values()) == 259


def test_round_two_stored_in_cases():
    r = J.r2_stored()
    assert r is not None
    assert r["yes"] == (963, 2889) and r["stacks"] == 3
    assert r["kept"] == (162, 486) and r["untested"] == (801, 2403)
    assert (r["no points"], r["normal direction"], r["false checked"]) == (768, 33, 0)
    # the refutations lost to the series branch are on record now, but J0 gates yes verdicts only
    assert (r["series"], r["series checked"]) == (46, 0)
    # the same 963 cases had a yes in round 2's first run (J0: all 'not materialisable')
    old = {(x["set"], x["id"]) for x in json.loads((V4 / "out" / "j0" / "j0_results.json").read_text())["rows"]
           if x["group"] == "yes" and x["set"].startswith("r2")}
    new = {(x["set"], x["id"]) for x in json.loads(J.R2S_GATED.read_text())}
    assert old == new


def test_round_two_stored_matches_its_results_json():
    s = json.loads((V4 / "out" / "r2_stored" / "results.json").read_text())["j0"]["summary"]
    assert sum(v["yes"] for v in s.values()) == 2889 and sum(v["kept"] for v in s.values()) == 486
    assert all(set(v["kept_by_truth"]) <= {"EC"} for v in s.values())


def test_over_refusals_and_untested_by_population_and_reason():
    """An over-refusal is a yes J0 refuses although Julia (its own run, or an earlier record) says EC; a yes J0 ran
    no Julia on is untested and never an over-refusal. (cases, rows) per population and J0 reason."""
    f = J.refusals()
    assert f["retroactive"]["over"] == {}
    assert f["retroactive"]["untested"] == {"bytes not on record": (963, 1939), "no point builder": (6, 12)}
    # the 5 cited toys the papers do not call false: Julia's run is EC, J0 found no exact value for the reading
    assert f["cited"]["over"] == {"no exact value": (5, 5)} and f["cited"]["untested"] == {}
    assert f["cited"]["over names"] == ["a4l Z1", "a4l Z11", "a4l Z12", "a4l Z3", "a4v W2"]
    assert f["r2 stored"]["over"] == {}
    assert f["r2 stored"]["untested"] == {"no point builder": (768, 2304), "signature not called": (33, 99)}
    assert f["r2 stored"]["untested truth"] == {"EC": 2403}
    assert (f["over cases"], f["over rows"]) == (5, 5)


def test_kept_not_ec_is_float64_only():
    """The 4 cases (6 rows) J0 keeps although its own Float64 run is not EC: in J0's BigFloat run of the same method
    at the same points, and in the reader's exact values, every point the claim covers is EC (below 1e-40). A kind
    'not EC in BigFloat' would be a false yes."""
    k = J.kept_not_ec()
    assert k["by kind"] == {"rounding": (2, 4), "outside the hypothesis": (2, 2)}
    assert k["names"] == {"rounding": ["blind1 B27", "blind1 B37"],
                          "outside the hypothesis": ["blind1 B32", "c3 lm_bad_21"]}
    assert k["max bigfloat"] < 1e-76 and k["max exact"] < 1e-74
    rows = {(x["set"], x["id"], x["stack"]): x for x in k["rows"]}
    assert set(rows) == {("c3", "lm_bad_21", "a4"), ("blind1", "B27", "a6"), ("blind1", "B27", "a4"),
                         ("blind1", "B32", "a4"), ("blind1", "B37", "a6"), ("blind1", "B37", "a4")}
    # rounding by construction: Float64 residual of order one, 2.6e10 times the 1e-10 bound
    assert f"{rows['blind1', 'B27', 'a6']['float64']:.3g}" == "2.62"
    assert f"{rows['blind1', 'B37', 'a6']['float64']:.3g}" == "0.238"
    # VERIFIED-UNDER: NaN only at the 4 equal pairs the hypothesis excludes; under one eps on the 24 it covers
    for key in (("c3", "lm_bad_21", "a4"), ("blind1", "B32", "a4")):
        x = rows[key]
        assert x["verdict"] == "VERIFIED-UNDER" and x["points"] == 24 and x["float64 outside"] == float("inf")
        assert x["float64"] < 2.0 ** -52
    assert rows["c3", "lm_bad_21", "a4"]["truth"] == "wrong"     # C3's property is 'not VERIFIED', which holds


def test_paper_numbers_print_these_counts():
    import sys
    sys.path.insert(0, str(ROOT / "papers" / "scheme-claims"))
    import paper_numbers as pn
    o = pn.ec_j0()
    assert (o["yes"], o["yes rows"], o["rest"], o["rest kept"], o["rest kept rows"], o["false"], o["false rows"]) == (
        "1302", "2436", "339", "259", "358", "57", "103")
    assert (o["r2s yes"], o["r2s kept"], o["r2s untested"], o["r2s no points"], o["r2s normal direction"],
            o["r2s false checked"]) == ("963", "162", "801", "768", "33", "0")
