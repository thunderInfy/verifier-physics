"""Round 4 report rules (benchmark/ARTIFACT_PREREG.md s14, R4-(i)), benchmark/stepmap/report_r4.py.

The cases the s14 line lists, replayed from the committed round-3 run state (benchmark/stepmap/out/harvest_run/):
C1 INCONCLUSIVE, C2 not a CANDIDATE, C3/C4 not claim CANDIDATEs, the pyGIMLi order=3 stage-time finding under every
claim; synthetic maps that must still be CANDIDATEs; bounds 30 / 16; the 13.5 gate under C unchanged; plus (f) the
trace list on a synthetic run with an R0-adapter CANDIDATE, and the round-3 code path byte-identical."""
import copy
import filecmp
import hashlib
import importlib.util
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SM = os.path.join(ROOT, "benchmark", "stepmap")
RUN = os.path.join(SM, "out", "harvest_run")
PYG = "gimli-org/pyGIMLi:pygimli/solver/solver.py:2763:RungeKutta.step"
CTS = "CliMA/ClimaTimeSteppers.jl:src/solvers/lsrk.jl:56:step_u!"
O3 = "pyGIMLi RungeKutta.step order=3"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod          # dataclasses look their module up in sys.modules
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def R():
    sys.path.insert(0, SM)
    return _load("report_r4_t", os.path.join(SM, "report_r4.py"))


@pytest.fixture(scope="module")
def state():
    return json.load(open(os.path.join(RUN, "state.json")))


def _lines(R, state, mid, config):
    return [ln for ln in R.lines_of(state["maps"][mid]) if ln["config"] == config]


def _cands(lines):
    return [ln for ln in lines if ln["status"] == "CANDIDATE"]


# ---------------------------------------------------------------- C1-C4 replayed

def test_c1_lsrk144_is_inconclusive_checker_refusal(R, state):
    cfg = "ClimaTimeSteppers step_u! LSRK144NiegemannDiehlBusch"
    ls = _lines(R, state, CTS, cfg)
    assert _cands(ls) == []
    claim = [ln for ln in ls if ln["kind"] == "CLAIM"]
    assert len(claim) == 1 and claim[0]["status"] == "INCONCLUSIVE"
    assert "checker refusal" in claim[0]["text"] and "14 stages" in claim[0]["text"]
    c = next(c for c in state["maps"][CTS]["configs"] if c["config"] == cfg)
    v = R.profile_value(c, "autonomous")
    assert isinstance(v, R.Inconclusive)          # never a number (round 3 read it as order 0)


def test_c2_pygimli_order5_not_candidate_claim_retranslated(R, state):
    cfg = "pyGIMLi RungeKutta.step order=5"
    cl = R.claim_of(cfg)
    assert isinstance(cl, R.StatedClaim) and cl.order == 4 and cl.cite.endswith("solver.py:2798")
    assert "rk4" in cl.text
    ls = _lines(R, state, PYG, cfg)
    assert _cands(ls) == []
    assert [ln["status"] for ln in ls if ln["kind"] == "CLAIM"] == ["MET"]


@pytest.mark.parametrize("prob", ["forced", "riccati"])      # C3, C4
def test_c3_c4_layers_agree_at_order_1_nonautonomous(R, state, prob):
    ls = _lines(R, state, PYG, O3)
    lay = [ln for ln in ls if ln["kind"] == "LAYERS" and ln["text"].startswith(prob + ":")]
    assert len(lay) == 1 and lay[0]["status"] == "MET"
    assert not any(ln["kind"] in ("CLAIM", "LAYERS") for ln in _cands(ls))
    c = next(c for c in state["maps"][PYG]["configs"] if c["config"] == O3)
    na = R.nonautonomous_value(c)
    assert isinstance(na, R.Certified) and na.order == 1 and not na.at_least
    l2 = R.layer2_value(c["layer2"][prob])
    assert isinstance(l2, R.Measured) and l2.order == 1


