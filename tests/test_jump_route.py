"""Our bound for one jump: a PyClaw run of a | b, with variable or fixed steps, covered with an L1 error bound by
Statement N of research/milestone-burgers/NOTEBOOK_RUNS_STATEMENT.md (physverify/solvers/clawpack.py jump_route,
physverify/spec/convergence.py with_jump_route). The bound is proved in Lean (JumpRun.lean); the tests are about
what the code decides: setups and logs where all conditions hold, and for each condition one where it fails."""
import contextlib
import hashlib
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
PROVED = ("Proved in Lean (jumpSolution_shift_isEntropySolution, research/milestone-burgers/EntropySolution.lean): the {} of Burgers' "
          "equation with these initial data, in the sense of Kruzkov (1970), on the whole line. Cited, not proved: {} is the only one (Kruzkov 1970)")
AT_T = ("Proved in Lean (pyclaw_jump_bound_near_at, research/milestone-burgers/JumpTime.lean): the bound against the exact solution at the "
        "requested time T, for a sum of accepted steps below, at or above T, with the term |a-b| M |T - tau|")
TOLERANCE = ("We count a sum below T by at most T/10^9 as T. That tolerance is our choice: the theorem holds for any sum of steps, and what "
             "the difference costs, |a-b| M |T - tau|, is already in the bound")
NO_RECORD = ("The record research/milestone-burgers/JumpTime.check.json does not match: it is not of a clean Lean run of "
             "pyclaw_jump_bound_near_at on the current sources. So nothing here carries the bound from the sum of the accepted steps to a later T")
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


def is_tight_upper_bound(bound, a, b, tau, dx, T=None, gap=0):
    """|a-b| (sqrt(M tau dx) + 1.5 dx + gap) <= bound, with M |T - tau| added when T is given, and by little: compared through
    squares, without rounding a root."""
    a, b = Fr(a), Fr(b)
    M = max(abs(a), abs(b))
    rest = abs(a - b) * (Fr(3, 2) * dx + gap + (0 if T is None else M * abs(T - tau)))
    square = (a - b) ** 2 * M * tau * dx
    return bound >= rest and square <= (bound - rest) ** 2 <= square + Fr(1, 10**12)


def solver_line(line):
    return "    solver.limiters = 0\n", f"    solver.limiters = 0\n    {line}\n"


# ------------------------------------------------------------------ covered

def test_the_variable_fixture_is_covered_with_a_bound(run):
    s = run()
    r, rows = s["run"], {h["id"]: h for h in s["hypotheses"]}
    route, n = r["route"], r["route"]["numbers"]
    assert (r["verdict"], r["exit"], r["reached_T"], route["verdict"]) == ("COVERED", 0, True, "HOLDS")
    assert r["decided_by"] == V.BY_OURS
    # the exact sum of the steps is just below T: the bound is at T, and says what the difference costs
    assert Fr(n["sum_dt_minus_T"]) < 0 and Fr(29, 10**17) >= -Fr(n["sum_dt_minus_T"])
    assert r["summary"].startswith("COVERED up to t = 1/2 by our bound for one jump (Statement N, research/milestone-burgers/"
                                   "NOTEBOOK_RUNS_STATEMENT.md), taken at T itself. ")
    for part in ("The state the scheme returns after the accepted steps, which add up to tau = T - 2.9E-16, is at L1 distance at most 0.1715 "
                 "on the window [-1, 1] from the exact solution at the requested time T = 1/2. That is |a-b| (sqrt(M tau dx) + 1.5 dx + "
                 "M |T - tau|), rounded up, with a = -1, b = 1, M = max(|a|, |b|) = 1, dx = 0.01",
                 "from the exact fan, at tau, the sum of the accepted steps, and on the same cells as the bound. The bound is against the "
                 "exact solution at T, not at tau; it is no smaller than our bound at tau, so the two numbers can be compared",
                 AT_T,
                 "not a measurement of the floating-point run", "we print both numbers and judge neither",
                 "Proved in Lean, in real arithmetic: the bound for PyClaw's step as we transcribed it, for steps with a Courant "
                 "number of at most 1 (accepted steps, if cfl_max <= 1), with the jump anywhere in its cell",
                 "Read and tested, not proved: the transcription matches PyClaw's source (5,120 exact cases, 0 differences, on a "
                 "stand-in for NumPy arrays)",
                 PROVED.format("fan is an entropy solution", "it"),
                 "The accepted steps add up to T - 2.9E-16, by rounding. " + TOLERANCE,
                 "Checked exactly on this log: dt_n/dx * max|u^n| <= 1 at all 60 accepted steps (largest about 0.9)",
                 "The same formula, with that grid's dx, holds for any other run of the same data that meets the same conditions, with "
                 "the sum of that run's own accepted steps as tau. Those runs were not checked"):
        assert part in r["summary"], part
    assert "VERIFIED" not in r["summary"] and "Nothing is claimed after" not in r["summary"] and "rgued" not in r["summary"]
    # the fixed-step result stays beside it, and H7 stays a true statement about the fixed-step theorem
    assert (r["fixed_step"]["verdict"], r["fixed_step"]["exit"]) == ("NOT COVERED", 1)
    assert r["fixed_step"]["summary"].startswith(LINK)
    assert rows["H7"]["status"] == V.REFUTED
    # every number comes from the log and the setup, and the printed bound is not below the exact one
    steps = rows["H7v"]["step_log"]
    tau = sum(Fr(d) for d, _ in steps["steps"])
    assert n["N"] == steps["accepted"] == 60 and Fr(route["tau"]) == tau and r["covered_to"] == route["bound_at"] == "1/2"
    assert abs(Fr(n["sum_dt_minus_T"])) < Fr(1, 10**12) and Fr(n["max_c"]) <= 1 and n["gap"] == "0"
    assert is_tight_upper_bound(Fr(n["bound"]), -1, 1, tau, Fr(steps["dx"]), Fr(1, 2)) and Fr(n["bound"]) <= Fr(n["bound_printed"])


