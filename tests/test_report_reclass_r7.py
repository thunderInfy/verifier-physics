"""Round 7 report plumbing for PREREG_R7.md (benchmark/claims_r7/report_reclass_r7.py), on synthetic input only.
The report from the real writer outputs is regenerated and checked in tests/test_make_reclass_r7.py."""
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "benchmark", "claims_r7"))

import report_reclass_r7 as P  # noqa: E402
import link_chain_r7 as L  # noqa: E402
import rhs_r7 as R  # noqa: E402

SAME_OP = "same operator means same file, same function name and overlapping line span"
TRIXI = [f"trixi-framework/Trixi.jl#{i}" for i in range(3)]
LIMIT = "two blind sessions of the same model; errors may be correlated; agreement is weaker than independent review"
ADVANCE = ("the expected set was stated in advance (PREREG_R7.md item 3); the two writers per method are blind, not "
           "independent")
TRIXI2 = "trixi-framework/Trixi.jl#2"
XC = [f"mberto79/XCALibre.jl#{i}" for i in range(3, 10)]
PRE = [f"other/Pkg.jl#{i}" for i in range(15)] + XC + [TRIXI2]
METHOD = {XC[0]: "RK2", XC[1]: "RK3", XC[4]: "RK3", XC[2]: "RK4", XC[5]: "RK4", XC[3]: "RK5", XC[6]: "RK5"}
CP = {"a": {"answer": R.FIXED_REASON, "step": {"path": "src/s.jl", "line": 10, "line_end": None, "function": "step!"},
            "stage_operator": {"path": "src/s.jl", "line": 99, "line_end": None, "function": "op!"}},
      "b": {"answer": R.FIXED_REASON, "step": {"path": "src/s.jl", "line": 11, "line_end": None, "function": "step!"},
            "stage_operator": {"path": "src/s.jl", "line": 99, "line_end": 120, "function": "op!"}}}


def us(*ids):
    d = {c: {"class": None, "why": "no open range in the docs the claim cites"} for c in PRE}
    for c in ids:
        d[c] = {"class": P.UNDER_SPECIFIED, "why": "open range, no docs-named member, no reachable example"}
    return d


def rows(moved):
    return [{"claim": c, "method": METHOD[c], "decision": R.MOVED if c in moved else R.KEPT,
             "call_paths": CP, "reason_kept": None if c in moved else "session b output missing"} for c in XC]


def test_rule_constants_agree():
    assert P.MOVED_RHS == R.MOVED and P.LIMITATION == LIMIT and P.SAME_OPERATOR == SAME_OP
    assert P.EXPECTED == {TRIXI2, *XC}


def test_expected_set_branch():
    rep = P.build(PRE, us(TRIXI2), rows(set(XC)))
    assert rep["denominators"] == {"preregistered": 23, "after_entry": 15}
    assert rep["moved"] == XC + [TRIXI2]
    assert rep["differs_from_expected"] is None
    assert rep["under_specified"]["count"] == 1 and rep["no_injectable_rhs"]["count"] == 7
    md = P.render_md(rep)
    first = md.split("\n\n")[1]
    assert first == "The moved set equals the set expected in PREREG_R7.md item 3."
    assert "preregistered 23" in md and "after the 2026-12-08 entry 15" in md
    assert "UNDER-SPECIFIED: 1: trixi-framework/Trixi.jl#2" in md
    assert ("mberto79/XCALibre.jl#4 [RK3]: session a: step src/s.jl:10 (step!), stage operator src/s.jl:99 (op!); "
            "session b: step src/s.jl:11 (step!), stage operator src/s.jl:99-120 (op!)") in md


