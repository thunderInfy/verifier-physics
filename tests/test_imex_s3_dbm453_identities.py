"""EXPLORATORY output check (no verdict depends on it): benchmark/imex_s3/exploratory/DBM453_IDENTITIES.json is what
dbm453_identities.py computes from the committed IMEX stage 2 inputs (the script takes under a second, so it is
rerun), and the committed .md is its rendering."""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "benchmark" / "imex_s3" / "exploratory"


def _load():
    spec = importlib.util.spec_from_file_location("dbm453_identities", DIR / "dbm453_identities.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_committed_json_matches_a_rerun():
    mod = _load()
    old = json.loads((DIR / "DBM453_IDENTITIES.json").read_text())
    assert old["label"].startswith("EXPLORATORY")
    assert old["input_sha256"] == hashlib.sha256((ROOT / old["input"]).read_bytes()).hexdigest()
    assert old["run1_sha256"] == hashlib.sha256((ROOT / old["run1"]).read_bytes()).hexdigest()
    new = mod.run()
    new["source_ties"] = mod.source_ties()
    assert mod.comparable(old) == mod.comparable(new)


def test_committed_md_is_the_rendering():
    mod = _load()
    old = json.loads((DIR / "DBM453_IDENTITIES.json").read_text())
    assert (DIR / "DBM453_IDENTITIES.md").read_text() == mod.render_md(old)


def test_headline_facts():
    d = json.loads((DIR / "DBM453_IDENTITIES.json").read_text())
    t = d["tie_sets"]
    assert [set(t[k]["jacobian_rank_random_points"].values()) for k in ("T0", "T1", "T2")] == [{20}, {10}, {5}]
    assert not any(e["in_span"] for e in t["T0"]["dependent"].values())
    assert all(e["in_span"] and e["residual_identity"] for e in t["T2"]["dependent"].values())
    assert all(e["integer_combination"]["residual_identity"] for e in t["T2"]["dependent"].values()
               if "integer_combination" in e)
