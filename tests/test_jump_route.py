"""Our bound for one jump: a PyClaw run of a | b, with variable or fixed steps, covered with an L1 error bound by
Statement N of research/milestone-burgers/NOTEBOOK_RUNS_STATEMENT.md (physverify/solvers/clawpack.py jump_route,
physverify/spec/convergence.py with_jump_route). The bound is proved in Lean (JumpRun.lean); the tests are about
what the code decides: setups and logs where all conditions hold, and for each condition one where it fails."""
import contextlib
import io
import json
import math
from fractions import Fraction as Fr
from pathlib import Path

import pytest

from physverify.solvers import clawpack as K
from physverify.solvers import pyclaw_step as S
from physverify.spec import convergence as V

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests/fixtures/clawpack"
VARIABLE = (FIX / "setup_variable_step.py").read_text()
DATA = "(xc<=0)*(-1.0) + (xc>0)*1.0"
SHOCK = DATA, "(xc<=0)*1.0 + (xc>0)*(-1.0)"        # a > 0 > b: outside Statement N
BOOK = FIX / "riemann_book_burgers_setup.py"        # the notebook's setup(q_l, q_r, N=500, efix=False)
LINK = "NOT COVERED: H7 not met (dt_variable=True)"
OUTSIDE = "a > 0 > b is outside our statement. This is a limit of our proof, not a finding against the run"
GODUNOV = {"check": "implied flux", "verdict": "PASS"}       # the link's line that the flux is Godunov's


def report(path, *flags, spec=ROOT / "specs/burgers.json"):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = V.main([str(spec), "--scheme", "godunov", "--run", str(path), *flags])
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


def is_tight_upper_bound(bound, a, b, tau, dx):
    """|a-b| (sqrt(M tau dx) + 1.5 dx) <= bound, and by little: compared through squares, without rounding a root."""
    a, b = Fr(a), Fr(b)
    rest, square = abs(a - b) * Fr(3, 2) * dx, (a - b) ** 2 * max(abs(a), abs(b)) * tau * dx
    return bound >= rest and square <= (bound - rest) ** 2 <= square + Fr(1, 10**12)


def solver_line(line):
    return "    solver.limiters = 0\n", f"    solver.limiters = 0\n    {line}\n"


# ------------------------------------------------------------------ covered

def test_the_variable_fixture_is_covered_with_a_bound(run):
    s = run()
    r, rows = s["run"], {h["id"]: h for h in s["hypotheses"]}
    route, n = r["route"], r["route"]["numbers"]
    assert (r["verdict"], r["exit"], r["reached_T"], route["verdict"]) == ("COVERED", 0, True, "HOLDS")
    assert r["summary"].startswith("COVERED up to t = 1/2 by our bound for one jump (Statement N, research/milestone-burgers/")
    for part in ("At every t <= 1/2, the scheme's L1 error on the window [-1, 1] is at most 0.1715. That is |a-b| (sqrt(M t dx) "
                 "+ 1.5 dx) at t = 1/2, rounded up, with a = -1, b = 1, M = max(|a|, |b|) = 1, dx = 0.01",
                 "not a measured error of the floating-point run", "we print the number and do not judge it",
                 "Proved in Lean, in real arithmetic: the bound for PyClaw's step as we transcribed it, for steps with a Courant "
                 "number of at most 1 (accepted steps, if cfl_max <= 1), with the jump anywhere in its cell",
                 "Read and tested, not proved: the transcription matches PyClaw's source (5,120 exact cases, 0 differences, on a "
                 "stand-in for NumPy arrays)",
                 "Cited: the fan is the entropy solution",
                 "Checked exactly on this log: dt_n/dx * max|u^n| <= 1 at all 60 accepted steps (largest about 0.9)",
                 "by the rounding of PyClaw's clock", "The same formula, with that grid's dx, holds for any other run of the same data "
                 "that meets the same conditions, up to the time that run reaches. Those runs were not checked"):
        assert part in r["summary"], part
    assert "VERIFIED" not in r["summary"] and "Nothing is claimed after" not in r["summary"] and "rgued" not in r["summary"]
    # the fixed-step result stays beside it, and H7 stays a true statement about the fixed-step theorem
    assert (r["fixed_step"]["verdict"], r["fixed_step"]["exit"]) == ("NOT COVERED", 1)
    assert r["fixed_step"]["summary"].startswith(LINK)
    assert rows["H7"]["status"] == V.REFUTED
    # every number comes from the log and the setup, and the printed bound is not below the exact one
    steps = rows["H7v"]["step_log"]
    tau = sum(Fr(d) for d, _ in steps["steps"])
    assert n["N"] == steps["accepted"] == 60 and Fr(route["tau"]) == Fr(r["covered_to"]) == tau
    assert abs(Fr(n["sum_dt_minus_T"])) < Fr(1, 10**12) and Fr(n["max_c"]) <= 1 and n["gap"] == "0"
    assert is_tight_upper_bound(Fr(n["bound"]), -1, 1, tau, Fr(steps["dx"])) and Fr(n["bound"]) <= Fr(n["bound_printed"])


