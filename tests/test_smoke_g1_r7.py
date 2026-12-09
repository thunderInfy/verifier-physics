"""Round 7, G1: the smoke override and the post-writer commands (benchmark/claims_r7/g1_writers/smoke_g1_r7.py)."""
import hashlib
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, "benchmark", "claims_r7", "g1_writers")
sys.path.insert(0, W)

import smoke_g1_r7 as SM  # noqa: E402

P, QR6, S5, S6 = SM.P, SM.QR6, SM.S5, SM.S6
H5 = S5._harvest()


def rb(*p):
    with open(os.path.join(ROOT, *p), "rb") as fh:
        return fh.read()


def sha(b):
    return hashlib.sha256(b).hexdigest()


# ------------------------------------------------------------------ launches

def capture(fn, adapter, repo, work, monkeypatch):
    """Every sandboxed call the smoke function makes (nothing runs): (sb, wdir relative to work, timeout, cmd with
    work's path replaced)."""
    got = []

    def fake(wdir, timeout, cmd, log):
        got.append((H5.SB, os.path.relpath(wdir, work), timeout, [str(c).replace(work, "<w>") for c in cmd]))
        return "crash", "tail"
    monkeypatch.setattr(H5, "_timed_sb", fake)
    fn(adapter, os.path.join(work, "smoke.json"), repo, work)
    assert H5._timed_sb is fake
    return got


def all_keys():
    """Every round 6 key of INPUTS_R6.json and MANIFEST_R6_RUN.json, plus one synthetic key per population repository
    and language."""
    out = {}
    for k in json.loads(rb("benchmark/adapters_r6/INPUTS_R6.json"))["keys"]:
        out[k["folder"]] = (k["repo"], "julia")
    for key, e in json.loads(rb("benchmark/claims_r6/MANIFEST_R6_RUN.json"))["entries"].items():
        out[key] = (e["repo"], e.get("language") or "julia")
    for repo in json.loads(rb("benchmark/stepmap/population_archives.json"))["archives"]:
        for lang in ("python", "julia"):
            out[f"synthetic__{repo.replace('/', '__')}__{lang}"] = (repo, lang)
    return out


def test_other_keys_smoke_launch_unchanged(monkeypatch, tmp_path):
    monkeypatch.setattr(S5, "env_check", lambda repo, H=None: (True, None))
    monkeypatch.setattr(SM, "g1_env_check", lambda repo, H=None: (True, None))
    n = 0
    for folder, (repo, lang) in sorted(all_keys().items()):
        if P.is_g1(folder):
            continue
        a = tmp_path / ("a.py" if lang == "python" else "a.jl")
        a.write_text("x")
        assert SM.smoke_fn_for(folder) is SM.round6_smoke
        w1, w2 = str(tmp_path / "w1"), str(tmp_path / "w2")
        got = capture(SM.smoke_fn_for(folder), str(a), repo, w1, monkeypatch)
        want = capture(lambda *x: S6.smoke(x[0], x[1], repo=x[2], work=x[3], timeout=QR6.SMOKE_TIMEOUT), str(a), repo,
                       w2, monkeypatch)
        assert got == want and len(got) == 2 and all(g[0].endswith("benchmark/stepmap/sb.sh") for g in got), folder
        n += 1
    assert n > 40
    assert H5.SB.endswith("benchmark/stepmap/sb.sh") and S5.env_check is not SM.g1_env_check


def test_g1_keys_smoke_under_sb_g1_with_r7_project(monkeypatch, tmp_path):
    monkeypatch.setattr(S5, "env_check", lambda repo, H=None: (True, None))
    monkeypatch.setattr(SM, "g1_env_check", lambda repo, H=None: (True, None))
    a = tmp_path / "adapter.jl"
    a.write_text("x")
    for folder in P.G1_KEYS:
        assert SM.smoke_fn_for(folder) is SM.g1_smoke_call
        assert SM.smoke_fn_for(folder + "/rewrite") is SM.g1_smoke_call
        w1, w2 = str(tmp_path / "w1"), str(tmp_path / "w2")
        got = capture(SM.smoke_fn_for(folder), str(a), P.REPO, w1, monkeypatch)
        want = capture(SM.round6_smoke, str(a), P.REPO, w2, monkeypatch)
        assert len(got) == len(want) == 2
        for g, r in zip(got, want):
            assert g[0] == P.SB_G1 and r[0] == H5.SB and g[1:3] == r[1:3]
            assert [x for x in g[3] if x not in r[3]] == [P.G1_PROJECT]
            assert [x for x in r[3] if x not in g[3]] == [P.HARVEST_PROJECT]
            assert not [x for x in g[3] if "member" in x or "run_probe" in x]     # no member hash in the smoke
    assert H5.SB.endswith("benchmark/stepmap/sb.sh") and S5.env_check is not SM.g1_env_check


