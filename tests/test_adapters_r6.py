"""Round 6 adapter pipeline (benchmark/adapters_r6): (function, scheme) keying, the compiled pre-check before queueing,
the replay over the round 5 records against REACH_BASELINE.json, the probe-typed smoke and the coefficient-type
fixture. Records are committed round 5 files; everything else is synthetic."""
import hashlib
import importlib.util
import json
import os
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
A6 = ROOT / "benchmark" / "adapters_r6"
FX = A6 / "fixtures" / "coef_type"


def _load(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


Q6 = _load("queue_r6_for_tests", A6 / "queue_r6.py")
S6 = _load("smoke_r6_for_tests", A6 / "smoke_r6.py")


class Claim:
    def __init__(self, repo, function, scheme, order=None):
        self.repo, self.function, self.scheme, self.order = repo, function, scheme, order


def _res(site=None, hops=(), reason=None):
    return {"step_site": {"path": site, "line": 1} if site else None,
            "call_path": [{"path": p, "line": 1, "what": "x"} for p in hops], "reason": reason}


# ------------------------------------------------------------------------------------------------ keying

def _queue(*entries):
    return {"entries": [{"key": k, "repo": r, "function": f, "claim_keys": list(cks)} for k, r, f, cks in entries]}


def test_rekey_splits_by_scheme_never_by_order():
    claims = {"o/r#0": Claim("o/r", "F", "A", 2), "o/r#1": Claim("o/r", "F", "B", 2),
              "o/r#2": Claim("o/r", "F", "A", 3), "o/r#3": Claim("o/r", "G", None, 1),
              "o/r#4": Claim("o/r", "G", None, 4)}
    ents = Q6.rekey(_queue(("k5F", "o/r", "F", ["o/r#0", "o/r#1", "o/r#2"]), ("k5G", "o/r", "G", ["o/r#4", "o/r#3"])),
                    claims)
    got = {e["key"]: e["claim_keys"] for e in ents}
    assert got == {"o/r|F|A": ["o/r#0", "o/r#2"], "o/r|F|B": ["o/r#1"], "o/r|G|None": ["o/r#3", "o/r#4"]}
    assert {e["r5_key"] for e in ents if e["function"] == "F"} == {"k5F"}
    assert [e["key"] for e in ents] == sorted(got)


def test_rekey_refuses_function_mismatch_and_text_collision():
    with pytest.raises(SystemExit):
        Q6.rekey(_queue(("k", "o/r", "F", ["o/r#0"])), {"o/r#0": Claim("o/r", "G", "A")})
    with pytest.raises(SystemExit):
        Q6.rekey(_queue(("k", "o/r", "F", ["o/r#0", "o/r#1"])),
                 {"o/r#0": Claim("o/r", "F", None), "o/r#1": Claim("o/r", "F", "None")})


def test_folder_names_distinct_and_stable():
    a, b = Q6.folder_of(("o/r", "F", None)), Q6.folder_of(("o/r", "F", "null"))
    assert a != b and a.startswith("o__r__F__null__") and b.startswith("o__r__F__null__")
    assert Q6.folder_of(("o/r", "F", "Heun's predictor–corrector")) == \
        Q6.folder_of(("o/r", "F", "Heun's predictor–corrector"))


# ------------------------------------------------------------------------------------------------ pre-check

def test_precheck_d3_reads_every_cited_file_d3s_only_the_site():
    pc = Q6.precheck(_res("src/a.jl", ["src/a.jl", "src/b.C", "src/c.py"]))
    assert pc["removed"] and pc["compiled_files"] == ["src/b.C"]          # '.C' lower-cased: C/C++
    assert pc["cited_files"] == ["src/a.jl", "src/b.C", "src/c.py"]
    assert pc["d3s"] == {"removed": False, "compiled_files": []}
    pc = Q6.precheck(_res("x/q.pyx", ["x/q.py"]))
    assert pc["removed"] and pc["d3s"]["removed"] and pc["d3s"]["compiled_files"] == ["x/q.pyx"]
    for site, hops in (("a.py", ["b.jl"]), ("a.txt", []), (None, ["a.md"])):
        assert not Q6.precheck(_res(site, hops))["removed"]
    assert Q6.precheck(None) == {"resolution": False, "removed": False, "compiled_files": [], "cited_files": [],
                                 "d3s": {"removed": False, "compiled_files": []}}


def test_build_removes_compiled_keys_before_queueing():
    claims = {"o/r#0": Claim("o/r", "F", "A"), "o/r#1": Claim("o/r", "F", "B"), "o/r#2": Claim("o/r", "H", None)}
    q = _queue(("kF", "o/r", "F", ["o/r#0", "o/r#1"]), ("kH", "o/r", "H", ["o/r#2"]))
    res = {"o/r|F|A": _res("f.jl"), "o/r|F|B": _res("f.jl", ["g.cpp"]), "o/r|H|None": _res("h.jl")}
    d = Q6.build(q, claims, lambda e: res[e["key"]])
    assert [e["key"] for e in d["entries"]] == ["o/r|F|A", "o/r|H|None"]
    assert [(e["key"], e["reason"]) for e in d["removed"]] == [("o/r|F|B", "compiled")]
    assert d["counts"] == {"entries": 2, "removed_keys": 1, "claims_queued": 2, "claims_removed": 1}


def test_build_fails_closed_on_a_key_without_resolution_record():
    """A key with no resolution record cannot be pre-checked: it is excluded with an explicit reason, never queued."""
    claims = {"o/r#0": Claim("o/r", "F", "A"), "o/r#1": Claim("o/r", "G", None), "o/r#2": Claim("o/r", "H", "B")}
    q = _queue(("kF", "o/r", "F", ["o/r#0"]), ("kG", "o/r", "G", ["o/r#1"]), ("kH", "o/r", "H", ["o/r#2"]))
    for missing in (None, {}, False):
        res = {"o/r|F|A": _res("f.jl"), "o/r|G|None": missing, "o/r|H|B": _res("h.jl", ["h.cpp"])}
        d = Q6.build(q, claims, lambda e: res[e["key"]])
        assert [e["key"] for e in d["entries"]] == ["o/r|F|A"], missing
        assert [(e["key"], e["reason"]) for e in d["removed"]] == [("o/r|G|None", Q6.NO_RESOLUTION),
                                                                   ("o/r|H|B", "compiled")]
        gone = d["removed"][0]
        assert gone["precheck"]["resolution"] is False and gone["claim_keys"] == ["o/r#1"]
        assert d["counts"] == {"entries": 1, "removed_keys": 2, "claims_queued": 1, "claims_removed": 2}


# ------------------------------------------------------------------------------------------------ replay

@pytest.fixture(scope="module")
def replay_doc():
    return json.loads((A6 / "REPLAY_R5.json").read_text())


def test_replay_regenerates_byte_identical(tmp_path):
    Q6.write_replay(tmp_path)
    for name in ("REPLAY_R5.json", "REPLAY_R5.md"):
        assert (tmp_path / name).read_bytes() == (A6 / name).read_bytes(), name


def test_md_pins_json():
    sha = hashlib.sha256((A6 / "REPLAY_R5.json").read_bytes()).hexdigest()
    assert f"sha256 of `REPLAY_R5.json` = `{sha}`" in (A6 / "REPLAY_R5.md").read_text()


def test_replay_reproduces_baseline_partition(replay_doc):
    cmp_ = replay_doc["baseline_comparison"]
    assert cmp_["agree"] and cmp_["disagreements"] == [] and cmp_["claims_compared"] == 36
    base = json.loads((ROOT / "benchmark/claims_r6/REACH_BASELINE.json").read_text())
    mine = {r["claim"]: r["class"] for r in replay_doc["claims"]}
    for r in base["claims"]:
        assert mine[r["claim"]] == r["replay"], r["claim"]
    p = replay_doc["populations"]["in_domain_after_r5_adapter_stage"]
    assert {k: len(v) for k, v in p["partition"].items()} == {Q6.REACHED: 10, Q6.REMOVED: 3, Q6.NOT_REACHED: 10}
    f = p["figures"]
    assert (f["M1a"], f["M1b"], f["compiled_share"]) == ({"k": 10, "n": 23}, {"k": 10, "n": 20}, {"k": 3, "n": 23})
    assert p["d3s_partition"] == {Q6.REACHED: 10, Q6.REMOVED: 0, Q6.NOT_REACHED: 13}
    q = replay_doc["populations"]["reader_in_domain_at_queue_time"]
    assert {k: len(v) for k, v in q["partition"].items()} == {Q6.REACHED: 10, Q6.REMOVED: 16, Q6.NOT_REACHED: 10}


def test_no_order_in_any_key(replay_doc):
    moose = [r for r in replay_doc["claims"] if r["claim"] in ("idaholab/moose#11", "idaholab/moose#12",
                                                                "idaholab/moose#13")]
    assert len({r["r6_key"] for r in moose}) == 1 and all(r["class"] == Q6.REMOVED for r in moose)


def test_new_and_split_keys(replay_doc):
    assert [k["r6_key"] for k in replay_doc["new_keys"]] == [
        "CliMA/ClimaTimeSteppers.jl|ExplicitAlgorithm|RK4", "CliMA/ClimaTimeSteppers.jl|ExplicitAlgorithm|SSP22Heuns",
        "CliMA/ClimaTimeSteppers.jl|ExplicitAlgorithm|SSP33ShuOsher",
        "CliMA/ClimaTimeSteppers.jl|LSRKEulerMethod|LSRKEulerMethod",
        "CliMA/ClimaTimeSteppers.jl|LSRKEulerMethod|forward Euler"]
    assert {s["r5_key"]: s["sessions"] for s in replay_doc["split_keys"]} == {
        "CliMA__ClimaTimeSteppers.jl__ExplicitAlgorithm__ae2c32e955": 3,
        "CliMA__ClimaTimeSteppers.jl__LSRKEulerMethod__30738fd030": 2}
    rec = json.loads((A6 / "INPUTS_R6.json").read_text())
    assert rec["contract"]["CONTRACT_R6.md"] == hashlib.sha256((A6 / "CONTRACT_R6.md").read_bytes()).hexdigest()
    # every new key gets a fresh writer and an input folder
    assert {k["r6_key"] for k in replay_doc["new_keys"]} <= {k["r6_key"] for k in rec["keys"]}


# ------------------------------------------------------------------------------------------------ writer groups

KEEP3 = ["CliMA/ClimaTimeSteppers.jl|RK4|RK4", "CliMA/ClimaTimeSteppers.jl|SSP22Heuns|SSP22Heuns",
         "CliMA/ClimaTimeSteppers.jl|SSP33ShuOsher|SSP33ShuOsher"]
SMOKE_FAIL2 = ["CliMA/ClimaTimeSteppers.jl|LSRK144NiegemannDiehlBusch|LSRK144NiegemannDiehlBusch",
               "CliMA/ClimaTimeSteppers.jl|LSRK54CarpenterKennedy|LSRK54CarpenterKennedy"]


def test_writer_groups_on_the_records(replay_doc):
    smoke = json.loads((A6 / "SMOKE_R5_FROZEN.json").read_text())
    g = Q6.writer_groups(replay_doc["claims"], smoke)
    assert [k["r6_key"] for k in g[Q6.KEEP]] == KEEP3
    fresh = [k["r6_key"] for k in g[Q6.FRESH]]
    assert fresh == sorted([k["r6_key"] for k in replay_doc["new_keys"]] + SMOKE_FAIL2)
    reached = {r["r6_key"] for r in replay_doc["claims"] if r["class"] == Q6.REACHED}
    assert set(fresh) | set(KEEP3) == reached and not set(fresh) & set(KEEP3)
    passed = {a["adapter"] for a in smoke["adapters"] if a["smoke"] == "pass"}
    assert {k["r5_adapter"] for k in g[Q6.KEEP]} == passed


def test_writer_groups_rules():
    def row(r6, r5, same=True):
        return {"class": Q6.REACHED, "r6_key": r6, "r6_folder": r6, "r5_key": r5, "r6_key_claims": [r6],
                "r5_key_claims": [r6] if same else [r6, "other"], "r5_reached": True}
    smoke = {"adapters": [{"key": "p", "smoke": "pass", "adapter": "a/p.jl", "adapter_sha256": "0"},
                          {"key": "f", "smoke": "fail", "adapter": "a/f.jl", "adapter_sha256": "1"}]}
    rows = [row("A", "p"), row("B", "f"), row("C", "p", same=False), row("D", "none"),
            dict(row("E", "p"), **{"class": Q6.NOT_REACHED})]
    g = Q6.writer_groups(rows, smoke)
    assert [k["r6_key"] for k in g[Q6.KEEP]] == ["A"]
    assert [k["r6_key"] for k in g[Q6.FRESH]] == ["B", "C", "D"]


def test_inputs_record_is_the_fresh_group(replay_doc):
    rec = json.loads((A6 / "INPUTS_R6.json").read_text())
    smoke = json.loads((A6 / "SMOKE_R5_FROZEN.json").read_text())
    assert [k["r6_key"] for k in rec["keys"]] == [k["r6_key"] for k in Q6.keys_for_inputs(replay_doc, smoke)]
    assert [k["r6_key"] for k in rec["groups"][Q6.FRESH]] == [k["r6_key"] for k in rec["keys"]]
    assert [k["r6_key"] for k in rec["groups"][Q6.KEEP]] == KEEP3
    assert rec["from"]["SMOKE_R5_FROZEN.json"] == hashlib.sha256((A6 / "SMOKE_R5_FROZEN.json").read_bytes()).hexdigest()
    assert rec["from"]["REPLAY_R5.json"] == hashlib.sha256((A6 / "REPLAY_R5.json").read_bytes()).hexdigest()
    # a record rebuilt from the committed files (folder hashes taken from the record) is the committed one
    rebuilt = Q6.inputs_record(replay_doc, smoke, rec["keys"])
    assert Q6._dump(rebuilt) == (A6 / "INPUTS_R6.json").read_text()


# ------------------------------------------------------------------------------------------------ spawn script

def test_spawn_script_matches_record():
    rec = json.loads((A6 / "INPUTS_R6.json").read_text())
    text = Q6.spawn_script(rec, Path("/tmp/r6_adapter_inputs"), check=False)
    assert (A6 / "spawn_writers_r6.sh").read_text() == text
    lines = [x for x in text.splitlines() if x.startswith("office spawn")]
    assert len(lines) == len(rec["keys"])
    for k, line in zip(rec["keys"], lines):
        f = k["folder"]
        assert line == ("office spawn --clean --title 'R6 adapter " + f + "' --task-file "
                        "benchmark/adapters_r6/ADAPTER_WRITER_BRIEF_R6.md --file /tmp/r6_adapter_inputs/" + f +
                        " --output adapter_r6.json --save-as benchmark/adapters_r6/adapters/" + f +
                        "/adapter_r6.json")
    assert (ROOT / "benchmark/adapters_r6/ADAPTER_WRITER_BRIEF_R6.md").exists()
    assert (ROOT / "benchmark/adapters_r6/REWRITE_BRIEF_R6.md").exists()


def test_spawn_script_checks_folders(tmp_path):
    files = {"src/m.jl": b"module M end\n"}
    Q6.write_inputs(tmp_path / "F", "o/r", "c0", "t0", files, "Fn", "S")
    sha = hashlib.sha256((tmp_path / "F" / "MANIFEST.json").read_bytes()).hexdigest()
    rec = {"keys": [{"folder": "F", "inputs_manifest_sha256": sha}]}
    assert "--file " + str(tmp_path / "F") in Q6.spawn_script(rec, tmp_path)
    with pytest.raises(SystemExit):
        Q6.spawn_script({"keys": [{"folder": "F", "inputs_manifest_sha256": "0" * 64}]}, tmp_path)
    with pytest.raises(SystemExit):
        Q6.spawn_script({"keys": [{"folder": "G", "inputs_manifest_sha256": sha}]}, tmp_path)
    with pytest.raises(SystemExit):
        Q6.spawn_script(rec, Path("relative"))


def test_briefs_name_scheme_contract_and_coef_type():
    for name in ("ADAPTER_WRITER_BRIEF_R6.md", "REWRITE_BRIEF_R6.md"):
        t = (A6 / name).read_text()
        for s in ("SCHEME.txt", "FUNCTION.txt", "CONTRACT.md", "COEF_TYPE", "adapter_r6.json",
                  "## Changes from round 5"):
            assert s in t, (name, s)


def test_input_folder_has_scheme_and_is_intact_and_deterministic(tmp_path):
    files = {"src/m.jl": b"module M end\n", "lib/x.c": b"int x;\n"}
    outs = []
    for n, sch in (("a", "SSP22Heuns"), ("b", "SSP22Heuns"), ("c", None)):
        out = tmp_path / n
        Q6.write_inputs(out, "o/r", "c0", "t0", files, "ExplicitAlgorithm", sch)
        assert Q6.mk_r6().check_folder(out) == []
        outs.append(out)
    assert (outs[0] / "SCHEME.txt").read_bytes() == b"SSP22Heuns"
    assert (outs[2] / "SCHEME.txt").read_bytes() == b"null"
    assert (outs[0] / "CONTRACT.md").read_bytes() == (A6 / "CONTRACT_R6.md").read_bytes()
    assert (outs[0] / "adapter_template.jl").read_bytes() == (A6 / "templates/adapter_template.jl").read_bytes()
    assert (outs[0] / "MANIFEST.json").read_bytes() == (outs[1] / "MANIFEST.json").read_bytes()
    # the round 5 module instance keeps its own contract
    mk5 = _load("make_adapter_inputs_r5_check", ROOT / "benchmark/adapters_r5/make_adapter_inputs.py")
    assert mk5.CONTRACT_MD.name == "CONTRACT.md" and mk5.CONTRACT_MD.parent.name == "adapters_r5"


# ------------------------------------------------------------------------------------------------ smoke

def test_records_count_linearform_failures():
    assert S6.linearform_failures() == [
        "CliMA__ClimaTimeSteppers.jl__LSRK144NiegemannDiehlBusch__a222d9f315",
        "CliMA__ClimaTimeSteppers.jl__LSRK54CarpenterKennedy__9016889bc0",
        "CliMA__ClimaTimeSteppers.jl__LSRKEulerMethod__30738fd030"]


def test_frozen_smoke_record():
    doc = json.loads((A6 / "SMOKE_R5_FROZEN.json").read_text())
    assert doc["records_linearform_failures"]["keys"] == S6.linearform_failures()
    assert doc["flagged"]["keys"] == sorted(r["key"] for r in doc["adapters"] if r["smoke"] == "fail")
    assert doc["agree_with_records"] == (doc["flagged"]["keys"] == doc["records_linearform_failures"]["keys"])


def test_typed_command_swaps_only_the_runner():
    H = S6.S5._harvest()
    a = S6.S5.command("julia", "/w/a.jl", "/w/o.json", H=H)
    b = S6.typed_command("julia", "/w/a.jl", "/w/o.json", H=H)
    assert [x for x in a if x != S6.S5.RUN_JL] == [x for x in b if x != S6.RUN_JL] and S6.RUN_JL in b


def test_python_typed_runner_on_fixture(tmp_path, monkeypatch):
    """In process (no sandbox): the old pattern fails the probe-typed call with a construction failure, the new
    pattern passes; both pass round 5's Float64 call."""
    TR = _load("smoke_typed_run_for_tests", A6 / "smoke_typed_run.py")
    R5 = _load("smoke_run_r5_for_tests", ROOT / "benchmark/adapters_r5/smoke_run.py")
    for name, ok in (("old_pattern.py", False), ("new_pattern.py", True)):
        d = tmp_path / name
        d.mkdir()
        monkeypatch.chdir(d)
        assert R5.run(str(FX / name), str(d))["ok"] is True
        r = TR.run(str(FX / name), str(d))
        assert r["ok"] is ok and r["called"] is True, r
        if not ok:
            assert r["construction_logged"] is True and "AdapterConstructionFailed" in r["traceback"]


JL = "/tmp/w0708/julia/bin/julia"


@pytest.mark.skipif(not (os.path.exists(JL) and shutil.which("bwrap") and os.path.isdir("/tmp/w0708")),
                    reason="the round 4 Julia and sandbox are not on this machine")
def test_julia_fixture_old_fails_typed_new_passes(tmp_path):
    old = S6.smoke(str(FX / "old_pattern.jl"), str(tmp_path / "old.json"), fixture=True, work=str(tmp_path / "wo"))
    assert old["float"]["result"]["status"] == "pass"            # round 5's smoke would not have seen it
    assert old["result"]["status"] == "fail" and old["result"]["failed_call"] == "typed"
    assert "no method matching LinearForm(::Int64)" in old["result"]["traceback"]
    new = S6.smoke(str(FX / "new_pattern.jl"), str(tmp_path / "new.json"), fixture=True, work=str(tmp_path / "wn"))
    assert new["result"]["status"] == "pass" and new["typed"]["probe_stopped"] is False


# ------------------------------------------------------------------------------------------------ post (round 6 smoke)
# No test below needs Julia or a network: the smoke and observation calls are stand-ins.

LSRK_SRC = """using ClimaTimeSteppers
const CTS = ClimaTimeSteppers
const COEF_TYPE = Rational{BigInt}
function step(t, y, h, f)
    rhs = CTS.IncrementingODEFunction{true}(
        (du, uu, p, s, a, b) -> (du .= a .* f(s, uu) .+ b .* du; nothing),
    )
    return y
end
"""
EXPLICIT_SRC = """function step(t, y, h, f)
    T_exp! = (du, u, p, tt) -> (du .= f(tt, u); nothing)
    return y
end
"""


def _packed(src, man_sha="m" * 64, file="adapter.jl"):
    return {"schema": "adapters_r5/output v1", "inputs_manifest_sha256": man_sha,
            "resolution": {"adapter_file": file, "status": "RESOLVED"},
            "adapter": {"file": file, "source": src, "sha256": hashlib.sha256(src.encode()).hexdigest()}}


def test_verify_record_accepts_a_sound_record():
    assert Q6.verify_record(_packed(LSRK_SRC), "m" * 64) == []


@pytest.mark.parametrize("break_it,why", [
    (lambda d: d["adapter"].update(sha256="0" * 64), "adapter sha256"),
    (lambda d: d.update(inputs_manifest_sha256="n" * 64), "inputs_manifest_sha256"),
    (lambda d: d.update(schema="adapters_r6/output v9"), "schema"),
    (lambda d: d["adapter"].update(source=d["adapter"]["source"] + "#"), "adapter sha256"),
    (lambda d: d["adapter"].update(file="adapter.py"), "adapter file"),
], ids=["bad sha", "wrong manifest sha", "wrong schema", "edited source", "file not the resolution's"])
def test_verify_record_rejects(break_it, why):
    d = _packed(LSRK_SRC)
    break_it(d)
    bad = Q6.verify_record(d, "m" * 64)
    assert bad and any(why in b for b in bad), bad


def _one_key(tmp_path, src, function="LSRK54CarpenterKennedy", record_sha="m" * 64):
    folder = "o__r__" + function + "__x__0123456789"
    kd = tmp_path / "adapters" / folder
    kd.mkdir(parents=True)
    (kd / "adapter_r6.json").write_text(json.dumps(_packed(src)))
    return {"folder": folder, "r6_key": f"o/r|{function}|x", "repo": "o/r", "function": function, "scheme": "x",
            "claims": ["o/r#0"], "r5_key": "o__r__k", "inputs_manifest_sha256": record_sha}


def _never(*a, **k):
    raise AssertionError("must not run")


def _quiet(m):
    pass


@pytest.mark.parametrize("record_sha,src_edit,why", [
    ("z" * 64, None, "inputs_manifest_sha256"),
    ("m" * 64, "sha", "adapter sha256"),
    ("m" * 64, "schema", "schema"),
], ids=["wrong manifest sha", "bad sha", "wrong schema"])
def test_post_refuses_a_bad_record_before_any_smoke_call(tmp_path, record_sha, src_edit, why):
    k = _one_key(tmp_path, LSRK_SRC, record_sha=record_sha)
    p = tmp_path / "adapters" / k["folder"] / "adapter_r6.json"
    d = json.loads(p.read_text())
    if src_edit == "sha":
        d["adapter"]["sha256"] = "0" * 64
    elif src_edit == "schema":
        d["schema"] = "x"
    p.write_text(json.dumps(d))
    with pytest.raises(SystemExit, match=why):
        Q6.post({"keys": [k]}, adapters=tmp_path / "adapters", smoke=_never, ab=_never, builder=_never, log=_quiet)
    assert not (p.parent / "adapter.jl").exists()


def _fake_smoke(status, failed_call=None, tb=None):
    def run(adapter, out, repo, work):
        lg = {"result": {"status": status, "failed_call": failed_call, "traceback": tb},
              "float": {"result": {"status": "fail" if failed_call == "float" else "pass"}, "wall_s": 1.0},
              "typed": {"status": "pass" if status == "pass" else "fail", "construction_logged": failed_call == "typed",
                        "probe_stopped": False, "wall_s": 1.0}}
        Path(out).write_text(json.dumps(lg))
        return lg
    return run


def _ab(ok, mismatches=()):
    def run(adapter, alg, work, repo):
        return {"ok": ok, "observed": True, "stages": 2, "step_calls": 1, "coef_type": "Rational{BigInt}",
                "pairs": [[{"alpha": "1", "beta": "0//1"}, {"alpha": "1", "beta": "1//2"}]],
                "expected": [{"alpha": "1", "beta": "0//1"}, {"alpha": "1", "beta": "-1//2"}],
                "mismatches": [{"step_call": 1, "stage": s} for s in mismatches],
                "reason": None if ok else "observed (alpha, beta) differ"}
    return run


def _builder(seen):
    def build(key, tb):
        seen["tb"] = tb
        return {"inputs": "/tmp/r6_rewrite_inputs/" + key["folder"], "inputs_manifest_sha256": "a" * 64,
                "traceback_sha256": hashlib.sha256(tb.encode()).hexdigest(),
                "spawn": Q6.spawn_line(key["folder"], Path("/tmp/r6_rewrite_inputs"), rewrite=True)}
    return build


def test_post_unpacks_smokes_and_passes(tmp_path):
    k = _one_key(tmp_path, LSRK_SRC)
    doc = Q6.post({"keys": [k]}, adapters=tmp_path / "adapters", smoke=_fake_smoke("pass"), ab=_ab(True),
                  builder=_never, log=_quiet)
    r = doc["rows"][0]
    kd = tmp_path / "adapters" / k["folder"]
    assert (kd / "adapter.jl").read_text() == LSRK_SRC
    assert json.loads((kd / "resolution.json").read_text())["adapter_file"] == "adapter.jl"
    assert r["overall"] == "PASS" and r["fail_reasons"] == [] and doc["failed"] == []
    assert r["checks"]["wrapper_text"]["match"] and r["checks"]["alpha_beta_static"]["ok"]
    assert r["checks"]["alpha_beta"]["provenance"] == "observed"
    assert Q6.rewrite_script(doc, Path("/tmp/r6_rewrite_inputs"), check=False) is None
    # a rerun verifies the unpacked files and reads the logs; nothing runs again
    doc2 = Q6.post({"keys": [k]}, adapters=tmp_path / "adapters", smoke=_never, ab=_never, builder=_never,
                   log=_quiet)
    assert doc2["rows"][0]["overall"] == "PASS"


def test_post_typed_failure_gets_a_rewrite_from_the_traceback_only(tmp_path):
    k = _one_key(tmp_path, LSRK_SRC)
    seen = {}
    doc = Q6.post({"keys": [k]}, adapters=tmp_path / "adapters",
                  smoke=_fake_smoke("fail", "typed", "AdapterConstructionFailed: boom\nStacktrace:\n [1] x"),
                  ab=_never, builder=_builder(seen), log=_quiet)
    r = doc["rows"][0]
    assert r["overall"] == "FAIL" and r["fail_reasons"] == ["typed"] and r["failed_call"] == "typed"
    assert r["first_error"] == "AdapterConstructionFailed: boom"
    assert seen["tb"].startswith("AdapterConstructionFailed: boom") and "uu" not in seen["tb"]
    assert r["checks"]["alpha_beta"]["ok"] is None and r["rewrite"]["inputs_manifest_sha256"] == "a" * 64


def test_post_alpha_beta_mismatch_fails_and_the_traceback_has_no_adapter_text(tmp_path):
    k = _one_key(tmp_path, LSRK_SRC)
    seen = {}
    doc = Q6.post({"keys": [k]}, adapters=tmp_path / "adapters", smoke=_fake_smoke("pass"), ab=_ab(False, [2]),
                  builder=_builder(seen), log=_quiet)
    r = doc["rows"][0]
    assert r["overall"] == "FAIL" and r["fail_reasons"] == ["alpha-beta"]
    assert "stages [2]" in seen["tb"] and "uu" not in seen["tb"] and "1//2" not in seen["tb"]
    md = Q6.render_smoke_md(doc, "0" * 64)
    assert "| key | claims | Float64 call | typed call | wrapper-text | alpha-beta | overall | first error |" in md
    text = Q6.rewrite_script(doc, Path("/tmp/r6_rewrite_inputs"), check=False)
    assert text.count("office spawn") == 1


@pytest.mark.parametrize("lam,text_ok,static_ok", [
    ("(du, u, p, τ, α, β) -> (du .= α .* f(τ, u) .+ β .* du; nothing)", True, True),
    ("(x, y, q, s, a, b) -> (x .= a .* f(s, y) .+ b .* x; nothing)", True, True),
    ("(du, u, p, τ, α, β) -> (du .= α .* f(τ, u) .+ β .* du .* 2; nothing)", False, False),
    ("(du, u, p, τ, α, β) -> (du .= α .* f(τ, u) .+ (-1//2) .* du; nothing)", False, False),
    ("(du, u, p, τ, α, β) -> (β = 0; du .= α .* f(τ, u) .+ β .* du; nothing)", False, False),
    ("(du, u, p, τ, α, β) -> (du .= α .* f(τ, u) .- β .* du; nothing)", False, True),
    ("(du, u, p, τ, α, β) -> (du .= ((α, β) -> α .* f(τ, u) .+ β .* du)(α, β); nothing)", False, False),
], ids=["canonical", "renamed", "extra arithmetic", "hard-coded beta", "beta reassigned", "minus", "shadowed"])
def test_wrapper_text_and_static_checks(lam, text_ok, static_ok):
    src = "rhs = CTS.IncrementingODEFunction{true}(\n    " + lam + ",\n)\n"
    w = Q6.wrapper_text_check(src)
    s = Q6.static_ab_check(src)
    assert w["match"] is text_ok and s["ok"] is static_ok, (w, s)
    assert w["strict_match"] is False and w["trailing_comma_dropped"]   # the strict reading keeps the comma


def test_wrapper_check_needs_exactly_one_wrapper():
    one = "CTS.IncrementingODEFunction{true}((du, u, p, τ, α, β) -> (du .= α .* f(τ, u) .+ β .* du; nothing))"
    assert Q6.wrapper_text_check(one)["match"] and Q6.wrapper_text_check(one)["strict_match"]
    assert not Q6.wrapper_text_check(one + "\n" + one)["match"]
    assert not Q6.wrapper_text_check("rhs = f")["match"]
    assert not Q6.static_ab_check("rhs = f")["ok"]


def test_texp_check():
    assert Q6.texp_text_check(EXPLICIT_SRC)["match"]
    assert not Q6.texp_text_check(EXPLICIT_SRC.replace("f(tt, u)", "2 .* f(tt, u)"))["match"]
    assert not Q6.texp_text_check("x = 1")["match"]


def test_wrapper_canon_is_the_addendums_text():
    text = (ROOT / "benchmark/claims_r6/PREREG_R6_SAMPLE.md").read_text()
    entry = text.split("addition: LSRK wrapper convention", 1)[1]
    assert "`" + Q6.WRAPPER_CANON + "`" in entry
    assert "(1, A[stage])" in entry and "#0, #1, #45, #82" in entry


def test_rewrite_script_format_on_a_synthetic_failure():
    rows = [{"key": "o__r__F__x__0123456789", "overall": "FAIL", "rewrite": {"inputs_manifest_sha256": "a" * 64}},
            {"key": "o__r__G__y__9876543210", "overall": "PASS"}]
    text = Q6.rewrite_script({"rows": rows}, Path("/tmp/r6_rewrite_inputs"), check=False)
    lines = text.splitlines()
    assert lines[0] == "#!/bin/sh" and "set -e" in lines
    assert [x for x in lines if x.startswith("office spawn")] == [
        "office spawn --clean --title 'R6 adapter o__r__F__x__0123456789 (rewrite)' --task-file "
        "benchmark/adapters_r6/REWRITE_BRIEF_R6.md --file /tmp/r6_rewrite_inputs/o__r__F__x__0123456789 --output "
        "adapter_r6.json --save-as benchmark/adapters_r6/adapters/o__r__F__x__0123456789/adapter_r6_rewrite.json"]
    assert Q6.REWRITE_OUTPUT != Q6.OUTPUT        # never overwrites the first attempt
    with pytest.raises(SystemExit):
        Q6.rewrite_script({"rows": rows}, Path("rel"), check=False)
    assert Q6.rewrite_script({"rows": rows[1:]}, Path("/tmp/x"), check=False) is None


def test_committed_smoke_r6_matches_its_records():
    """SMOKE_R6.json / .md as `queue_r6.py post` wrote them: one row per INPUTS_R6.json key, each record and
    unpacked adapter hash-consistent, the md pinned to the json and rendered from it."""
    jp = A6 / "SMOKE_R6.json"
    doc = json.loads(jp.read_text())
    rec = json.loads((A6 / "INPUTS_R6.json").read_text())
    assert [r["key"] for r in doc["rows"]] == [k["folder"] for k in rec["keys"]]
    assert doc["inputs"]["benchmark/adapters_r6/INPUTS_R6.json"] == hashlib.sha256(
        (A6 / "INPUTS_R6.json").read_bytes()).hexdigest()
    for r, k in zip(doc["rows"], rec["keys"]):
        out = ROOT / r["record"]
        assert hashlib.sha256(out.read_bytes()).hexdigest() == r["record_sha256"]
        assert Q6.verify_record(json.loads(out.read_text()), k["inputs_manifest_sha256"]) == []
        assert hashlib.sha256((ROOT / r["adapter"]).read_bytes()).hexdigest() == r["adapter_sha256"]
        assert r["overall"] in ("PASS", "FAIL") and (r["overall"] == "FAIL") == bool(r.get("rewrite"))
        if r["kind"] == "lsrk":
            assert r["checks"]["alpha_beta"].get("provenance") in ("observed", None)
    assert (A6 / "SMOKE_R6.md").read_text() == Q6.render_smoke_md(doc, hashlib.sha256(jp.read_bytes()).hexdigest())
    assert (A6 / "spawn_rewrites_r6.sh").exists() == bool(doc["failed"])


def test_rewrite_script_checks_the_folder(tmp_path):
    rows = [{"key": "k", "overall": "FAIL", "rewrite": {"inputs_manifest_sha256": "a" * 64}}]
    with pytest.raises(SystemExit, match="not built"):
        Q6.rewrite_script({"rows": rows}, tmp_path)