def test_markdown_shows_both_results():
    code, out = report(FIX / "setup_variable_step.py")
    assert code == 0
    cited = f"**Run, the cited theorem (the solver link's summary, unchanged):** {LINK}"
    assert 0 < out.index("**Run, our bound for one jump:** COVERED up to t = 1/2 by our bound for one jump") < out.index(cited)


def test_the_printed_bound_is_never_below_the_exact_one():
    for k in range(1, 400):
        x = Fr(k * k + 1, 7 * k + 3)
        assert x <= Fr(K.rounded(x)) <= x * (1 + Fr(1, 500)) and Fr(K.rounded(x, 6, K.decimal.ROUND_FLOOR)) <= x
        args = Fr(k, 7), Fr(-3, k), Fr(k, 11), Fr(1, 3 * k)
        b = K.jump_bound(*args)
        assert is_tight_upper_bound(b, *args) and b <= Fr(K.rounded(b))
    assert K.rounded(Fr(115, 1000)) == "0.115" and K.rounded(Fr(115, 1000) + Fr(1, 10**30)) == "0.1151"
    assert K.jump_bound(1, 2, Fr(1, 8), Fr(1)) == 2        # sqrt(2/8) = 1/2: an exact root is not rounded
    assert K.jump_bound(Fr(1), Fr(1), Fr(1), Fr(1)) == 0


def test_a_fixed_step_run_has_our_bound_first_and_the_cited_theorem_beside_it():
    code, out = report(FIX / "setup_fixed_step.py", "--json")
    s, = json.loads(out)["schemes"]
    r, rows = s["run"], {h["id"]: h for h in s["hypotheses"]}
    route, linked = r["route"], K.link(FIX / "setup_fixed_step.py", *K.spec_binding(ROOT / "specs/burgers.json")[:1])["summary"]
    # verdict, exit and summary are the cited theorem's, as the link gives them, with H10 argued there
    assert (code, r["verdict"], r["exit"], r["summary"]) == (0, "COVERED", 0, linked["text"])
    assert r["summary"].startswith("COVERED (argued: H10") and rows["H10"]["status"] == V.ARGUED and rows["H7"]["status"] == V.CERTIFIED
    assert not {"fixed_step", "covered_to", "reached_T"} & set(r)
    # ours: PyClaw's fixed-step steps add up to 6.4e-15 less than T here, and the text says so instead of claiming T
    steps, tau = rows["H7v"]["step_log"], Fr(route["tau"])
    assert route["verdict"] == "HOLDS" and route["argued"] == [] and route["numbers"]["N"] == 100
    assert tau == sum(Fr(d) for d, _ in steps["steps"]) and 0 < Fr(1, 2) - tau < Fr(1, 10**14) and not route["reached_T"]
    assert route["text"].startswith("COVERED up to t = 1/2 - 6.")
    assert "not exactly to T = 1/2, by rounding in PyClaw's clock. Nothing is claimed after it" in route["text"]
    assert is_tight_upper_bound(Fr(route["numbers"]["bound"]), -1, 1, tau, Fr(steps["dx"]))
    _, text = report(FIX / "setup_fixed_step.py")
    assert 0 < text.index("**Run, our bound for one jump:** COVERED up to t = 1/2 - 6.") < text.index(
        "**Run, the cited theorem (the solver link's summary, unchanged):** COVERED (argued: H10")


def test_a_fixed_step_run_without_the_fix_is_covered_by_neither():
    code, out = report(FIX / "setup_fixed_step_no_efix.py", "--json")
    r = json.loads(out)["schemes"][0]["run"]
    assert code == 1 and any("efix=False: the flux is not Godunov's" in why for why in refused({"run": r}))
    _, text = report(FIX / "setup_fixed_step_no_efix.py")
    assert 0 < text.index("(the solver link's summary, unchanged):** NOT COVERED") < text.index("**Run, our bound for one jump:** NOT COVERED")


