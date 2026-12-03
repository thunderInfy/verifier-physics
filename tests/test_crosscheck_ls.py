"""The limiter / stencil cross-check (benchmark/crosscheck_ls/, development, not a result).

Reads files only; no checker is run here (CI stays fast):
* items.jsonl is the committed item set (its sha256 is the recorded one, and make_items.py rebuilds it byte for byte);
* no item comes from a forbidden operator (ulp_1, paired invariant-preserving edits), checked on the items themselves;
* numbers.json agrees with results.jsonl (report.compute recomputed) and RESULTS.md cites the item hash;
* the adapter's text rendering and the SEEN rows.
"""

from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction as F
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
HERE = ROOT / "benchmark" / "crosscheck_ls"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools"))

import make_items as M          # noqa: E402
import report as REP            # noqa: E402

ITEMS = [json.loads(x) for x in (HERE / "items.jsonl").read_text().splitlines()]


def test_items_hash_matches_the_recorded_one():
    rec = (HERE / "items.sha256").read_text().split()[0]
    assert hashlib.sha256((HERE / "items.jsonl").read_bytes()).hexdigest() == rec
    assert json.loads((HERE / "objects.json").read_text())["items_sha256"] == rec


def test_make_items_rebuilds_the_committed_set():
    items, _, _ = M.build()
    text = "".join(json.dumps(it, sort_keys=True) + "\n" for it in items)
    assert text == (HERE / "items.jsonl").read_text()


def test_ids_unique_and_operators_allowed():
    assert len({it["id"] for it in ITEMS}) == len(ITEMS)
    for it in ITEMS:
        allowed = M.OPERATORS_L if it["type"] == "L" else M.OPERATORS_S
        assert it["operator"] == "none" or it["operator"] in allowed, it["id"]
        assert it["operator"] not in M.FORBIDDEN_OPS
        assert "ulp" not in it["operator"]
        assert (it["operator"] == "none") == (it["variant"] != "mutant")


def _leaf_texts(it):
    raw = it["raw"]
    if it["type"] == "S":
        return {(k, j): t for k, row in raw["weights"].items() for j, t in enumerate(row)}
    return {tuple(p): t for p, t, _, _ in M.leaves(raw["phi"])}


def _base(it):
    """The 15-place copy (or the exact item) the mutant was made from."""
    obj = M.LIMITERS[it["source"]] if it["type"] == "L" else M.STENCILS[it["source"]]
    if it["type"] == "L":
        return {"phi": M.render_tree(obj["tree"], M.how_round(15)), "form": obj["form"]}
    return {"weights": M.render_weights(obj["w"], M.how_round(15))}


@pytest.mark.parametrize("it", [i for i in ITEMS if i["variant"] == "mutant"], ids=lambda i: i["id"])
def test_mutant_is_one_allowed_edit(it):
    op, mut = it["operator"], it["mutation"]
    base = dict(it, raw=_base(it))
    if op in ("clamp", "shift"):
        return _check_syntactic(it, base)
    if op == "sign" and it["type"] == "L":
        assert json.dumps(M.get_at(it["raw"]["phi"], mut["where"])) == json.dumps({"neg": {"const": mut["from"]}})
        return
    a, b = _leaf_texts(base), _leaf_texts(it)
    assert a.keys() == b.keys()
    changed = [k for k in a if a[k] != b[k]]
    if op == "swap":
        assert len(changed) == 2
        (p, q) = changed
        assert a[p] == b[q] and a[q] == b[p] and F(a[p]) != F(a[q])
        if it["type"] == "S":          # different powers of nu: the row sum sum_k c_k changes
            assert p[1] != q[1]
            col = lambda W, j: sum(F(row[j]) for row in W.values() if j < len(row))   # noqa: E731
            for j in (p[1], q[1]):
                assert col(base["raw"]["weights"], j) != col(it["raw"]["weights"], j)
        else:                          # different min/max arguments
            groups = {tuple(pp): g for pp, _, g, _ in M.leaves(base["raw"]["phi"])}
            assert groups[p] != groups[q]
        return
    assert len(changed) == 1, it["id"]
    old, new = a[changed[0]], b[changed[0]]
    assert F(old) != F(new)
    assert not M.is_ulp1(old, new), it["id"]
    d = abs(F(new) - F(old))
    assert d != F(1, 10 ** M.places(old)) and d != F(1, 10 ** max(M.places(new), 1))


