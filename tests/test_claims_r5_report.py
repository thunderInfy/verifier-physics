"""Round 5 report skeleton (benchmark/claims_r5/report_r5.py; ARTIFACT_PREREG.md s15 15.A6, 15.B5, 15.B6, ANSWERS
Q1, Q2, Q8-Q10, Q13, Q14, P1', control configurations; s14 errata 1-3). Synthetic writers, synthetic checker
results; no claim file, adapter or probe."""
import json
import os
import re
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "benchmark", "claims_r5"))

import claims_v0 as C  # noqa: E402
import report_r5 as RP  # noqa: E402
import resolve as RS  # noqa: E402
import verdict_r5 as V  # noqa: E402
from synthetic import claim_obj  # noqa: E402


def cl(repo, **over):
    return C.parse_claim(0, claim_obj(repo=repo, **over))


def exact(p, al=False):
    return V.Order(p, al, True, f"synthetic 1..{p} VERIFIED")


def within(p, al=False):
    return V.Order(p, al, False, f"synthetic 1..{p} COMPUTED-WITHIN-BOUND")


def acc(a, n, **kw):
    kw.setdefault("table_exact", True)
    kw.setdefault("old_state_exact", True)
    return V.CheckerResult("ACCEPTED", a, n, contract_observed="STATE", **kw)


PYG_LIKE = acc(exact(3), exact(1))


def scenario(pyg_td=("unstated", "non-autonomous"), pyg_result=PYG_LIKE):
    pyg = [cl(RP.PYGIMLI, function="RungeKutta", scheme="RungeKutta order 3", order=3, time_dependence=td)
           for td in pyg_td]
    cts = [cl(RP.CTS, function=f"F{i}", scheme=f"Method{i}", order=3) for i in range(5)] + \
          [cl(RP.CTS, function="SSPRK33()", scheme="SSPRK33", order=None)]
    trixi = [cl(RP.TRIXI, function=f"T{i}", scheme=f"Scheme{i}", order=2) for i in range(3)] + \
            [cl(RP.TRIXI, function=f"S{i}", scheme="SSPRK22", order=None) for i in range(3)]
    jutul = [cl(RP.JUTUL, function=f"J{i}", scheme=f"Backward{i}", order=1, method_class="implicit")
             for i in range(3)] + [cl(RP.JUTUL, function="E", scheme="Explicit", order=1)]
    flexi = [cl("flexi-framework/flexi", function="TimeDisc", scheme="LSERKW2", order=4,
                method_class="low_storage_rk")]
    cs = [cl(RP.CODE_SATURNE, function="cs_time_step", scheme="Euler", order=1)]
    repos = [{"repo": RP.PYGIMLI, "writer_a": pyg[:1], "writer_b": pyg[1:]},
             {"repo": RP.CTS, "writer_a": cts, "writer_b": cts[:3]},
             {"repo": RP.TRIXI, "writer_a": None, "writer_b": trixi},
             {"repo": RP.JUTUL, "writer_a": jutul, "writer_b": jutul},
             {"repo": "flexi-framework/flexi", "writer_a": flexi, "writer_b": flexi},
             {"repo": RP.CODE_SATURNE, "writer_a": cs, "writer_b": cs}]
    outcomes = {RP.claim_key(RP.PYGIMLI, 0): {"reached": True, "map": "pyg-map", "config": RP.O3_CONFIG,
                                              "result": pyg_result},
                RP.claim_key(RP.CODE_SATURNE, 0): {"reached": False, "cause": "NOT REACHED (resolution)"},
                RP.claim_key(RP.JUTUL, 3): {"reached": True, "map": "jutul-map", "config": "j",
                                            "result": V.CheckerResult("UNKNOWN", cause="no fixed-dt entry")}}
    for i in range(6):
        outcomes[RP.claim_key(RP.CTS, i)] = {"reached": True, "map": f"cts{i}", "config": f"cts{i}",
                                             "result": acc(within(3), within(3), table_exact=False)}
    for i in range(6):
        outcomes[RP.claim_key(RP.TRIXI, i)] = {"reached": True, "map": "trixi-ssp", "config": f"t{i}",
                                               "result": acc(exact(2), exact(2),
                                                             explicit_as_run=(i == 0))}
    return repos, outcomes


def build(**kw):
    repos, outcomes = scenario(**{k: kw.pop(k) for k in ("pyg_td", "pyg_result") if k in kw})
    return RP.build(repos, outcomes, **kw)