@pytest.mark.parametrize("dt,k,t_end", [(0.005, 10, 0.5), (0.005, 1, 0.5), (0.002, 5, 0.3), (0.003, 4, 0.3), (0.004, 3, 0.3)])
def test_the_fixed_steps_are_the_ones_pyclaw_takes(dt, k, t_end):
    p = dict(S.step_log_params(K.read_setup(FIX / "setup_fixed_step.py"))[0], dt_initial=dt, outputs=k, t_end=Fr(t_end))
    r = S.logged_run(p)
    dts, clock = K._fixed_steps(p)
    assert [Fr(d) for d in dts] == [d for d, _ in r["log"]] and clock == r["t"]


def test_a_changed_fixed_step_log_is_refused():
    """PyClaw's fixed-step clock depends on the last dt only, so the steps themselves are compared."""
    config = K.read_setup(FIX / "setup_fixed_step.py")
    r = S.logged_run(S.step_log_params(config)[0])
    whole = dict(log(*r["log"], dx=r["dx"]), clock=r["t"])
    assert K.jump_route(config, whole)["verdict"] == "HOLDS"
    steps = whole["steps"]
    other = [*steps[:50], (str(Fr(0.004)), steps[50][1]), *steps[51:]]
    for bad in (dict(whole, steps=other), dict(whole, steps=steps[1:]), dict(whole, steps=steps[1:], accepted=99),
                dict(whole, steps=[*steps, steps[-1]], accepted=101)):
        assert any(w.startswith("the logged steps are not the ones PyClaw takes") for w in K.jump_route(config, bad)["reasons"])
    why, = K.jump_route(config, dict(whole, clock=0.5))["reasons"]
    assert why.startswith("the log is not an unbroken run of accepted steps")


# ------------------------------------------------------------------ refused, by setup

def limit_steps(monkeypatch, most):
    """Give PyClaw `most` attempts per output time. The reader refuses a setup that sets max_steps, so set the solver's own."""
    bridge = S.pyclaw(False)

    class Limited(bridge["ClawSolver1D"]):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            self.max_steps = most

    monkeypatch.setattr(S, "pyclaw", lambda exact: dict(bridge, ClawSolver1D=Limited))


def outputs(n):
    return "    claw.tfinal = 0.5\n", f"    claw.tfinal = 0.5\n    claw.num_output_times = {n}\n"


def test_a_run_stopped_by_max_steps_is_covered_up_to_its_last_step_only(run, monkeypatch):
    # one output time: the rejected first attempt uses one of the 50, and PyClaw returns short without an error
    limit_steps(monkeypatch, 50)
    s = run(outputs(1))
    r, route = s["run"], s["run"]["route"]
    tau = Fr(route["tau"])
    assert route["numbers"]["N"] == 49 and Fr(44, 100) < tau < Fr(45, 100)
    # exit 0 would say that the run asked for is covered: it is not, so the exit is that of an undecided run
    assert (r["verdict"], r["exit"], r["reached_T"], route["reached_T"], r["covered_to"]) == ("COVERED", 3, False, False, str(tau))
    assert r["summary"].startswith("COVERED up to t = 0.441000, short of the requested T = 1/2, by our bound for one jump")
    assert "The run was asked for T = 1/2 and stopped at 0.441000. Nothing is claimed after 0.441000" in r["summary"]
    assert "At every t <= 0.441000, the scheme's" in r["summary"] and "t <= 1/2" not in r["summary"]
    dx = Fr(next(h for h in s["hypotheses"] if h["id"] == "H7v")["step_log"]["dx"])
    assert is_tight_upper_bound(Fr(route["numbers"]["bound"]), -1, 1, tau, dx)


def test_a_run_that_raises_leaves_no_log_and_is_refused(run, monkeypatch):
    # ten outputs: a later interval without a rejection makes PyClaw raise
    limit_steps(monkeypatch, 3)
    got, = refused(run(outputs(10)))
    assert got.startswith("no accepted step logged (per-step CFL check not decided: the logged run raised Exception: "
                          "Maximum number of timesteps")


def test_max_steps_in_the_setup_is_refused(run):
    # the reader does not follow this attribute, so even dt_variable is undecided: the route is not entered
    r = run(solver_line("solver.max_steps = 10"))["run"]
    assert (r["verdict"], r["exit"]) == ("UNDETERMINED", 3) and "route" not in r
    # the other exit 3, a covered run that stopped early, has both fields (test_a_run_stopped_by_max_steps_...)
    assert "reached_T" not in r and "covered_to" not in r


