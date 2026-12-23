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
SHOCK = DATA, "(xc<=0)*1.0 + (xc>0)*(-1.0)"        # a > 0 > b: only the step count can decide the ends
BOOK = FIX / "riemann_book_burgers_setup.py"        # the notebook's setup(q_l, q_r, N=500, efix=False)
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
                 "Ends of the window: by the step count (H11)", "1e-14*t to land on an output time does no harm here (argued)",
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
    # (5/9 < 1), so only this grid's count refuses, and the signs 1 | -1 do not help.
    s = run((",200,", ",8,"), SHOCK)
    why = refused(s)       # H10 rests on H11's certificate, so it falls with it
    assert [w.split(" ")[0] for w in why] == ["H11", "H10:", "end"] and why[0].startswith("H11 not certified")
    assert why[-1] == "end signs: a = 1 > 0 > b = -1: neither a <= 0 nor b >= 0"
    assert s["run"]["route"]["numbers"]["constant_cells"] == [4, 4] and s["run"]["route"]["numbers"]["N"] >= 10
    # the data -1 | 1 on the same grid need no count
    r = run((",200,", ",8,"))["run"]
    assert r["verdict"] == "COVERED" and r["route"]["ends"] == "end signs"


def test_shock_where_count_and_family_fail(run):
    why = refused(run((DATA, "(xc<=0)*2.0 + (xc>0)*(-0.5)")))
    assert [w.split(" ")[0] for w in why] == ["H11", "H10:", "family", "end"]
    assert "(about 1.11111) is not < 1" in why[-2]
    r = run((DATA, "(xc<=0)*2.0 + (xc>0)*0.5"))["run"]      # b >= 0: the signs decide the ends
    assert r["verdict"] == "COVERED" and r["route"]["ends"] == "end signs"


def test_family_condition_at_equality_refuses_alone(run):
    # T * M / kappa = (1/2) * 1 / (1/2) = 1 = the distance. dx = 1/64; the first step has c = 1 and the others 1/2,
    # so N = 63 fits in the 64 constant cells: this grid is fine, a finer one need not be.
    edits = [(",200,", ",128,"), SHOCK, solver_line("solver.cfl_desired = 0.5\n    solver.dt_initial = 0.015625"),
             ("    claw.tfinal = 0.5\n", "    claw.tfinal = 0.5\n    claw.num_output_times = 1\n")]
    s = run(*edits)
    why, signs = refused(s)
    assert signs.startswith("end signs: a = 1 > 0 > b = -1")
    n = s["run"]["route"]["numbers"]
    assert why.startswith("family condition: T * max|u0| / cfl_desired = 1 (about 1) is not < 1")
    assert (n["N"], n["constant_cells"], n["family_width"], n["family_room"]) == (63, [64, 64], "1", "1")
    # the same setup with a wider domain on one side only is still refused, on both sides it is covered
    grid = "pyclaw.Dimension(-1.0,1.0,200,name='x')"
    one = (grid, "pyclaw.Dimension(-1.0,2.0,192,name='x')")
    both = (grid, "pyclaw.Dimension(-2.0,2.0,256,name='x')")
    assert len(refused(run(one, *edits[1:]))) == 2
    r = run(both, *edits[1:])["run"]
    assert r["verdict"] == "COVERED" and r["route"]["ends"] == "step count"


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


# ------------------------------------------------------------------ the notebook's runs: ends by the signs of the data

def book(a, b, *more, n="200", efix="True"):
    """The notebook's setup called with q_l = a, q_r = b, as the command line does: (exit code, run, row H7)."""
    args = {"q_l": a, "q_r": b, "N": n, "efix": efix}
    code, out = report(BOOK, "--json", *(f"--arg={k}={v}" for k, v in args.items() if v is not None), *more)
    rep = json.loads(out)
    scheme, = rep["schemes"]
    return code, scheme["run"], next(h for h in scheme["hypotheses"] if h["id"] == "H7"), rep["run"]


@pytest.mark.parametrize("a,b,sign,top", [("2", "1", "b = 1 >= 0", 0.9), ("1", "2", "b = 2 >= 0", 0.918905),
                                          ("-1", "2", "a = -1 <= 0", 0.919493)])
