"""A trajectory check that was tried and decided nothing leaves a finding (physverify/tools/enclosure.py).

Before, `propose` handed the judge a candidate only when its certificate separated the enclosure from the
observation, so "tried, no conclusion" printed like "never tried". Now the judge records UNKNOWN in both
undecided cases, with the trusted checker's own message: the enclosure overlaps the observation, or the interval
search closed for no step count. Neither path can give REFUTED: the checker answers False for both. No Lean."""

import copy
import json
from pathlib import Path

import pytest

from physverify import judge as J
from physverify.core import NOT_REFUTED, REFUTED, UNKNOWN, VALIDATED, Candidate
from physverify.planner import plan
from physverify.theory import load_evidence, load_theory
from physverify.tools import enclosure

ROOT = Path(__file__).resolve().parents[1]
PENDULUM = json.loads((ROOT / "data/synthetic/pendulum-90deg-SYNTHETIC.json").read_text())
OVERLAPS = "enclosure overlaps the observation (no conclusion)"
NOT_CLOSED = "interval search did not close for 200 or 800 steps (no conclusion)"
CLAIM = "no trajectory from pendulum-90deg-SYNTHETIC's initial box is inside the observed box {'th': 'th1'} at t = "


@pytest.fixture(autouse=True)
def no_lean(monkeypatch):
    monkeypatch.setattr(J.lean_backend, "check", lambda *a, **k: J.lean_backend.LeanResult(False, set(), "no Lean here"))


def _judge(theory: str, evidence: dict):
    th, ev = load_theory(ROOT / "theories" / f"{theory}.json"), [load_evidence(evidence)]
    cands = [c for c in plan(th, ev) if c.tool == "enclosure"]
    return J.judge(th, ev, cands), cands


def _with(**edits) -> dict:
    ev = copy.deepcopy(PENDULUM)
    for k, v in edits.items():
        if k == "t_obs":
            ev["trajectory"]["t_obs"] = v
        else:
            ev["quantities"][k]["bounds"] = v
    return ev


def test_the_refutation_is_what_it_was():
    """The linear pendulum against the 90-degree swing: one REFUTED finding from the 200-step certificate."""
    r, (c,) = _judge("pendulum-linear", PENDULUM)
    assert r.verdict == REFUTED and [(f.tool, f.status, f.guarantee) for f in r.findings] == [("enclosure", REFUTED, VALIDATED)]
    assert len(c.proof["boxes"]) == 200 and c.note == "200 Taylor-2 steps"
    assert r.findings[0].detail.startswith("replayed 200 steps: th(t_obs) ∈ [")


def test_an_observed_box_wide_enough_to_overlap_gives_unknown_with_the_checkers_message():
    """The same false theory, but the observed angle is only known to lie in [-2, 2]: no step count separates.
    The finest certificate that closed (800 steps) is handed over; the judge replays it and records UNKNOWN."""
    r, (c,) = _judge("pendulum-linear", _with(th1=["-2", "2"]))
    assert len(c.proof["boxes"]) == 800
    (f,) = r.findings
    assert (f.tool, f.status, f.detail) == ("enclosure", UNKNOWN, OVERLAPS) and f.claim == CLAIM + "1"
    assert r.verdict == NOT_REFUTED
    assert J.render(r).splitlines() == [
        "## Pendulum, linearised (claims validity at all amplitudes): NOT_REFUTED",
        f"- [UNKNOWN] (enclosure; guarantee sought: validated-numeric) {CLAIM}1",
        "    " + OVERLAPS]


def test_a_true_theory_reads_not_refuted_with_the_unknown_line():
    r, (c,) = _judge("pendulum-nonlinear", PENDULUM)
    assert r.verdict == NOT_REFUTED and [(f.status, f.detail) for f in r.findings] == [(UNKNOWN, OVERLAPS)]
    assert len(c.proof["boxes"]) == 800
    lines = J.render(r).splitlines()
    assert lines[0].endswith(": NOT_REFUTED") and lines[1].startswith("- [UNKNOWN] (enclosure; guarantee sought: ")
    assert "- no tool found a refutation" not in lines


def test_a_search_that_closes_for_no_step_count_gives_the_did_not_close_finding():
    """Observed after 1000 s instead of 1 s: the steps are 5 s and 1.25 s, far beyond the pendulum's time scale
    (about 0.3 s), and the Picard iteration does not close for either. The candidate is the search's report,
    not a certificate; the checker's message says so and the theory is not refuted."""
    ev = _with(t_obs="1000")
    th = load_theory(ROOT / "theories/pendulum-linear.json")
    sys_, P, X0, _, t_obs = enclosure._setup(th, load_evidence(ev))
    assert [enclosure._search(sys_, X0, P, t_obs / n, n, th.regime) for n in enclosure.STEPS] == [None, None]
    r, (c,) = _judge("pendulum-linear", ev)
    assert c.proof == {"not_closed": [200, 800]} and c.note == ""
    (f,) = r.findings
    assert (f.tool, f.status, f.detail, f.claim) == ("enclosure", UNKNOWN, NOT_CLOSED, CLAIM + "1000")
    assert r.verdict == NOT_REFUTED
    assert J.render(r).splitlines()[1:] == [
        f"- [UNKNOWN] (enclosure; guarantee sought: validated-numeric) {CLAIM}1000", "    " + NOT_CLOSED]