def test_markdown_shows_both_results():
    code, out = report(FIX / "setup_variable_step.py")
    assert code == 0
    cited = f"**Run, the cited theorem (the solver link's summary, unchanged):** {LINK}"
    assert 0 < out.index("**Run, our bound for one jump:** COVERED up to t = 1/2 by our bound for one jump") < out.index(cited)
    assert out.count("**Decided by ") == 1 and out.index(cited) < out.index("**Decided by our bound.** It bounds the error on this grid by an explicit number")
    assert ("up to the requested time T. This check is of this grid only. The same formula holds on any other grid whose run meets the same "
            "conditions; those runs were not checked. The bound covers T, so the exit code is 0.") in out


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


def test_the_bound_in_both_cases_by_hand():
    """a = 1, b = 3: |a-b| = 2, M = 3. tau = 1/3, dx = 1/4: the root is exactly 1/2, and 3/2 dx = 3/8."""
    go = lambda *more: K.jump_bound(Fr(1), Fr(3), Fr(1, 3), Fr(1, 4), *more)
    assert go() == go(Fr(0), None) == go(Fr(0), Fr(1, 3)) == Fr(7, 4)            # 2 (1/2 + 3/8)
    assert go(Fr(1, 8)) == 2                                                    # 2 (1/2 + 3/8 + 1/8)
    assert go(Fr(1, 8), Fr(1, 2)) == 3                                          # and 3 * 1/6 for T = 1/2, above tau
    assert go(Fr(1, 8), Fr(1, 4)) == Fr(5, 2)                                   # and 3 * 1/12 for T = 1/4, below tau
    assert go(Fr(0), Fr(1, 2)) == Fr(11, 4)
    # an irrational root: only it is rounded, so the term for T is added exactly
    x = Fr(-3), Fr(1), Fr(1, 7), Fr(1, 11), Fr(1, 13)
    assert K.jump_bound(*x, Fr(1, 5)) - K.jump_bound(*x) == 4 * 3 * (Fr(1, 5) - Fr(1, 7))
    assert is_tight_upper_bound(K.jump_bound(*x, Fr(1, 5)), *x[:4], T=Fr(1, 5), gap=Fr(1, 13))


def test_our_bound_decides_the_fixed_step_run_that_ends_just_below_T():
    """The steps of the committed setup add up to 6.4e-15 less than T, by rounding: our bound is taken at T and decides."""
    code, out = report(FIX / "setup_fixed_step.py", "--json")
    s, = json.loads(out)["schemes"]
    r, rows = s["run"], {h["id"]: h for h in s["hypotheses"]}
    route, linked = r["route"], K.link(FIX / "setup_fixed_step.py", *K.spec_binding(ROOT / "specs/burgers.json")[:1])["summary"]
    assert (code, r["verdict"], r["exit"], r["decided_by"], r["reached_T"], r["covered_to"]) == (0, "COVERED", 0, V.BY_OURS, True, "1/2")
    # the cited theorem's result stays beside it, as the link gives it, with H10 argued there
    assert r["fixed_step"] == {"summary": linked["text"], "verdict": "COVERED", "exit": 0}
    assert linked["text"].startswith("COVERED (argued: H10") and rows["H10"]["status"] == V.ARGUED and rows["H7"]["status"] == V.CERTIFIED
    steps, tau = rows["H7v"]["step_log"], Fr(route["tau"])
    assert route["verdict"] == "HOLDS" and route["argued"] == [] and route["numbers"]["N"] == 100 and route["bound_at"] == "1/2"
    assert tau == sum(Fr(d) for d, _ in steps["steps"]) and 0 < Fr(1, 2) - tau < Fr(1, 10**14)
    assert r["summary"] == route["text"] and r["summary"].startswith("COVERED up to t = 1/2 by our bound for one jump")
    assert "The accepted steps add up to T - 6.4E-15, by rounding. " + TOLERANCE in r["summary"] and AT_T in r["summary"]
    assert is_tight_upper_bound(Fr(route["numbers"]["bound"]), -1, 1, tau, Fr(steps["dx"]), Fr(1, 2))
    _, text = report(FIX / "setup_fixed_step.py")
    assert 0 < text.index("**Run, our bound for one jump:** COVERED up to t = 1/2 by") < text.index(
        "**Run, the cited theorem (the solver link's summary, unchanged):** COVERED (argued: H10") < text.index("**Decided by our bound.**")
    assert text.count("**Decided by ") == 1


