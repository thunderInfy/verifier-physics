"""Round 7, G1: the contract addendum, the writer inputs and spawn script (benchmark/claims_r7/g1_writers/), and the
probe override for Trixi.jl #0 / #1 (benchmark/claims_r7/g1_member/probe_g1_r7.py, sb_g1.sh)."""
import hashlib
import json
import os
import re
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R7 = os.path.join(ROOT, "benchmark", "claims_r7")
W = os.path.join(R7, "g1_writers")
G = os.path.join(R7, "g1_member")
sys.path.insert(0, W)
sys.path.insert(0, G)

import make_g1_inputs as MI  # noqa: E402
import probe_g1_r7 as P  # noqa: E402

H = P.H


def rb(*p):
    with open(os.path.join(ROOT, *p), "rb") as fh:
        return fh.read()


def sha(b):
    return hashlib.sha256(b).hexdigest()


INPUTS = json.loads(rb("benchmark/claims_r7/g1_writers/inputs.json"))
CONTRACT = rb("benchmark/claims_r7/CONTRACT_G1_R7.md").decode()
CONTRACT_R6 = rb("benchmark/adapters_r6/CONTRACT_R6.md").decode()


# ------------------------------------------------------------------ contract addendum

def item7_lines():
    text = rb("benchmark/claims_r7/PREREG_R7.md").decode()
    entry = text[text.index("## 2026-12-08 Round 7, G1"):]
    lines = entry.splitlines()
    i = next(n for n, ln in enumerate(lines) if ln.startswith("7. Contract:"))
    out = [lines[i]]
    for ln in lines[i + 1:]:
        if not ln.startswith("   "):
            break
        out.append(ln)
    return out


def test_addendum_is_round6_contract_plus_one_section():
    assert CONTRACT.startswith(CONTRACT_R6)
    added = CONTRACT[len(CONTRACT_R6):]
    assert [ln for ln in added.splitlines() if ln.startswith("#")] == \
        ["## Member channel (round 7, G1: trixi-framework/Trixi.jl #0 and #1 only)"]


def test_addendum_quotes_item7_verbatim():
    lines = item7_lines()
    assert len(lines) == 2 and "build `semi` from the docs lines named in MEMBER.txt" in lines[0]
    added = CONTRACT[len(CONTRACT_R6):]
    assert "\n".join("> " + ln for ln in lines) in added


def test_addendum_rules():
    added = CONTRACT[len(CONTRACT_R6):]
    for s in ("may evaluate the docs lines named in MEMBER.txt", "to build `semi`",
              "must construct the member from the docs constructor call", "must not hard-code coefficients",
              "must not read hashes from MEMBER.txt", "must not call\n  `check_member` itself: the probe does that"):
        assert s in added, s


def test_addendum_member_rule():
    added = CONTRACT[len(CONTRACT_R6):]
    rules = [b for b in added.split("\n- ")[1:]]
    member = [r for r in rules if "`MEMBER`" in r]
    assert len(member) == 1 and len(rules) == 4
    r = " ".join(member[0].split())
    for s in ("binds the member it constructed to the module-level name `MEMBER`",
              "`const MEMBER = <the constructor call>` at the top level", "integrates with that same object",
              "constructs no other member", "how the probe applies item 3 of the round 7 writer entry"):
        assert s in r, s
    assert not set(r.lower().replace(":", " ").split()) & {"sha256", "hash", "hashes", "blas", "residual", "order"}


def test_g1_julia_template_is_round6_plus_member_comment():
    r6 = rb("benchmark/adapters_r6/templates/adapter_template.jl").decode().splitlines()
    g1 = rb("benchmark/claims_r7/g1_writers/templates/adapter_template.jl").decode().splitlines()
    i = next(n for n, (a, b) in enumerate(zip(r6, g1)) if a != b)
    k = len(g1) - len(r6)
    assert g1[:i] == r6[:i] and g1[i + k:] == r6[i:]
    added = g1[i:i + k]
    assert all(ln.startswith("#") or ln == "" for ln in added)
    assert "# const MEMBER = <the constructor call>" in added
    assert MI.TEMPLATE_JL.read_bytes() == rb("benchmark/claims_r7/g1_writers/templates/adapter_template.jl")


# ------------------------------------------------------------------ brief

