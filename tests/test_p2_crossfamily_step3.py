"""Paper 2 cross-family reader, STEP 3-5: the four eval sessions' outputs and manifests as committed, the after-run
checks, the typing, the generated STEP 5 report, and the STEP 3 entry, whose numbers are recomputed here from the
files."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "benchmark" / "crossfamily"))
import measures as M  # noqa: E402
import report_step5 as R  # noqa: E402
import staging as S  # noqa: E402

PREREG = ROOT / "benchmark" / "prereg"
ENTRY = PREREG / "20261211T160247Z-p2-cross-family-reader-step3-runs.md"
REPORT_SCRIPT_SHA256 = "fcf3183b8f8ada80c07168863309a249b1a713c49c89becf420a646375ba157c"
REPORT_SHA256 = "e960c7eaf5a0cf017d1fe63a8afd849580e40de6a1acc302d4245f0541e2aac7"

# set -> (office worker, branch, readings.json sha256, manifest sha256); the branch commits are not on main, so not named
SESSIONS = {
    "1": ("w1243", "work/w1243-reading-r1",
          "53a7bd254541cf19d669f69a2729ec7f059a500beb2e3fc0e07a331672d2d646",
          "c68b9cc6c51ea66289807779a0e799a308f1bc36ac831879034bb11618906f70"),
    "2": ("w1244", "work/w1244-reading-r1",
          "d7c9c0a242225f6aff3d6d26393aa6917441c259ecfdf2d91caa4ae31dccb01d",
          "4659e231edf565893f5e8373acabbbddcc19d30318602264c2cfc8a60913cf90"),
    "3": ("w1242", "work/w1242-reader-v3",
          "8a3657717fcadafa7a56fc19ac3ca7a7e129de9a5a48f0ad65f75f91ff4703a5",
          "26810cc950c18deb76ea9e12d48bc00f6e017f2de73d917a4b3ccdc50c6c0baf"),
    "4": ("w1241", "work/w1241-reading-r1",
          "26c158c76d7fbbe961777802ac24b8e6ccdc5607385286997efaba22f949eb0a",
          "d5f696c15833c7f7ff17743814f19dc9fe2300366fa7972a43c782e94f175096"),
}
AUDIT_CALLS = {"1": 21, "2": 28, "3": 19, "4": 31}           # the team's reading of `office audit`
STEP1_PROMPTS = {"1": "ec97a91e37e6e943c11ca5d2867d3f80646043d3c3638b664dc7bf3bcf4bd9b9",
                 "2": "94ca1ee9207ec35bf63aa4f7968bf60ce460e5140e1fb6b21e6457379734f965",
                 "3": "77b7a38ca60446e3d565368e113cb0c829d36968a65004f3248961e0bfec1f61",
                 "4": "1c709c1285fcf1bbc3d9f08e9307f69e578315950edf8f182fd8d24a690c99ae"}
REF_SHORT = {"set1_A1": "A1", "set1_A2": "A2", "set2_A1": "A1", "set2_A2": "A2", "set3_A1": "A1", "set3_A2": "A2",
             "v3_r1": "re-read r1", "v3_r2": "re-read r2", "v4_r1": "r1", "v4_r2": "r2"}


@pytest.fixture(scope="module")
def text():
    return ENTRY.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def loaded():
    return R.loaded()


@pytest.fixture(scope="module")
def rows(loaded):
    return M.cross_report({s: (loaded[s]["readings"], loaded[s]["status"]) for s in S.EVAL_SETS})


def test_entry_first_line_and_index(text):
    first = text.split("\n", 1)[0]
    assert re.match(r"^- 2026-12-11 STEP 3 ENTRY PAPER 2 CROSS-FAMILY READER", first)
    for e in ("20261211T110633Z-p2-cross-family-reader-step0.md", "20261211T125431Z-p2-cross-family-reader-step2-"
              "predictions.md", "20261211T144559Z-p2-cross-family-reader-step1-pilot.md"):
        assert f"`{e}`" in first
    index = PREREG / "INDEX.md"
    if index.exists():
        assert f"| `{ENTRY.name}` | {first} |" in index.read_text(encoding="utf-8")


@pytest.mark.parametrize("s", S.EVAL_SETS)
def test_outputs_are_the_sessions_bytes_and_manifests(s, text):
    worker, branch, out_sha, man_sha = SESSIONS[s]
    rel = S.save_as(s)
    assert S.file_sha(rel) == out_sha and S.file_sha(rel + ".clean.json") == man_sha
    m = json.loads(S.read_text(rel + ".clean.json"))
    assert m["output_sha256"] == out_sha and m["save_as"] == rel and m["worker"] == worker
    assert (m["engine"], m["codex_model"], m["effort"], m["codex_version"], m["session_ok"], m["output"]) == \
        ("codex", "gpt-6.2-sol", "high", "codex-cli 0.177.0", True, "readings.json")
    assert m["repo_main"] == "caab4c91619472250c0976be200d5f87f33b2e34"
    assert m["brief_sha256"] == S.file_sha(S.SETS[s]["brief"]) and m["prompt_sha256"] == STEP1_PROMPTS[s]
    assert m["tool_calls"] == AUDIT_CALLS[s] and m["tool_calls_naming_outside_paths"] == 0
    assert M.manifest_errors(s) == []
    c = M.session_check(s)
    assert c["usable"] and not c["void"]
    assert not (ROOT / S.save_as(s, rerun=True)).exists()
    assert f"| {s} | {worker} | {branch} | {out_sha} | {man_sha} |" in text
    assert (f"| {s} | {m['brief_sha256']} | {m['prompt_sha256']} | {m['staged_at']} / {m['started']} / "
            f"{m['ended']} | {m['tool_calls']} ({m['tool_calls_naming_outside_paths']}) |") in text
    assert f"{worker} {AUDIT_CALLS[s]} calls" in text or f"{worker} {AUDIT_CALLS[s]}," in text or \
        f"{worker} {AUDIT_CALLS[s]};" in text


@pytest.mark.parametrize("s", S.EVAL_SETS)
def test_load_output_counts_as_the_entry_states(s, loaded, text):
    o = loaded[s]
    k = o["counts"]
    assert o["path"] == S.save_as(s) and not o["rerun"] and o["parse_error"] is None and o["file_errors"] == []
    assert o["kept_not_measured"] == {"void": [], "limit": []}
    line = (f"set {s} ({SESSIONS[s][0]}): {k['valid']} valid, {k['invalid']} invalid, {k['missing']} missing, "
            f"{len(o['duplicate'])} duplicate, {len(o['extra'])} extra")
    assert line in text
    assert k == {"valid": len(S.set_ids()[s]), "invalid": 0, "missing": 0}


def test_exposed_and_comparison_counts_as_the_entry_states(rows, text):
    ex = {r["set"]: r["exposed"] for r in rows if r["kind"] == "session"}
    assert "Exposed ids (read, in their own row, out of (a)-(d)): " + ", ".join(
        f"set {s} {ex[s]}" for s in S.EVAL_SETS) in text
    for r in rows:
        if r["kind"] != "comparison" or r["typing"] != "primary":
            continue
        a = r["agreement"]
        line = (f"set {r['set']} vs {REF_SHORT[r['vs']]}: (a) {a['same']}/{a['n']}, "
                f"(c) {len(r['c_in_full_primary_none'])}, (c') {len(r['c2_in_part_primary_none'])}, "
                f"(d) {len(r['d_both_none'])} [pinned: {str(r['pinned']).lower()}]")
        assert line in text, line
    comp = [r for r in rows if r["kind"] == "comparison"]
    n_c = len({(r["set"], i) for r in comp for i in r["c_in_full_primary_none"]})
    n_c2 = len({(r["set"], i) for r in comp for i in r["c2_in_part_primary_none"]})
    assert f"{n_c} distinct (c) ids and {n_c2} distinct (c') ids" in text


def test_frozen_layer_bs_still_type_set_4_as_stored():
    for r in ("r1", "r2"):
        src = json.loads(S.read_text(f"benchmark/later_readings/readings_v4_{r}.json"))
        assert json.dumps(M.typed(src), indent=1, ensure_ascii=False) + "\n" == \
            S.read_text(f"benchmark/later_readings/layer_b_v4_{r}.json")
    for sha in (S.PINS[S.LAYER_B], S.PINS[S.LAYER_B_SECONDARY]):
        assert sha in [S.file_sha(S.LAYER_B), S.file_sha(S.LAYER_B_SECONDARY)]
    src = json.loads(S.read_text("benchmark/later_readings/readings_v4_r1.json"))
    a, b = M.typed(src)["items"], M.typed(src, secondary=True)["items"]
    sc = S.score()
    moved = [x["id"] for x, y in zip(a, b) if sc.outcome_layer_a(x) != sc.outcome_layer_a(y)]
    assert moved == ["chandrashekar_2019_dg_notes:04", "tadmor_1983_numerical_viscosity:03",
                     "tadmor_1983_numerical_viscosity:04"]


def test_report_and_typed_files_are_reproduced():
    files = R.outputs()
    assert set(files) == {R.REPORT, *(R.TYPED / f"set{s}.{t}.json" for s in S.EVAL_SETS
                                      for t in ("primary", "secondary"))}
    assert sorted(p.name for p in R.TYPED.iterdir()) == sorted(p.name for p in files if p.parent == R.TYPED)
    for p, t in files.items():
        assert p.read_text(encoding="utf-8") == t, p
    assert R.main(["--check"]) == 0
    assert S.file_sha("benchmark/crossfamily/report_step5.py") == REPORT_SCRIPT_SHA256
    assert S.file_sha("benchmark/crossfamily/out/REPORT_STEP5.md") == REPORT_SHA256


def test_typed_files_are_the_valid_items_typed(loaded):
    for s in S.EVAL_SETS:
        for t, sec in R.TYPINGS:
            got = json.loads((R.TYPED / f"set{s}.{t}.json").read_text(encoding="utf-8"))
            assert [e["id"] for e in got["items"]] == [i for i in S.set_ids()[s] if loaded[s]["status"][i] == "valid"]
            assert all("layer_b" in c for e in got["items"] for c in e.get("claims") or [])


def test_report_carries_the_labels_and_no_interpretation():
    rep = R.REPORT.read_text(encoding="utf-8")
    for s in (M.CAVEAT, M.PINNED_LABEL, M.UNPINNED_LABEL, M.UNPINNED_NO_MANIFEST_LABEL, M.SECONDARY_LABEL,
              "No number here is a total across sets", "not compared here", M.report_text(
                  M.cross_report({s: (o["readings"], o["status"]) for s, o in R.loaded().items()})).rstrip("\n")):
        assert s in rep
    low = rep.lower()
    for w in (" is lower", "lower than", "not distinguishable", "agrees with", "total:"):
        assert w not in low, w
    # every comparison block carries its pinned flag, label and the caveat
    blocks = rep.split("\n### set ")[1:]
    assert len(blocks) == 2 * len(M.comparisons())
    for b in blocks:
        assert "pinned: " in b and f"measured difference: {M.CAVEAT}" in b


def test_entry_states_cost_rows_guard_and_code(text):
    for line in (
        "=== SET 4 BEFORE: 2026-12-11T15:30:09Z 5-hour window reset since the last reading, weekly 10% (resets 2026-12-18 00:09 UTC); read 74 min ago",
        "=== SET 4 AFTER (w1241): 2026-12-11T15:38:11Z 5-hour window 8% (resets 2026-12-11 20:30 UTC), weekly 12% (resets 2026-12-18 00:09 UTC); read 0 min ago",
        "=== SET 3 BEFORE: 2026-12-11T15:38:12Z 5-hour window 8% (resets 2026-12-11 20:30 UTC), weekly 12% (resets 2026-12-18 00:09 UTC); read 0 min ago",
        "=== SET 3 AFTER (w1242): 2026-12-11T15:45:45Z 5-hour window 14% (resets 2026-12-11 20:30 UTC), weekly 12% (resets 2026-12-18 00:09 UTC); read 0 min ago",
        "=== SET 1 BEFORE: 2026-12-11T15:45:45Z 5-hour window 14% (resets 2026-12-11 20:30 UTC), weekly 12% (resets 2026-12-18 00:09 UTC); read 0 min ago",
        "=== SET 1 AFTER (w1243): 2026-12-11T15:51:18Z 5-hour window 19% (resets 2026-12-11 20:30 UTC), weekly 13% (resets 2026-12-18 00:09 UTC); read 0 min ago",
        "=== SET 2 BEFORE: 2026-12-11T15:51:18Z 5-hour window 19% (resets 2026-12-11 20:30 UTC), weekly 13% (resets 2026-12-18 00:09 UTC); read 0 min ago",
        "=== SET 2 AFTER (w1244): 2026-12-11T15:59:51Z 5-hour window 27% (resets 2026-12-11 20:30 UTC), weekly 15% (resets 2026-12-18 00:09 UTC); read 0 min ago",
    ):
        assert f"`{line}`" in text, line
    for s in ("test_out_holds_only_the_dev_pilot_until_the_eval_sessions",
              "test_out_holds_the_dev_pilot_and_the_four_eval_sessions", "C2", "result entry", M.CAVEAT,
              S.PINS[S.LAYER_B], S.PINS[S.LAYER_B_SECONDARY]):
        assert s in text, s
    for code in ("benchmark/crossfamily/measures.py", "benchmark/crossfamily/staging.py"):
        assert f"`{code}` {S.file_sha(code)}" in text, code
