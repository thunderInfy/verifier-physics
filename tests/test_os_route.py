"""The variable-step route: a PyClaw run of a Riemann problem with dt_variable = True, covered through Osher & Sanders
1983, Theorem 3 (physverify/solvers/clawpack.py os_route, physverify/spec/convergence.py with_os_route). The theorem is
cited and the reduction argued (research/milestone-burgers/VARIABLE_DT_STATEMENT.md); the tests are about the
conditions that are decided: one setup where all hold, and for each condition a setup or a log where it fails."""
import contextlib
import io
import json
from fractions import Fraction as Fr
from pathlib import Path

import pytest

from physverify.solvers import clawpack as K
from physverify.solvers import hypotheses as H
from physverify.solvers import pyclaw_step as S
from physverify.spec import convergence as V

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests/fixtures/clawpack"
VARIABLE = (FIX / "setup_variable_step.py").read_text()
DATA = "(xc<=0)*(-1.0) + (xc>0)*1.0"
LINK = "NOT COVERED: H7 not met (dt_variable=True)"


def report(path, *flags):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = V.main([str(ROOT / "specs/burgers.json"), "--scheme", "godunov", "--run", str(path), *flags])
    return code, buf.getvalue()


@pytest.fixture
def run(tmp_path):
    """The run-mode report of the variable fixture with some of its text replaced (each text must occur once)."""
    def go(*edits):
        text = VARIABLE
        for old, new in edits:
            assert text.count(old) == 1, old
            text = text.replace(old, new)
        path = tmp_path / "setup_edited.py"
        path.write_text(text)
        code, out = report(path, "--json")
        scheme, = json.loads(out)["schemes"]
        assert scheme["run"]["exit"] == code
        return scheme
    return go


def refused(scheme):
    """The route's reasons, after checking that the refusal left the link's result as it was."""
    r = scheme["run"]
    assert (r["verdict"], r["exit"]) == ("NOT COVERED", 1) and r["summary"].startswith("NOT COVERED: ")
    assert r["route"]["verdict"] == "REFUSED" and "text" not in r["route"] and "fixed_step" not in r
    return r["route"]["reasons"]


def solver_line(line):
    return "    solver.limiters = 0\n", f"    solver.limiters = 0\n    {line}\n"


# ------------------------------------------------------------------ covered

def test_the_variable_fixture_is_covered_through_os(run):
    s = run()
    r, rows = s["run"], {h["id"]: h for h in s["hypotheses"]}
    assert (r["verdict"], r["exit"]) == ("COVERED", 0) and r["route"]["verdict"] == "HOLDS"
    assert r["summary"].startswith("COVERED through [OS] Theorem 3 (Osher & Sanders, Math. Comp. 41 (1983), p. 331) (cited; argued: H10 ")
    for part in ("Convergence only, no rate", "Exact on this run's log", "at all 60 accepted steps",
                 "Assumed, the family: dx -> 0 with dt_max, cfl_desired and the output times fixed, and max_steps raised",
                 "Checked exactly: T * max|u0| / cfl_desired = ", "float rounding is not modelled"):
        assert part in r["summary"], part
    # condition (4.5) is a Lean theorem, so it is not in the argued part; the finer grids are
    argued, proved = r["summary"].split("argued: ", 1)[1].split("VARIABLE_DT_STATEMENT.md; ", 1)
    assert "(4.5)" not in argued and argued.count("the CFL bound holds on finer grids") == 1
    assert proved.startswith("that the CFL bound gives the theorem's condition (4.5) is proved in Lean, in real arithmetic)")
    # the fixed-step result stays beside it, and H7 stays a true statement about the fixed-step theorem
    assert (r["fixed_step"]["verdict"], r["fixed_step"]["exit"]) == ("NOT COVERED", 1)
    assert r["fixed_step"]["summary"].startswith(LINK)
    assert rows["H7"]["status"] == V.REFUTED
    n = r["route"]["numbers"]
    assert n["N"] == rows["H7v"]["step_log"]["accepted"] == 60 and n["constant_cells"] == [100, 100]
    assert Fr(n["max_c"]) <= 1 and Fr(n["max_c_star"]) <= 1
    assert Fr(n["family_width"]) == Fr(1, 2) / Fr(0.9) and n["family_room"] == "1"
    assert abs(Fr(n["sum_dt_minus_T"])) < Fr(1, 10**12)


def test_markdown_shows_both_results():
    code, out = report(FIX / "setup_variable_step.py")
    assert code == 0
    assert f"**Run (the solver link's summary, unchanged):** {LINK}" in out
    assert "**Run, variable-step route:** COVERED through [OS] Theorem 3" in out


def test_a_fixed_step_run_has_no_route():
    code, out = report(FIX / "setup_fixed_step.py", "--json")
    r = json.loads(out)["schemes"][0]["run"]
    assert code == 0 and "route" not in r and "fixed_step" not in r


# ------------------------------------------------------------------ refused, by setup

