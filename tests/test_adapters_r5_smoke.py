"""benchmark/adapters_r5/smoke.py, smoke_run.py and smoke_run.jl on hand-written adapters for 13.5 fixture maps
(benchmark/stepmap/equivalent/composition_heun.py, false_accept/branch.py and their Julia ports). No population
repository is called. The in-process runner tests run everywhere; the sandboxed ones need bwrap and the route (b)
scratch root (/tmp/w0708, as sb.sh binds it), and the Julia ones its Julia."""
import importlib.util
import json
import os
import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
A5 = ROOT / "benchmark/adapters_r5"
STEPMAP = ROOT / "benchmark/stepmap"
JULIA = "/tmp/w0708/julia/bin/julia"
HAVE_SB = shutil.which("bwrap") is not None and os.path.isdir("/tmp/w0708")


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


R = _load("smoke_run_t", A5 / "smoke_run.py")

PY_OK = '''import os
GLUE = (os.path.abspath(__file__),)
CONTRACT = "state"
SHAPE = {shape}
LABEL = "fixture"


def maps(src):
    import importlib.util
    spec = importlib.util.spec_from_file_location("fx", os.path.join(src, "{rel}"))
    fx = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fx)

    def step(t, y, h, f):
        return fx.step(t, y, h, f)
    return {{LABEL: step}}
'''

PY_FAIL = '''import os
GLUE = (os.path.abspath(__file__),)
CONTRACT = "state"
SHAPE = (2,)
SECRET_ADAPTER_LINE = "this text must not reach the traceback"


def _construction_failed(e):
    raise RuntimeError(f"AdapterConstructionFailed: {type(e).__name__}: {e}") from e


def maps(src):
    def step(t, y, h, f):
        try:
            obj = {}["integrator"]  # SECRET_ADAPTER_LINE
        except Exception as e:
            _construction_failed(e)
        return obj
    return {"one": step}
'''

PY_SHAPE = '''CONTRACT = "state"
SHAPE = (2,)


def maps(src):
    import numpy as np
    return {"one": lambda t, y, h, f: np.zeros(3)}
'''

PY_TWO = '''CONTRACT = "state"
SHAPE = None


def maps(src):
    return {"a": lambda t, y, h, f: y, "b": lambda t, y, h, f: y}
'''

JL_FAIL = '''const CONTRACT = "state"
const SHAPE = (2,)
function step(t, y, h, f)
    error("AdapterConstructionFailed: no such integrator")
end
'''


def write(tmp_path, name, text):
    p = tmp_path / name
    p.write_text(text)
    return str(p)


# ---------------------------------------------------------------- in-process runner (no sandbox; runs on CI)

def test_runner_pass_scalar_and_vector(tmp_path):
    a = write(tmp_path, "heun.py", PY_OK.format(shape="None", rel="equivalent/composition_heun.py"))
    r = R.run(a, str(STEPMAP))
    assert r["ok"] and r["shape_ok"] and r["finite"] and r["returned"] == "scalar" and r["traceback"] is None
    assert r["contract_declared"] == "state" and r["stage"] == "check"
    b = write(tmp_path, "branch.py", PY_OK.format(shape="(2,)", rel="false_accept/branch.py"))
    r = R.run(b, str(STEPMAP))
    assert r["ok"] and r["returned"] == "ndarray"
    assert set(r) == {"stage", "ok", "constructs", "called", "returned", "shape_ok", "finite", "contract_declared",
                      "traceback"}


def test_runner_failures(tmp_path):
    r = R.run(write(tmp_path, "fail.py", PY_FAIL), "")
    assert not r["ok"] and r["stage"] == "call" and r["constructs"] and not r["called"]
    tb = r["traceback"]
    assert "AdapterConstructionFailed" in tb and "KeyError" in tb and "fail.py" in tb
    assert "SECRET_ADAPTER_LINE" not in tb and "this text must not" not in tb  # frames without source text
    r = R.run(write(tmp_path, "shape.py", PY_SHAPE), "")
    assert not r["ok"] and r["called"] and r["shape_ok"] is False and "not shape-correct" in r["traceback"]
    r = R.run(write(tmp_path, "two.py", PY_TWO), "")
    assert not r["ok"] and r["stage"] == "maps" and "exactly one entry" in r["traceback"]
    r = R.run(write(tmp_path, "syntax.py", "def (:\n"), "")
    assert not r["ok"] and r["stage"] == "load" and "SyntaxError" in r["traceback"]