def test_more_steps_than_constant_cells(run):
    # 8 cells, 4 on each side of the jump, and ten output times: at least ten steps
    r = run((",200,", ",8,"))["run"]
    assert (r["verdict"], r["exit"]) == ("COVERED", 0) and r["route"]["numbers"]["N"] >= 10


@pytest.mark.parametrize("a,b,shown", [("1.0", "-1.0", "a = 1 > 0 > b = -1"), ("2.0", "-1.0", "a = 2 > 0 > b = -1"),
                                       ("2.0", "-0.5", "a = 2 > 0 > b = -1/2")])
def test_a_positive_b_negative_is_outside_the_statement(run, a, b, shown):
    assert refused(run((DATA, f"(xc<=0)*{a} + (xc>0)*({b})"))) == [f"{shown}: {OUTSIDE}"]


def test_a_positive_b_negative_stays_outside_on_a_wide_window(run):
    # the waves stay far from the ends for the whole run, and still the statement does not include these data
    grid = "pyclaw.Dimension(-1.0,1.0,200,name='x')", "pyclaw.Dimension(-2.0,2.0,256,name='x')"
    why, = refused(run(grid, SHOCK, outputs(1)))
    assert why.endswith(OUTSIDE)


def test_cfl_desired_equal_to_cfl_max_is_covered(run):
    r = run((DATA, "(xc<=0)*1.0 + (xc>0)*2.0"), solver_line("solver.cfl_desired = 1.0"))["run"]
    assert (r["verdict"], r["exit"]) == ("COVERED", 0) and Fr(r["route"]["numbers"]["max_c"]) <= 1


@pytest.mark.parametrize("c", ["1.0", "2.0", "-2.0", "0.0"])
def test_constant_data_are_covered_with_bound_0(run, c):
    r = run((DATA, f"(xc<=0)*({c}) + (xc>0)*({c})"))["run"]
    assert (r["verdict"], r["exit"], r["route"]["numbers"]["bound"]) == ("COVERED", 0, "0")
    assert f"The data are the constant {int(float(c))}, which stays constant" in r["summary"]
    assert "error on the window [-1, 1] is 0. Argued" in r["summary"] and "Statement N" not in r["summary"]
    assert "formula" not in r["summary"] and "Cited" not in r["summary"]       # no dx in the bound 0, no wave


def test_two_jumps_are_refused(run):
    why, = refused(run((DATA, "(xc<=0)*1.0 + (xc>0)*2.0 + (xc>0.5)*1.0")))
    assert why.startswith("initial data")


def test_a_whole_cell_on_each_side_of_the_jump_is_needed(run):
    why = refused(run((DATA, "(xc<=-0.999)*(-1.0) + (xc>-0.999)*1.0")))
    assert any(w.startswith("there is not a whole cell on each side of the jump at x0 = ") for w in why), why


@pytest.mark.parametrize("old,new", [
    ("s[0,:] = 0.5 * (q_r[0,:] + q_l[0,:])", "s[0,:] = 0.45 * (q_r[0,:] + q_l[0,:])"),
    ("amdq[0,transonic] = -0.5 * q_l[0,transonic]**2", "amdq[0,transonic] = -0.5 * q_r[0,transonic]**2")], ids=["speed", "transonic"])
def test_a_wrong_flux_is_refused(run, monkeypatch, old, new):
    src = K.vendored_source(K.BURGERS)
    assert src.count(old) == 1
    mutant = {exact: K.load_function(src.replace(old, new), exact) for exact in (True, False)}
    monkeypatch.setattr(K, "vendored_burgers", mutant.__getitem__)
    assert "the flux is not shown to be Godunov's for Burgers" in refused(run())


@pytest.mark.parametrize("edit,words", [
    (("['efix'] = True", "['efix'] = False"), ["H9 not met", "efix=False"]),
    (("solver.order = 1", "solver.order = 2"), ["H8 not met: order=2"]),
    (("solver.bc_lower[0]=pyclaw.BC.extrap", "solver.bc_lower[0]=pyclaw.BC.periodic"), ["H11 not met", "bc_lower: periodic"]),
    ((DATA, "np.sin(xc)"), ["initial data"]),
    (solver_line("solver.cfl_max = 1.5"), ["cfl_max = 1.5 > 1"]),
    (solver_line("solver.step_source = hook"), ["step_source"]),
    (solver_line("solver.before_step = hook"), ["before_step"]),
    (("    state.problem_data", "    state.index_capa = 0\n    state.problem_data"), ["index_capa"]),
    (("riemann.burgers_1D_py.burgers_1D", "riemann.advection_1D_py.advection_1D"), ["the flux is not shown to be Godunov's"]),
], ids=["efix", "order2", "periodic", "sine", "cfl_max", "source", "before_step", "capacity", "other solver"])
def test_a_setting_outside_the_statement_is_refused(run, edit, words):
    why = " | ".join(refused(run(edit)))
    for w in words:
        assert w in why, why


