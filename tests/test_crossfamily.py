"""Paper 2 cross-family reader, STEP 0 (benchmark/crossfamily/): pins, the per-set staging of the clean-room Codex
sessions, the derived views and briefs, the frozen layer B, the outcome rule, and the reading of outputs and the
measures on fake outputs. No test calls a model or the network."""
from __future__ import annotations

import json
import shlex
import sys
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "benchmark" / "crossfamily"))
import measures as M  # noqa: E402
import staging as S  # noqa: E402

ENTRY = "benchmark/prereg/20261211T110633Z-p2-cross-family-reader-step0.md"
MEASURES_STEP0_SHA256 = "944802021fb4b8c5f65c087bdaedae119517aca53d609b54f70dbe2949b2d46c"


@pytest.fixture(scope="module")
def ids():
    return S.set_ids()


# ------------------------------------------------------------------ pins and staging

def test_every_pinned_file_matches_its_sha256():
    assert S.pin_errors() == []
    assert S.errors() == []


def test_set_sizes_and_the_exposed_ids(ids):
    assert {s: len(v) for s, v in ids.items()} == {"1": 42, "2": 91, "3": 69, "4": 84, "dev": 138}
    every = [i for s in S.EVAL_SETS for i in ids[s]]
    assert len(set(every)) == 286 and not set(every) & set(ids["dev"])
    assert len(S.exposed()) == 10 and set(S.exposed()) <= set(every)


@pytest.mark.parametrize("s", ["3", "4"])
def test_sets_3_4_staging_is_the_primary_manifests(s):
    """Same files in the same order with the same sha256, the same brief, output and prompt (so the same title)."""
    m = json.loads(S.read_text(S.SETS[s]["manifest"]))
    assert [(f["path"], f["sha256"]) for f in m["files"]] == [("/work/" + p, S.file_sha(p)) for p in S.files(s)]
    assert [f["from"].split(":", 1)[1] for f in m["files"]] == S.files(s)
    assert m["brief_sha256"] == S.file_sha(S.SETS[s]["brief"])
    assert m["prompt_sha256"] == S.sha256_text(S.prompt(s))
    assert m["output"] == S.OUTPUT and m["save_as"] == f"benchmark/later_readings/readings_v{s}_r1.json"
    assert S.manifest_errors(s) == []


def test_spawn_commands(ids):
    for s in (*S.EVAL_SETS, "dev"):
        a = shlex.split(S.spawn_command(s))
        assert a[:4] == ["office", "spawn", "--clean", "--codex"]
        assert a[a.index("--title") + 1] == S.SETS[s]["title"]
        assert a[a.index("--task-file") + 1] == S.SETS[s]["brief"]
        assert [a[k + 1] for k, x in enumerate(a) if x == "--file"] == S.files(s)
        assert a[a.index("--output") + 1] == "readings.json"
        assert a[a.index("--save-as") + 1] == S.out_dir(s) + "/readings.json"
        assert shlex.split(S.spawn_command(s, rerun=True))[-1] == S.out_dir(s) + "/rerun/readings.json"
        assert S.files(s)[2] == S.SETS[s]["view"] and list(S.view_lines(S.SETS[s]["view"])) == ids[s]


def test_entry_states_every_command_and_pin():
    text = S.read_text(ENTRY)
    assert text.startswith("- 2026-12-11 STEP 0 ENTRY") and "written BEFORE any reader call" in text.split("\n")[0]
    for s in (*S.EVAL_SETS, "dev"):
        assert S.spawn_command(s) in text
        assert S.sha256_text(S.prompt(s)) in text
        for f in [S.SETS[s]["brief"], *S.files(s)]:
            assert S.file_sha(f) in text
    assert S.PINS[S.LAYER_B] in text and S.EVAL_ID_LIST_SHA256 in text and S.PINS[S.PREAMBLE] in text
    assert S.sha256_text(S.read_text("benchmark/crossfamily/within_family.txt")) in text


# ------------------------------------------------------------------ sets 1-2 and dev: derived views and briefs

