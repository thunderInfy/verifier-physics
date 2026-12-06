"""benchmark/artifact_harvest/collector_chunks.json: the collector chunks of the T hit regions (prereg section 12,
2026-12-03), recomputed here from hits.json; and the pins of the chunker and the collector brief."""

from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path

from conftest import prereg_index

ROOT = Path(__file__).resolve().parent.parent
HARVEST = ROOT / "benchmark" / "artifact_harvest"
BRIEF = "benchmark/artifact_harvest/briefs/collector_T.md"

HITS = json.loads((HARVEST / "hits.json").read_text())
CHUNKS = json.loads((HARVEST / "collector_chunks.json").read_text())
# every dated entry in order: ARTIFACT_PREREG.md's dated lines, then benchmark/prereg/ (a later re-pin is found)
DATED = prereg_index().text()


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _t_repos():
    return [r for r in HITS["repos"] if r["types"]["T"]["regions"]]


def test_file_matches_a_fresh_build():
    import importlib.util
    spec = importlib.util.spec_from_file_location("collector_chunks", HARVEST / "collector_chunks.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.render(mod.build(HITS)) == (HARVEST / "collector_chunks.json").read_text()
    assert CHUNKS["hits_sha256"] == _sha(HARVEST / "hits.json")


def test_recomputed_independently():
    expected = []
    for r in _t_repos():
        n = len(r["types"]["T"]["regions"])
        k = math.ceil(n / 80)
        ids = [f"T{i:04d}" for i in range(1, n + 1)]
        sizes = [n // k + (1 if j < n % k else 0) for j in range(k)]
        pos = 0
        for j, s in enumerate(sizes, start=1):
            expected.append((r["full_name"], r["commit_sha"], j, k, ids[pos:pos + s]))
            pos += s
    got = [(c["repository"], c["commit"], c["chunk"], c["k"], c["region_ids"]) for c in CHUNKS["chunks"]]
    assert got == expected


def test_every_t_region_in_exactly_one_chunk():
    seen = {}
    for c in CHUNKS["chunks"]:
        assert 1 <= len(c["region_ids"]) <= 80
        for rid in c["region_ids"]:
            key = (c["repository"], rid)
            assert key not in seen
            seen[key] = c["chunk"]
    want = {(r["full_name"], f"T{i:04d}") for r in _t_repos() for i in range(1, len(r["types"]["T"]["regions"]) + 1)}
    assert set(seen) == want
    assert len(want) == 1568 == HITS["T_cost"]["T_regions"]


def test_sizes_balanced_and_regions_sorted():
    by_repo = {}
    for c in CHUNKS["chunks"]:
        by_repo.setdefault(c["repository"], []).append(len(c["region_ids"]))
    for sizes in by_repo.values():
        assert max(sizes) - min(sizes) <= 1 and sizes == sorted(sizes, reverse=True)
    for r in _t_repos():
        keys = [(x["path"], x["start_line"], x["end_line"]) for x in r["types"]["T"]["regions"]]
        assert keys == sorted(keys)


def test_totals():
    t = CHUNKS["totals"]
    assert t == {"repos_with_T_regions": len(_t_repos()), "chunks": len(CHUNKS["chunks"]), "regions": 1568}


def test_brief_sha_matches_its_pin_line():
    m = re.findall(r"^- \d{4}-\d{2}-\d{2} PIN `" + re.escape(BRIEF) + r"` sha256 `([0-9a-f]{64})`: ", DATED, re.M)
    assert m, "no PIN line for the collector brief"
    assert _sha(ROOT / BRIEF) == m[-1]


def test_chunker_sha_matches_the_scope_line():
    m = re.findall(r"collector_chunks\.py, sha256 ([0-9a-f]{64})", DATED)
    assert m, "no scope line naming the chunker's sha256"
    assert _sha(HARVEST / "collector_chunks.py") == m[-1]


def test_scope_line_counts():
    t = CHUNKS["totals"]
    assert (f"all {t['regions']} T regions in {t['repos_with_T_regions']} repositories are collected, in "
            f"{t['chunks']} collector sessions") in DATED