def test_differs_branch_first_paragraph():
    rep = P.build(PRE, us(TRIXI2, "other/Pkg.jl#3"), rows({XC[1], XC[4]}))     # RK3 only, plus a surprise
    assert rep["denominators"] == {"preregistered": 23, "after_entry": 23 - 4}
    assert rep["differs_from_expected"] == {"moved_not_expected": ["other/Pkg.jl#3"],
                                            "expected_not_moved": [XC[0], XC[2], XC[3], XC[5], XC[6]]}
    md = P.render_md(rep)
    first = md.split("\n\n")[1]
    assert first.startswith("**The moved set differs from the set expected in PREREG_R7.md item 3**")
    assert "Moved but not expected: other/Pkg.jl#3." in first
    assert "Expected but not moved: " + ", ".join([XC[0], XC[2], XC[3], XC[5], XC[6]]) in first
    assert "no claim was moved by hand" in first
    assert f"- {XC[0]} [RK2]: session b output missing" in md
    assert [k["claim"] for k in rep["kept_not_reached"]] == [XC[0], XC[2], XC[3], XC[5], XC[6]]


def test_nothing_moved_differs_too():
    rep = P.build(PRE, us(), rows(set()))
    assert rep["denominators"]["after_entry"] == 23 and rep["moved"] == []
    md = P.render_md(rep)
    assert "Moved but not expected: none." in md
    assert "OUT OF DOMAIN, no injectable right-hand side: 0 (" + LIMIT + "; " + SAME_OP + "; " + ADVANCE + ")." in md


def test_limitation_line_is_next_to_the_rhs_count_always():
    for moved in (set(), {XC[0]}, set(XC)):
        md = P.render_md(P.build(PRE, us(TRIXI2), rows(moved)))
        line = next(x for x in md.splitlines() if x.startswith("OUT OF DOMAIN, no injectable right-hand side:"))
        assert line.startswith(f"OUT OF DOMAIN, no injectable right-hand side: {len(moved)} ({LIMIT}; ")


def test_claims_outside_the_population_are_not_moved():
    rep = P.build(PRE, dict(us(TRIXI2), **{"x/Y.jl#0": {"class": P.UNDER_SPECIFIED, "why": "w"}}), rows(set(XC)))
    assert "x/Y.jl#0" not in rep["moved"] and rep["ignored_not_in_population"] == ["x/Y.jl#0"]
    assert rep["denominators"]["after_entry"] == 15


def test_baseline_has_23_and_contains_the_expected_set():
    ids = P.baseline_ids()
    assert len(ids) == 23 and P.EXPECTED <= set(ids)


def test_limitations_line_states_the_same_operator_definition():
    for moved in (set(), set(XC)):
        md = P.render_md(P.build(PRE, us(TRIXI2), rows(moved)))
        line = next(x for x in md.splitlines() if x.startswith("OUT OF DOMAIN, no injectable right-hand side:"))
        assert line.startswith(f"OUT OF DOMAIN, no injectable right-hand side: {len(moved)} ({LIMIT}; {SAME_OP}; "
                               f"{ADVANCE})")
    # the rule the line describes is the rule rhs_r7 applies
    a = {"path": "src/s.jl", "line": 100, "line_end": 120, "function": "op!"}
    known = ["src/s.jl", "src/t.jl"]
    assert R.same_operator(a, dict(a, line=110, line_end=None), known)
    assert not R.same_operator(a, dict(a, path="src/t.jl"), known)          # another file
    assert not R.same_operator(a, dict(a, function="other!"), known)        # another name
    assert not R.same_operator(a, dict(a, line=121, line_end=130), known)   # disjoint span


def test_record_agrees_with_the_hand_check_of_section_4_3():
    # read from the record, not asserted: the three Trixi.jl claims classified by link_chain_r7 on LINK_CHAIN_R7.json
    got = L.classify_all(L.load())
    assert {c: got[c]["class"] == L.UNDER_SPECIFIED for c in TRIXI} == {TRIXI[0]: False, TRIXI[1]: False,
                                                                       TRIXI[2]: True}
    assert P.HAND_CHECK_4_3 == {TRIXI[0]: False, TRIXI[1]: False, TRIXI[2]: True}
    with open(P.LINK_CHAIN, "rb") as fh:
        sha = hashlib.sha256(fh.read()).hexdigest()
    lc = P.link_chain_provenance()
    assert lc["agrees"] and lc["as_built"] and lc["sha256"] == sha == P.LINK_CHAIN_SHA256
    assert all(v["in_record"] and v["record"] == v["hand"] for v in lc["hand_check"].values())