def test_derived_files_are_what_derive_gives():
    for rel, text in S.derive().items():
        assert S.read_text(rel) == text


@pytest.mark.parametrize("s,key", [("1", "s1"), ("2", "s2"), ("dev", "dev")])
def test_derived_view_rows_equal_stripped_all_rows(s, key, ids):
    view = S.DERIVED[key]["view"]
    sa = S.view_lines(S.VIEW_SA)
    got = S.view_lines(view)
    assert sorted(got) == sorted(S.wanted_ids()[s]) and list(got) == [i for i in sa if i in got]
    assert all(got[i] == sa[i] for i in got)
    assert S.read_text(view) == "".join(sa[i] + "\n" for i in got)


def test_sets_1_2_rows_are_the_primary_readers_view_rows(ids):
    """The per-set views hold the A1 readers' rows (item_id renamed id), field for field."""
    held = [json.loads(x) for x in S.read_text("benchmark/outside/heldout_stripped.jsonl").splitlines() if x.strip()]
    v2 = [json.loads(x) for x in S.read_text("benchmark/outside_v2/stripped.jsonl").splitlines() if x.strip()]
    a1 = {r["item_id"]: {"id": r["item_id"], **{k: v for k, v in r.items() if k != "item_id"}} for r in held}
    a1.update({r["id"]: r for r in v2})
    for s in ("1", "2"):
        rows = {i: json.loads(line) for i, line in S.view_lines(S.SETS[s]["view"]).items()}
        assert list(rows) == ids[s]
        for i in ids[s]:
            assert rows[i] == a1[i] and list(rows[i]) == ["id", "sentence", "scheme", "hypotheses", "location"]


@pytest.mark.parametrize("key", ["s1", "s2", "dev"])
def test_derived_brief_differs_from_v4_only_in_the_view_path(key):
    v4, d = S.read_text(S.BRIEF_V4), S.read_text(S.DERIVED[key]["brief"])
    assert v4.count(S.VIEW_V4) == 2 and d.count(S.DERIVED[key]["view"]) == 2
    assert v4.replace(S.VIEW_V4, S.DERIVED[key]["view"]) == d
    assert d.replace(S.DERIVED[key]["view"], S.VIEW_V4) == v4


# ------------------------------------------------------------------ typing and the outcome rule

def test_frozen_layer_b_is_the_one_that_typed_set_4():
    for r in ("r1", "r2"):
        src = json.loads(S.read_text(f"benchmark/later_readings/readings_v4_{r}.json"))
        out = json.dumps(M.typed(src), indent=1, ensure_ascii=False) + "\n"
        assert out == S.read_text(f"benchmark/later_readings/layer_b_v4_{r}.json")


def test_outcome_rule_gives_the_papers_numbers_for_the_primary_reader_of_sets_1_3(ids):
    c = Counter()
    for s in ("1", "2", "3"):
        o = M.outcomes_v1(M.PRIMARY_V1[s])
        c.update(o[i] for i in ids[s])
    assert c[M.FULL] == 0 and c[M.FULL] + c[M.PART] == 16 and sum(c.values()) == 202


def test_within_family_file_is_current():
    assert M.WITHIN.read_text(encoding="utf-8") == M.within_text()