def fixed(tmp_path, *edits):
    """The run-mode result (JSON and text) of the fixed-step setup with some of its lines replaced."""
    text = (FIX / "setup_fixed_step.py").read_text()
    for old, new in edits:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    path = tmp_path / "setup_fixed_edited.py"
    path.write_text(text)
    code, out = report(path, "--json")
    text_code, shown = report(path)
    r = json.loads(out)["schemes"][0]["run"]
    assert code == text_code == r["exit"]
    linked = K.link(path, *K.spec_binding(ROOT / "specs/burgers.json")[:1])
    cited = {"summary": linked["summary"]["text"], "verdict": linked["summary"]["verdict"], "exit": linked["exit"]}
    assert {k: r.get("fixed_step", r)[k] for k in cited} == cited        # the link's own result is never reworded
    assert shown.count(f"(the solver link's summary, unchanged):** {cited['summary']}") == 1
    return r, shown, cited


def dt(x):
    return "    solver.dt_initial = 0.005\n", f"    solver.dt_initial = {x}\n"


def to(t, *more):
    return "    claw.tfinal = 0.5\n", "".join(f"    claw.{line}\n" for line in (f"tfinal = {t}", *more))


ONE = "num_output_times = 1"


def test_our_bound_decides_a_fixed_step_run_that_reached_T(tmp_path):
    r, text, cited = fixed(tmp_path, to(0.5, ONE))
    assert (r["verdict"], r["exit"], r["decided_by"], r["reached_T"]) == ("COVERED", 0, V.BY_OURS, True)
    assert r["summary"] == r["route"]["text"] and r["covered_to"] == "1/2" and Fr(r["route"]["tau"]) >= Fr(1, 2)
    assert r["summary"].startswith("COVERED up to t = 1/2 by our bound") and "exact solution at the requested time T = 1/2. That is" in r["summary"]
    assert cited["exit"] == 0 and r["fixed_step"]["summary"].startswith("COVERED (argued: H10")
    assert text.index("**Run, our bound for one jump:** COVERED up to t = 1/2 by") < text.index(
        "**Run, the cited theorem") < text.index("**Decided by our bound.**")
    assert "The bound covers T, so the exit code is 0." in text


@pytest.mark.parametrize("t_end", ["0.5", "2.0"])
def test_our_bound_decides_a_fixed_step_run_that_the_cited_theorem_leaves_open(tmp_path, t_end):
    """dt = 1/256: the link's certificate of the boundaries fails here, so H10 and H11 stay undecided. Our bound needs neither."""
    r, text, cited = fixed(tmp_path, dt("0.00390625"), to(t_end, ONE))
    assert cited["verdict"] == "UNDETERMINED" and cited["exit"] == 3 and "H10" in cited["summary"] and "H11" in cited["summary"]
    assert not any(h in cited["summary"] for h in ("H1,", "H2,", "H8", "H9"))
    assert (r["verdict"], r["exit"], r["decided_by"], r["reached_T"]) == ("COVERED", 0, V.BY_OURS, True)
    assert Fr(r["covered_to"]) == Fr(t_end) and "Decided by our bound." in text


def test_a_fixed_step_run_just_below_T_that_the_cited_theorem_leaves_open_is_decided_by_our_bound(tmp_path):
    r, text, cited = fixed(tmp_path, to("2.0"))
    assert cited["exit"] == 3 and 0 < 2 - Fr(r["route"]["tau"]) < Fr(1, 10**12)
    assert (r["verdict"], r["exit"], r["decided_by"], r["reached_T"], r["covered_to"]) == ("COVERED", 0, V.BY_OURS, True, "2")
    assert r["summary"].startswith("COVERED up to t = 2 by our bound") and "The bound covers T, so the exit code is 0." in text


def test_a_fixed_step_run_stopped_early_keeps_the_cited_exit_or_gets_3(tmp_path, monkeypatch):
    """No real fixed-step run here stops early, so the tolerance is made 0: the sum just below T then counts as short."""
    monkeypatch.setattr(K, "_beside", lambda tau, T: tau == T)
    for t_end, decided, code, verdict in (("0.5", V.BY_CITED, 0, "COVERED"), ("2.0", V.BY_OURS, 3, "COVERED")):
        r, text, cited = fixed(tmp_path, *([to(t_end)] if t_end != "0.5" else []))
        route = r["route"]
        assert (r["verdict"], r["exit"], r["decided_by"], route["reached_T"]) == (verdict, code, decided, False)
        assert route["covered_to"] == route["bound_at"] == route["tau"] and f"short of the requested T = {Fr(t_end)}," in route["text"]
        if decided == V.BY_CITED:
            assert r["summary"] == cited["summary"] and not {"fixed_step", "covered_to", "reached_T"} & set(r)
            assert "Our bound holds, but only up to a time before T, so it does not take the place of the cited result." in text
        else:
            assert r["covered_to"] == route["tau"] and r["reached_T"] is False
            assert "The accepted steps add up to less than T and the bound does not cover T, so the exit code is 3." in text


