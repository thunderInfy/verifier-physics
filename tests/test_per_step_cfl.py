"""H7v: the per-step CFL check on a run's logged accepted steps (physverify/solvers/hypotheses.py per_step_cfl,
physverify/solvers/pyclaw_step.py logged_run, the H7v row of physverify/spec/convergence.py in run mode)."""
import json
from fractions import Fraction
from pathlib import Path

import pytest

from physverify.solvers import hypotheses as H
from physverify.solvers import pyclaw_step as S
from physverify.solvers.clawpack import read_setup
from physverify.spec import convergence as V

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests/fixtures/clawpack"
SETUPS = ("setup_fixed_step.py", "setup_variable_step.py", "setup_corrected.py", "riemann_book_burgers_setup.py")
H7V_SCOPE = ("H7v checks only the CFL inequalities on logged accepted steps. It leaves H7 unchanged and establishes "
             "neither variable-step convergence nor the H10 and H11 conditions for variable steps.")


@pytest.fixture(scope="module")
def reports():
    """The run-mode JSON report of each setup, with the exit code (main writes to stdout)."""
    import contextlib
    import io
    out = {}
    for n in SETUPS:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = V.main([str(ROOT / "specs/burgers.json"), "--scheme", "godunov", "--run", str(FIX / n), "--json"])
        out[n] = (code, json.loads(buf.getvalue())["schemes"][0])
    return out


def _rows(scheme):
    return {r["id"]: r for r in scheme["hypotheses"]}


def test_h7v_sits_right_after_h7_and_changes_no_other_row(reports):
    for n, (code, s) in reports.items():
        ids = [r["id"] for r in s["hypotheses"]]
        assert ids == ["H1", "H2", "H3", "H4", "H5", "H6", "H7", "H7v", "H8", "H9", "H10", "H11"], n
        assert _rows(s)["H7v"]["level"] == "run"
    # H7 stays as the link has it: fixed dt covered, variable dt not covered by the fixed-step theorem. The variable
    # fixture is covered by our bound for one jump (tests/test_jump_route.py), the other two are not.
    assert reports["setup_fixed_step.py"][0] == 0 and _rows(reports["setup_fixed_step.py"][1])["H7"]["status"] == V.CERTIFIED
    for n in SETUPS[1:]:
        code, s = reports[n]
        covered = n == "setup_variable_step.py"
        assert code == (0 if covered else 1) and _rows(s)["H7"]["status"] == V.REFUTED, n
        assert s["run"]["route"]["verdict"] == ("HOLDS" if covered else "REFUSED"), n
        link = s["run"]["fixed_step"] if covered else s["run"]
        assert link["exit"] == 1 and link["summary"].startswith("NOT COVERED: H7 not met (dt_variable=True)"), n


def test_with_per_step_only_inserts_the_row():
    scheme = {"slug": "x", "hypotheses": [{"id": h} for h in ("H5", "H6", "H7", "H8")]}
    out = V.with_per_step(dict(scheme, hypotheses=[{"id": "H5", "status": V.NOT_CERTIFIED}] + scheme["hypotheses"][1:]),
                          {}, "u^2/2")
    assert [r["id"] for r in out["hypotheses"]] == ["H5", "H6", "H7", "H7v", "H8"]
    assert out["hypotheses"][3]["status"] == V.NOT_CERTIFIED       # no certified H5 bound: not decided


def test_fixed_step_passes_trivially(reports):
    r = _rows(reports["setup_fixed_step.py"][1])["H7v"]
    assert r["status"] == V.CERTIFIED and r["assurance"] == V.LOGGED
    assert r["reason"].startswith("per-step CFL check passed, exact on the logged accepted steps, with the step's own "
                                  "speed s_n and with the initial-hull speed s_0*: 100 accepted steps, 0 rejected attempts")
    assert r["reason"].endswith(H7V_SCOPE)
    log, per = r["step_log"], {k: Fraction(v) for k, v in r["per_step"].items()}
    assert log["accepted"] == len(log["steps"]) == 100 and log["rejected"] == 0
    assert not log["complete"] and len(log["missed_outputs"]) == 10
    assert "incomplete evolution at output 1 (target 0.05, returned 0.050000000000000044)" in r["reason"]
    assert log["missed_outputs"][-1] == {"output": 10, "target": 0.5, "returned": 0.49999999999999295}
    # dt = 0.005 on dx = 0.01 with max|u| = 1: every c_n is 1/2 up to the float rounding of dt, dx and the clip at t_end
    assert abs(per["max_c"] - Fraction(1, 2)) < Fraction(1, 10**12)
    assert per["eps"] == 1 - per["max_c"] > 0
    assert abs(per["k_plus"] - per["k_minus"]) < Fraction(1, 10**15)
    # initial hull: the data take the values 1 and 0 (or within [-1, 1]), so s_0* = 1 and c_n* = c_n here
    assert per["s0"] == Fraction(log["s0"]) == 1
    assert per["max_c_star"] == per["max_c"] and per["eps_star"] == per["eps"]
    assert "s_0* = sup|f'| over [min u^0, max u^0] = 1" in r["reason"]