# STEP 0's guard was `assert not (S.HERE / "out").exists()` ("no output before the pilot"). STEP 1 replaced it by
# `test_out_holds_only_the_dev_pilot_until_the_eval_sessions` (out/ holds only dev/ with the pilot's two files). The
# STEP 3 eval sessions (office workers w1243, w1244, w1242, w1241; cherry-picked unchanged) replace it again, disclosed
# in the STEP 3 entry (20261211T160247Z-p2-cross-family-reader-step3-runs.md): out/ holds dev/ and set1..set4, each with
# exactly readings.json and readings.json.clean.json, all ten pinned by sha256, plus the generated REPORT_STEP5.md
# (reproduced by tests/test_p2_crossfamily_step3.py).
OUT_FILES = {
    "dev/readings.json": "a4314d18a0ba5b0575ba2e35e178cc08dfd9baedbeee9a9ab6c9faf32050ba4e",
    "dev/readings.json.clean.json": "bb3a2e2828e0b7188783a43c934dc79c5239675737504f1168e8f430e754a759",
    "set1/readings.json": "53a7bd254541cf19d669f69a2729ec7f059a500beb2e3fc0e07a331672d2d646",
    "set1/readings.json.clean.json": "c68b9cc6c51ea66289807779a0e799a308f1bc36ac831879034bb11618906f70",
    "set2/readings.json": "d7c9c0a242225f6aff3d6d26393aa6917441c259ecfdf2d91caa4ae31dccb01d",
    "set2/readings.json.clean.json": "4659e231edf565893f5e8373acabbbddcc19d30318602264c2cfc8a60913cf90",
    "set3/readings.json": "8a3657717fcadafa7a56fc19ac3ca7a7e129de9a5a48f0ad65f75f91ff4703a5",
    "set3/readings.json.clean.json": "26810cc950c18deb76ea9e12d48bc00f6e017f2de73d917a4b3ccdc50c6c0baf",
    "set4/readings.json": "26c158c76d7fbbe961777802ac24b8e6ccdc5607385286997efaba22f949eb0a",
    "set4/readings.json.clean.json": "d5f696c15833c7f7ff17743814f19dc9fe2300366fa7972a43c782e94f175096",
}


def test_out_holds_the_dev_pilot_and_the_four_eval_sessions():
    out = S.HERE / "out"
    dirs = ["dev", "set1", "set2", "set3", "set4"]
    assert sorted(p.relative_to(out).as_posix() for p in out.rglob("*")) == sorted(
        [*dirs, *OUT_FILES, "REPORT_STEP5.md"])
    for name, sha in OUT_FILES.items():
        assert S.file_sha(f"benchmark/crossfamily/out/{name}") == sha, name


# ------------------------------------------------------------------ reading an output: counted, never repaired

def _reason(i):
    return {"id": i, "reason": "not-checkable", "note": "fake"}


def _claim_item(i):
    src = json.loads(S.read_text("benchmark/later_readings/readings_v4_r1.json"))
    it = next(e for e in src["items"] if "claims" in e)
    return {**json.loads(json.dumps(it)), "id": i}


def _write(root: Path, rel: str, data):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data if isinstance(data, bytes) else json.dumps(data).encode())
    return p


def _manifest(root: Path, s: str, rerun: bool = False, **over):
    """The manifest a correct session of set s would get (the office's fields `manifest_errors` reads)."""
    m = {"engine": "codex", "codex_model": S.MODEL, "effort": S.EFFORT, "output": "readings.json",
         "files": [{"path": "/work/" + p, "sha256": S.file_sha(p)} for p in S.files(s)],
         "brief_sha256": S.file_sha(S.SETS[s]["brief"]), "prompt_sha256": S.sha256_text(S.prompt(s)), **over}
    return _write(root, S.save_as(s, rerun) + ".clean.json", m)


def _session(root: Path, s: str, data, rerun: bool = False, **over):
    _write(root, S.save_as(s, rerun), data)
    _manifest(root, s, rerun, **over)


def test_classify_counts_invalid_and_missing_and_never_repairs():
    bad = {"id": "b", "claims": []}
    obj = {"policy_sha256": S.PINS[S.POLICY], "reader": "reader",
           "items": [_reason("a"), bad, _claim_item("c"), _reason("d"), _reason("d"), _reason("zz"), "junk"]}
    c = M.classify(obj, ["a", "b", "c", "d", "e"])
    assert c["status"] == {"a": "valid", "b": "invalid", "c": "valid", "d": "missing", "e": "missing"}
    assert c["invalid"]["b"]["item"] == bad and c["invalid"]["b"]["errors"]
    assert c["duplicate"] == ["d"] and [x if isinstance(x, str) else x["id"] for x in c["extra"]] == ["zz", "junk"]
    assert c["file_errors"]     # validate_file sees the invalid item, the duplicate and the wrong id list
    assert obj["items"][1] == bad      # the reader's item is untouched
    assert M.classify(None, ["a"])["status"] == {"a": "missing"}
    assert M.classify([1, 2], ["a"])["status"] == {"a": "missing"}


