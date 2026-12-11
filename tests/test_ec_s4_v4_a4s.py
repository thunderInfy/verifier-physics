"""EC s4 reader v4, A4 amendment: mutation survivors closed, an unranked type refused, not a crash (entry
benchmark/prereg/20261211T220131Z-ec-s4-v4-a4-amendment-survivors-rank-refusal.md). The entry pin, the reader trees,
the toy tree, the six toys against the entry, the two refusals that replaced crashes, the record of the A3' refusal
text (the check that kills refusal_text_replaced), the Julia check, the STEP 2 record against the allowlist
amendment's record and the mutation records. Toys only; no key."""
import hashlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from conftest import prereg_index

ROOT = Path(__file__).resolve().parents[1]
EC = ROOT / "benchmark" / "ec_s4"
V4 = EC / "v4"
SV = V4 / "out" / "a4" / "sv"
PREREG = ROOT / "benchmark" / "prereg"
ENTRY = PREREG / "20261211T220131Z-ec-s4-v4-a4-amendment-survivors-rank-refusal.md"
ENTRY_SHA = "3352c8205d65fe70be705aba523eb1c56af848c6cf9544006195a31e00793343"
PREV_SHA = "21c4864f2921adcdaefedf41172fb85571dcc9f0b9ebfdfe1b98a1174a1af31d"
RECORD = "9dbe990532fc14ad5d8196402946f0a98704f373"
FROZEN_TREE = "9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad"
V4_READER_TREE = "78c16a76ac4f0dfdb98f9e69ad3718a665a7e456"
NAMES = ("ec_poly", "ec_jl", "ec_pm", "ec_reader", "ec_interval", "ec_check", "ec_recheck", "ec_m4", "tripwire",
         "tripwire_a3", "tripwire_v4", "draft_env", "v4_env", "run_toys", "run_toys_v4", "muladd_prepass",
         "svector_ctor", "run_toys_a2", "make_toys_a2", "mutate_a2", "step2_a2", "overload_a4", "run_toys_a4",
         "make_toys_a4", "mutate_a4", "step2_a4", "julia_point_a4", "make_toys_a4n", "mutate_a4n", "make_toys_a4v",
         "mutate_a4v", "julia_sliver_a4v", "make_toys_a4l", "mutate_a4l", "julia_allowlist_a4l", "make_toys_a4s",
         "julia_survivors_a4s")
ENTRIES = ["Y1", "Y2", "Y3", "Y4", "Y5", "Y6"]
TOYS = V4 / "toys" / "a4s"
# the survivors of the allowlist amendment's rounds (out/a4/al/RESULTS_AL.md) and the crash kills there
SURVIVORS = {"region_check_off", "margin_off", "mpmath_check_off", "q_list_open", "narrow_unused",
             "refusal_text_replaced", "thr_literal_check_off", "nb_type_open", "al_defmacro_open"}


@pytest.fixture(scope="module")
def a4():
    saved = {m: sys.modules.pop(m) for m in NAMES if m in sys.modules}
    path = list(sys.path)
    sys.path.insert(0, str(V4))
    try:
        import overload_a4 as A
        import run_toys_a4 as RT
        import make_toys_a4s as MS
        assert Path(A.C.__file__).resolve().parent == V4 / "reader"
        yield SimpleNamespace(A=A, RT=RT, TW=A.TW, MS=MS)
    finally:
        for m in NAMES:
            sys.modules.pop(m, None)
        sys.modules.update(saved)
        sys.path[:] = path


def manifest():
    return json.loads((TOYS / "MANIFEST.json").read_text())["toys"]


# ------------------------------------------------------------------------------------------------ entry and trees

def test_entry():
    text = ENTRY.read_text()
    assert hashlib.sha256(ENTRY.read_bytes()).hexdigest() == ENTRY_SHA
    first = text.splitlines()[0]
    assert first.startswith("- 2026-12-11 AMEND EC S4 READER V4 A4, MUTATION SURVIVORS CLOSED")
    assert "(main wrong on a new toy: no;" in first
    assert PREV_SHA in text and RECORD in text and FROZEN_TREE in text and V4_READER_TREE in text
    for tid in ENTRIES:
        assert f"  {tid} " in text, tid
    assert ENTRY.name in prereg_index().render()