@pytest.mark.parametrize("edit,hid", [
    (("['efix'] = True", "['efix'] = False"), "H9"), (("    solver.order = 1\n", "    solver.order = 2\n"), "H8")], ids=["H9", "H8"])
def test_a_fixed_step_run_that_reached_T_still_needs_H8_and_H9(tmp_path, edit, hid):
    r, text, cited = fixed(tmp_path, to(0.5, ONE), edit)
    assert r["decided_by"] == V.BY_CITED and r["route"]["verdict"] == "REFUSED" and any(hid in w for w in r["route"]["reasons"])
    assert (r["verdict"], r["exit"]) == ("NOT COVERED", 1) and not {"fixed_step", "covered_to", "reached_T"} & set(r)
    assert "**Decided by the cited theorem.**" in text and "Our bound holds" not in text


@pytest.mark.parametrize("hid", ["H1", "H2", "H3", "H4", "H5", "H8", "H9"])
@pytest.mark.parametrize("link_exit", [0, 1, 3])
def test_one_failing_hypothesis_keeps_our_bound_from_deciding_a_fixed_step(hid, link_exit):
    """One hypothesis fails where the rule reads it, whatever the link said: H2-H4 in the spec's rows, the others in the
    link's lines. With none failing our bound decides."""
    config = K.read_setup(FIX / "setup_fixed_step.py") | {"num_output_times": {"status": "set", "value": 1, "line": 0}}
    r = S.logged_run(S.step_log_params(config)[0])
    steps = dict(log(*r["log"], dx=r["dx"]), clock=r["t"])
    old = {"summary": "x", "verdict": {0: "COVERED", 1: "NOT COVERED", 3: "UNDETERMINED"}[link_exit], "exit": link_exit,
           "decided_by": V.BY_CITED}
    good = ((Fr(1), None), None)

    def go(word=None, status=V.CERTIFIED):
        lines = {"not met": {}, "not decided": {}}
        if word and hid not in ("H2", "H3", "H4"):
            lines[word][hid] = ["a failing line"]
        rows = [{"id": h, "level": "spec", "status": status if h == hid else V.CERTIFIED} for h in ("H1", "H2", "H3", "H4", "H5")]
        scheme = {"run": old, "hypotheses": rows + [{"id": "H7v", "level": "run", "status": V.CERTIFIED, "step_log": steps}]}
        return V.with_jump_route(scheme, {"config": config, "summary": lines, "flux": [GODUNOV]}, good, scheme)["run"]
    ours = go()
    assert (ours["decided_by"], ours["exit"], ours["reached_T"]) == (V.BY_OURS, 0, True)
    assert ours["fixed_step"] == {k: old[k] for k in ("summary", "verdict", "exit")}
    for word, status in (("not met", V.REFUTED), ("not decided", V.NOT_CERTIFIED)):
        out = go(word, status)
        assert out["route"]["verdict"] == "REFUSED" and any(hid in w for w in out["route"]["reasons"])
        assert {k: out[k] for k in old} == old and not {"fixed_step", "covered_to", "reached_T"} & set(out)


# ------------------------------------------------------------------ what is proved about the fan and the shock

NOTES = ROOT / "research/milestone-burgers"


@pytest.fixture
def lean_copy(tmp_path, stem):
    """A copy of the files entropy_theorem or jump_time_theorem reads, and the record as a dict to change."""
    rec = json.loads((NOTES / f"{stem}.check.json").read_text())
    for name in [f"research/milestone-burgers/{n}" for n in (f"{stem}.check.json", *rec["sources"])] + [
            "lean/lean-toolchain", "lean/lake-manifest.json"]:
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_bytes((ROOT / name).read_bytes())
    return tmp_path, rec


@pytest.mark.parametrize("stem,theorem,holds", [("EntropySolution", K.ENTROPY_THEOREM, K.entropy_theorem),
                                                ("JumpTime", K.JUMP_TIME_THEOREM, K.jump_time_theorem)], ids=["entropy", "time"])
def test_a_lean_theorem_is_named_only_on_a_clean_record(lean_copy, stem, theorem, holds):
    root, rec = lean_copy
    path, name = root / f"research/milestone-burgers/{stem}.check.json", f"BurgersGodunov.{theorem}"
    assert holds() and holds(root)

    def recorded(change):
        new = json.loads(json.dumps(rec))
        change(new)
        path.write_text(json.dumps(new))
        return holds(root)
    main = f"{stem}.lean"
    assert recorded(lambda r: None)
    assert not recorded(lambda r: r["runs"][main].update(exit=1))
    assert not recorded(lambda r: r["runs"]["ShockRate.lean"].update(exit=1))
    assert not recorded(lambda r: r["runs"].pop("ShockRate.lean"))
    assert not recorded(lambda r: r["runs"].pop(main))
    assert not recorded(lambda r: r["runs"][main]["axioms"].pop(name))        # clean, but the theorem is not named
    # named, but in the entry of another file
    assert not recorded(lambda r: r["runs"]["ShockRate.lean"]["axioms"].update({name: r["runs"][main]["axioms"].pop(name)}))
    assert not recorded(lambda r: r["runs"][main]["axioms"].update({name: "[propext, sorryAx, Quot.sound]"}))
    assert not recorded(lambda r: r.update(toolchain="leanprover/lean4:v4.0.0"))
    assert not recorded(lambda r: r.update(lake_manifest_sha256="0" * 64))
    assert recorded(lambda r: None)
    source = path.parent / main
    source.write_text(source.read_text() + "\n")
    assert not holds(root)
    path.unlink()
    assert not holds(root)


