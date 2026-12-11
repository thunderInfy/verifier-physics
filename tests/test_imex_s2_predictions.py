"""The IMEX stage 2 PREDICTIONS prereg entry: it cites the sha256 of the committed reconciled triage, every graded key
(in scope, not LIMIT) has exactly one prediction row, the 4 LIMIT and 11 OUT keys are listed without predictions, the
table covers all 74 keys, and the prereg index (benchmark/prereg/index.py) lists the entry."""
import hashlib
import json
import re
from pathlib import Path

from conftest import prereg_index

ROOT = Path(__file__).resolve().parents[1]
PREREG = ROOT / "benchmark" / "prereg"
OUT = ROOT / "benchmark" / "imex_s2" / "triage" / "out"
REC_JSON = OUT / "RECONCILED.json"
REC_MD = OUT / "RECONCILED.md"
ENTRIES = sorted(PREREG.glob("*-prereg-imex-s2-predictions.md"))


def _entry() -> Path:
    assert len(ENTRIES) == 1, ENTRIES
    return ENTRIES[0]


def _text() -> str:
    return _entry().read_text(encoding="utf-8")


def _rec() -> dict:
    return json.loads(REC_JSON.read_text(encoding="utf-8"))


def _is_out(r: dict) -> bool:
    return any(c.startswith("OUT") for c in r["classes"])


def _sets():
    rec = _rec()
    limit = set(rec["limit"]["keys"])
    out = {r["key"] for r in rec["keys"] if _is_out(r)}
    in_scope = {r["key"] for r in rec["keys"] if not _is_out(r)}
    return rec, in_scope - limit, limit, out


def _section(letter: str, nxt: str) -> str:
    t = _text()
    i = t.index(f"\n  ({letter}) ")
    j = t.index(f"\n  ({nxt}) ", i)
    return t[i:j]


def _row_keys(section: str) -> list[str]:
    return re.findall(r"^  \| ([^|]+?#\d+) \|", section, flags=re.M)


def test_reconciled_hashes_match():
    t = _text()
    m = re.search(r"RECONCILED\.json sha256 ([0-9a-f]{64})\b", t)
    assert m and m[1] == hashlib.sha256(REC_JSON.read_bytes()).hexdigest()
    m = re.search(r"RECONCILED\.md sha256 ([0-9a-f]{64})\b", t)
    assert m and m[1] == hashlib.sha256(REC_MD.read_bytes()).hexdigest()


def test_counts_are_the_expected_ones():
    rec, graded, limit, out = _sets()
    assert len(rec["keys"]) == 74
    assert len(out) == 11 and len(limit) == 4 and len(graded) == 59
    assert limit == {f"CliMA/ClimaTimeSteppers.jl#{n}" for n in (19, 20, 71, 72)}


def test_every_graded_key_has_exactly_one_prediction_row():
    _, graded, limit, out = _sets()
    keys = _row_keys(_section("g", "h"))
    assert len(keys) == len(set(keys)) == 59
    assert set(keys) == graded
    assert not (set(keys) & (limit | out))


def test_limit_and_out_keys_listed_without_prediction():
    _, graded, limit, out = _sets()
    lim_sec, out_sec = _section("h", "i"), _section("i", "j")
    assert sorted(_row_keys(lim_sec)) == sorted(limit)
    assert sorted(_row_keys(out_sec)) == sorted(out)
    for line in lim_sec.splitlines() + out_sec.splitlines():
        if re.match(r"^  \| [^|]+#\d+ \|", line):
            assert "no prediction" in line
            assert "VERIFIED" not in line and "PASS" not in line


def test_table_covers_all_74_keys_once():
    rec = _rec()
    t = _text()
    keys = _row_keys(t)
    assert len(keys) == len(set(keys)) == 74
    assert set(keys) == {r["key"] for r in rec["keys"]}


def test_every_prediction_row_is_complete():
    for line in _section("g", "h").splitlines():
        if re.match(r"^  \| [^|]+#\d+ \|", line):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            assert len(cells) == 11 and all(cells), line
            assert cells[4].startswith(("holds", "fails", "literature silent"))


def test_entry_is_indexed():
    first = _text().split("\n", 1)[0]
    assert first.startswith("- 2026-12-09 PREREG IMEX S2 PREDICTIONS (written after triage, before any reading (d))")
    assert f"| `{_entry().name}` | {first} |" in prereg_index().render()
