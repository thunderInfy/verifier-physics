"""Round 6 environment comparison: the interpreter check (benchmark/claims_r6/env_rebuild_r6.py), fail closed, and
the interpreter pin of the committed install scripts against the committed record."""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
C6 = ROOT / "benchmark" / "claims_r6"
R2 = ROOT / "benchmark" / "artifact_harvest" / "exec_r2"


def _load():
    name = "env_rebuild_r6_for_tests"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, C6 / "env_rebuild_r6.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


E = _load()


# ---------------------------------------------------------------- compare_interpreter

def test_equal_is_ok():
    r = E.compare_interpreter("3.12.3", {"exec_r2/out": ["3.12.3", "3.12.3"]})
    assert r["status"] == E.OK and r["identical"]


def test_different_patch_differs():
    r = E.compare_interpreter("3.12.15", {"exec_r2/out": ["3.12.3"]})
    assert r["status"] == E.DIFFERS and not r["identical"]


def test_no_record_fails():
    for rec in ({}, {"some log": []}):
        r = E.compare_interpreter("3.12.3", rec)
        assert r["status"] == E.NO_RECORD and not r["identical"]


def test_sources_that_disagree_differ():
    r = E.compare_interpreter("1.13.4", {"env.sh": ["1.13.4"], "out": ["1.13.3"]})
    assert r["status"] == E.DIFFERS


def test_sha256_compared_when_recorded():
    assert E.compare_interpreter("1.13.4", {"a": ["1.13.4"]}, ("ab", "ab"))["status"] == E.OK
    assert E.compare_interpreter("1.13.4", {"a": ["1.13.4"]}, ("ab", "cd"))["status"] == E.DIFFERS
    # a recorded-sha slot with no value is not a pass
    assert E.compare_interpreter("1.13.4", {"a": ["1.13.4"]}, ("", "cd"))["status"] == E.DIFFERS


# ---------------------------------------------------------------- interpreter_records

def _fixture(tmp_path):
    lock, out = tmp_path / "logs", tmp_path / "out"
    lock.mkdir()
    out.mkdir()
    (out / "a.json").write_text(json.dumps({"python": "3.12.3"}))
    (out / "b.json").write_text(json.dumps({"julia": "1.13.4"}))
    (lock / "R.jl.Manifest.toml").write_text('julia_version = "1.13.4"\nmanifest_format = "2.0"\n')
    (lock / "p.log").write_text("Using Python 3.12.15 environment at: /x\n")
    return dict(lock=str(lock), r2_out=str(out), env_sh=lambda n: {"JULIA_VERSION": "1.13.4"}.get(n, ""))


def test_records_per_environment(tmp_path):
    kw = _fixture(tmp_path)
    jl = E.interpreter_records("h3/jl/R.jl", **kw)
    assert {tuple(v) for v in jl.values()} == {("1.13.4",)} and len(jl) == 3
    assert E.interpreter_records("venv-py", **kw) == {"exec_r2/out/*.json 'python'": ["3.12.3"]}
    assert E.interpreter_records("h3/py/p", **kw) == {"harvest_env/logs/p.log": ["3.12.15"]}


def test_unknown_or_unlogged_environment_fails_closed(tmp_path):
    kw = _fixture(tmp_path)
    for env in ("env-cts", "h3/py/missing"):
        assert E.compare_interpreter("3.12.3", E.interpreter_records(env, **kw))["status"] == E.NO_RECORD


# ---------------------------------------------------------------- committed records and pins

def test_committed_report_checks_every_interpreter():
    doc = json.loads((C6 / "ENV_REBUILD_R6.json").read_text())
    assert doc["environments"]
    for e in doc["environments"]:
        it = e["interpreter"]
        assert it["status"] in (E.OK, E.DIFFERS, E.NO_RECORD)
        assert e["identical"] <= it["identical"]
    assert doc["all_identical"] == all(e["identical"] for e in doc["environments"]) and doc["julia"]["tarball_ok"]

