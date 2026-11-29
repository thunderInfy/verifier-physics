"""The reading policy is pinned: benchmark/READING_POLICY.md's sha256 must be the last entry of the
hash list in benchmark/READING_POLICY_PREREG.md. An edit to the policy needs a new dated line there."""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POLICY = ROOT / "benchmark" / "READING_POLICY.md"
PREREG = ROOT / "benchmark" / "READING_POLICY_PREREG.md"
LINE = re.compile(r"^- (\d{4}-\d{2}-\d{2}) `([0-9a-f]{64})` (\S.*)$")
ROADMAP = ("\"Next class kinds, in this order, decided on 2026-11-28 before this policy was written: (1) the Godunov\n"
           "order barrier; (2) positivity-preserving frameworks of Zhang-Shu type; convergence theorems of\n"
           "Lax-Wendroff type are labelled 'not statable', not approximated.\"")


def _entries():
    block = PREREG.read_text().split("<!-- policy-hashes:begin -->", 1)[1].split("<!-- policy-hashes:end -->", 1)[0]
    lines = [ln for ln in block.splitlines() if ln.strip()]
    entries = [LINE.match(ln) for ln in lines]
    assert lines and all(entries), "every line of the hash list is '- YYYY-MM-DD `sha256` what changed'"
    return [(m.group(1), m.group(2)) for m in entries]


def test_policy_hash_is_the_last_recorded_entry():
    current = hashlib.sha256(POLICY.read_bytes()).hexdigest()
    entries = _entries()
    assert entries[-1][1] == current, (
        "benchmark/READING_POLICY.md changed: add a dated line with the new sha256 (and what changed) at the end "
        "of the hash list in benchmark/READING_POLICY_PREREG.md")


def test_hash_list_is_dated_in_order_and_without_repeats():
    entries = _entries()
    dates = [d for d, _ in entries]
    hashes = [h for _, h in entries]
    assert dates == sorted(dates)
    assert all(a != b for a, b in zip(hashes, hashes[1:]))


def test_prereg_keeps_the_roadmap_and_the_bar():
    text = PREREG.read_text()
    assert ROADMAP in text
    for phrase in ("at least 80%", "at least 0.7", "fewer than 30 items", "not measurable", "revised ONCE",
                   "DISAGREEMENT", "same model family", "v4 is the only clean test"):
        assert phrase in text, phrase


def test_prereg_lists_exactly_the_items_the_policy_cites():
    policy, prereg = POLICY.read_text(), PREREG.read_text()
    ids = set()
    for rel in ("outside/items.jsonl", "outside_v2/items.jsonl"):
        for line in (ROOT / "benchmark" / rel).read_text().splitlines():
            if line.strip():
                ids.add(json.loads(line)["id"])
    cited = {i for i in ids if f"`{i}`" in policy or f'"{i}"' in policy}
    section = prereg.split("The 18 items:", 1)[1].split("\n## ", 1)[0]
    listed, source = set(), None
    for token in re.findall(r"`([^`]+)`", section):
        if token.startswith(":"):
            listed.add(source + token)
        else:
            source = token.rsplit(":", 1)[0]
            listed.add(token)
    assert len(listed) == 18
    # the one revision (2026-11-29) prints six more items; the prereg lists them in a marked block
    block = prereg.split("<!-- new-examples:begin -->", 1)[1].split("<!-- new-examples:end -->", 1)[0]
    new = set(re.findall(r"`([^`]+)`", block))
    assert len(new) == 6 and new <= ids and not (new & listed)
    assert cited == listed | new