def test_a_right_hand_side_undefined_on_the_box_gives_the_did_not_close_finding():
    """A step box on which a denominator may vanish is Unsafe for the search too (here th - th, at every state)."""
    th = load_theory({**json.loads((ROOT / "theories/pendulum-linear.json").read_text()), "name": "undefined"})
    th.dynamics[1]["w"] = enclosure.parse("-(g/L)*th + 1/(th - th)")
    ev = [load_evidence(PENDULUM)]
    (c,) = enclosure.propose(th, ev)
    assert c.proof == {"not_closed": [200, 800]}
    r = J.judge(th, ev, [c])
    assert r.verdict == NOT_REFUTED and [(f.status, f.detail) for f in r.findings] == [(UNKNOWN, NOT_CLOSED)]


def test_the_search_report_can_never_refute():
    """Whatever an untrusted planner puts beside or inside the report, the checker answers False: with the
    report's message for a well-formed one, as a failed certificate otherwise. A real certificate with the key
    added is not replayed either."""
    th, ev = load_theory(ROOT / "theories/pendulum-linear.json"), load_evidence(PENDULUM)
    numeric = {"theory": th, "evidence": ev}
    (good,) = enclosure.propose(th, [ev])
    assert enclosure.check_certificate(numeric, good.proof)[0] is True
    assert enclosure.check_certificate(numeric, {"not_closed": [200, 800]}) == (False, NOT_CLOSED)
    assert enclosure.check_certificate(numeric, {"not_closed": [50]}) == \
        (False, "interval search did not close for 50 steps (no conclusion)")
    for bad in ({**good.proof, "not_closed": [200, 800]}, {"not_closed": []}, {"not_closed": "REFUTED"},
                {"not_closed": [200, "800"]}, {"not_closed": [True]}, {"not_closed": [-1]}, {"not_closed": None}):
        ok, why = enclosure.check_certificate(numeric, bad)
        assert ok is False and why == "certificate failed: not a certificate and not a search report", bad
    for proof in ({"not_closed": [200, 800]}, {**good.proof, "not_closed": [200]}, None, {}, {"h": "1/200", "boxes": []}):
        r = J.judge(th, [ev], [Candidate("evil", "trajectory_vs_evidence", {"evidence": ev.id}, proof)])
        assert r.verdict == NOT_REFUTED and [f.status for f in r.findings] == [UNKNOWN], proof


def test_out_of_regime_is_still_its_own_finding():
    """Certificate None stays what it was: the theory makes no claim about this evidence."""
    spec = json.loads((ROOT / "theories/pendulum-linear.json").read_text())
    th = load_theory({**spec, "regime": {"th": ["-1/2", "1/2"]}})
    ev = [load_evidence(PENDULUM)]
    (c,) = enclosure.propose(th, ev)
    assert c.proof is None
    r = J.judge(th, ev, [c])
    assert r.verdict == NOT_REFUTED and [f.status for f in r.findings] == ["OUT_OF_REGIME"]


def test_the_mercury_verdicts_are_what_they_were():
    """The README's refutation (r^-2.1 against ten days of Mercury) and Newtonian gravity on the same data, which
    passes and now says that the check was tried."""
    from physverify import registry
    ev = registry.load([str(ROOT / "data/trajectory-mercury-10d.json")], registry.DEFAULT_ALPHA)
    th = load_theory(ROOT / "theories/power-law-2.1.json")
    r = J.judge(th, ev, [c for c in plan(th, ev) if c.tool == "enclosure"])
    assert r.verdict == REFUTED and [f.status for f in r.findings] == [REFUTED]
    assert r.findings[0].detail.startswith("replayed 200 steps: x(t_obs) ∈ [-5.70789e+10, -5.70727e+10], "
                                           "observed [-5.89517e+10, -5.89507e+10]")
    th = load_theory(ROOT / "theories/newton-gravity.json")
    r = J.judge(th, ev, [c for c in plan(th, ev) if c.tool == "enclosure"])
    assert r.verdict == NOT_REFUTED and [(f.status, f.detail) for f in r.findings] == [(UNKNOWN, OVERLAPS)]
