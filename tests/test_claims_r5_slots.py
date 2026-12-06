"""Round 5 slot table under PRIMARY / AS-RUN / SECONDARY (benchmark/claims_r5/slots.py; ARTIFACT_PREREG.md s15 AUDIT
PRIMARY CORRECTED). Synthetic inputs, plus a check that the committed SLOTS.json/SLOTS.md match the committed files."""
import hashlib
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R5 = os.path.join(ROOT, "benchmark", "claims_r5")
sys.path.insert(0, R5)

import slots as S  # noqa: E402

OLD = "Clean-room audit for {id}: 5 tool calls, {n} naming a path outside /work.\n"
NEW = ("Clean-room audit for {id}: 5 tool calls; {n} touch a path outside /work, {net} use the network, "
       "0 use the sandbox's private /tmp.\n")


def _w(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        if isinstance(obj, str):
            f.write(obj)
        else:
            json.dump(obj, f)


def CLAIMS(i):
    return f'[{{"function": "f_{i}"}}]\n'


def _sha(i):
    return hashlib.sha256(CLAIMS(i).encode()).hexdigest()


def make_root(tmp, sessions, secondary, pending_audit):
    """sessions: (id, repo, slot, kind, started, where, primary). pending_audit: id -> audit.txt text."""
    repos = ["a/one", "b/two", "c/three", "d/four"]
    _w(os.path.join(tmp, "REPOS.md"), "# x\n\n| # | repository | c |\n|---|---|---|\n"
       + "".join(f"| {i + 1} | {r} | 1 |\n" for i, r in enumerate(repos)))
    _w(os.path.join(tmp, "audit_primary", "SESSIONS.json"), {"sessions": [
        {"id": i, "repo": r, "slot": s, "kind": k, "started": t, "where": w, "verdict": v}
        for i, r, s, k, t, w, v in sessions]})
    _w(os.path.join(tmp, "audit_secondary", "SUMMARY.json"),
       {"sessions": {i: {"verdict": v} for i, v in secondary.items()}})
    void, pend = [], []
    for i, r, s, k, t, w, v in sessions:
        d = f"{r.replace('/', '__')}/{s}"
        if w == "out":
            _w(os.path.join(tmp, "out", d, "claims.json.clean.json"), {"worker": i})
            _w(os.path.join(tmp, "out", d, "claims.json"), CLAIMS(i))
        elif w == "out_void":
            void.append({"id": i, "dir": f"{d}-{k}"})
            _w(os.path.join(tmp, "out_void", f"{d}-{k}", "claims.json"), CLAIMS(i))
        else:
            _w(os.path.join(tmp, "out_pending", f"{d}-{k}", "claims.json"), CLAIMS(i))
            pend.append({"id": i, "dir": f"{d}-{k}"})
            _w(os.path.join(tmp, "out_pending", f"{d}-{k}", "audit.txt"), pending_audit[i])
    _w(os.path.join(tmp, "out_void", "INDEX.json"), {"sessions": void})
    _w(os.path.join(tmp, "out_pending", "INDEX.json"), {"sessions": pend})
    return str(tmp)


SESSIONS = [
    # a/one w1: kept, PRIMARY PASS, SECONDARY FAIL
    ("x1", "a/one", "w1", "orig", "T01", "out", "PASS"),
    # a/one w2: listed rerun first to check start ordering; orig FAILs PRIMARY, rerun passes; both voided as run
    ("x3", "a/one", "w2", "rerun", "T03", "out_void", "PASS"),
    ("x2", "a/one", "w2", "orig", "T02", "out_void", "FAIL"),
    # b/two w1: not merged, flagged by the old instrument, no rerun; no SECONDARY verdict
    ("x4", "b/two", "w1", "orig", "T04", "out_pending", "PASS"),
    # b/two w2: not merged, new-format audit unflagged
    ("x5", "b/two", "w2", "orig", "T05", "out_pending", "PASS"),
    # d/four: both slots FAIL PRIMARY, kept as run
    ("x6", "d/four", "w1", "orig", "T06", "out", "FAIL"),
    ("x7", "d/four", "w2", "orig", "T07", "out", "FAIL"),
]
SECONDARY = {"x1": "FAIL", "x2": "PASS", "x3": "FAIL", "x5": "PASS", "x6": "PASS", "x7": "FAIL"}
PENDING = {"x4": OLD.format(id="x4", n=1), "x5": NEW.format(id="x5", n=0, net=0)}


@pytest.fixture
def table(tmp_path):
    d = S.build(make_root(tmp_path, SESSIONS, SECONDARY, PENDING))
    return {r["repo"]: r for r in d["repos"]}, d


def _rd(t, repo, slot):
    return t[repo]["slots"][slot]["readings"]


def test_primary_earliest_pass(table):
    t, _ = table
    assert _rd(t, "a/one", "w1")["PRIMARY"]["id"] == "x1"
    assert _rd(t, "a/one", "w2")["PRIMARY"] == {"state": "filled", "id": "x3", "kind": "rerun", "source": "out_void",
                                                "path": "out_void/a__one/w2-rerun/claims.json", "sha256": _sha("x3")}
    assert [s["id"] for s in t["a/one"]["slots"]["w2"]["sessions"]] == ["x2", "x3"]


def test_every_reading_names_its_file(table):
    t, d = table
    for row in t.values():
        for c in row["slots"].values():
            for r in S.READINGS:
                rd = c["readings"][r]
                assert {"source", "path", "sha256"} <= set(rd)
                if rd["state"] == "filled":
                    assert rd["source"] in S.SOURCES and rd["path"].startswith(rd["source"] + "/")
                    assert rd["sha256"] == _sha(rd["id"])
                else:
                    assert rd["source"] is None and rd["path"] is None and rd["sha256"] is None
    assert _rd(t, "a/one", "w1")["PRIMARY"]["path"] == "out/a__one/w1/claims.json"
    assert _rd(t, "b/two", "w2")["PRIMARY"]["path"] == "out_pending/b__two/w2-orig/claims.json"
    # PRIMARY: x1 (out), x3 (out_void), x4 + x5 (out_pending); d/four void x2; c/three pending x2
    assert d["primary_by_source"] == {"out": 1, "out_void": 1, "out_pending": 2, "void": 2, "pending": 2}
    assert "PRIMARY slots by source: out 1, out_void 1, out_pending 2 (not filled: void 2, pending 2)" in S.render_md(d)


def test_as_run_kept_void_and_pending(table):
    t, _ = table
    assert _rd(t, "a/one", "w1")["AS-RUN"] == {"state": "filled", "id": "x1", "kind": "orig", "merged": True,
                                               "source": "out", "path": "out/a__one/w1/claims.json",
                                               "sha256": _sha("x1")}
    assert _rd(t, "a/one", "w2")["AS-RUN"]["state"] == "void"
    assert _rd(t, "b/two", "w1")["AS-RUN"]["state"] == "flagged, no rerun"
    assert _rd(t, "b/two", "w2")["AS-RUN"] == {"state": "filled", "id": "x5", "kind": "orig", "merged": False,
                                               "source": "out_pending",
                                               "path": "out_pending/b__two/w2-orig/claims.json", "sha256": _sha("x5")}
    # as run, out/ is kept whatever the corrected verdict says
    assert _rd(t, "d/four", "w1")["AS-RUN"]["id"] == "x6"


def test_secondary(table):
    t, _ = table
    assert _rd(t, "a/one", "w1")["SECONDARY"]["state"] == "void"
    assert _rd(t, "a/one", "w2")["SECONDARY"]["id"] == "x2"
    assert _rd(t, "b/two", "w1")["SECONDARY"]["state"] == "no verdict"
    assert _rd(t, "b/two", "w2")["SECONDARY"]["id"] == "x5"


def test_differ_marks(table):
    t, d = table
    a1 = t["a/one"]["slots"]["w1"]
    assert a1["differ"] and a1["differ_from_primary"] == ["SECONDARY"]
    assert set(t["a/one"]["slots"]["w2"]["differ_from_primary"]) == {"AS-RUN", "SECONDARY"}
    assert not t["b/two"]["slots"]["w2"]["differ"]
    assert not t["c/three"]["slots"]["w1"]["differ"]
    assert d["n_slots_differ"] == sum(r["slots"][s]["differ"] for r in d["repos"] for s in ("w1", "w2"))


def test_pending_and_stage_a_void(table):
    t, _ = table
    assert all(_rd(t, "c/three", s)[r]["state"] == "pending" for s in ("w1", "w2") for r in S.READINGS)
    assert t["c/three"]["status"] == {"PRIMARY": "pending", "AS-RUN": "pending", "SECONDARY": "pending"}
    assert t["d/four"]["status"]["PRIMARY"] == "stage A void"
    assert t["d/four"]["status"]["AS-RUN"] == "2 of 2 slots filled"
    assert t["d/four"]["status"]["SECONDARY"] == "1 of 2 slots filled"
    assert t["d/four"]["status_differ"]


def test_render_md_mentions_every_repo(table):
    _, d = table
    md = S.render_md(d)
    for r in ("a/one", "b/two", "c/three", "d/four"):
        assert f"| {r} |" in md
    assert "x5 (orig, not merged)" in md


def test_stored_flag_formats():
    assert S.stored_flag(OLD.format(id="w1", n=2))
    assert not S.stored_flag(OLD.format(id="w1", n=0))
    assert S.stored_flag(NEW.format(id="w1", n=0, net=1))
    assert not S.stored_flag(NEW.format(id="w1", n=0, net=0))
    with pytest.raises(ValueError):
        S.stored_flag("something else\n")


def test_inconsistent_where_rejected(tmp_path):
    bad = [("x1", "a/one", "w1", "orig", "T01", "out", "PASS")]
    root = make_root(tmp_path, bad, {}, {})
    p = os.path.join(root, "audit_primary", "SESSIONS.json")
    with open(p) as f:
        data = json.load(f)
    data["sessions"][0]["where"] = "out_void"
    _w(p, data)
    with pytest.raises(ValueError):
        S.build(root)


def test_unknown_repo_rejected(tmp_path):
    root = make_root(tmp_path, [("x1", "z/none", "w1", "orig", "T01", "out", "PASS")], {}, {})
    with pytest.raises(ValueError):
        S.build(root)


def test_committed_slots_match_committed_files():
    d = S.build(R5)
    with open(os.path.join(R5, "SLOTS.json")) as f:
        assert json.load(f) == json.loads(json.dumps(d))
    with open(os.path.join(R5, "SLOTS.md")) as f:
        assert f.read() == S.render_md(d)