# ------------------------------------------------------------------ refused, by log (the reader takes only Riemann data)

@pytest.fixture(scope="module")
def config():
    return K.read_setup(FIX / "setup_variable_step.py")


DX = Fr(0.01)        # the binary64 cell width of the fixture's grid, 200 cells on [-1, 1]


def log(*steps, dx=DX, **other):
    """The H7v row's step log of a run with these (dt_n, s_n), its clock added up as PyClaw does."""
    clock = 0.0
    for dt, _ in steps:
        clock += float(dt)
    return {"steps": [(str(dt), str(s)) for dt, s in steps], "dx": str(dx), "accepted": len(steps), "clock": clock,
            "missed_outputs": [], **other}


def pyclaw_number(u, ratio):
    """PyClaw's Courant number on a periodic row of cells: ratio * max |u_i + u_{i+1}|/2, the speed of burgers_1D_py."""
    return ratio * max(abs(a + b) / 2 for a, b in zip(u, u[1:] + u[:1], strict=True))


@pytest.mark.parametrize("u,p", [([0, 0, 1, 0, 0], 1), ([1, -1] * 3, 0)], ids=["isolated peak", "1/-1"])
def test_step_that_pyclaw_accepts_with_c_above_1(config, u, p):
    # General data: dt/dx = 2 passes PyClaw's test (p <= 1) while dt/dx * max|u| = 2.
    dt, u = 2 * DX, [Fr(x) for x in u]
    top = max(map(abs, u))
    assert pyclaw_number(u, dt / DX) == p <= 1 and dt / DX * top == 2
    r = K.jump_route(config, log((dt, top)))
    assert r["verdict"] == "REFUSED" and r["reasons"] == ["CFL: dt_n/dx * max|u^n| = 2 (about 2) > 1 at accepted step n = 0"]


def test_cfl_is_exact_and_uses_the_step_s_own_speed(config):
    ok = K.jump_route(config, log((DX, 1)))
    assert ok["verdict"] == "HOLDS" and ok["numbers"]["max_c"] == "1" and not ok["reached_T"]
    why, = K.jump_route(config, log((DX, 1), (Fr(math.nextafter(0.01, 1)), 1), (DX, 1)))["reasons"]
    assert why.startswith("CFL: dt_n/dx * max|u^n| = ") and why.endswith("> 1 at accepted step n = 1")
    # the speed has dropped to 1/2: c_n = 3/4 is what the proof needs, dt_n/dx * max|u0| = 3/2 is not asked
    assert K.jump_route(config, log((DX, 1), (Fr(0.015), Fr(1, 2))))["verdict"] == "HOLDS"


def test_a_rejected_attempt_logged_as_accepted_is_refused(config):
    # PyClaw's first attempt here is dt = 0.1, c = 10, which it rejects
    why, = K.jump_route(config, log((Fr(0.1), 1), (Fr(0.009), 1)))["reasons"]
    assert why == f"CFL: dt_n/dx * max|u^n| = {Fr(0.1) / DX} (about 10) > 1 at accepted step n = 0"


def test_missing_or_broken_evidence_is_refused(config):
    for empty in (None, log()):
        assert K.jump_route(config, empty)["reasons"] == ["no accepted step logged"]
    dt = Fr(0.005)
    whole = log((dt, 1), (dt, 1), (dt, 1))
    assert K.jump_route(config, whole)["verdict"] == "HOLDS"
    for bad in (dict(whole, steps=whole["steps"][1:]), dict(whole, steps=whole["steps"][1:], accepted=2),
                dict(whole, clock=0.02), dict(whole, accepted=4), {k: v for k, v in whole.items() if k != "clock"}):
        why, = K.jump_route(config, bad)["reasons"]
        assert why.startswith("the log is not an unbroken run of accepted steps from t = 0: "), why
    why, = K.jump_route(config, log((dt, 1), (-dt, 1)))["reasons"]
    assert why.startswith("accepted step n = 1 has dt_n = -") and why.endswith("not a binary64 number >= 0")
    why, = K.jump_route(config, log((dt + Fr(1, 10**40), 1)))["reasons"]
    assert why.endswith("not a binary64 number >= 0")
    why, = K.jump_route(config, log((dt, 1), dx=Fr(0.02)))["reasons"]
    assert why == "the log is for cells of width 0.02, not for the setup's grid"