def test_link_chain_line_is_next_to_the_under_specified_line():
    md = P.render_md(P.build(PRE, us(TRIXI2), rows(set(XC))))
    lines = md.splitlines()
    i = next(k for k, x in enumerate(lines) if x.startswith("UNDER-SPECIFIED: "))
    assert lines[i + 1] == (
        "The link-chain record benchmark/claims_r7/LINK_CHAIN_R7.json was built on 2026-12-08, after the expected "
        "answer was known, by the commit whose subject starts \"R7 UNDER-SPECIFIED rule (PREREG_R7.md item 1), "
        f"decided from the link-chain record only\"; record sha256 {P.LINK_CHAIN_SHA256}. It agrees with the hand "
        "check in benchmark/claims_r6/DESIGN_FAMILY_CLAIMS.md section 4.3 on all three Trixi.jl claims (#0 and #1 "
        "not UNDER-SPECIFIED, #2 UNDER-SPECIFIED).")


def test_link_chain_line_reports_a_changed_record(tmp_path):
    # a record where #0 gets no docs-named member (so it would be UNDER-SPECIFIED): the line must say it disagrees
    doc = L.load()
    for r in doc["records"]:
        if r["claim"] == TRIXI[0]:
            r["docs_named_members"] = []
            r["reachable_examples"] = []
    path = tmp_path / "LINK_CHAIN_R7.json"
    path.write_text(json.dumps(doc))
    lc = P.link_chain_provenance(str(path))
    assert not lc["agrees"] and not lc["as_built"]
    line = P._link_chain_line(lc)
    assert "which is NOT the record as built" in line
    assert "It DISAGREES with the hand check" in line and "#0: record UNDER-SPECIFIED" in line


RULE_SUBJECT = ("R7 same stage operator tightened: two writers' stage operators agree only if they are in the same "
                "input file AND have equal non-empty function names AND overlapping line spans")


def test_rule_line_is_next_to_the_rhs_line_always():
    with open(P.RHS_RULE, "rb") as fh:
        sha = hashlib.sha256(fh.read()).hexdigest()
    assert P.RHS_RULE_SUBJECT == RULE_SUBJECT
    assert P.RHS_RULE == os.path.join(ROOT, "benchmark", "claims_r7", "rhs_r7.py")
    assert sha == P.RHS_RULE_SHA256          # rhs_r7.py changed: the committed report was decided under another file
    for moved in (set(), set(XC)):
        rep = P.build(PRE, us(TRIXI2), rows(moved))
        assert rep["no_injectable_rhs"]["rule"] == {"subject": RULE_SUBJECT, "sha256": sha, "as_decided": True}
        lines = P.render_md(rep).splitlines()
        i = next(k for k, x in enumerate(lines) if x.startswith("OUT OF DOMAIN, no injectable right-hand side:"))
        assert lines[i + 1] == (f"Decided under the rule of the commit whose subject starts \"{RULE_SUBJECT}\"; "
                                f"benchmark/claims_r7/rhs_r7.py sha256 {sha}.")


def test_rule_line_flags_a_changed_rhs_module(tmp_path):
    path = tmp_path / "rhs_r7.py"
    with open(P.RHS_RULE, "rb") as fh:
        path.write_bytes(fh.read() + b"\n# changed\n")
    rep = P.build(PRE, us(TRIXI2), rows(set(XC)), rhs_rule_path=str(path))
    assert rep["no_injectable_rhs"]["rule"]["as_decided"] is False
    line = next(x for x in P.render_md(rep).splitlines() if x.startswith("Decided under the rule"))
    assert line.endswith(", which is NOT the rhs_r7.py the committed outputs were decided with "
                         f"(sha256 {P.RHS_RULE_SHA256}).")


def test_stated_in_advance_sits_next_to_the_rhs_count():
    assert P.STATED_IN_ADVANCE == ADVANCE
    for moved in (set(), set(XC)):
        md = P.render_md(P.build(PRE, us(TRIXI2), rows(moved)))
        line = next(x for x in md.splitlines() if x.startswith("OUT OF DOMAIN, no injectable right-hand side:"))
        assert line.startswith(f"OUT OF DOMAIN, no injectable right-hand side: {len(moved)} ({LIMIT}; {SAME_OP}; "
                               f"{ADVANCE})")