def test_brief_is_round6_brief_plus_one_bullet():
    r6 = rb("benchmark/adapters_r6/ADAPTER_WRITER_BRIEF_R6.md").decode().splitlines()
    g1 = rb("benchmark/claims_r7/g1_writers/ADAPTER_WRITER_BRIEF_G1_R7.md").decode().splitlines()
    i = next(n for n, (a, b) in enumerate(zip(r6, g1)) if a != b)
    k = len(g1) - len(r6)
    assert g1[:i] == r6[:i] and g1[i + k:] == r6[i:]
    added = "\n".join(g1[i:i + k])
    assert added.startswith("- `MEMBER.txt` and `docs/src/time_integration.md` (round 7 addendum)")
    assert "CONTRACT_G1_R7.md" in added and "Member channel" in added
    assert "`const MEMBER = ...`" in added and "integrate\n  with that same object" in added
    assert not set(added.lower().split()) & {"order", "expected", "residual", "verified", "exact"}


# ------------------------------------------------------------------ inputs

def test_keys_are_the_two_round6_trixi_keys():
    ks = MI.keys()
    assert [k["claim"] for k in ks] == ["trixi-framework/Trixi.jl#0", "trixi-framework/Trixi.jl#1"]
    assert [k["function"] for k in ks] == ["Trixi.PairedExplicitRK2", "Trixi.PairedExplicitRK3"]
    assert {k["folder"] for k in ks} == set(P.G1_KEYS)
    assert [k["folder"] for k in INPUTS["keys"]] == [k["folder"] for k in ks]


def test_member_extract_only_docs_lines_and_call():
    for n, call in (("0", "Trixi.PairedExplicitRK2(6, tspan, semi)"), ("1", "Trixi.PairedExplicitRK3(8, tspan, semi)")):
        out = MI.member_extract(rb(f"benchmark/claims_r7/g1_member/claim_{n}/MEMBER.txt").decode()).decode()
        lines = out.splitlines()
        assert [ln.split(":")[0] for ln in lines] == ["docs lines", "constructor call"]
        assert lines[1] == f"constructor call: {call}"
        assert not re.search(r"[0-9a-f]{64}|0x[0-9a-f]{16}|sha256|claim|#\d", out)


def nonrepo_files(k):
    """Every staged file that is not repository content, rebuilt from committed files."""
    kk = next(x for x in MI.keys() if x["folder"] == k["folder"])
    return {"CONTRACT.md": rb("benchmark/claims_r7/CONTRACT_G1_R7.md"),
            "FUNCTION.txt": kk["function"].encode(), "SCHEME.txt": kk["scheme"].encode(),
            "MEMBER.txt": MI.member_extract(rb(kk["member_txt"]).decode()),
            "adapter_template.jl": rb("benchmark/claims_r7/g1_writers/templates/adapter_template.jl"),
            "adapter_template.py": rb("benchmark/adapters_r6/templates/adapter_template.py"),
            "pack_output.py": rb("benchmark/adapters_r5/pack_output.py")}


def test_inputs_record_file_set_and_hashes():
    assert INPUTS["contract"]["sha256"] == sha(CONTRACT.encode())
    assert INPUTS["brief"]["sha256"] == sha(rb("benchmark/claims_r7/g1_writers/ADAPTER_WRITER_BRIEF_G1_R7.md"))
    for k in INPUTS["keys"]:
        files = {f["path"]: f for f in k["files"]}
        other = set(files) - {p for p in files if p.startswith("src/")}
        assert other == set(nonrepo_files(k)) | {MI.DOCS_REL, "MANIFEST.json"}
        for p, b in nonrepo_files(k).items():
            assert files[p]["sha256"] == sha(b) and files[p]["bytes"] == len(b), p
        assert not [p for p in files if re.search(r"SPIKE|PREREG|REPORT|MEMBER\.txt\.|\.bin$", p)]


def test_staged_files_blind_to_expected_outcome():
    markers = MI.forbidden_markers()
    for s in ("2^-55", "COMPUTED-WITHIN-BOUND", "order 2 exact",
              "61dadf1b46de29d3beba3f2cb7b78e9da74ab74129b0eeeb0383fb5c83103f0e",
              "a6d10ae6c682399b0cc87e655c0ac0768a1a3db543c789d7f4d0865d1e51792b", "0x3fb58956b8be10db"):
        assert s in markers
    for k in INPUTS["keys"]:
        assert MI.blindness_hits(nonrepo_files(k), markers) == []
    assert MI.blindness_hits({"x": b"sha 61dadf1b46de29d3beba3f2cb7b78e9da74ab74129b0eeeb0383fb5c83103f0e"}, markers)
    assert MI.blindness_hits({"x": b"order 3 only to about 2^-55"}, markers)