@pytest.mark.parametrize("dx,dt,cfl_max,expected_c,status", [
    (10, 3.0, 0.3, Fraction(3, 10), V.REFUTED),
    (1, 0.1, 0.1, Fraction(0.1), V.CERTIFIED),
])
def test_h7v_uses_binary64_cfl_max(dx, dt, cfl_max, expected_c, status):
    # The fixture has states -1 and 1 separated at x0 = 0. PyClaw accepts both steps
    # using its wave speeds. H7v checks the mathematical bound on the recorded floats.
    config = read_setup(FIX / "setup_fixed_step.py")
    config["grid"]["value"].update(lower=-dx, upper=dx, num_cells=2)
    config["dt_initial"]["value"] = config["tfinal"]["value"] = dt
    config["cfl_max"] = {"status": "set", "value": cfl_max, "line": 22}
    config["num_output_times"] = {"status": "set", "value": 1, "line": 38}
    scheme = {"hypotheses": [{"id": "H5", "status": V.CERTIFIED, "cfl_range": "c <= 1"}]}
    row = V.per_step_row(scheme, config, "u^2/2")
    log = row["step_log"]
    assert log["accepted"] == 1 and log["rejected"] == 0
    assert log["complete"] and log["missed_outputs"] == []
    assert Fraction(log["dx"]) == dx and log["steps"] == [[str(Fraction(dt)), "1"]]
    per = {k: Fraction(v) for k, v in row["per_step"].items()}
    assert per["s0"] == Fraction(log["s0"]) == 1
    assert per["max_c"] == per["max_c_star"] == expected_c
    assert per["eps"] == per["eps_star"] == 1 - expected_c
    assert row["status"] == status and row["assurance"] == V.LOGGED
    limit = Fraction(cfl_max)
    assert f"c_max = cfl_max = {limit} " in row["reason"]
    if status == V.REFUTED:
        assert expected_c - limit == Fraction(1, 90071992547409920)
        w = row["witness"]
        assert w["n"] == "0" and w["speed"] == "s_n"
        assert (Fraction(w["dt"]), Fraction(w["s"]), Fraction(w["c"])) == (Fraction(dt), 1, expected_c)
        assert w["fails"] == f"c_n > c_max = {limit}" and w["fails"] in row["reason"]
    else:
        assert expected_c == limit and "witness" not in row


def test_variable_step_initial_hull(reports):
    r = _rows(reports["setup_variable_step.py"][1])["H7v"]
    per = {k: Fraction(v) for k, v in r["per_step"].items()}
    assert per["s0"] == 1
    assert per["max_c_star"] >= per["max_c"]                      # s_n <= s_0* on this run (max principle holds)
    assert per["eps_star"] == 1 - per["max_c_star"] > 0
    assert all(Fraction(s) <= per["s0"] for _, s in r["step_log"]["steps"])


def test_initial_hull_form_can_fail_where_the_local_form_passes():
    dx = Fraction(1, 100)
    # the local speed drops to 1/2 and the code doubles dt: c_n stays 1/2, but with s_0* = 1 the second step is 1
    steps = [(Fraction(1, 200), Fraction(1)), (Fraction(1, 100), Fraction(1, 2))]
    local = H.per_step_cfl(steps, dx, Fraction(1), Fraction(1))
    star = H.per_step_cfl(steps, dx, Fraction(1), Fraction(1), s0=Fraction(1))
    assert local["holds"] is True and local["max_c"] == Fraction(1, 2)
    assert star["holds"] is False and star["max_c"] == 1 and star["eps"] == 0
    assert star["witness"]["n"] == 1 and star["witness"]["fails"] == "c_n >= c_mono = 1"
    tight = H.per_step_cfl(steps, dx, Fraction(9, 10), Fraction(2), s0=Fraction(1))
    assert tight["holds"] is False and tight["witness"]["n"] == 1 and tight["witness"]["s"] == 1
    assert tight["witness"]["c"] == 1 and tight["witness"]["fails"] == "c_n > c_max = 9/10"
    # and the other way: a speed above s_0* (no max principle) fails the local form only
    up = [(Fraction(1, 200), Fraction(3))]
    assert H.per_step_cfl(up, dx, Fraction(1), Fraction(1))["holds"] is False
    assert H.per_step_cfl(up, dx, Fraction(1), Fraction(1), s0=Fraction(1))["holds"] is True
    with pytest.raises(TypeError):
        H.per_step_cfl(steps, dx, Fraction(1), Fraction(2), s0=1)