@pytest.mark.parametrize("outputs,why", [
    (1, "the run is not complete: output 1 (t = 0.5) returned at t = 0.0"),
    (10, "no accepted step logged (per-step CFL check not decided: the logged run raised Exception: Maximum number of timesteps")])
def test_run_stopped_short_by_max_steps(run, monkeypatch, outputs, why):
    # The reader refuses a setup that sets max_steps, so limit the solver's own budget to 3 attempts per output time.
    # One output: a rejected attempt uses one of them and PyClaw returns short without an error. Ten outputs: a
    # later interval without a rejection makes PyClaw raise.
    bridge = S.pyclaw(False)

    class Limited(bridge["ClawSolver1D"]):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            self.max_steps = 3

    monkeypatch.setattr(S, "pyclaw", lambda exact: dict(bridge, ClawSolver1D=Limited))
    got, = refused(run(("    claw.tfinal = 0.5\n", f"    claw.tfinal = 0.5\n    claw.num_output_times = {outputs}\n")))
    assert got.startswith(why)


def test_max_steps_in_the_setup_is_refused(run):
    # the reader does not follow this attribute, so even dt_variable is undecided: the route is not entered
    r = run(solver_line("solver.max_steps = 10"))["run"]
    assert (r["verdict"], r["exit"]) == ("UNDETERMINED", 3) and "route" not in r


def test_more_steps_than_constant_cells(run):
    # 8 cells, 4 on each side of the jump, and ten output times: at least ten steps. The family condition holds
    # (5/9 < 1), so only this grid's count refuses.
    s = run((",200,", ",8,"))
    why = refused(s)       # H10 rests on H11's certificate, so it falls with it
    assert [w.split(" ")[0] for w in why] == ["H11", "H10:"] and why[0].startswith("H11 not certified")
    assert s["run"]["route"]["numbers"]["constant_cells"] == [4, 4] and s["run"]["route"]["numbers"]["N"] >= 10


def test_shock_2_to_half_fails_the_count_and_the_family(run):
    s = run((DATA, "(xc<=0)*2.0 + (xc>0)*0.5"))
    why = refused(s)
    assert [w.split(" ")[0] for w in why] == ["H11", "H10:", "family"]
    assert "(about 1.11111) is not < 1" in why[-1]


def test_family_condition_at_equality_refuses_alone(run):
    # T * M / kappa = (1/2) * 1 / (1/2) = 1 = the distance. dx = 1/64; the first step has c = 1 and the others 1/2,
    # so N = 63 fits in the 64 constant cells: this grid is fine, a finer one need not be.
    edits = [(",200,", ",128,"), solver_line("solver.cfl_desired = 0.5\n    solver.dt_initial = 0.015625"),
             ("    claw.tfinal = 0.5\n", "    claw.tfinal = 0.5\n    claw.num_output_times = 1\n")]
    s = run(*edits)
    why, = refused(s)
    n = s["run"]["route"]["numbers"]
    assert why.startswith("family condition: T * max|u0| / cfl_desired = 1 (about 1) is not < 1")
    assert (n["N"], n["constant_cells"], n["family_width"], n["family_room"]) == (63, [64, 64], "1", "1")
    # the same setup with a wider domain on one side only is still refused, on both sides it is covered
    grid = "pyclaw.Dimension(-1.0,1.0,200,name='x')"
    one = (grid, "pyclaw.Dimension(-1.0,2.0,192,name='x')")
    both = (grid, "pyclaw.Dimension(-2.0,2.0,256,name='x')")
    assert len(refused(run(one, *edits[1:]))) == 1
    assert run(both, *edits[1:])["run"]["verdict"] == "COVERED"


@pytest.mark.parametrize("edit,words", [
    (("['efix'] = True", "['efix'] = False"), ["H9 not met", "efix=False"]),
    (("solver.order = 1", "solver.order = 2"), ["H8 not met: order=2"]),
    (("solver.bc_lower[0]=pyclaw.BC.extrap", "solver.bc_lower[0]=pyclaw.BC.periodic"), ["H11 not met", "bc_lower: periodic"]),
    ((DATA, "np.sin(xc)"), ["initial data"]),
    (solver_line("solver.cfl_max = 1.5"), ["cfl_max = 1.5 <= 1 fails"]),
    (solver_line("solver.step_source = hook"), ["step_source"]),
    (solver_line("solver.before_step = hook"), ["before_step"]),
    (("    state.problem_data", "    state.index_capa = 0\n    state.problem_data"), ["index_capa"]),
    ((DATA, "(xc<=0)*0.0 + (xc>0)*0.0"), ["max|u0| = 0"]),
], ids=["efix", "order2", "periodic", "sine", "cfl_max", "source", "before_step", "capacity", "zero"])
def test_a_setting_outside_the_argument_is_refused(run, edit, words):
    why = " | ".join(refused(run(edit)))
    for w in words:
        assert w in why, why


# ------------------------------------------------------------------ refused, by log (the reader takes only Riemann data)

@pytest.fixture(scope="module")
def config():
    return K.read_setup(FIX / "setup_variable_step.py")


