"""Round 3 harvest driver (benchmark/stepmap/harvest.py, AMENDMENT C) and its adapter manifest
(benchmark/stepmap/harvest_adapters.py): the rule-C decision on the 13.5 Python fixtures, the per-map aggregation,
the 13.7 sample allocation, the Wilson interval, the pin list and the committed manifest's hashes and counts."""
import hashlib
import importlib.util
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SM = os.path.join(ROOT, "benchmark", "stepmap")


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def H():
    sys.path.insert(0, SM)
    return _load("harvest_t", os.path.join(SM, "harvest.py"))


def _trace(name):
    from physverify.stepmap.recognise import collect
    fx = _load("fx_" + name, os.path.join(SM, *name.split("/")))
    return collect(fx.step, fx.SHAPE)


def test_rule_c_increment_as_state_is_flagged_not_accepted(H):
    d = H.decide(_trace("false_accept/increment_as_state.py"))
    assert d["decision"] == "AFFINE-BUT-INCONSISTENT"
    assert d["flag"] == "INCREMENT-ONLY"
    assert d["increment"]["verdict"] == "RK-FORM"


def test_rule_c_equivalent_fixture_accepted_without_flag(H):
    d = H.decide(_trace("equivalent/richardson_euler.py"))
    assert d["decision"] == "ACCEPTED" and d["flag"] is None


def test_rule_c_rejection_keeps_class(H):
    d = H.decide(_trace("false_accept/limiter.py"))
    assert d["decision"] == "REJECTED" and d["flag"] is None


def test_aggregate(H):
    a = {"config": "a", "verdict": "ACCEPTED", "table_kind": "COMPUTED"}
    b = {"config": "b", "verdict": "ACCEPTED", "table_kind": "COMPUTED-WITHIN-BOUND"}
    f = {"config": "f", "verdict": "AFFINE-BUT-INCONSISTENT", "flag": "INCREMENT-ONLY"}
    g = {"config": "g", "verdict": "AFFINE-BUT-INCONSISTENT", "flag": None}
    r = {"config": "r", "verdict": "REJECTED", "class": "limiter", "site": "x.py:1"}
    u = {"config": "u", "verdict": "UNKNOWN", "cause": "crash"}
    assert H._aggregate([a, a])["table_kind"] == "COMPUTED"
    assert H._aggregate([a, b]) == {"verdict": "ACCEPTED", "table_kind": "COMPUTED-WITHIN-BOUND", "flag": None}
    assert H._aggregate([a, f])["flag"] == "INCREMENT-ONLY"
    assert H._aggregate([f, g])["flag"] is None
    assert H._aggregate([g, r])["verdict"] == "REJECTED"
    assert H._aggregate([g, r, u])["cause"] == "crash"


def test_wilson(H):
    lo, hi = H.wilson(0, 150)
    assert abs(lo) < 1e-15 and abs(hi - 0.02497) < 1e-4
    lo, hi = H.wilson(75, 150)
    assert abs(lo + hi - 1) < 1e-12


def test_rejection_sample_allocation(H):
    maps = []
    for cls, k in (("a", 40), ("b", 9), ("c", 1)):
        maps += [{"id": f"{cls}{i:03d}", "stratum": "DIRECT", "verdict": "REJECTED", "class": cls, "site": "s:1"}
                 for i in range(k)]
    maps += [{"id": f"z{i}", "stratum": "DELEGATE" if i % 2 else "DIRECT", "verdict": "ACCEPTED",
              "choices": ["x"]} for i in range(7)]
    s = H.rejection_sample(maps)
    assert s["n"] == 30 and sum(s["allocation"].values()) == 30
    assert min(s["allocation"].values()) >= 1 and s["allocation"]["c"] == 1
    assert len(s["rejection_items"]) == 30
    acc = s["accepted_adapter_choice_items"]
    assert len(acc) == 5 and all(x["mark"] == "accepted, adapter choice" for x in acc)
    assert [x["stratum"] for x in acc] == sorted((x["stratum"] for x in acc), key=lambda v: v != "DIRECT")
    assert H.rejection_sample(maps) == s


def test_rejection_sample_small(H):
    maps = [{"id": "a", "stratum": "DIRECT", "verdict": "REJECTED", "class": "x", "site": "s:1"},
            {"id": "b", "stratum": "DIRECT", "verdict": "REJECTED", "class": "y", "site": "s:2"}]
    s = H.rejection_sample(maps)
    assert s["n"] == 2 and s["allocation"] == {"x": 1, "y": 1}


