"""Round 7, G1 probe run of Trixi.jl #0 / #1 (run_g1_r7.py) and its report (report_g1_r7.py): the driver refuses an
adapter that is not the frozen one, the expected texts are the 2026-12-08 entry's, the MATCH / SURPRISE / not-reached
logic, and the report regenerates byte for byte from the committed run. No Julia is needed (the run's records are
committed); nothing here runs a probe."""
import copy
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G1M = os.path.join(ROOT, "benchmark", "claims_r7", "g1_member")
sys.path.insert(0, G1M)

import report_g1_r7 as RG  # noqa: E402
import run_g1_r7 as G  # noqa: E402

V = RG.V
K0 = "trixi-framework__Trixi.jl__Trixi-PairedExplicitRK2__PairedExplicitRK2__c150ee3534"
K1 = "trixi-framework__Trixi.jl__Trixi-PairedExplicitRK3__PairedExplicitRK3__47cabb546e"
EXPECTED0 = "order 2 exact (all three members; a VERIFIED-eligible verdict if the probe agrees)"
EXPECTED1 = "order 3 only to about 2^-55, so at best COMPUTED-WITHIN-BOUND, never VERIFIED"


def freeze():
    return json.load(open(G.FREEZE, encoding="utf-8"))


# ------------------------------------------------------------------ the frozen adapters

def test_entries_are_the_frozen_adapters():
    es = G.entries()
    assert set(es) == {K0, K1}
    for k in freeze()["keys"]:
        assert es[k["key"]]["adapter_sha256"] == k["adapter_sha256"] == G.sha256(os.path.join(ROOT, k["adapter"]))
        assert es[k["key"]]["status"] == G.MF.READY


def test_driver_refuses_an_adapter_not_hashing_to_the_freeze(tmp_path):
    fz = freeze()
    fz["keys"][0]["adapter_sha256"] = "0" * 64
    with pytest.raises(SystemExit, match="is not the frozen"):
        G.entries(fz)
    # the same adapter path, other bytes
    fz = freeze()
    for k in fz["keys"]:
        p = tmp_path / k["adapter"]
        p.parent.mkdir(parents=True, exist_ok=True)
        src = os.path.join(ROOT, k["adapter"])
        p.write_bytes(open(src, "rb").read() + b"\n# edited\n")
        (p.parent / "resolution.json").write_bytes(open(os.path.join(os.path.dirname(src), "resolution.json"),
                                                         "rb").read())
    with pytest.raises(SystemExit, match="is not the frozen"):
        G.entries(fz, root=str(tmp_path))


def test_driver_refuses_a_key_not_pass_or_not_g1():
    fz = freeze()
    fz["keys"][1]["final"] = "UNKNOWN (adapter)"
    with pytest.raises(SystemExit, match="no adapter to probe"):
        G.entries(fz)
    fz = freeze()
    fz["keys"][0]["claim"] = "trixi-framework/Trixi.jl#2"
    with pytest.raises(SystemExit, match="not a G1 key"):
        G.entries(fz)


def test_freeze_check_refuses_a_changed_freeze(tmp_path):
    G.freeze_check()                                 # the committed freeze is current
    p = tmp_path / "FREEZE_G1_R7.json"
    p.write_text(open(G.FREEZE, encoding="utf-8").read().replace('"PASS"', '"pass"', 1))
    with pytest.raises(SystemExit, match="differs from a fresh build"):
        G.freeze_check(str(p))


def test_run_refuses_a_run_dir_inside_the_worktree():
    with pytest.raises(SystemExit, match="outside the worktree"):
        G.run(os.path.join(ROOT, "tmp_run"), probe=lambda *a: None)


def test_run_with_a_fake_probe_records_wall_times_and_resumes(tmp_path):
    calls = []

    def fake(run, e, env, log, root):
        calls.append(e["key"])
        assert e["status"] == G.MF.READY and env[G.P.REPO]["status"] == "OK"
        return {"key": e["key"], "repo": e["repo"], "status": e["status"], "result": {"verdict": "ACCEPTED"}}
    env = {G.P.REPO: {"status": "OK", "reason": None}}
    st = G.run(str(tmp_path), probe=fake, env=env)
    assert calls == [K0, K1] and set(st["wall_s"]) == {K0, K1}
    st = G.run(str(tmp_path), probe=fake, env=env)
    assert calls == [K0, K1] and len(st["starts"]) == 2           # nothing probed twice


# ------------------------------------------------------------------ expected texts and the comparison

def test_expected_texts_are_the_entry_text():
    assert RG.expected_texts() == {RG.CLAIM0: EXPECTED0, RG.CLAIM1: EXPECTED1}
    t = " ".join(RG.entry_text(RG.ENTRY_HEAD).split())
    assert f"#0 {EXPECTED0}; #1 {EXPECTED1}." in t