def test_load_output_on_fake_sessions(tmp_path, ids):
    v = ids["4"]
    # set 4: a file with one invalid item and one id left out
    items = [_reason(i) for i in v if i != v[5]]
    items[3] = {"id": v[3], "reason": "no-such-code", "note": "x"}
    _session(tmp_path, "4", {"policy_sha256": S.PINS[S.POLICY], "reader": "reader", "items": items})
    o = M.load_output("4", tmp_path)
    assert o["counts"] == {"valid": 82, "invalid": 1, "missing": 1} and not o["rerun"]
    assert o["status"][v[3]] == "invalid" and o["status"][v[5]] == "missing"
    assert [e["id"] for e in o["readings"]["items"]] == [i for i in v if i not in (v[3], v[5])]
    assert o["file_errors"]
    # set 3: no output file (mechanical failure) and a re-run's file: the re-run is used
    _session(tmp_path, "3", {"policy_sha256": S.PINS[S.POLICY], "reader": "reader",
                             "items": [_reason(i) for i in ids["3"]]}, rerun=True)
    o = M.load_output("3", tmp_path)
    assert o["rerun"] and o["counts"] == {"valid": 69, "invalid": 0, "missing": 0} and o["file_errors"] == []
    # set 2: a file that is not JSON: every id missing, nothing parsed out of it
    _session(tmp_path, "2", b"{ not json")
    o = M.load_output("2", tmp_path)
    assert o["parse_error"] and o["counts"] == {"valid": 0, "invalid": 0, "missing": 91}
    # set 1: nothing at all
    o = M.load_output("1", tmp_path)
    assert not o["present"] and o["counts"]["missing"] == 42


def test_manifest_check_on_a_fake_manifest(tmp_path):
    _write(tmp_path, S.save_as("4"), {"items": []})
    assert M.manifest_errors("4", tmp_path) == [f"{S.save_as('4')}.clean.json: missing"]
    m = {"engine": "codex", "codex_model": S.MODEL, "effort": S.EFFORT, "output": "readings.json",
         "files": [{"path": "/work/" + p, "sha256": S.file_sha(p)} for p in S.files("4")],
         "brief_sha256": S.file_sha(S.BRIEF_V4), "prompt_sha256": S.sha256_text(S.prompt("4"))}
    _write(tmp_path, S.save_as("4") + ".clean.json", m)
    assert M.manifest_errors("4", tmp_path) == []
    _write(tmp_path, S.save_as("4") + ".clean.json", {**m, "codex_model": "other", "prompt_sha256": "0" * 64})
    assert len(M.manifest_errors("4", tmp_path)) == 2


# ------------------------------------------------------------------ the measures, on fake outputs

def test_measures_on_a_fake_cross_family_run(tmp_path, ids):
    """Set 4: r1's own readings as if the cross-family reader had written them (agreement with the primary is
    total, no candidate reader miss); sets 1-3: every item refused, one id missing and one invalid."""
    rows = _fake_rows(tmp_path, ids)
    sess = {r["set"]: r for r in rows if r["kind"] == "session"}
    cmp_ = {(r["set"], r["vs"]): r for r in rows if r["kind"] == "comparison" and r["typing"] == "primary"}
    a = cmp_["4", "v4_r1"]["agreement"]
    assert a["same"] == a["n"] == 82 and cmp_["4", "v4_r1"]["c_in_full_primary_none"] == []
    assert sess["4"]["status"] == {"valid": 84}
    for s in ("1", "2", "3"):
        assert sess[s]["status"] == {"missing": 1, "invalid": 1, "valid": len(ids[s]) - 2}
        assert cmp_[s, f"set{s}_A1"]["c_in_full_primary_none"] == []
        assert cmp_[s, f"set{s}_A1"]["c2_in_part_primary_none"] == []
        assert M.FULL not in sess[s]["outcomes"] and M.PART not in sess[s]["outcomes"]
        ag = cmp_[s, f"set{s}_A1"]["agreement"]
        head = [i for i in ids[s] if i not in S.exposed()]
        gone = [i for i in ids[s][:2] if i in head]          # the missing and the invalid id, unless exposed
        assert ag["n"] == len(head) - len(gone)
        assert ag["left_out"].get("missing", 0) + ag["left_out"].get("invalid", 0) == len(gone)