def test_reader_trees_untouched(a4):
    T = a4.TW.A2
    assert T.files_tree_hash(EC / "reader") == FROZEN_TREE
    assert T.files_tree_hash(V4 / "reader") == V4_READER_TREE


def test_toy_tree_is_what_make_toys_a4s_writes(tmp_path, a4):
    a4.MS.OUT = tmp_path / "a4s"
    try:
        assert a4.MS.write() == 6
    finally:
        a4.MS.OUT = TOYS
    have = {str(p.relative_to(TOYS)): p.read_bytes() for p in TOYS.rglob("*") if p.is_file()}
    want = {str(p.relative_to(tmp_path / "a4s")): p.read_bytes() for p in (tmp_path / "a4s").rglob("*")
            if p.is_file()}
    assert have == want


# ------------------------------------------------------------------------------------------------ the toys and the fix

def test_a4s_toys_match_the_entry(a4):
    m = manifest()
    assert [t["entry"] for t in m] == ENTRIES
    bad = {}
    for t in m:
        g = a4.RT.run_one(a4.A, a4.A.check_key, a4.A.combine, TOYS, t, "v4a4", a4.A)
        c = a4.RT.checks(t, g, None)
        if not all(c.values()):
            bad[t["entry"]] = (g["counted"], sorted(k for k, ok in c.items() if not ok))
        if g["counted"] == "UNKNOWN":
            assert not {x for x in g["counted_tags"] if x.startswith("overload:package-math:")}, t["id"]
            assert g["label"] == [], t["id"]
    assert bad == {}
    assert "a3_refusal" in {k for t in m for k in t["expected"]}


def test_unranked_type_and_non_literal_threshold_are_refused(a4):
    A, J = a4.A, a4.A.J
    with pytest.raises(A.Refuse, match="the comparison type Foo has no rank"):
        A._rank("Foo")
    with pytest.raises(A.Refuse, match="no rank"):
        A.types_text({"Float64", "Foo"})
    with pytest.raises(A.Refuse, match="threshold LN.thr is not a literal"):
        A._inline_threshold(J.N("field", J.N("id", "LN"), "thr"))
    assert [A._rank(t) for t in ("Int64", "Float16", "Float32", "Float64", "BigFloat")] == [0, 1, 2, 3, 4]
    assert "RANK.get" not in (V4 / "overload_a4.py").read_text()


def test_a3_refusal_text_is_in_the_record():
    """The record check that kills refusal_text_replaced (entry part 2, Y2; part 3): when A3' and A4 both refuse, the
    certificate keeps A3''s text, not A4's."""
    toys = json.loads((SV / "toys_a4.json").read_text())
    y2 = next(x for x in toys["a4s"] if x["id"] == "switch_not_in_q_list")
    details = y2["v4a4"]["a3_refusals"]
    assert any("is neither x == y nor ((x - y)/(x + y))^2 < K" in d for d in details), details
    assert not any("A4:" in d for d in details), details
    assert y2["checks"]["a3_refusal"] is True and y2["pass"]


def test_julia_on_the_boundary_toys():
    rec = json.loads((SV / "julia_survivors_a4s.json").read_text())
    assert rec["ran"] and rec["version"] == "1.10.14"
    c = rec["checks"]
    assert set(c) == {"JR", "JM", "JP", "JD"}
    assert c["JR"]["series_branch"] == "true" and float(c["JR"]["u"]) < 0.8
    assert c["JM"]["series_branch"] == "true" and c["JM"]["u"] == c["JM"]["thr"] == "0.7511111111111111"
    assert c["JM"]["exact_q_above_thr"] == "true" and c["JM"]["exact_q_within_margin"] == "true"
    assert float(c["JP"]["value"]) == 1.0e-45 and float(c["JP"]["big_minus_log_mean"]) == 1.0e-45
    assert c["JD"]["value"] == c["JD"]["twice_log_mean"] != c["JD"]["log_mean"]
    sys.path.insert(0, str(V4))
    try:
        import julia_survivors_a4s as JS
        j = JS.run()
    finally:
        sys.path.remove(str(V4))
        sys.modules.pop("julia_survivors_a4s", None)
        sys.modules.pop("julia_point_a4", None)
    if j.get("julia") is None:
        pytest.skip("no Julia")
    assert j["checks"] == c