def _stale(rec, main):
    rec["sources"][main] = "0" * 64


def _unnamed(rec, main):
    del rec["runs"][main]["axioms"][f"BurgersGodunov.{K.JUMP_TIME_THEOREM}"]


@pytest.mark.parametrize("stem", ["JumpTime"])
@pytest.mark.parametrize("damage", [_stale, _unnamed], ids=["does not match", "theorem not named"])
def test_without_the_record_of_JumpTime_nothing_carries_the_bound_to_T(lean_copy, monkeypatch, config, damage):
    root, rec = lean_copy
    damage(rec, "JumpTime.lean")
    assert all(r["exit"] == 0 for r in rec["runs"].values())
    (root / "research/milestone-burgers/JumpTime.check.json").write_text(json.dumps(rec))
    real = K.jump_time_theorem
    assert real(ROOT) and not real(root)
    monkeypatch.setattr(K, "jump_time_theorem", lambda: real(root))
    # 2.9e-16 before T, no cited result: exit 3, although PyClaw's clock says T
    code, out = report(FIX / "setup_variable_step.py", "--json")
    s, = json.loads(out)["schemes"]
    r = s["run"]
    assert next(h for h in s["hypotheses"] if h["id"] == "H7v")["step_log"]["clock"] == 0.5
    assert (code, r["verdict"], r["decided_by"], r["reached_T"], r["covered_to"]) == (3, "COVERED", V.BY_OURS, False, r["route"]["tau"])
    assert r["summary"].startswith("COVERED up to t = 1/2 - 2.9E-16, short of the requested T = 1/2, by our bound for one jump")
    assert NO_RECORD in r["summary"] and "JumpTime.lean" not in r["summary"] and "Nothing is claimed after 1/2 - 2.9E-16" in r["summary"]
    # 6.4e-15 before T, and the cited theorem covers the run: its exit 0 is back
    code, out = report(FIX / "setup_fixed_step.py", "--json")
    r = json.loads(out)["schemes"][0]["run"]
    assert (code, r["verdict"], r["decided_by"], r["route"]["reached_T"]) == (0, "COVERED", V.BY_CITED, False)
    assert r["summary"].startswith("COVERED (argued: H10") and not {"fixed_step", "covered_to", "reached_T"} & set(r)
    # a sum at T or above it needs no theorem about T: the bound at tau holds at every earlier time
    for more in ([], [(Fr(1, 128), 1)]):
        r = K.jump_route(config, log(*HALF, *more))
        tau = Fr(r["tau"])
        assert r["reached_T"] and r["covered_to"] == "1/2" and Fr(r["bound_at"]) == tau == Fr(1, 2) + sum(d for d, _ in more)
        assert is_tight_upper_bound(Fr(r["numbers"]["bound"]), -1, 1, tau, DX) and NO_RECORD in r["text"]
        assert r["text"].startswith("COVERED up to t = 1/2 by our bound") and "At every t <= 1/2, the scheme's" in r["text"]
    assert NO_RECORD in K.jump_labels()
    # constant data do not change in time, so they need no such theorem
    assert K.jump_route(edited(config, 1, 1), log(*HALF[:-1], (Fr(1, 128) - Fr(1, 2**40), 1)))["reached_T"]


def test_without_a_clean_record_the_exact_solution_is_cited(monkeypatch):
    monkeypatch.setattr(K, "entropy_theorem", lambda: False)
    text = book("2", "1")[1]["summary"]
    assert "Cited, not proved: the shock is the entropy solution of Burgers' equation with these initial data (Kruzkov 1970). " in text
    assert "jumpSolution_shift" not in text and "EntropySolution.lean" not in text
    assert "are the entropy solutions" in K.jump_labels() and "EntropySolution" not in K.jump_labels()


def test_the_bound_and_the_entropy_theorem_are_about_one_definition():
    """JumpRun.lean (the bound) and EntropySolution.lean both take jumpSolution from ShockRate.lean."""
    defined = lambda name: (NOTES / name).read_text().count("def jumpSolution ")
    assert defined("ShockRate.lean") == 1
    for name, theorem in (("JumpRun.lean", "pyclaw_jump_bound"), ("EntropySolution.lean", K.ENTROPY_THEOREM)):
        text = (NOTES / name).read_text()
        assert "import ShockRate" in text.splitlines() and defined(name) == 0
        statement = text.split(f"theorem {theorem}", 1)[1].split(":= by", 1)[0]
        assert "jumpSolution" in statement, name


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