def _fake_rows(root: Path, ids) -> list[dict]:
    """Set 4: r1's own readings as if the cross-family reader had written them; sets 1-3: every item refused, the
    first id missing and the second invalid. Each with a correct manifest."""
    r1 = json.loads(S.read_text("benchmark/later_readings/readings_v4_r1.json"))
    _session(root, "4", {k: r1[k] for k in ("policy_sha256", "reader", "items")})
    for s in ("1", "2", "3"):
        it = [_reason(i) for i in ids[s][1:]]
        it[0] = {"id": ids[s][1], "claims": []}
        _session(root, s, {"policy_sha256": S.PINS[S.POLICY], "reader": "reader", "items": it})
    cross = {}
    for s in S.EVAL_SETS:
        o = M.load_output(s, root)
        cross[s] = (o["readings"], o["status"])
    return M.cross_report(cross)


# ------------------------------------------------------------------ pinned and unpinned rows (MEASURES of the entry)

def test_pinned_rows_are_exactly_set_4_and_set_3_vs_the_re_read(tmp_path, ids):
    rows = _fake_rows(tmp_path, ids)
    want_pinned = {("4", "v4_r1"), ("4", "v4_r2"), ("3", "v3_r1"), ("3", "v3_r2")}
    comp = [r for r in rows if r["kind"] == "comparison"]
    assert {(r["set"], r["vs"]) for r in comp} == want_pinned | {
        ("1", "set1_A1"), ("1", "set1_A2"), ("2", "set2_A1"), ("2", "set2_A2"), ("3", "set3_A1"), ("3", "set3_A2")}
    for r in rows:
        assert isinstance(r["pinned"], bool) and r["label"] and r["caveat"] == M.CAVEAT
        assert r["set"] in S.EVAL_SETS                  # every row is about one set: no total over sets
    for r in comp:
        key = (r["set"], r["vs"])
        if r["typing"] == "secondary":
            assert r["pinned"] is False and r["label"].startswith(M.SECONDARY_LABEL)
            assert "secondary typing, for side-by-side with the rule baseline; not a headline" in r["label"]
        elif key in want_pinned:
            assert r["pinned"] is True and r["label"] == M.PINNED_LABEL
        elif key == ("3", "set3_A1"):
            assert r["pinned"] is False
            assert r["label"] == "primary had no manifest; brief not pinned to the primary's"
        else:
            assert r["pinned"] is False and r["label"] == "brief not pinned to the primary's"
    assert {r["typing"] for r in comp} == {"primary", "secondary"}
    assert len([r for r in comp if r["typing"] == "secondary"]) == len(M.comparisons()) == 10
    sess = {r["set"]: r["pinned"] for r in rows if r["kind"] == "session"}
    assert sess == {"1": False, "2": False, "3": True, "4": True}
    text = M.report_text(rows)
    blocks = text.split("\n    measured difference: " + M.CAVEAT + "\n")
    assert len(blocks) == len(rows) + 1 and blocks[-1] == ""
    assert "family plus CLI" not in text


def test_pinned_is_computed_from_the_manifests():
    """pinned(s, ref) compares the reader's manifest prompt_sha256 with set s's cross-family prompt."""
    for s, ref, p, _ in M.comparisons():
        m = M.REF_MANIFEST.get(ref)
        assert p == (m is not None and json.loads(S.read_text(m))["prompt_sha256"] == S.sha256_text(S.prompt(s)))
    assert not M.pinned("4", "v3_r1") and not M.pinned("3", "v4_r1")


