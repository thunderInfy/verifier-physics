"""EC s4 reader v4, A6 single-method applicability (K1) and the parser's bare declarations (R1): entry
benchmark/prereg/20261211T223154Z-ec-s4-v4-a6-single-method.md, its RECORD 20261211T224058Z, the S toys, the main
and post-change records, the Julia check, the mutation round and STEP 2. The Julia test skips without Julia."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
V4 = ROOT / "benchmark" / "ec_s4" / "v4"
OUTS = V4 / "out" / "a6" / "s"
PREREG = ROOT / "benchmark" / "prereg"
ENTRY = PREREG / "20261211T223154Z-ec-s4-v4-a6-single-method.md"
ENTRY_SHA = "40b4e07c195ccbaf532732ce40eaf5ac50eb6439887daf566b2d1c769998ff6c"
RECORD = PREREG / "20261211T224058Z-ec-s4-v4-a6-single-method-main-record.md"
IDS = ["k1_narrowed", "k1_bounded_float32", "diagonal_where", "bounded_where_applies", "abstract_param_applies",
       "unknown_argument_single", "state_typed_single", "float64_single", "no_method_single",
       "two_line_declaration_single", "two_line_declaration_two_methods", "two_line_declaration_qualified"]


def run(script, *args):
    return subprocess.run([sys.executable, "-I", str(V4 / script), *map(str, args)], capture_output=True, text=True,
                          cwd=ROOT)


def test_entry_and_record():
    assert hashlib.sha256(ENTRY.read_bytes()).hexdigest() == ENTRY_SHA
    first = RECORD.read_text().splitlines()[0]
    assert first.startswith("- 2026-12-11 RECORD EC S4 V4 A6 SINGLE-METHOD, MAIN ON THE S TOYS: main wrong on a new "
                            "toy: yes.")
    assert ENTRY_SHA in first


def test_toy_tree_is_what_make_toys_a6s_writes(tmp_path):
    sys.path.insert(0, str(V4))
    try:
        import make_toys_a6s as MS
        n = MS.M6.M3.write_set(tmp_path / "a6s", MS.TOYS)
    finally:
        sys.path.remove(str(V4))
        for m in ("make_toys_a6s", "make_toys_a6", "make_toys_a3", "make_toys_a2"):
            sys.modules.pop(m, None)
    assert n == 12
    have = {str(p.relative_to(V4 / "toys" / "a6s")): p.read_bytes() for p in (V4 / "toys" / "a6s").rglob("*")
            if p.is_file()}
    want = {str(p.relative_to(tmp_path / "a6s")): p.read_bytes() for p in (tmp_path / "a6s").rglob("*") if p.is_file()}
    assert have == want


def test_main_record():
    rows = json.loads((OUTS / "main" / "toys_a6s.json").read_text())
    assert [x["id"] for x in rows] == IDS
    assert all(x["v4a6_verdict_is_main_expected"] for x in rows)
    by = {x["id"]: x for x in rows}
    for t in ("k1_narrowed", "k1_bounded_float32"):           # main's false VERIFIED (Julia: no method)
        assert by[t]["v4a6"]["counted"] == "VERIFIED"
    j = {t["id"]: t for t in json.loads((OUTS / "main" / "julia_a6s.json").read_text())["toys"]}
    assert j["k1_narrowed"]["expected"]["julia"].startswith("error")
    assert j["k1_bounded_float32"]["expected"]["julia"].startswith("error")
    assert j["two_line_declaration_qualified"]["load"].startswith("load error")     # the reported miss


def test_toys_live_match_the_record(tmp_path):
    cp = run("run_toys_a6s.py", "--out", tmp_path)
    assert cp.returncode == 0, cp.stdout[-2000:] + cp.stderr[-2000:]
    now = {x["id"]: x for x in json.loads((tmp_path / "toys_a6s.json").read_text())}
    rec = {x["id"]: x for x in json.loads((OUTS / "new" / "toys_a6s.json").read_text())}
    assert now.keys() == rec.keys() == set(IDS)
    for k in now:
        for f in ("counted", "counted_reason", "reader", "reader_reason", "counted_tags", "a6"):
            assert now[k]["v4a6"][f] == rec[k]["v4a6"][f], (k, f)
        assert now[k]["checks"] == rec[k]["checks"] and now[k]["pass"], k


def test_toy_record():
    rows = json.loads((OUTS / "new" / "toys_a6s.json").read_text())
    assert len(rows) == 12 and all(x["pass"] for x in rows) and not any(x["v4a6"].get("crash") for x in rows)
    by = {x["id"]: x for x in rows}
    for t in ("k1_narrowed", "k1_bounded_float32", "diagonal_where", "unknown_argument_single", "state_typed_single",
              "float64_single"):
        assert "(A6: no applicable method shown: the only method " in by[t]["v4a6"]["reader_reason"], t
        assert by[t]["v4a6"]["a6"] == "refused", t
    for t in ("bounded_where_applies", "abstract_param_applies", "two_line_declaration_single"):
        assert by[t]["v4a6"]["counted"] == "VERIFIED" and by[t]["v4a6"]["a6"] == "inactive", t
        assert by[t]["v4a6"]["a6_single_yes"], t
    assert by["two_line_declaration_two_methods"]["v4a6"]["a6"] == "picked"


def test_julia_record():
    j = json.loads((OUTS / "new" / "julia_a6s.json").read_text())
    assert j["julia"] == "1.10.14" and len(j["toys"]) == 12
    assert [f for t in j["toys"] for f in t["soundness_failures"]] == []
    singles = [d for t in j["toys"] for d in t["decisions"] if d["a6"] == "single-yes"]
    assert singles and all(d["agree"] for d in singles)
    assert "Soundness failures (A6 picked, or judged a single method yes, where Julia picks another method or none): 0." \
        in (OUTS / "new" / "JULIA_A6S.md").read_text()


def test_julia_live(tmp_path):
    sys.path.insert(0, str(V4))
    try:
        import julia_a6 as JA
        jl = JA.julia_bin()
    finally:
        sys.path.remove(str(V4))
        sys.modules.pop("julia_a6", None)
    if not jl:
        pytest.skip("no Julia")
    (tmp_path / "toys_a6s.json").write_bytes((OUTS / "new" / "toys_a6s.json").read_bytes())
    run("julia_a6s.py", "--out", tmp_path)
    now = json.loads((tmp_path / "julia_a6s.json").read_text())
    rec = json.loads((OUTS / "new" / "julia_a6s.json").read_text())
    assert [f for t in now["toys"] for f in t["soundness_failures"]] == []
    for a, b in zip(now["toys"], rec["toys"]):
        assert [d["julia"] for d in a["decisions"]] == [d["julia"] for d in b["decisions"]], a["id"]
        assert a["expected"]["julia"] == b["expected"]["julia"], a["id"]


def test_mutation_record():
    # round S (kept as run): 37 killed, 3 open, which the amendment 20261211T230653Z closes
    m = json.loads((OUTS / "a6_mutation_s.json").read_text())
    assert m["toys"] == {"a6": 33, "a6r2": 16, "a6s": 12} and m["crash_kills"] == 0
    assert sorted(r["id"] for r in m["mutants"] if r["status"] == "OPEN") == [
        "float_specific_yes", "single_no_as_yes", "subtype_param_yes"]
    m = json.loads((OUTS / "a6_mutation_s2.json").read_text())
    assert m["toys"] == {"a6": 33, "a6r2": 16, "a6s": 12, "a6s2": 2}
    assert len(m["mutants"]) == 40 and m["open"] == 0 and m["crash_kills"] == 0 and m["killed"] == 39
    st = {r["id"]: r for r in m["mutants"]}
    for k in ("single_check_dropped", "single_maybe_as_yes", "bare_declaration_pattern_restored",
              "single_frozen_pick_ignored", "single_no_as_yes", "subtype_param_yes"):
        assert st[k]["status"] == "killed" and st[k]["killed_by_check"], k
    assert st["single_no_as_yes"]["killed_by_check"] == ["a6s2:shadowed_tabled_name"]
    assert st["subtype_param_yes"]["killed_by_check"] == ["a6s2:key_abstract_state"]
    assert [r["id"] for r in m["mutants"] if r["status"] == "equivalent"] == ["float_specific_yes"]
    assert st["float_specific_yes"]["site"] and st["float_specific_yes"]["argument"]
    assert "**39 of 40 killed by a toy check, 0 crash kills, 1 equivalent, 0 open.**" in (
        OUTS / "A6_MUTATION_S2.md").read_text()


def test_s2_toys_record():
    rows = json.loads((OUTS / "s2" / "toys_a6s.json").read_text())
    assert [x["id"] for x in rows] == ["key_abstract_state", "shadowed_tabled_name"] and all(x["pass"] for x in rows)
    j = json.loads((OUTS / "s2" / "julia_a6s.json").read_text())
    assert [f for t in j["toys"] for f in t["soundness_failures"]] == []
    assert all(t["expected"]["as_expected"] and t["load"] == "ok" for t in j["toys"])


def test_step2_record():
    s = json.loads((OUTS / "step2_a6s.json").read_text())
    c = s["c3"]["summary_new"]
    assert c["false_VERIFIED_counted"] == c["false_REFUTED_counted"] == c["crash"] == 0
    for b, x in s["r2"].items():
        o = x["new"]["outcomes"]
        assert o.get("false_verified", 0) == o.get("false_refuted", 0) == o.get("crash", 0) == 0, b
    assert s["frozen_toys"]["crash_new"] == 0
    assert all(x["crash_new"] == 0 for x in s["toys"].values())
