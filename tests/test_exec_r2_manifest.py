"""Route (b) round 2: manifest schema, adapter outputs against the manifest, the committed control, and (only where
the scratch toolchain exists; never in CI) a re-run of the Python adapters. Adapters are not run in CI: there is no
Julia and no sandbox toolchain there."""
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
R2 = ROOT / "benchmark" / "artifact_harvest" / "exec_r2"
sys.path.insert(0, str(R2))

import build_manifest as BM  # noqa: E402

MAN = json.loads((R2 / "manifest.json").read_text())
FIELDS = {"repository", "artifact_id", "chunk", "file", "lines", "language", "inactive", "step_code", "status",
          "call_path", "reason", "seen_by_spike"}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def test_manifest_is_what_build_manifest_writes():
    assert BM.build() == MAN


def test_manifest_schema_and_counts():
    arts = MAN["artifacts"]
    assert MAN["n"] == len(arts) == 74
    assert len({(a["repository"], a["artifact_id"]) for a in arts}) == 74
    for a in arts:
        assert set(a) == FIELDS
        assert a["status"] in BM.STATUSES
        assert a["call_path"] and all(isinstance(x, str) and ":" in x for x in a["call_path"])
        assert a["status"] == "ACCEPTING" or a["reason"]
    assert MAN["counts"] == {"ACCEPTING": 9, "NON-ACCEPTING": 12, "not executable with exact types": 1,
                             "not executable on this VM": 42, "not code": 10}
    assert MAN["seen_by_spike"] == 21
    byl = {}
    for a in arts:
        byl.setdefault(a["language"], set()).add(a["status"])
    assert byl["fortran"] == {"not executable on this VM"} and byl["c"] == {"not executable on this VM"}
    assert sum(a["language"] in ("c", "fortran") for a in arts) == 35


def test_adapter_outputs_agree_with_manifest_and_files():
    man = {(a["repository"], a["artifact_id"]): a for a in MAN["artifacts"]}
    probe = sha(R2 / "probe.py")
    n = 0
    for f in sorted((R2 / "out").glob("*.json")):
        d = json.loads(f.read_text())
        assert d["adapter_sha256"] == sha(ROOT / d["adapter"]), f
        if f.read_text().find('"probe_sha256"') >= 0:
            assert d["probe_sha256"] == probe
            assert d["run_adapter_sha256"] == sha(R2 / "run_adapter.py")
        else:
            assert d["run_adapter_sha256"] == sha(R2 / "run_adapter.jl")
            assert d["stmt_eval_sha256"] == sha(R2 / "stmt_eval.jl")
        for a in d["artifacts"]:
            m = man[(d["repository"], a["artifact_id"])]
            assert a["status"] == m["status"], (f, a["artifact_id"])
            n += 1
            if "positions" in a:
                assert a["form"] in ("shu_osher", "butcher")
                assert a["positions_from"] in ("code", "record")
                assert (a["positions_from"] == "code") or a["status"] == "NON-ACCEPTING"
                for v in list(a["positions"].values()) + list((a.get("c") or {}).values()):
                    assert v["kind"] in ("exact", "double") and "/" in v["value"]
    accepting = {k for k, a in man.items() if a["status"] == "ACCEPTING"}
    assert n >= len(accepting)


def test_committed_control_passes():
    c = json.loads((R2 / "control.json").read_text())
    assert c["route_b"] == "CONTINUE"
    assert [x["artifact_id"] for x in c["control"]] == ["T0015.1", "T0019.1"]
    assert all(x["pass"] for x in c["control"])
    assert c["c_control"]["c_read"] == {"c[1]": "0/1", "c[2]": "0/1", "c[3]": "0/1"} and c["c_control"]["pass"]


TOOL = Path("/tmp/w0708")


@pytest.mark.skipif(not (TOOL / "venv-py" / "bin" / "python").exists() or not shutil.which("bwrap"),
                    reason="route (b) scratch toolchain absent (CI): adapters are not run here")
@pytest.mark.parametrize("repo", ["gimli-org__pyGIMLi", "idaholab__moose"])
def test_python_adapter_rerun_matches_committed_output(repo, tmp_path):
    if not (TOOL / "src" / repo).is_dir():
        pytest.skip("source archive absent")
    out = tmp_path / "o"
    out.mkdir()
    cmd = ["bash", str(R2 / "scripts" / "sb.sh"), str(out), str(TOOL / "venv-py" / "bin" / "python"), "-I",
           str(R2 / "run_adapter.py"), str(R2 / "adapters" / f"{repo}.py"), str(TOOL / "src" / repo),
           str(out / "x.json")]
    subprocess.run(cmd, check=True, capture_output=True, timeout=300)
    new = json.loads((out / "x.json").read_text())
    old = json.loads((R2 / "out" / f"{repo}.json").read_text())
    assert new == old
