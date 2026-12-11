"""EC s4 reader v4, A6 [dispatch:unique] mutation round 2: entry
benchmark/prereg/20261211T204516Z-ec-s4-v4-a6-mutation-round-2.md, the round-2 toys (toys/a6r2, make_toys_a6r2.py),
their run, the mutation round (out/a6/A6_MUTATION_R2.md), the Julia check and the STEP 2 rerun (out/a6/r2/).

The harness scripts are run in subprocesses (they load the v4 reader under the frozen reader's module names); the
Julia test skips without Julia."""
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from conftest import prereg_index

ROOT = Path(__file__).resolve().parents[1]
V4 = ROOT / "benchmark" / "ec_s4" / "v4"
OUT6 = V4 / "out" / "a6"
R2OUT = OUT6 / "r2"
ENTRY = ROOT / "benchmark" / "prereg" / "20261211T204516Z-ec-s4-v4-a6-mutation-round-2.md"
ROUND1_MD_SHA = "da532231ea2f737a3411db6277947a07294aa8fd56cc8083a924b4ca187b0443"
SURVIVORS = ["c2_unindexed_off", "c2_qualified_off", "c2_interpolated_off", "c3_off", "c4_off", "c5_off",
             "bare_declaration_counted", "macro_made_trusted", "bounded_var_yes", "diagonal_ignored",
             "float_specific_yes", "unknown_arg_yes", "subtype_param_yes", "unknown_chain_disjoint", "no_method_frozen",
             "tag_on_unknown", "reason_not_rewritten"]
R_IDS = [f"R{i}" for i in range(1, 17)]


def manifest():
    return json.loads((V4 / "toys" / "a6r2" / "MANIFEST.json").read_text())["toys"]


def run(script, *args):
    return subprocess.run([sys.executable, "-I", str(V4 / script), *map(str, args)], capture_output=True, text=True,
                          cwd=ROOT, timeout=900)


def test_entry():
    text = ENTRY.read_text()
    assert text.startswith("- 2026-12-11 AMEND EC S4 READER V4 A6, MUTATION ROUND 2: CLOSE THE 17 SURVIVORS")
    assert ROUND1_MD_SHA in text and "11d9e4141b990c048730249c63c795233231a45b991e356312448bb3d29b8e83" in text
    for s in SURVIVORS:
        assert s in text, s
    for r in R_IDS:
        assert f"  {r} " in text, r
    assert "Equivalent mutants: none claimed." in text
    assert ENTRY.name in prereg_index().render()


def test_round1_records_untouched():
    assert hashlib.sha256((OUT6 / "A6_MUTATION.md").read_bytes()).hexdigest() == ROUND1_MD_SHA
    m = json.loads((OUT6 / "a6_mutation.json").read_text())
    assert sorted(r["id"] for r in m["mutants"] if not r["killed"]) == sorted(SURVIVORS)


def test_toy_tree_is_what_make_toys_a6r2_writes(tmp_path):
    code = ("import sys; from pathlib import Path; sys.path.insert(0, sys.argv[1]); import make_toys_a6r2 as M; "
            "M.OUT = Path(sys.argv[2]); print(M.write())")
    cp = subprocess.run([sys.executable, "-I", "-c", code, str(V4), str(tmp_path / "a6r2")], capture_output=True,
                        text=True, check=True)
    assert cp.stdout.strip() == "16"
    d = V4 / "toys" / "a6r2"
    have = {str(p.relative_to(d)): p.read_bytes() for p in d.rglob("*") if p.is_file()}
    want = {str(p.relative_to(tmp_path / "a6r2")): p.read_bytes() for p in (tmp_path / "a6r2").rglob("*")
            if p.is_file()}
    assert have == want


def test_every_survivor_has_a_planned_toy():
    toys = manifest()
    assert [t["entry"] for t in toys] == R_IDS
    assert sorted(t["kills"] for t in toys) == sorted(s for s in SURVIVORS if s != "reason_not_rewritten")
    text_checked = [t["entry"] for t in toys if t["expected"]["reader_reason_contains"]]
    assert set(R_IDS) - set(text_checked) == {"R7", "R9"}      # the two VERIFIED toys
    for t in toys:
        e = t["expected"]
        assert e["reader"] in ("VERIFIED", "UNKNOWN") and e["a6"] in ("picked", "refused")
        if e["reader"] == "UNKNOWN":
            assert "dispatch:unique" in e["tags_absent"], t["id"]


