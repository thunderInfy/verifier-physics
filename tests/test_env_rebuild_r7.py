"""Round 7, G1: the Trixi.jl PERK environment merge and comparison (benchmark/claims_r7/env_rebuild_r7.py)."""
from __future__ import annotations

import copy
import importlib.util
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
C7 = ROOT / "benchmark" / "claims_r7"


def _load():
    name = "env_rebuild_r7_for_tests"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, C7 / "env_rebuild_r7.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


E = _load()
LOCK3 = tomllib.load(open(E.LOCK3, "rb"))
PERK = tomllib.load(open(E.PERK, "rb"))


def test_committed_inputs_merge_without_conflict():
    p = E.plan_merge(LOCK3, PERK)
    assert p["conflicts"] == [] and p["header_differences"] == [] and p["round3_only"] == []
    assert (p["round3_entries"], p["perk_env_entries"], p["shared"], len(p["added"])) == (255, 276, 255, 21)
    assert {"Convex", "ECOS", "NLsolve"} <= set(p["added"])
    assert p["form_only"] == [{"name": "InverseFunctions", "fields": ["weakdeps"]}]


def test_version_conflict_is_reported():
    perk = copy.deepcopy(PERK)
    perk["deps"]["ForwardDiff"][0]["version"] = "9.9.9"
    perk["deps"]["Polyester"][0]["git-tree-sha1"] = "0" * 40
    c = E.plan_merge(LOCK3, perk)["conflicts"]
    assert {(x["name"], x["field"]) for x in c} == {("ForwardDiff", "version"), ("Polyester", "git-tree-sha1")}


def test_trixi_path_is_not_a_conflict_but_other_paths_are():
    perk = copy.deepcopy(PERK)
    perk["deps"]["Trixi"][0]["path"] = "/elsewhere"
    assert E.plan_merge(LOCK3, perk)["conflicts"] == []
    perk["deps"]["SHA"][0]["path"] = "/x"
    assert [x["name"] for x in E.plan_merge(LOCK3, perk)["conflicts"]] == ["SHA"]


def test_deps_content_change_is_a_conflict_form_change_is_not():
    a = {"P": {"uuid": "u", "version": "1", "deps": ["A", "B"]}}
    b = {"P": {"uuid": "u", "version": "1", "deps": {"A": "ua", "B": "ub"}}}
    assert E.compare_shared(a, b) == ([], [{"name": "P", "fields": ["deps"]}])
    c = {"P": {"uuid": "u", "version": "1", "deps": ["A", "C"]}}
    conflicts, _ = E.compare_shared(a, c)
    assert [x["field"] for x in conflicts] == ["deps"]


def test_merge_stops_on_conflict(tmp_path):
    bad = tmp_path / "perk.toml"
    text, n = re.subn(r'(?s)(\[\[deps\.ForwardDiff\]\]\n.*?\nversion = ")[^"]+', r"\g<1>9.9.9", open(E.PERK).read())
    assert n == 1
    bad.write_text(text)
    assert E.cmd_merge(str(tmp_path / "proj"), "/src", perk=str(bad)) == 2
    assert not (tmp_path / "proj").exists()


def test_merge_writes_union_with_new_trixi_path(tmp_path):
    assert E.cmd_merge(str(tmp_path / "proj"), "/new/src") == 0
    m = tomllib.load(open(tmp_path / "proj" / "Manifest.toml", "rb"))
    assert m["deps"]["Trixi"][0]["path"] == "/new/src" and len(m["deps"]) == 276
    proj = tomllib.load(open(tmp_path / "proj" / "Project.toml", "rb"))
    assert sorted(proj["deps"]) == ["Convex", "ECOS", "NLsolve", "SHA", "Trixi"]
    assert proj["sources"]["Trixi"]["path"] == "/new/src"


def test_render_check_catches_a_changed_entry():
    p = E.plan_merge(LOCK3, PERK)
    text = E.render(open(E.PERK).read(), PERK, "/s")
    assert E.check_render(text, p, "/s") == []
    assert "Convex" in E.check_render(text.replace('version = "0.16.7"', 'version = "0.16.8"'), p, "/s")


def test_entry_compare_counts():
    a = tomllib.load(open(E.PERK, "rb"))
    assert E.entry_compare(a, copy.deepcopy(a))["identical"]
    b = copy.deepcopy(a)
    del b["deps"]["AMD"]
    b["deps"]["Extra"] = [{"uuid": "x"}]
    b["deps"]["JSON"][0]["version"] = "0"
    b["deps"]["ECOS"][0]["git-tree-sha1"] = "f" * 40
    c = E.entry_compare(a, b)
    assert not c["identical"] and c["missing"] == ["AMD"] and c["extra"] == ["Extra"]
    assert c["version_differs"] == ["JSON"] and c["tree_differs"] == ["ECOS"] and c["same"] == 273


def test_gate_compare():
    last = {"label": "r6", "ok": True, "items": 195, "verdict_changes": 0, "differences": [],
            "sha256": {"gate_score.json": "aa"}}
    same = {**last, "sha256": {"gate_score.json": "aa", "gate_r6.json": "zz"}}
    assert E.gate_compare(same, last)["score_unchanged"]
    assert E.gate_compare({**same, "verdict_changes": 1}, last)["differences"] == ["verdict_changes"]
    assert E.gate_compare({**same, "sha256": {"gate_score.json": "bb"}}, last)["differences"] == [
        "gate_score.json sha256"]


def test_mtime_check():
    r7 = "/w/h3/r7/x"
    before = E.parse_snapshot("1.0 d /w/\n1.0 d /w/h3\n1.0 d /w/depot/p/A\n1.0 f /w/depot/p/A/s.jl\n"
                              "1.0 f /w/f.txt\n1.0 f /w/gone\n")
    after = E.parse_snapshot("2.0 d /w/\n2.0 d /w/h3\n2.0 d /w/h3/r7\n2.0 d /w/h3/r7/x\n9.0 f /w/h3/r7/x/new\n"
                             "2.0 d /w/depot/p/A\n1.0 f /w/depot/p/A/s.jl\n3.0 f /w/f.txt\n5.0 f /w/stray\n")
    m = E.mtime_check(before, after, r7)
    assert m["missing"] == ["/w/gone"] and m["new_outside_r7"] == ["/w/stray"]
    assert m["modified"] == ["/w", "/w/depot/p/A", "/w/f.txt", "/w/h3"]
    assert m["modified_dirs_same_listing"] == ["/w/depot/p/A"]


def test_committed_record_consistent():
    """ENV_REBUILD_R7.json against the committed lockfiles (the record cannot drift from the files it names)."""
    doc = json.load(open(C7 / "ENV_REBUILD_R7.json"))
    assert doc["lockfile_sha256"] == E.sha256(E.LOCK7)
    assert doc["round3_lockfile_sha256"] == E.sha256(E.LOCK3)
    assert doc["perk_env_sha256"] == E.sha256(E.PERK)
    assert doc["comparison"]["identical"] and doc["comparison"]["entries"] == 276
    assert doc["merge"]["conflicts"] == []
    assert all(g["score_unchanged"] for g in doc["gate_comparison"]) and doc["gates"]
    # the round 7 lockfile carries every round 3 entry unchanged (Trixi: all but its path)
    lock7 = E.entries(tomllib.load(open(E.LOCK7, "rb")))
    for n, e in E.entries(LOCK3).items():
        assert E.norm(lock7[n], n == "Trixi") == E.norm(e, n == "Trixi"), n