def _check_syntactic(it, base):
    if it["operator"] == "shift":
        bw, w = base["raw"]["weights"], it["raw"]["weights"]
        assert sorted(bw.values()) == sorted(w.values()) and len(set(bw) ^ set(w)) == 2
        moved = (set(bw) - set(w)).pop(), (set(w) - set(bw)).pop()
        assert abs(int(moved[0]) - int(moved[1])) == 1 and bw[moved[0]] == w[moved[1]]
    else:
        node = M.get_at(base["raw"]["phi"], it["mutation"]["where"])
        assert json.dumps(node, sort_keys=True) == json.dumps(it["mutation"]["from"], sort_keys=True)
        (k, args), = node.items()
        assert k in ("min", "max") and len(args) >= 2


def test_no_ulp1_detector_is_live():
    assert M.is_ulp1("0.500000000000000", "0.500000000000001")
    assert M.is_ulp1("1.25", "1.24")
    assert not M.is_ulp1("0.500000000000000", "0.500000000000010")


def test_round_and_short_texts():
    assert M.round_places(F(1, 3), 6) == "0.333333" and M.round_places(F(-1, 2), 6) == "-0.500000"
    assert M.round_places(F(5, 2 * 10 ** 7), 6) == "0.000000"        # 0.00000025 -> half-even down
    assert M.short_text(F(5, 4)) == "1.25" and M.short_text(F(-1, 2)) == "-0.5"


def test_adapter_text_rendering():
    import importlib.util
    spec = importlib.util.spec_from_file_location("crosscheck_ls_run", HERE / "run.py")
    run = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(run)
    t = {"max": [{"const": "0"}, {"min": [{"mul": [{"const": "2"}, {"var": "r"}]},
                                          {"mul": [{"const": "1/2"}, {"add": [{"const": "1"}, {"var": "r"}]}]},
                                          {"const": "2"}]}]}
    assert run.tree_text(t) == "max(0, min((2 * r), min(((1/2) * (1 + r)), 2)))"
    assert run.tree_text({"neg": {"const": "0.25"}}) == "(-0.25)"
    assert run.type_const("0.5", "L") == ("1/2", False)
    assert run.type_const("0.500000", "S") == ("0.500000", True)


def test_numbers_json_agrees_with_results():
    stored = json.loads((HERE / "numbers.json").read_text())
    fresh = REP.compute()
    for k, v in fresh.items():
        assert stored[k] == json.loads(json.dumps(v)), k
    assert stored["results"] == stored["items"] == len(ITEMS)
    assert stored["sha256"]["benchmark/crosscheck_ls/items.jsonl"] == (HERE / "items.sha256").read_text().split()[0]
    assert stored["sha256"]["benchmark/crosscheck_ls/results.jsonl"] == \
        hashlib.sha256((HERE / "results.jsonl").read_bytes()).hexdigest()
    for iid in stored["disagreements"]:
        assert iid in stored["classification"]


def test_results_md_cites_the_hashes_and_says_development():
    md = (HERE / "RESULTS.md").read_text()
    assert "DEVELOPMENT, NOT A RESULT" in md.splitlines()[2]
    assert (HERE / "items.sha256").read_text().split()[0] in md
    assert hashlib.sha256((HERE / "results.jsonl").read_bytes()).hexdigest() in md


def test_seen_rows():
    import seen_match as SM
    rows = [json.loads(x) for x in (HERE / "SEEN_append.jsonl").read_text().splitlines()]
    assert rows and all(r["sha256"] == SM.digest(r["normalized"]) for r in rows)
    assert not any("#" in r["name"] for r in rows)                  # no mutants, as for the Runge-Kutta rows
    assert set(rows[0]) == {"digits", "family", "name", "normalized", "sha256", "source", "variant"}
    rep = json.loads((HERE / "seen_report.json").read_text())
    assert rep["n_objects"] == len({it["id"].rsplit("/", 1)[0] for it in ITEMS})
    for d in ("6", "10", "15", "all"):
        assert rep["false_matches"][d]["false_matches"] == []


def test_designed_after_ids_and_the_before_after_run():
    """designed_after.json names the 18 items the 2026-12-03 stencil-door change was designed after; every verdict
    that moved in the re-run is one of them (ours, from UNKNOWN), and there is no DISAGREE."""
    da = json.loads((HERE / "designed_after.json").read_text())
    ids = {it["id"] for it in ITEMS}
    assert len(da["ids"]) == len(set(da["ids"])) == 18 and set(da["ids"]) <= ids
    assert da["items_sha256"] == (HERE / "items.sha256").read_text().split()[0]
    stored = json.loads((HERE / "numbers.json").read_text())
    pr = stored["previous_run"]
    assert pr and {x["id"] for x in pr["changes"]} <= set(da["ids"])
    assert all(x["before"] == "UNKNOWN" and x["who"] == "ours" for x in pr["changes"])
    assert not stored["disagreements"]