def test_pinned_files_list(H):
    files = H.pinned_files()
    assert len(files) == 62
    assert ("benchmark/stepmap/delegate_sample.json",
            "ac1372983f5e5a6eb6a1920f348bb8f4b4e0346b729aada08bcefe7267dd6a75") in files
    # s14 R4-(ii) and R4-(ii-b): StepProbe.jl was extended (round-4 use only) after its PIN 13.9 hash; every other
    # pinned file must still match, and StepProbe.jl must be exactly the file of the re-pin candidate
    # (PIN_CANDIDATE_R4.md, regenerated for R4-(ii-b): the R4-(ii) hash 77dc9ec5... no longer matches).
    # The round-3 driver's own check (harvest.py run) therefore refuses to restart round 3 on this tree, as it should.
    import re
    r4 = open(os.path.join(ROOT, "benchmark", "stepmap", "PIN_CANDIDATE_R4.md")).read()
    want_r4 = re.search(r"^\| benchmark/stepmap/julia/StepProbe\.jl \| ([0-9a-f]{64}) \| changed \|$", r4, re.M).group(1)
    bad = H.check_pins()["mismatches"]
    assert [(b["path"], b["got"]) for b in bad] == [("benchmark/stepmap/julia/StepProbe.jl", want_r4)]
    assert want_r4 == "bcc79aaac63dcc3e66e55970076c193f236b19428ffa4cc52c8b7c23b7c5453a"
    assert bad[0]["want"] == "00a561c41ea6a5c8f2901cdda5774cecd68b3e7d011ecf10995c77261a190e93"


def test_repo_site(H):
    assert H.repo_site("/tmp/w0708/h3/src/a__b/pkg/x.py:12", "a/b") == "pkg/x.py:12"
    assert H.repo_site("/usr/lib/python3/numpy/x.py:1", "a/b") is None
    assert H.repo_site("/tmp/w0708/depot/packages/Trixi/AbCd/src/x.jl:3", "trixi-framework/Trixi.jl") == \
        "src/x.jl:3  (depot copy)"
    assert H.repo_site(None, "a/b") is None


def test_manifest_committed():
    man = json.load(open(os.path.join(SM, "adapters", "harvest", "manifest.json")))
    assert man["counts"]["maps"] == 392
    strata = [m["stratum"] for m in man["maps"].values()]
    assert strata.count("DIRECT") == 242 and strata.count("DELEGATE") == 150
    reasons = ("not a step map", "needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0)",
               "f is not a right-hand side of y", "signature unreadable")
    readings = json.load(open(os.path.join(SM, "adapters", "harvest", "reasons.json")))["maps"]
    assert set(readings) == set(man["maps"])
    for mid, m in man["maps"].items():
        if m["adapter"]:
            assert m["rule"] in ("R0", "R2'")
            for c in m["configs"]:
                for k, h in (("adapter", "sha256"), ("template", "template_sha256")):
                    if k in c:
                        with open(os.path.join(ROOT, c[k]), "rb") as fh:
                            assert hashlib.sha256(fh.read()).hexdigest() == c[h]
            assert m["choices"]
            # R2' templates are adapter-mediated (AMENDMENT D (iii)); R0 adapters are the pinned 13.5 ones
            assert bool(m.get("adapter_mediated")) == (m["rule"] == "R2'")
        else:
            # AMENDMENT D: one reason from the fixed list, read from the code and cited path:line
            assert m["rule"] in ("R1", "R2'", "R3") and m["reason"] in reasons and m["why"]
            assert m["reason"] == readings[mid]["reason"] and m["cite"] == readings[mid]["cite"]
            path, _, line = m["cite"].rpartition(":")
            assert path and int(line) >= 1
    # the counts as frozen before the run
    assert man["counts"]["with_adapter"] == {"DIRECT": 6, "DELEGATE": 1}
    assert man["counts"]["generic_template_maps"] == 0
    for name in ("population.json", "delegate_sample.json", "adapters/harvest/reasons.json"):
        with open(os.path.join(SM, name), "rb") as fh:
            key = os.path.basename(name).replace(".", "_") + "_sha256"
            assert hashlib.sha256(fh.read()).hexdigest() == man[key]


# ---- the claim rules and report pieces fixed in the run commit (before the first harvested map is called)

J0 = "ClimaTimeSteppers step_u! RosenbrockCache SSPKnoth"
PERK2 = "Trixi step! PairedExplicitRK2Integrator PairedExplicitRK2"


