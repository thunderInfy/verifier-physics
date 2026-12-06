"""The dry-run material (benchmark/adapters_r5/dev, dry_run.md): the dev input folder rebuilds byte for byte from the
fake repository (so it is neither stale nor hand-edited), and our reference answer packs, unpacks and passes the
smoke check. DEV ONLY; no population repository is read or called."""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
A5 = ROOT / "benchmark/adapters_r5"
DEV_IN = A5 / "dev/inputs/halfheun"
EXPECTED = A5 / "dev/expected"
HAVE_SB = shutil.which("bwrap") is not None and os.path.isdir("/tmp/w0708")


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


MK = _load("make_adapter_inputs_t3", A5 / "make_adapter_inputs.py")
MF = _load("manifest_r5_t3", A5 / "manifest_r5.py")
P = _load("pack_output_t3", A5 / "pack_output.py")
R = _load("smoke_run_t3", A5 / "smoke_run.py")


def _tree(d: Path):
    return {p.relative_to(d).as_posix(): p.read_bytes() for p in sorted(d.rglob("*")) if p.is_file()}


def test_dev_inputs_rebuild_byte_identical(tmp_path):
    fake = tmp_path / "fake"
    subprocess.run([sys.executable, str(A5 / "dev/make_fake_repo.py"), str(fake)], check=True, capture_output=True)
    MK.build_dev(str(fake), "HEAD", "HalfStepHeun", tmp_path / "in")
    assert _tree(tmp_path / "in") == _tree(DEV_IN)
    assert MK.check_folder(DEV_IN) == []
    assert (DEV_IN / "FUNCTION.txt").read_text() == "HalfStepHeun"
    man = json.loads((DEV_IN / "MANIFEST.json").read_text())
    assert man["dev"].startswith("DEV ONLY") and man["template_languages"] == ["python"]
    assert sorted(f["path"] for f in man["files"] if f["path"].startswith("src/")) == [
        "src/halfheun/__init__.py", "src/halfheun/integrators.py", "src/halfheun/kernels.py"]


def test_dev_refuses_population_commit(tmp_path, monkeypatch):
    fake = tmp_path / "fake"
    subprocess.run([sys.executable, str(A5 / "dev/make_fake_repo.py"), str(fake)], check=True, capture_output=True)
    head = subprocess.run(["git", "-C", str(fake), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    monkeypatch.setattr(MK, "archives", lambda: {"x/y": {"commit": head, "tree_sha256": "0"}})
    with pytest.raises(SystemExit, match="population"):
        MK.build_dev(str(fake), "HEAD", "HalfStepHeun", tmp_path / "in")


def _expected_attempt(tmp_path):
    work = tmp_path / "work"
    work.mkdir()
    for n in ("adapter.py", "resolution.json"):
        shutil.copy(EXPECTED / n, work / n)
    assert P.pack(str(DEV_IN), str(work), str(work / "adapter_r5.json")) == []
    att = tmp_path / "adapters" / MF.key_of("dev/halfheun", "HalfStepHeun") / "attempt1"
    MF.unpack(work / "adapter_r5.json", DEV_IN, att)
    assert (att / "adapter.py").read_bytes() == (EXPECTED / "adapter.py").read_bytes()
    return att


def test_expected_answer_packs_and_passes_smoke_in_process(tmp_path):
    att = _expected_attempt(tmp_path)
    src = tmp_path / "src"
    shutil.copytree(DEV_IN / "src", src)  # importing writes __pycache__; keep the committed folder clean
    r = R.run(str(att / "adapter.py"), str(src))
    assert r["ok"] and r["contract_declared"] == "state" and r["returned"] == "scalar", r


@pytest.mark.skipif(not HAVE_SB, reason="bwrap or /tmp/w0708 not on this machine")
def test_expected_answer_passes_sandboxed_smoke(tmp_path):
    S = _load("smoke_t4", A5 / "smoke.py")
    att = _expected_attempt(tmp_path)
    log = S.smoke(str(att / "adapter.py"), str(att / "smoke.json"), fixture=True, src=str(DEV_IN / "src"),
                  work=str(tmp_path / "w"))
    assert log["result"]["status"] == "pass", log
    assert log["adapter_sha256"] == MF.sha256(att / "adapter.py")


@pytest.mark.skipif(not HAVE_SB, reason="bwrap or /tmp/w0708 not on this machine")
def test_fixture_smoke_with_relative_src_passes(tmp_path, monkeypatch):
    """A relative --src (as dry_run.md gives it, from the repository root) reaches the runner as an absolute path:
    the runner's cwd is the work directory, where the relative path names nothing. The log keeps it relative."""
    S = _load("smoke_t5", A5 / "smoke.py")
    monkeypatch.chdir(ROOT)
    rel_src = "benchmark/adapters_r5/dev/inputs/halfheun/src"
    log = S.smoke("benchmark/adapters_r5/dev/expected/adapter.py", str(tmp_path / "smoke.json"), fixture=True,
                  src=rel_src, work=str(tmp_path / "w"))
    assert log["result"]["status"] == "pass", log
    assert log["env"]["src"] == rel_src


DRY = A5 / "dev/dry_run"


def test_dry_run_attempt1_unpacks_byte_identical(tmp_path):
    """The committed clean-room output (w0767) unpacks to the committed attempt1/ files byte for byte."""
    att = tmp_path / "attempt1"
    MF.unpack(DRY / "adapter_r5.json", DEV_IN, att)
    for n in ("attempt.json", "resolution.json", "adapter.py"):
        assert (att / n).read_bytes() == (DRY / "attempt1" / n).read_bytes(), n


def test_dry_run_adapter_passes_smoke_in_process(tmp_path):
    """The dry-run adapter passes the smoke runner given an absolute src (the committed attempt1/smoke.json is a
    fail from a relative --src: a smoke.py tooling problem, see dev/dry_run/RESULT.md)."""
    src = tmp_path / "src"
    shutil.copytree(DEV_IN / "src", src)
    r = R.run(str(DRY / "attempt1/adapter.py"), str(src))
    assert r["ok"] and r["contract_declared"] == "state" and r["returned"] == "scalar", r