def test_src_is_what_the_round5_trixi_writers_got():
    for k, r5 in zip(INPUTS["keys"], ("trixi-framework__Trixi.jl__Trixi-PairedExplicitRK2__7d96e1878f",
                                      "trixi-framework__Trixi.jl__Trixi-PairedExplicitRK3__e7e5b732e7")):
        cj = json.loads(rb("benchmark/adapters_r5/adapters", r5, "adapter_r5.json.clean.json"))
        want = {f["path"].split("/", 3)[3]: f["sha256"] for f in cj["files"]}
        want = {p: s for p, s in want.items() if p.startswith("src/")}
        got = {f["path"]: f["sha256"] for f in k["files"] if f["path"].startswith("src/")}
        assert got == want and len(got) > 300


def test_docs_file_is_the_one_member_txt_names():
    for k in INPUTS["keys"]:
        doc = next(f for f in k["files"] if f["path"] == MI.DOCS_REL)
        assert f"sha256 {doc['sha256']}" in rb(k["member_txt"]).decode()


@pytest.mark.skipif(not os.path.isdir(MI.DEFAULT_OUT), reason="inputs not built here (needs a Trixi.jl clone)")
def test_built_folders_match_record_and_are_blind():
    markers = MI.forbidden_markers()
    for k in INPUTS["keys"]:
        files = MI.folder_files(MI.DEFAULT_OUT / k["folder"])
        assert [{"path": p, "sha256": sha(b), "bytes": len(b)} for p, b in files.items()] == k["files"]
        assert MI.blindness_hits(files, markers) == []


def test_from_built_checks_every_file_against_record(tmp_path):
    k = MI.keys()[0]
    arch = MI.mk().archives()[k["repo"]]
    rec = next(r for r in INPUTS["keys"] if r["folder"] == k["folder"])
    d = tmp_path / k["folder"]
    (d / "src").mkdir(parents=True)
    (d / "MANIFEST.json").write_text(json.dumps({"record_commit": arch["commit"], "tree_sha256": arch["tree_sha256"]}))
    with pytest.raises(SystemExit, match="differ from inputs.json"):
        MI.from_built(tmp_path, k, arch)                     # no src files: refused
    (d / "MANIFEST.json").write_text(json.dumps({"record_commit": "0" * 40, "tree_sha256": arch["tree_sha256"]}))
    with pytest.raises(SystemExit, match="commit/tree differ"):
        MI.from_built(tmp_path, k, arch)
    assert any(f["path"].startswith("src/") for f in rec["files"])


@pytest.mark.skipif(not os.path.isdir(MI.DEFAULT_OUT), reason="inputs not built here (needs a Trixi.jl clone)")
def test_from_built_on_built_folders_gives_recorded_src():
    for k in MI.keys():
        arch = MI.mk().archives()[k["repo"]]
        h, files, docs = MI.from_built(MI.DEFAULT_OUT, k, arch)
        rec = next(r for r in INPUTS["keys"] if r["folder"] == k["folder"])
        want = {f["path"][4:]: f["sha256"] for f in rec["files"] if f["path"].startswith("src/")}
        assert h == arch["tree_sha256"] and {p: sha(b) for p, b in files.items()} == want
        assert f"sha256 {sha(docs)}" in rb(k["member_txt"]).decode()


# ------------------------------------------------------------------ spawn script

def test_spawn_script_current_one_writer_per_key():
    text = rb("benchmark/claims_r7/g1_writers/spawn_g1_writers.sh").decode()
    assert text == MI.spawn_script(INPUTS)
    lines = [ln for ln in text.splitlines() if ln.startswith("office spawn")]
    assert len(lines) == 2 == len(INPUTS["keys"])
    for ln, k in zip(lines, INPUTS["keys"]):
        assert "--clean" in ln and "--task-file benchmark/claims_r7/g1_writers/ADAPTER_WRITER_BRIEF_G1_R7.md" in ln
        assert f"--file /tmp/r7_g1_inputs/{k['folder']} " in ln and "--output adapter_r6.json" in ln
        assert ln.endswith(f"--save-as benchmark/claims_r7/g1_writers/out/{k['folder']}/adapter_r6.json")
    assert "PREREG_R6_SAMPLE.md, 2026-12-08 probe-ran entry, item 4" in text


# ------------------------------------------------------------------ probe override

HARVEST_SHA = "5eb06a33e63e2633d65a52b432c72a5a5c2f2fe199a7a8ba81450e5cdecf6406"
SB_SHA = "0f583bd48f063143dd641ed233c34c3cdc9930eb9b6a613b18bf69149d6ca2b9"