def test_per_repo_blocks_and_strata():
    rep = build(negative_ids={"Trixi SSP": "trixi-ssp"})
    b = {x["repo"]: x for x in rep["repos"]}
    cts = b[RP.CTS]
    assert cts["agreement"]["k"] == 3 and cts["agreement"]["n"] == 6 and cts["agreement"]["wilson95"]
    assert cts["claims"] == {"n": 6, "via_list": 1, "not_via_list": 5}
    assert cts["in_domain"]["reached"]["n"] == 6 and cts["in_domain"]["not_reached"]["n"] == 0
    assert cts["verdicts"][RS.ORDER_VIA_LIST]["n"] == 1 and cts["verdicts"][RS.ORDER_STATED]["n"] == 5
    assert cts["verdicts"][RS.ORDER_STATED]["map_accepted_table_exact"] == 0
    assert cts["verdicts"][RS.ORDER_STATED]["map_accepted_old_state_exact"] == 5
    assert b[RP.TRIXI]["status"] == RS.SINGLE_WRITER_REPO and b[RP.TRIXI]["agreement"] is None
    j = b[RP.JUTUL]
    assert j["out_of_domain"]["by_reason"]["implicit"]["n"] == 3 and j["in_domain"]["n"] == 1
    assert j["verdicts"][RS.ORDER_STATED]["UNKNOWN"] == 1 and j["verdicts"][RS.ORDER_STATED]["classes"] == {
        k: 0 for k in V.CLASSES}
    assert b["flexi-framework/flexi"]["out_of_domain"]["by_reason"]["compiled"]["n"] == 1
    # Q8: IN DOMAIN once, reached + NOT REACHED = IN DOMAIN
    for x in rep["repos"]:
        ind = x["in_domain"]
        assert ind["reached"]["n"] + ind["not_reached"]["n"] == ind["n"]
        assert ind["n"] + x["out_of_domain"]["n"] == x["claims"]["n"]


def test_missing_outcome_for_in_domain_claim_refused():
    repos, outcomes = scenario()
    del outcomes[RP.claim_key(RP.CODE_SATURNE, 0)]
    with pytest.raises(KeyError):
        RP.build(repos, outcomes)


def test_predictions():
    rep = build(names_o3_stepper=lambda c: "RungeKutta" in c.scheme)
    p = rep["predictions"]
    p1 = {r["repo"]: r["status"] for r in p["P1'"]["per_repo"]}
    assert p1 == {"flexi-framework/flexi": "MET", RP.CODE_SATURNE: "MISSED"} and p["P1'"]["status"] == "MISSED"
    assert p["P1'"]["note"] == RP.REPOS_VS_P1
    assert p["P2"]["status"] == "MET"
    assert p["P3"]["status"] == "MET"
    assert p["P4"]["status"] == "MISSED" and p["P4"]["with_list_fill"] == "met"
    assert p["P4"]["per_repo"][RP.TRIXI] == {"without_list": 3, "with_list": 6}
    # agreements: pyGIMLi 0, CTS 0.5, Jutul 1, flexi 1, code_saturne 1 (Trixi single-writer: no figure) -> 2 of 5
    assert p["P5"]["status"] == "MISSED" and (p["P5"]["below_0_8"]["k"], p["P5"]["below_0_8"]["n"]) == (2, 5)
    blocks = [{"agreement": RP.rate(k, 4)} for k in (4, 3, 1, 0)]
    assert RP.p5(blocks)["status"] == "MET"   # 0.75 and 0.25 and 0 below 0.8 -> 3 of 4
    assert build()["predictions"]["P3"]["status"].startswith("not evaluated")


def test_p3_only_via_list_is_missed():
    repos, outcomes = scenario()
    via = cl(RP.PYGIMLI, function="RungeKutta", scheme="SSPRK33", order=None)
    repos[0] = {"repo": RP.PYGIMLI, "writer_a": [via], "writer_b": [via]}
    outcomes[RP.claim_key(RP.PYGIMLI, 0)]["result"] = acc(exact(3), exact(3))
    rep = RP.build(repos, outcomes, names_o3_stepper=lambda c: True)
    assert rep["predictions"]["P3"] == {"status": "MISSED", "note": "P3 met only via closed list"}


def test_positive_control_reached_candidate_no_stop():
    rep = build()
    pos = rep["controls"]["positive"]
    assert not rep["stop"] and pos["docs"][0]["status"].startswith("CANDIDATE ORDER-BELOW")