def test_g1_smoke_restores_on_error(monkeypatch):
    before = (H5.SB, H5._timed_sb, H5.repo_site, S5.env_check)
    with pytest.raises(RuntimeError):
        with SM.g1_smoke():
            assert H5.SB == P.SB_G1 and S5.env_check is SM.g1_env_check
            raise RuntimeError("x")
    assert (H5.SB, H5._timed_sb, H5.repo_site, S5.env_check) == before


def test_g1_env_check_reads_round7_tree(monkeypatch, tmp_path):
    arch = SM.MI.mk().archives()[P.REPO]
    monkeypatch.setattr(P, "R7_ROOT", str(tmp_path))
    monkeypatch.setattr(P, "R7_SRC", str(tmp_path / "src"))
    assert SM.g1_env_check(P.REPO)[0] is False
    for m in SM.R7_MARKERS:
        (tmp_path / m).write_text("")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / ".h3_commit").write_text("0" * 40 + "\n")
    ok, why = SM.g1_env_check(P.REPO)
    assert not ok and "is not the record commit" in why
    (tmp_path / "src" / ".h3_commit").write_text(arch["commit"] + "\n")
    assert SM.g1_env_check(P.REPO) == (True, None)
    assert SM.g1_env_check("other/repo")[0] is False


# ------------------------------------------------------------------ smoke rows, rewrite, freeze (synthetic)

def packed(k, manifest_sha, src="const CONTRACT = 1\n"):
    res = {"status": "RESOLVED", "adapter_file": "adapter.jl", "function": k["function"]}
    return {"schema": QR6.PO.OUT_SCHEMA, "inputs_manifest_sha256": manifest_sha, "resolution": res,
            "adapter": {"file": "adapter.jl", "source": src, "sha256": sha(src.encode())}}


def fake_smoke(status_of):
    def fn(adapter, out, repo, work):
        st = status_of(adapter)
        res = {"status": st, "failed_call": None if st == "pass" else "typed",
               "traceback": None if st == "pass" else "MethodError: no method matching thing(::Foo)"}
        return {"result": res, "float": {"result": {"status": "pass"}, "wall_s": 1.0},
                "typed": {"status": st, "construction_logged": False, "probe_stopped": False, "wall_s": 1.0}}
    return fn


def setup_out(tmp_path, rewrite_src=None):
    rec = SM.record()
    out = tmp_path / "out"
    for k in rec["keys"]:
        d = out / k["folder"]
        d.mkdir(parents=True)
        (d / "adapter_r6.json").write_text(json.dumps(packed(k, k["inputs_manifest_sha256"], "first\n")))
        if rewrite_src is not None:
            (d / "rewrite").mkdir()
            (d / "rewrite" / "adapter_r6.json").write_text(json.dumps(packed(k, "f" * 64, rewrite_src)))
    return rec, out


def fake_rewrite_folder(k, tb, root, clones=None, built=None):
    return {"inputs": str(root / k["folder"]), "inputs_manifest_sha256": "f" * 64, "traceback_sha256": sha(tb.encode()),
            "spawn": SM.spawn_rewrite_line(k, root)}


def test_smoke_pass_needs_no_rewrite(tmp_path):
    rec, out = setup_out(tmp_path)
    doc = SM.smoke(rec, out, tmp_path / "rw", smoke_fn=fake_smoke(lambda a: "pass"), log=lambda m: None)
    assert [r["final"] for r in doc["rows"]] == ["PASS", "PASS"]
    assert all(r["final_adapter"].startswith(SM.MI.SAVE_BASE + "/") for r in doc["rows"])
    assert (out / rec["keys"][0]["folder"] / "adapter.jl").read_text() == "first\n"
    assert SM.rewrite_script(doc) is None


