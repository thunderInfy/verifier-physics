"""The round-1 extraction outputs in benchmark/artifact_harvest/extracted/<chunk>/: for every chunk of
collector_chunks.json, e1.json, e2.json and adjudicated.json (and readj.json exactly for the chunks in readj_chunks.json),
each parsing, each with a sibling .clean.json manifest, each covering the region ids of the landed collector record of
its chunk exactly once, and each with a counts block that matches its contents. Records stored with JSON \\u escapes
(escape_blocked.py) parse to values whose escaped fields the escape map lists. No network, no reads outside the
repository; nothing here computes agreement or verdicts."""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path

import pytest

from test_collected_outputs import COLLECTED, HARVEST, check_escaped_record, chunk_names

EXTRACTED = HARVEST / "extracted"
BASE = ("e1", "e2", "adjudicated")


def readj_chunks() -> set[str]:
    return set(json.loads((HARVEST / "readj_chunks.json").read_text())["chunks"])


def roles(chunk: str) -> tuple[str, ...]:
    return BASE + (("readj",) if chunk in readj_chunks() else ())


def records() -> list[tuple[str, str]]:
    return [(c, r) for c in sorted(chunk_names()) for r in roles(c)]


def test_readj_chunks_are_chunks():
    assert readj_chunks() <= set(chunk_names())
    assert len(readj_chunks()) == json.loads((HARVEST / "readj_chunks.json").read_text())["n"]


def test_directories_are_the_chunk_list():
    names = chunk_names()
    assert len(names) == 31
    assert {p.name for p in EXTRACTED.iterdir()} == set(names)
    assert len(records()) == 3 * 31 + len(readj_chunks())


@pytest.mark.parametrize("chunk", sorted(chunk_names()))
def test_file_set(chunk):
    want = set()
    for r in roles(chunk):
        want |= {f"{r}.json", f"{r}.json.clean.json"}
        if (EXTRACTED / chunk / f"{r}.json.escapes.json").exists():
            want.add(f"{r}.json.escapes.json")
    assert {p.name for p in (EXTRACTED / chunk).iterdir()} == want


def derived_counts(rec: dict) -> dict:
    regs = rec["regions"]
    arts = [a for g in regs for a in (g.get("artifacts") or [])]
    ents = [e for a in arts for e in (a.get("entries") or [])]
    return {
        "regions": len(regs),
        "with_artifacts": sum(1 for g in regs if g.get("artifacts")),
        "artifacts": len(arts),
        "artifacts_type_T": sum(1 for a in arts if a.get("type_T") is True),
        "step_code": sum(1 for a in arts if a.get("step_code") is True),
        "inactive": sum(1 for a in arts if a.get("inactive") is True),
        "entries": len(ents),
        "computed_entries": sum(1 for e in ents if e.get("computed") is True),
        "passover_by_reason": dict(Counter(g.get("reason") for g in regs if g.get("outcome") == "passover")),
    }


@pytest.mark.parametrize("chunk,role", records())
def test_record(chunk, role):
    meta = chunk_names()[chunk]
    stored = EXTRACTED / chunk / f"{role}.json"
    raw = stored.read_bytes()
    rec = json.loads(raw)
    assert rec["repository"] == meta["repository"]
    assert rec["commit"] == meta["commit"]

    collected = json.loads((COLLECTED / f"{chunk}.json").read_text())
    ids = [g["id"] for g in rec["regions"]]
    assert len(ids) == len(set(ids))
    assert sorted(ids) == sorted(g["id"] for g in collected["regions"]) == sorted(meta["region_ids"])

    counts = rec["counts"]
    for k, v in derived_counts(rec).items():
        assert counts[k] == v, k

    manifest = json.loads((EXTRACTED / chunk / f"{role}.json.clean.json").read_text())
    assert manifest["save_as"] == f"benchmark/artifact_harvest/extracted/{chunk}/{role}.json"
    assert manifest["session_ok"] is True
    escapes = stored.with_name(stored.name + ".escapes.json")
    if escapes.exists():
        emap = json.loads(escapes.read_text())
        assert emap["stored_sha256"] == hashlib.sha256(raw).hexdigest()
        assert emap["original_sha256"] == manifest["output_sha256"]
        step = manifest["escape_step"]
        assert step["escape_map"] == escapes.name
        assert step["original_sha256"] == emap["original_sha256"]
        assert step["stored_sha256"] == emap["stored_sha256"]
        assert step["tool_sha256"] == hashlib.sha256((HARVEST / "escape_blocked.py").read_bytes()).hexdigest()
    else:
        assert manifest["output_sha256"] == hashlib.sha256(raw).hexdigest()
        assert "escape_step" not in manifest


ESCAPED = sorted(p for p in EXTRACTED.glob("*/*.json") if (p.parent / f"{p.name}.escapes.json").exists())


def test_escaped_records_are_adflow_only():
    assert {(p.parent.name, p.name) for p in ESCAPED} == {
        ("mdolab__adflow__c1of1", f"{r}.json") for r in BASE}


@pytest.mark.parametrize("stored", ESCAPED, ids=lambda p: f"{p.parent.name}/{p.name}")
def test_escaped_record_loads_to_the_mapped_values(stored):
    check_escaped_record(stored)