def _stage_time_finding(ls):
    return [ln for ln in _cands(ls) if ln["kind"] == "AUTONOMOUS-VS-NONAUTONOMOUS"
            and "non-autonomous order 1" in ln["text"] and "autonomous order 3" in ln["text"]
            and "rows [2, 3]" in ln["text"]]


@pytest.mark.parametrize("claim", ["round4", "no stated claim", "stated 3", "stated 1"])
def test_pygimli_order3_stage_time_finding_whatever_the_claim(R, state, monkeypatch, claim):
    repo = R.CLAIMS_R4[O3][0]
    alt = {"round4": R.CLAIMS_R4[O3][1], "no stated claim": R.NoStatedClaim("test"),
           "stated 3": R.StatedClaim(3, "test:1", "order 3"), "stated 1": R.StatedClaim(1, "test:1", "order 1")}
    monkeypatch.setitem(R.CLAIMS_R4, O3, (repo, alt[claim]))
    assert len(_stage_time_finding(_lines(R, state, PYG, O3))) == 1


def test_pygimli_order3_has_no_stated_claim_in_round4(R):
    assert isinstance(R.claim_of(O3), R.NoStatedClaim)


# ---------------------------------------------------------------- the rules cannot pass by never flagging

def _synthetic_cfg(config, labels, layer2=None, stage_times=None, ext=None):
    c = {"config": config, "verdict": "ACCEPTED", "flag": None, "c": ["0"],
         "rk_round2": {"table_kind": "COMPUTED",
                       "orders": {str(p): {"autonomous": a, "nonautonomous": a} for p, a in enumerate(labels, 1)},
                       "stage_times": stage_times or ["CONSISTENT"]},
         "layer2": layer2 or {"status": "not run", "detail": "synthetic"}}
    if ext is not None:
        c["rk_round2"]["nonautonomous_exact_order"] = ext
        c["rk_round2"]["nonautonomous_within_bound_order"] = ext
    return c


def _l2(p):
    return {"order": float(p), "spread": 0.01,
            "verdict_by_p": {str(q): ("CONSISTENT" if q == p else "INCONCLUSIVE") for q in range(1, 5)}}


def test_synthetic_certified_order_below_stated_claim_is_candidate(R, monkeypatch):
    monkeypatch.setitem(R.CLAIMS_R4, "syn A", ("syn/repo", R.StatedClaim(4, "syn.py:1", "order 4")))
    c = _synthetic_cfg("syn A", ["VERIFIED", "VERIFIED", "COMPUTED-OUTSIDE-BOUND", "COMPUTED-OUTSIDE-BOUND"])
    ls = R.lines_of({"id": "syn", "configs": [c]})
    cl = [ln for ln in ls if ln["kind"] == "CLAIM"]
    assert len(cl) == 1 and cl[0]["status"] == "CANDIDATE" and "certified order 2" in cl[0]["text"]


def test_synthetic_claim_above_decided_range_with_certified_failure_is_candidate(R, monkeypatch):
    # order 2 certified to fail: every order above fails too, so a claim of 5 is contradicted by a certified value
    monkeypatch.setitem(R.CLAIMS_R4, "syn A5", ("syn/repo", R.StatedClaim(5, "syn.py:1", "order 5")))
    c = _synthetic_cfg("syn A5", ["VERIFIED", "REFUTED", "REFUTED", "REFUTED"])
    cl = [ln for ln in R.lines_of({"id": "syn", "configs": [c]}) if ln["kind"] == "CLAIM"]
    assert [ln["status"] for ln in cl] == ["CANDIDATE"]


def test_synthetic_claim_above_decided_range_without_failure_is_inconclusive(R, monkeypatch):
    monkeypatch.setitem(R.CLAIMS_R4, "syn A6", ("syn/repo", R.StatedClaim(5, "syn.py:1", "order 5")))
    c = _synthetic_cfg("syn A6", ["VERIFIED"] * 4)
    cl = [ln for ln in R.lines_of({"id": "syn", "configs": [c]}) if ln["kind"] == "CLAIM"]
    assert [ln["status"] for ln in cl] == ["INCONCLUSIVE"]