def test_positive_control_reached_not_candidate_is_stop():
    rep = build(pyg_result=acc(exact(3), exact(3)))
    assert rep["stop"] == ["positive control"]


def test_q2_autonomous_docs_claim_runs_founder_control():
    rep = build(pyg_td=("autonomous", "autonomous"))
    pos = rep["controls"]["positive"]
    assert not pos["stop"] and pos["founder_needed"] and "to run once" in pos["founder_status"]
    good = V.verdict(RP.control_claim(), PYG_LIKE)
    assert good.verdict == V.CANDIDATE and good.classes == (V.ORDER_BELOW,)
    assert not build(pyg_td=("autonomous", "autonomous"), founder_verdict=good)["stop"]
    bad = V.verdict(RP.control_claim(), acc(exact(3), exact(3)))
    assert build(pyg_td=("autonomous", "autonomous"), founder_verdict=bad)["stop"] == ["positive control"]


def test_q1_not_reached_founder_control():
    pos = RP.positive_control([], None)
    assert pos["docs_status"].startswith("NOT REACHED") and pos["founder_needed"] and not pos["stop"]
    bad = V.verdict(RP.control_claim(), V.CheckerResult("UNKNOWN", cause="crash"))
    assert RP.positive_control([], bad)["stop"]


def test_control_claim_template():
    d = json.load(open(RP.CONTROL_FILE))
    assert d["label"] == "control claim, not docs-derived" and d["outside_every_rate"] is True
    c = RP.control_claim()
    assert (c.order, c.time_dependence, c.provenance) == (3, "non-autonomous", RP.CONTROL_LABEL)
    assert RS.list_names(c.scheme) == []     # no closed-list name: no tableau comparison from the control claim


def test_negative_controls_and_cts_configs():
    rep = build(negative_ids={"Trixi SSP": "trixi-ssp"},
                cts_controls={"SSP333": acc(exact(3), exact(3)), "ARK2GKC": V.CheckerResult("UNKNOWN", cause="x")})
    neg = {r["control"]: r for r in rep["controls"]["negative"]}
    assert neg["Trixi SSP"]["status"] == "no ORDER-BELOW, as expected"
    assert neg["moose"]["status"] == "not named"         # Q14
    cts = {r["config"]: r["status"] for r in rep["controls"]["cts_configurations"]}
    assert cts["SSP333"].startswith("ACCEPTED") and "not STOP" in cts["ARK2GKC"] and not rep["stop"]


def test_negative_control_map_equal_config_counted_once():
    # CTS claim 0: map id == config id ("cts0"), ORDER-BELOW (stated 3, measured 2)
    repos, outcomes = scenario()
    k = RP.claim_key(RP.CTS, 0)
    outcomes[k] = {**outcomes[k], "result": acc(exact(2), exact(2))}
    assert outcomes[k]["map"] == outcomes[k]["config"] == "cts0"
    neg = {r["control"]: r for r in RP.build(repos, outcomes, negative_ids={"CTS step_u!": "cts0"})[
        "controls"]["negative"]}
    assert neg["CTS step_u!"]["claims"] == 1
    assert neg["CTS step_u!"]["status"].startswith("ORDER-BELOW on 1 claim(s)")


def test_positive_control_map_equal_config_one_docs_row():
    repos, outcomes = scenario()
    k = RP.claim_key(RP.PYGIMLI, 0)
    outcomes[k] = {**outcomes[k], "map": RP.O3_CONFIG}
    pos = RP.build(repos, outcomes)["controls"]["positive"]
    assert len(pos["docs"]) == 1 and pos["docs"][0]["status"].startswith("CANDIDATE ORDER-BELOW")


def test_distinct_map_and_config_ids_both_filed():
    repos, outcomes = scenario()
    k = RP.claim_key(RP.CTS, 0)
    outcomes[k] = {**outcomes[k], "map": "cts-map", "config": "cts-config", "result": acc(exact(2), exact(2))}
    rep = RP.build(repos, outcomes, negative_ids={"CTS step_u!": "cts-map", "Trixi 2N": "cts-config"})
    neg = {r["control"]: r for r in rep["controls"]["negative"]}
    for lab in ("CTS step_u!", "Trixi 2N"):
        assert neg[lab]["claims"] == 1 and neg[lab]["status"].startswith("ORDER-BELOW on 1 claim(s)")
    # Trixi: shared map id across 6 claims, distinct config ids
    rep = build(negative_ids={"Trixi SSP": "trixi-ssp", "Trixi 2N": "t0"})
    neg = {r["control"]: r for r in rep["controls"]["negative"]}
    assert neg["Trixi SSP"]["claims"] == 6 and neg["Trixi 2N"]["claims"] == 1
    # positive control: map id distinct from O3_CONFIG -> still one docs row
    assert len(rep["controls"]["positive"]["docs"]) == 1


