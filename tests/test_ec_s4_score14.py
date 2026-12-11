"""EC s4 score14: the committed forecast scores and the POST HOC UNKNOWN-reason table match what the scripts compute."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "benchmark" / "ec_s4" / "score14"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, DIR / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_scores_json_matches_script():
    mod = _load("score14")
    res = mod.compute()
    committed = json.loads((DIR / "SCORES.json").read_text(encoding="utf-8"))
    assert res == committed
    assert mod.main(["--check"]) == 0


def test_scores_label_and_pinned_predictions():
    res = json.loads((DIR / "SCORES.json").read_text(encoding="utf-8"))
    assert res["label"] == "Scores of the forecasts, not of the reader."
    assert all(v["equals_pin_20261210T232509Z"] for v in res["inputs"]["predictions"].values())
    # every binary forecast that resolved has a Brier term per its terms, and none is scored without a probability
    for r in res["rows"]:
        for rd in r["readings"]:
            assert ("brier_terms" in rd) == (r["kind"] == "binary" and rd["resolution"] in ("TRUE", "FALSE"))


def test_unknown_reasons_matches_script():
    mod = _load("unknown_reasons")
    text = (DIR / "UNKNOWN_REASONS.md").read_text(encoding="utf-8")
    assert mod.build() == text
    assert "**POST HOC.**" in text
