"""The readers' input for the reading-policy measurement: all 271 development items, five fields each, nothing
of the expected values, justifications, properties or verdicts, and none of the known-false entries."""

import importlib.util
import json
from pathlib import Path

BENCH = Path(__file__).resolve().parent.parent / "benchmark"
D = BENCH / "policy_dev"
ALLOWED = {"id", "sentence", "scheme", "hypotheses", "location"}
# Field names of the source items (and of results files) that a reader must not see, at any depth.
FORBIDDEN_KEYS = ("expected_alone", "expected_with_hypotheses", "justification", "property", "verdict",
                  "source_id", "text_note", "refutation", "original_source")


def load_strip():
    spec = importlib.util.spec_from_file_location("strip_all", D / "strip_all.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def rows(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def keys_at_any_depth(v):
    if isinstance(v, dict):
        for k, x in v.items():
            yield k
            yield from keys_at_any_depth(x)
    elif isinstance(v, list):
        for x in v:
            yield from keys_at_any_depth(x)


def test_271_ids_each_once_equal_to_the_union_of_the_three_sources_in_the_documented_order():
    v1 = rows(BENCH / "outside" / "items.jsonl")
    held = [r["item_id"] for r in rows(BENCH / "outside" / "heldout_stripped.jsonl")]
    v2 = [r["id"] for r in rows(BENCH / "outside_v2" / "items.jsonl")]
    dev = [r["id"] for r in v1 if r["id"] not in set(held)]
    assert (len(dev), len(held), len(v2)) == (99, 77, 95)
    assert set(held) <= {r["id"] for r in v1}
    ids = [r["id"] for r in rows(D / "stripped_all.jsonl")]
    assert len(ids) == 271 and len(set(ids)) == 271
    assert ids == dev + held + v2
    assert [r["id"] for r in rows(D / "v1_dev_stripped.jsonl")] == dev


def test_files_are_the_current_output_of_the_script():
    mod = load_strip()
    assert (D / "stripped_all.jsonl").read_text() == mod.dump(mod.all_rows())
    assert (D / "v1_dev_stripped.jsonl").read_text() == mod.dump(mod.v1_dev_rows())


def test_only_the_five_fields_with_the_values_of_the_sources():
    src = {r["id"]: r for rel in ("outside/items.jsonl", "outside_v2/items.jsonl") for r in rows(BENCH / rel)}
    for name in ("stripped_all.jsonl", "v1_dev_stripped.jsonl"):
        for r in rows(D / name):
            assert set(r) == ALLOWED, r["id"]
            assert r == {k: src[r["id"]][k] for k in r}, r["id"]


def test_no_forbidden_field_name_is_a_key_at_any_depth_or_in_the_bytes():
    for name in ("stripped_all.jsonl", "v1_dev_stripped.jsonl"):
        data = (D / name).read_bytes()
        for r in rows(D / name):
            assert not set(keys_at_any_depth(r)) & set(FORBIDDEN_KEYS), r["id"]
            assert not [k for k in keys_at_any_depth(r) if k.startswith("expected")], r["id"]
        for k in FORBIDDEN_KEYS + ("expected_",):
            assert f'"{k}'.encode() not in data, k


def test_no_justification_note_or_refutation_text_of_a_source_item_is_in_the_bytes():
    # Byte-level: the JSON encoding of every long free-text value of a dropped field is absent. (The short
    # values, such as an expected value "true" or a property name, are ordinary words that sentences use.)
    sources = [r for rel in ("outside/items.jsonl", "outside/known_false.jsonl", "outside_v2/items.jsonl")
               for r in rows(BENCH / rel)]
    checked = 0
    for name in ("stripped_all.jsonl", "v1_dev_stripped.jsonl"):
        data = (D / name).read_bytes()
        for r in sources:
            for k in ("justification", "text_note"):
                v = r.get(k)
                if isinstance(v, str) and len(v) >= 40:
                    assert json.dumps(v, ensure_ascii=False)[1:-1].encode() not in data, (r["id"], k)
                    checked += 1
    assert checked >= 2 * 271  # at least every justification of the 271 items, against both files


def test_the_four_known_false_entries_are_absent():
    kf = rows(BENCH / "outside" / "known_false.jsonl")
    assert len(kf) == 4
    data = (D / "stripped_all.jsonl").read_text()
    all_rows = rows(D / "stripped_all.jsonl")
    ids = {r["id"] for r in all_rows}
    sentences = {r["sentence"] for r in all_rows}
    for r in kf:
        assert r["id"] not in ids
        assert f'"{r["id"]}"' not in data
        assert r["sentence"] not in sentences


def test_the_validator_reads_the_ids_from_the_combined_file():
    # reading_schema.py --items takes the `id` of every row; a file with these ids in this order is accepted.
    spec = importlib.util.spec_from_file_location("reading_schema", BENCH / "reading_schema.py")
    schema = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(schema)
    ids = [r["id"] for r in rows(D / "stripped_all.jsonl")]
    obj = {"policy_sha256": "0" * 64, "reader": "synthetic",
           "items": [{"id": i, "reason": "illegible", "note": "synthetic placeholder, not a reading"} for i in ids]}
    assert schema.validate_file(obj, ids) == []
    assert schema.validate_file(obj, ids[1:] + ids[:1]) != []