def test_the_notebook_runs_are_covered_by_the_signs(a, b, sign, top):
    code, r, h7, _ = book(a, b)
    route, text = r["route"], r["summary"]
    assert (code, r["verdict"], route["verdict"], route["ends"]) == (0, "COVERED", "HOLDS", "end signs")
    assert h7["status"] == V.REFUTED and r["fixed_step"]["summary"].startswith(LINK) and "VERIFIED" not in text
    for part in (f"by the signs of the data ({sign}), not by the step count", "in L1 on the window [-1, 1], at every t <= T = 1/2; no rate",
                 "the family of runs as dx -> 0", "max_steps raised with the grid", "at all 120 accepted steps", "(cited; argued: H10 ",
                 "float rounding is not modelled"):
        assert part in text, part
    assert abs(float(Fr(route["numbers"]["max_c_star"])) - top) < 1e-5
    if Fr(a) < Fr(b):
        assert "was read from this log, not derived" in text and "Assumed too: the step control without PyClaw's lengthening" in text
        assert Fr(route["numbers"]["rarefaction_width"]) == Fr(1, 2) * 2 * (1 + Fr(0.9)) / 2 < Fr(route["numbers"]["rarefaction_room"]) == 1
    else:
        assert "for a shock it also holds on every grid (argued)" in text and "does no harm here (argued)" in text


def test_without_the_fix_only_data_of_one_sign():
    for a, b in (("2", "1"), ("1", "2")):
        code, r, _, _ = book(a, b, efix=None)
        assert code == 0 and "efix=False gives the same run as efix=True" in r["summary"]
        assert r["fixed_step"]["summary"].count("efix=False") == 1      # the link's H9 answer is still shown
    code, r, _, _ = book("-1", "2", efix=None)
    why = " | ".join(r["route"]["reasons"])
    assert (code, r["verdict"]) == (1, "NOT COVERED") and "H9 not met" in why and "efix=False: the flux is not Godunov's" in why


def test_arguments_are_named_and_never_guessed(monkeypatch, capsys):
    told = {x["name"]: x for x in book("2", "1", efix=None)[3]["arguments"]}
    assert told["q_l"] == {"name": "q_l", "source": "given by the caller", "value": 2}
    assert told["efix"] == {"name": "efix", "source": "default of setup(), not given", "value": False}
    _, out = report(BOOK, "--arg", "q_l=2", "--arg", "q_r=1", "--arg", "N=200")
    assert "- q_l = 2: given by the caller\n" in out and "- efix = False: default of setup(), not given\n" in out
    code, r, _, run_ = book("2", None)
    assert code != 0 and r["verdict"] != "COVERED"
    assert next(x for x in run_["arguments"] if x["name"] == "q_r")["source"] == "no value given"
    config = K.read_setup(BOOK, args={"q_l": 2})
    assert config["q0"]["status"] == "UNRESOLVED" and "arguments" not in K.read_setup(BOOK)
    for bad in ("nope=1", "q_l=x", "q_l", "q_l=1e999", "q_l=[1]", "q_l=1+2j"):
        with pytest.raises(SystemExit) as stop:
            report(BOOK, "--arg", bad)
        assert stop.value.code == 2
        with pytest.raises(SystemExit) as stop:
            K.main([str(BOOK), "--spec", str(ROOT / "specs/burgers.json"), "--arg", bad])
        assert stop.value.code == 2
    with pytest.raises(K.SetupArgumentError, match="given twice"):
        K.parse_arguments(["N=1", "N=2"])


def test_a_parameter_that_is_bound_again_or_decorated_has_no_value(tmp_path):
    text = BOOK.read_text()
    path = tmp_path / "setup.py"
    args = {"q_l": 2, "q_r": 1, "N": 200, "efix": True}
    path.write_text(text)
    assert K.read_setup(path, args=args)["q0"]["status"] == "set"
    head = "def setup(q_l, q_r, N=500, efix=False):\n"
    assert text.count(head) == 1
    for new in (head + "    q_l = q_l + 1\n", "import functools\n@functools.cache\n" + head):
        path.write_text(text.replace(head, new))
        config = K.read_setup(path, args=args)
        assert config["q0"]["status"] == "UNRESOLVED" and "why" in config["arguments"][0]


