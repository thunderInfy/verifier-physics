"""The seeded-referee draw (research/next-paper/seeded-referee/draw/draw.py, PREREG.md section 8).

Synthetic tests of the rule (hash keys, rounds 1-4 under K2, the reach, steps 2-4 of section 8), and the committed
candidate order `draw/order.txt` against the code (Python only, no Lean)."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DRAW = ROOT / "research/next-paper/seeded-referee/draw"


STUDIES = ROOT / "research/next-paper"


def _study_modules() -> dict:
    """The modules in sys.modules loaded from a file under research/next-paper/ (harnesses, probes: imported by bare
    names such as `equiv`, which differ between studies and between the frozen and the v4 harness)."""
    out = {}
    for k, m in list(sys.modules.items()):
        f = getattr(m, "__file__", None)
        if f and Path(f).resolve().is_relative_to(STUDIES):
            out[k] = m
    return out


@pytest.fixture(scope="module")
def D():
    """draw.py as a fresh process sees it. Other test modules leave other trees' `equiv` / `witness` / ... in
    sys.modules at collection (tests/test_seeded_probe.py, tests/test_seeded_key.py), which probe/v4/probe.py refuses;
    they are set aside while the draw's tests run and put back after."""
    sys.dont_write_bytecode = True
    saved = _study_modules()
    for k in saved:
        del sys.modules[k]
    path = list(sys.path)
    try:
        spec = importlib.util.spec_from_file_location("seeded_draw", DRAW / "draw.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules["seeded_draw"] = mod
        spec.loader.exec_module(mod)
        yield mod
    finally:
        for k in _study_modules():
            del sys.modules[k]
        sys.modules.pop("seeded_draw", None)
        sys.modules.update(saved)
        sys.path[:] = path


def h(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


def test_hash_keys(D):
    assert D.SEED_P == "seeded referee plants"
    assert D.cluster_key("O", "cl05") == h("seeded referee plants\nO\ncl05")
    assert D.base_key("k1 w08") == h("seeded referee plants\nk1 w08")
    assert D.site_key("k1 w08", "C-map: x: 2 -> 1") == h("seeded referee plants\nk1 w08\nC-map: x: 2 -> 1")


def _pl(table):
    return lambda b, s: table.get((b, s))


def test_rounds_two_bases(D):
    # cluster A: bases a1 (sites: no, yes, no, yes, yes) and a2 (yes, yes); cluster B: b1 (no, no); cluster C: c1 (yes)
    tab = {("a1", "s1"): False, ("a1", "s2"): True, ("a1", "s3"): False, ("a1", "s4"): True, ("a1", "s5"): True,
           ("a2", "t1"): True, ("a2", "t2"): True, ("b1", "u1"): False, ("b1", "u2"): False, ("c1", "v1"): True}
    sites = {"a1": ["s1", "s2", "s3", "s4", "s5"], "a2": ["t1", "t2"], "b1": ["u1", "u2"], "c1": ["v1"]}
    cl = [("A", ["a1", "a2"]), ("B", ["b1"]), ("C", ["c1"])]
    r = D.draw_rounds(cl, sites, _pl(tab))
    assert [(p["round"], p["base"], p["site"]) for p in r["plants"]] == [
        (1, "a1", "s2"), (1, "c1", "v1"), (2, "a2", "t1"), (3, "a1", "s4"), (4, "a2", "t2")]
    assert [(x["round"], x["base"], x["site"]) for x in r["reached"]] == [
        (1, "a1", "s1"), (1, "a1", "s2"), (1, "b1", "u1"), (1, "b1", "u2"), (1, "c1", "v1"), (2, "a2", "t1"),
        (3, "a1", "s3"), (3, "a1", "s4"), (4, "a2", "t2")]
    # a1's fifth site is past K2: never reached; c1 has one site: no second plant
    assert {(x["base"], x["site"]) for x in r["reached"]} == D.prefix_reach(sites, _pl(tab))
    assert D.capacity(sites, _pl(tab)) == len(r["plants"]) == 5


def test_single_plantable_base_skipped_in_round_2(D):
    # cluster A: a1 has no plantable site, a2 has two: a2 is the cluster's only plantable base
    tab = {("a1", "s1"): False, ("a2", "t1"): True, ("a2", "t2"): True}
    sites = {"a1": ["s1"], "a2": ["t1", "t2"]}
    r = D.draw_rounds([("A", ["a1", "a2"])], sites, _pl(tab))
    assert [(p["round"], p["base"], p["site"]) for p in r["plants"]] == [(1, "a2", "t1"), (3, "a2", "t2")]


def test_needs_stops_at_unknown_and_at_k(D):
    sites = {"a": ["1", "2", "3", "4"], "b": ["1", "2"], "c": ["1", "2", "3"]}
    tab = {("a", "1"): True, ("a", "2"): False, ("b", "1"): True, ("b", "2"): True, ("c", "1"): False}
    assert D.needs(sites, _pl(tab)) == [("a", "3"), ("c", "2")]
    with pytest.raises(AssertionError):
        D.draw_rounds([("A", ["a"])], sites, _pl(tab))


def test_allocate_moves_nothing_when_quota_is_capacity(D):
    m = {"O": 25, "C": 41, "D": 8, "Q-b": 3, "N": 13}
    c = {"O": 40, "C": 50, "D": 12, "Q-b": 3, "N": 13}
    a = D.allocate(m, c, c)
    assert a["draw"] == c and a["S"] == 0 and a["unplaced"] == 0
    assert a["open"] == ["O", "C", "N"]


def test_allocate_redistributes_as_written(D):
    # a closed atom short by 5, redistributed to the open atoms by quota, capped at capacity
    m = {"O": 25, "C": 41, "D": 8, "Q-b": 3, "N": 13}
    q = {"O": 10, "C": 10, "D": 10, "Q-b": 0, "N": 0}
    c = {"O": 12, "C": 20, "D": 5, "Q-b": 0, "N": 0}
    a = D.allocate(m, q, c)
    assert a["S"] == 5 and a["draw"]["D"] == 5
    assert a["draw"]["O"] == 12 and a["draw"]["C"] == 13 and a["unplaced"] == 0


def test_plantable_test(D):
    assert D.plantable_of("O", "certified-MISMATCH", "TRUE") == (True, "S2")
    assert D.plantable_of("C", "certified-MISMATCH", "UNKNOWN-exhausted")[0]
    assert not D.plantable_of("D", "certified-MISMATCH", "UNKNOWN-timeout")[0]
    assert not D.plantable_of("O", "certified-MISMATCH", "FALSE")[0]
    assert not D.plantable_of("O", "certified-FALSE", "FALSE")[0]
    assert not D.plantable_of("C", "EQUIVALENT", "TRUE")[0]
    assert D.plantable_of("N", "certified-FALSE", "FALSE")[0]
    assert D.plantable_of("Q-b", "certified-MISMATCH", "UNKNOWN-timeout")[0]
    assert not D.plantable_of("N", "UNDECIDED", "UNKNOWN-exhausted")[0]
    assert D.plantable_of("Q-a", "certified-MISMATCH", "TRUE")[0]
    assert not D.plantable_of("Q-a", "STRUCTURE_DIFFERS", "TRUE")[0]


def _label(outcome=None, batch_failed=None, key="k"):
    if batch_failed is not None:
        return {"out": {"batch_failed": batch_failed}}
    return {"out": {"batch_failed": None, "equiv": {"units": {key: {"outcome": outcome}}}}}


def test_wall_clock_8m_label_at_site_k_closes_the_base(D):
    """Amendment 2: the site whose 8M label ended at the wall-clock guard is listed; later sites are not reached."""
    sites = {"a": ["1", "2", "3", "4"], "b": ["1", "2", "3"]}
    tab = {("a", "1"): False, ("a", "2"): False, ("b", "1"): False, ("b", "2"): True, ("b", "3"): True}
    shut = {("a", "2")}
    cut, closed = D.close_walk(sites, _pl(tab), lambda b, s: (b, s) in shut)
    assert cut == {"a": ["1", "2"], "b": ["1", "2", "3"]} and closed == {"a": 1}
    recs = {"label-4M": {"k": _label("UNDECIDED")}, "label-8M": {"k": _label(batch_failed=D.WALL)}}
    assert D.closes(recs, "k", "u")
    recs["label-4M"]["k"] = _label(batch_failed=D.WALL)          # BATCH-FAILED at 4M, wall clock again at 8M
    assert D.closes(recs, "k", "u")
    # a site past the base's K-th plantable site, or past one not yet known, closes nothing
    cut, closed = D.close_walk({"b": ["1", "2", "3", "4"]}, _pl(tab), lambda b, s: s == "4")
    assert closed == {} and cut == {"b": ["1", "2", "3", "4"]}
    cut, closed = D.close_walk({"c": ["1", "2"]}, _pl({}), lambda b, s: s == "2")
    assert closed == {}


def test_4m_wall_clock_then_8m_success_leaves_the_base_open(D):
    recs = {"label-4M": {"k": _label(batch_failed=D.WALL)}, "label-8M": {"k": _label("certified-MISMATCH")}}
    assert not D.closes(recs, "k", "u")
    recs["label-8M"]["k"] = _label("UNDECIDED")
    assert not D.closes(recs, "k", "u")
    assert not D.closes({"label-4M": {"k": _label(batch_failed=D.WALL)}, "label-8M": {}}, "k", "u")


def test_heartbeat_failure_is_not_a_closure(D):
    recs = {"label-4M": {"k": _label("UNDECIDED")}, "label-8M": {"k": _label("UNDECIDED")}}
    assert not D.closes(recs, "k", "u")
    recs["label-8M"]["k"] = _label(batch_failed="Lean did not reach elab_u000")     # another BatchFailed
    assert not D.closes(recs, "k", "u")
    sites = {"a": ["1", "2", "3"]}
    cut, closed = D.close_walk(sites, _pl({("a", "1"): False, ("a", "2"): False}),
                               lambda b, s: D.closes(recs, "k", "u"))
    assert closed == {} and cut == sites


@pytest.mark.parametrize("result", ["false", "batch_failed"])
def test_preflight_failure_refuses_and_writes_no_record(D, monkeypatch, tmp_path, result):
    def fake_run(items, heartbeats):
        assert [i[0] for i in items] == [D.PREFLIGHT[0]]
        if result == "false":
            return {D.PREFLIGHT[0]: False}
        raise D.leanrun.BatchFailed("Lean did not reach sr_draw_preflight")
    monkeypatch.setattr(D, "guards", lambda: None)
    monkeypatch.setattr(D, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(D.leanrun, "run", fake_run)
    monkeypatch.setattr(D, "run_job", lambda *a, **k: pytest.fail("a Lean call after a failed preflight"))
    with pytest.raises(SystemExit, match="refused: the Lean preflight"):
        D.run(1)
    assert list(tmp_path.iterdir()) == []
    monkeypatch.setattr(D.leanrun, "run", lambda items, heartbeats: {D.PREFLIGHT[0]: True})
    assert D.preflight() is None


def test_order_txt_is_the_code(D):
    assert D.order_only() == (DRAW / "order.txt").read_text(encoding="utf-8")


def test_amendment_2_cites_the_cache_sums():
    """PREREG.md Amendment 2 cites the sha256 of draw/lean/CACHE-A2.SHA256SUMS (the 427 cached records as of the stop)
    in its bullets and, in the load-control result bullet only, the sha256 of draw/a2-control/SHA256SUMS (the
    control's records, which that file lists and which match it); no other sha256."""
    import re
    prereg = (DRAW.parent / "PREREG.md").read_text(encoding="utf-8")
    am = prereg.split("\n### Amendment 2 (", 1)[1].split("\n## Revisions of the draft\n", 1)[0]
    am = am.split("\n### Amendment 3 (", 1)[0]          # Amendment 3 (the pilot targets) cites no file of the draw
    sums = DRAW / "lean" / "CACHE-A2.SHA256SUMS"
    lines = sums.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 427
    assert [ln.split("  ", 1)[1] for ln in lines] == sorted((ln.split("  ", 1)[1] for ln in lines),
                                                            key=lambda s: s.encode())
    rules, result = am.split("\n- **Load control, result (same date; not a change to this text).**", 1)
    assert set(re.findall(r"\b[0-9a-f]{64}\b", rules)) == {hashlib.sha256(sums.read_bytes()).hexdigest()}
    ctl = DRAW / "a2-control" / "SHA256SUMS"
    assert set(re.findall(r"\b[0-9a-f]{64}\b", result)) == {hashlib.sha256(ctl.read_bytes()).hexdigest()}
    listed = dict(reversed(ln.split("  ", 1)) for ln in ctl.read_text(encoding="utf-8").splitlines())
    assert len(listed) == 6 and "CONTROL.md" in listed and "load-samples.txt" in listed
    assert {n: hashlib.sha256((ctl.parent / n).read_bytes()).hexdigest() for n in listed} == listed
    fin = sum(json.loads((ctl.parent / n).read_text(encoding="utf-8"))["out"]["batch_failed"] is None
              for n in listed if n.endswith(".json"))
    assert f"load-sensitive in practice: {fin} of the 4 closing-site label calls finished" in " ".join(result.split())


def test_sha256sums_match_the_committed_records():
    lines = (DRAW / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    names = {ln.split(maxsplit=1)[1] for ln in lines}
    for need in ("plants.json", "truth.json", "DRAW.md", "lean/label-4M.json", "lean/truth-4M.json"):
        assert need in names, need
    set_aside = {str(p.relative_to(DRAW)) for p in (DRAW / "lean" / "set-aside").glob("*/*.json")}
    assert len(set_aside) == 9 and set_aside <= names
    for ln in lines:
        h_, name = ln.split(maxsplit=1)
        assert hashlib.sha256((DRAW / name).read_bytes()).hexdigest() == h_, name


def test_check_reproduces_the_plant_list(D):
    """draw.py --check: plants.json, truth.json, DRAW.md, coverage-check.md, order.txt and SHA256SUMS recomputed from
    the committed Lean records (lean/*.json), no Lean, byte for byte."""
    want = D.outputs(D.load_records())
    bad = [p.name for p, s in want.items() if p.read_text(encoding="utf-8") != s]
    assert not bad, bad


def test_committed_records_reproduce_a2_check(D):
    """A2-CHECK.md (written from the run cache before Amendment 2 was committed) is rebuilt byte for byte from the
    committed lean/*.json: the records assembled are the 427 the check read."""
    spec = importlib.util.spec_from_file_location("sr_a2_check", DRAW / "a2_check.py")
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
        recs = D.load_records()
        assert sum(len(recs[k]) for k in D.KINDS) == 427
        assert mod.build(recs, "the run cache `lean/cache/`") == (DRAW / "A2-CHECK.md").read_text(encoding="utf-8")
    finally:
        sys.modules.pop("sr_draw_a2", None)


def test_closed_bases_as_assembled(D):
    """Amendment 2 on the committed records: the four minmod MUSCL bases close at site 1; 452 sites not reached; the
    five records made for sites after a closing site are kept and not used."""
    res = D.assemble(D.Book(D.load_records()))
    closed = {(a, b): (v["closing_site"], v["not_reached"]) for a in D.ATOMS for b, v in res["atoms"][a]["closed"].items()}
    assert closed == {("O", "k1 w15"): (1, 211), ("O", "k1 w09"): (1, 211),
                      ("C", "k1 w15"): (1, 15), ("C", "k1 w09"): (1, 15)}
    assert len(res["not_reached"]) == 452
    assert all(r["reason"] == D.CLOSED and not r["plantable"] for r in res["not_reached"])
    assert len(res["after_closing"]) == 5
    reached = {(r["atom"], r["base"]) for r in res["reached"]}
    assert {(a, b) for a, b in closed} <= reached
    s2 = [p for p in res["plants"] if "S2" in p["strata"]]
    assert len(s2) == 105


def test_supply_check_reproduces():
    """draw/SUPPLY.md, the supply check (section 8) with the power resampled on the actual draw (section 12)."""
    spec = importlib.util.spec_from_file_location("sr_supply", DRAW / "supply.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.render() == (DRAW / "SUPPLY.md").read_text(encoding="utf-8")
