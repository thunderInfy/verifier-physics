"""The eval file for the Paper 2 baseline's one STEP 4 run (benchmark/p2_baseline/make_eval_view.py; plan entry
20261211T032608Z R4, freeze entry 20261211T045214Z "STEP 4 command"): 286 sentences, the freeze entry's id list,
the stripped view only, no dev id."""
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
P2 = ROOT / "benchmark" / "p2_baseline"
EVAL = P2 / "eval" / "eval_sentences.json"
FREEZE_ID_LIST_SHA256 = "2db73c0d104ac9e017e7e7c0ce88de7929bd024c9c505f8d2eab89cea46fd4a6"
# recorded in the STEP 4 view entry (benchmark/prereg/*-paper2-nonmodel-baseline-eval-view.md) before the run
VIEW_SHA256 = "b8c29bd3611ba11b903d60cfa3f4b254ad9c2a93d1bb60936c5f42329d1f6ba4"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _rows():
    return json.loads(EVAL.read_text(encoding="utf-8"))


def test_generator_reproduces_file_byte_for_byte():
    assert EVAL.read_text(encoding="utf-8") == _load("p2_make_eval_view", P2 / "make_eval_view.py").build()


def test_view_sha256_is_the_recorded_one():
    assert hashlib.sha256(EVAL.read_bytes()).hexdigest() == VIEW_SHA256


def test_count_and_id_list_sha256():
    ids = [r["id"] for r in _rows()]
    assert len(ids) == 286 and len(set(ids)) == 286
    assert hashlib.sha256("".join(i + "\n" for i in ids).encode()).hexdigest() == FREEZE_ID_LIST_SHA256
    dv = _load("p2_make_dev_view", P2 / "make_dev_view.py")
    ev = dv.eval_ids()
    assert ids == [i for s in "1234" for i in ev[s]]


def test_no_dev_id_or_dev_sentence():
    rows = _rows()
    dev = json.loads((P2 / "dev_sentences.json").read_text())
    assert not {r["id"] for r in rows} & {d["id"] for d in dev}
    assert not {r["sentence"] for r in rows} & {d["sentence"] for d in dev}


def test_fields_as_the_dev_view():
    dv = _load("p2_make_dev_view", P2 / "make_dev_view.py")
    set3 = set(dv.eval_ids()["3"])
    for r in _rows():
        want = ["id", "sentence", "scheme", "hypotheses", "location"] + (["quantifier_kind"] if r["id"] in set3 else [])
        assert list(r) == want, r["id"]
        assert all(list(h) == ["hypothesis", "location"] for h in r["hypotheses"]), r["id"]


def test_sets_3_4_match_the_later_readers_views():
    """Sets 3-4 equal benchmark/later_readings/view_v3.jsonl / view_v4.jsonl (strip_views.py), set 3 plus its
    every/some marker from benchmark/outside_v3/stripped.jsonl; sets 1-2 equal benchmark/policy_dev/stripped_all."""
    lr = ROOT / "benchmark" / "later_readings"
    view = {}
    for p in (lr / "view_v3.jsonl", lr / "view_v4.jsonl", ROOT / "benchmark" / "policy_dev" / "stripped_all.jsonl"):
        view.update({json.loads(x)["id"]: json.loads(x) for x in p.read_text().splitlines() if x.strip()})
    marker = {json.loads(x)["id"]: json.loads(x)["quantifier_kind"]
              for x in (ROOT / "benchmark" / "outside_v3" / "stripped.jsonl").read_text().splitlines() if x.strip()}
    for r in _rows():
        r = dict(r)
        if "quantifier_kind" in r:
            assert r.pop("quantifier_kind") == marker[r["id"]]
        assert r == view[r["id"]], r["id"]


def test_nothing_but_the_stripped_view():
    text = EVAL.read_text(encoding="utf-8")
    for key in ("expected_alone", "expected_with_hypotheses", "justification", "property", "source_id",
                "quantified_over", "counterexample_degenerate", "standing", "readings", "claims"):
        assert f'"{key}"' not in text
