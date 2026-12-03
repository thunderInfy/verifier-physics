"""Split the T hit regions of hits.json into collector chunks (benchmark/ARTIFACT_PREREG.md, section 12, 2026-12-03).

Reads coordinates from benchmark/artifact_harvest/hits.json only; never opens a source file.

Rule, fixed from the hits.json counts before any region was opened:
- every repository with at least one T region is collected; no cap, no sampling;
- region id: "T" + the 1-based position of the region in that repository's T region list in hits.json, zero-padded
  to 4 digits ("T0001"). That list is sorted by (path, start_line, end_line), which the script asserts, so id order
  is coordinate order. Ids are unique within a repository;
- a repository with n T regions gets k = ceil(n / 80) chunks; its regions, in id order, are split consecutively into
  k chunks whose sizes differ by at most 1, the first n mod k chunks taking one region more.

Usage: uv run python benchmark/artifact_harvest/collector_chunks.py [--write]
Without --write it prints the totals and checks that collector_chunks.json matches.
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HITS = HERE / "hits.json"
OUT = HERE / "collector_chunks.json"
MAX_PER_CHUNK = 80
EXPECTED_T_REGIONS = 1568


def region_id(i: int) -> str:
    """Region id of the i-th (0-based) T region of a repository in hits.json."""
    return f"T{i + 1:04d}"


def split_sizes(n: int, k: int) -> list[int]:
    base, extra = divmod(n, k)
    return [base + 1 if j < extra else base for j in range(k)]


def build(hits: dict) -> dict:
    chunks = []
    total_regions = 0
    repos_with_t = 0
    for repo in hits["repos"]:
        regions = repo["types"]["T"]["regions"]
        n = len(regions)
        if n == 0:
            continue
        assert repo["status"] == "ok", repo["full_name"]
        keys = [(r["path"], r["start_line"], r["end_line"]) for r in regions]
        assert keys == sorted(keys), f"{repo['full_name']}: T regions not sorted by coordinates"
        repos_with_t += 1
        total_regions += n
        ids = [region_id(i) for i in range(n)]
        k = math.ceil(n / MAX_PER_CHUNK)
        start = 0
        for j, size in enumerate(split_sizes(n, k), start=1):
            chunks.append({
                "repository": repo["full_name"],
                "commit": repo["commit_sha"],
                "chunk": j,
                "k": k,
                "region_ids": ids[start:start + size],
            })
            start += size
        assert start == n
    assert total_regions == EXPECTED_T_REGIONS, total_regions
    assert total_regions == hits["T_cost"]["T_regions"]
    return {
        "what": ("collector chunks of the T hit regions of hits.json (benchmark/ARTIFACT_PREREG.md, section 12, "
                 "2026-12-03): all T regions, no cap, no sampling; per repository k = ceil(n/80) chunks, split "
                 "consecutively in region-id order, sizes differing by at most 1 (first chunks larger). Region id = "
                 "'T' + 1-based position in the repository's T region list of hits.json, 4 digits."),
        "script": "benchmark/artifact_harvest/collector_chunks.py",
        "hits_sha256": hashlib.sha256(HITS.read_bytes()).hexdigest(),
        "max_regions_per_chunk": MAX_PER_CHUNK,
        "totals": {"repos_with_T_regions": repos_with_t, "chunks": len(chunks), "regions": total_regions},
        "chunks": chunks,
    }


def render(obj: dict) -> str:
    return json.dumps(obj, indent=1) + "\n"


def main(argv: list[str]) -> int:
    hits = json.loads(HITS.read_text())
    out = build(hits)
    text = render(out)
    if "--write" in argv:
        OUT.write_text(text)
    elif not OUT.exists() or OUT.read_text() != text:
        print("collector_chunks.json is missing or differs from a fresh build", file=sys.stderr)
        return 1
    t = out["totals"]
    print(f"{t['regions']} T regions in {t['repos_with_T_regions']} repositories, {t['chunks']} chunks")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
