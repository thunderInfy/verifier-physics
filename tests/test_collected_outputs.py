"""The clean-room collector outputs in benchmark/artifact_harvest/collected/: one record per chunk of
collector_chunks.json, each parsing, with a sibling .clean.json manifest whose output hash matches, and regions
covering the chunk's region ids exactly once. Records stored with JSON \\u escapes (escape_blocked.py) must parse to
values whose escaped fields the escape map lists. No network, no reads outside the repository."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

HARVEST = Path(__file__).resolve().parent.parent / "benchmark" / "artifact_harvest"
COLLECTED = HARVEST / "collected"

# Chunks whose record is not landed yet (none). mdolab__adflow__c1of1, the last one: escape_blocked.py refused the record (a blocked
# substring in collector prose fields). After the 2026-12-03 AMEND (prose tied to a verbatim field of its own scope)
# it still refuses on one field, $.regions[29].note: a passover region with no artifacts, so nothing to tie to.
# After the second AMEND that note cites a source line and the record escapes, but --verify refuses its four
# escaped verbatim fields, $.regions[21].artifacts[0..3].name_in_code: each joins two source names with " / ", a
# string that does not occur verbatim in the source. After the third AMEND (name_in_code is prose) all ten of its
# escaped fields are prose citing a source line, --verify passes, and the record landed.
PENDING: set[str] = set()


def chunk_names() -> dict[str, dict]:
    chunks = json.loads((HARVEST / "collector_chunks.json").read_text())["chunks"]
    return {f"{c['repository'].replace('/', '__')}__c{c['chunk']}of{c['k']}": c for c in chunks}


def record_names() -> set[str]:
    return {p.name[:-len(".json")] for p in COLLECTED.glob("*.json")
            if not p.name.endswith((".clean.json", ".escapes.json"))}


def test_file_set_is_the_chunk_list():
    names = chunk_names()
    assert len(names) == 31
    assert PENDING <= set(names)
    assert record_names() == set(names) - PENDING


def test_no_stray_files():
    allowed = set()
    for n in record_names():
        allowed |= {f"{n}.json", f"{n}.json.clean.json", f"{n}.json.escapes.json"}
    assert {p.name for p in COLLECTED.iterdir()} <= allowed


@pytest.mark.parametrize("name", sorted(record_names()))
def test_record(name):
    chunk = chunk_names()[name]
    raw = (COLLECTED / f"{name}.json").read_bytes()
    rec = json.loads(raw)
    assert rec["repository"] == chunk["repository"]
    assert rec["commit"] == chunk["commit"]
    ids = [r["id"] for r in rec["regions"]]
    assert len(ids) == len(set(ids))
    assert sorted(ids) == sorted(chunk["region_ids"])
    counts = rec["counts"]
    assert counts["regions"] == len(ids)
    assert counts["artifacts"] == sum(len(r.get("artifacts") or []) for r in rec["regions"])
    assert counts["with_artifacts"] == sum(1 for r in rec["regions"] if r.get("artifacts"))

    manifest = json.loads((COLLECTED / f"{name}.json.clean.json").read_text())
    assert manifest["save_as"] == f"benchmark/artifact_harvest/collected/{name}.json"
    assert manifest["session_ok"] is True
    escapes = COLLECTED / f"{name}.json.escapes.json"
    if escapes.exists():
        # stored with \u escapes: the manifest's output hash is of the collector's original bytes
        emap = json.loads(escapes.read_text())
        assert emap["stored_sha256"] == hashlib.sha256(raw).hexdigest()
        assert emap["original_sha256"] == manifest["output_sha256"]
    else:
        assert manifest["output_sha256"] == hashlib.sha256(raw).hexdigest()


@pytest.mark.parametrize("name", sorted(n for n in record_names() if (COLLECTED / f"{n}.json.escapes.json").exists()))
def test_escaped_record_loads_to_the_mapped_values(name):
    check_escaped_record(COLLECTED / f"{name}.json")


def check_escaped_record(stored: Path) -> None:
    """A record stored with \\u escapes parses to values whose escaped fields its escape map lists (also used by
    tests/test_extracted_outputs.py)."""
    import sys
    sys.path.insert(0, str(HARVEST))
    try:
        import escape_blocked as eb
    finally:
        sys.path.remove(str(HARVEST))
    text = stored.read_text()
    rec = json.loads(text)
    emap = json.loads(stored.with_name(stored.name + ".escapes.json").read_text())
    assert emap["file"] == stored.name
    assert emap["stored_sha256"] == hashlib.sha256(stored.read_bytes()).hexdigest()
    assert emap["escaped_fields"] == len(emap["occurrences"])
    escaped = {eb.path_str(p) for p, s, e, v in eb.scan(text)[0] if "\\u" in text[s:e]}
    listed = {o["json_path"] for o in emap["occurrences"]}
    prose = emap.get("prose_occurrences", [])
    assert emap.get("escaped_prose_fields", 0) == len(prose)
    assert listed | {o["json_path"] for o in prose} <= escaped
    for o in emap["occurrences"]:
        path = eb._parse_path(o["json_path"])
        kind = eb.allowed(path)
        assert kind is not None
        assert eb.location(rec, path, kind) == {k: v for k, v in o.items() if k != "json_path"}
        assert isinstance(eb.get(rec, path), str)
    files = eb.named_files(rec)
    for o in prose:  # 2026-12-03 AMEND: prose rides on listed verbatim fields of its own scope, or (second AMEND)
        path = eb._parse_path(o["json_path"])  # cites a source line of a file the record names
        v = eb.get(rec, path)
        assert eb.prose_field(path) and isinstance(v, str)
        sc = eb.scope(path)
        riders, cited = o.get("rides_on", []), o.get("cited_source", [])
        assert riders or cited
        assert all(r in listed and eb._parse_path(r)[:len(sc)] == sc for r in riders)
        for c in cited:
            assert c["file"] in files and 0 <= c["start"] < c["end"] <= len(v)
            assert all(ch in eb.IDENT_CHARS for ch in v[c["start"]:c["end"]])
