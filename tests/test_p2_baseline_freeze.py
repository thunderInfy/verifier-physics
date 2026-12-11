"""The Paper 2 baseline freeze run (benchmark/p2_baseline/freeze_run.py): its outputs rebuild byte for byte, it reads
no eval sentence, the probe key never reaches the translator, and the refusal sidecars pass the O2 checks."""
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


FR = _load("p2_freeze_run", P2 / "freeze_run.py")
FILES = FR.build()


def test_outputs_rebuild_byte_for_byte():
    assert sorted(FILES) == ["dev_readings.json", "dev_refusals.json", "probe_readings.json", "probe_refusals.json",
                             "report.txt"]
    for name, text in FILES.items():
        assert (P2 / "freeze" / name).read_text(encoding="utf-8") == text, name


def test_no_eval_sentence_and_no_key_reaches_the_translator():
    dv = _load("p2_make_dev_view_t", P2 / "make_dev_view.py")
    ev = {i for ids in dv.eval_ids().values() for i in ids}
    assert len(ev) == 286
    dev = json.loads((P2 / "dev_sentences.json").read_text())
    probe = json.loads((P2 / "probe" / "probe.json").read_text())["items"]
    assert not ev & {x["id"] for x in dev + probe}
    sentences = set(dv.eval_sentences().values())
    assert not sentences & {x["sentence"] for x in dev + probe}
    assert all(set(x) == set(FR.TRANSLATOR_INPUT_FIELDS) for x in FR.translator_inputs(probe))


def test_refusal_sidecars_pass_the_o2_checks():
    for stem, src in (("dev", json.loads((P2 / "dev_sentences.json").read_text())),
                      ("probe", json.loads((P2 / "probe" / "probe.json").read_text())["items"])):
        readings = json.loads(FILES[f"{stem}_readings.json"])
        refusals = json.loads(FILES[f"{stem}_refusals.json"])
        assert [it["id"] for it in readings["items"]] == [x["id"] for x in src]
        assert FR.sidecar_errors(src, readings, refusals) == []
        assert {r["reason"] for r in refusals} <= set(FR.REFUSAL_REASONS)


def test_adjudication_labels():
    """The relabel split the 5 key-wrong items without moving any: 1 key-field-error, 4 unreachable kinds."""
    by = {}
    for i, (v, _) in FR.ADJUDICATION.items():
        by.setdefault(v, []).append(i)
    assert by[FR.KEY_FIELD] == ["probe:16"]
    assert sorted(by[FR.UNREACHABLE]) == ["probe:03", "probe:05", "probe:07", "probe:20"]
    assert len(by["baseline-wrong"]) == 15 and "ambiguous" not in by
    assert set(FR.OUT_OF_DENOMINATOR) == {FR.KEY_FIELD, FR.UNREACHABLE, "ambiguous"}


def test_report_numbers():
    rep = FILES["report.txt"]
    assert "the baseline states at least in part 8/31 = 25.8%" in rep and "NOT MET" in rep
    assert "C3 (dev rate B): no such sentences" in rep
    assert ("key-field-error 1, kind-unreachable-under-frozen-layer-B 4, baseline-wrong 15, ambiguous 0") in rep
    assert "key-wrong" not in rep
    assert "in full and correct 0/15" in rep
    assert "translator no-kind 2; kind-unreachable-under-frozen-layer-B 4: probe:03, probe:05, probe:07, probe:20" in rep
    assert "catches 7/44 of the reader's class sentences and flags 20 the reader does not tag" in rep
    assert "UNDERPOWERED" in rep
    # refusal families are printed as separate rows and never summed
    assert "refused total" not in rep.lower() and "language gap" not in rep.lower()