def _acc(config, order):
    prof = {str(q): {"autonomous": "VERIFIED" if q <= order else "FAILS",
                     "nonautonomous": "VERIFIED" if q <= order else "FAILS"} for q in range(1, 5)}
    return {"config": config, "verdict": "ACCEPTED", "table_kind": "COMPUTED", "rk_round2": {"orders": prof},
            "A": [["0"]], "b": ["1"], "c": ["0"], "layer2": {"status": "not run"}}


def test_j0_rule_never_candidate(H):
    # the source states no W-method order for SSPKnoth (read before the run)
    assert H.J0_REDUCTION[J0]["w_method_order"] is None
    low = {"configs": [_acc(J0, 1)]}
    assert H.candidates_of(low) == []
    notes = H.j0_notes_of(low)
    assert len(notes) == 1 and notes[0][1].startswith(H.J0_SHORTFALL)
    assert H.j0_notes_of({"configs": [_acc(J0, 2)]}) == []
    abi = {"configs": [{"config": J0, "verdict": "AFFINE-BUT-INCONSISTENT", "flag": None, "problems": ["y"]}]}
    assert H.candidates_of(abi) == [] and len(H.j0_notes_of(abi)) == 1


def test_perk2_claim_is_two_stage_only(H):
    p, why = H.CLAIMS[PERK2]
    assert p == 2 and "2-stage instance only" in why
    assert "2-stage instance" in H.CAVEATS[PERK2] and "J = 0" in H.CAVEATS[J0]
    assert H.candidates_of({"configs": [_acc(PERK2, 1)]})      # an order shortfall is a CANDIDATE there
    assert H.candidates_of({"configs": [_acc(PERK2, 2)]}) == []


def test_population_finding_recount(H):
    direct, deleg = H.harvest_ids()
    pf = H.population_finding({"DIRECT": direct, "DELEGATE": deleg})
    t = pf["total"]
    assert (t["maps"], t["adapter"], t["not a step map"], t["f is not a right-hand side of y"]) == (392, 7, 346, 6)
    assert t["needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0)"] == 33
    assert pf["DIRECT"]["adapter"] == 6 and pf["DELEGATE"]["adapter"] == 1


def test_report_on_synthetic_state(H, tmp_path):
    """The report code end to end on made-up results (no map is called): every map with an adapter gets fake
    configuration results; the J = 0 note and the adapter-mediated rejection reach the hand-check list."""
    man = json.load(open(os.path.join(SM, "adapters", "harvest", "manifest.json")))
    direct, deleg = H.harvest_ids()
    strat = {i: "DIRECT" for i in direct} | {i: "DELEGATE" for i in deleg}
    maps = {}
    for mid in sorted(strat):
        m = man["maps"][mid]
        r = {"id": mid, "stratum": strat[mid], "repo": m["repo"], "language": m["language"],
             "adapter_kind": m["adapter_kind"]}
        if not m["adapter"]:
            r.update({"verdict": "UNKNOWN", "cause": f"no adapter: {m['reason']}", "detail": m["cite"]})
        else:
            cfgs = []
            for c in m["configs"]:
                if c["config"] == J0:
                    cfgs.append(_acc(J0, 1))
                elif c["config"].startswith("Trixi step! SimpleIntegratorSSP"):
                    cfgs.append({"config": c["config"], "verdict": "REJECTED", "class": "other",
                                 "site": "src/x.jl:1", "layer2": {"status": "not run"}})
                else:
                    cfgs.append(_acc(c["config"], 4))
                cfgs[-1]["adapter"] = c["adapter"]
            r.update({"configs": cfgs, "choices": m.get("choices", []), "adapter_rule": m["rule"],
                      "adapter_mediated": bool(m.get("adapter_mediated"))})
            r.update(H._aggregate(cfgs))
        maps[mid] = r
    run = tmp_path / "run"
    out = tmp_path / "out"
    run.mkdir()
    (run / "state.json").write_text(json.dumps({"starts": [{"at": "x"}], "maps": maps}))
    rep = H.harvest_report(str(run), str(out))
    H.write_sample_and_checklist(str(run), str(out))
    H.write_report_md(str(out))
    md = (out / "harvest_report.md").read_text()
    assert md.index("Population finding") < md.index("## DIRECT")
    assert "Of 392 harvested maps, 7 got an adapter; 346 are not step maps, 33 need" in md
    assert "CAVEAT: the adapter covers only the 2-stage instance" in md
    assert "J=0 reduction: below claimed Rosenbrock order (expected unless W-method)" in md
    assert all(c["config"] != J0 for s in rep["strata"].values() for c in s["candidates"])
    hc = (out / "HANDCHECK.md").read_text()
    assert "NOTE " + J0 in hc and "adapter-mediated" in hc
    assert rep["restarts"] == 0
