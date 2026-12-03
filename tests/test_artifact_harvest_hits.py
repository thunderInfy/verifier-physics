"""benchmark/artifact_harvest/hits.json (harvest step H0): structure, the region rule of grep_rule.json, coverage of
source_list.json and the grep rule's pin. Reads the committed files only (no network, no clones)."""

from __future__ import annotations

import hashlib
import json
import re
import statistics
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
H = ROOT / "benchmark" / "artifact_harvest"
DOC = ROOT / "benchmark" / "ARTIFACT_PREREG.md"
HITS = json.loads((H / "hits.json").read_text())
SOURCES = json.loads((H / "source_list.json").read_text())
RULE_SHA = hashlib.sha256((H / "grep_rule.json").read_bytes()).hexdigest()
TYPES = ("T", "L", "S")
GAP = 30
OK = [r for r in HITS["repos"] if r["status"] == "ok"]


def _pin(rel: str) -> str:
    from test_artifact_prereg import pins
    return pins(DOC.read_text())[1][rel]


def test_grep_rule_sha_is_the_pin():
    pin = _pin("benchmark/artifact_harvest/grep_rule.json")
    assert HITS["grep_rule_sha256"] == pin == RULE_SHA


def test_source_list_sha_recorded():
    assert HITS["source_list_sha256"] == hashlib.sha256((H / "source_list.json").read_bytes()).hexdigest()


def test_every_repository_present_with_its_commit():
    want = [(p["pool"], r["full_name"], r["commit_sha"]) for p in SOURCES["pools"] for r in p["repos"]]
    got = [(r["pool"], r["full_name"], r["commit_sha"]) for r in HITS["repos"]]
    assert got == want and len(got) == 30


def test_failures_listed():
    failed = [r for r in HITS["repos"] if r["status"] != "ok"]
    assert all(r["status"] == "failed" and r["error"] for r in failed)
    assert [f["full_name"] for f in HITS["failures"]] == [r["full_name"] for r in failed]


@pytest.mark.parametrize("r", OK, ids=lambda r: r["full_name"])
def test_repository_record(r):
    assert r["files_searched"] + len(r["files_skipped"]) == r["files_listed"]
    assert all(s["path"] and s["reason"] for s in r["files_skipped"])
    for t in TYPES:
        d = r["types"][t]
        regs = d["regions"]
        assert d["n_regions"] == len(regs)
        assert d["files"] == len({x["path"] for x in regs})
        assert d["hit_lines"] == sum(x["hit_line_count"] for x in regs)
        by_file: dict[str, list] = {}
        for x in regs:
            n = r["file_lines"][x["path"]]
            hits = x["hit_lines"]
            assert x["hit_line_count"] == len(hits) >= 1
            assert 1 <= x["start_line"] <= x["end_line"] <= n
            assert hits == sorted(set(hits))
            assert all(b - a <= GAP for a, b in zip(hits, hits[1:])), "hits of one region are merged within 30"
            assert x["start_line"] == max(1, hits[0] - GAP) and x["end_line"] == min(n, hits[-1] + GAP)
            by_file.setdefault(x["path"], []).append(x)
        for regs_f in by_file.values():
            for a, b in zip(regs_f, regs_f[1:]):
                # distinct regions of one file and type: their hit lines are more than 30 apart, so the hit spans
                # (first hit .. last hit) never overlap; the padded regions may (the rule's "duplicate" reason).
                assert b["hit_lines"][0] - a["hit_lines"][-1] > GAP
                assert b["start_line"] > a["start_line"] and b["end_line"] > a["end_line"]


def test_no_source_text():
    """Only paths, line numbers, counts and skip reasons: every string field is a known key's value."""
    for r in OK:
        for s in r["files_skipped"]:
            assert re.fullmatch(r"symlink|larger than 2000000 bytes \(\d+\)|not decodable as UTF-8 or Latin-1",
                                s["reason"])
        for t in TYPES:
            for x in r["types"][t]["regions"]:
                assert set(x) == {"path", "start_line", "end_line", "hit_line_count", "hit_lines"}


def test_totals_match_repositories():
    for pool in [*dict.fromkeys(r["pool"] for r in HITS["repos"]), "all"]:
        rs = [r for r in OK if pool == "all" or r["pool"] == pool]
        for t in TYPES:
            tot = HITS["totals"][pool][t]
            assert tot["regions"] == sum(r["types"][t]["n_regions"] for r in rs)
            assert tot["hit_lines"] == sum(r["types"][t]["hit_lines"] for r in rs)
            assert tot["files"] == sum(r["types"][t]["files"] for r in rs)
            assert tot["repos_with_region"] == sum(1 for r in rs if r["types"][t]["n_regions"])


def test_t_cost():
    lens = [x["end_line"] - x["start_line"] + 1 for r in OK for x in r["types"]["T"]["regions"]]
    c = HITS["T_cost"]
    assert c["T_regions"] == len(lens) == HITS["totals"]["all"]["T"]["regions"]
    assert c["T_region_lines_sum"] == sum(lens) >= c["T_region_lines_union"]
    if lens:
        assert c["T_region_length_median"] == statistics.median(lens)
        assert c["T_region_length_max"] == max(lens)