def test_an_output_missed_on_the_way_is_named(config):
    missed = [{"output": 1, "target": 0.25, "returned": 0.24}]
    r = K.jump_route(config, log(*[(Fr(1, 128), 1)] * 64, missed_outputs=missed))
    assert r["verdict"] == "HOLDS" and r["reached_T"] and r["tau"] == "1/2"
    assert "Earlier outputs were not reached on time: output 1 (t = 0.25) returned at t = 0.24" in r["text"]


def test_a_jump_at_a_cell_centre_adds_the_gap(config):
    # x0 = 1/200 + 1e-13 is that far from the centre of cell 100: the face is dx/2 + 1e-13 away
    gap, steps = Fr(1, 10**13), [(Fr(1, 256), 2)] * 8
    at = edited(config, 1, 2)
    at["q0"]["value"]["x0"] = Fr(1, 200) + gap
    r, face = K.jump_route(at, log(*steps)), K.jump_route(edited(config, 1, 2), log(*steps))
    assert r["verdict"] == face["verdict"] == "HOLDS" and Fr(r["numbers"]["gap"]) == gap
    assert Fr(r["numbers"]["bound"]) == Fr(face["numbers"]["bound"]) + gap and "+ 1.5 dx + gap) at t" in r["text"]
    assert "with that grid's dx and gap, holds" in r["text"] and "with that grid's dx, holds" in face["text"]


@pytest.mark.parametrize("row,status", [("H2", V.NOT_CERTIFIED), ("H3", V.NOT_CERTIFIED), ("H4", V.REFUTED)])
def test_the_spec_rows_are_needed(config, row, status):
    """H2-H4 must hold as for the fixed step; H5 comes through the checked bound and its issue."""
    rows = [{"id": h, "level": "spec", "status": V.CERTIFIED} for h in ("H2", "H3", "H4", "H5")] + [
        {"id": "H7v", "status": V.CERTIFIED, "step_log": log((DX, 1))}]
    old = {"summary": "x", "verdict": "NOT COVERED", "exit": 1}
    res = {"config": config, "summary": {"not met": {"H7": ["dt_variable=True"]}, "not decided": {}}, "flux": [GODUNOV]}
    scheme = {"hypotheses": rows, "run": old}
    good = ((Fr(1), None), None)
    assert V.with_jump_route(scheme, res, good, scheme)["run"]["verdict"] == "COVERED"
    bad = dict(scheme, hypotheses=[dict(r, status=status) if r["id"] == row else r for r in rows])
    out = V.with_jump_route(bad, res, good, bad)["run"]
    assert out["route"]["reasons"] == [f"{row} is {status}"] and {k: out[k] for k in old} == old
    out = V.with_jump_route(scheme, res, ((Fr(1), None), "the spec's bound is stale"), scheme)["run"]
    assert out["route"]["reasons"] == ["the spec's bound is stale"] and out["verdict"] == "NOT COVERED"
    for flux in ([], [dict(GODUNOV, verdict="REFUTED")], [dict(GODUNOV, verdict="UNRESOLVED")], [dict(GODUNOV, check="conservation")]):
        out = V.with_jump_route(scheme, dict(res, flux=flux), good, scheme)["run"]
        assert out["route"]["reasons"] == ["the flux is not shown to be Godunov's for Burgers"] and out["exit"] == 1


DAMAGE = {"missing": "expected one {} row, found 0", "duplicated": "expected one {} row, found 2",
          "duplicated, first one refuted": "expected one {} row, found 2", "no status": "{} has no status",
          "wrong level": "expected a spec-level {} row"}


@pytest.fixture
def with_damage(tmp_path):
    """The run-mode result of a setup, read from a copy of the committed report whose godunov row has one damaged row."""
    def go(setup, hid, damage, *flags):
        spec = tmp_path / "burgers.json"
        spec.write_bytes((ROOT / "specs/burgers.json").read_bytes())
        rep = json.loads((ROOT / "specs/generated/burgers/convergence_report.json").read_bytes())
        rows = next(s for s in rep["schemes"] if s["slug"] == "godunov")["hypotheses"]
        i, = [i for i, r in enumerate(rows) if r["id"] == hid]
        if damage == "missing":
            del rows[i]
        elif damage == "duplicated":
            rows.append(dict(rows[i]))
        elif damage == "duplicated, first one refuted":
            rows.insert(i, dict(rows[i], status=V.REFUTED))
        elif damage == "no status":
            del rows[i]["status"]
        elif damage == "wrong level":
            rows[i]["level"] = "run"
        cached = tmp_path / "generated/burgers/convergence_report.json"
        cached.parent.mkdir(parents=True, exist_ok=True)
        cached.write_text(json.dumps(rep))
        return report(FIX / setup, *flags, spec=spec)
    return go


