"""Schema checks for the held-out outside benchmark v4 (data only; no checker is run)."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V4 = ROOT / "benchmark" / "outside_v4"
OLD_SOURCES = [ROOT / "benchmark" / d / "SOURCES.md" for d in ("outside", "outside_v2", "outside_v3")]

FIELDS = {
    "id", "source_id", "location", "sentence", "scheme", "hypotheses", "quantifier", "quantifier_kind",
    "quantified_over", "expected_alone", "expected_with_hypotheses", "justification", "counterexample_degenerate",
    "property",
}
TRUTH = {"TRUE", "FALSE", "UNSURE"}
QKIND = {"universal", "existential", "none"}
PROPERTY = {"conservation", "consistency", "order", "monotone", "tvd", "positivity", "entropy", "convergence",
            "stability", "shock_speed", "other"}


def _rows(name):
    path = V4 / name
    rows = []
    for n, line in enumerate(path.read_text().splitlines(), 1):
        if line.strip():
            rows.append((n, json.loads(line)))
    return rows


def _v4_sources():
    """(source_id, url) pairs from the sampled and known-false tables of v4 SOURCES.md."""
    out = []
    for line in (V4 / "SOURCES.md").read_text().splitlines():
        cells = [c.strip() for c in line.split("|")]
        if len(cells) > 3 and cells[1].startswith("`"):
            sid = cells[1].strip("`")
            urls = re.findall(r"https?://\S+", line)
            out.append((sid, urls))
    return out


def _check_item(n, it, name):
    where = f"{name}:{n}"
    assert FIELDS <= set(it), (where, FIELDS - set(it))
    for key in ("id", "source_id", "location", "sentence", "scheme", "quantifier", "justification"):
        assert isinstance(it[key], str) and it[key].strip(), (where, key)
    assert it["id"].startswith(it["source_id"] + ":"), where
    assert it["quantifier_kind"] in QKIND, (where, it["quantifier_kind"])
    assert isinstance(it["quantified_over"], list) and all(isinstance(q, str) for q in it["quantified_over"]), where
    assert it["expected_alone"] in TRUTH, where
    assert it["expected_with_hypotheses"] in TRUTH, where
    assert it["property"] in PROPERTY, (where, it["property"])
    assert it["counterexample_degenerate"] in (True, False, None), where
    has_false = "FALSE" in (it["expected_alone"], it["expected_with_hypotheses"])
    assert (it["counterexample_degenerate"] is None) == (not has_false), (where, "degenerate flag vs FALSE")
    assert isinstance(it["hypotheses"], list), where
    for h in it["hypotheses"]:
        assert set(h) == {"text", "location", "standing"}, (where, h)
        assert isinstance(h["text"], str) and h["text"].strip(), where
        assert h["location"] is None or (isinstance(h["location"], str) and h["location"].strip()), where
        assert isinstance(h["standing"], bool), where


def test_items_and_known_false_schema():
    ids = set()
    for name in ("items.jsonl", "known_false.jsonl"):
        rows = _rows(name)
        assert rows, name
        for n, it in rows:
            _check_item(n, it, name)
            assert it["id"] not in ids, it["id"]
            ids.add(it["id"])
    per_source = {}
    for _, it in _rows("items.jsonl"):
        per_source[it["source_id"]] = per_source.get(it["source_id"], 0) + 1
    assert max(per_source.values()) <= 15, per_source


def test_known_false_cite_original_and_refutation():
    for n, it in _rows("known_false.jsonl"):
        for key in ("original", "refutation"):
            ref = it.get(key)
            assert isinstance(ref, dict), (n, key)
            assert ref.get("citation") and ref.get("url") and ref.get("quote") and ref.get("location"), (n, key)


def test_sources_are_declared_and_new():
    declared = dict(_v4_sources())
    assert len(declared) >= 8
    old_text = "\n".join(p.read_text() for p in OLD_SOURCES)
    for sid, urls in declared.items():
        assert f"`{sid}`" not in old_text, sid
        for url in urls:
            assert url.rstrip(").,") not in old_text, (sid, url)
    for name in ("items.jsonl", "known_false.jsonl"):
        for _, it in _rows(name):
            assert it["source_id"] in declared, it["id"]
    for _, it in _rows("known_false.jsonl"):
        for key in ("original", "refutation"):
            assert it[key]["url"] not in old_text, (it["id"], key)


def test_skipped_log_and_freeze_files():
    for _, s in _rows("skipped.jsonl"):
        assert {"source_id", "location", "sentence", "reason"} <= set(s)
    for name in ("FROZEN.md", "ERRATA.md", "README.md"):
        assert (V4 / name).exists(), name