def test_synthetic_contradicting_layers_is_candidate(R):
    c = _synthetic_cfg("syn B", ["VERIFIED", "VERIFIED", "COMPUTED-OUTSIDE-BOUND", "COMPUTED-OUTSIDE-BOUND"],
                       layer2={"decay": _l2(1)}, ext=2)
    ls = R.lines_of({"id": "syn", "configs": [c]})          # no stated claim: (e) still flags it
    lay = [ln for ln in ls if ln["kind"] == "LAYERS"]
    assert len(lay) == 1 and lay[0]["status"] == "CANDIDATE"


def test_absence_is_never_a_number(R):
    # a NOT-CERTIFIED column at order 1 and a missing profile are INCONCLUSIVE, never order 0
    c = _synthetic_cfg("syn C", ["NOT-CERTIFIED"] * 4)
    assert isinstance(R.profile_value(c, "autonomous"), R.Inconclusive)
    assert isinstance(R.profile_value({"config": "x"}, "autonomous"), R.Inconclusive)
    assert isinstance(R.layer2_value({"order": 2.5, "verdict_by_p": {"2": "INCONCLUSIVE"}}), R.Inconclusive)


# ---------------------------------------------------------------- (c) counts, (d) bounds

def test_moved_to_no_stated_claim_per_repository(R):
    m = R.moved_to_no_stated_claim()
    # pyGIMLi order=1 is stated (1) under the s14 R4-(i) DATA line ('explicit Euler'); order=3 and the moose tables
    # still have no stated claim
    assert {k: len(v) for k, v in m.items()} == {"gimli-org/pyGIMLi": 1, "idaholab/moose": 3}
    assert m["gimli-org/pyGIMLi"] == [O3]


# ---------------------------------------------------------------- (c) standard method names (s14 R4-(i) DATA)

def test_standard_method_names_are_the_prereg_list(R):
    line = [ln for ln in open(os.path.join(ROOT, "benchmark", "ARTIFACT_PREREG.md"), encoding="utf-8")
            if ln.startswith("- 2026-12-05 R4-(i) DATA: standard method names")]
    assert len(line) == 1
    # the whole list, in order, exactly as the line gives it (so no name is added or dropped)
    listed = "; ".join(f"order {p}: " + ", ".join(f"'{n}'" for n in names)
                       for p, names in sorted(R.STANDARD_METHOD_NAMES.items()))
    assert "result exists: " + listed + ". Left out as ambiguous" in line[0]


def test_pygimli_order1_is_stated_1_by_explicit_euler(R):
    cl = R.claim_of("pyGIMLi RungeKutta.step order=1")
    assert isinstance(cl, R.StatedClaim) and cl.order == 1 and cl.cite.endswith("solver.py:2769")
    assert R.method_names(cl.text) == [("explicit Euler", 1)]


@pytest.mark.parametrize("text,orders", [
    ("# explicit Euler", [1]), ("Forward_Euler", [1]), ("explicit-euler step", [1]), ("SSPRK11", [1]),
    ("Heun's method", [2]), ("the explicit midpoint rule", [2]), ("ssprk22", [2]), ("ssprk-33", []),
    ("# classical 4 step Runge-Kutta rk4", [4]), ("# low storage Version of rk4", [4]), ("Classical RK4", [4]),
    ("classical runge_kutta", [4]), ("SSPRK104", [4]),
    # not listed, ambiguous, or not whole tokens
    ("Heun", []), ("heun scheme", []), ("Ralston", []), ("Ralston's method", []), ("Euler", []),
    ("implicit Euler", []), ("4 step", []), ("5 stages", []), ("classical 4 step Runge-Kutta", []),
    ("rk4a", []), ("lsrk4", []), ("SSPRK", []), ("SSPRK1", []), ("SSPRK1104", []), ("explicitEuler", []),
])
def test_method_names_matching_rule(R, text, orders):
    assert sorted({p for _, p in R.method_names(text)}) == orders