def test_gate_difference_is_stop():
    assert "13.5 gate" in build(gate_differences=["python mutant x"])["stop"][0]


def test_pygimli_excluded_and_coverage():
    rep = build()
    cov = rep["coverage"]
    assert cov["all_26_headline"]["n"] == rep["totals"]["all"]["claims"]
    assert cov["all_excluding_pygimli"]["n"] == rep["totals"]["excluding_pygimli"]["claims"] == \
        rep["totals"]["all"]["claims"] - 1
    assert cov["in_scope_19_second"]["n"] == rep["totals"]["all"]["claims"] - 1     # flexi is compiled-only


def test_markdown_wording():
    md = RP.render_md(build(negative_ids={"Trixi SSP": "trixi-ssp"}))
    # errata 1: no WITHIN-BOUND order is called certified, anywhere
    for line in md.splitlines():
        if re.search(r"WITHIN-BOUND|within the rounding bound|within bound", line, re.I):
            assert not re.search(r"(?<!not )certified", line), line
    # errata 3: the J = 0 / no-implicit-part map is named only so
    assert V.EXPLICIT_AS_RUN in md
    t0 = [ln for ln in md.splitlines() if RP.claim_key(RP.TRIXI, 0) in ln][0]
    assert "SSPRK22" not in t0 and "Scheme0" not in t0
    # every proportion carries n and a Wilson interval
    for m in re.finditer(r"\d+/\d+ = [0-9.]+", md):
        assert md[m.end():m.end() + 14] == " (Wilson 95% [", md[m.start():m.end() + 20]
    assert md.count("order via closed list") > 10
    assert RP.REPOS_VS_P1 in md and "excluding pyGIMLi" in md
    assert "two-name" not in md


def test_markdown_json_serialisable():
    rep = build()
    json.dumps({k: v for k, v in rep.items()})


# ------------------------------------------------------------------ s15 ADAPTER RULES

def _dc_scenario():
    """CTS claims 0 and 1 reached under a DEFAULT-CONFIG adapter: 0 agrees, 1 disagrees (ORDER-BELOW)."""
    repos, outcomes = scenario()
    k0, k1 = RP.claim_key(RP.CTS, 0), RP.claim_key(RP.CTS, 1)
    outcomes[k0] = {**outcomes[k0], "result": acc(exact(3), exact(3)), "default_config": True}
    outcomes[k1] = {**outcomes[k1], "result": acc(exact(2), exact(2)), "default_config": True}
    return repos, outcomes, k0, k1


def test_default_config_counted_apart_and_not_candidate():
    repos, outcomes, k0, k1 = _dc_scenario()
    rep = RP.build(repos, outcomes)
    cts = {b["repo"]: b for b in rep["repos"]}[RP.CTS]
    st = cts["verdicts"][RS.ORDER_STATED]
    assert st["default_config"] == {"n": 2, "agree": 1, "unchecked": 1,
                                    "unchecked_classes": {V.ORDER_BELOW: 1, V.TABLEAU_MISMATCH: 0},
                                    "hand_checked_candidate": 0, "other": 0}
    assert st["CANDIDATE"] == 0 and st["classes"][V.ORDER_BELOW] == 0 and st["candidate_rate"]["k"] == 0
    assert st["ACCEPTED"] == 4 and st["INCONCLUSIVE"] == 1
    row = [r for r in cts["rows"] if r["key"] == k1][0]
    assert row["dc_unchecked"] and row["verdict"] == V.INCONCLUSIVE
    md = RP.render_md(rep)
    assert V.DC_UNCHECKED in md and "DEFAULT-CONFIG (counted apart) 2" in md


def test_default_config_hand_check_record_makes_candidate():
    repos, outcomes, k0, k1 = _dc_scenario()
    st = {b["repo"]: b for b in RP.build(repos, outcomes, hand_checked=[k1])["repos"]}[RP.CTS]["verdicts"][
        RS.ORDER_STATED]
    assert st["CANDIDATE"] == 1 and st["classes"][V.ORDER_BELOW] == 1
    assert st["default_config"]["hand_checked_candidate"] == 1 and st["default_config"]["unchecked"] == 0
    # a hand-check record must name a DEFAULT-CONFIG disagreement
    with pytest.raises(ValueError, match="not a DEFAULT-CONFIG disagreement"):
        RP.build(repos, outcomes, hand_checked=[k0])
    with pytest.raises(ValueError, match="no stage B outcome"):
        RP.build(repos, outcomes, hand_checked=["nobody/none#0"])