@pytest.mark.parametrize("setup", ["setup_fixed_step.py", "setup_variable_step.py"], ids=["fixed", "variable"])
@pytest.mark.parametrize("hid", ["H2", "H3", "H4"])
@pytest.mark.parametrize("damage", DAMAGE)
def test_a_damaged_premise_row_refuses_the_route(with_damage, setup, hid, damage):
    """Run mode needs exactly one spec-level row of H2, H3 and H4 with an accepted status, for a fixed and a variable step.
    The cited theorem's summary, verdict and exit code stay those of the undamaged report."""
    code, out = with_damage(setup, hid, None, "--json")
    whole = json.loads(out)["schemes"][0]["run"]
    assert (code, whole["verdict"], whole["route"]["verdict"]) == (0, "COVERED", "HOLDS")
    cited = whole.get("fixed_step", whole)
    code, out = with_damage(setup, hid, damage, "--json")
    r, why = json.loads(out)["schemes"][0]["run"], DAMAGE[damage].format(hid)
    assert r["route"]["verdict"] == "REFUSED" and "text" not in r["route"]
    assert r["route"]["reasons"].count(why) == 1 and all(hid in w for w in r["route"]["reasons"])
    assert code == r["exit"] and all(r[k] == cited[k] for k in ("summary", "verdict", "exit"))
    assert (r["verdict"] == "COVERED") == (setup == "setup_fixed_step.py")
    assert not {"fixed_step", "covered_to", "reached_T"} & set(r)
    text_code, text = with_damage(setup, hid, damage)
    assert text_code == code and why in text


@pytest.mark.parametrize("setup", ["setup_fixed_step.py", "setup_variable_step.py"], ids=["fixed", "variable"])
@pytest.mark.parametrize("hid", ["H1", "H2", "H3", "H4", "H5"])
def test_a_spec_row_without_a_status_is_printed_as_not_certified(with_damage, setup, hid):
    """The text output shows the row with NOT_CERTIFIED for the missing status, and ends with the exit code of --json."""
    text_code, text = with_damage(setup, hid, "no status")
    line, = [ln for ln in text.splitlines() if ln.startswith(f"| {hid} ")]
    assert f"| {V.NOT_CERTIFIED} |" in line
    code, out = with_damage(setup, hid, "no status", "--json")
    row, = [h for h in json.loads(out)["schemes"][0]["hypotheses"] if h["id"] == hid]
    assert (row["status"], row["level"], code) == (V.NOT_CERTIFIED, "spec", text_code)


# ------------------------------------------------------------------ the notebook's runs

def book(a, b, *more, n="200", efix="True"):
    """The notebook's setup called with q_l = a, q_r = b, as the command line does: (exit code, run, row H7)."""
    args = {"q_l": a, "q_r": b, "N": n, "efix": efix}
    code, out = report(BOOK, "--json", *(f"--arg={k}={v}" for k, v in args.items() if v is not None), *more)
    rep = json.loads(out)
    scheme, = rep["schemes"]
    return code, scheme["run"], next(h for h in scheme["hypotheses"] if h["id"] == "H7"), rep["run"]


@pytest.mark.parametrize("a,b,printed", [("2", "1", "0.1150"), ("1", "2", "0.1150"), ("-1", "2", "0.3450")])
def test_the_notebook_runs_are_covered_with_a_bound(a, b, printed):
    code, r, h7, _ = book(a, b)
    route, text = r["route"], r["summary"]
    assert (code, r["verdict"], route["verdict"], route["reached_T"]) == (0, "COVERED", "HOLDS", True)
    assert h7["status"] == V.REFUTED and r["fixed_step"]["summary"].startswith(LINK) and "VERIFIED" not in text
    assert route["numbers"]["bound_printed"] == printed and f"is at most {printed}. That is |a-b| (sqrt(M t dx) + 1.5 dx) at t = 1/2, rounded up, with a = {a}, b = {b}" in text
    assert text.count("Cited: ") == 1 and f"Cited: the {'shock' if float(a) > float(b) else 'fan'} is the entropy solution. " in text
    assert abs(float(Fr(route["numbers"]["max_c"])) - 0.9) < 1e-5