def test_no_function_returns_a_total_across_sets():
    import inspect
    names = [n for n, f in inspect.getmembers(M, inspect.isfunction) if f.__module__ == M.__name__]
    assert not [n for n in names if any(w in n.lower() for w in ("total", "pool", "sum", "overall", "combined"))]
    src = inspect.getsource(M)
    assert "for s in S.EVAL_SETS" in src
    for bad in ("sum(r[", "sum(row[", "all_sets", "\"set\": \"all\""):
        assert bad not in src


def test_void_session_is_kept_reported_and_not_measured(tmp_path, ids):
    """Set 4 (and set 3): a manifest whose prompt_sha256 is not the primary's makes the session VOID; the one
    mechanical re-run is used if it is good; if it is VOID too the set is not read."""
    good = {"policy_sha256": S.PINS[S.POLICY], "reader": "reader", "items": [_reason(i) for i in ids["4"]]}
    _session(tmp_path, "4", good, prompt_sha256="0" * 64)
    c = M.session_check("4", False, tmp_path)
    assert c["void"] and not c["usable"] and c["label"] == M.VOID_LABEL and c["present"]
    o = M.load_output("4", tmp_path)
    assert not o["present"] and o["counts"]["missing"] == 84 and o["sessions"][0]["void"]
    _session(tmp_path, "4", good, rerun=True)
    o = M.load_output("4", tmp_path)
    assert o["rerun"] and o["counts"]["valid"] == 84 and o["sessions"][0]["void"]
    assert (tmp_path / S.save_as("4")).is_file()        # the VOID session's files are kept
    _session(tmp_path, "3", {**good, "items": [_reason(i) for i in ids["3"]]}, prompt_sha256="1" * 64)
    assert M.session_check("3", False, tmp_path)["void"]
    # sets 1-2 have no primary manifest: never VOID, but a wrong prompt still fails the manifest check
    _session(tmp_path, "1", {**good, "items": [_reason(i) for i in ids["1"]]}, prompt_sha256="1" * 64)
    c = M.session_check("1", False, tmp_path)
    assert not c["void"] and not c["usable"] and c["manifest_errors"]
    # another model (O5): a mechanical failure, never measured
    _session(tmp_path, "2", {**good, "items": [_reason(i) for i in ids["2"]]}, codex_model="gpt-other")
    assert not M.session_check("2", False, tmp_path)["usable"]


def test_limit_and_void_folders_are_kept_and_never_measured(tmp_path, ids):
    """STEP 1 rule: a session ended by the Codex usage limit keeps its partial output under out/set<N>/limit/; it
    is listed, never used, and does not count as the set's re-run. void/ likewise."""
    good = {"policy_sha256": S.PINS[S.POLICY], "reader": "reader", "items": [_reason(i) for i in ids["4"]]}
    # a complete-looking output with a correct manifest, but under limit/ and void/: never used
    for k in ("limit", "void"):
        _write(tmp_path, f"{S.out_dir('4')}/{k}/readings.json", good)
        _write(tmp_path, f"{S.out_dir('4')}/{k}/readings.json.clean.json", {})
    o = M.load_output("4", tmp_path)
    assert not o["present"] and o["path"] is None and o["counts"]["missing"] == 84
    assert o["kept_not_measured"] == {k: [f"{S.out_dir('4')}/{k}/readings.json",
                                          f"{S.out_dir('4')}/{k}/readings.json.clean.json"] for k in ("void", "limit")}
    # the same command rerun after the reset writes the normal path: that output is used, not a re-run
    _session(tmp_path, "4", good)
    o = M.load_output("4", tmp_path)
    assert o["path"] == S.save_as("4") and not o["rerun"] and o["counts"]["valid"] == 84
    assert len(o["kept_not_measured"]["limit"]) == 2
    assert M.excluded(tmp_path / S.out_dir("4") / "limit" / "readings.json", tmp_path)
    assert M.excluded(tmp_path / S.out_dir("4") / "rerun" / "limit" / "readings.json", tmp_path)
    assert not M.excluded(tmp_path / S.save_as("4", rerun=True), tmp_path)
    assert M.EXCLUDED == ("void", "limit")


