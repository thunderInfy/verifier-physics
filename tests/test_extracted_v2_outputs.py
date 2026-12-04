"""The round-2 (schema v2) extraction outputs in benchmark/artifact_harvest/extracted_v2/<chunk>/: for each of the 13
chunks of readj_chunks_v2.json's population, e1.json, e2.json and adjudicated.json (and readj.json exactly for the
chunks it draws), each parsing, each with a sibling .clean.json manifest whose output_sha256 is the record's, each
covering the region ids of the landed collector record of its chunk exactly once, and each with a counts block that
matches its contents. staging_v2.json records which of e1/e2 was staged to the adjudicator as P and as Q, with the
sha256 of the staged files; the P and Q hashes must be those of the landed e1/e2 files. No network, no reads outside
the repository; nothing here computes agreement or verdicts."""

from __future__ import annotations

import hashlib
import json

import pytest

from test_collected_outputs import COLLECTED, HARVEST, chunk_names
from test_extracted_outputs import derived_counts

EXTRACTED_V2 = HARVEST / "extracted_v2"
STAGING = EXTRACTED_V2 / "staging_v2.json"
BASE = ("e1", "e2", "adjudicated")
DRAW = json.loads((HARVEST / "readj_chunks_v2.json").read_text())
CHUNKS = sorted(DRAW["population_chunks"])
READJ = set(DRAW["chunks"])


def roles(chunk: str) -> tuple[str, ...]:
    return BASE + (("readj",) if chunk in READJ else ())


def records() -> list[tuple[str, str]]:
    return [(c, r) for c in CHUNKS for r in roles(c)]


def sha(path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_directories_are_the_round2_population():
    assert len(CHUNKS) == DRAW["population"] == 13
    assert set(CHUNKS) <= set(chunk_names())
    assert READJ <= set(CHUNKS) and len(READJ) == DRAW["n"] == 4
    assert {p.name for p in EXTRACTED_V2.iterdir() if p.is_dir()} == set(CHUNKS)
    assert {p.name for p in EXTRACTED_V2.iterdir() if not p.is_dir()} == {STAGING.name}
    assert len(records()) == 3 * 13 + 4 == 43


@pytest.mark.parametrize("chunk", CHUNKS)
def test_file_set(chunk):
    want = {f"{r}.json{s}" for r in roles(chunk) for s in ("", ".clean.json")}
    assert {p.name for p in (EXTRACTED_V2 / chunk).iterdir()} == want


@pytest.mark.parametrize("chunk,role", records())
def test_record(chunk, role):
    meta = chunk_names()[chunk]
    stored = EXTRACTED_V2 / chunk / f"{role}.json"
    rec = json.loads(stored.read_bytes())
    assert rec["repository"] == meta["repository"]
    assert rec["commit"] == meta["commit"]

    collected = json.loads((COLLECTED / f"{chunk}.json").read_text())
    ids = [g["id"] for g in rec["regions"]]
    assert len(ids) == len(set(ids))
    assert sorted(ids) == sorted(g["id"] for g in collected["regions"]) == sorted(meta["region_ids"])

    counts = rec["counts"]
    for k, v in derived_counts(rec).items():
        assert counts[k] == v, k
    if role == "adjudicated":
        arts = [a for g in rec["regions"] for a in (g.get("artifacts") or [])]
        assert counts["found_by_adjudicator"] == sum(1 for a in arts if a.get("found_by_adjudicator") is True)
        assert counts["ambiguous"] == sum(1 for a in arts if a.get("ambiguous") is True)
        assert counts["doc_code_mismatch"] == sum(1 for a in arts if a.get("doc_code_mismatch"))

    manifest = json.loads((EXTRACTED_V2 / chunk / f"{role}.json.clean.json").read_text())
    assert manifest["save_as"] == f"benchmark/artifact_harvest/extracted_v2/{chunk}/{role}.json"
    assert manifest["session_ok"] is True
    assert manifest["output_sha256"] == sha(stored)
    assert "escape_step" not in manifest


def test_staging_covers_the_population():
    assert set(json.loads(STAGING.read_text())["chunks"]) == set(CHUNKS)


@pytest.mark.parametrize("chunk", CHUNKS)
def test_staged_p_q_are_the_landed_extractions(chunk):
    st = json.loads(STAGING.read_text())["chunks"][chunk]
    assert sorted(st["labels"].values()) == ["P", "Q"]
    assert set(st["labels"]) == {"e1", "e2"}
    assert set(st["staged_sha256"]) == {"record_P.json", "record_Q.json", "record_L.json"}
    for role, label in st["labels"].items():
        assert st["staged_sha256"][f"record_{label}.json"] == sha(EXTRACTED_V2 / chunk / f"{role}.json")
