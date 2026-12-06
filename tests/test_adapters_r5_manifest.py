"""benchmark/adapters_r5/manifest_r5.py: unpack, collect (status rules) and the freeze check (adapter sha against its
smoke log, git order of smoke logs against the freeze commit), on a temporary git repository."""
import importlib.util
import json
import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
A5 = ROOT / "benchmark/adapters_r5"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


MF = _load("manifest_r5_t", A5 / "manifest_r5.py")
MK = _load("make_adapter_inputs_t2", A5 / "make_adapter_inputs.py")
P = _load("pack_output_t2", A5 / "pack_output.py")

ENV = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_NAME="t",
           GIT_COMMITTER_EMAIL="t@example.invalid", GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1")
REPO, FN = "own/fake", "Fake.step"
SRC = {"pkg/stepper.py": "def advance(u, dt, f):\n    return u + dt * f(u)\n", "pkg/core.c": "int g;\n"}


def git(root, *a):
    return subprocess.run(["git", "-C", str(root), *a], check=True, env=ENV, capture_output=True,
                          text=True).stdout.strip()


def commit(root, msg):
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", msg)
    return git(root, "rev-parse", "HEAD")


def inputs(tmp_path, name, traceback=None):
    MK.write_folder(tmp_path / name, REPO, "c" * 40, "t" * 64, {k: v.encode() for k, v in SRC.items()}, FN,
                    ["python"], traceback=traceback)
    return tmp_path / name


def resolution(**kw):
    r = {"schema": P.SCHEMA, "function": FN, "status": "RESOLVED", "reason": None,
         "step_site": {"path": "pkg/stepper.py", "line": 2}, "language": "python",
         "call_path": [{"path": "pkg/stepper.py", "line": 1, "what": "def advance"}],
         "adapter_file": "adapter.py", "no_adapter_reason": None, "contract": "state",
         "choices": [{"what": "resolution", "value": "pkg/stepper.py:2", "cite": None, "why_not_forced": "one"}],
         "notes": None}
    r.update(kw)
    return r


def packed(tmp_path, inp, res, adapter_text, tag):
    work = tmp_path / f"work_{tag}"
    work.mkdir()
    (work / "resolution.json").write_text(json.dumps(res))
    if adapter_text is not None:
        (work / "adapter.py").write_text(adapter_text)
    assert P.pack(str(inp), str(work), str(work / "adapter_r5.json")) == []
    return work / "adapter_r5.json"


def smoke_log(d: Path, status):
    log = {"schema": "adapters_r5/smoke v1", "adapter_sha256": MF.sha256(d / "adapter.py"),
           "result": {"status": status, "traceback": None if status == "pass" else "Traceback: boom\n"}}
    (d / "smoke.json").write_text(json.dumps(log, indent=1, sort_keys=True) + "\n")


@pytest.fixture()
def root(tmp_path):
    r = tmp_path / "repo"
    (r / MF.ADAPTERS_REL).mkdir(parents=True)
    git(r, "init", "-q", "-b", "main")
    (r / "README").write_text("x\n")
    commit(r, "init")
    return r


def kdir(root):
    return root / MF.ADAPTERS_REL / MF.key_of(REPO, FN)


def test_key_of():
    k = MF.key_of("a/b.jl", "Foo.bar!(x; order=3)")
    assert k == MF.key_of("a/b.jl", "Foo.bar!(x; order=3)") and k.startswith("a__b.jl__Foo-bar-x-order-3__")
    assert MF.key_of("a/b", "x") != MF.key_of("a/b", "y")


def test_unpack_and_refusals(tmp_path, root):
    inp = inputs(tmp_path, "in1")
    out = packed(tmp_path, inp, resolution(), "CONTRACT = 'state'\n", "a")
    att = MF.unpack(out, inp, kdir(root) / "attempt1")
    assert att["function"] == FN and att["repo"] == REPO and not att["rewrite"]
    assert (kdir(root) / "attempt1/adapter.py").read_text() == "CONTRACT = 'state'\n"
    assert json.loads((kdir(root) / "attempt1/resolution.json").read_text()) == resolution()
    with pytest.raises(SystemExit, match="exists"):
        MF.unpack(out, inp, kdir(root) / "attempt1")
    with pytest.raises(SystemExit, match="attempt2 is exactly the rewrite"):
        MF.unpack(out, inp, kdir(root) / "attempt2")
    (inp / "src/pkg/stepper.py").write_text("changed\n")
    with pytest.raises(SystemExit, match="differs from its MANIFEST"):
        MF.unpack(out, inp, tmp_path / "x/attempt1")
    other = inputs(tmp_path, "in2")
    # an output packed for other inputs (a rewrite folder) is refused for these inputs
    rw = inputs(tmp_path, "in3", traceback="boom")
    out_rw = packed(tmp_path, rw, resolution(), "X = 1\n", "b")
    with pytest.raises(SystemExit, match="not a pack_output.py output of these inputs"):
        MF.unpack(out_rw, other, tmp_path / "y/attempt1")


