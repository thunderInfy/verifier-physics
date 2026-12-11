"""EC s4 reader v4, A4 amendment: the helper body is read by an allowlist (entry
benchmark/prereg/20261211T201116Z-ec-s4-v4-a4-amendment-body-allowlist.md). The entry pin, the reader trees, the toy
tree, the 12 toys against the entry, the allowlist on scratch sources, the deleted blocklist, the Julia check of the
toys main read wrongly, the STEP 2 record against main's record and the mutation records. Toys only; no key."""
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
AL = V4 / "out" / "a4" / "al"
PREREG = ROOT / "benchmark" / "prereg"
ENTRY = PREREG / "20261211T201116Z-ec-s4-v4-a4-amendment-body-allowlist.md"
ENTRY_SHA = "21c4864f2921adcdaefedf41172fb85571dcc9f0b9ebfdfe1b98a1174a1af31d"
PREV_SHA = "570207d3ec81f72817f9980fcfaa964681c3d6b0cbf8e6a361977c96984c4f46"
RECORD = "07fdab641085e92683f89d0b8ef91b6c728e9f00"
FROZEN_TREE = "9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad"
V4_READER_TREE = "78c16a76ac4f0dfdb98f9e69ad3718a665a7e456"
NAMES = ("ec_poly", "ec_jl", "ec_pm", "ec_reader", "ec_interval", "ec_check", "ec_recheck", "ec_m4", "tripwire",
         "tripwire_a3", "tripwire_v4", "draft_env", "v4_env", "run_toys", "run_toys_v4", "muladd_prepass",
         "svector_ctor", "run_toys_a2", "make_toys_a2", "mutate_a2", "step2_a2", "overload_a4", "run_toys_a4",
         "make_toys_a4", "mutate_a4", "step2_a4", "julia_point_a4", "make_toys_a4n", "mutate_a4n", "make_toys_a4v",
         "mutate_a4v", "julia_sliver_a4v", "make_toys_a4l", "mutate_a4l", "julia_allowlist_a4l")
ENTRIES = [f"Z{i}" for i in range(1, 13)]
KW = dict(name="flux_toy", direction="orientation")
TOYS = V4 / "toys" / "a4l"


@pytest.fixture(scope="module")
def a4():
    saved = {m: sys.modules.pop(m) for m in NAMES if m in sys.modules}
    path = list(sys.path)
    sys.path.insert(0, str(V4))
    try:
        import overload_a4 as A
        import run_toys_a4 as RT
        import make_toys_a4 as MT
        import make_toys_a4l as ML
        assert Path(A.C.__file__).resolve().parent == V4 / "reader"
        yield SimpleNamespace(A=A, RT=RT, TW=A.TW, MT=MT, ML=ML)
    finally:
        for m in NAMES:
            sys.modules.pop(m, None)
        sys.modules.update(saved)
        sys.path[:] = path


def manifest():
    return json.loads((TOYS / "MANIFEST.json").read_text())["toys"]


def refusals(a4, math):
    r = a4.A.check_key(a4.MT.files(math), "src/flux.jl", "euler1d", **KW)
    return r["verdict"], [x["a4"] for x in r["certificate"]["a4"]["refusals"]]


# ------------------------------------------------------------------------------------------------ entry and trees

def test_entry():
    text = ENTRY.read_text()
    assert hashlib.sha256(ENTRY.read_bytes()).hexdigest() == ENTRY_SHA
    assert text.splitlines()[0].startswith("- 2026-12-11 AMEND EC S4 READER V4 A4, THE HELPER BODY IS READ BY AN "
                                           "ALLOWLIST")
    assert PREV_SHA in text and RECORD in text and FROZEN_TREE in text and V4_READER_TREE in text
    for tid in ENTRIES:
        assert f"  {tid} " in text, tid
    assert ENTRY.name in prereg_index().render()


def test_reader_trees_untouched(a4):
    T = a4.TW.A2
    assert T.files_tree_hash(EC / "reader") == FROZEN_TREE
    assert T.files_tree_hash(V4 / "reader") == V4_READER_TREE


def test_toy_tree_is_what_make_toys_a4l_writes(tmp_path, a4):
    a4.ML.OUT = tmp_path / "a4l"
    try:
        assert a4.ML.write() == 12
    finally:
        a4.ML.OUT = TOYS
    have = {str(p.relative_to(TOYS)): p.read_bytes() for p in TOYS.rglob("*") if p.is_file()}
    want = {str(p.relative_to(tmp_path / "a4l")): p.read_bytes() for p in (tmp_path / "a4l").rglob("*")
            if p.is_file()}
    assert have == want