def test_pinned_harvest_and_sb_untouched():
    assert sha(rb("benchmark/stepmap/harvest.py")) == HARVEST_SHA
    assert sha(rb("benchmark/stepmap/sb.sh")) == SB_SHA


def test_sb_g1_differs_from_sb_only_in_depot_and_thread_pins():
    sb = [ln for ln in rb("benchmark/stepmap/sb.sh").decode().splitlines() if not ln.startswith("#")]
    g1 = [ln for ln in rb("benchmark/claims_r7/g1_member/sb_g1.sh").decode().splitlines() if not ln.startswith("#")]
    sb_t = re.sub(r"\s+", " ", " ".join(sb)).replace('"$(dirname "$0")/../.."', "WT_DIR")
    g1_t = re.sub(r"\s+", " ", " ".join(g1)).replace('"$(dirname "$0")/../../.."', "WT_DIR")
    g1_t = g1_t.replace(" R7=/tmp/w0708/h3/r7/trixi-framework__Trixi.jl", "")
    g1_t = g1_t.replace('"$OUT/depot:$R7/depot:/tmp/w0708/depot"', '"$OUT/depot:/tmp/w0708/depot"')
    g1_t = g1_t.replace(" --setenv OPENBLAS_NUM_THREADS 1 --setenv JULIA_NUM_THREADS 1 \\", "")
    assert g1_t == sb_t


def _null_log():
    class L:
        def write(self, *_):
            pass

        def flush(self):
            pass
    return L()


def _harvest_launch(run, mid, k, m, cfg):
    """The first sandboxed call as unwrapped harvest._probe_config makes it."""
    got = {}

    class Stop(Exception):
        pass

    def fake(wdir, timeout, cmd, log):
        got.update({"sb": H.SB, "wdir": wdir, "timeout": timeout, "cmd": list(map(str, cmd))})
        raise Stop

    old = H._timed_sb
    H._timed_sb = fake
    try:
        H._probe_config(run, mid, k, m, cfg, _null_log())
    except Stop:
        pass
    finally:
        H._timed_sb = old
    return got


def _all_launches():
    """Every round 6 run manifest key, plus every (repository, language) pair of the population archives."""
    run = json.loads(rb("benchmark/claims_r6/MANIFEST_R6_RUN.json"))
    out = []
    for key, e in sorted(run["entries"].items()):
        out.append((key, {"repo": e["repo"], "language": e.get("language") or "julia"},
                    {"adapter": e.get("adapter") or "a.jl", "config": key}))
    for repo in sorted(json.loads(rb("benchmark/stepmap/population_archives.json"))["archives"]):
        for lang in ("python", "julia"):
            out.append((f"synthetic {repo} {lang}", {"repo": repo, "language": lang},
                        {"adapter": "x." + ("py" if lang == "python" else "jl"), "config": "c"}))
    return out


def test_other_keys_launch_config_byte_identical():
    before = (H.SB, H._timed_sb, H.repo_site, H._probe_config)
    n = 0
    for mid, m, cfg in _all_launches():
        if P.is_g1(mid):
            continue
        want = _harvest_launch("/run", mid, 0, m, cfg)
        got = P.launch_config("/run", mid, 0, m, cfg)
        assert json.dumps(got, sort_keys=True) == json.dumps(want, sort_keys=True), mid
        assert got["sb"].endswith("benchmark/stepmap/sb.sh")
        n += 1
    assert n > 40
    assert (H.SB, H._timed_sb, H.repo_site, H._probe_config) == before


def test_override_only_the_two_keys():
    run = json.loads(rb("benchmark/claims_r6/MANIFEST_R6_RUN.json"))
    changed = []
    for key, e in run["entries"].items():
        m, cfg = {"repo": e["repo"], "language": "julia"}, {"adapter": "a.jl", "config": key}
        if P.launch_config("/run", key, 0, m, cfg) != _harvest_launch("/run", key, 0, m, cfg):
            changed.append(key)
    assert sorted(changed) == sorted(P.G1_KEYS)
    for key in P.G1_KEYS:
        m, cfg = {"repo": P.REPO, "language": "julia"}, {"adapter": "a.jl", "config": key}
        a, b = _harvest_launch("/run", key, 0, m, cfg), P.launch_config("/run", key, 0, m, cfg)
        assert b["sb"] == P.SB_G1 and a["sb"] == H.SB
        assert [x for x in b["cmd"] if x not in a["cmd"]] == ["--project=/tmp/w0708/h3/r7/trixi-framework__Trixi.jl/jl",
                                                              P.RUN_PROBE_G1]
        assert [x for x in a["cmd"] if x not in b["cmd"]] == ["--project=/tmp/w0708/h3/jl/trixi-framework__Trixi.jl",
                                                              P.RUN_PROBE_JL]
        assert len(a["cmd"]) == len(b["cmd"])
        assert (a["wdir"], a["timeout"]) == (b["wdir"], b["timeout"])


