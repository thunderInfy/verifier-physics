"""The order-2 link (physverify/solvers/order2.py): the spec an order-2 setup's limiter and efix select, the exact
check that PyClaw's step is that spec's update, the Harten certificate, and the rows of the two order-2 fixtures
and of setup_default_order.py (order unset: PyClaw's 2, efix on)."""
from __future__ import annotations

import math
import random
from fractions import Fraction as Fr
from pathlib import Path

import pytest

import test_order2_spec_fidelity as F
from physverify.solvers import clawpack as K
from physverify.solvers import order2 as O
from physverify.solvers import pyclaw_step as S

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures" / "clawpack"
REQUIRED = K.spec_binding(ROOT / "specs" / "burgers.json")[0]
MINMOD = {"name": "clawpack.pyclaw.limiters.tvd.minmod"}


def config(name="setup_order2_minmod_expansion.py", **fields):
    """read_setup of a fixture with fields replaced (a value: set at line 18; None: unset)."""
    c = K.read_setup(FIX / name)
    for k, v in fields.items():
        if v is None:
            c.pop(k, None)
        else:
            c[k] = {"status": "set", "value": v, "line": 18}
    return c


@pytest.mark.parametrize("lim,efix,spec", [
    (1, False, "burgers-wave-propagation-minmod-roe"), (MINMOD, False, "burgers-wave-propagation-minmod-roe"),
    (None, False, "burgers-wave-propagation-minmod-roe"), (4, False, "burgers-wave-propagation-mc-roe"),
    ({"name": "clawpack.pyclaw.limiters.tvd.MC"}, False, "burgers-wave-propagation-mc-roe"),
    (0, False, "broken-burgers-wave-propagation-unlimited-roe-tvd"),
    (1, True, "burgers-wave-propagation-minmod"), ([4], True, "burgers-wave-propagation-mc"),
    (0, True, "broken-burgers-wave-propagation-unlimited-tvd")])
def test_selection_table(lim, efix, spec):
    s = O.select(config(limiters=lim, efix=efix))
    assert s["verdict"] == "PASS" and s["spec"] == spec and s["efix"] is efix


@pytest.mark.parametrize("fields,why", [
    ({"limiters": 2}, "no wave-propagation spec for limiter 2"),          # superbee
    ({"limiters": {"name": "clawpack.pyclaw.limiters.tvd.vanleer"}}, "no wave-propagation spec for limiter 3"),
    ({"limiters": 7}, "needs 0 or one of tvd.py's named limiters"),
    ({"limiters": [1, 4]}, "needs 0 or one of tvd.py's named limiters"),
    ({"limiters": {"name": "mylimiter"}}, "needs 0 or one of tvd.py's named limiters"),
    ({"efix": None}, "efix: unset"),
    ({"efix": {"name": "fix"}}, "efix: set to the name fix")])
def test_selection_unresolved_never_guesses(fields, why):
    s = O.select(config(**fields))
    assert s["verdict"] == "UNRESOLVED" and why in s["why"] and "spec" not in s


def test_selection_uses_the_vendored_limiter_numbers():
    """The vendored tvd.py says minmod = 1 and MC = 4, and the selection reads those numbers (pyclaw_defaults)."""
    lines = (ROOT / "physverify/solvers/vendor/clawpack/pyclaw/limiters/tvd.py").read_text().splitlines()
    assert "minmod = 1" in lines and "MC = 4" in lines
    assert K.pyclaw_defaults()["tvd"]["minmod"] == 1 and K.pyclaw_defaults()["tvd"]["MC"] == 4
    assert O._names() == {1: "minmod", 4: "MC", 0: 0}


def test_cases_are_the_fidelity_tests():
    assert O.cases() == F.CASES and len(O.cases()) == 3597


@pytest.mark.parametrize("lim,number", [("minmod", 1), ("MC", 4), (0, 0)])
def test_harten_form_is_the_vendored_step(lim, number):
    """v_i = u_i + C_i Delta_i - D_{i-1} Delta_{i-1} with SCOPE.md's coefficients equals PyClaw's own exact step
    (efix off, BC.extrap), on random data with repeated cells and at several Courant numbers."""
    rng = random.Random(5)
    for trial in range(25):
        n = rng.randint(3, 9)
        u = [Fr(rng.randint(-6, 6), rng.randint(1, 4)) for _ in range(n)]
        if trial % 3 == 0:
            u[rng.randrange(n)] = u[0]
        lam = Fr(rng.randint(1, 10), 10) / max(1, max(abs(x) for x in u))
        assert O.harten(u, lam, O.PHI[lim])[2] == O.exact_step(u, lam, number, False), (u, lam)