def test_the_sign_conditions_exactly():
    f = lambda a, b, t=Fr(1, 2), k=Fr(9, 10), lo=-1, hi=1: H.end_signs(a, b, Fr(0), t, k, Fr(lo), Fr(hi))
    for a, b in ((2, 1), (1, 2), (-1, 2), (0, 1), (-1, 0), (-2, -1), (1, 0), (0, -1)):
        assert f(a, b)["holds"], (a, b)
    assert not f(3, -1)["holds"] and not f(1, 1)["holds"]
    assert f(2, 1, t=Fr(100), k=Fr(1))["holds"]                         # a shock needs neither (R) nor kappa < 1
    assert not f(1, 2, t=Fr(1, 100), k=Fr(1))["holds"]                 # a rarefaction needs kappa < 1
    edge = Fr(1) / (2 * Fr(19, 20))                                     # T * 2 * (1 + 9/10)/2 = 1 = the distance
    assert f(1, 2, t=edge)["width"] == 1 and not f(1, 2, t=edge)["holds"] and f(1, 2, t=edge - Fr(1, 10**40))["holds"]
    # the end is the one the fastest state runs to; with |a| = |b| the larger distance counts
    assert not f(1, 2, t=edge, lo=-5)["holds"] and f(1, 2, t=edge, hi=2)["holds"] and f(-2, -1, t=edge, lo=-2)["holds"]
    assert f(-2, 2, t=edge, lo=-2)["side"] == "left" and f(-2, 2, t=edge, lo=-2)["holds"]


def edited(config, a, b, t="0.5", kappa=0.9, lower=-1, upper=1):
    """The fixture's config with other data, end time, cfl_desired and window (200 cells)."""
    out = dict(config)
    out["q0"] = dict(config["q0"], value=dict(config["q0"]["value"], left=Fr(a), right=Fr(b), max_abs=Fr(max(abs(a), abs(b)))))
    out["grid"] = dict(config["grid"], value=dict(config["grid"]["value"], lower=Fr(lower), upper=Fr(upper)))
    return out | {"tfinal": dict(config["tfinal"], value=float(t)), "cfl_desired": {"status": "set", "value": kappa, "line": 0}}


def test_the_sign_way_in_the_route(config):
    # 101 steps against 100 constant cells: the count fails, so the ends rest on the signs
    go = lambda a, b, dt=Fr(1, 1000), **k: K.os_route(edited(config, a, b, **k), log(*[(dt, max(abs(a), abs(b)))] * 101, dx=Fr(1, 100)), Fr(1))
    ok = go(1, 2)
    assert (ok["verdict"], ok["ends"]) == ("HOLDS", "end signs")
    why = go(3, -1, t=1)["reasons"]
    assert why[-1].startswith("end signs: a = 3 > 0 > b = -1")
    assert "needs cfl_desired < 1" in go(1, 2, kappa=1.0)["reasons"][-1]
    assert go(2, 1, kappa=1.0)["ends"] == "end signs"
    # kappa = 1/2: T * 2 * 3/4 = 3/4 is the distance to the right end, exactly
    why = go(1, 2, kappa=0.5, lower=-1.25, upper=0.75)["reasons"][-1]
    assert "= 3/4 (about 0.75) < 3/4, the distance from the jump to the right end" in why
    assert go(1, 2, kappa=0.5, lower=-1, upper=1)["verdict"] == "HOLDS"
    # one logged step with dt/dx * M = 1 + 1e-40 is refused, and named
    steps = [(Fr(1, 1000), 2)] * 101
    steps[7] = (Fr(1, 200) + Fr(1, 10**42), 1)
    why, = K.os_route(edited(config, 1, 2), log(*steps, dx=Fr(1, 100)), Fr(1))["reasons"]
    assert why.startswith("CFL: dt_n/dx * max|u0| = ") and why.endswith("> 1 at accepted step n = 7")
    # periodic ends are not decided by signs
    periodic = edited(config, 1, 2)
    periodic["bc_lower"] = periodic["bc_lower"] | {"value": {"name": "clawpack.pyclaw.BC.periodic"}}
    why = " | ".join(K.os_route(periodic, log(*steps[:7], dx=Fr(1, 100)), Fr(1))["reasons"])
    assert "bc_lower" in why and "periodic" in why
