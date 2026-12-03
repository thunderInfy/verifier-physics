"""The rk_box / second-method cross-check (benchmark/crosscheck_rk/; development, not a result).

* a fixed small subset of the shared items is re-run with both checkers (typed input) and must give the stored
  verdicts (well under 60 s);
* RESULTS.md and numbers.json are what report.py computes from the stored results;
* no disagreement where both decide, no key miss, at every S that was run;
* the item set is what make_items.py generates (seeded, deterministic), and its SSPRK(5,4) copy is ssp.py's;
* the seen list: tools/seen_match.py matching, SEEN.jsonl digests, and the false-match / copies-match report.
"""

import hashlib
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
HERE = ROOT / "benchmark" / "crosscheck_rk"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools"))

def _load(name, path):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


M = _load("make_items", HERE / "make_items.py")
REP = _load("crosscheck_rk_report", HERE / "report.py")
RUN = _load("crosscheck_rk_run", HERE / "run.py")
SEEN = _load("seen_match", ROOT / "tools" / "seen_match.py")

SUBSET = ["rk4/exact/p4", "rk4/exact/p5", "kutta3/exact/p2", "gill/r15/i/p4", "gill/r6/ii/p5", "rk38/r10/ii/p3",
          "sqrt2rk2/r15/i/p2", "ralston3/r15/ii/typo12#0/p3", "rk4/r15/i/scale#1/p4", "heun/r15/i/transpose#0/p2",
          "so/ssprk33_exact/p3", "so/ssprk33_d12/p3", "so/ssprk22_exact/ssp", "so/ssprk33_d12/ssp"]


def _results(S=6):
    return {r["id"]: r for r in map(json.loads, (HERE / f"results_S{S}.jsonl").read_text().splitlines())}


def test_subset_reruns_to_the_stored_verdicts():
    items = {it["id"]: it for it in RUN.load_items()}
    res = _results()
    for iid in SUBSET:
        rec = RUN.run_item(items[iid], 6, raw_runs=False)
        assert rec["typed"] == res[iid]["typed"], iid
        for who in ("ours", "second"):
            assert rec[who]["verdict"] == res[iid][who]["verdict"], (iid, who, rec[who], res[iid][who])
            assert rec[who]["seconds"] < 30, (iid, who)


def test_results_page_matches_the_stored_results():
    n = REP.numbers()
    stored = json.loads((HERE / "numbers.json").read_text())
    assert json.loads(json.dumps(n)) == stored
    assert (HERE / "RESULTS.md").read_text() == REP.render(n)
    assert n["n_run"] == n["n_items"]
    assert sum(sum(r.values()) for r in n["table_overall"].values()) + len(n["outside_3x3"]) == n["n_items"]


def test_no_disagreement_and_no_key_miss():
    n = json.loads((HERE / "numbers.json").read_text())
    assert n["disagreements"] == [] and n["stops"] == []
    assert "MISS" not in n["keyed"]["ours"] and "MISS" not in n["keyed"]["second"]
    assert n["keyed"]["exact_both_match"] == n["keyed"]["exact_items"]
    for s in n["sensitivity"].values():
        assert s["disagreements"] == []
    assert all(c["ok"] for c in n["cover_rechecks"].values())
    # the exact-witness step only added VERIFIEDs: no VERIFIED <-> REFUTED move against the earlier run
    assert n["previous_run"]["decided_flips"] == []
    assert set(n["previous_run"]["kinds"]) <= {"ours UNKNOWN->VERIFIED"}


def test_labels_name_a_method_in_the_box_and_every_entry_width():
    n = json.loads((HERE / "numbers.json").read_text())
    assert n["labels_printed_method"] == []
    items = {it["id"]: it for it in RUN.load_items()}
    for iid, r in _results().items():
        lab = r["label"]
        if lab.startswith("VERIFIED") and lab != "VERIFIED (exact as written)":
            assert lab.startswith("VERIFIED: a method in the box has order ") and "(witness: " in lab, lab
        if lab.startswith("REFUTED for every method"):
            assert lab.endswith("; every other entry exact)") and "box per entry: +-" in lab, lab
            # every box entry of the typed input is named exactly once, with its own half-width
            it = items[iid]
            prob = RUN.R.Problem({it["form"]: r["typed"]}, it["property"]["order"])
            body = lab[lab.index("box per entry: ") + 15:-len("; every other entry exact)")]
            named = {}
            for cls in body.split("; "):
                h, names = cls.split(" on ")
                for nm in names.split(", "):
                    assert nm not in named, (iid, nm)
                    named[nm] = h
            assert named == {nm: "+-" + RUN.R._halfwidth_text(hw) for nm, hw in zip(prob.names, prob.half)}, iid


def test_zero_boxes_row():
    z = json.loads((HERE / "zero_boxes.json").read_text())
    assert z["S"] == 6 and z["entries"] == z["entries_structural"] + z["entries_boxed"]
    assert len(z["items_rerun"]) == len(z["runs"])
    for iid, run in z["runs"].items():
        assert run["boxed"], iid
        assert ((run["ours"] != run["ours_typed"]) + (run["second"] != run["second_typed"])
                == sum(c.startswith(iid + " ") for c in z["changed"]))


def test_required_item_typo_with_1_0_and_0_0_is_refuted():
    r = _results()["so/ssprk33_d12w_typo/p3"]
    assert "1.0" in json.dumps(M.so_decimal(M.SO_SSP33, True))
    assert r["second"]["verdict"] == "REFUTED"
    assert r["ours"]["verdict"] in ("REFUTED", "UNKNOWN")        # never VERIFIED; see RESULTS.md for ours


