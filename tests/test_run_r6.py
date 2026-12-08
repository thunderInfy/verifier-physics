"""Round 6 stage B on the round 5 claims (benchmark/claims_r6/run_r6.py) and its measures (m3_r6.py), on synthetic
inputs only: the manifest build (READY vs carried statuses, sha256 mismatches refused), the restart refusal and the
environment refusal, and M3 / M3p (closed cause table, the 'other' listing, the (b) exclusion, the first-paragraph
LSRK sentence). No Julia, no network, no probe."""
import copy
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
C6 = ROOT / "benchmark" / "claims_r6"


def _load(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


D = _load("run_r6_for_tests", C6 / "run_r6.py")
M3 = _load("m3_r6_for_tests", C6 / "m3_r6.py")
MF, Q6, M = D.MF, D.Q6, M3.M


def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ------------------------------------------------------------------------------------------------ synthetic records

F1, F2, F3, F4 = ("o__r__F__x__1111111111", "o__r__G__G__2222222222", "o__r__H__y__3333333333",
                  "o__r__K__z__4444444444")


def _row(claim, cls, r6_key, folder, r5_key, r6_claims, r5_claims, cause="c", r5_cause=None):
    return {"claim": claim, "class": cls, "cause": cause, "r6_key": r6_key, "r6_folder": folder, "r5_key": r5_key,
            "r6_key_claims": r6_claims, "r5_key_claims": r5_claims, "r5_cause": r5_cause,
            "r5_reached": r5_cause is None}


def synthetic(tmp_path):
    """(replay, baseline, smoke_r6, smoke_frozen, manifest_r5) over tmp_path: a fresh-writer key (F1), a kept round 5
    key (F2), a not-reached key with two claims (F3) and a compiled key (F4); one claim outside the population."""
    a5 = tmp_path / "a5" / "G" / "adapter.jl"
    a6 = tmp_path / "a6" / "F" / "adapter.jl"
    for p, text in ((a5, "# round 5 adapter\n"), (a6, "# round 6 adapter\n")):
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
    (a6.parent / "resolution.json").write_text(json.dumps(
        {"status": "RESOLVED", "language": "julia", "choices": [{"what": MF.PACK.DEFAULT_CONFIG_WHAT}]}))
    rows = [
        _row("o/r#0", Q6.REACHED, "o/r|F|x", F1, "o__r__F__aaaa", ["o/r#0"], ["o/r#0", "o/r#9"],
             r5_cause=MF.NOT_REACHED),
        _row("o/r#1", Q6.REACHED, "o/r|G|G", F2, "o__r__G__bbbb", ["o/r#1"], ["o/r#1"]),
        _row("o/r#2", Q6.NOT_REACHED, "o/r|H|y", F3, "o__r__H__cccc", ["o/r#2", "o/r#3"], ["o/r#2", "o/r#3"],
             cause="NOT REACHED (resolution), other", r5_cause=MF.NOT_REACHED),
        _row("o/r#3", Q6.NOT_REACHED, "o/r|H|y", F3, "o__r__H__cccc", ["o/r#2", "o/r#3"], ["o/r#2", "o/r#3"],
             cause="NOT REACHED (resolution), other", r5_cause=MF.NOT_REACHED),
        _row("o/r#4", Q6.REMOVED, "o/r|K|z", F4, "o__r__K__dddd", ["o/r#4"], ["o/r#4"], cause="compiled: x.C",
             r5_cause=MF.NOT_REACHED),
        _row("o/r#9", Q6.NOT_REACHED, "o/r|F|w", "o__r__F__w__9999999999", "o__r__F__aaaa", ["o/r#9"],
             ["o/r#0", "o/r#9"], r5_cause=MF.NOT_REACHED),
    ]
    replay = {"claims": rows}
    pop = ["o/r#0", "o/r#1", "o/r#2", "o/r#3", "o/r#4"]
    baseline = {"claims": [{"claim": c} for c in pop], "headline": {"in_domain_claims": len(pop)}}
    a5r, a6r = str(a5.relative_to(tmp_path)), str(a6.relative_to(tmp_path))
    smoke_r6 = {"rows": [{"r6_key": "o/r|F|x", "key": F1, "overall": "PASS", "adapter": a6r,
                          "adapter_sha256": _sha(a6)}]}
    smoke_frozen = {"adapters": [{"key": "o__r__G__bbbb", "adapter": a5r, "adapter_sha256": _sha(a5),
                                  "smoke": "pass"},
                                 {"key": "o__r__F__aaaa", "adapter": "x.jl", "adapter_sha256": "0" * 64,
                                  "smoke": "fail"}]}
    manifest_r5 = {"entries": {"o__r__G__bbbb": {"status": MF.READY, "adapter": a5r, "adapter_sha256": _sha(a5),
                                                 "language": "julia", "default_config": False}}}
    return replay, baseline, smoke_r6, smoke_frozen, manifest_r5


def _build(tmp_path, *docs):
    return D.build_manifest(*docs, root=str(tmp_path))


# ------------------------------------------------------------------------------------------------ the manifest

def test_manifest_ready_vs_carried(tmp_path):
    m = _build(tmp_path, *synthetic(tmp_path))
    e = m["entries"]
    assert set(e) == {F1, F2, F3, F4}                     # only keys holding a population claim
    assert (e[F1]["status"], e[F1]["origin"], e[F1]["default_config"]) == (MF.READY, D.FRESH, True)
    assert e[F1]["adapter"] == "a6/F/adapter.jl" and e[F1]["language"] == "julia"
    assert (e[F2]["status"], e[F2]["origin"], e[F2]["adapter"]) == (MF.READY, D.KEPT, "a5/G/adapter.jl")
    assert (e[F3]["status"], e[F3]["origin"], e[F3]["adapter"]) == (MF.NOT_REACHED, D.NONE, None)
    assert e[F3]["claims"] == ["o/r#2", "o/r#3"] and e[F3]["reason"] == "NOT REACHED (resolution), other"
    assert (e[F4]["status"], e[F4]["reason"]) == (MF.COMPILED, "compiled: x.C")
    assert m["counts"] == {MF.READY: 2, MF.NOT_REACHED: 1, MF.COMPILED: 1}
    assert m["origin"] == {D.KEPT: [F2], D.FRESH: [F1]}
    assert D.canonical(m) == D.canonical(_build(tmp_path, *synthetic(tmp_path)))   # deterministic


@pytest.mark.parametrize("which", ["kept", "fresh"])
def test_adapter_sha256_mismatch_refused(tmp_path, which):
    docs = synthetic(tmp_path)
    (tmp_path / ("a5/G" if which == "kept" else "a6/F") / "adapter.jl").write_text("# edited\n")
    with pytest.raises(SystemExit, match="REFUSED"):
        _build(tmp_path, *docs)


def test_kept_adapter_must_match_the_round_5_manifest(tmp_path):
    replay, baseline, s6, sf, m5 = synthetic(tmp_path)
    m5["entries"]["o__r__G__bbbb"]["adapter_sha256"] = "f" * 64
    with pytest.raises(SystemExit, match="different adapters"):
        _build(tmp_path, replay, baseline, s6, sf, m5)


def test_failed_smoke_and_unknown_class_refused(tmp_path):
    replay, baseline, s6, sf, m5 = synthetic(tmp_path)
    s6x = copy.deepcopy(s6)
    s6x["rows"][0]["overall"] = "FAIL"
    with pytest.raises(SystemExit, match="no READY adapter"):
        _build(tmp_path, replay, baseline, s6x, sf, m5)
    rx = copy.deepcopy(replay)
    rx["claims"][4]["class"] = "something new"
    with pytest.raises(SystemExit, match="replay class"):
        _build(tmp_path, rx, baseline, s6, sf, m5)
    bx = copy.deepcopy(baseline)
    bx["claims"].append({"claim": "o/r#77"})
    bx["headline"]["in_domain_claims"] += 1
    with pytest.raises(SystemExit, match="no row"):
        _build(tmp_path, replay, bx, s6, sf, m5)


def test_committed_manifest_is_a_fresh_build():
    assert (C6 / "MANIFEST_R6_RUN.json").read_text() == D.canonical(D.fresh_manifest())
    m = json.loads((C6 / "MANIFEST_R6_RUN.json").read_text())
    assert m["counts"] == {MF.READY: 10, MF.NOT_REACHED: 10, MF.COMPILED: 1}
    assert len(m["origin"][D.KEPT]) == 3 and len(m["origin"][D.FRESH]) == 7
    assert sum(len(e["claims"]) for e in m["entries"].values()) == 23


# ------------------------------------------------------------------------------------------------ the run

def _fake_probe(calls):
    def probe(run, e, env, log, root):
        calls.append(e["key"])
        rec = {"key": e["key"], "repo": e["repo"], "status": e["status"], "default_config": False}
        if e["status"] == MF.READY:
            rec["result"] = {"verdict": "ACCEPTED", "config": e["key"], "adapter": e["adapter"]}
        return rec
    return probe


def _run(tmp_path, man, run, calls, env=None):
    mp = tmp_path / "MANIFEST.json"
    if not mp.exists():
        mp.write_text(D.canonical(man))
    return D.harvest_run(str(run), root=str(tmp_path), manifest_path=str(mp), check_git=False, fresh=man,
                         env=env if env is not None else {"o/r": {"status": "OK"}}, probe=_fake_probe(calls),
                         guards=False)


def test_run_records_every_entry_and_resumes(tmp_path):
    man = _build(tmp_path, *synthetic(tmp_path))
    run, calls = tmp_path / "RUN", []
    st = _run(tmp_path, man, run, calls)
    assert sorted(st["keys"]) == sorted(man["entries"]) and len(st["starts"]) == 1
    assert st["keys"][F1]["result"]["verdict"] == "ACCEPTED" and "result" not in st["keys"][F3]
    st2 = _run(tmp_path, man, run, calls)                 # a restart with nothing changed: nothing re-probed
    assert len(calls) == 4 and len(st2["starts"]) == 2


def test_restart_refused_when_a_pinned_file_changed(tmp_path):
    man = _build(tmp_path, *synthetic(tmp_path))
    run, calls = tmp_path / "RUN", []
    _run(tmp_path, man, run, calls)
    (tmp_path / "a6/F/adapter.jl").write_text("# changed after the first start\n")
    with pytest.raises(SystemExit, match="REFUSED"):
        _run(tmp_path, man, run, calls)
    assert "REFUSED restart" in (run / "run.log").read_text()


def test_manifest_edit_refused(tmp_path):
    man = _build(tmp_path, *synthetic(tmp_path))
    (tmp_path / "MANIFEST.json").write_text(D.canonical(dict(man, what="edited")))
    with pytest.raises(SystemExit, match="differs from a fresh build"):
        _run(tmp_path, man, tmp_path / "RUN", [])


def test_environment_not_ok_refuses_the_start(tmp_path):
    man = _build(tmp_path, *synthetic(tmp_path))
    run, calls = tmp_path / "RUN", []
    with pytest.raises(SystemExit, match="environment not OK"):
        _run(tmp_path, man, run, calls, env={"o/r": {"status": "FAILED", "reason": "install markers"}})
    assert calls == [] and not (run / "state.json").exists()
    with pytest.raises(SystemExit, match="environment not OK"):
        _run(tmp_path, man, run, calls, env={"x/y": {"status": "OK"}})


def test_missing_probe_environment_refuses(monkeypatch, tmp_path):
    monkeypatch.setattr(D.H, "JL", str(tmp_path / "no-julia"))
    with pytest.raises(SystemExit, match="probe environment is missing"):
        D.require_tools()
    with pytest.raises(SystemExit, match="probe environment is missing"):
        D.gate(str(tmp_path / "RUN"))


def test_archive_layout(tmp_path):
    run = tmp_path / "RUN"
    for rel in ("state.json", "w/ab/0/trace.jsonl", "mut_py/M001.py", "w/ab/0/.config/pygimli/config.json"):
        (run / rel).parent.mkdir(parents=True, exist_ok=True)
        (run / rel).write_text("x\n")
    dest = tmp_path / "DEST"
    assert D.archive(str(run), str(dest)) == {"archived": 2, "not_archived": 2}
    assert (dest / "w/ab/0/trace.jsonl").exists() and not (dest / "mut_py").exists()
    text = (dest / "MANIFEST.txt").read_text()
    assert "Not archived" in text and "mut_py/M001.py" in text and "gate mutant source files" in text


# ------------------------------------------------------------------------------------------------ the measures

LSRK = list(M3.LSRK_CLAIMS)
OTHERS = [f"o/r#{i}" for i in range(19)]
POP = LSRK + OTHERS
OK_TRACE = {"trace": True, "pairs": 3, "pair_status": ["ok"] * 3, "pairs_with_calls": 3, "construction_log": None}
CF_TRACE = {"trace": True, "pairs": 1, "pair_status": ["error"], "pairs_with_calls": 0,
            "first_error": "AdapterConstructionFailed: x", "construction_log": "AdapterConstructionFailed: x"}


def _key(ck):
    return "k__" + ck.replace("/", "_").replace("#", "_").replace(".", "_")


def scenario(accepted, construction=(), other=(), unmapped=()):
    """(state, manifest, baseline, facts): one key per claim of POP; READY ACCEPTED / construction failure / 'other'
    / an unmapped cause for the claims named, NOT REACHED for the rest."""
    entries, keys, facts = {}, {}, {}
    for ck in POP:
        k = _key(ck)
        st = MF.READY if ck in (*accepted, *construction, *other, *unmapped) else MF.NOT_REACHED
        entries[k] = {"claims": [ck], "status": st, "origin": D.FRESH if st == MF.READY else D.NONE}
        rec = {"key": k, "repo": "o/r", "status": st, "default_config": False}
        if ck in accepted:
            rec["result"], facts[k] = {"verdict": "ACCEPTED", "config": k, "adapter": "a.jl"}, dict(OK_TRACE)
        elif ck in construction:
            rec["result"] = {"verdict": "UNKNOWN", "config": k, "adapter": "a.jl",
                             "cause": "adapter construction failed: AdapterConstructionFailed: x"}
            facts[k] = dict(CF_TRACE)
        elif ck in other:
            rec["result"] = {"verdict": "UNKNOWN", "config": k, "adapter": "a.jl", "cause": "other",
                             "detail": "rejection (X) without a raise site in repository code: None"}
            facts[k] = dict(OK_TRACE)
        elif ck in unmapped:
            rec["result"] = {"verdict": "UNKNOWN", "config": k, "adapter": "a.jl", "cause": "a cause never seen"}
            facts[k] = dict(OK_TRACE)
        keys[k] = rec
    baseline = {"claims": [{"claim": c} for c in POP], "headline": {"in_domain_claims": len(POP)}}
    return {"starts": [], "keys": keys}, {"entries": entries}, baseline, facts


def _measure(*a, **kw):
    state, man, base, facts = scenario(*a, **kw)
    return M3.build(state, man, base, "/nonexistent", facts=facts)


def test_pass_that_relies_on_the_lsrk_keys():
    d = _measure(LSRK + OTHERS[:3], construction=OTHERS[3:6])
    assert (d["m3"]["k"], d["m3p_a"]["k"], d["m3p_b"]["k"]) == (10, 7, 3)
    assert d["gate_a"]["passes"] and not d["gate_b"]["passes"] and d["relies_on_lsrk"]
    p = M3.first_paragraph(d)
    assert p.startswith("The pass relies on the four LSRK keys") and "M3p is 3 of 23 and the gate fails" in p
    assert "M3 = 10 of 23" in p and "M3p (a), under the LSRK wrapper convention entry, as measured = 7 of 23" in p
    assert "M3p (b), with claims #0, #1, #45 and #82 counted as not probe-ran = 3 of 23" in p


@pytest.mark.parametrize("accepted,construction,ga,gb", [
    (LSRK + OTHERS[:7], (), True, True),            # both pass: the pass does not rely on the LSRK keys
    (OTHERS[:3], LSRK + OTHERS[3:6], False, False),  # (a) fails: no sentence either
    (OTHERS[:6], LSRK, False, False),               # M3 10, M3p 6: the ExplicitAlgorithm-only case fails
])
def test_lsrk_sentence_only_when_a_passes_and_b_fails(accepted, construction, ga, gb):
    d = _measure(accepted, construction)
    assert (d["gate_a"]["passes"], d["gate_b"]["passes"], d["relies_on_lsrk"]) == (ga, gb, False)
    assert "relies on the four LSRK keys" not in M3.first_paragraph(d)
    assert M3.first_paragraph(d).startswith("Gate (on M3p (a)): " + ("PASSES" if ga else "FAILS"))


def test_b_excludes_exactly_the_four_lsrk_claims():
    d = _measure(LSRK + OTHERS[:7])
    assert (d["m3p_a"]["k"], d["m3p_b"]["k"]) == (11, 7)
    assert {c["claim"] for c in d["claims"] if c["probe_ran_reached"] and not c["probe_ran_reached_b"]} == set(LSRK)


def test_other_is_listed_and_not_probe_ran():
    d = _measure(OTHERS[:7], other=[OTHERS[7]])
    assert d["other"]["count"] == 1 and d["other"]["records"][0]["claims"] == [OTHERS[7]]
    c = next(c for c in d["claims"] if c["claim"] == OTHERS[7])
    assert (c["cause_row"], c["reached"], c["probe_ran_reached"]) == ("other", True, False)
    md = M3.render_md(d, "0" * 64)
    assert "Records mapped to `other`: 1" in md and f"claims {OTHERS[7]}; key `{_key(OTHERS[7])}`; raw cause `other`" \
        in md


def test_unmapped_record_raises():
    with pytest.raises(M.UnmappedCause):
        _measure(OTHERS[:7], unmapped=[OTHERS[7]])


def test_crash_without_trace_facts_raises():
    state, man, base, facts = scenario(OTHERS[:7], other=[OTHERS[7]])
    k = _key(OTHERS[7])
    state["keys"][k]["result"]["cause"] = "crash"
    del facts[k]
    with pytest.raises(M.UnmappedCause):
        M3.build(state, man, base, "/nonexistent", facts=facts)


def test_unfinished_run_and_wrong_population_refused():
    state, man, base, facts = scenario(OTHERS[:7])
    del state["keys"][_key(OTHERS[10])]
    with pytest.raises(SystemExit, match="not finished"):
        M3.build(state, man, base, "/nonexistent", facts=facts)
    state, man, base, facts = scenario(OTHERS[:7])
    base["claims"] = base["claims"][:-1]
    with pytest.raises(SystemExit):
        M3.build(state, man, base, "/nonexistent", facts=facts)


def test_report_order_and_verbatim_notes():
    d = _measure(LSRK + OTHERS[:3], construction=OTHERS[3:6])
    md = M3.render_md(d, "a" * 64)
    i_par = md.index("The pass relies on the four LSRK keys")
    i_tab = md.index("| claim | key | adapter origin |")
    i_oth = md.index("Records mapped to `other`: 0")
    i_n1 = md.index("The LSRK wrapper-text comparison normalised whitespace runs and a trailing argument-list comma, "
                    "as implemented in queue_r6.py; the strict comparison's mismatches were on those only "
                    "(PREREG_R6_SAMPLE.md, clarification of 2026-12-08).")
    i_n2 = md.index("The (α, β) check has teeth only for #0 (LSRK54CarpenterKennedy, 5 stages) and #1 "
                    "(LSRK144NiegemannDiehlBusch, 14 stages). For #45 and #82 (LSRKEulerMethod, one stage, A = 0) it "
                    "checks the single pair (1, 0//1): true, but close to empty.")
    i_dev = md.index("Recorded contract deviation")
    assert i_par < i_tab < i_oth < i_n1 < i_n2 < i_dev
    assert f"PIN: sha256 of `REPORT_R6_M3.json` = `{'a' * 64}`." in md
    assert len([ln for ln in md.splitlines() if ln.startswith("| ") and "#" in ln.split("|")[1]]) == 23
    for word in ("ACCEPTED rate", "UNKNOWN rate", "SAMPLE_R6"):
        assert word not in md
