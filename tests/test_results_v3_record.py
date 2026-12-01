"""The record of the re-read of set 3 (`benchmark/later_readings/RESULTS_v3.md`), section 11 of
`benchmark/READING_POLICY_PREREG.md`, the dated line on the record.

The page was rendered at commit 3c45a5d (layer B sha256 dee73bdd...), with the rows of that commit, not with the
rows on main since 2026-12-01. CI checks out shallow, so no test renders it again at that commit: this file checks
that the page is the recorded one and that its counts are those of the two layer-B copies made at that commit."""
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LATER = ROOT / "benchmark" / "later_readings"
PAGE = LATER / "RESULTS_v3.md"
PAGE_SHA256 = "573793bcec13ca4272f5219e2f0de0ffeca9e4fc81d8fc6af17a9bb6e1dac956"
PREREG = ROOT / "benchmark" / "READING_POLICY_PREREG.md"


def _copy_counts(reader: str) -> dict:
    data = json.loads((LATER / f"layer_b_v3_{reader}.json").read_text())
    why, claims, cls, kinds = Counter(), 0, 0, 0
    for item in data["items"]:
        for claim in item.get("claims", []):
            claims += 1
            cls += claim["scope"] == "class"
            entry = claim["layer_b"]
            if "rule" in entry:
                kinds += 1
            else:
                why[entry["why"]] += 1
    return {"claims": claims, "class": cls, "kinds": kinds, "existential_scheme": why["existential_scheme"],
            "direction": why["direction"], "no_row": why["no_row"], "other": sum(why.values()) - why["existential_scheme"]
            - why["direction"] - why["no_row"]}


def _page_rows() -> dict:
    rows = {}
    for line in PAGE.read_text().splitlines():
        m = re.match(r"\| (r[12]) \| `([0-9a-f]{64})` \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|$", line)
        if m:
            rows[m.group(1)] = {"readings_sha256": m.group(2), "claims": int(m.group(3)), "class": int(m.group(4)),
                                "existential_scheme": int(m.group(5)), "direction": int(m.group(6)),
                                "no_row": int(m.group(7))}
    return rows


def test_the_record_of_set_3_is_the_recorded_page():
    assert hashlib.sha256(PAGE.read_bytes()).hexdigest() == PAGE_SHA256
    assert PAGE_SHA256 in PREREG.read_text(), "section 11 records the page's sha256"


def test_the_record_of_set_3_counts_what_the_two_layer_b_copies_hold():
    page = _page_rows()
    assert set(page) == {"r1", "r2"}
    assert "NO KIND FOR ANY CLAIM; NOTHING SCORED" in PAGE.read_text()
    for r in ("r1", "r2"):
        copy = _copy_counts(r)
        assert copy["kinds"] == 0 and copy["other"] == 0
        for key in ("claims", "class", "existential_scheme", "direction", "no_row"):
            assert page[r][key] == copy[key], (r, key)
        readings = LATER / f"readings_v3_{r}.json"
        assert page[r]["readings_sha256"] == hashlib.sha256(readings.read_bytes()).hexdigest()
    assert page["r1"]["claims"] + page["r2"]["claims"] == 151