# ------------------------------------------------------------------------------------------------ the toys

def test_a4l_toys_match_the_entry(a4):
    m = manifest()
    assert [t["entry"] for t in m] == ["Z1", "Z2", "Z3", "Z4", "Z5", "Z6", "Z7", "Z8", "Z9", "Z10", "Z11", "Z12"]
    bad = {}
    for t in m:
        g = a4.RT.run_one(a4.A, a4.A.check_key, a4.A.combine, TOYS, t, "v4a4", a4.A)
        c = a4.RT.checks(t, g, None)
        if not all(c.values()):
            bad[t["entry"]] = (g["counted"], sorted(k for k, ok in c.items() if not ok))
        if g["counted"] == "UNKNOWN":
            assert not {x for x in g["counted_tags"] if x.startswith("overload:package-math:")}, t["id"]
            assert g["label"] == [] and "a4_refusal" in c, t["id"]
    assert bad == {}


# ------------------------------------------------------------------------------------------------ the allowlist

def test_blocklist_deleted(a4):
    for name in ("FORBIDDEN_NEAR", "_check_near", "_rebinds"):
        assert not hasattr(a4.A, name), name
    src = (V4 / "overload_a4.py").read_text()
    assert "closure parameter at line" not in src and '("innerfunction", "try")' not in src   # N4's scope scan


def test_allowlist_names_the_node_kind(a4):
    LS = a4.ML.LS
    cases = [
        (LS(near="        local s = u\n"), "local at line 5"),
        (LS(log="    return (x - y) / log(x / y) * C\n"), "name C"),            # an earlier rule (_tree) on the log side
        (LS(near="        s = u * C\n"), "name C is not bound before line 5"),     # the allowlist on the series side
        ("@inline function ln_mean(x, y)\n    z = (x - y) / (x + y)\n    u = z * z\n    if u < 1.0e-6\n"
         "        return (x + y) / 2\n        s = u\n    else\n        return (x - y) / log(x / y)\n    end\nend\n",
         "statement after a return at line 6"),
        (LS(lead="    t = sqrt(x)\n"), "call to sqrt"),
        (LS(lead="    t = x > y ? x : y\n"), "if at line 2"),
        (LS(near="        s = Base.log(u)\n"), "call at line 5"),
        (LS(lead="    t = zero(push!([], x))\n"), "zero with these arguments"),
        (LS(near="        s = [u][1]\n"), "index at line 5"),
        (LS(lead="    log = 2.0\n"), "assignment to log"),
        (LS(near="        for k in 1:2\n        end\n"), "for at line 5"),
    ]
    for math, cause in cases:
        v, why = refusals(a4, math)
        assert v == "UNKNOWN" and any(cause in w for w in why), (cause, why)


def test_allowlist_admits_what_it_models(a4):
    LS = a4.ML.LS
    for math in (LS(series="        return (x + y) / (2 + 2 * u * (1 // 3))\n"),        # integer // on the series side
                 LS(sig="ln_mean(x::RealT, y::RealT) where {RealT <: Real}",
                    series="        return (x + y) / (2 + convert(RealT, 2 / 3) * u)\n"),
                 LS(log="    return oftype(x, x - y) / log(x / y)\n"),
                 "@noinline function ln_mean(x, y)\n    if abs(x - y) < 1.0e-8\n        return x\n    end\n"
                 "    return (x - y) / log(x / y)\nend\n"):
        r = a4.A.check_key(a4.MT.files(math), "src/flux.jl", "euler1d", **KW)
        assert r["verdict"] == "VERIFIED-UNDER", (math, [x["a4"] for x in r["certificate"]["a4"]["refusals"]])


def test_julia_on_the_toys_main_read_wrongly():
    rec = json.loads((AL / "julia_allowlist_a4l.json").read_text())
    assert rec["ran"] and rec["version"] == "1.10.14"
    c = rec["checks"]
    assert set(c) == {"J1", "J2", "J3", "J4", "J5"}
    for k in ("J1", "J2", "J3", "J5"):
        assert c[k]["is_log_mean"] is False and c[k]["is_instead"] is True, k
    assert c["J4"]["throws"] == "InexactError"
    sys.path.insert(0, str(V4))
    try:
        import julia_allowlist_a4l as JA
        j = JA.run()
    finally:
        sys.path.remove(str(V4))
        sys.modules.pop("julia_allowlist_a4l", None)
        sys.modules.pop("julia_point_a4", None)
    if j.get("julia") is None:
        pytest.skip("no Julia")
    assert {k: v.get("value") or v.get("throws") for k, v in j["checks"].items()} == \
        {k: v.get("value") or v.get("throws") for k, v in c.items()}