def test_variable_step_passes(reports):
    r = _rows(reports["setup_variable_step.py"][1])["H7v"]
    assert r["status"] == V.CERTIFIED and r["assurance"] == V.LOGGED
    log, per = r["step_log"], {k: Fraction(v) for k, v in r["per_step"].items()}
    assert r["reason"].endswith(H7V_SCOPE)
    assert log["accepted"] == len(log["steps"]) and log["rejected"] == 1
    assert per["k_minus"] < per["k_plus"]                          # the step really varies
    assert per["max_c"] < 1 and per["eps"] == 1 - per["max_c"]
    assert abs(per["max_c"] - Fraction(9, 10)) < Fraction(1, 10**12)   # cfl_desired = 0.9


def test_named_setups_are_not_decided(reports):
    for n in ("setup_corrected.py", "riemann_book_burgers_setup.py"):
        r = _rows(reports[n][1])["H7v"]
        assert r["status"] == V.NOT_CERTIFIED and r["assurance"] == V.NONE, n
        assert r["reason"].startswith("per-step CFL check not decided: "), n
        assert "`N` is a parameter of setup()" in r["reason"], n


def test_one_step_over_the_bound_fails_there_with_the_exact_witness():
    dx = Fraction(1, 100)
    steps = [(Fraction(1, 200), Fraction(1)), (Fraction(1, 200), Fraction(3, 2)),
             (Fraction(101, 10000), Fraction(1)), (Fraction(1, 400), Fraction(1))]
    out = H.per_step_cfl(steps, dx, Fraction(1), Fraction(1))
    assert out["holds"] is False
    w = out["witness"]
    assert (w["n"], w["dt"], w["s"], w["c"]) == (2, Fraction(101, 10000), Fraction(1), Fraction(101, 100))
    assert w["fails"] == "c_n > c_max = 1"
    assert (out["k_minus"], out["k_plus"], out["max_c"], out["eps"]) == \
        (Fraction(1, 400), Fraction(101, 10000), Fraction(101, 100), Fraction(-1, 100))


def test_max_c_equal_to_c_mono_fails():
    dx = Fraction(1, 100)
    steps = [(Fraction(1, 200), Fraction(1)), (Fraction(1, 100), Fraction(1))]       # c = 1/2, then exactly 1
    out = H.per_step_cfl(steps, dx, Fraction(1), Fraction(1))
    assert out["holds"] is False and out["eps"] == 0
    assert out["witness"]["n"] == 1 and out["witness"]["c"] == 1 and out["witness"]["fails"] == "c_n >= c_mono = 1"
    # the same log passes once the monotone bound is above it, and with c_max below 1 it fails on c_max first
    assert H.per_step_cfl(steps, dx, Fraction(1), Fraction(2))["holds"] is True
    assert H.per_step_cfl(steps, dx, Fraction(9, 10), Fraction(2))["witness"]["fails"] == "c_n > c_max = 9/10"


def test_empty_log_is_not_decided():
    assert H.per_step_cfl([], Fraction(1), Fraction(1), Fraction(1))["holds"] is None


def test_rejected_attempt_is_not_logged():
    p, why = S.step_log_params(read_setup(FIX / "setup_variable_step.py"))
    assert why == [] and p["dt_variable"] is True and p["dt_initial"] == 0.1 and p["dt_max"] == 1e99
    r = S.logged_run(p)
    # dt_initial = 0.1 on dx = 0.01 with |u| = 1 is c = 10 > cfl_max = 1: PyClaw rejects it and retries
    assert r["rejected"] == 1 and r["accepted"] == len(r["log"])
    assert all(dt < Fraction(1, 10) for dt, _ in r["log"])
    # the logged steps alone reach t_end (with the rejected 0.1 counted they would sum to 0.6)
    assert abs(sum(dt for dt, _ in r["log"]) - Fraction(1, 2)) < Fraction(1, 10**12)
    assert r["t"] == 0.5 and r["complete"] and r["missed_outputs"] == []