HALF = [(Fr(1, 128), 1)] * 64        # adds up to T = 1/2 exactly


@pytest.mark.parametrize("off,reached", [
    (-Fr(1, 2**30), False), (-Fr(1, 2**31), True), (-Fr(1, 2**50), True), (Fr(0), True),
    (Fr(1, 2**31), True), (Fr(1, 2**30), True), (Fr(1, 2), True)],
    ids=["below, just outside", "below, just inside", "below, by rounding", "at T", "above, just inside", "above, just outside", "far above"])
def test_the_tolerance_is_only_below_T(config, off, reached):
    """T/10^9 = 5e-10 lies between 2^-31 (4.7e-10) and 2^-30 (9.3e-10)."""
    T, end = Fr(1, 2), Fr(1, 128) + off
    steps = HALF[:-1] + ([(end, 1)] if off < Fr(1, 128) else [HALF[-1]] * 65)
    r = K.jump_route(config, log(*steps))
    tau, text = Fr(r["tau"]), r["text"]
    assert r["verdict"] == "HOLDS" and tau == T + off and r["reached_T"] is reached
    assert K._beside(tau, T) == (abs(off) <= T / 10**9)
    assert is_tight_upper_bound(Fr(r["numbers"]["bound"]), -1, 1, tau, DX, T if reached else None)
    assert Fr(r["covered_to"]) == Fr(r["bound_at"]) == (T if reached else tau)
    assert text.startswith("COVERED up to t = 1/2 by our bound") == reached and ("M |T - tau|), rounded up" in text) == reached
    assert ("short of the requested T = 1/2," in text) == ("Nothing is claimed after" in text) == (not reached)
    assert (TOLERANCE in text) == (reached and off < 0) and ("which is past T; what the difference costs" in text) == (off > 0)
    run = decided(config, log(*steps))
    assert (run["verdict"], run["exit"], run["reached_T"]) == ("COVERED", 0 if reached else 3, reached)
    assert run["summary"] == text and run["covered_to"] == r["covered_to"]


def decided(config, steps, variable=True):
    """with_jump_route's run on this log. The link's result is that of a variable step, or COVERED for a fixed one."""
    rows = [{"id": h, "level": "spec", "status": V.CERTIFIED} for h in ("H2", "H3", "H4", "H5")] + [
        {"id": "H7v", "status": V.CERTIFIED, "step_log": steps}]
    old = {"summary": "x", "verdict": "NOT COVERED" if variable else "COVERED", "exit": int(variable), "decided_by": V.BY_CITED}
    res = {"config": config, "summary": {"not met": {"H7": ["dt_variable=True"]} if variable else {}, "not decided": {}}, "flux": [GODUNOV]}
    scheme = {"hypotheses": rows, "run": old}
    return V.with_jump_route(scheme, res, ((Fr(1), None), None), scheme)["run"]


def test_a_run_stopped_one_step_early_never_exits_0_through_our_bound(config):
    run = decided(config, log(*HALF[:-1]))
    assert (run["exit"], run["decided_by"], run["reached_T"], run["covered_to"]) == (3, V.BY_OURS, False, "63/128")
    # a fixed step: one step short of the setup's outputs, as if PyClaw had returned there
    fixed_config = K.read_setup(FIX / "setup_fixed_step.py")
    whole = S.logged_run(S.step_log_params(fixed_config)[0])
    short = log(*whole["log"][:-1], dx=whole["dx"])
    run = decided(fixed_config, short, variable=False)          # the log is not the one of the settings: refused
    assert (run["exit"], run["decided_by"], run["route"]["verdict"]) == (0, V.BY_CITED, "REFUSED")
    with pytest.MonkeyPatch.context() as m:                     # and if it were theirs, the cited result would stay
        m.setattr(K, "_fixed_steps", lambda p: ([Fr(d) for d, _ in short["steps"]], short["clock"]))
        run = decided(fixed_config, short, variable=False)
    assert (run["exit"], run["decided_by"], run["route"]["verdict"], run["route"]["reached_T"]) == (0, V.BY_CITED, "HOLDS", False)
    assert run["summary"] == "x" and Fr(run["route"]["covered_to"]) == Fr(run["route"]["tau"]) < Fr(1, 2) - Fr(1, 250)


