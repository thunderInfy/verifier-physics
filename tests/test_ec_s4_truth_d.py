"""The batch D truth script (benchmark/ec_s4/batch_d/truth_d.py, rule D4 of prereg entry
20261210T153143Z-ec-s4-batch-d-decision.md), on our own toy keys only (benchmark/ec_s4/batch_d/toys/toys.json).

The pure-Python rules (near-diagonal skip, thresholds, reasons, summary counts) are tested everywhere. The toy runs
need Julia at ~/office-persist/julia/bin/julia and are skipped where it is absent: CI has no Julia, so on CI only the
pure-Python part runs.
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import mpmath
import pytest

ROOT = Path(__file__).resolve().parents[1]
BATCH = ROOT / "benchmark" / "ec_s4" / "batch_d"
TOYS = BATCH / "toys" / "toys.json"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


T = _load("truth_d", BATCH / "truth_d.py")
HAVE_JULIA = T.JULIA.exists()
needs_julia = pytest.mark.skipif(not HAVE_JULIA, reason="no Julia binary (CI has none); toy runs need it")


# ------------------------------------------------------------------------------------------------ pure Python

def _euler_point(rl, rr, pl, pr):
    return {"rho_ll": Fraction(rl), "rho_rr": Fraction(rr), "p_ll": Fraction(pl), "p_rr": Fraction(pr)}


def test_skip_rule_each_ratio_and_band_edges():
    far = (1, 3, 1, 7)                               # ratios 3, 7, 3/7, 21
    assert not T.skip_point("euler2d", _euler_point(*far))
    assert T.skip_point("euler1d", _euler_point(1, Fraction(104, 100), 1, 7))       # rho ratio 1.04
    assert T.skip_point("euler1d", _euler_point(1, 3, 1, Fraction(296, 100)))       # (rho/p) ratio 3/2.96
    assert T.skip_point("euler3d", _euler_point(1, 3, 1, Fraction(1, 3)))           # (rho p) ratio exactly 1
    assert T.skip_point("euler1d", _euler_point(1, 3, 1, Fraction(105, 100)))       # p ratio 1.05: band is closed
    assert T.skip_point("euler1d", _euler_point(1, 3, 1, Fraction(95, 100)))        # 0.95, closed
    assert not T.skip_point("euler1d", _euler_point(1, 3, 1, Fraction(10501, 10000)))
    assert not T.skip_point("burgers", {"ue_ll": Fraction(1), "ue_rr": Fraction(1)})   # Burgers: never


def test_skip_counts_on_r2_truth_points():
    # D4: "On the r2_truth points this skips 0 to 2 of 24 per Euler system."
    want = {"burgers": 0, "euler1d": 1, "euler2d": 0, "euler3d": 2}
    for system, n in want.items():
        for direction in ("orientation", "normal"):
            _calls, skipped = T.plan({"system": system, "direction": direction})
            assert skipped == n, (system, direction)


def test_plan_directions():
    calls, _ = T.plan({"system": "euler3d", "direction": "orientation"})
    assert {c["o"] for c in calls} == {1, 2, 3}
    assert {c["pair"] for c in calls} == {"LR", "LL"}
    assert len(calls) == 22 * 3 * 2
    calls, _ = T.plan({"system": "euler2d", "direction": "normal"})
    assert {c["o"] for c in calls} == {"n"} and len(calls) == 24 * 2
    assert all(any(x != 0 for x in c["n"]) for c in calls)


def test_label_thresholds():
    assert T.label_of(mpmath.mpf("2e-30")) == "not EC"
    assert T.label_of(mpmath.mpf("1e-30")) == "undecided"       # "exceeds 1e-30" is strict
    assert T.label_of(mpmath.mpf("1e-35")) == "undecided"
    assert T.label_of(mpmath.mpf("1e-40")) == "undecided"       # "below 1e-40" is strict
    assert T.label_of(mpmath.mpf("9e-41")) == "EC"
    assert T.label_of(mpmath.mpf(0)) == "EC"


def test_f64_rel_diff():
    big = [mpmath.mpf(1024), mpmath.mpf(0)]
    assert T.f64_rel_diff(big, [mpmath.mpf(1024), mpmath.mpf(2) ** -30]) == mpmath.mpf(2) ** -40
    assert T.f64_rel_diff(big, [mpmath.mpf(1024) * (1 + mpmath.mpf(2) ** -29), mpmath.mpf(0)]) > T.F64_REL
    assert T.f64_rel_diff([mpmath.mpf(0)], [mpmath.mpf(0)]) == 0
    assert T.f64_rel_diff([mpmath.mpf(0)], [mpmath.mpf("1e-300")]) == mpmath.inf


def test_f64_call_rel_non_finite_clause():
    one, two = [mpmath.mpf(1)], [mpmath.mpf(2)]
    assert T.f64_call_rel("OK", one, "OK", two) == mpmath.mpf(1) / 2
    assert T.f64_call_rel("NONFINITE", one, "OK", two) == mpmath.inf          # Float64 non-finite, reference finite
    assert T.f64_call_rel("OK", one, "NONFINITE", two) == mpmath.inf          # the mirror (rounded-input run only)
    assert T.f64_call_rel("NONFINITE", one, "NONFINITE", two) == 0           # both non-finite: the types agree


def test_old_rows_use_the_secondary_reading():
    r = {"key": "k", "intended": "EC", "truth": "EC", "reasons": [], "own_idiom": False,
         "old_reading": {"truth": "excluded", "reasons": [T.R_F64], "max_f64_rel": "2.6e-9"}}
    (o,) = T.old_rows([r])
    assert o["truth"] == "excluded" and o["reasons"] == [T.R_F64]
    assert r["truth"] == "EC"                                                # the primary row is untouched


def test_reasons_multi_and_exact_wording():
    assert T.REASONS == ["undecided", "fewer than 12 points after skips", "too few defined points",
                         "Julia throws at load or at a point", "every point undefined",
                         "Float64 vs BigFloat differ > relative 2^-30", "check disagrees with intended"]
    assert T.reasons_for("EC", "EC", 24, 24, False, False, False) == []
    assert T.reasons_for("not EC", "EC", 24, 24, False, False, False) == [T.R_DISAGREE]
    # skips alone leave 11: both minimum-points reasons fire (usable <= after skips)
    assert T.reasons_for("EC", "not EC", 11, 11, False, False, True) == [T.R_FEW, T.R_FEW_DEFINED, T.R_F64,
                                                                          T.R_DISAGREE]
    assert T.reasons_for("EC", "EC", 12, 12, False, False, False) == []           # 12 remaining is enough
    # every point undefined: also too few defined points (A-D4b)
    assert T.reasons_for("undecided", "EC", 24, 0, False, True, False) == [T.R_UNDECIDED, T.R_FEW_DEFINED,
                                                                           T.R_ALL_UNDEF]
    # a throw gives no check label, so it is not also a disagreement
    assert T.reasons_for("error", "not EC", 24, 24, True, False, False) == [T.R_THROWS]


def test_usable_points_rule_a_d4b():
    """A-D4b: fewer than 12 USABLE points (24 - skipped - undefined) excludes with 'too few defined points', on its
    own when the skips alone leave 12 or more."""
    assert T.R_FEW_DEFINED == "too few defined points"
    assert T.reasons_for("EC", "EC", 24, 4, False, False, False) == [T.R_FEW_DEFINED]      # 20 of 24 undefined
    assert T.reasons_for("EC", "EC", 24, 11, False, False, False) == [T.R_FEW_DEFINED]
    assert T.reasons_for("EC", "EC", 24, 12, False, False, False) == []                     # 12 usable: enough
    assert T.reasons_for("EC", "EC", 22, 12, False, False, False) == []                     # 2 skipped, 10 undefined
    assert T.reasons_for("EC", "EC", 22, 11, False, False, False) == [T.R_FEW_DEFINED]      # 2 skipped, 11 undefined
    assert T.reasons_for("not EC", "not EC", 23, 1, False, False, False) == [T.R_FEW_DEFINED]
    # its own bucket in the follow-up's (a) table, not "other"
    s = T.summary([_row("g", "EC", "excluded", [T.R_FEW_DEFINED])])
    bb = s["excluded_by_intended_and_bucket"]["EC"]
    assert bb["too few defined points"] == 1 and bb["other"] == 0 and bb["fewer than 12 points after skip"] == 0
    assert s["excluded_by_intended_and_reason"]["EC"][T.R_FEW_DEFINED] == 1


def _row(key, intended, truth, reasons, own=False):
    return {"key": key, "intended": intended, "truth": truth, "reasons": reasons, "own_idiom": own}


def test_summary_counts():
    rows = [_row("a", "EC", "EC", []), _row("b", "not EC", "not EC", []),
            _row("c", "EC", "excluded", [T.R_DISAGREE]),
            _row("d", "not EC", "excluded", [T.R_FEW, T.R_F64, T.R_DISAGREE], own=True),
            _row("e", "EC", "excluded", [T.R_UNDECIDED, T.R_ALL_UNDEF]),
            _row("f", "EC", "excluded", [T.R_THROWS])]
    s = T.summary(rows)
    assert s["keys"] == 6 and s["distinct_excluded"] == 4
    bb = s["excluded_by_intended_and_bucket"]
    assert bb["EC"] == {"label/check disagreement": 1, "fewer than 12 points after skip": 0,
                        "too few defined points": 0,
                        "Float64 vs BigFloat mismatch": 0, "invalid Julia or error at load or at a point": 1,
                        "other": 1}
    assert bb["not EC"] == {"label/check disagreement": 1, "fewer than 12 points after skip": 1,
                            "too few defined points": 0,
                            "Float64 vs BigFloat mismatch": 1, "invalid Julia or error at load or at a point": 0,
                            "other": 0}
    assert s["excluded_by_intended_and_reason"]["EC"][T.R_ALL_UNDEF] == 1
    assert s["disagreements"] == {"total": 2, "intended_EC_check_not_EC": 1, "intended_not_EC_check_EC": 1,
                                  "keys": ["c", "d"]}
    assert s["power_all"]["underpowered"] and s["power_all"]["excluded"] == 4
    assert s["power_own_idiom"]["keys"] == 1


def test_power_bar():
    ok = [_row(f"e{i}", "EC", "EC", []) for i in range(6)] + [_row(f"n{i}", "not EC", "not EC", []) for i in range(6)]
    assert not T.summary(ok)["power_all"]["underpowered"]
    assert T.summary(ok[1:])["power_all"]["underpowered"]                      # 5 counted EC
    six_out = ok + [_row(f"x{i}", "EC", "excluded", [T.R_THROWS]) for i in range(6)]
    assert not T.summary(six_out)["power_all"]["underpowered"]                 # 6 of 18 = one third, not more
    seven_out = ok + [_row(f"x{i}", "EC", "excluded", [T.R_THROWS]) for i in range(7)]
    assert T.summary(seven_out)["power_all"]["underpowered"]


def test_toys_file_is_current_and_well_formed():
    assert subprocess.run([sys.executable, str(BATCH / "toys" / "make_toys.py"), "--check"]).returncode == 0
    data = json.loads(TOYS.read_text(encoding="utf-8"))
    keys = data["keys"]
    assert len(keys) >= 8 and len({k["pkg"] for k in keys}) == len(keys)
    assert {k["system"] for k in keys} == {"burgers", "euler1d", "euler2d", "euler3d"}
    assert {k["direction"] for k in keys} == {"orientation", "normal"}
    for k in keys:
        text = data["packages"][k["pkg"]][k["file"]]
        assert f"function {k['name']}(" in text.split("\n")[k["line"] - 1]


# ------------------------------------------------------------------------------------------------ Julia toy runs

@pytest.fixture(scope="module")
def toy_result(tmp_path_factory):
    out = tmp_path_factory.mktemp("truth_d") / "toys"
    assert T.main([str(TOYS), "--out", str(out)]) == 0
    return json.loads(Path(str(out) + ".json").read_text(encoding="utf-8")), Path(str(out) + ".md").read_text()


@needs_julia
def test_julia_version(toy_result):
    result, _md = toy_result
    assert result["julia_version"] == ["1.10.14"]


@needs_julia
def test_each_toy_outcome(toy_result):
    result, _md = toy_result
    keys = json.loads(TOYS.read_text())["keys"]
    want = {f"{k['pkg']}:{k['name']}": k["expect"] for k in keys}
    want_old = {f"{k['pkg']}:{k['name']}": k["expect_old_reading"] for k in keys}

    def outcome(truth, reasons):
        return truth if truth != "excluded" else "excluded:" + "|".join(reasons)

    got = {r["key"]: outcome(r["truth"], r["reasons"]) for r in result["rows"]}
    got_old = {r["key"]: outcome(r["old_reading"]["truth"], r["old_reading"]["reasons"]) for r in result["rows"]}
    assert got == want                     # primary: A-D4
    assert got_old == want_old             # secondary: the pre-amendment reading (5)
    want_undef = {f"{k['pkg']}:{k['name']}": k["expect_undefined"] for k in keys}
    assert {r["key"]: r["undefined"] for r in result["rows"]} == want_undef
    for r in result["rows"]:               # usable = 24 - skipped - undefined (A-D4b)
        assert r["usable"] == r["points"] - r["skipped"] - r["undefined"]


@needs_julia
def test_toy_details(toy_result):
    result, md = toy_result
    rows = {r["pkg"]: r for r in result["rows"]}
    assert rows["BurgersMislabelC"]["check"] == "EC"
    assert rows["EulerThrowsG"]["check"] == "error" and "inv_gamma_minus_1" in rows["EulerThrowsG"]["errors"][0]
    assert rows["EulerBareLnMeanJ"]["undefined"] == 24 and rows["EulerBareLnMeanJ"]["usable"] == 0
    go = rows["BurgersGeoMeanO"]           # A-D4b: 23 of 24 undefined; the check is EC from the one usable point
    assert (go["undefined"], go["skipped"], go["usable"], go["used"]) == (23, 0, 1, 1)
    assert go["check"] == "EC" and go["reasons"] == go["old_reading"]["reasons"] == [T.R_FEW_DEFINED]
    assert rows["EulerTypeSplitH"]["check"] == "EC"                     # BigFloat path is exact; Float64 is not
    assert rows["EulerSeriesSwitchI"]["skipped"] == 1
    for r in result["rows"]:                                            # the key method is found at its line
        if r["check"] != "error":
            assert r["key_method"].endswith(f":{r['line']}")
            assert r["dispatched_to"]["200"] == r["dispatched_to"]["64"] == r["dispatched_to"]["200r"] \
                == r["key_method"]
    s = result["summary"]
    assert rows["BurgersBadSyntaxL"]["errors"][0].startswith("load: ")
    assert s["distinct_excluded"] == 8
    assert s["disagreements"]["total"] == 1 and s["disagreements"]["intended_not_EC_check_EC"] == 1
    assert "Label/check disagreements: 1 of 19 keys" in md
    assert s["excluded_by_intended_and_bucket"]["EC"]["too few defined points"] == 2
    assert s["excluded_by_intended_and_reason"]["EC"][T.R_FEW_DEFINED] == 2
    # A-D4 vs the old reading: IsmailRoeC moves from excluded to counted; the in-code cancellation toy is excluded
    # under both; the Float64-only log is excluded under both
    assert result["summary_old_reading"]["distinct_excluded"] == 9
    ir = rows["EulerIsmailRoeC"]
    assert mpmath.mpf(ir["max_f64_rel"]) < T.F64_REL < mpmath.mpf(ir["old_reading"]["max_f64_rel"])
    for pkg in ("EulerTypeSplitH", "BurgersShiftedM"):
        assert mpmath.mpf(rows[pkg]["max_f64_rel"]) > T.F64_REL
        assert rows[pkg]["check"] == "EC"
    assert rows["EulerPolarizeN"]["check"] == "EC" and mpmath.mpf(rows["EulerPolarizeN"]["max_f64_rel"]) < T.F64_REL
    assert all(r["f64_both_nonfinite_calls"] == 0 for r in result["rows"])
    assert "## Secondary: the pre-amendment reading" in md


@needs_julia
def test_series_switch_is_ec_only_thanks_to_the_skip():
    data = json.loads(TOYS.read_text(encoding="utf-8"))
    key = next(k for k in data["keys"] if k["pkg"] == "EulerSeriesSwitchI")
    files = data["packages"][key["pkg"]]
    assert T.evaluate_key(key, files)["check"] == "EC"
    noskip = T.evaluate_key(key, files, skip=False)
    assert noskip["check"] == "not EC" and noskip["skipped"] == 0


@needs_julia
def test_timeout_counts_as_a_throw():
    data = json.loads(TOYS.read_text(encoding="utf-8"))
    key = next(k for k in data["keys"] if k["pkg"] == "BurgersSplitA")
    row = T.evaluate_key(key, data["packages"][key["pkg"]], timeout=0.05)
    assert row["truth"] == "excluded" and row["reasons"] == [T.R_THROWS]
    assert row["errors"][0].startswith("timeout")


@needs_julia
def test_committed_toy_result_is_reproduced(toy_result):
    result, md = toy_result
    assert md == (BATCH / "toys" / "RESULT.md").read_text(encoding="utf-8")
    assert result == json.loads((BATCH / "toys" / "RESULT.json").read_text(encoding="utf-8"))
