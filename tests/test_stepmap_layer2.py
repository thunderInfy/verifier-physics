"""Layer 2 (s13.4, physverify/stepmap/layer2.py): the fit rule, and the suite on RK4, SSPRK3 and Euler; pyGIMLi's order-3
map on y' = y + t must be CONSISTENT with 1 (s13.5 (i)'s layer-2 part), where the route (b) venv exists (not on CI)."""
import json
import os
import subprocess

import pytest

from physverify.stepmap import layer2 as L

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VENV = "/tmp/w0708/venv-py/bin/python"
PYG = "/tmp/w0708/src/gimli-org__pyGIMLi"


def euler(t, y, h, f):
    return y + h * f(t, y)


def rk4(t, y, h, f):
    k1 = f(t, y)
    k2 = f(t + h / 2, y + h / 2 * k1)
    k3 = f(t + h / 2, y + h / 2 * k2)
    k4 = f(t + h, y + h * k3)
    return y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)


def ssprk3(t, y, h, f):
    u1 = y + h * f(t, y)
    u2 = 3 * y / 4 + (u1 + h * f(t + h, u1)) / 4
    return y / 3 + 2 * (u2 + h * f(t + h / 2, u2)) / 3


@pytest.mark.parametrize("step,p", [(euler, 1), (ssprk3, 3), (rk4, 4)])
def test_suite_consistent(step, p):
    for name, res in L.measure(step, p).items():
        assert res["verdict"] == L.CONSISTENT, (name, res["order"], res["spread"])
        assert "VERIFIED" not in json.dumps(res)


def test_wrong_p_is_inconclusive_and_p5_is_inconclusive_in_doubles():
    assert L.measure(rk4, 3, problems=("decay",))["decay"]["verdict"] == L.INCONCLUSIVE
    assert L.measure(rk4, 5, problems=("decay",))["decay"]["verdict"] == L.INCONCLUSIVE_DOUBLES


def test_fit_rule():
    errs = [2.0 ** -(2 * k) for k in L.KS]                  # exact order 2
    r = L.fit(errs, 2)
    assert r["order"] == 2.0 and r["spread"] == 0.0 and r["verdict"] == L.CONSISTENT
    assert L.fit(errs, 2)["used"] == [2.0, 2.0, 2.0]
    floor = [1e-16] * 10                                    # everything under the floor: no ratio
    assert L.fit(floor, 1)["verdict"] == L.INCONCLUSIVE and L.fit(floor, 1)["order"] is None
    noisy = [1.0, 0.5, 0.25, 0.125, 0.0625, 0.03125, 0.0078125, 0.00390625, 0.0009765625, 0.00048828125]
    r = L.fit(noisy, 1)        # last 3 ratios 1, 2, 1: median 1 but spread 1 > 0.3
    assert r["used"] == [1.0, 2.0, 1.0] and r["order"] == 1.0 and r["verdict"] == L.INCONCLUSIVE


def test_increment_contract():
    def inc(t, y, h, f):
        return h * f(t, y)
    assert L.measure(inc, 1, "increment", ("forced",))["forced"]["verdict"] == L.CONSISTENT


@pytest.mark.skipif(not (os.path.exists(VENV) and os.path.isdir(PYG)), reason="route (b) venv not on this machine")
def test_pygimli_order3_consistent_with_1_on_forced(tmp_path):
    out = tmp_path / "l2.json"
    subprocess.run([VENV, "-I", os.path.join(ROOT, "benchmark", "stepmap", "run_layer2.py"),
                    os.path.join(ROOT, "benchmark", "stepmap", "adapters", "pygimli.py"), PYG, str(out),
                    "pyGIMLi RungeKutta.step order=3"], check=True, timeout=600)
    r = json.load(open(out))["pyGIMLi RungeKutta.step order=3"]["suite"]
    assert r["forced"]["verdict_by_p"]["1"] == L.CONSISTENT
    assert r["decay"]["verdict_by_p"]["3"] == L.CONSISTENT        # autonomous: order 3