def test_pyclaw_s_clock_at_T_does_not_count(config, monkeypatch):
    """The clock says T and the exact sum is below T by more than the tolerance. The log's own check (the clock is the
    binary64 sum of the steps) refuses such a log, so it is switched off here to reach the decision."""
    steps = [(Fr(d), Fr(s)) for d, s in HALF[:-1]] + [(Fr(1, 128) - Fr(1, 2**30), Fr(1))]
    bad = dict(log(*steps), clock=0.5)
    assert decided(config, bad)["exit"] == 1 and K.jump_route(config, bad)["verdict"] == "REFUSED"
    accepted = K._accepted_steps
    monkeypatch.setattr(K, "_accepted_steps", lambda p, _: accepted(p, log(*steps)))
    run = decided(config, bad)
    assert (run["exit"], run["decided_by"], run["reached_T"]) == (3, V.BY_OURS, False)
    assert Fr(run["covered_to"]) == Fr(1, 2) - Fr(1, 2**30) and "short of the requested T = 1/2," in run["summary"]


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
    assert Fr(r["numbers"]["bound"]) == Fr(face["numbers"]["bound"]) + gap and "+ 1.5 dx + gap) at tau" in r["text"]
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
    The cited theorem's summary, verdict and exit code are those of the undamaged report, and they decide."""
    code, out = with_damage(setup, hid, None, "--json")
    whole = json.loads(out)["schemes"][0]["run"]
    assert (code, whole["verdict"], whole["route"]["verdict"]) == (0, "COVERED", "HOLDS")
    cited = whole.get("fixed_step", whole)
    code, out = with_damage(setup, hid, damage, "--json")
    r, why = json.loads(out)["schemes"][0]["run"], DAMAGE[damage].format(hid)
    assert r["route"]["verdict"] == "REFUSED" and "text" not in r["route"]
    assert r["route"]["reasons"].count(why) == 1 and all(hid in w for w in r["route"]["reasons"])
    assert code == r["exit"] and all(r[k] == cited[k] for k in ("summary", "verdict", "exit"))
    assert (r["verdict"] == "COVERED") == (setup == "setup_fixed_step.py") and r["decided_by"] == V.BY_CITED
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


@pytest.mark.parametrize("a,b,printed,short", [("2", "1", "0.1151", "3.7E-16"), ("1", "2", "0.1151", "2.1E-16"), ("-1", "2", "0.3451", "2.9E-16")])
def test_the_notebook_runs_are_covered_with_a_bound(a, b, printed, short):
    code, r, h7, _ = book(a, b)
    route, text = r["route"], r["summary"]
    assert (code, r["verdict"], route["verdict"], route["reached_T"]) == (0, "COVERED", "HOLDS", True)
    assert h7["status"] == V.REFUTED and r["fixed_step"]["summary"].startswith(LINK) and "VERIFIED" not in text
    assert route["numbers"]["bound_printed"] == printed and f"tau = T - {short}, is at L1 distance at most {printed} on the window" in text
    assert f"|a-b| (sqrt(M tau dx) + 1.5 dx + M |T - tau|), rounded up, with a = {a}, b = {b}" in text
    assert r["decided_by"] == V.BY_OURS and text.count("Cited, not proved: ") == 1
    assert PROVED.format(f"{'shock' if float(a) > float(b) else 'fan'} is an entropy solution", "it") + ". " in text
    assert abs(float(Fr(route["numbers"]["max_c"])) - 0.9) < 1e-5


def test_l1_error_on_cases_worked_out_by_hand():
    half, one = Fr(1, 2), Fr(1)
    # shock 2 | 1 from 0 at t = 1: it is at 3/2, inside the second of the cells [0, 1], [1, 2], [2, 3]
    assert K.l1_error([Fr(7, 4), Fr(3, 2), one], Fr(0), one, Fr(2), Fr(1), Fr(0), one) == Fr(1, 4) + (Fr(1, 4) + Fr(1, 4)) + 0
    # fan 0 | 1 from 0 at t = 1: x on [0, 1]. [-1/2, 1/2] holds its left edge and x - 1/4 changes sign at 1/4: 1/8 + 1/32 + 1/32;
    # [1/2, 3/2] holds its right edge: the integral of 1 - x on [1/2, 1] is 1/8; on [3/2, 5/2] the difference is 1/4
    fan = [Fr(1, 4), one, Fr(3, 4)]
    assert K.l1_error(fan, -half, one, Fr(0), Fr(1), Fr(0), one) == Fr(3, 16) + Fr(1, 8) + Fr(1, 4)
    assert K.l1_error(fan, half, one, Fr(0), Fr(1), Fr(1), one) == Fr(9, 16)            # the same, moved by x0 = 1
    assert K.l1_error([one, Fr(3, 2)], Fr(0), one, Fr(1), Fr(1), Fr(0), one) == half    # constant data


def midpoint_sum(cells, lower, dx, exact, m=100):
    """The same L1 distance another way: float midpoint sums of |cell - exact(x)|, with m points in each cell."""
    h = dx / m
    return math.fsum(h * abs(u - exact(lower + k * dx + (j + 0.5) * h)) for k, u in enumerate(cells) for j in range(m))


def fresh_run(config):
    """The final cells, tau and dx of a run made here, apart from the report's."""
    r = S.logged_run(S.step_log_params(config)[0], keep_cells=True)
    return r["final"], sum(dt for dt, _ in r["log"]), r["dx"]