def test_no_measure_accepts_the_dev_set(tmp_path, ids):
    """STEP 1, team addition c: dev statuses only in their own row, labelled, never in a measure."""
    with pytest.raises(ValueError):
        M.eval_set("dev")
    with pytest.raises(ValueError):
        M.pinned("dev", "v4_r1")
    dev = {"policy_sha256": S.PINS[S.POLICY], "reader": "reader", "items": [_reason(i) for i in ids["dev"]]}
    _session(tmp_path, "dev", dev)
    o = M.load_output("dev", tmp_path)
    cross = {"dev": (o["readings"], o["status"])}
    with pytest.raises(ValueError):
        M.cross_report(cross)
    row = M.dev_pilot_row(tmp_path)
    assert row["label"] == M.DEV_LABEL == "dev pilot, plumbing only; not a measure" and row["pinned"] is False
    assert row["counts"] == {"valid": 138, "invalid": 0, "missing": 0} and "outcomes" not in row
    with pytest.raises(ValueError):
        M.report_text([row])
    assert M.dev_pilot_text(row).startswith("dev [dev pilot, plumbing only; not a measure; pinned: false]")
    # the eval report never shows a dev row
    rows = _fake_rows(tmp_path, ids)
    assert all(r["set"] in S.EVAL_SETS for r in rows) and M.DEV_LABEL not in M.report_text(rows)


# ------------------------------------------------------------------ the secondary typing (ruling O1)

def test_secondary_layer_b_is_the_baselines_and_types_apart():
    """Recovered from main's history by sha256 (the freeze pin's R1a). Typing set 4's r1 with it moves exactly the
    three items the baseline's post hoc equal-typing file lists (that file used cff9d2fd, whose only change against
    221fc121 is CLAIMKINDS_SHA256 and a comment)."""
    assert S.file_sha(S.LAYER_B_SECONDARY) == "221fc12182bac72eb74c977c6924528e17caffc2f6015e148c6c16be65cb1562"
    assert S.LAYER_B_SECONDARY.endswith(S.PINS[S.LAYER_B_SECONDARY] + ".py")
    assert S.PINS[S.LAYER_B_SECONDARY] in S.read_text("benchmark/prereg/20261211T044554Z-paper2-nonmodel-baseline-freeze-pin.md")
    r1 = json.loads(S.read_text("benchmark/later_readings/readings_v4_r1.json"))
    a, b = M.outcomes_layer_a(r1), M.outcomes_layer_a(r1, secondary=True)
    moved = sorted(i for i in a if a[i] != b[i])
    assert moved == ["chandrashekar_2019_dg_notes:04", "tadmor_1983_numerical_viscosity:03",
                     "tadmor_1983_numerical_viscosity:04"]
    post = S.read_text("benchmark/p2_baseline/eval/posthoc_equal_typing.txt")
    assert "r1 items whose kinds or outcome move under equal typing: 3" in post
    assert all(f"  {i}: " in post and "r1 outcome none -> in full" in post for i in moved)


def test_entry_states_the_rulings_and_labels():
    text = S.read_text(ENTRY)
    for s in (M.CAVEAT, M.UNPINNED_LABEL, M.UNPINNED_NO_MANIFEST_LABEL, M.SECONDARY_LABEL,
              S.PINS[S.LAYER_B_SECONDARY], "never summed", "HEADLINE", "VOID"):
        assert s in text, s
    assert "OPEN" not in text
    # staging.py is frozen (STEP 1 entry): still the STEP 0 bytes. measures.py changed in STEP 1 (the limit/
    # exclusion and the dev guard, disclosed there): the STEP 0 entry keeps its STEP 0 sha256 and the STEP 1 entry
    # pins the current one (tests/test_p2_crossfamily_step1.py).
    code = "benchmark/crossfamily/staging.py"
    assert f"`{code}` {S.file_sha(code)}" in text, code
    assert f"`benchmark/crossfamily/measures.py` {MEASURES_STEP0_SHA256}" in text
    assert text.count("family plus CLI") == text.count('never "family plus CLI" alone') == 1
    for o in ("O1", "O2", "O3", "O4", "O5", "O6"):
        assert f"{o} " in text
