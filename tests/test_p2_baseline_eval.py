"""Paper 2 baseline STEP 4: the one eval run's committed outputs and their scoring (benchmark/p2_baseline/
eval_score.py; result entry benchmark/prereg/*-paper2-nonmodel-baseline-step4-result.md). The translator is not run
again here: the raw outputs are checked by sha256 and the report is rebuilt from them."""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
P2 = ROOT / "benchmark" / "p2_baseline"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _es():
    return _load("p2_eval_score", P2 / "eval_score.py")


def test_every_pinned_input_holds():
    assert _es().pin_errors() == []


def test_report_rebuilds_byte_for_byte():
    assert (P2 / "eval" / "report.txt").read_text(encoding="utf-8") == _es().build()


def test_raw_outputs_valid_and_sidecar_clean():
    rs = _load("p2_reading_schema", ROOT / "benchmark" / "reading_schema.py")
    fr = _load("p2_freeze_run", P2 / "freeze_run.py")
    sentences = json.loads((P2 / "eval" / "eval_sentences.json").read_text(encoding="utf-8"))
    readings = json.loads((P2 / "eval" / "readings.json").read_text(encoding="utf-8"))
    refusals = json.loads((P2 / "eval" / "refusals.json").read_text(encoding="utf-8"))
    assert rs.validate_file(readings, [s["id"] for s in sentences]) == []
    assert fr.sidecar_errors(sentences, readings, refusals) == []
    assert [it["id"] for it in readings["items"]] == [s["id"] for s in sentences]


def test_headline_numbers():
    rep = (P2 / "eval" / "report.txt").read_text(encoding="utf-8")
    assert "READING (b) CANDIDATES under C2 (exposed excluded): sentences the baseline states (in full or in part) " \
           "that the primary reader stated none of: 6 (set 1 2, set 2 0, set 3 2, set 4 2)" in rep
    assert "sets 1-3: baseline class-of-schemes 43 of 194" in rep
    assert "dev recall 7/44, dev false flags 20" in rep
    assert "excluded totals: baseline in full 0, in part 0, none 10" in rep
    assert "NO language-versus-reader claim is made" in rep
    assert "O2 sidecar checks on eval: 0 errors" in rep


def test_draft_verdicts_cover_every_candidate_and_are_labelled():
    rep = (P2 / "eval" / "report.txt").read_text(encoding="utf-8")
    block = rep.split("READING (b) CANDIDATES")[1].split("TYPING-VERSION CHECK")[0]
    cands = [ln.split()[2] for ln in block.splitlines() if ln.startswith("  set ")]
    draft = (P2 / "eval" / "c2_draft.md").read_text(encoding="utf-8")
    assert "Drafted by a worker, to be checked by the team, no specialist" in draft
    rows = [ln for ln in draft.splitlines() if ln.startswith("| ") and ":" in ln.split("|")[2]]
    assert sorted(r.split("|")[2].strip() for r in rows) == sorted(cands)