@pytest.mark.parametrize("setup", ["setup_fixed_step.py", "setup_variable_step.py"], ids=["fixed", "variable"])
def test_the_report_measures_the_run_s_last_cells(setup):
    code, out = report(FIX / setup, "--json")
    s, = json.loads(out)["schemes"]
    route, final, tau, dx = s["run"]["route"], *fresh_run(K.read_setup(FIX / setup))
    n, error = route["numbers"], Fr(route["numbers"]["error"])
    assert (code, s["run"]["verdict"], route["verdict"]) == (0, "COVERED", "HOLDS")       # it decides nothing
    at = lambda width, t: K.l1_error(final, Fr(-1), width, Fr(-1), Fr(1), Fr(0), t)
    assert Fr(route["tau"]) == tau != Fr(1, 2) and error == at(dx, tau) != at(dx, Fr(1, 2))
    # the bound's cells have the run's dx; the setup's exact dx moves the number by far less than what is printed
    assert Fr(n["dx"]) == dx != Fr(1, 100) and Fr(n["error_exact_dx_change"]) == at(Fr(1, 100), tau) - error
    assert 0 < abs(Fr(n["error_exact_dx_change"])) < Fr(1, 10**15)
    assert 0 < error < Fr(n["bound"]) and error <= Fr(n["error_printed"]) < error * (1 + Fr(1, 900))
    assert n["final_sha256"] == hashlib.sha256("".join(float(v).hex() + "\n" for v in final).encode()).hexdigest()
    for part in (f"its last cells are at L1 distance {n['error_printed']} (rounded up) from the exact fan, at tau, the sum of the accepted steps, "
                 "and on the same cells as the bound. The bound is against the exact solution at T, not at tau",
                 "is not a theorem and decides nothing", "we print both numbers and judge neither", "with our stand-ins for"):
        assert part in route["text"], part
    assert "ABOVE" not in route["text"]
    # Independent check. The midpoint rule is exact where the integrand is linear. It has slope at most 1/t = 2 and at most
    # one kink per cell (a sign change) and two more (the edges); a subcell of width h with a kink is off by at most 2 h^2/4.
    h = float(dx) / 100
    again = midpoint_sum(map(float, final), -1.0, float(dx), lambda x: max(-1.0, min(1.0, x / float(tau))))
    assert abs(again - float(error)) <= 202 * 2 * h * h / 4 + 1e-12


def test_the_measured_error_of_a_shock():
    _, r, _, _ = book("2", "1")
    final, tau, dx = fresh_run(K.read_setup(BOOK, args={"q_l": 2, "q_r": 1, "N": 200, "efix": True}))
    n = r["route"]["numbers"]
    assert Fr(n["error"]) == K.l1_error(final, Fr(-1), dx, Fr(2), Fr(1), Fr(0), tau) < Fr(n["bound"])
    assert f"L1 distance {n['error_printed']} (rounded up) from the exact shock" in r["summary"]
    # only the subcell with the shock can be off, by at most |a - b| h
    again = midpoint_sum(map(float, final), -1.0, float(dx), lambda x: 2.0 if x < 1.5 * float(tau) else 1.0)
    assert abs(again - float(Fr(n["error"]))) <= float(dx) / 100 + 1e-12


def test_the_measurement_is_of_these_cells_and_is_left_out_without_them(config):
    steps = [(Fr(1, 128), 1)] * 64                                    # to T = 1/2 exactly
    cells = [max(-1.0, min(1.0, (k - 99.5) / 50)) for k in range(200)]
    go = lambda *s, a=-1, b=1, **kw: K.jump_route(edited(config, a, b), log(*s, **kw))
    hexed = [u.hex() for u in cells]
    good = go(*steps, final=hexed)
    other = go(*steps, final=[*hexed[:70], (0.25).hex(), *hexed[71:]])
    assert Fr(good["numbers"]["error"]) != Fr(other["numbers"]["error"])
    assert good["numbers"]["final_sha256"] != other["numbers"]["final_sha256"]
    for r, why in ((go(*steps), "the log has 0 final cells, not 200"), (go(*steps, final=hexed[1:]), "the log has 199 final cells, not 200"),
                   (go(*steps[1:], final=hexed), "the run is incomplete, it stopped before T")):
        assert r["verdict"] == "HOLDS" and "error" not in r["numbers"] and r["numbers"]["error_omitted"] == why
        assert f"No measured error is printed, because {why}. " in r["text"] and "Measured on" not in r["text"]
    # a refused route has no measurement either
    refused = go((Fr(1, 2), 1), final=hexed)
    assert refused["verdict"] == "REFUSED" and not {"error", "error_omitted"} & set(refused["numbers"])
    # above the bound: both numbers stay, the report says so, and the verdict does not change
    bad = go(*steps, final=[(1.0).hex()] * 200)
    n = bad["numbers"]
    assert bad["verdict"] == "HOLDS" and Fr(n["error"]) > Fr(n["bound"]) and "The measured distance is ABOVE the bound" in bad["text"]
    assert n["error_printed"] in bad["text"] and n["bound_printed"] in bad["text"]
    # constant data: the cells are the exact solution
    flat = go(*steps, a=1, b=1, final=[(1.0).hex()] * 200)
    assert flat["numbers"]["error"] == flat["numbers"]["bound"] == "0" and "L1 distance 0 (rounded up) from the exact constant" in flat["text"]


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
                errors.append(K.l1_error(after, Fr(-1), dx, Fr(a), Fr(b), Fr(0), t))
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