def test_toys_live_match_the_record(tmp_path):
    cp = run("run_toys_a6r2.py", "--out", tmp_path)
    # exit 1 since entry 20261211T223154Z: R1 no longer meets its pinned (pre-fix) expectation; nothing else misses
    assert cp.returncode == 1, cp.stdout[-2000:] + cp.stderr[-2000:]
    now = {x["id"]: x for x in json.loads((tmp_path / "a6" / "r2" / "toys_a6r2.json").read_text())}
    # and R11, R13 stay UNKNOWN (external call) but are now refused earlier, at a single method (kinetic_of(v::Float64),
    # cons2prim(u::AbstractVector)), so their pinned reason text is not reached (out/a6/s/STEP2_A6S.md)
    assert sorted(k for k, x in now.items() if not x["pass"]) == [
        "abstract_declared_below", "float_specific_declared", "two_line_declaration"]
    for k in ("abstract_declared_below", "float_specific_declared"):
        assert now[k]["v4a6"]["counted"] == "UNKNOWN" and now[k]["v4a6"]["a6"] == "refused"
        assert "(A6: no applicable method shown: the only method " in now[k]["v4a6"]["reader_reason"]
        assert [c for c, ok in now[k]["checks"].items() if not ok] == ["reader_reason_text"]
    rec = {x["id"]: x for x in json.loads((R2OUT / "toys_a6r2.json").read_text())}
    assert now.keys() == rec.keys()
    for k in now:
        if k in ("abstract_declared_below", "float_specific_declared"):
            continue
        if k == "two_line_declaration":
            # R1's pinned over-refusal is what entry 20261211T223154Z (change 2) fixes: the parser's record of the
            # two-line declaration, one method, read as before (out/a6/s/STEP2_A6S.md lists the change)
            assert rec[k]["v4a6"]["counted"] == "UNKNOWN" and rec[k]["v4a6"]["a6"] == "refused"
            assert (now[k]["v4a6"]["counted"], now[k]["v4a6"]["a6"]) == ("VERIFIED", "inactive")
            continue
        for f in ("counted", "counted_reason", "reader", "reader_reason", "counted_tags", "a6"):
            assert now[k]["v4a6"][f] == rec[k]["v4a6"][f], (k, f)
        assert now[k]["checks"] == rec[k]["checks"]


def test_toy_record():
    rows = json.loads((R2OUT / "toys_a6r2.json").read_text())
    assert len(rows) == 16 and all(x["pass"] for x in rows)
    assert not any(x["v4a6"].get("crash") for x in rows)
    assert all(x["checks"].get("reader_reason_text", True) for x in rows)
    # the one frozen-reader prediction of the entry that did not hold (reported, not re-expected)
    assert [x["id"] for x in rows if x["frozen_as_expected"] is False] == ["diagonal_variable"]
    by = {x["id"]: x for x in rows}
    assert by["diagonal_variable"]["frozen"]["reader"] == "UNKNOWN"
    assert by["picked_then_unknown"]["v4a6"]["a6"] == "picked"
    assert "dispatch:unique" not in by["picked_then_unknown"]["v4a6"]["counted_tags"]
    assert by["interpolated_quote"]["v4a6"]["counted_reason"].startswith("package-level overload: $ at src/extra.jl")
    assert "16 / 16 as expected (v4+A6)" in (R2OUT / "TOYS_A6R2.md").read_text()


