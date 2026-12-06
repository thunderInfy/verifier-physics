"""Round 5 claim file end to end (ARTIFACT_PREREG.md s15, 15.A1, R5-3 and the s15 CLARIFICATION SCHEMA): a fixture
claims.json loaded through claims_v0.load against the fixture docs bundle with its default evidence checker,
check_evidence. Synthetic fixtures in tests/fixtures/claims_r5/."""
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "benchmark", "claims_r5"))

import check_evidence as CE  # noqa: E402
import claims_v0 as C  # noqa: E402

FIX = os.path.join(ROOT, "tests", "fixtures", "claims_r5")
BUNDLE = os.path.join(FIX, "bundle")
CLAIMS = os.path.join(FIX, "e2e", "claims.json")


def _with(tmp_path, **ev):
    with open(CLAIMS, encoding="utf-8") as fh:
        doc = json.load(fh)
    doc[0]["doc_evidence"][0].update(ev)
    p = tmp_path / "claims.json"
    p.write_text(json.dumps(doc))
    return p


def test_valid_file_passes_through_default_checker():
    cf = C.load(CLAIMS, writer="A", repo="fake/fake", bundle_dir=BUNDLE)
    assert len(cf.claims) == 1 and cf.claims[0].order == 3
    assert cf.evidence_check == "passed: check_evidence.check_evidence"


@pytest.mark.parametrize("ev, kind", [
    ({"quote": "SSPRK33 is fourth order accurate."}, CE.QUOTE_NOT_FOUND),
    ({"lines": [3, 9]}, CE.LINES_OUT),
    ({"lines": [5, 5]}, CE.QUOTE_NOT_FOUND),
    ({"file": "docs/missing.md"}, CE.NO_FILE),
])
def test_bad_evidence_refuses_with_reason(tmp_path, ev, kind):
    with pytest.raises(C.Refused) as e:
        C.load(_with(tmp_path, **ev), repo="fake/fake", bundle_dir=BUNDLE)
    msg = str(e.value)
    assert msg.startswith("claim 0: evidence check: doc_evidence[0]: ") and kind in msg, msg