# ------------------------------------------------------------------------------------------------ records

def test_step2_record_against_main():
    ad = json.loads((AL / "al_diff.json").read_text())
    assert ad["record"] == RECORD
    assert set(ad["toys"]) == {"a4", "a4n", "a4v", "a2", "a1", "a5", "a3prime"}
    assert all(v == [] for v in ad["toys"].values()) and all(v == 0 for v in ad["label_text_changed"].values())
    assert ad["frozen_toys"] == [] and ad["c3"] == [] and set(ad["r2"]) == {"A", "B", "C"}
    assert all(v == [] for v in ad["r2"].values()) and ad["coverage_loss"] == []
    assert {b: (v["record"], v["now"]) for b, v in ad["series_branch_lost"].items()} == \
        {"A": (27, 27), "B": (12, 12), "C": (7, 7)}
    # the A4 refusal causes that changed are the six the entry predicted (part 4)
    assert {(w, x["id"]) for w, xs in ad["a4_refusal_changed"].items() for x in xs} == {
        ("a4", "lnmean_series_loop"), ("a4n", "thr_name_inner_function"), ("a4n", "thr_name_let_shadow"),
        ("a4v", "thr_name_global_decl"), ("a4v", "arg_rebound_before_switch"), ("a4v", "arg_rebound_after_q")}
    toys = json.loads((AL / "toys_a4.json").read_text())
    for w in ("a4l", "a4n", "a4v"):
        assert all(x["pass"] for x in toys[w]), w
    assert [x["id"] for x in toys["a4"] if not x["pass"]] == ["sqrt_ext_override_wrong"]    # A4's reported miss M6
    main = {x["id"]: x["counted"] for x in json.loads((AL / "a4l_on_main.json").read_text())["rows"]}
    assert main.pop("thr_name_int64_call") == "UNKNOWN" and set(main.values()) == {"VERIFIED-UNDER"}


def test_mutation_records():
    m = json.loads((AL / "a4_mutation.json").read_text())
    assert m["toys"] == 41 and len(m["mutants"]) == 23
    surv = {r["id"] for r in m["mutants"] if not r["killed"]}
    assert surv == {"thr_literal_check_off", "region_check_off", "margin_off", "mpmath_check_off", "q_list_open",
                    "narrow_unused", "refusal_text_replaced"}
    by = {r["id"]: r["by"] for r in m["mutants"]}
    assert by["near_check_off"] == ["lnmean_series_loop"]          # re-pointed to the allowlist's series side
    m = json.loads((AL / "a4_mutation_all.json").read_text())
    assert m["toys"] == 93 and m["sets"] == ["a4", "a4n", "a4v", "a4l"]
    assert {r["id"] for r in m["mutants"] if not r["killed"]} == {
        "region_check_off", "margin_off", "mpmath_check_off", "q_list_open", "narrow_unused", "refusal_text_replaced"}
    assert [r["id"] for r in m["mutants"] if r["by"] == ["crash"]] == ["thr_literal_check_off"]
    n = json.loads((AL / "a4n_mutation_R3.json").read_text())
    assert n["sets"] == ["a4", "a4n", "a4v", "a4l"] and len(n["mutants"]) == 10
    by = {r["id"]: r["by"] for r in n["mutants"]}
    assert all(r["killed"] for r in n["mutants"])
    # the entry predicted a check kill; in the four-set round W3 (a4v) still crashes first: reported
    assert [r["id"] for r in n["mutants"] if r["by"] == ["crash"]] == ["nb_type_open"]
    s = json.loads((AL / "nb_type_open_a4l_only.json").read_text())
    assert s["by"] == ["a4l/thr_name_int64_call"]                # on a4l alone: a toy check, no crash
    assert s["changes"]["a4l/thr_name_int64_call"]["verdict"] == ["UNKNOWN", "VERIFIED-UNDER"]
    v = json.loads((AL / "a4v_mutation.json").read_text())
    assert v["sets"] == ["a4", "a4n", "a4v", "a4l"] and all(r["killed"] for r in v["mutants"])
    lm = json.loads((AL / "a4l_mutation.json").read_text())
    assert {r["id"] for r in lm["mutants"] if not r["killed"]} == {"al_defmacro_open"}    # the predicted survivor


def test_results_file():
    t = (AL / "RESULTS_AL.md").read_text()
    assert t.startswith("# Results: A4 amendment 20261211T201116Z")
    assert "hypothesis excludes the nearly-equal-states region" in t
    assert "Coverage loss (VERIFIED or VERIFIED-UNDER -> UNKNOWN on a case or an earlier toy): 0" in t