@pytest.mark.parametrize("role", ["test", "gold-value script", "example", "documentation"])
def test_listed_name_outside_the_code_that_runs_is_no_claim(R, role):
    for kind, text in (("identifier", "ssprk11"), ("comment", "# classical RK4"), ("docstring", "Forward Euler")):
        assert R.name_claim([(role, kind, "x.py:1", text)]) is None
    # the same text on the code that runs is a claim
    assert R.name_claim([("branch taken", "comment", "x.py:1", "# classical RK4")]).order == 4


def test_heun_ralston_euler_four_step_alone_make_no_claim(R):
    for text in ("Heun", "Ralston", "Euler", "4 step"):
        for role in R.RUNNING_CODE:
            assert R.name_claim([(role, "comment", "x.py:1", "# " + text)]) is None, (role, text)


def test_name_sites_agree_with_the_claims_table(R):
    # every pyGIMLi and moose configuration is re-derived by the name rule plus the existing (c) rules: where the
    # rule finds a listed name the table states that order at that cite; where it finds none, the table has no
    # stated claim (no other stated order exists on these sources)
    assert set(R.NAME_SITES) == {c for c in R.CLAIMS_R4 if c.startswith(("pyGIMLi", "moose"))}
    for cfg, sites in R.NAME_SITES.items():
        got, cl = R.name_claim(sites), R.claim_of(cfg)
        if got is None:
            assert isinstance(cl, R.NoStatedClaim), cfg
        else:
            assert (cl.order, cl.cite, cl.text) == (got.order, got.cite, got.text), cfg
    for s in (1, 2, 3):
        cfg = f"moose SSPRK.solveStep ssprk{s}{s}"
        assert isinstance(R.claim_of(cfg), R.NoStatedClaim)
        assert any(role == "gold-value script" and R.method_names(t) for role, _, _, t in R.NAME_SITES[cfg])


def test_every_round3_claim_has_a_round4_decision_with_a_cite(R):
    H = R.H
    assert set(H.CLAIMS) <= set(R.CLAIMS_R4)
    for cfg, (_, cl) in R.CLAIMS_R4.items():
        if isinstance(cl, R.StatedClaim):
            assert ":" in cl.cite and cl.cite.rsplit(":", 1)[1].isdigit(), cfg


def test_step_map_bounds_30_direct_16_delegate(R, state):
    maps = list(state["maps"].values())
    pf = R.H.population_finding({s: [r["id"] for r in maps if r["stratum"] == s] for s in ("DIRECT", "DELEGATE")})
    b = R.step_map_bounds(pf)
    assert (b["DIRECT"]["at_most"], b["DELEGATE"]["at_most"]) == (30, 16)


# ---------------------------------------------------------------- (f) the trace list

def test_trace_list_includes_r0_adapter_candidate(R, state, tmp_path, monkeypatch):
    syn = copy.deepcopy(state["maps"][PYG])                  # an R0 adapter map
    assert syn["adapter_rule"] == "R0" and not syn.get("adapter_mediated")
    syn["id"] = "syn/repo:x.py:1:step"
    syn["configs"] = [_synthetic_cfg("syn D", ["VERIFIED", "COMPUTED-OUTSIDE-BOUND", "COMPUTED-OUTSIDE-BOUND",
                                               "COMPUTED-OUTSIDE-BOUND"])]
    monkeypatch.setitem(R.CLAIMS_R4, "syn D", ("syn/repo", R.StatedClaim(3, "x.py:1", "third order")))
    st = copy.deepcopy(state)
    st["maps"][syn["id"]] = syn
    run = tmp_path / "run"
    run.mkdir()
    (run / "state.json").write_text(json.dumps(st))
    monkeypatch.setattr(R.H, "population_finding", lambda ids: {
        s: {"maps": len(v), "adapter": 0, "not a step map": 0} for s, v in ids.items()})
    R.report(str(run), str(tmp_path / "out"))
    tl = json.load(open(tmp_path / "out" / "trace_list.json"))["items"]
    hit = [it for it in tl if it["config"] == "syn D"]
    assert len(hit) == 1 and hit[0]["adapter_rule"] == "R0" and hit[0]["kind"] == "CLAIM"
    assert hit[0]["report_code_path"] == "report_r4.compare_claim"
    # the real round-3 candidate under the R0 pyGIMLi adapter is listed too
    assert any(it["config"] == O3 and it["adapter_rule"] == "R0" for it in tl)
    assert (tmp_path / "out" / "trace_list.md").exists()