def test_smoke_fail_then_rewrite(monkeypatch, tmp_path):
    monkeypatch.setattr(SM, "rewrite_folder", fake_rewrite_folder)
    rec, out = setup_out(tmp_path)
    fail_first = fake_smoke(lambda a: "fail" if "/rewrite/" not in a else "pass")
    doc = SM.smoke(rec, out, tmp_path / "rw", smoke_fn=fail_first, log=lambda m: None)
    assert [r["final"] for r in doc["rows"]] == ["WAITING", "WAITING"]
    r0 = doc["rows"][0]
    assert r0["overall"] == "FAIL" and r0["rewrite"]["spawn"].endswith(
        f"--save-as {SM.MI.SAVE_BASE}/{r0['key']}/rewrite/adapter_r6.json")
    assert "--task-file benchmark/claims_r7/g1_writers/REWRITE_BRIEF_G1_R7.md" in r0["rewrite"]["spawn"]
    # the rewrite ran: passes -> PASS with the rewrite's adapter; fails -> UNKNOWN (adapter), no second rewrite
    for src, st, final in (("second\n", "pass", "PASS"), ("third\n", "fail", "UNKNOWN (adapter)")):
        rec, out = setup_out(tmp_path / st, rewrite_src=src)
        fn = fake_smoke(lambda a, st=st: "fail" if "/rewrite/" not in a else st)
        doc = SM.smoke(rec, out, tmp_path / "rw", smoke_fn=fn, log=lambda m: None)
        assert [r["final"] for r in doc["rows"]] == [final, final]
        if final == "PASS":
            assert doc["rows"][0]["final_adapter"].endswith("/rewrite/adapter.jl")
        else:
            assert doc["rows"][0]["final_adapter"] is None


def test_smoke_refuses_a_record_for_other_inputs(tmp_path):
    rec, out = setup_out(tmp_path)
    k = rec["keys"][0]
    (out / k["folder"] / "adapter_r6.json").write_text(json.dumps(packed(k, "0" * 64)))
    with pytest.raises(SystemExit, match="refused"):
        SM.smoke(rec, out, tmp_path / "rw", smoke_fn=fake_smoke(lambda a: "pass"), log=lambda m: None)


def test_freeze_lists_probe_code_and_adapters(monkeypatch, tmp_path):
    rows = [{"claim": "c#0", "key": "k0", "final": "PASS", "final_adapter": "benchmark/claims_r7/g1_member/member.jl"},
            {"claim": "c#1", "key": "k1", "final": "UNKNOWN (adapter)", "final_adapter": None}]
    sj = tmp_path / "SMOKE_G1_R7.json"
    sj.write_text("{}")
    monkeypatch.setattr(SM, "SMOKE_JSON", sj)
    monkeypatch.setattr(SM, "_rel", lambda p: os.path.relpath(p, ROOT))
    doc = SM.freeze_doc({"rows": rows})
    assert doc["keys"][0]["adapter_sha256"] == sha(rb("benchmark/claims_r7/g1_member/member.jl"))
    assert "adapter_sha256" not in doc["keys"][1]
    for f in ("probe_g1_r7.py", "run_probe_g1.jl", "member_hook.jl", "member_hash.jl", "sb_g1.sh"):
        assert f"benchmark/claims_r7/g1_member/{f}" in doc["probe_code"]


def test_rewrite_brief_is_round6_rewrite_brief_plus_member_bullet():
    r6 = rb("benchmark/adapters_r6/REWRITE_BRIEF_R6.md").decode().splitlines()
    g1 = rb("benchmark/claims_r7/g1_writers/REWRITE_BRIEF_G1_R7.md").decode().splitlines()
    i = next(n for n, (a, b) in enumerate(zip(r6, g1)) if a != b)
    k = len(g1) - len(r6)
    assert g1[:i] == r6[:i] and g1[i + k:] == r6[i:]
    wb = rb("benchmark/claims_r7/g1_writers/ADAPTER_WRITER_BRIEF_G1_R7.md").decode()
    assert "\n".join(g1[i:i + k]) in wb and g1[i].startswith("- `MEMBER.txt`")


def test_readme_lists_the_post_writer_commands():
    t = rb("benchmark/claims_r7/g1_writers/README.md").decode()
    for c in ("smoke_g1_r7.py unpack", "smoke_g1_r7.py smoke", "smoke_g1_r7.py rewrite-script",
              "smoke_g1_r7.py freeze"):
        assert c in t, c