def test_item_set_is_regenerated_identically():
    items, _ = M.butcher_items()
    items += M.so_items()
    stored = (HERE / "items.jsonl").read_text().splitlines()
    assert [json.dumps(it, sort_keys=True) for it in items] == stored


def test_ssprk54_copy_is_ssp_py():
    from physverify.schemes import ssp
    assert M.SO_SSP54_STORED == ssp.METHODS["ssprk54"]["shu_osher"]


def test_exact_rounding_in_q_sqrt2():
    assert M.round_places(M.SQ2 / 2, 15) == "0.707106781186548"
    assert M.round_places(-M.SQ2 / 2, 6) == "-0.707107"
    assert M.round_places(M.Q2("1/8"), 2) == "0.12"         # half-even
    assert M.round_places(M.Q2("3/8"), 2) == "0.38"


def _rk4(d):
    t = M.TABLEAUX["rk4"]
    return {"butcher": M.rounded(t, d, "i")}


def test_seen_match_copies_and_different_methods():
    exact = {"butcher": {"A": [["0", "0", "0", "0"], ["1/2", "0", "0", "0"], ["0", "1/2", "0", "0"],
                               ["0", "0", "1", "0"]], "b": ["1/6", "1/3", "1/3", "1/6"]}}
    for d in (6, 10, 15):
        assert SEEN.match(exact, _rk4(d))
        for e in (6, 10, 15):
            assert SEEN.match(_rk4(d), _rk4(e))
    r38 = {"butcher": M.rounded(M.TABLEAUX["rk38"], 6, "i")}
    assert not SEEN.match(_rk4(6), r38)
    so22 = {"shu_osher": {"alpha": [["1"], ["1/2", "1/2"]], "beta": [["1"], ["0", "1/2"]]}}
    heun = {"butcher": {"A": [["0", "0"], ["1", "0"]], "b": ["1/2", "1/2"]}}
    assert SEEN.match(so22, heun)                   # the same method in two forms
    # a stage permutation of RK4 (stages 2 and 3 swapped in a lower-triangular-preserving way is impossible;
    # reorder the c = 1/2 stages via the canonical sort): same normal form for the same layout
    assert SEEN.normalize(exact) == SEEN.normalize(json.loads(json.dumps(exact)))


def test_seen_list_and_report():
    rows = [json.loads(x) for x in (ROOT / "benchmark" / "artifacts" / "SEEN.jsonl").read_text().splitlines()]
    for r in rows:
        assert r["sha256"] == SEEN.digest(r["normalized"])
    names = {r["name"] for r in rows}
    for need in ("so/ssprk54_stored", "so/ssprk54_printed", "ssprk54/nodepy", "ssprk54/nodepy15", "kutta_merson/exact",
                 "rk4/exact", "so/ssprk22_exact", "so/ssprk33_exact", "gill/r15/i"):
        assert need in names, need
    assert not any("typo" in n or "#" in n for n in names)          # no mutants
    rep = json.loads((HERE / "seen_report.json").read_text())
    for d in ("6", "10", "15"):
        assert rep["false_matches"][d]["false_matches"] == []
    for fam, c in rep["copies_match"].items():
        if fam != "ssprk54":
            assert c["non_matching_pairs"] == [], fam


@pytest.mark.parametrize("bad", [{"butcher": {"A": [["0", "1"], ["1", "0"]], "b": ["1/2", "1/2"]}}])
def test_seen_refuses_implicit(bad):
    with pytest.raises(ValueError):
        SEEN.normalize(bad)


def test_typed_entry_sha_on_page():
    sha = hashlib.sha256((ROOT / "physverify" / "typed_entry.py").read_bytes()).hexdigest()
    assert sha in (HERE / "RESULTS.md").read_text()



def test_cover_recheck_confirms_and_catches_a_bad_certificate():
    it = {i["id"]: i for i in RUN.load_items()}["so/ssprk33_d12_typo/p3"]
    res, full = RUN.run_second(it["form"], it["raw"], it["property"])
    assert res["verdict"] == "REFUTED" and "covered by" in res["reason"]
    cert = full["certificate"]
    assert RUN.recheck_cover(it["form"], it["raw"], 3, cert)["ok"]
    stored = json.loads((HERE / "covers_raw.json").read_text())["so/ssprk33_d12_typo/p3"]
    assert stored["ok"] and stored["pieces"] == len(cert["pieces"])
    short = dict(cert, pieces=cert["pieces"][1:])                       # a hole in the cover
    assert not RUN.recheck_cover(it["form"], it["raw"], 3, short)["tile_B"]
    dup = dict(cert, pieces=cert["pieces"] + cert["pieces"][:1])        # overlapping pieces
    assert not RUN.recheck_cover(it["form"], it["raw"], 3, dup)["ok"]
    # every piece names row 1's consistency condition, alpha[1][0] = 1 exactly: met, so never excluded
    pcs = json.loads(json.dumps(cert["pieces"]))
    for p in pcs:
        p["condition"] = "consistency row 1: sum_k alpha[1,k] = 1"
    bad = RUN.recheck_cover(it["form"], it["raw"], 3, dict(cert, pieces=pcs))
    assert bad["tile_B"] and bad["excluded_on_pieces"] == 0 and not bad["ok"]
