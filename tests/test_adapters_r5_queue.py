"""benchmark/adapters_r5/queue_r5.py on SYNTHETIC slot tables and claims (benchmark/claims_r5/synthetic.py) and the
DEV ONLY fake repository halfheun (benchmark/adapters_r5/dev): which claims need an adapter, dedupe, order, the
resumable input build, the spawn script and the per-key after-steps. No population repository is read or called."""
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
A5 = ROOT / "benchmark/adapters_r5"
DEV_IN = A5 / "dev/inputs/halfheun"
DRY = A5 / "dev/dry_run"
EXPECTED = A5 / "dev/expected"
sys.path.insert(0, str(ROOT / "benchmark/claims_r5"))

from synthetic import claim_obj  # noqa: E402


def _load(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


Q = _load("queue_r5_t", A5 / "queue_r5.py")
P = _load("pack_output_tq", A5 / "pack_output.py")
MF, MK = Q.MF, Q.MK

ALPHA, BETA, GAMMA = "org/alpha", "org/beta", "org/gamma"


# ------------------------------------------------------------------------------------------------ synthetic stage A

def _c(repo, **kw):
    return claim_obj(repo=repo, **kw)


def _slot(state, sid=None, where=None, path=None, r5=None):
    sessions = [{"id": sid, "kind": "orig", "where": where, "primary": "PASS" if state == "filled" else "FAIL",
                 "as_run": "kept", "secondary": None}] if sid else []
    filled = state == "filled"
    return {"sessions": sessions, "readings": {"PRIMARY": {
        "state": state, "id": sid if filled else None, "kind": "orig" if filled else None,
        "source": where if filled else None, "path": path if filled else None,
        "sha256": Q.sha256_bytes((r5 / path).read_bytes()) if filled else None}}}


def refresh_slots(r5):
    """Record each filled PRIMARY file's current sha256 in SLOTS.json (after a test rewrote a claims file)."""
    p = r5 / "SLOTS.json"
    doc = json.loads(p.read_text())
    for row in doc["repos"]:
        for c in row["slots"].values():
            rd = c["readings"]["PRIMARY"]
            if rd["state"] == "filled":
                rd["sha256"] = Q.sha256_bytes((r5 / rd["path"]).read_bytes())
    p.write_text(json.dumps(doc, indent=1))


def make_r5(tmp_path, gamma_w2="void", beta_class="compiled-only"):
    """A synthetic claims_r5 root: REPOS.md, SLOTS.json, out/, out_void/ (no bundles: evidence=False)."""
    r5 = tmp_path / "r5"
    rows = [(ALPHA, "in-scope"), (BETA, beta_class), (GAMMA, "in-scope")]
    md = ["# repos", "", "| # | repo | commit | sha | a | b | class |", "|---|---|---|---|---|---|---|"]
    md += [f"| {i} | {r} | c0 | s0 | 1 | 1 | {cls} |" for i, (r, cls) in enumerate(rows, 1)]
    r5.mkdir()
    (r5 / "REPOS.md").write_text("\n".join(md) + "\n")
    claims = {
        (ALPHA, "w1"): [_c(ALPHA, function="Stepper", scheme="SSPRK33", order=3),
                        _c(ALPHA, function="Stepper", scheme="Heun", order=2),
                        _c(ALPHA, function="Backward", scheme="BDF2", method_class="implicit"),
                        _c(ALPHA, function=None, scheme=None, order=None)],
        (ALPHA, "w2"): [_c(ALPHA, function="LowStore", scheme="custom LS scheme", order=None,
                           method_class="low_storage_rk"),
                        _c(ALPHA, function="Stepper", scheme="SSPRK33", order=3)],
        (BETA, "w1"): [_c(BETA, function="Stepper", scheme="RK4", order=4)],
        (GAMMA, "w1"): [_c(GAMMA, function="Stepper", scheme="SSPRK33", order=3)],
    }
    for (repo, slot), cs in claims.items():
        if repo == GAMMA:
            d = r5 / "out_void" / (repo.replace("/", "__") + f"/{slot}-orig")
        else:
            d = r5 / "out" / repo.replace("/", "__") / slot
        d.mkdir(parents=True)
        (d / "claims.json").write_text(json.dumps(cs, indent=1))
    (r5 / "out_void").mkdir(exist_ok=True)
    (r5 / "out_void" / "INDEX.json").write_text(json.dumps({"sessions": [
        {"id": "g1", "repo": GAMMA, "slot": "w1", "kind": "orig", "dir": "org__gamma/w1-orig"}]}))
    slots = {"repos": [
        {"repo": ALPHA, "slots": {"w1": _slot("filled", "a1", "out", "out/org__alpha/w1/claims.json", r5),
                                  "w2": _slot("filled", "a2", "out", "out/org__alpha/w2/claims.json", r5)}},
        {"repo": BETA, "slots": {"w1": _slot("filled", "b1", "out", "out/org__beta/w1/claims.json", r5),
                                 "w2": _slot("void", "b2", "out_void")}},
        {"repo": GAMMA, "slots": {"w1": _slot("filled", "g1", "out_void", "out_void/org__gamma/w1-orig/claims.json",
                                              r5),
                                  "w2": _slot(gamma_w2)}}]}
    (r5 / "SLOTS.json").write_text(json.dumps(slots, indent=1))
    return r5


def test_primary_reads_slots_json_through_slot_inputs(tmp_path):
    r5 = make_r5(tmp_path)
    got = Q.primary(r5)
    assert got == [(ALPHA, "w1", str(r5 / "out/org__alpha/w1/claims.json")),
                   (ALPHA, "w2", str(r5 / "out/org__alpha/w2/claims.json")),
                   (BETA, "w1", str(r5 / "out/org__beta/w1/claims.json")),
                   (GAMMA, "w1", str(r5 / "out_void/org__gamma/w1-orig/claims.json"))]


def test_primary_is_the_pinned_slot_inputs_module():
    assert Q.SI.__file__ == str(ROOT / "benchmark/claims_r5/slot_inputs.py")


def test_build_refuses_sha256_mismatch_through_driver(tmp_path):
    r5 = make_r5(tmp_path)
    # a claims file changed after SLOTS.json recorded it: slot_inputs.primary refuses, the driver stops
    p = r5 / "out/org__beta/w1/claims.json"
    p.write_text(p.read_text() + "\n")
    with pytest.raises(SystemExit, match="org/beta w1: sha256 mismatch"):
        Q.build_queue(r5, evidence=False)
    out = tmp_path / "QUEUE.json"
    with pytest.raises(SystemExit, match="sha256 mismatch"):
        Q.main(["build", "--out", str(out), "--r5", str(r5)])
    assert not out.exists()


def test_build_needs_adapter_dedupe_and_reasons(tmp_path):
    r5 = make_r5(tmp_path)
    q = Q.build_queue(r5, evidence=False)
    keys = [e["key"] for e in q["entries"]]
    want = sorted([MF.key_of(ALPHA, "Stepper"), MF.key_of(ALPHA, "LowStore"), MF.key_of(GAMMA, "Stepper")])
    assert keys == want
    by = {(e["repo"], e["function"]): e for e in q["entries"]}
    # alpha's resolved claims: 0 = the matched (Stepper, SSPRK33) pair, 1 Heun (A), 2 BDF2 (A), 3 null/null (A),
    # 4 LowStore (B); Stepper is one adapter for claims 0 and 1
    st = by[(ALPHA, "Stepper")]
    assert st["claim_keys"] == ["org/alpha#0", "org/alpha#1"]
    assert st["function_sha256"] == Q.sha256_bytes(b"Stepper") and st["inputs_manifest_sha256"] is None
    assert [c["provenance"] for c in st["claims"]] == ["both writers", "single-writer"]
    # an in-domain claim with a null order still needs an adapter (reach), marked not stage B
    ls = by[(ALPHA, "LowStore")]
    assert ls["claim_keys"] == ["org/alpha#4"] and ls["claims"][0]["stage_b"] is False
    assert st["claims"][0]["stage_b"] is True
    # same function string in another repository: its own key
    assert by[(GAMMA, "Stepper")]["claim_keys"] == ["org/gamma#0"]
    na = {x["claim_key"]: x for x in q["no_adapter"]}
    assert na["org/alpha#2"]["reason"] == "OUT OF DOMAIN: implicit"
    assert na["org/alpha#3"]["reason"] == "OUT OF DOMAIN: no_function_named"
    assert na["org/beta#0"]["reason"] == "OUT OF DOMAIN: compiled"
    assert list(na) == ["org/alpha#2", "org/alpha#3", "org/beta#0"]
    assert q["counts"] == {"entries": 3, "claims_need_adapter": 4, "claims_no_adapter": 3, "refused_slots": 0}
    assert q["refused_slots"] == []
    rs = {r["repo"]: r for r in q["repositories"]}
    assert rs[BETA]["resolution"] == "single-writer repository" and rs[GAMMA]["slots"] == ["w1"]


def test_build_deterministic(tmp_path):
    r5 = make_r5(tmp_path)
    a = Q._dump(Q.build_queue(r5, evidence=False))
    b = Q._dump(Q.build_queue(r5, evidence=False, slots=list(reversed(Q.primary(r5)))))
    assert a == b


def test_build_refuses_pending_slot(tmp_path):
    r5 = make_r5(tmp_path, gamma_w2="pending")
    with pytest.raises(SystemExit, match="pending"):
        Q.build_queue(r5, evidence=False)


def test_build_refuses_unclassifiable_claim(tmp_path):
    r5 = make_r5(tmp_path, beta_class="mystery")
    with pytest.raises(SystemExit, match="org/beta#0: cannot classify"):
        Q.build_queue(r5, evidence=False)


def _bundles(r5):
    """Every claim's evidence file (docs/src/index.md, 19 lines, the quote on line 10) in each repository's bundle."""
    for repo in (ALPHA, BETA, GAMMA):
        d = r5 / "docs" / repo.replace("/", "__") / "docs/src"
        d.mkdir(parents=True)
        (d / "index.md").write_text("".join(f"line {i}\n" if i != 10 else "synthetic quote\n" for i in range(1, 20)))


def _past_eof(repo, **kw):
    """A claim whose evidence lines run past the end of the 19-line evidence file: the loader refuses its file."""
    c = _c(repo, **kw)
    c["doc_evidence"][0]["lines"] = [10, 40]
    return c


def test_build_refused_file_is_an_outcome_not_a_stop(tmp_path):
    r5 = make_r5(tmp_path)
    _bundles(r5)
    bad = r5 / "out/org__alpha/w2/claims.json"
    bad.write_text(json.dumps([_past_eof(ALPHA, function="LowStore", scheme="custom LS scheme", order=None,
                                         method_class="low_storage_rk")]))
    refresh_slots(r5)
    q = Q.build_queue(r5, evidence=True)
    [rf] = q["refused_slots"]
    assert (rf["repo"], rf["slot"], rf["path"]) == (ALPHA, "w2", str(bad))
    assert rf["sha256"] == Q.sha256_bytes(bad.read_bytes())
    assert "line range outside file" in rf["reason"] and "\n" not in rf["reason"]
    # the reason is the loader's own refusal, first line verbatim
    C = sys.modules["claims_v0"]
    with pytest.raises(C.Refused) as ei:
        C.load(str(bad), writer="w2", repo=ALPHA, evidence_checker=C.check_evidence,
               bundle_dir=str(sys.modules["inputs_hash"].bundle_dir(ALPHA, r5)))
    assert rf["reason"] == str(ei.value).splitlines()[0]
    assert q["counts"]["refused_slots"] == 1
    assert [f["slot"] for f in q["slot_files"] if f["repo"] == ALPHA] == ["w1"]
    rs = {r["repo"]: r for r in q["repositories"]}
    # alpha resolves on writer A alone, as for a void writer
    assert rs[ALPHA]["resolution"] == "single-writer repository"
    assert rs[ALPHA]["slots"] == ["w1"] and rs[ALPHA]["refused_slots"] == ["w2"]
    assert rs[ALPHA]["claims"] == 4
    by = {(e["repo"], e["function"]): e for e in q["entries"]}
    assert by[(ALPHA, "Stepper")]["claim_keys"] == ["org/alpha#0", "org/alpha#1"]
    assert all(c["provenance"] == "single-writer repository" for c in by[(ALPHA, "Stepper")]["claims"])
    assert (ALPHA, "LowStore") not in by


def test_build_both_slots_refused_repo_has_no_entries(tmp_path):
    r5 = make_r5(tmp_path)
    _bundles(r5)
    for slot in ("w1", "w2"):
        (r5 / f"out/org__alpha/{slot}/claims.json").write_text(json.dumps([_past_eof(ALPHA, function="Stepper")]))
    refresh_slots(r5)
    q = Q.build_queue(r5, evidence=True)
    assert [(f["repo"], f["slot"]) for f in q["refused_slots"]] == [(ALPHA, "w1"), (ALPHA, "w2")]
    assert all(f["reason"] for f in q["refused_slots"])
    assert not [e for e in q["entries"] if e["repo"] == ALPHA]
    assert not [x for x in q["no_adapter"] if x["repo"] == ALPHA]
    rs = {r["repo"]: r for r in q["repositories"]}
    assert rs[ALPHA]["claims"] == 0 and rs[ALPHA]["need_adapter"] == 0
    assert rs[ALPHA]["resolution"] == "excluded (both writers void twice)"
    assert rs[ALPHA]["slots"] == [] and rs[ALPHA]["refused_slots"] == ["w1", "w2"]
    # the other repositories are queued as before
    assert [e["repo"] for e in q["entries"]] == [GAMMA]


def test_build_still_refuses_in_domain_claim_without_function(tmp_path, monkeypatch):
    r5 = make_r5(tmp_path)
    # domain.classify never calls a function-less claim IN DOMAIN; force it to check the queue's own guard
    import dataclasses
    D = sys.modules["domain"]
    real = D.classify

    def fake(c, cls, spike):
        r = real(c, cls, spike)
        return dataclasses.replace(r, status=D.IN_DOMAIN) if c.function is None else r
    monkeypatch.setattr(D, "classify", fake)
    with pytest.raises(SystemExit, match="IN DOMAIN with no function string"):
        Q.build_queue(r5, evidence=False)


def test_build_cli_writes_queue(tmp_path):
    r5 = make_r5(tmp_path)
    # the CLI runs the quote check: give every claim's evidence file in a bundle
    _bundles(r5)
    out = tmp_path / "QUEUE.json"
    assert Q.main(["build", "--out", str(out), "--r5", str(r5)]) == 0
    assert Q.load_queue(out)["counts"]["entries"] == 3


# ------------------------------------------------------------------------------------------------ inputs (halfheun)

DEV_REPO = "dev/halfheun"


@pytest.fixture
def fake_clones(tmp_path, monkeypatch):
    clones = tmp_path / "clones"
    git_dir = clones / "dev__halfheun"
    subprocess.run([sys.executable, str(A5 / "dev/make_fake_repo.py"), str(git_dir)], check=True,
                   capture_output=True)
    head = subprocess.run(["git", "-C", str(git_dir), "rev-parse", "HEAD"], capture_output=True, text=True,
                          check=True).stdout.strip()
    h, _files, _ = MK.read_subtree(str(git_dir), head)
    monkeypatch.setattr(MK, "archives", lambda: {DEV_REPO: {"commit": head, "tree_sha256": h}})
    return clones


def _queue(*functions, repo=DEV_REPO):
    ents = [{"key": MF.key_of(repo, f), "repo": repo, "function": f, "function_sha256": Q.sha256_bytes(f.encode()),
             "claims": [], "claim_keys": [], "inputs_manifest_sha256": None} for f in functions]
    return {"schema": Q.SCHEMA, "entries": sorted(ents, key=lambda e: e["key"])}


def test_inputs_build_record_and_resume(tmp_path, fake_clones):
    q = _queue("HalfStepHeun", "solve")
    root = tmp_path / "inputs"
    calls = []
    base = Q.default_builder(str(fake_clones))

    def builder(repo, function, out, traceback=None):
        calls.append(function)
        return base(repo, function, out, traceback)

    saved = []
    Q.build_inputs(q, root, builder, save=lambda d: saved.append(Q._dump(d)), log=lambda m: None)
    assert sorted(calls) == ["HalfStepHeun", "solve"] and len(saved) == 2
    for e in q["entries"]:
        folder = root / e["key"]
        assert e["inputs_manifest_sha256"] == Q.sha256_bytes((folder / "MANIFEST.json").read_bytes())
        assert (folder / "FUNCTION.txt").read_text() == e["function"]
        assert MK.check_folder(folder) == []
    # the src/ subtree is the one the committed dev folder holds
    k0 = q["entries"][0]["key"]
    assert sorted(p.relative_to(root / k0 / "src").as_posix() for p in (root / k0 / "src").rglob("*")
                  if p.is_file()) == ["halfheun/__init__.py", "halfheun/integrators.py", "halfheun/kernels.py"]
    # resume: nothing rebuilt
    calls.clear()
    Q.build_inputs(q, root, builder, log=lambda m: None)
    assert calls == []
    # a crash between the build and the save: the intact folder is adopted, not rebuilt
    sha = q["entries"][0]["inputs_manifest_sha256"]
    q["entries"][0]["inputs_manifest_sha256"] = None
    Q.build_inputs(q, root, builder, log=lambda m: None)
    assert calls == [] and q["entries"][0]["inputs_manifest_sha256"] == sha
    # an interrupted build (no MANIFEST.json yet) is rebuilt
    (root / k0 / "MANIFEST.json").unlink()
    Q.build_inputs(q, root, builder, log=lambda m: None)
    assert calls == [q["entries"][0]["function"]]
    assert q["entries"][0]["inputs_manifest_sha256"] == sha  # deterministic build


def test_inputs_refuse_mismatch(tmp_path, fake_clones):
    q = _queue("HalfStepHeun")
    root = tmp_path / "inputs"
    Q.build_inputs(q, root, Q.default_builder(str(fake_clones)), log=lambda m: None)
    q["entries"][0]["inputs_manifest_sha256"] = "0" * 64
    with pytest.raises(SystemExit, match="recorded"):
        Q.build_inputs(q, root, Q.default_builder(str(fake_clones)), log=lambda m: None)
    q["entries"][0]["inputs_manifest_sha256"] = None
    (root / q["entries"][0]["key"] / "FUNCTION.txt").write_text("other")
    with pytest.raises(SystemExit, match="not an intact input folder"):
        Q.build_inputs(q, root, Q.default_builder(str(fake_clones)), log=lambda m: None)


def test_inputs_failed_key_is_recorded_not_a_stop(tmp_path, fake_clones):
    q = _queue("HalfStepHeun", "solve")
    root = tmp_path / "inputs"
    base = Q.default_builder(str(fake_clones))
    bad = q["entries"][0]["function"]

    def builder(repo, function, out, traceback=None):
        if function == bad:
            Path(out).mkdir(parents=True)
            (Path(out) / "partial.txt").write_text("x")
            raise SystemExit("synthetic failure\nsecond line")
        return base(repo, function, out, traceback)

    saved = []
    Q.build_inputs(q, root, builder, save=lambda d: saved.append(d), log=lambda m: None)
    e0, e1 = q["entries"]
    assert e0["inputs_failed"] == {"error": "SystemExit: synthetic failure"}
    assert e0["inputs_manifest_sha256"] is None and not (root / e0["key"]).exists()
    assert "inputs_failed" not in e1 and e1["inputs_manifest_sha256"]
    text = Q.spawn_script(q, root)
    assert f"# {e0['key']}: no writer: inputs failed (SystemExit: synthetic failure)" in text.splitlines()
    assert sum(line.startswith("office spawn") for line in text.splitlines()) == 1
    # a later run retries the failed key and clears the failure once it builds
    Q.build_inputs(q, root, base, log=lambda m: None)
    assert "inputs_failed" not in e0 and e0["inputs_manifest_sha256"]


def test_spawn_script_text(tmp_path, fake_clones):
    q = _queue("HalfStepHeun")
    root = tmp_path / "inputs"
    with pytest.raises(SystemExit, match="inputs not built"):
        Q.spawn_script(q, root)
    Q.build_inputs(q, root, Q.default_builder(str(fake_clones)), log=lambda m: None)
    k = q["entries"][0]["key"]
    assert k == "dev__halfheun__HalfStepHeun__" + Q.sha256_bytes(b"HalfStepHeun")[:10]
    text = Q.spawn_script(q, root)
    lines = text.splitlines()
    assert lines[0] == "#!/bin/sh" and "set -e" in lines
    assert lines[-1] == (f"office spawn --clean --title 'R5 adapter {k}' --task-file "
                         f"benchmark/adapters_r5/ADAPTER_WRITER_BRIEF.md --file {root / k} --output adapter_r5.json "
                         f"--save-as benchmark/adapters_r5/adapters/{k}/adapter_r5.json")
    with pytest.raises(SystemExit, match="absolute"):
        Q.spawn_script(q, Path("rel/inputs"))
    (root / k / "FUNCTION.txt").write_text("changed")
    with pytest.raises(SystemExit, match="not an intact"):
        Q.spawn_script(q, root)


# ------------------------------------------------------------------------------------------------ post (dry run)

DEV_MAN_REPO = json.loads((DEV_IN / "MANIFEST.json").read_text())["repo"]


def _fake_smoke(status, calls):
    def run(adapter, out, repo):
        calls.append(adapter)
        log = {"adapter_sha256": MF.sha256(adapter), "repo": repo,
               "result": {"status": status, "traceback": None if status == "pass" else "Traceback: synthetic\n"}}
        Path(out).write_text(json.dumps(log))
        return log
    return run


def _dry_setup(tmp_path):
    q = _queue("HalfStepHeun", repo=DEV_MAN_REPO)
    e = q["entries"][0]
    root, adapters = tmp_path / "inputs", tmp_path / "adapters"
    shutil.copytree(DEV_IN, root / e["key"])
    e["inputs_manifest_sha256"] = MF.sha256(DEV_IN / "MANIFEST.json")
    (adapters / e["key"]).mkdir(parents=True)
    return q, e["key"], root, adapters


def test_post_waits_for_writer(tmp_path):
    q, k, root, adapters = _dry_setup(tmp_path)
    assert Q.post(q, k, root, adapters, smoke=_fake_smoke("pass", []), log=lambda m: None) == {
        "state": "waiting for writer"}


def test_post_reproduces_dry_run_unpack_and_is_idempotent(tmp_path):
    q, k, root, adapters = _dry_setup(tmp_path)
    shutil.copy(DRY / "adapter_r5.json", adapters / k / "adapter_r5.json")
    calls = []
    r = Q.post(q, k, root, adapters, smoke=_fake_smoke("pass", calls), log=lambda m: None)
    assert r == {"state": "READY"} and len(calls) == 1
    att = adapters / k / "attempt1"
    for n in ("attempt.json", "resolution.json", "adapter.py"):
        assert (att / n).read_bytes() == (DRY / "attempt1" / n).read_bytes(), n
    before = {p.name: p.read_bytes() for p in att.iterdir()}
    r = Q.post(q, k, root, adapters, smoke=_fake_smoke("pass", calls), log=lambda m: None)
    assert r == {"state": "READY"} and len(calls) == 1  # no second smoke
    assert {p.name: p.read_bytes() for p in att.iterdir()} == before
    assert not (adapters / k / "attempt1.verify").exists()


def test_post_accepts_committed_dry_run_attempt_and_never_edits_one(tmp_path):
    q, k, root, adapters = _dry_setup(tmp_path)
    shutil.copy(DRY / "adapter_r5.json", adapters / k / "adapter_r5.json")
    shutil.copytree(DRY / "attempt1", adapters / k / "attempt1")
    calls = []
    # the committed attempt1/smoke.json is the failed run (relative --src): kept as is, PENDING REWRITE
    r = Q.post(q, k, root, adapters, smoke=_fake_smoke("pass", calls), log=lambda m: None)
    assert r == {"state": "PENDING REWRITE"} and calls == []
    (adapters / k / "attempt1/adapter.py").write_text("tampered\n")
    with pytest.raises(SystemExit, match="differs from a fresh unpack"):
        Q.post(q, k, root, adapters, smoke=_fake_smoke("pass", calls), log=lambda m: None)
    assert (adapters / k / "attempt1/adapter.py").read_text() == "tampered\n"


def test_post_rewrite_flow(tmp_path, fake_clones):
    q, k, root, adapters = _dry_setup(tmp_path)
    shutil.copy(DRY / "adapter_r5.json", adapters / k / "adapter_r5.json")
    calls = []
    r = Q.post(q, k, root, adapters, smoke=_fake_smoke("fail", calls), log=lambda m: None)
    assert r == {"state": "PENDING REWRITE"}
    with pytest.raises(SystemExit, match="builder"):
        Q.post(q, k, root, adapters, smoke=_fake_smoke("fail", calls), rewrite=True, log=lambda m: None)
    git_dir = fake_clones / "dev__halfheun"
    head = subprocess.run(["git", "-C", str(git_dir), "rev-parse", "HEAD"], capture_output=True, text=True,
                          check=True).stdout.strip()
    built = []

    def builder(repo, function, out, traceback=None):
        built.append(traceback)
        h, files, _ = MK.read_subtree(str(git_dir), head)
        return MK.write_folder(Path(out), repo, head, h, files, function, ["python"], traceback)

    before = json.dumps(q, sort_keys=True)
    r = Q.post(q, k, root, adapters, smoke=_fake_smoke("fail", calls), rewrite=True, builder=builder,
               log=lambda m: None)
    rin = root / (k + "__rewrite")
    assert built == ["Traceback: synthetic\n"] and (rin / "TRACEBACK.txt").read_text() == "Traceback: synthetic\n"
    assert json.dumps(q, sort_keys=True) == before  # the queue document is never changed by post
    assert r["state"] == "PENDING REWRITE"
    assert r["spawn"] == (f"office spawn --clean --title '{'R5 adapter ' + k + ' (rewrite)'}' --task-file "
                          f"benchmark/adapters_r5/REWRITE_BRIEF.md --file '{rin}' --output adapter_r5.json "
                          f"--save-as '{'benchmark/adapters_r5/adapters/' + k + '/adapter_r5_rewrite.json'}'")
    rec = json.loads((adapters / k / "REWRITE.json").read_text())
    assert rec == {"schema": "adapters_r5/rewrite v1", "key": k, "inputs": str(rin),
                   "inputs_manifest_sha256": MF.sha256(rin / "MANIFEST.json"),
                   "traceback_sha256": MF.sha256(rin / "TRACEBACK.txt"), "spawn": r["spawn"],
                   "recorded_utc": rec["recorded_utc"]}
    rec_bytes = (adapters / k / "REWRITE.json").read_bytes()
    # resumable: a second --rewrite does not rebuild, and REWRITE.json is kept byte for byte (timestamp included)
    r2 = Q.post(q, k, root, adapters, smoke=_fake_smoke("fail", calls), rewrite=True, builder=builder,
                log=lambda m: None)
    assert len(built) == 1 and r2["spawn"] == r["spawn"]
    assert (adapters / k / "REWRITE.json").read_bytes() == rec_bytes
    # the rewrite session's output (our reference answer, packed against the rewrite inputs) -> attempt2, smoked
    work = tmp_path / "work"
    work.mkdir()
    for n in ("adapter.py", "resolution.json"):
        shutil.copy(EXPECTED / n, work / n)
    assert P.pack(str(rin), str(work), str(adapters / k / "adapter_r5_rewrite.json")) == []
    r3 = Q.post(q, k, root, adapters, smoke=_fake_smoke("pass", calls), log=lambda m: None)
    assert r3 == {"state": "READY"}
    att2 = json.loads((adapters / k / "attempt2/attempt.json").read_text())
    assert att2["rewrite"] is True
    # manifest_r5.collect reads the two attempts as the rewrite that passed
    atts = [MF._attempt(tmp_path, adapters / k / d) for d in ("attempt1", "attempt2")]
    assert MF.entry_status(atts)[0] == MF.READY


def _rewrite_builder(fake_clones):
    """A rewrite-input builder on the fake halfheun clone that keeps the queue entry's repository name."""
    git_dir = fake_clones / "dev__halfheun"
    head = subprocess.run(["git", "-C", str(git_dir), "rev-parse", "HEAD"], capture_output=True, text=True,
                          check=True).stdout.strip()

    def builder(repo, function, out, traceback=None):
        h, files, _ = MK.read_subtree(str(git_dir), head)
        return MK.write_folder(Path(out), repo, head, h, files, function, ["python"], traceback)
    return builder


def _rewrite_pending(tmp_path, fake_clones):
    """A key whose attempt1 smoke failed, its rewrite inputs built and REWRITE.json written; -> (q, k, root,
    adapters, builder)."""
    q, k, root, adapters = _dry_setup(tmp_path)
    shutil.copy(DRY / "adapter_r5.json", adapters / k / "adapter_r5.json")
    builder = _rewrite_builder(fake_clones)
    Q.post(q, k, root, adapters, smoke=_fake_smoke("fail", []), rewrite=True, builder=builder, log=lambda m: None)
    assert (adapters / k / "REWRITE.json").exists()
    return q, k, root, adapters, builder


def test_rewrite_rule_is_found_in_the_dated_entries():
    name, rule = Q.rewrite_rule()
    assert rule == Q.REWRITE_RULE
    texts = dict(Q.PI.entries())
    assert rule in " ".join(texts[name].split()) and "CLARIFICATION" in texts[name]


def test_post_rewrite_refuses_a_second_different_rewrite(tmp_path, fake_clones):
    q, k, root, adapters, builder = _rewrite_pending(tmp_path, fake_clones)
    rec_path = adapters / k / "REWRITE.json"
    rec_bytes = rec_path.read_bytes()
    rin = root / (k + "__rewrite")
    # a different rewrite input folder (another traceback): rebuilt by hand, then post --rewrite again
    shutil.rmtree(rin)
    builder(q["entries"][0]["repo"], q["entries"][0]["function"], rin, traceback="Traceback: another\n")
    name, _ = Q.rewrite_rule()
    with pytest.raises(SystemExit, match=r"second rewrite is out of scope \(" + name.replace(".", r"\.")) as ex:
        Q.post(q, k, root, adapters, smoke=_fake_smoke("fail", []), rewrite=True, builder=builder,
               log=lambda m: None)
    assert "inputs_manifest_sha256" in str(ex.value) and "traceback_sha256" in str(ex.value)
    assert Q.REWRITE_RULE in str(ex.value)
    assert rec_path.read_bytes() == rec_bytes  # never overwritten


def test_post_rewrite_refuses_edited_record(tmp_path, fake_clones):
    q, k, root, adapters, builder = _rewrite_pending(tmp_path, fake_clones)
    rec_path = adapters / k / "REWRITE.json"
    rec = json.loads(rec_path.read_text())
    rec["spawn"] = "office spawn something else"
    rec_path.write_text(json.dumps(rec))
    with pytest.raises(SystemExit, match=r"differ: \['spawn'\]"):
        Q.post(q, k, root, adapters, smoke=_fake_smoke("fail", []), rewrite=True, builder=builder,
               log=lambda m: None)


def test_post_attempt2_inputs_must_match_record(tmp_path, fake_clones):
    q, k, root, adapters, builder = _rewrite_pending(tmp_path, fake_clones)
    rin = root / (k + "__rewrite")
    work = tmp_path / "work"
    work.mkdir()
    for n in ("adapter.py", "resolution.json"):
        shutil.copy(EXPECTED / n, work / n)
    # the rewrite output is packed against a different rewrite folder than the one REWRITE.json records
    shutil.rmtree(rin)
    builder(q["entries"][0]["repo"], q["entries"][0]["function"], rin, traceback="Traceback: another\n")
    assert P.pack(str(rin), str(work), str(adapters / k / "adapter_r5_rewrite.json")) == []
    with pytest.raises(SystemExit, match="recorded in .*REWRITE.json"):
        Q.post(q, k, root, adapters, smoke=_fake_smoke("pass", []), log=lambda m: None)
    assert not (adapters / k / "attempt2").exists()


# ------------------------------------------------------------------------------------------------ pinned queue

def _pinned_tree(tmp_path, monkeypatch, doc):
    """A synthetic repository root holding benchmark/adapters_r5/QUEUE.json = doc, and one synthetic dated entry
    naming its sha256 (prereg_entries replaced)."""
    root = tmp_path / "repo"
    path = root / "benchmark/adapters_r5/QUEUE.json"
    path.parent.mkdir(parents=True)
    path.write_text(Q._dump(doc), encoding="utf-8")
    sha = Q.sha256_bytes(path.read_bytes())
    entries = [("x.md", "- 2026-12-07 SYNTHETIC QUEUE: benchmark/adapters_r5/QUEUE.json sha256 " + sha + " lists")]
    monkeypatch.setattr(Q, "prereg_entries", lambda: entries)
    monkeypatch.setattr(Q, "ROOT", root)
    return root, path, sha, entries


def test_queue_pin_latest_entry_and_scope(tmp_path, monkeypatch):
    root, path, sha, entries = _pinned_tree(tmp_path, monkeypatch, _queue("HalfStepHeun"))
    assert Q.queue_pin(path) == sha
    assert Q.queue_pin(tmp_path / "elsewhere/QUEUE.json") is None   # outside the root
    assert Q.queue_pin(root / "benchmark/adapters_r5/OTHER.json") is None
    entries.append(("y.md", "- 2026-12-08 LATER: benchmark/adapters_r5/QUEUE.json sha256 " + "a" * 64))
    assert Q.queue_pin(path) == "a" * 64
    with pytest.raises(SystemExit, match="pinned by a preregistration entry .* has sha256 " + sha):
        Q.load_queue(path)


def test_pinned_queue_refuses_any_change(tmp_path, monkeypatch):
    q = _queue("HalfStepHeun")
    root, path, sha, _ = _pinned_tree(tmp_path, monkeypatch, q)
    assert Q.load_queue(path) == q
    Q.save_queue(path, q)                       # the same bytes: a no-op
    assert Q.sha256_bytes(path.read_bytes()) == sha
    changed = json.loads(json.dumps(q))
    changed["entries"][0]["rewrite_inputs_manifest_sha256"] = "0" * 64
    with pytest.raises(SystemExit, match="would change it"):
        Q.save_queue(path, changed)
    assert Q.sha256_bytes(path.read_bytes()) == sha
    # a file on disk that already differs from its pin: refused on load and on save, never rewritten
    path.write_text(Q._dump(changed), encoding="utf-8")
    for f in (lambda: Q.load_queue(path), lambda: Q.save_queue(path, q)):
        with pytest.raises(SystemExit, match="on disk has sha256"):
            f()
    assert path.read_text(encoding="utf-8") == Q._dump(changed)
    path.unlink()
    with pytest.raises(SystemExit, match="on disk is missing"):
        Q.save_queue(path, q)
    assert not path.exists()


def test_unpinned_queue_is_written(tmp_path):
    path = tmp_path / "QUEUE.json"
    Q.save_queue(path, _queue("HalfStepHeun"))
    Q.save_queue(path, _queue("solve"))
    assert Q.load_queue(path)["entries"][0]["function"] == "solve"


def test_build_cli_refuses_pinned_queue(tmp_path, monkeypatch):
    r5 = make_r5(tmp_path)
    _bundles(r5)
    root, path, sha, _ = _pinned_tree(tmp_path, monkeypatch, _queue("HalfStepHeun"))
    with pytest.raises(SystemExit, match="would change it"):
        Q.main(["build", "--out", str(path), "--r5", str(r5)])
    assert Q.sha256_bytes(path.read_bytes()) == sha
    path.write_text("{}\n")
    with pytest.raises(SystemExit, match="on disk has sha256"):
        Q.main(["build", "--out", str(path), "--r5", str(r5)])
    assert path.read_text() == "{}\n"


def test_inputs_cli_on_pinned_queue(tmp_path, monkeypatch, fake_clones):
    q = _queue("HalfStepHeun")
    inputs = tmp_path / "inputs"
    Q.build_inputs(q, inputs, Q.default_builder(str(fake_clones)), log=lambda m: None)
    root, path, sha, _ = _pinned_tree(tmp_path, monkeypatch, q)
    # the recorded inputs rebuilt (a fresh /tmp): the same MANIFEST sha256, so the queue file is left unchanged
    shutil.rmtree(inputs)
    assert Q.main(["inputs", "--queue", str(path), "--root", str(inputs), "--clones", str(fake_clones)]) == 0
    assert Q.sha256_bytes(path.read_bytes()) == sha and (inputs / q["entries"][0]["key"] / "MANIFEST.json").exists()
    # a pinned queue with a key not yet recorded: the input build would change it, so the run is refused
    q2 = _queue("solve")
    root, path, sha, _ = _pinned_tree(tmp_path / "b", monkeypatch, q2)
    with pytest.raises(SystemExit, match="would change it"):
        Q.main(["inputs", "--queue", str(path), "--root", str(tmp_path / "inputs2"), "--clones", str(fake_clones)])
    assert Q.sha256_bytes(path.read_bytes()) == sha


def test_post_cli_leaves_pinned_queue_alone(tmp_path, monkeypatch, fake_clones):
    q, k, inputs, adapters = _dry_setup(tmp_path)
    shutil.copy(DRY / "adapter_r5.json", adapters / k / "adapter_r5.json")
    root, path, sha, _ = _pinned_tree(tmp_path, monkeypatch, q)
    monkeypatch.setattr(Q, "repo_smoke", _fake_smoke("fail", []))
    builder = _rewrite_builder(fake_clones)
    monkeypatch.setattr(Q, "default_builder", lambda clones: builder)
    argv = ["post", "--queue", str(path), "--root", str(inputs), "--key", k, "--adapters", str(adapters)]
    assert Q.main(argv) == 0                                   # attempt1 unpacked and smoked (fail)
    assert Q.main(argv + ["--rewrite"]) == 0
    assert Q.sha256_bytes(path.read_bytes()) == sha
    assert json.loads((adapters / k / "REWRITE.json").read_text())["key"] == k


def test_post_refuses_wrong_key(tmp_path):
    q, k, root, adapters = _dry_setup(tmp_path)
    q["entries"][0]["function"] = "other"
    with pytest.raises(SystemExit, match="key_of"):
        Q.post(q, k, root, adapters, smoke=_fake_smoke("pass", []), log=lambda m: None)