def log(*steps, dx=Fr(1, 20), missed=()):
    return {"steps": [(str(dt), str(s)) for dt, s in steps], "dx": str(dx), "complete": not missed, "missed_outputs": list(missed)}


def pyclaw_number(u, ratio):
    """PyClaw's Courant number on a periodic row of cells: ratio * max |u_i + u_{i+1}|/2, the speed of burgers_1D_py."""
    return ratio * max(abs(a + b) / 2 for a, b in zip(u, u[1:] + u[:1], strict=True))


@pytest.mark.parametrize("u,p", [([0, 0, 1, 0, 0], 1), ([1, -1] * 3, 0)], ids=["isolated peak", "1/-1"])
def test_step_that_pyclaw_accepts_with_c_above_1(config, u, p):
    # General data: dt/dx = 2 passes PyClaw's test (p <= 1) while dt/dx * max|u| = 2.
    dt, dx, u = Fr(1, 10), Fr(1, 20), [Fr(x) for x in u]
    top = max(map(abs, u))
    assert pyclaw_number(u, dt / dx) == p <= 1 and dt / dx * top == 2
    r = K.os_route(config, log((dt, top), dx=dx), Fr(1))
    assert r["verdict"] == "REFUSED" and r["reasons"] == [
        "CFL: dt_n/dx * max|u^n| = 2 (about 2) > 1 at accepted step n = 0",
        "CFL: dt_n/dx * max|u0| = 2 (about 2) > 1 at accepted step n = 0"]


def test_cfl_is_exact_and_both_forms_count(config):
    ok = K.os_route(config, log((Fr(1, 20), 1)), Fr(1))
    assert ok["verdict"] == "HOLDS" and ok["numbers"]["max_c"] == "1"
    just = Fr(1, 20) + Fr(1, 10**40)
    assert K.os_route(config, log((just, 1)), Fr(1))["verdict"] == "REFUSED"
    # the speed has dropped to 1/2: c_n = 3/4 holds, the global bound the reduction needs does not
    why, = K.os_route(config, log((Fr(1, 20), 1), (Fr(3, 40), Fr(1, 2))), Fr(1))["reasons"]
    assert why == "CFL: dt_n/dx * max|u0| = 3/2 (about 1.5) > 1 at accepted step n = 1"
    # a smaller checked H5 bound is the cap
    assert K.os_route(config, log((Fr(1, 20), 1)), Fr(1, 2))["verdict"] == "REFUSED"


def test_missing_evidence_is_refused(config):
    assert K.os_route(config, log((Fr(1, 20), 1)), None)["reasons"] == ["no checked H5 bound"]
    for empty in (None, log()):
        assert K.os_route(config, empty, Fr(1))["reasons"] == ["no accepted step logged"]
    missed = [{"output": 10, "target": 0.5, "returned": 0.4999}]
    assert K.os_route(config, log((Fr(1, 20), 1), missed=missed), Fr(1))["reasons"] == [
        "the run is not complete: output 10 (t = 0.5) returned at t = 0.4999"]


def test_family_condition_is_strict_and_takes_the_nearer_end():
    f = lambda t, lo=-1, hi=1: H.family_condition(Fr(0), t, Fr(1), Fr(1, 2), Fr(lo), Fr(hi))
    assert f(Fr(1, 2)) == {"holds": False, "width": 1, "room": 1}
    assert f(Fr(1, 2) - Fr(1, 10**40))["holds"]
    assert not f(Fr(1, 2), lo=-5)["holds"] and not f(Fr(1, 2), hi=5)["holds"] and f(Fr(1, 2), -2, 2)["holds"]


@pytest.mark.parametrize("row,status", [("H2", V.NOT_CERTIFIED), ("H3", V.NOT_CERTIFIED), ("H4", V.REFUTED)])
def test_the_spec_rows_are_needed(config, row, status):
    """H2-H4 must hold as for the fixed step; H5 comes through the checked bound and its issue."""
    rows = [{"id": h, "status": V.CERTIFIED} for h in ("H2", "H3", "H4", "H5")] + [
        {"id": "H7v", "status": V.CERTIFIED, "step_log": log((Fr(1, 20), 1))}]
    old = {"summary": "x", "verdict": "NOT COVERED", "exit": 1}
    res = {"config": config, "summary": {"not met": {"H7": ["dt_variable=True"]}, "not decided": {}}}
    scheme = {"hypotheses": rows, "run": old}
    good = ((Fr(1), None), None)
    assert V.with_os_route(scheme, res, good)["run"]["verdict"] == "COVERED"
    bad = dict(scheme, hypotheses=[dict(r, status=status) if r["id"] == row else r for r in rows])
    out = V.with_os_route(bad, res, good)["run"]
    assert out["route"]["reasons"] == [f"{row} is {status}"] and {k: out[k] for k in old} == old
    out = V.with_os_route(scheme, res, ((Fr(1), None), "the spec's bound is stale"))["run"]
    assert out["route"]["reasons"] == ["the spec's bound is stale"] and out["verdict"] == "NOT COVERED"