# ------------------------------------------------------------------------------------------------ records

def test_step2_record_against_the_allowlist_record():
    ad = json.loads((SV / "sv_diff.json").read_text())
    assert ad["record"] == RECORD
    assert set(ad["toys"]) == {"a4", "a4n", "a4v", "a4l", "a2", "a1", "a5", "a3prime"}
    assert all(v == [] for v in ad["toys"].values()) and all(v == 0 for v in ad["label_text_changed"].values())
    assert all(v == [] for v in ad["a4_refusal_changed"].values())
    assert ad["frozen_toys"] == [] and ad["c3"] == [] and set(ad["r2"]) == {"A", "B", "C"}
    assert all(v == [] for v in ad["r2"].values()) and ad["coverage_loss"] == []
    assert {b: (v["record"], v["now"]) for b, v in ad["series_branch_lost"].items()} == \
        {"A": (27, 27), "B": (12, 12), "C": (7, 7)}
    toys = json.loads((SV / "toys_a4.json").read_text())
    for w in ("a4s", "a4l", "a4n", "a4v"):
        assert all(x["pass"] for x in toys[w]), w
    assert [x["id"] for x in toys["a4"] if not x["pass"]] == ["sqrt_ext_override_wrong"]    # A4's reported miss M6
    main = json.loads((SV / "a4s_on_main.json").read_text())
    assert main["record"] == RECORD and all(all(x["checks"].values()) for x in main["rows"])


def test_mutation_records():
    rounds = {"a4_mutation_all.json": 23, "a4n_mutation_R4.json": 10, "a4v_mutation.json": 10,
              "a4l_mutation.json": 7}
    seen = set()
    for name, n in rounds.items():
        m = json.loads((SV / name).read_text())
        assert m["sets"] == ["a4", "a4n", "a4v", "a4l", "a4s"] and len(m["mutants"]) == n, name
        assert all(r["killed"] for r in m["mutants"]), name
        assert [r["id"] for r in m["mutants"] if r["by"] == ["crash"]] == [], name
        seen |= {r["id"] for r in m["mutants"]} & SURVIVORS
    assert seen == SURVIVORS
    by = {r["id"]: r["by"] for r in json.loads((SV / "a4_mutation_all.json").read_text())["mutants"]}
    assert "a4s/switch_not_in_q_list" in by["refusal_text_replaced"]
    assert "a4s/narrow_domain_no_allowance" in by["narrow_unused"]
    assert "a4s/margin_boundary_witness" in by["margin_off"]
    assert "a4s/region_series_branch_witness" in by["region_check_off"]
    assert "a4s/mpmath_disagrees" in by["mpmath_check_off"]
    assert "a4s/switch_not_in_q_list" in by["q_list_open"]
    n = {r["id"]: r["by"] for r in json.loads((SV / "a4n_mutation_R4.json").read_text())["mutants"]}
    assert {"a4v/thr_name_foo_call", "a4l/thr_name_int64_call"} <= set(n["nb_type_open"])
    lm = {r["id"]: r["by"] for r in json.loads((SV / "a4l_mutation.json").read_text())["mutants"]}
    assert "a4s/package_macro_on_definition" in lm["al_defmacro_open"]


def test_results_file():
    t = (SV / "RESULTS_SV.md").read_text()
    assert t.startswith("main wrong on a new toy: no\n")
    assert "hypothesis excludes the nearly-equal-states region" in t
    assert "Coverage loss (VERIFIED or VERIFIED-UNDER -> UNKNOWN on a case or an earlier toy): 0" in t
    assert "## Equivalents table" in t
