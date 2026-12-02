"""Amendment (e) of 2026-12-02 (benchmark/READING_POLICY_PREREG.md, section 11, the line on verdicts on a narrowed
statement): the 'on a special case' column is never scored against the full sentence's key; every special-case
verdict is printed as '<VERDICT> for <domain> only', generated from the spec and the kind's `excludes` record.

The labels (`run_later.narrowing_domain`, `special_label`, `special_labels`), the counts (`special_counts`), the
pages recorded before (e) (byte for byte), the companion page RESULTS_special_unscored.md, and the mechanism
section of RESULTS_dev_amended.md. DEVELOPMENT, NOT A RESULT, for the development pin.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
from pathlib import Path

import pytest

from physverify.claimkinds import KINDS

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "benchmark"
LATER = BENCH / "later_readings"
DEV = LATER / "DEV_PIN.md"
V4 = LATER / "V4_PIN.md"
SAME = {"scheme": "same", "cfl": "same", "params": "same", "data": "same", "spec_cfl": "none"}


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


L = _load("run_later_for_special_unscored_test", BENCH / "run_later.py")
S = _load("special_unscored_for_test", LATER / "special_unscored.py")
D = _load("dev_p_for_special_unscored_test", LATER / "dev_p.py")


def verdicts(set_dir: Path, part: str | None, r: str) -> dict:
    return json.loads((ROOT / L.load_pin(set_dir, part)["verdicts"][r]).read_text())


def labels(set_dir: Path, part: str | None, r: str) -> dict:
    return L.special_labels(ROOT, L.load_pin(set_dir, part), r, verdicts(set_dir, part, r))


# ---------------------------------------------------------------- the label of (2)

def test_the_godunov_label_is_generated_from_the_excludes_record():
    """First case of the line: 'VERIFIED for non-integer nu only', from the registry's record, with or without a
    relation that narrows (r2's spec stated nothing; r1's stated the cfl relation `incomparable`)."""
    assert KINDS["godunov_order_barrier"]["excludes"].startswith("every integer nu (")
    for rel in (SAME, {**SAME, "cfl": "incomparable", "spec_cfl": "range"}):
        dom = L.narrowing_domain("godunov_order_barrier", rel, {"claims": {"godunov_order_barrier": {}}}, KINDS)
        assert dom == "non-integer nu"
        assert L.special_label(L.VERIFIED, dom) == "VERIFIED for non-integer nu only"
    # and on the development data, both pipelines, both fields
    for r in ("r1", "r2"):
        got = labels(DEV, "v3", r)["fields"]
        assert got["shu_am257_notes:08", "alone"] == got["shu_am257_notes:08", "with_hypotheses"] == \
            "VERIFIED for non-integer nu only"


def test_a_kind_with_no_exclusion_and_no_narrowing_gets_no_label():
    assert "excludes" not in KINDS["ssp_coefficient"]
    body = {"claims": {"ssp_coefficient": {"method": "ssprk22", "relation": "=", "value": "1"}}}
    assert L.narrowing_domain("ssp_coefficient", SAME, body, KINDS) is None
    assert L.special_label(L.VERIFIED, None) == L.VERIFIED and L.special_label(L.REFUTED, None) == L.REFUTED
    widened = {**SAME, "cfl": "widened", "spec_cfl": "range"}           # wider than the sentence: not a narrowing
    assert L.narrowing_domain("ssp_coefficient", widened, body, KINDS) is None
    # on the data: set 4, r1, chandrashekar_2019_dg_notes:03, field alone (every relation `same`)
    assert labels(V4, None, "r1")["fields"]["chandrashekar_2019_dg_notes:03", "alone"] == L.REFUTED


def test_a_narrowing_relation_takes_the_domain_the_spec_states():
    body = {"claims": {"tvd_incremental_form": {"Q": "Q", "nu": "nu", "conditions": ["nu <= Q", "-nu <= Q", "Q <= 1"]}}}
    rel = {**SAME, "data": "narrowed"}
    assert L.narrowing_domain("tvd_incremental_form", rel, body, KINDS) == "nu <= Q, -nu <= Q, Q <= 1"
    # a check whose name is not the kind's (ssp_class for ssp_class_preserves): the spec's one entry
    body = {"claims": {"ssp_class": {"stages": "3", "c": "1", "families": ["alpha_nonneg", "ratio_c"]}}}
    rel = {**SAME, "scheme": "narrowed", "cfl": "narrowed", "spec_cfl": "range"}
    assert L.narrowing_domain("ssp_class_preserves", rel, body, KINDS) == \
        "stages = 3, c = 1, families [alpha_nonneg, ratio_c]"
    # nothing stated and no exclusion: the slots that narrow are named, nothing is made up
    assert L.narrowing_domain("tvd_incremental_form", {**SAME, "data": "narrowed"}, {}, KINDS) == \
        "the statement the spec checks (data narrowed)"


def test_an_exclusion_not_of_the_form_every_is_refused():
    with pytest.raises(ValueError):
        L.excluded_complement("the integers")
    assert L.excluded_complement("every integer nu (why)") == "non-integer nu"


def test_every_kind_with_an_exclusion_gives_a_label():
    for name, k in KINDS.items():
        if "excludes" in k:
            assert L.narrowing_domain(name, SAME, {}, KINDS).startswith("non-"), name


# ---------------------------------------------------------------- the counts of (1)

def test_special_counts_read_no_key():
    v = {"fields": [{"special": "VERIFIED"}, {"special": "REFUTED"}, {"special": "UNDECIDED"}, {"special": "VERIFIED"}]}
    assert L.special_counts(v) == {"verdicts": {"REFUTED": 1, "UNDECIDED": 1, "VERIFIED": 2}, "decided": 3}


def test_only_the_two_recorded_pins_keep_the_scored_column(tmp_path):
    assert L.recorded_before_e(ROOT, V4) and L.recorded_before_e(ROOT, DEV)
    assert not L.recorded_before_e(ROOT, LATER / "REREAD_PIN.md")
    (tmp_path / "V4_PIN.md").write_text("a pin of the same name elsewhere\n")       # a new pin: not recorded
    assert not L.recorded_before_e(tmp_path, tmp_path) and not L.recorded_before_e(ROOT, tmp_path)
    assert set(L.RECORDED_BEFORE_E) == {"benchmark/later_readings/V4_PIN.md", "benchmark/later_readings/DEV_PIN.md"}


@pytest.mark.parametrize("set_dir, part", [(V4, None), (DEV, "v3"), (DEV, "v4")])
def test_the_recorded_pages_render_byte_for_byte(set_dir, part):
    pin = L.load_pin(set_dir, part)
    assert L.render(ROOT, set_dir, part=part) == (ROOT / pin["results"]).read_text()


# ---------------------------------------------------------------- the consequence on the development data

def test_the_consequence_the_line_states():
    """Recorded: dev set 3, each pipeline, on a special case 3 MATCH and 2 WRONG; the 2 WRONG are shu_am257_notes:08
    (both fields, key FALSE); the 3 MATCH are osher_chakravarthy_1983_entropy:05 with hypotheses (alone: key UNSURE)
    and shu_am257_notes:09 (both fields). Under (e) none is scored."""
    c = L.compute(ROOT, DEV, "v3")
    for r in ("r1", "r2"):
        sc = c["readers"][r]["special"]["scores"]
        wrong = sorted(k for k, s in sc.items() if s == "WRONG")
        match = sorted(k for k, s in sc.items() if s == "MATCH")
        assert wrong == [("shu_am257_notes:08", "alone"), ("shu_am257_notes:08", "with_hypotheses")]
        assert match == [("osher_chakravarthy_1983_entropy:05", "with_hypotheses"),
                         ("shu_am257_notes:09", "alone"), ("shu_am257_notes:09", "with_hypotheses")]
        assert sc["osher_chakravarthy_1983_entropy:05", "alone"] == "UNSCORED"


def test_without_e_the_two_pipelines_drop_shu_08_only_because_r2s_entry_was_refused():
    a = L.amended(ROOT, DEV, "v3")
    for f in ("alone", "with_hypotheses"):
        k = ("shu_am257_notes:08", f)
        assert a["per"]["r1"]["special"][k] == L.VERIFIED                 # r1 stated the range: not refused
        assert k not in a["per"]["r2"]["special"]                          # r2's entry: refused by (a)
        assert a["special"][k] == L.NOT_DECIDED
    assert [y["id"] for y in a["per"]["r2"]["excluded"]] == ["shu_am257_notes:08"]


def test_four_shared_special_case_fields_are_wrong_in_the_recorded_pages():
    """Both pipelines, the same verdict, scored WRONG: shu_am257_notes:08 (set 3) and spiteri_ruuth_2002_ssp:05
    (set 4, REFUTED against the key TRUE; (c) reroutes it in both pipelines)."""
    shared = []
    for part in ("v3", "v4"):
        c = L.compute(ROOT, DEV, part)
        s1, s2 = (c["readers"][r]["special"]["scores"] for r in ("r1", "r2"))
        v1, v2 = ({(x["id"], x["field"]): x["special"] for x in c["readers"][r]["v"]["fields"]} for r in ("r1", "r2"))
        shared += [(part, k) for k, s in s1.items() if s == "WRONG" and s2[k] == "WRONG" and v1[k] == v2[k]]
    assert shared == [("v3", ("shu_am257_notes:08", "alone")), ("v3", ("shu_am257_notes:08", "with_hypotheses")),
                      ("v4", ("spiteri_ruuth_2002_ssp:05", "alone")),
                      ("v4", ("spiteri_ruuth_2002_ssp:05", "with_hypotheses"))]


# ---------------------------------------------------------------- the pages

def test_the_companion_page_is_what_the_script_writes():
    text = S.OUT.read_text()
    assert S.page() == text
    recorded = dict(re.findall(r"^\| `([^`]+)` \| `([0-9a-f]{64})` \|$", text, flags=re.M))
    assert list(recorded) == S.inputs(ROOT)
    assert all(hashlib.sha256((ROOT / p).read_bytes()).hexdigest() == h for p, h in recorded.items())
    assert "amendment (e)" in text and "| dev set 3 | r1 | 5 (3 / 2) | unscored | VERIFIED 6 |" in text
    assert "| dev set 3 | r1 | `shu_am257_notes:08` | alone | VERIFIED for non-integer nu only |" in text
    # (1): no MATCH or WRONG count of the column after (e)
    after = text.split("## Every special-case verdict", 1)[1]
    assert "MATCH" not in after and "WRONG" not in after


def test_the_mechanism_section_of_the_amended_page():
    text = (LATER / "RESULTS_dev_amended.md").read_text()
    sec = text.split("## The six wrong fields and the two shared special-case fields: mechanism", 1)[1]
    sec = sec.split("\n## ", 1)[0]
    lines = [x for x in sec.splitlines() if x.startswith("- ")]
    assert len(lines) == 6 + 4
    assert sum("(a) refusal of r2's entry" in x for x in lines[:6]) == 2
    assert sum("(c) routing" in x for x in lines[:6]) == 2
    assert sum("(b) printed_rounding" in x and "1.508" in x for x in lines[:6]) == 2
    shu = [x for x in lines[6:] if "shu_am257_notes:08" in x]
    assert len(shu) == 2 and all("removed by (e), by rule" in x and "only because r2 lost" in x for x in shu)
    assert "| set 3 | r1 | 3 / 2 | unscored |" in sec and "| set 3 | r2 | 3 / 2 | unscored |" in sec


def test_the_prereg_records_the_line_verbatim_and_the_scorer_it_names():
    text =(BENCH / "READING_POLICY_PREREG.md").read_text(encoding="utf-8")
    block = text.split("<!-- later-readings-followup:begin -->", 1)[1].split("<!-- later-readings-followup:end -->")[0]
    line = block.split("- 2026-12-02. Amendment (e), chosen after seeing the development data", 1)[1]
    for phrase in ("(1) the special-case column is UNSCORED in every endpoint, count and agreement table",
                   "'VERIFIED for non-integer nu only'", "(3) a special-case verdict may be scored in future only",
                   "(a common-mode fault)."):
        assert phrase in line, phrase
    recorded = re.findall(r"`benchmark/run_later\.py` \(sha256\s+`([0-9a-f]{64})`\)", " ".join(block.split()))
    assert recorded[-1] == hashlib.sha256((BENCH / "run_later.py").read_bytes()).hexdigest(), (
        "benchmark/run_later.py changed: a change needs a new dated follow-up line in section 11")