def test_mutation_record_r2():
    m = json.loads((R2OUT / "a6_mutation_r2.json").read_text())
    assert m["toys"] == {"a6": 33, "a6r2": 16}
    assert m["base_failing_toys"] == ["a6:macro_method", "a6:sibling_abstract"]
    assert (m["killed"], m["equivalent"], m["open"]) == (35, 0, 0) and len(m["mutants"]) == 35
    assert sorted(r["id"] for r in m["mutants"] if r["round1_survivor"]) == sorted(SURVIVORS)
    for r in m["mutants"]:
        assert r["killed"] and r["crash"] is None, r["id"]
        if r["round1_survivor"]:
            assert r["killed_by_planned"], r["id"]
            assert all(t.startswith("a6r2:") for t in r["killed_by"]), r["id"]
    r1 = {r["id"]: r["killed_by"] for r in json.loads((OUT6 / "a6_mutation.json").read_text())["mutants"]}
    for r in m["mutants"]:            # the round-1 kills stand
        assert set(r1[r["id"]]) <= set(r["killed_by"]), r["id"]
    text = (OUT6 / "A6_MUTATION_R2.md").read_text()
    assert "**35 of 35 killed, 0 equivalent, 0 open.**" in text
    assert "Equivalent mutants (one line each on why no input separates them from the real code):\n- none." in text


def test_julia_record_r2():
    j = json.loads((R2OUT / "julia_a6r2.json").read_text())
    assert j["julia"] == "1.10.14" and len(j["toys"]) == 16
    assert [f for t in j["toys"] for f in t["soundness_failures"]] == []
    assert all(t["load_as_expected"] for t in j["toys"])
    assert [t["id"] for t in j["toys"] if t["load"] != "ok"] == ["interpolated_signature"]
    picks = [d for t in j["toys"] for d in t["decisions"] if d["a6"] == "picked"]
    assert len(picks) == 6 and all(d["agree"] for d in picks)
    # R8: the entry expected which() to fail after the load error; the module keeps the E1D method defined before it
    assert [t["id"] for t in j["toys"] if not t["expected"]["as_expected"]] == ["interpolated_signature"]
    assert "Soundness failures (A6 picked a method Julia does not pick): 0." in (R2OUT / "JULIA_A6R2.md").read_text()


def test_julia_live_r2(tmp_path):
    sys.path.insert(0, str(V4))
    try:
        import julia_a6 as JA
        jl = JA.julia_bin()
    finally:
        sys.path.remove(str(V4))
        sys.modules.pop("julia_a6", None)
    if not jl:
        pytest.skip("no Julia")
    (tmp_path / "a6" / "r2").mkdir(parents=True)
    shutil.copy(R2OUT / "toys_a6r2.json", tmp_path / "a6" / "r2" / "toys_a6r2.json")
    cp = run("julia_a6r2.py", "--out", tmp_path)
    assert cp.returncode == 1, cp.stdout[-2000:]          # R8's expected pick (see test_julia_record_r2)
    now = json.loads((tmp_path / "a6" / "r2" / "julia_a6r2.json").read_text())
    rec = json.loads((R2OUT / "julia_a6r2.json").read_text())
    assert [f for t in now["toys"] for f in t["soundness_failures"]] == []
    for a, b in zip(now["toys"], rec["toys"]):
        assert [d["julia"] for d in a["decisions"]] == [d["julia"] for d in b["decisions"]], a["id"]
        assert a["expected"]["julia"] == b["expected"]["julia"] and a["load_as_expected"], a["id"]


def test_step2_record_r2():
    s = json.loads((R2OUT / "step2_a6r2.json").read_text())
    for w, x in s["toys"].items():
        assert x["changed_vs_main_record"] == [] and x["crash"] == 0, w
        assert x["as_expected"] == x["as_expected_main"], w
    assert s["c3"]["changed_vs_main_record"] == [] and s["c3"]["cases"] == 189
    c = s["c3"]["summary"]
    assert c["false_VERIFIED_counted"] == c["false_REFUTED_counted"] == c["crash"] == 0
    assert s["frozen_toys"]["changed_vs_main_record"] == [] and s["frozen_toys"]["crash"] == 0
    for b, x in s["r2"].items():
        assert all(x["same_as_main_record"].values()) and x["changed_vs_main_v4"] == 0, b
        assert x["outcomes"].get("false_verified", 0) == x["outcomes"].get("false_refuted", 0) == 0, b
        assert x["outcomes"].get("crash", 0) == 0, b
    assert "**Items that differ from main's A6 records: 0.**" in (R2OUT / "STEP2_A6R2.md").read_text()