def test_default_config_positive_control_waits_for_hand_check():
    repos, outcomes = scenario()
    k = RP.claim_key(RP.PYGIMLI, 0)
    outcomes[k] = {**outcomes[k], "default_config": True}
    pos = RP.build(repos, outcomes)["controls"]["positive"]
    assert not pos["stop"] and pos["pending_hand_check"] and pos["docs"][0]["status"].startswith(V.DC_UNCHECKED)
    pos = RP.build(repos, outcomes, hand_checked=[k])["controls"]["positive"]
    assert not pos["stop"] and pos["docs"][0]["status"].startswith("CANDIDATE ORDER-BELOW")


def test_default_config_order_below_on_negative_control_is_traced():
    """An unchecked DEFAULT-CONFIG ORDER-BELOW is INCONCLUSIVE, not CANDIDATE, but on a negative control it is still
    traced before anything else is reported (15.B5 NEGATIVE)."""
    repos, outcomes, k0, k1 = _dc_scenario()
    outcomes[k1] = {**outcomes[k1], "config": "cts1-default"}   # map id != config id (per_map files under both)
    rep = RP.build(repos, outcomes, negative_ids={"CTS step_u!": outcomes[k1]["map"]})
    neg = {r["control"]: r for r in rep["controls"]["negative"]}["CTS step_u!"]
    assert neg["trace_first"] and neg["status"].startswith("ORDER-BELOW on 1 claim(s)")


def test_excluded_dir_counts_and_cause_apart():
    repos, outcomes = scenario()
    outcomes[RP.claim_key(RP.CODE_SATURNE, 0)] = {"reached": False, "cause": "NOT REACHED (excluded_dir)"}
    rep = RP.build(repos, outcomes, excluded_counts={RP.TRIXI: {"outside": 46, "in_scope": 205}})
    b = {x["repo"]: x for x in rep["repos"]}
    assert b[RP.TRIXI]["excluded_dir_candidates"] == {"outside": 46, "in_scope": 205}
    assert b[RP.CTS]["excluded_dir_candidates"] is None
    assert b[RP.CODE_SATURNE]["in_domain"]["not_reached_causes"] == {"NOT REACHED (excluded_dir)": 1}
    md = RP.render_md(rep)
    assert "population candidates inside excluded directories: 46 of 205" in md


def test_report_rows_and_counts_equal_verdict_r5():
    """report_r5 is presentation only (STAGE A INPUTS line (f)): every verdict, class and count it reports equals
    what verdict_r5.verdict gives on the same resolved claim and checker result, recomputed here without report_r5."""
    import domain as D
    repos, outcomes = scenario()
    rep = RP.build(repos, outcomes)
    classes = D.repo_classes()
    for e, blk in zip(repos, rep["repos"]):
        rr = RS.resolve_repo(e["repo"], e.get("writer_a"), e.get("writer_b"))
        expect = {}
        for i, c in enumerate(rr.claims):
            o = outcomes.get(RP.claim_key(rr.repo, i))
            if (D.classify(c, classes[rr.repo]).status == D.IN_DOMAIN and c.order is not None
                    and o is not None and o["reached"]):
                expect[RP.claim_key(rr.repo, i)] = (c.order_source, V.verdict(c, o["result"]))
        got = {r["key"]: r for r in blk["rows"]}
        assert set(got) == set(expect), rr.repo
        for k, (src, v) in expect.items():
            assert (got[k]["order_source"], got[k]["verdict"], tuple(got[k]["classes"])) == \
                (src, v.verdict, tuple(v.classes)), k
            assert got[k]["lines"] == V.render(v), k
        for src in (RS.ORDER_STATED, RS.ORDER_VIA_LIST):
            vs = [v for s, v in expect.values() if s == src]
            row = blk["verdicts"][src]
            assert row["n"] == len(vs)
            assert {k: row[k] for k in RP.VERDICTS} == {k: sum(v.verdict == k for v in vs) for k in RP.VERDICTS}
            assert row["classes"] == {k: sum(k in v.classes for v in vs) for k in V.CLASSES}
    assert sum(len(blk["rows"]) for blk in rep["repos"]) >= 10