def _cfg(labels):
    return {"rk_round2": {"orders": {str(p): {"autonomous": lab, "nonautonomous": lab}
                                     for p, lab in enumerate(labels, 1)}}}


def _case(order, at_least, certified, labels, verdict="ACCEPTED"):
    o = V.Order(order, at_least, certified, "test")
    res = V.CheckerResult(verdict, autonomous=o, nonautonomous=o)
    v = V.Verdict(verdict, None, (), (), "non-autonomous", None, "test")
    return _cfg(labels), res, v


@pytest.mark.parametrize("claim,case,flag", [
    (RG.CLAIM0, (2, False, True, ["VERIFIED", "VERIFIED", "COMPUTED-OUTSIDE-BOUND"]), RG.MATCH),
    (RG.CLAIM0, (2, False, False, ["COMPUTED-WITHIN-BOUND"] * 2 + ["COMPUTED-OUTSIDE-BOUND"]), RG.SURPRISE),
    (RG.CLAIM0, (3, False, True, ["VERIFIED"] * 3 + ["COMPUTED-OUTSIDE-BOUND"]), RG.SURPRISE),
    (RG.CLAIM0, (2, False, True, ["VERIFIED", "VERIFIED", "COMPUTED-OUTSIDE-BOUND"], "INCONCLUSIVE"), RG.SURPRISE),
    (RG.CLAIM1, (3, False, False, ["COMPUTED-WITHIN-BOUND"] * 3 + ["COMPUTED-OUTSIDE-BOUND"]), RG.MATCH),
    (RG.CLAIM1, (3, False, True, ["VERIFIED"] * 3 + ["COMPUTED-OUTSIDE-BOUND"]), RG.SURPRISE),
    (RG.CLAIM1, (2, False, False, ["COMPUTED-WITHIN-BOUND"] * 2 + ["COMPUTED-OUTSIDE-BOUND"]), RG.SURPRISE),
])
def test_compare(claim, case, flag):
    cfg, res, v = _case(*case)
    assert RG.compare(claim, True, cfg, res, v, "nonautonomous")["flag"] == flag


def test_compare_not_reached_is_neither():
    for c in (RG.CLAIM0, RG.CLAIM1):
        got = RG.compare(c, False)
        assert got["flag"] == RG.NO_COMPARISON == "not reached, no comparison"
        assert got["flag"] not in (RG.MATCH, RG.SURPRISE)


def test_compare_undecided_is_a_surprise():
    res = V.CheckerResult("ACCEPTED", nonautonomous=V.Undecided("x"))
    v = V.Verdict("ACCEPTED", None, (), (), "non-autonomous", None, "test")
    assert RG.compare(RG.CLAIM0, True, _cfg([]), res, v, "nonautonomous")["flag"] == RG.SURPRISE


def test_first_paragraph_leads_with_a_surprise():
    doc = {"claims": [{"claim": RG.CLAIM0, "outcome": "x", "comparison": {"flag": RG.SURPRISE}}],
           "surprises": [RG.CLAIM0]}
    assert RG.first_paragraph(doc).startswith(f"SURPRISE on {RG.CLAIM0}")


# ------------------------------------------------------------------ the committed report

def test_report_check_regenerates_byte_identically():
    assert RG.main(["--check"]) == 0


def test_report_wording_is_for_the_member():
    doc = json.load(open(RG.OUT_JSON, encoding="utf-8"))
    md = open(RG.OUT_MD, encoding="utf-8").read()
    for r in doc["claims"]:
        assert r["expected"] == {RG.CLAIM0: EXPECTED0, RG.CLAIM1: EXPECTED1}[r["claim"]]
        if "verdict" in r:
            assert f"for the member with sha256 {r['member_sha256']}" in r["outcome"]
        else:
            assert r["comparison"]["flag"] == RG.NO_COMPARISON and r["outcome"].startswith("NOT REACHED (member ")
    for bad in ("for PairedExplicitRK2(6", "for PairedExplicitRK3(8", "for Trixi.PairedExplicitRK"):
        assert bad not in md and bad not in json.dumps(doc)
    assert doc["denominators"]["preregistered"] == 23 and doc["denominators"]["after_entry"] == 15


def test_report_state_is_the_frozen_run():
    st = json.load(open(os.path.join(G.ARCHIVE, "state.json"), encoding="utf-8"))
    fz = {k["key"]: k["adapter_sha256"] for k in freeze()["keys"]}
    assert set(st["keys"]) == set(fz)
    for s in st["starts"]:
        assert s["sha256"]["benchmark/claims_r7/g1_writers/FREEZE_G1_R7.json"] == G.sha256(G.FREEZE)
        for f in G.SG.PROBE_CODE:
            assert s["sha256"][os.path.relpath(f, ROOT)] == G.sha256(f)
    assert copy.deepcopy(st["wall_s"]).keys() == fz.keys()
