"""The frozen Burgers milestone claim list (research/milestone-burgers): claims.json and CLAIMS.md agree, the
notebook pins match the builder, and the list carries no verdict. No network: the notebooks themselves are not
read here (build_claims.py --check does that, given a riemann_book checkout)."""

import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "research" / "milestone-burgers"


def _builder():
    spec = importlib.util.spec_from_file_location("milestone_burgers_build_claims", DIR / "build_claims.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _doc():
    return json.loads((DIR / "claims.json").read_text(encoding="utf-8"))


def test_markdown_is_generated_from_json():
    assert _builder().markdown(_doc()) == (DIR / "CLAIMS.md").read_text(encoding="utf-8")


def test_pins_match_builder():
    b, src = _builder(), _doc()["source"]
    assert src["riemann_book_revision"] == b.RIEMANN_BOOK_REVISION
    assert re.fullmatch(r"[0-9a-f]{40}", b.RIEMANN_BOOK_REVISION)
    assert {n["file"]: n["sha256"] for n in src["notebooks"]} == b.NOTEBOOKS
    assert all(re.fullmatch(r"[0-9a-f]{64}", s) for s in b.NOTEBOOKS.values())


def test_claims_shape():
    doc = _doc()
    claims = doc["claims"]
    assert 10 <= len(claims) <= 12
    ids = [c["id"] for c in claims]
    assert ids == sorted(set(ids)) and all(re.fullmatch(r"BA-\d\d|BU-\d\d", i) for i in ids)
    cells = [c["locator"]["cell"] for c in claims if c["locator"]["notebook"] == "Burgers_approximate.ipynb"]
    assert cells == sorted(cells), "rule (a) takes claims in notebook order"
    for c in claims:
        assert c["locator"]["riemann_book_revision"] == doc["source"]["riemann_book_revision"]
        assert c["quote"].strip() and c["readings"] and c["subject"]
        assert c["checker"]["status"] and c["checker"]["missing"]
        for k in c["context"] + c["restatements"]:
            assert k["notebook"] in {n["file"] for n in doc["source"]["notebooks"]} and k["quote"].strip()
    assert doc["selection_rule"] and doc["granularity_rule"] and doc["selection_applied"]


def test_quotes_appear_verbatim_in_markdown():
    md = (DIR / "CLAIMS.md").read_text(encoding="utf-8")
    for c in _doc()["claims"]:
        for q in [c["quote"]] + [k["quote"] for k in c["context"] + c["restatements"]]:
            block = "\n".join("> " + line if line else ">" for line in q.split("\n"))
            assert block in md, c["id"]


def test_no_verdicts_in_the_frozen_list():
    text = (DIR / "claims.json").read_text(encoding="utf-8")
    for word in ("VERIFIED", "REFUTED", "NOT_REFUTED", "SUSPICIOUS", "INCONSISTENT", "MALFORMED"):
        assert word not in text, word