# --- count chain: fail closed on records that do not fit (copies in tmp_path; the committed files are not touched)

def _real_rep():
    import make_reclass_r7 as M
    return P.build(P.baseline_ids(), L.classify_all(L.load()), M.decide_rows())


def test_chain_raises_if_moose20_were_among_the_23(tmp_path):
    base = json.load(open(P.BASELINE))
    m20 = next(c for c in base["reclassified_claims"] if c["claim"] == P.MOOSE20)
    base["claims"].append(m20)
    p = tmp_path / "REACH_BASELINE.json"
    p.write_text(json.dumps(base))
    try:
        P.count_chain(_real_rep(), baseline_path=str(p))
    except P.ChainError:
        return
    raise AssertionError("count_chain accepted moose#20 among the 23")


def test_chain_raises_without_the_licensing_entry(tmp_path):
    text = open(P.PREREG).read()
    for old in ("## 2026-12-08 Round 7: two evidence grades for compiled code",      # the 13 -> 12 entry is gone
                "The denominator moves from 23 to 15"):                             # item 3 no longer says 23 -> 15
        p = tmp_path / "PREREG_R7.md"
        p.write_text(text.replace(old, "## 2026-12-08 something else" if old.startswith("##") else "x"))
        try:
            P.count_chain(_real_rep(), prereg_path=str(p))
        except P.ChainError:
            continue
        raise AssertionError(f"count_chain ran without {old!r}")


def test_chain_raises_when_a_claim_of_the_15_has_no_status(tmp_path):
    r6 = json.load(open(P.R6_M3))
    for c in r6["claims"]:
        if c["claim"] == "CliMA/ClimaTimeSteppers.jl#79":
            c["reached"] = False
    p = tmp_path / "REPORT_R6_M3.json"
    p.write_text(json.dumps(r6))
    try:
        P.count_chain(_real_rep(), r6_path=str(p))
    except P.ChainError as e:
        assert "CliMA/ClimaTimeSteppers.jl#79" in str(e)
        return
    raise AssertionError("count_chain left a claim of the 15 without a status")


def test_chain_adds_up_catches_a_wrong_row():
    ch = P.count_chain(_real_rep())
    assert P.chain_adds_up(ch["rows"], ch["checks"])
    for i in range(len(ch["rows"])):
        bad = [dict(r, count=r["count"] + (k == i)) for k, r in enumerate(ch["rows"])]
        assert not P.chain_adds_up(bad, ch["checks"]), f"row {i} is in no check"


# ---------------------------------------------------------------- the UNDER-SPECIFIED why names each citation once

def test_why_once_drops_repeated_citations_only():
    rec = {"open_range": [
        {"file": "d.md", "line": 3, "match": "at least five", "where": "claim quote", "text": "x"},
        {"file": "d.md", "line": 3, "match": "at least five", "where": "cited line", "text": "- x"},
        {"file": "d.md", "line": 9, "match": "at least two", "where": "cited line", "text": "y"}]}
    d = L.under_specified(rec)
    assert d["class"] == L.UNDER_SPECIFIED
    assert d["why"].count("d.md:3 'at least five'") == 2          # the rule itself is unchanged
    once = P.why_once(d["why"])
    assert once == ("open range (d.md:3 'at least five'; d.md:9 'at least two'), no docs-named member, "
                    "no reachable example names the data")
    assert P.why_once(once) == once
    assert P.why_once("the docs name a member: a:1; a:1") == "the docs name a member: a:1; a:1"


def test_committed_report_prints_the_trixi_quote_once():
    with open(os.path.join(os.path.dirname(P.__file__), "REPORT_RECLASS_R7.md")) as fh:
        line = next(x for x in fh if x.startswith("UNDER-SPECIFIED:"))
    assert "trixi-framework/Trixi.jl#2" in line
    assert line.count("docs/src/time_integration.md:220 'at least five'") == 1
