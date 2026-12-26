"""Paper 2 baseline STEP 4: the one eval run's committed outputs and their scoring (benchmark/p2_baseline/
eval_score.py; result entry benchmark/prereg/*-paper2-nonmodel-baseline-step4-result.md). The translator is not run
again here: the raw outputs are checked by sha256 and the report is rebuilt from them."""
import hashlib
import importlib.util
import json
from pathlib import Path

import pytest
from conftest import show_on_history

ROOT = Path(__file__).resolve().parents[1]
P2 = ROOT / "benchmark" / "p2_baseline"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


LAYER_B = "benchmark/reading_layer_b.py"
LAYER_B_COMMIT = "954f2e53"        # the last edit of layer B on main before the study froze it (2026-12-11)


@pytest.fixture
def frozen(tmp_path):
    """Loads a script of the study with layer B as the study pinned it. The file in the tree moved on 2026-12-26
    with the registry hash it records (section 11 of benchmark/READING_POLICY_PREREG.md), so the pinned bytes come
    from the history of main. The scripts are not edited, and every other pinned file is the one in the tree."""
    old = tmp_path / "benchmark" / "reading_layer_b.py"
    old.parent.mkdir()
    old.write_bytes(show_on_history(LAYER_B_COMMIT, LAYER_B))

    def load(name, path):
        m = _load(name, old if path == ROOT / LAYER_B else path)
        if hasattr(m, "_load"):
            m._load = load
        if hasattr(m, "_sha"):
            sha = m._sha
            m._sha = lambda rel: hashlib.sha256(old.read_bytes()).hexdigest() if rel == LAYER_B else sha(rel)
        return m
    return load


def _es(load):
    return load("p2_eval_score", P2 / "eval_score.py")


def test_every_pinned_input_holds(frozen):
    assert _es(frozen).pin_errors() == []


def test_report_rebuilds_byte_for_byte(frozen):
    assert (P2 / "eval" / "report.txt").read_text(encoding="utf-8") == _es(frozen).build()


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


POSTHOC = P2 / "eval" / "posthoc_equal_typing.txt"
POSTHOC_SHA256 = "25cb7912a2124f6f29a2b97e316da954005f3d4b31c4fccd1cabc14018627ba8"
POSTHOC_SCRIPT_SHA256 = "85c8a52e51c57718faee69a9bb23855e00d621bb956f0349e1b5a0730831ee63"


def test_posthoc_equal_typing_output_pinned_and_rebuilds(frozen):
    assert hashlib.sha256((P2 / "posthoc_equal_typing.py").read_bytes()).hexdigest() == POSTHOC_SCRIPT_SHA256
    assert hashlib.sha256(POSTHOC.read_bytes()).hexdigest() == POSTHOC_SHA256
    ph = frozen("p2_posthoc_equal_typing", P2 / "posthoc_equal_typing.py")
    assert POSTHOC.read_text(encoding="utf-8") == ph.build()


def test_posthoc_equal_typing_counts():
    txt = POSTHOC.read_text(encoding="utf-8")
    assert ("LINE 1 (preregistered, R4a typing): set 4 reading (b) candidates 2 "
            "(chandrashekar_2019_dg_notes:04, tadmor_1983_numerical_viscosity:03)") in txt
    assert "LINE 2 (POST HOC, both arms typed by the same frozen layer B): set 4 reading (b) candidates 0\n" in txt
    assert ("  tadmor_1983_numerical_viscosity:04: kinds ['class_kind_missing'] -> ['max_principle_incremental_form']; "
            "r1 outcome none -> in full; baseline outcome none") in txt


R8_LINE = ("\"At the plan stage (R8) we called the model-free class count the stronger instrument. The dev 2x2 shows it is "
           "a poor proxy for the reader's class scope, so that judgement was wrong, and the count is reported as context "
           "only.\"")


def test_result_entry_records_team_rulings():
    entries = sorted((ROOT / "benchmark" / "prereg").glob("*-paper2-nonmodel-baseline-result.md"))
    assert len(entries) == 1
    txt = entries[0].read_text(encoding="utf-8")
    assert R8_LINE in txt
    assert "No set-4 reader miss survives equal typing." in txt
    assert POSTHOC_SHA256 in txt and POSTHOC_SCRIPT_SHA256 in txt
    assert "Line 1 (preregistered)" in txt and "Line 2, POST HOC" in txt
    assert txt.index("Line 1 (preregistered)") < txt.index("Line 2, POST HOC")
    assert "dev recall 7/44" in txt and "20 dev false flags" in txt
    assert "NO language-versus-reader claim is made" in txt
    for i in ("gottlieb_shu_tadmor_2001_ssp:02", "gottlieb_shu_tadmor_2001_ssp:03", "ranocha_etal_2020_rrk_entropy:03",
              "osher_chakravarthy_1983_entropy:06", "spiteri_ruuth_2002_ssp:04", "spiteri_ruuth_2002_ssp:05"):
        assert i in txt