def test_certificate_names_the_failing_step():
    flat = [Fr(0)] * 3
    ok = O.certificate([flat, [Fr(-1), Fr(-1), Fr(1)]], [Fr(1, 2)] * 2, O.PHI["minmod"])
    assert ok["holds"] and ok["fails"] == [] and ok["steps"] == 2
    # phi = 1: (2, -2, 1) at dt/dx = 2/5 fails the certificate (D < 0) but its TV does not rise: not covered
    c = O.certificate([flat, [Fr(2), Fr(-2), Fr(1)]], [Fr(1, 2), Fr(2, 5)], O.PHI[0])
    assert not c["holds"] and c["tv_rises"] is None
    assert (c["fails"][0]["step"], c["fails"][0]["interface"], c["fails"][0]["D"]) == (2, 1, Fr(-2, 25))
    # phi = 1: (1, 0, 0, 0) at 1/20 (the efix-on twin's witness state, here with extrap ends): TV 1 -> 3239/3200
    c = O.certificate([flat, [Fr(1), Fr(0), Fr(0), Fr(0)]], [Fr(1, 2), Fr(1, 20)], O.PHI[0])
    assert c["tv_rises"] == {"step": 2, "TV(u^n)": 1, "TV(u^{n+1})": Fr(3239, 3200), "lam": Fr(1, 20)}
    # minmod past its threshold: (0, 0, -1, -2, -2) at dt/dx = 1 (Courant 3/2 at one face) raises TV 2 -> 13/4
    c = O.certificate([[Fr(0), Fr(0), Fr(-1), Fr(-2), Fr(-2)]], [Fr(1)], O.PHI["minmod"])
    assert c["tv_rises"]["TV(u^{n+1})"] == Fr(13, 4)


def test_step_check_refutes_a_wrong_pairing():
    """The step check is not vacuous: PyClaw's MC step against the minmod spec differs on some case."""
    sel = {"spec": "burgers-wave-propagation-minmod-roe", "number": 4, "efix": False}
    r = O.step_matches(sel, None)
    assert r["verdict"] == "REFUTED" and "lam = 1/4" in r["text"]


def test_logged_run_keeps_the_cells():
    p, why = S.step_log_params(config(), order=2)
    assert not why
    r, k = S.logged_run(p), S.logged_run(p, keep_cells=True)
    assert r["log"] == k["log"] and "cells" not in r
    assert k["complete"] and not k["missed_outputs"] and k["t"] == 0.15625
    assert {dt / k["dx"] for dt, _ in k["log"]} == {Fr(1, 2)}
    assert len(k["cells"]) == k["accepted"] == 40 and len(k["final"]) == 256
    assert k["cells"][0] == [Fr(-1)] * 128 + [Fr(1)] * 128


def by_row(rows):
    return {r["row"]: r for r in rows}


def test_rows_expansion_fixture():
    """Order 2, efix off, minmod, Riemann (-1, 1), fixed dt (dt/dx = 1/2, 40 steps)."""
    res = K.link(FIX / "setup_order2_minmod_expansion.py", REQUIRED)
    r = by_row(res["order2"])
    assert {k: v["verdict"] for k, v in r.items()} == {
        "spec selection": "PASS", "PyClaw's step is the spec's update": "PASS", "TVD": "COVERED",
        "boundary": "COVERED (argued)", "weak-solution limit": "CITED", "entropy": "NOT COVERED",
        "float64 note": "EMPIRICAL"}
    assert r["spec selection"]["spec"] == "burgers-wave-propagation-minmod-roe"
    assert r["TVD"]["certificate"] == {"holds": True, "steps": 40, "failing steps": 0}
    assert "Thm 12.3 p.251" in r["weak-solution limit"]["text"] and "fixed dt/dx = 1/2 only" in \
        r["weak-solution limit"]["text"]
    assert "Thm 6.1 p.116" in r["boundary"]["text"]
    assert "decides nothing" in r["float64 note"]["text"]


def test_rows_riemann_m1_2_fixture():
    """(-1, 2) at dt/dx = 1/3: the same rows; the float64 note shows minmod's stuck jump (SCOPE.md section 5)."""
    r = by_row(O.rows(K.read_setup(FIX / "setup_order2_minmod_riemann_m1_2.py")))
    assert [x["verdict"] for x in r.values()] == ["PASS", "PASS", "COVERED", "COVERED (argued)", "CITED",
                                                   "NOT COVERED", "EMPIRICAL"]
    assert "the run's own dt/dx = 1/3" in r["PyClaw's step is the spec's update"]["text"]
    assert r["TVD"]["certificate"]["steps"] == 60
    assert "-0.820729, 0.82073" in r["float64 note"]["text"]


def test_rows_default_order_efix_on():
    """setup_default_order.py: order unset (PyClaw's 2), limiter unset (minmod), efix True."""
    res = K.link(FIX / "setup_default_order.py", REQUIRED)
    r = by_row(res["order2"])
    assert r["spec selection"]["spec"] == "burgers-wave-propagation-minmod"
    assert r["PyClaw's step is the spec's update"]["verdict"] == "PASS"
    assert (r["TVD"]["verdict"], r["weak-solution limit"]["verdict"], r["entropy"]["verdict"]) == \
        ("NOT COVERED",) * 3
    assert "efix on is not scoped" in r["TVD"]["text"] and "float64 note" not in r and "boundary" not in r