def _attempt1(tmp_path, root, status):
    inp = inputs(tmp_path, "in1")
    MF.unpack(packed(tmp_path, inp, resolution(), "CONTRACT = 'state'\n", "a1"), inp, kdir(root) / "attempt1")
    if status:
        smoke_log(kdir(root) / "attempt1", status)


def test_status_rules(tmp_path, root):
    _attempt1(tmp_path, root, None)
    e = MF.collect(root)["entries"][kdir(root).name]
    assert e["status"] == MF.PENDING_SMOKE and e["adapter"] is None
    smoke_log(kdir(root) / "attempt1", "fail")
    assert MF.collect(root)["entries"][kdir(root).name]["status"] == MF.PENDING_REWRITE
    rw = inputs(tmp_path, "rw", traceback="Traceback: boom\n")
    MF.unpack(packed(tmp_path, rw, resolution(), "CONTRACT = 'state'\nSHAPE = None\n", "r"), rw,
              kdir(root) / "attempt2")
    assert MF.collect(root)["entries"][kdir(root).name]["status"] == MF.PENDING_SMOKE
    smoke_log(kdir(root) / "attempt2", "pass")
    e = MF.collect(root)["entries"][kdir(root).name]
    assert e["status"] == MF.READY and e["final_attempt"] == 2 and e["adapter"].endswith("attempt2/adapter.py")
    assert e["problems"] == [] and e["language_label"] == "language from resolution, not docs"
    smoke_log(kdir(root) / "attempt2", "fail")
    assert MF.collect(root)["entries"][kdir(root).name]["status"] == MF.UNKNOWN_ADAPTER


def test_status_no_adapter(tmp_path, root):
    inp = inputs(tmp_path, "in1")
    nr = resolution(status="NOT REACHED", reason="no such API", step_site=None, language=None, adapter_file=None,
                    contract=None, call_path=[], choices=[])
    MF.unpack(packed(tmp_path, inp, nr, None, "n"), inp, kdir(root) / "attempt1")
    assert MF.collect(root)["entries"][kdir(root).name]["status"] == MF.NOT_REACHED


def test_check_passes_then_catches_changed_adapter(tmp_path, root):
    _attempt1(tmp_path, root, "pass")
    commit(root, "adapter and smoke log")
    MF.write_manifest(root)
    freeze = commit(root, "freeze")
    assert MF.check(root) == []
    assert MF.check(root, freeze=freeze) == []
    # the adapter changes after its smoke check (and the manifest is re-collected): refused
    (kdir(root) / "attempt1/adapter.py").write_text("CONTRACT = 'increment'\n")
    commit(root, "edit adapter")
    MF.write_manifest(root)
    commit(root, "re-freeze")
    bad = MF.check(root)
    assert any("differs from the one its smoke log names" in b for b in bad), bad


def test_check_catches_late_smoke_log(tmp_path, root):
    _attempt1(tmp_path, root, None)
    commit(root, "adapter")
    smoke_log(kdir(root) / "attempt1", "pass")
    MF.write_manifest(root)
    freeze = commit(root, "smoke log and manifest together")
    bad = MF.check(root)
    assert any("in the freeze commit itself" in b for b in bad), bad
    # a smoke log committed after the freeze commit is later in git order
    log = json.loads((kdir(root) / "attempt1/smoke.json").read_text())
    log["at"] = "rerun"
    (kdir(root) / "attempt1/smoke.json").write_text(json.dumps(log, indent=1, sort_keys=True) + "\n")
    commit(root, "smoke log rerun after the freeze")
    bad = MF.check(root, freeze=freeze)
    assert any("later than the freeze commit" in b for b in bad), bad
    assert any("differs from a fresh collect" in b for b in bad), bad


def test_check_refuses_pending_and_uncommitted(tmp_path, root):
    _attempt1(tmp_path, root, "fail")
    commit(root, "adapter and failing smoke")
    MF.write_manifest(root)
    commit(root, "freeze")
    bad = MF.check(root)
    assert any(MF.PENDING_REWRITE in b for b in bad), bad
    (kdir(root) / "attempt1/notes.txt").write_text("x")
    bad = MF.check(root)
    assert any("uncommitted changes" in b for b in bad), bad