def l1_error(cells, lower, dx, a, b, x0, t):
    """The L1 distance on the grid between the cell values and the entropy solution of a | b at x0 at time t, exact in Fractions."""
    if a > b:
        s = x0 + (a + b) / 2 * t
        marks, exact = [s], lambda x, mid: a if mid < s else b
    else:
        lo, hi = x0 + a * t, x0 + b * t
        marks, exact = [lo, hi], lambda x, mid: a if mid < lo else b if mid > hi else (x - x0) / t
    total = Fr(0)
    for k, u in enumerate(cells):
        l, r = lower + k * dx, lower + (k + 1) * dx
        points = [l, *sorted(m for m in marks if l < m < r), r]
        for p, q in zip(points, points[1:]):
            e, f = exact(p, (p + q) / 2) - u, exact(q, (p + q) / 2) - u          # linear between p and q
            total += (q - p) * (abs(e + f) / 2 if e * f >= 0 else (e * e + f * f) / (2 * abs(e - f)))
    return total


@pytest.mark.parametrize("a,b", [(2, 1), (1, 2), (-1, 2), (-1, 1)])
def test_the_error_of_the_run_is_below_the_bound(a, b):
    """The run's own cells against the exact shock or fan, after every fifth step and just before the next one."""
    config = K.read_setup(BOOK, args={"q_l": a, "q_r": b, "N": 100, "efix": True})
    r = S.logged_run(S.step_log_params(config)[0], keep_cells=True)
    dts, dx, now, errors = [d for d, _ in r["log"]], r["dx"], Fr(0), []
    for n, (dt, after) in enumerate(zip(dts, [*r["cells"][1:], r["final"]], strict=True)):
        now += dt
        if n % 5 == 0 or n == len(dts) - 1:
            for t in (now, now + (dts[n + 1] if n + 1 < len(dts) else 0)):
                errors.append(l1_error(after, Fr(-1), dx, Fr(a), Fr(b), Fr(0), t))
                assert 0 < errors[-1] < K.jump_bound(Fr(a), Fr(b), t, dx)
    route = K.jump_route(config, log(*r["log"], dx=dx))
    assert route["verdict"] == "HOLDS" and errors[-1] < Fr(route["numbers"]["bound"])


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


def edited(config, a, b, t="0.5", kappa=0.9, lower=-1, upper=1):
    """The fixture's config with other data, end time, cfl_desired and window (200 cells)."""
    out = dict(config)
    out["q0"] = dict(config["q0"], value=dict(config["q0"]["value"], left=Fr(a), right=Fr(b), max_abs=Fr(max(abs(a), abs(b)))))
    out["grid"] = dict(config["grid"], value=dict(config["grid"]["value"], lower=Fr(lower), upper=Fr(upper)))
    return out | {"tfinal": dict(config["tfinal"], value=float(t)), "cfl_desired": {"status": "set", "value": kappa, "line": 0}}


def test_the_data_conditions_exactly(config):
    # 101 steps against 100 cells on each side, and an end time far past what the window holds: neither matters
    go = lambda a, b, **k: K.jump_route(edited(config, a, b, **k), log(*[(Fr(1, 1024), max(abs(a), abs(b)))] * 101))
    for a, b in ((2, 1), (1, 2), (-1, 2), (0, 1), (-1, 0), (-2, -1), (1, 0), (0, -1), (-1, -2)):
        r = go(a, b, t="100")
        assert r["verdict"] == "HOLDS" and not r["reached_T"], (a, b, r["reasons"])
        assert go(a, b, kappa=1.0)["verdict"] == "HOLDS" and is_tight_upper_bound(Fr(r["numbers"]["bound"]), a, b, Fr(101, 1024), DX)
    tiny = Fr(1, 10**40)
    for a, b in ((3, -1), (1, -1), (tiny, -1), (1, -tiny)):
        assert go(a, b)["reasons"] == [f"a = {a} > 0 > b = {b}: {OUTSIDE}"]
    periodic = edited(config, 1, 2)
    periodic["bc_lower"] = periodic["bc_lower"] | {"value": {"name": "clawpack.pyclaw.BC.periodic"}}
    why = " | ".join(K.jump_route(periodic, log((Fr(1, 1024), 2)))["reasons"])
    assert "bc_lower" in why and "periodic" in why
