"""EXPLORATORY check (after ladder run 1; no rung, verdict or grade depends on it): benchmark/imex_s3/exploratory/
ssp433_edge.py re-derives, in exact rational arithmetic from the committed run 1 L2 certificates and the ladder's own
system builder, that the root of SSP433's kept system is on the lower edge of X_η, and that every order condition of
the key vanishes at that point of the closed printed box. All comparisons here are exact (Fractions, ==)."""
from __future__ import annotations

import importlib.util
from fractions import Fraction
from pathlib import Path

DIR = Path(__file__).resolve().parents[1] / "benchmark" / "imex_s3" / "exploratory"


def _load():
    spec = importlib.util.spec_from_file_location("imex_s3_ssp433_edge", DIR / "ssp433_edge.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


MOD = _load()
OUT = MOD.compute()           # runs every assertion of the script


def test_committed_output_matches_a_rerun():
    assert (DIR / "ssp433_edge_out.md").read_text(encoding="utf-8") == MOD.render(OUT)
    assert OUT["label"].startswith("EXPLORATORY")


def test_exact_facts_both_keys():
    assert [f["key"] for f in OUT["keys"]] == ["CliMA/ClimaTimeSteppers.jl#41", "CliMA/ClimaTimeSteppers.jl#77"]
    for f in OUT["keys"]:
        a = Fraction(f["alpha"])
        b, h = Fraction(f["beta_root"]), Fraction(f["eta_root"])
        xb = [Fraction(v) for v in f["X_beta"]]
        xh = [Fraction(v) for v in f["X_eta"]]
        assert [Fraction(v) for v in f["mixed_second_difference"]] == [0, 0]
        assert Fraction(f["det"]) != 0
        assert h == xh[0]
        assert h == (1 - 2 * a) / 4
        assert b == a / 4
        assert xb[0] < b < xb[1]
        assert Fraction(f["K_eta_lower"]) < xh[0]
        assert xh[0] - Fraction(f["K_eta_lower"]) == Fraction(f["K_eta_undershoot_below_X_eta_lower"])
        assert Fraction(f["K_eta_undershoot_below_X_eta_lower"]) > 0
        assert f["conditions_checked"] == f["kept_count"] + f["dependent_count"] == 20
        assert f["all_conditions_zero_at_point"] is True and f["point_in_closed_box"] is True