def test_probe_config_other_key_is_harvest_call(monkeypatch):
    calls = []
    monkeypatch.setattr(H, "_probe_config", lambda *a: calls.append(a) or {"verdict": "X"})
    monkeypatch.setattr(P, "member_step", lambda *a: pytest.fail("member step for another key"))
    log = _null_log()
    assert P.probe_config("/r", "some__key", 0, {"repo": "a/b", "language": "julia"}, {"adapter": "a", "config": "c"},
                          log) == {"verdict": "X"}
    assert calls == [("/r", "some__key", 0, {"repo": "a/b", "language": "julia"}, {"adapter": "a", "config": "c"}, log)]


MID0 = "trixi-framework__Trixi.jl__Trixi-PairedExplicitRK2__PairedExplicitRK2__c150ee3534"
MID1 = "trixi-framework__Trixi.jl__Trixi-PairedExplicitRK3__PairedExplicitRK3__47cabb546e"


def frozen_bytes(mid):
    return P.M7.record_bytes(P.M7.parse_member(open(P.G1_KEYS[mid]["member_txt"]).read()))


def fake_member_run(monkeypatch, payload):
    """H._timed_sb that writes payload (bytes or None) as the member's .bin, and records what it was given."""
    seen = []

    def fake(wdir, timeout, cmd, log):
        seen.append({"sb": H.SB, "cmd": list(map(str, cmd)), "timeout": timeout})
        os.makedirs(wdir, exist_ok=True)
        if payload is not None:
            for tag in ("perk2_6", "perk3_8"):
                with open(os.path.join(wdir, tag + ".bin"), "wb") as fh:
                    fh.write(payload)
        return ("ok" if payload is not None else "crash"), "tail"
    monkeypatch.setattr(H, "_timed_sb", fake)
    return seen


def test_member_step_ok_on_frozen_bytes(monkeypatch, tmp_path):
    seen = fake_member_run(monkeypatch, frozen_bytes(MID1))
    r = P.member_step(str(tmp_path), MID1, _null_log())
    assert r["status"] == "OK" and r["member_sha256"] == r["fresh_sha256"] == \
        "a6d10ae6c682399b0cc87e655c0ac0768a1a3db543c789d7f4d0865d1e51792b"
    assert seen[0]["sb"] == P.SB_G1 and P.G1_PROJECT in seen[0]["cmd"] and P.MEMBER_JL in seen[0]["cmd"]
    assert H.SB.endswith("benchmark/stepmap/sb.sh")


def test_docs_rebuild_mismatch_is_member_not_constructed(monkeypatch, tmp_path):
    """The docs rebuild is an environment check (2026-12-09 entry, item 3): a rebuild that does not hash to MEMBER.txt
    is NOT REACHED "member not constructed", and the probe does not run."""
    fake_member_run(monkeypatch, frozen_bytes(MID0)[:-1] + b"\x01")
    monkeypatch.setattr(H, "_probe_config", lambda *a: pytest.fail("probe ran after a failed environment check"))
    res = P.probe_config(str(tmp_path), MID0, 0, {"repo": P.REPO, "language": "julia"},
                         {"adapter": "a.jl", "config": MID0}, _null_log())
    assert res["status"] == "NOT REACHED" and res["reason"] == "member not constructed"
    assert res["member"]["check"] == "environment (docs rebuild)" and "member mismatch" in res["detail"]
    assert res["member_sha256"] == "61dadf1b46de29d3beba3f2cb7b78e9da74ab74129b0eeeb0383fb5c83103f0e"
    assert res["fresh_sha256"] and res["fresh_sha256"] != res["member_sha256"]
    assert "verdict" not in res


def test_member_not_constructed_is_not_reached(monkeypatch, tmp_path):
    fake_member_run(monkeypatch, None)
    res = P.probe_config(str(tmp_path), MID1, 0, {"repo": P.REPO, "language": "julia"},
                         {"adapter": "a.jl", "config": MID1}, _null_log())
    assert res["status"] == "NOT REACHED" and res["reason"] == "member not constructed" and "verdict" not in res


