"""Round 5 STAGE B QUEUE entry (benchmark/prereg/): the sha256 and the counts it states are those of the committed
benchmark/adapters_r5/QUEUE.json. A later change to QUEUE.json (e.g. `queue_r5.py post --rewrite` recording a rewrite
input folder) needs a new dated entry naming the new sha256; the latest entry that names one is the one checked."""
import collections
import hashlib
import json
import re
from pathlib import Path

from conftest import prereg_index

ROOT = Path(__file__).resolve().parents[1]
QUEUE = ROOT / "benchmark/adapters_r5/QUEUE.json"
PREFIX = "- 2026-12-07 STAGE B QUEUE"
NAMED = re.compile(r"benchmark/adapters_r5/QUEUE\.json sha256 ([0-9a-f]{64})")


def _entries():
    return [t for _, t in prereg_index().entries()]


def _stage_b():
    hits = [t for t in _entries() if t.startswith(PREFIX)]
    assert len(hits) == 1
    return hits[0]


def test_latest_entry_naming_queue_matches_file():
    named = [m.group(1) for t in _entries() for m in [NAMED.search(t)] if m]
    assert named, "no entry names QUEUE.json"
    assert hashlib.sha256(QUEUE.read_bytes()).hexdigest() == named[-1]


def test_stage_b_entry_after_stage_a_closed():
    texts = _entries()
    a = [i for i, t in enumerate(texts) if t.startswith("- 2026-12-06 STAGE A CLOSED")]
    b = [i for i, t in enumerate(texts) if t.startswith(PREFIX)]
    assert len(a) == 1 and len(b) == 1 and a[0] < b[0]


def test_stage_b_entry_counts_are_the_files():
    t = _stage_b()
    q = json.loads(QUEUE.read_text(encoding="utf-8"))
    c = q["counts"]
    assert f"lists {c['entries']} adapter keys for {c['claims_need_adapter']} claims" in t
    assert f"{c['claims_no_adapter']} claims need no adapter" in t
    by = collections.Counter(x["reason"].removeprefix("OUT OF DOMAIN: ") for x in q["no_adapter"])
    for reason, n in by.items():
        assert f"{reason} {n}" in t, (reason, n)
    for r in q["refused_slots"]:
        assert f"{r['repo']} {r['slot']}" in t and r["sha256"] in t
    assert all(e["inputs_manifest_sha256"] or e.get("inputs_failed") for e in q["entries"])
    assert "<" not in t
