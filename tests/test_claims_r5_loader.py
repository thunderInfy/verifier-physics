"""Round 5 claim language v0 loader (benchmark/claims_r5/claims_v0.py; ARTIFACT_PREREG.md s15 15.A1, R5-3).
Synthetic claim files only."""
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "benchmark", "claims_r5"))

import claims_v0 as C  # noqa: E402
from synthetic import claim_obj  # noqa: E402


def _write(tmp_path, doc):
    p = tmp_path / "claims.json"
    p.write_text(json.dumps(doc))
    return p


def test_valid_file_loads_typed(tmp_path):
    cf = C.load(_write(tmp_path, [claim_obj(), claim_obj(function=None, order=None, contract="unstated")]),
                writer="A", repo="example-org/Example.jl")
    assert len(cf.claims) == 2
    c = cf.claims[0]
    assert isinstance(c, C.Claim) and c.order == 3 and c.tableau_source.kind == "cited"
    assert c.doc_evidence[0].lines == (10, 12)
    assert cf.claims[1].function is None and cf.claims[1].order is None
    assert cf.evidence_check.startswith("skipped")


def test_unknown_field_refused(tmp_path):
    with pytest.raises(C.Refused, match="unknown field"):
        C.load(_write(tmp_path, [claim_obj(stages=3)]))


def test_unknown_evidence_field_refused(tmp_path):
    ev = [{"file": "README.md", "lines": [1, 1], "quote": "q", "fields": ["scheme", "method_class", "order",
                                                                          "function", "tableau_source", "contract",
                                                                          "eltype", "time_dependence"],
           "url": "x"}]
    with pytest.raises(C.Refused, match="unknown field"):
        C.load(_write(tmp_path, [claim_obj(doc_evidence=ev)]))


def test_missing_field_refused(tmp_path):
    obj = claim_obj()
    del obj["eltype"]
    with pytest.raises(C.Refused, match="missing"):
        C.load(_write(tmp_path, [obj]))


@pytest.mark.parametrize("over", [
    {"method_class": "explicit"}, {"contract": "state"}, {"time_dependence": "nonautonomous"},
    {"order": 0}, {"order": "3"}, {"order": 3.0}, {"order": True},
    {"tableau_source": {"kind": "paper", "text": "x"}}, {"tableau_source": "cited"},
    {"tableau_source": {"kind": "unstated", "text": "x"}}, {"scheme": None}, {"repo": "noslash"},
])
def test_off_schema_value_refused(tmp_path, over):
    with pytest.raises(C.Refused):
        C.load(_write(tmp_path, [claim_obj(**over)]))


def test_quote_too_long_refused(tmp_path):
    obj = claim_obj()
    obj["doc_evidence"][0]["quote"] = "x" * 201
    with pytest.raises(C.Refused, match="quote"):
        C.load(_write(tmp_path, [obj]))


def test_r5_3_untraced_stated_field_refused(tmp_path):
    obj = claim_obj()
    obj["doc_evidence"][0]["fields"].remove("order")
    with pytest.raises(C.Refused, match="R5-3: order"):
        C.load(_write(tmp_path, [obj]))


def test_r5_3_untraced_unstated_field_ok(tmp_path):
    cf = C.load(_write(tmp_path, [claim_obj(order=None, time_dependence="unstated", eltype="unstated")]))
    assert cf.claims[0].order is None


def test_r5_3_scheme_and_method_class_always_need_evidence(tmp_path):
    for f in ("scheme", "method_class"):
        obj = claim_obj()
        obj["doc_evidence"][0]["fields"].remove(f)
        with pytest.raises(C.Refused, match=f"R5-3: {f}"):
            C.load(_write(tmp_path, [obj]))


def test_whole_file_refused_on_one_bad_claim(tmp_path):
    with pytest.raises(C.Refused, match="claim 1"):
        C.load(_write(tmp_path, [claim_obj(), claim_obj(extra=1)]))


def test_repo_pinned(tmp_path):
    with pytest.raises(C.Refused, match="not this file's repository"):
        C.load(_write(tmp_path, [claim_obj()]), repo="other/repo")


def test_evidence_checker_hook(tmp_path):
    seen = []

    def stub(claim, bundle_dir):
        seen.append((claim["scheme"], bundle_dir))
        return ["quote not found at docs/src/index.md:10-12"] if claim["scheme"] == "bad" else []

    cf = C.load(_write(tmp_path, [claim_obj()]), evidence_checker=stub, bundle_dir="/b")
    assert seen == [("SSPRK33", "/b")] and cf.evidence_check.startswith("passed")
    with pytest.raises(C.Refused, match="evidence check: quote not found"):
        C.load(_write(tmp_path, [claim_obj(), claim_obj(scheme="bad")]), evidence_checker=stub, bundle_dir="/b")


def test_not_a_list_refused(tmp_path):
    with pytest.raises(C.Refused):
        C.load(_write(tmp_path, claim_obj()))