def test_trace_list_header_carries_the_review_label(R, tmp_path):
    # s14 R4 REVIEW WORDING: checks are labelled 'model-session review, founder-recorded', never a human or person
    assert R.REVIEW_LABEL == "model-session review, founder-recorded"
    rep = R.report(RUN, str(tmp_path))
    md = (tmp_path / "trace_list.md").read_text()
    head = md.split("\n## T1.")[0]
    assert "Checks: model-session review, founder-recorded." in head
    assert json.load(open(tmp_path / "trace_list.json"))["review"] == R.REVIEW_LABEL
    assert all(it["to_check"].startswith(R.REVIEW_LABEL + ":") for it in rep["trace_list"])
    for f in ("trace_list.md", "report_r4.md", "trace_list.json"):
        low = (tmp_path / f).read_text().lower()
        assert "human" not in low and "person" not in low, f


# ---------------------------------------------------------------- Trixi.jl label (s14 PIN R4 Julia probe line)

TRIXI_CFG = "Trixi step! SimpleIntegrator2N CarpenterKennedy2N54"


def test_trixi_label_is_the_prereg_string(R):
    assert R.TRIXI_LABEL == "probe extended after observing this repo's failure sites; no outcome observed"
    line = [ln for ln in open(os.path.join(ROOT, "benchmark", "ARTIFACT_PREREG.md"), encoding="utf-8")
            if ln.startswith("- 2026-12-05 PIN R4 Julia probe")]
    assert len(line) == 1 and f"the label '{R.TRIXI_LABEL}'." in line[0]


def _syn_run(R, tmp_path, state, maps):
    st = copy.deepcopy(state)
    st["maps"].update({m["id"]: m for m in maps})
    run = tmp_path / "run"
    run.mkdir()
    (run / "state.json").write_text(json.dumps(st))
    return run