# ------------------------------------------------------------------ s15 ADAPTER RULES (EXCLUDED DIRECTORY, DEFAULT-CONFIG)

EXCL = {REPO: {"in_scope": 3, "outside": 2, "kept_names": ["kept", "pkg"],
               "outside_candidates": [{"qualname": "Demo.step", "path": "examples/demo.py", "line": 1,
                                       "dir": "examples"},
                                      {"qualname": "kept", "path": "test/k.py", "line": 1, "dir": "test"}]}}


def test_function_name():
    assert MF.function_name("Pkg.Mod.f!(x; order=3)") == "f!"
    assert MF.function_name("solve(prob, M())") == "solve"
    assert MF.function_name("Fake.step") == "step" and MF.function_name("  ") is None


def test_excluded_dir_code():
    assert MF.excluded_dir_code(REPO, "Fake.step", EXCL) == "excluded_dir: examples"
    assert MF.excluded_dir_code(REPO, "Demo", EXCL) == "excluded_dir: examples"
    # the name is also a kept candidate's: the step map does not live ONLY in an excluded directory
    assert MF.excluded_dir_code(REPO, "kept()", EXCL) is None
    assert MF.excluded_dir_code(REPO, "other", EXCL) is None
    assert MF.excluded_dir_code("own/else", "Fake.step", EXCL) is None


def _not_reached(tmp_path, root):
    inp = inputs(tmp_path, "in1")
    nr = resolution(status="NOT REACHED", reason="no such API in src/", step_site=None, language=None,
                    adapter_file=None, contract=None, call_path=[], choices=[])
    MF.unpack(packed(tmp_path, inp, nr, None, "n"), inp, kdir(root) / "attempt1")


def test_collect_excluded_dir_sub_code(tmp_path, root):
    _not_reached(tmp_path, root)
    e = MF.collect(root, excluded=EXCL)["entries"][kdir(root).name]
    assert e["status"] == MF.NOT_REACHED_EXCLUDED and e["sub_code"] == "excluded_dir: examples"
    doc = MF.collect(root, excluded={})
    e = doc["entries"][kdir(root).name]
    assert e["status"] == MF.NOT_REACHED and e["sub_code"] == "resolution"
    assert doc["counts"] == {MF.NOT_REACHED: 1}
    assert MF.collect(root, excluded=EXCL)["counts"] == {MF.NOT_REACHED_EXCLUDED: 1}


def test_collect_excluded_counts_exposed(root):
    c = MF.collect(root)["excluded_dir_candidates"]
    assert c["vavrines/Kinetic.jl"] == {"outside": 2, "in_scope": 2}
    assert c["GeoscienceAustralia/anuga_core"] == {"outside": 85, "in_scope": 111}
    assert c["trixi-framework/Trixi.jl"] == {"outside": 46, "in_scope": 205}


def test_collect_default_config_flag(tmp_path, root):
    inp = inputs(tmp_path, "in1")
    ch = resolution()["choices"] + [{"what": P.DEFAULT_CONFIG_WHAT, "value": "order 2 (default)",
                                     "cite": "pkg/stepper.py:1", "why_not_forced": "string names no order"}]
    MF.unpack(packed(tmp_path, inp, resolution(choices=ch), "CONTRACT = 'state'\n", "d"), inp,
              kdir(root) / "attempt1")
    assert MF.collect(root)["entries"][kdir(root).name]["default_config"] is True


def test_collect_no_default_config_flag(tmp_path, root):
    _attempt1(tmp_path, root, None)
    assert MF.collect(root)["entries"][kdir(root).name]["default_config"] is False


def test_pack_default_config_choice_needs_cite_and_resolved():
    dc = {"what": P.DEFAULT_CONFIG_WHAT, "value": "order 2", "cite": None, "why_not_forced": "no order named"}
    r = resolution(choices=resolution()["choices"] + [dc])
    assert any(P.DEFAULT_CONFIG_WHAT in p for p in P.problems(r, FN, None, "x"))
    ok = resolution(choices=resolution()["choices"] + [{**dc, "cite": "pkg/stepper.py:1"}])
    assert P.problems(ok, FN, None, "x") == []
    nr = resolution(status="NOT REACHED", reason="r", step_site=None, language=None, adapter_file=None,
                    contract=None, call_path=[], choices=[{**dc, "cite": "pkg/stepper.py:1"}])
    assert any(P.DEFAULT_CONFIG_WHAT in p for p in P.problems(nr, FN, None, None))