@pytest.mark.parametrize("budget,bound,status", [(3, "1", V.CERTIFIED), (3, "1/8", V.REFUTED),
                                                  (1, "1", V.NOT_CERTIFIED)])
def test_adaptive_attempt_exhaustion_qualifies_h7v(monkeypatch, budget, bound, status):
    # The real rejection consumes one attempt. Limit only the test solver's loop budget.
    bridge = S.pyclaw(False)

    class Limited(bridge["ClawSolver1D"]):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            self.max_steps = budget

    monkeypatch.setattr(S, "pyclaw", lambda exact: dict(bridge, ClawSolver1D=Limited))
    c = read_setup(FIX / "setup_variable_step.py")
    c["dt_max"] = {"status": "set", "value": 2.**-9, "line": 18}
    c["num_output_times"] = {"status": "set", "value": 1, "line": 19}
    p, why = S.step_log_params(c)
    assert not why
    run = S.logged_run(p)
    assert run["rejected"] == 1 and run["accepted"] == budget - 1
    assert run["log"] == [(Fraction(1, 512), Fraction(1))] * (budget - 1)
    assert not run["complete"] and run["t"] == (budget - 1) / 512
    scheme = {"hypotheses": [{"id": "H5", "status": V.CERTIFIED, "cfl_range": f"c <= {bound}"}]}
    r = V.per_step_row(scheme, c, "u^2/2")
    log = r["step_log"]
    assert r["status"] == status and not log["complete"]
    assert log["missed_outputs"] == [{"output": 1, "target": 0.5, "returned": run["t"]}]
    assert f"incomplete evolution at output 1 (target 0.5, returned {run['t']})" in r["reason"]
    assert "only logged accepted steps" in r["reason"]
    assert r["reason"].endswith(H7V_SCOPE)
    if budget == 1:
        assert "no accepted step logged" in r["reason"] and "per_step" not in r
    else:
        assert r["assurance"] == V.LOGGED and r["per_step"]["k_plus"] == "1/512"
    if status == V.REFUTED:
        assert r["witness"]["n"] == "0"


def test_arithmetic_is_fraction_only():
    with pytest.raises(TypeError):
        H.per_step_cfl([(0.005, Fraction(1))], Fraction(1, 100), Fraction(1), Fraction(1))
    with pytest.raises(TypeError):
        H.per_step_cfl([(Fraction(1, 200), Fraction(1))], 0.01, Fraction(1), Fraction(1))
    with pytest.raises(TypeError):
        H.per_step_cfl([(Fraction(1, 200), 1)], Fraction(1, 100), Fraction(1), Fraction(1))   # not even int
    p, _ = S.step_log_params(read_setup(FIX / "setup_fixed_step.py"))
    r = S.logged_run(p)
    assert type(r["dx"]) is Fraction and all(type(dt) is Fraction and type(s) is Fraction for dt, s in r["log"])
    out = H.per_step_cfl(r["log"], r["dx"], Fraction(1), Fraction(1))
    assert all(type(out[k]) is Fraction for k in ("k_minus", "k_plus", "max_c", "eps"))


def test_flux_speed_burgers_and_linear_only():
    burgers, why = H.flux_speed("u^2/2")
    assert why is None and burgers([Fraction(-3), Fraction(1, 2), Fraction(2)]) == 3
    assert burgers([Fraction(1, 3), Fraction(1, 2)]) == Fraction(1, 2)
    for text, a in (("u", 1), ("2*u", 2), ("-1/2*u", Fraction(1, 2))):
        speed, why = H.flux_speed(text)
        assert why is None and speed([Fraction(7)]) == a, text
    speed, why = H.flux_speed("u^3/3")
    assert speed is None and why.startswith("not decided")
    with pytest.raises(ValueError):
        S.logged_run({}, "u^3/3")


def test_c_mono_is_read_from_h5():
    rows = lambda h5: {"hypotheses": [h5]}
    ok = {"id": "H5", "status": V.CERTIFIED, "cfl_range": "lam > 0 and states with lam*|f'(u)| <= 1"}
    assert V.c_mono(rows(ok)) == (Fraction(1), None)
    assert V.c_mono(rows(dict(ok, cfl_range="lam*|f'(u)| <= 1/2"))) == (Fraction(1, 2), None)
    assert V.c_mono(rows(dict(ok, status=V.NOT_CERTIFIED)))[0] is None
    assert V.c_mono(rows(dict(ok, cfl_range="something else")))[0] is None