def test_synthetic_trixi_row_is_labelled_non_trixi_is_not(R, state, tmp_path, monkeypatch):
    bad = ["VERIFIED", "COMPUTED-OUTSIDE-BOUND", "COMPUTED-OUTSIDE-BOUND", "COMPUTED-OUTSIDE-BOUND"]
    trixi = {"id": "trixi-framework/Trixi.jl:src/x.jl:1:step!", "stratum": "DIRECT", "repo": R.TRIXI_REPO,
             "adapter_rule": "R2'", "adapter_mediated": True, "configs": [_synthetic_cfg(TRIXI_CFG, bad)]}
    other = {"id": "syn/repo:x.py:1:step", "stratum": "DIRECT", "repo": "syn/repo", "adapter_rule": "R0",
             "configs": [_synthetic_cfg("syn E", bad)]}
    monkeypatch.setitem(R.CLAIMS_R4, "syn E", ("syn/repo", R.StatedClaim(4, "x.py:1", "order 4")))
    # lines and configuration rows
    tl, ol = R.lines_of(trixi), R.lines_of(other)
    assert tl and all(ln["label"] == R.TRIXI_LABEL for ln in tl)
    assert any(ln["status"] == "CANDIDATE" for ln in tl)
    assert ol and all(ln["label"] is None for ln in ol)
    assert [r["label"] for r in R.config_rows(trixi)] == [R.TRIXI_LABEL]
    assert [r["label"] for r in R.config_rows(other)] == [None]
    # a Trixi configuration is labelled even on a map record without a repo field
    assert all(ln["label"] == R.TRIXI_LABEL for ln in R.lines_of({"id": "t", "configs": trixi["configs"]}))
    # the full report and the trace list
    monkeypatch.setattr(R.H, "population_finding", lambda ids: {
        s: {"maps": len(v), "adapter": 0, "not a step map": 0} for s, v in ids.items()})
    out = tmp_path / "out"
    R.report(str(_syn_run(R, tmp_path, state, [trixi, other])), str(out))
    items = json.load(open(out / "trace_list.json"))["items"]
    t_items = [it for it in items if it["config"] == TRIXI_CFG]
    o_items = [it for it in items if it["config"] == "syn E"]
    assert t_items and all(it["label"] == R.TRIXI_LABEL for it in t_items)
    assert o_items and all(it["label"] is None for it in o_items)
    assert all(it["label"] is None for it in items if it["repo"] != R.TRIXI_REPO)
    for f in ("report_r4.md", "trace_list.md"):
        md = (out / f).read_text()
        assert R.TRIXI_LABEL in md, f
        # each Trixi line / item carries it; no non-Trixi line does
        for chunk in (md.split("\n## T") if f == "trace_list.md" else md.split("\n")):
            if "syn E" in chunk:
                assert R.TRIXI_LABEL not in chunk, (f, chunk)
            if chunk.startswith(("- " + TRIXI_CFG, "1. " + TRIXI_CFG)) or f" {TRIXI_CFG} [" in chunk:
                assert R.TRIXI_LABEL in chunk, (f, chunk)


# ---------------------------------------------------------------- round 3 unchanged; the 13.5 gate under C

def test_harvest_py_is_the_run_record_version(R):
    rec = json.load(open(os.path.join(RUN, "RUN_RECORD.json")))["files"]["benchmark/stepmap/harvest.py"]
    assert hashlib.sha256(open(os.path.join(SM, "harvest.py"), "rb").read()).hexdigest() == rec


def test_round3_report_regenerates_byte_identical(R, tmp_path):
    H = R.H
    H.harvest_report(RUN, str(tmp_path))
    H.write_sample_and_checklist(RUN, str(tmp_path))
    H.write_report_md(str(tmp_path))
    files = ["harvest_report.json", "rejection_sample.json", "harvest_report.md"]
    # HANDCHECK.md quotes cited source lines from the run's source trees (harvest._src_line, under H.H3); where
    # those trees are absent (CI) the quotes come out as None, so the file is compared only where they exist.
    if os.path.isdir(os.path.join(H.H3, "src")):
        files.append("HANDCHECK.md")
    for f in files:
        assert filecmp.cmp(tmp_path / f, os.path.join(SM, f), shallow=False), f


@pytest.mark.parametrize("rerun", ["harvest_gate_r4", "harvest_gate_r4_ii", "harvest_gate_r4_iib"])
def test_gate_under_c_rerun_for_r4_reproduces_final_gate(rerun):
    # harvest_gate_r4_ii: the R4-(ii) rerun with the extended ExactNum (s14 R4-(ii) (3));
    # harvest_gate_r4_iib: the rerun with the LinearForm muladd added (s14 R4-(ii-b) (2))
    new = json.load(open(os.path.join(SM, "out", rerun, "gate_score.json")))
    old = json.load(open(os.path.join(SM, "out", "harvest_gate_final", "gate_score.json")))
    s = new["summary"]
    assert s["items"] == 195 and s["verdict_changes"] == 0 and s["stop"] is False
    assert s["increment_only_as_expected"] is True and len(s["increment_only"]) == 4
    assert s == old["summary"] and new["rows"] == old["rows"]