def test_runner_writes_no_values(tmp_path):
    """The result holds booleans, the stage, type names and the traceback; never a number."""
    a = write(tmp_path, "branch.py", PY_OK.format(shape="(2,)", rel="false_accept/branch.py"))
    r = R.run(a, str(STEPMAP))
    for k, v in r.items():
        assert v is None or isinstance(v, (bool, str)), (k, v)


# ---------------------------------------------------------------- sandboxed (sb.sh), as the real smoke check runs

@pytest.mark.skipif(not HAVE_SB, reason="bwrap or /tmp/w0708 not on this machine")
def test_smoke_python_fixture_pass_and_fail(tmp_path):
    S = _load("smoke_t1", A5 / "smoke.py")
    a = write(tmp_path, "adapter.py", PY_OK.format(shape="(2,)", rel="false_accept/branch.py"))
    log = S.smoke(a, str(tmp_path / "ok.json"), fixture=True, src=str(STEPMAP), work=str(tmp_path / "w1"))
    assert log["result"]["status"] == "pass", log
    assert log["adapter_sha256"] == S.sha256(a) and log["sandbox_exit"] == "ok" and log["wall_s"] >= 0
    assert json.loads((tmp_path / "ok.json").read_text()) == log
    f = write(tmp_path, "adapter_fail.py", PY_FAIL)
    log = S.smoke(f, str(tmp_path / "fail.json"), fixture=True, work=str(tmp_path / "w2"))
    assert log["result"]["status"] == "fail"
    assert "AdapterConstructionFailed" in log["result"]["traceback"]
    assert "SECRET_ADAPTER_LINE" not in log["result"]["traceback"]


@pytest.mark.skipif(not (HAVE_SB and os.path.exists(JULIA)), reason="route (b) Julia or sandbox not on this machine")
def test_smoke_julia_fixture_pass_and_fail(tmp_path):
    S = _load("smoke_t2", A5 / "smoke.py")
    fx = STEPMAP / "julia/equivalent/composition_heun.jl"
    # the fixture's text already has the Julia adapter shape (CONTRACT, SHAPE, step); the runner, like
    # run_probe.jl, includes the adapter into a bare Module, where `include` is not defined
    a = write(tmp_path, "adapter.jl", fx.read_text())
    log = S.smoke(a, str(tmp_path / "ok.json"), fixture=True, work=str(tmp_path / "w1"))
    assert log["result"]["status"] == "pass", log
    assert log["result"]["returned"] == "scalar" and log["result"]["contract_declared"] == "state"
    f = write(tmp_path, "adapter_fail.jl", JL_FAIL)
    log = S.smoke(f, str(tmp_path / "fail.json"), fixture=True, work=str(tmp_path / "w2"))
    assert log["result"]["status"] == "fail" and log["result"]["stage"] == "call"
    assert "AdapterConstructionFailed: no such integrator" in log["result"]["traceback"]


def test_smoke_population_env_check_refuses_unknown(tmp_path):
    S = _load("smoke_t3", A5 / "smoke.py")
    ok, why = S.env_check("nobody/nothing")
    assert not ok and "population_archives" in why
    log = S.smoke(write(tmp_path, "a.py", PY_TWO), str(tmp_path / "s.json"), repo="nobody/nothing")
    assert log["result"]["status"] == "not run" and log["wall_s"] is None
    with pytest.raises(SystemExit):
        S.smoke(write(tmp_path, "b.py", PY_TWO), str(tmp_path / "t.json"))
