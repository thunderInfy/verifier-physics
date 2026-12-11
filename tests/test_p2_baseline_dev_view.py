"""The dev file for the Paper 2 baseline's clean-room rule author (benchmark/p2_baseline/make_dev_view.py; plan
entry 20261211T032608Z, R2/R2a): 138 sentences, the stripped view only, no eval id or eval sentence in it."""
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GEN = ROOT / "benchmark" / "p2_baseline" / "make_dev_view.py"
DEV = ROOT / "benchmark" / "p2_baseline" / "dev_sentences.json"


def _gen():
    spec = importlib.util.spec_from_file_location("p2_make_dev_view", GEN)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _norm(s: str) -> str:
    return re.sub(r"[\W_]+", "", s).lower()


def test_generator_reproduces_file_byte_for_byte():
    assert DEV.read_text() == _gen().build()


def test_count_and_fields():
    rows = json.loads(DEV.read_text())
    assert len(rows) == 138
    assert len({r["id"] for r in rows}) == 138
    assert all(list(r) == ["id", "sentence", "scheme", "hypotheses", "location"] for r in rows)


def test_split_parts():
    g = _gen()
    ids = [r["id"] for r in json.loads(DEV.read_text())]
    assert ids == g.dev_ids()
    assert len(g.set1_contaminated()) == 35
    assert sum(i.startswith(g.V2_CONTAMINATED_SOURCE + ":") for i in ids) == 4


def test_no_eval_id_or_sentence():
    g = _gen()
    ev = g.eval_ids()
    assert [len(ev[k]) for k in "1234"] == [42, 91, 69, 84]
    eval_ids = {i for v in ev.values() for i in v}
    assert len(eval_ids) == 286
    rows = json.loads(DEV.read_text())
    assert not eval_ids & {r["id"] for r in rows}
    es = g.eval_sentences()
    dev_text = {r["sentence"] for r in rows}
    assert not dev_text & set(es.values())
    # Dropping every non-word character (hyphens too) finds one pair the plan's check did not list: the dev
    # sentence differs from the eval one only by the hyphen in "divergence-free". Pinned here and reported
    # (benchmark/p2_baseline/O1_REPRODUCTION.md); the dev split is the plan's RULE R2, not changed by this file.
    by_norm = {}
    for i, s in es.items():
        by_norm.setdefault(_norm(s), []).append(i)
    pairs = sorted((r["id"], j) for r in rows for j in by_norm.get(_norm(r["sentence"]), []))
    assert pairs == [("zhang_shu_2010_maxprinciple:15", "zhang_xia_shu_2012_triangles:12")]


def test_policy_quoted_eval_sentences_absent():
    g = _gen()
    es = g.eval_sentences()
    assert len(g.POLICY_QUOTED) == 10 and set(g.POLICY_QUOTED) <= set(es)
    text = DEV.read_text()
    for i in g.POLICY_QUOTED:
        assert f'"{i}"' not in text
        assert json.dumps(es[i], ensure_ascii=False)[1:-1] not in text


def test_r2b_check_gives_the_exposed_list():
    """The repeated R2b check finds exactly the 10 exposed ids (the plan's 9 and triangles:10, team-confirmed in
    the freeze relabel entry), so the code and the entries agree."""
    g = _gen()
    assert g.r2b_exposed() == sorted(g.POLICY_QUOTED)
    assert "zhang_xia_shu_2012_triangles:10" in g.POLICY_QUOTED


def test_nothing_but_the_stripped_view():
    """No reading, expected value, justification, property tag or source id leaks into the file."""
    text = DEV.read_text()
    for key in ("expected_alone", "expected_with_hypotheses", "justification", "property", "source_id",
                "readings", "unformalized", "formalization", "claims"):
        assert f'"{key}"' not in text