def test_probe_entry_member_mismatch_record(monkeypatch, tmp_path):
    adapter = tmp_path / "a.jl"
    adapter.write_text("x")
    e = {"key": MID0, "repo": P.REPO, "status": P.MF.READY, "language": "julia", "adapter": str(adapter),
         "adapter_sha256": sha(b"x")}
    monkeypatch.setattr(P, "probe_config", lambda *a: {"status": "NOT REACHED", "reason": "member mismatch",
                                                        "member_sha256": "a" * 64, "fresh_sha256": "a" * 64,
                                                        "adapter_member_sha256": "b" * 64})
    rec = P.probe_entry(str(tmp_path), e, {P.REPO: {"status": "OK"}}, _null_log(), root="/")
    assert rec["status"] == P.NOT_REACHED_MEMBER and "result" not in rec
    out = P.outcome_of(rec)
    assert out == {"reached": False, "cause": "NOT REACHED (member mismatch)", "member_sha256": "a" * 64,
                   "fresh_sha256": "a" * 64, "adapter_member_sha256": "b" * 64}
    for reason in ("member not exposed", "member not used", "member not constructed"):
        monkeypatch.setattr(P, "probe_config", lambda *a: {"status": "NOT REACHED", "reason": reason,
                                                            "member_sha256": "a" * 64, "fresh_sha256": None})
        rec = P.probe_entry(str(tmp_path), e, {P.REPO: {"status": "OK"}}, _null_log(), root="/")
        assert rec["status"] == f"NOT REACHED ({reason})" and "result" not in rec
        assert P.outcome_of(rec)["cause"] == f"NOT REACHED ({reason})"


def test_member_ok_probe_runs_inside_override(monkeypatch, tmp_path):
    under = []
    want = "61dadf1b46de29d3beba3f2cb7b78e9da74ab74129b0eeeb0383fb5c83103f0e"

    def timed(wdir, timeout, cmd, log):
        under.append((H.SB, list(map(str, cmd))))
        os.makedirs(wdir, exist_ok=True)           # what run_probe_g1.jl writes for an adapter that steps MEMBER
        with open(os.path.join(wdir, P.MEMBER_BIN), "wb") as fh:
            fh.write(frozen_bytes(MID0))
        obs = [{"site": s, "type": "Trixi.PairedExplicitRK2", "sha256": want, "calls": n, "num_stages": 6,
                "same_object": True, "error": None} for s, n in (("PERK_k1!", 2), ("PERK_k2!", 2), ("PERK_ki!", 8))]
        with open(os.path.join(wdir, P.MEMBER_JSON), "w") as fh:
            json.dump({"schema": P.MEMBER_SCHEMA, "stage": "traced", "observed": obs,
                       "member": {"exposed": True, "type": "Trixi.PairedExplicitRK2", "num_stages": 6, "sha256": want,
                                  "error": None}}, fh)
        return "crash", "tail"
    monkeypatch.setattr(H, "_timed_sb", timed)
    monkeypatch.setattr(P, "member_step", lambda *a: {"status": "OK", "member_sha256": want, "fresh_sha256": want})
    res = P.probe_config(str(tmp_path), MID0, 0, {"repo": P.REPO, "language": "julia"},
                         {"adapter": "a.jl", "config": MID0}, _null_log())
    assert res["verdict"] == "UNKNOWN" and res["member_wording"] == "for the member with sha256 " + want
    assert res["member_channel"]["status"] == "OK" and res["member_channel"]["steps_observed"] == 2
    assert under[0][0] == P.SB_G1 and P.G1_PROJECT in under[0][1] and P.HARVEST_PROJECT not in under[0][1]
    assert P.RUN_PROBE_G1 in under[0][1] and P.RUN_PROBE_JL not in under[0][1]
    assert H._timed_sb is timed and H.SB.endswith("benchmark/stepmap/sb.sh")


def test_g1_repo_site():
    site = f"{P.R7_SRC}/src/time_integration/paired_explicit_runge_kutta/methods_PERK2.jl:244"
    with P.g1_launch():
        assert H.repo_site(site, P.REPO) == "src/time_integration/paired_explicit_runge_kutta/methods_PERK2.jl:244"
        assert H.repo_site(f"{H.H3}/src/trixi-framework__Trixi.jl/src/a.jl:1", P.REPO) == "src/a.jl:1"
    assert H.repo_site(site, P.REPO) is None
