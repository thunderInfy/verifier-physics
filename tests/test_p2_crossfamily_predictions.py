"""Paper 2 cross-family reader, STEP 2: both team members' predictions are committed byte-for-byte under
benchmark/crossfamily/predictions/ and pinned by sha256, together with the STEP 2 prereg entry that lists them."""
import hashlib
from pathlib import Path

from conftest import prereg_index

ROOT = Path(__file__).resolve().parents[1]
PRED = ROOT / "benchmark" / "crossfamily" / "predictions"
PREREG = ROOT / "benchmark" / "prereg"
ENTRY = PREREG / "20261211T125431Z-p2-cross-family-reader-step2-predictions.md"

FILES = {
    "predictions_lead_technical.md": "4abfa9b07def6fce0ae7543bb2cd79cf6c9449f423f8041e02b0afb3dd2a963b",
    "predictions_lead_research.md": "67fa485adf65fd8d45ca309f800337174c0a32801c696bd620100f2425206aa6",
}
MTIMES = {
    "predictions_lead_technical.md": "2026-12-11T12:05:58Z",
    "predictions_lead_research.md": "2026-12-11T12:06:28Z",
}
ENTRY_SHA256 = "6c7a8c99bd0082f4994901bd294cbea502ec8336b0f68dfa5a781a3b5719912f"


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def test_prediction_files_are_pinned():
    assert sorted(p.name for p in PRED.iterdir()) == sorted(FILES)
    for name, sha in FILES.items():
        assert _sha(PRED / name) == sha, name


def test_entry_is_pinned():
    assert _sha(ENTRY) == ENTRY_SHA256


def test_entry_lists_each_file_with_its_sha_and_mtime():
    text = ENTRY.read_text(encoding="utf-8")
    for name, sha in FILES.items():
        rows = [ln for ln in text.splitlines() if f"`benchmark/crossfamily/predictions/{name}`" in ln]
        assert len(rows) == 1, name
        assert f"`{sha}`" in rows[0] and MTIMES[name] in rows[0], rows[0]
    assert "`20261211T110633Z-p2-cross-family-reader-step0.md`" in text


def test_entry_is_indexed():
    first = ENTRY.read_text(encoding="utf-8").split("\n", 1)[0]
    assert first.startswith("- 2026-12-11 STEP 2 ENTRY PAPER 2 CROSS-FAMILY READER, PREDICTIONS")
    assert f"| `{ENTRY.name}` | {first} |" in prereg_index().render()
