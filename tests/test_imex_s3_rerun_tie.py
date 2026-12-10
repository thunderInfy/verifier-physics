"""benchmark/imex_s3/out/RERUN_TIE.json (prereg addendum (t)(4)) is what rerun_tie.py computes now: the readings are
rerun (about 30 s) and every per-key object compared exactly (no float occurs in it; floats, if any appeared, would
be compared with same_up_to_float_noise's tolerances). The .md is the rendering of the committed JSON."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

from order_output_before_failing_all import older_form  # tests/ helper

ROOT = Path(__file__).resolve().parents[1]
S3 = ROOT / "benchmark" / "imex_s3"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules.setdefault(name, mod)
    spec.loader.exec_module(mod)
    return mod


rerun_tie = _load("rerun_tie", S3 / "rerun_tie.py")
same_up_to_float_noise = _load("dbm453_identities", S3 / "exploratory" / "dbm453_identities.py").same_up_to_float_noise
OLD = json.loads((S3 / "out" / "RERUN_TIE.json").read_text(encoding="utf-8"))


def test_recorded_inputs_are_the_files():
    for rel, sha in OLD["record"]["inputs"].items():
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == sha, rel


def test_committed_json_matches_a_rerun(monkeypatch):
    older_form(monkeypatch)       # the 2026-12-10 failing-tree list, checked and removed (the record predates it)
    new = rerun_tie.build()
    for k in ("keys", "limit", "summary", "forms_in_inputs", "timing_fields_removed", "tie_mode", "tag"):
        same_up_to_float_noise(OLD[k], new[k], f"$.{k}")


def test_md_is_the_rendering():
    assert (S3 / "out" / "RERUN_TIE.md").read_text(encoding="utf-8") == rerun_tie.render(OLD)


def test_every_stage2_key_and_the_limit_keys_are_listed():
    inputs = json.loads((ROOT / "benchmark/imex_s2/out/INPUTS.json").read_text(encoding="utf-8"))
    assert [r["key"] for r in OLD["keys"]] == [k["key"] for k in inputs["keys"]] and len(OLD["keys"]) == 59
    assert [x["key"] for x in OLD["limit"]] == [x["key"] for x in inputs["limit"]] and len(OLD["limit"]) == 4


def test_certificate_hash_is_canonical_json_without_timing():
    c = {"b": [1, {"seconds": 3.0, "x": "γ"}], "a": None, "time": 1}
    assert rerun_tie.canonical(c) == '{"a":null,"b":[1,{"x":"γ"}]}'
    assert rerun_tie.cert_sha(c) == hashlib.sha256('{"a":null,"b":[1,{"x":"γ"}]}'.encode()).hexdigest()
    assert rerun_tie.cert_sha(None) is None


def test_fold_only_classes():
    multi, fold = rerun_tie.tie_classes({
        "x": [{"position": "A", "sign": "+"}, {"position": "B", "sign": "-"}],
        "y": [{"position": "C", "sign": "-"}, {"position": "D", "sign": "-"}],
        "z": [{"position": "E", "sign": "+"}]})
    assert multi == {"x": [["A", "+"], ["B", "-"]], "y": [["C", "-"], ["D", "-"]]} and fold == ["x"]


def test_tied_certificates_carry_the_tag_and_recheck():
    for rec in OLD["keys"]:
        for name, c in (rec.get("readings") or {}).items():
            if name in ("a", "b"):
                assert c["tagged"], (rec["key"], name)
            if name == "a":
                assert c["recheck"]["ok"] is True, rec["key"]