def test_rows_unlimited_efix_off_shows_the_refuted_claim():
    """Limiter 0, efix off at order 2: the broken Roe spec, its REFUTED TVD claim with the checker's witness, and
    no weak-solution citation (phi = 1 is not TVD)."""
    r = by_row(O.rows(config("setup_fixed_step_no_efix.py", order=2)))
    assert r["spec selection"]["spec"] == "broken-burgers-wave-propagation-unlimited-roe-tvd"
    claim = r["selected spec's TVD claim"]
    assert claim["verdict"] == "REFUTED" and claim["witness"]["TV(u^{n+1})"] == "9"
    assert r["weak-solution limit"]["verdict"] == "NOT COVERED" and "phi = 1" in r["weak-solution limit"]["text"]


def test_order1_link_has_no_order2_rows():
    assert "order2" not in K.link(FIX / "setup_fixed_step.py", REQUIRED)


@pytest.mark.parametrize("fields", [{}, {"tfinal": 0.0078125, "num_output_times": 1}])
def test_variable_dt_is_not_covered(fields):
    c = config(dt_variable=True, **fields)
    _, run, _ = O._logged(c)
    ratios = [dt / run["dx"] for dt, _ in run["log"]]
    assert run["complete"]
    if fields:
        assert ratios == [Fr(1, 2)] * 2
    else:
        assert len(set(ratios)) > 1
    r = by_row(O.rows(c))
    assert r["weak-solution limit"]["verdict"] == "NOT COVERED"
    assert "dt_variable at order 2" in r["weak-solution limit"]["text"]


def test_clipped_fixed_step_certifies_only_the_logged_steps():
    c = config(tfinal=0.00781249999, num_output_times=1)
    p, run, _ = O._logged(c)
    assert not p["dt_variable"] and not run["complete"] and run["t"] == 0.00781249998
    ratios = [dt / run["dx"] for dt, _ in run["log"]]
    assert ratios == [Fr(1, 2), Fr(4503599615841281, 9007199254740992)]
    rows = O.rows(c)
    r = by_row(rows)
    assert r["TVD"]["verdict"] == "COVERED" and r["TVD"]["certificate"]["steps"] == 2
    assert "incomplete evolution" in O.summary(rows)
    assert "logged accepted steps only" in r["boundary"]["text"] and "float64 note" not in r
    weak = r["weak-solution limit"]
    assert weak["verdict"] == "NOT COVERED" and "nonconstant logged dt/dx" in weak["text"]
    assert str(ratios[1]) in weak["text"]
    for row in (r["TVD"], weak):
        assert "target 0.00781249999, returned 0.00781249998" in row["text"]


def test_fixed_configuration_hits_every_target_with_unequal_ratios():
    c = config(tfinal=0.01, dt_initial=0.01 / 3, num_output_times=3)
    p, run, _ = O._logged(c)
    assert not p["dt_variable"] and run["complete"] and run["t"] == 0.01
    a, b, last = [dt / run["dx"] for dt, _ in run["log"]]
    assert a == b and a - last == Fr(1, 2**54)
    r = by_row(O.rows(c))
    assert r["TVD"]["verdict"] == "COVERED"
    weak = r["weak-solution limit"]
    assert weak["verdict"] == "NOT COVERED" and "nonconstant logged dt/dx" in weak["text"]
    assert "incomplete" not in weak["text"]


@pytest.mark.parametrize("outputs", [1, 2])
def test_one_ulp_miss_counts_even_if_the_next_output_is_reached(outputs):
    target = math.nextafter(0.00390625, math.inf)
    c = config(tfinal=outputs * target, num_output_times=outputs)
    _, run, _ = O._logged(c)
    assert not run["complete"]
    assert run["missed_outputs"] == [{"output": 1, "target": target, "returned": 0.00390625}]
    if outputs == 1:
        assert [dt / run["dx"] for dt, _ in run["log"]] == [Fr(1, 2)]
    else:
        assert run["t"] == 2 * target
    weak = by_row(O.rows(c))["weak-solution limit"]
    assert weak["verdict"] == "NOT COVERED" and "incomplete evolution at output 1" in weak["text"]


def test_no_accepted_steps_give_no_certificate_or_final_note(monkeypatch):
    with pytest.raises(ValueError, match="no accepted steps"):
        O.certificate([], [], O.PHI["minmod"])
    empty = dict(log=[], cells=[], accepted=0, complete=True)
    monkeypatch.setattr(S, "logged_run", lambda p, keep_cells: empty)
    r = by_row(O.rows(config()))
    for name in ("TVD", "weak-solution limit"):
        assert r[name]["verdict"] == "UNDETERMINED" and "no accepted steps" in r[name]["text"]
    assert "certificate" not in r["TVD"] and "boundary" not in r and "float64 note" not in r


@pytest.mark.parametrize("ratio", [Fr(0), Fr(-1, 2)])
def test_fixed_ratio_must_be_positive(ratio):
    c = config()
    p, run, _ = O._logged(c)
    weak = O._weak(O.select(c), p, run, None, [ratio] * run["accepted"], {"certificate": {"holds": True}})
    assert weak["verdict"] == "NOT COVERED" and "strictly positive" in weak["text"]
