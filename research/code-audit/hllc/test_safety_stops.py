"""No result depends on the load of the machine: a scan has a fixed number of runs, and a search that meets its safety limit keeps what
it had found, uses it and names the stop (PROPERTIES.md, "Searches and the load of the machine").

    uv run --with pycparser --with sympy==1.13.3 python -m pytest -v -rs research/code-audit/hllc/test_safety_stops.py

A stop is made at a chosen state, so the tests do not depend on the load either."""
import os
import sys
from collections import Counter
from itertools import islice
from types import SimpleNamespace

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import clock  # noqa: E402
import fields_check  # noqa: E402
import hunts  # noqa: E402
import judge  # noqa: E402
import mapping  # noqa: E402
import own_estimates as own  # noqa: E402
import proofs  # noqa: E402
import reading  # noqa: E402
import scan  # noqa: E402
import speeds as sp  # noqa: E402
import wiring as w  # noqa: E402
sys.path[:] = before

FLOOR = ("/* before S* */", own.LINEAR + "  if (ps < 0.00003f) ps = 0.00003f;\n"
         "  if (ps > pl && ps > pr && ps < 1.5f * pl && ps < 1.5f * pr) right = right + al;")
SWAP = [("    sample(ql, qr, dim, at, sl, sm, sr, out);\n", "    sample(ql, qr, dim, at, sr, sm, sl, out);\n")]
STOP = "time limit of 1 s per search reached"


# the scan -------------------------------------------------------------------------------------------------------------
def scanned(folder):
    m = mapping.load(str(own.solver(folder, own.c_file("min/max", FLOOR))))
    J = w.reading_of(m, 0, str(folder))
    return J, w._at(J, "estimator", 0)


def of_scan(J, r, **more):
    notes = []
    found, said = scan.states(J, r, range(len(r["paths"])), notes=notes, **more)
    return found, said, notes


def begun(r):
    """The paths of the other states: one path of the estimator, so that the scan has something left to look for."""
    return {("estimator", tuple(r["fixed"].items())): {0}}


def after(looks):
    """In place of the module `clock`: a limit that is reached when it has been looked at so often."""
    def end(seconds):
        left = iter(range(looks))
        return SimpleNamespace(over=lambda what="": None if next(left, None) is not None else f"time limit of {seconds} s{what} reached")
    return SimpleNamespace(End=end)


def test_a_scan_ends_at_exactly_its_number_of_runs(tmp_path, monkeypatch):
    J, r = scanned(tmp_path)
    monkeypatch.setattr(scan, "RUNS", 700)
    a, b = of_scan(J, r), of_scan(J, r)
    assert a == b and a[0]                                                   # the hits, their states in order, the texts
    assert [x["scan"] for x in a[2]] == ["random states", "constants of the code", "colliding gases"]
    for x in a[2]:
        assert x["runs asked for"] == x["runs done"] == 700 and x["ended"] == "stopped at the 700 runs that each scan has"
        assert x["hits repeat"] is True and x["stopped at time limit"] is False
    assert not fields_check.scans(a[1], a[2])


def test_the_number_is_the_same_for_every_file():
    assert scan.RUNS == 400_000 and scan.SECONDS == 1200


def test_a_scan_at_its_safety_stop(tmp_path, monkeypatch):
    J, r = scanned(tmp_path)
    full = of_scan(J, r, runs=300)[0]
    monkeypatch.setattr(scan, "clock", after(300))
    found, said, notes = of_scan(J, r)
    assert found == full and found
    for x in notes:
        assert x["stopped at time limit"] and x["hits repeat"] is False and x["runs done"] == 300 and x["runs asked for"] == scan.RUNS
        assert x["ended"].startswith("time limit of 1200 s reached") and "another run of the judge may hit other paths" in x["ended"]
    assert not fields_check.scans(said, notes)


def test_the_second_direction_says_what_it_was_given(tmp_path, monkeypatch):
    """The first scan met its safety stop, so the states that the second one starts with may not repeat."""
    J, r = scanned(tmp_path)
    J["shared"], real = {}, scan.clock
    monkeypatch.setattr(scan, "clock", after(300))
    first, note = [], {}
    assert list(w._scanned(J, begun(r), note, first)) and note["hit"] and J["shared"]["states"]
    assert all(x["given states of a stopped scan"] is False and x["hits repeat"] is False for x in first)
    monkeypatch.setattr(scan, "clock", real)
    monkeypatch.setattr(scan, "RUNS", 300)
    second = []
    assert list(w._scanned(J, begun(r), note, second))
    assert all(x["given states of a stopped scan"] is True and x["hits repeat"] is False and not x["stopped at time limit"] for x in second)
    assert "given the states of a scan that met its safety stop" in note["said"]


def test_a_path_shown_empty_before_does_not_end_the_scan(tmp_path, monkeypatch):
    """That it was shown empty depends on a proof with a time limit."""
    J, r = scanned(tmp_path)
    monkeypatch.setattr(scan, "RUNS", 300)
    got = []
    for shown in (range(0), range(100)):
        J["shared"], notes = {"proofs": {k: (True, "x") for k in shown}}, []
        list(w._scanned(J, begun(r), {}, notes))
        got.append(notes)
    assert got[0] == got[1] and got[0]


# the searches of the judge --------------------------------------------------------------------------------------------
def lab(folder, face=()):
    m = mapping.load(str(own.solver(folder, own.c_file("one-sided"), face)))
    S = reading.read(m, m["directions"][0])
    return S, hunts.lab(S, str(folder))


def stop_at(monkeypatch, where, name, n):
    """The call number n + 1 of a function meets the limit. Returns what puts the function back."""
    real, calls = getattr(where, name), []

    def f(*args, **kw):
        calls.append(1)
        if len(calls) > n:
            raise proofs.Late(STOP)
        return real(*args, **kw)
    monkeypatch.setattr(where, name, f)
    return lambda: monkeypatch.setattr(where, name, real)


def test_the_searches_have_a_limit_of_their_own(monkeypatch):
    """`limited` gets the limit of a search, and the text says search."""
    assert judge.LIMITS["search"] == sp.ZEROS == w.SMALL == clock.SEARCH > judge.LIMITS["property"] == w.SEARCH == 300
    got = []
    monkeypatch.setattr(judge, "limited", lambda seconds, f, what: got.append((seconds, what)))
    judge.searched(None)
    assert got == [(clock.SEARCH, "search")]


def test_the_comparison_keeps_what_differs(tmp_path, monkeypatch):
    """The compiled function returned something else at the fourth state: that blocks after a stop too."""
    S, L = lab(tmp_path)
    list(islice(hunts.pool(S, L, "any"), 12))[3]["C"] = (1.0, 2.0, 3.0, 4.0)
    stop_at(monkeypatch, hunts, "inputs", 10)
    r = judge.join_check({"S": S, "L": L})
    assert r["compared before the stop"] == 10 and r["differ"] == 1 and r["first"] and r["message"] == STOP
    assert sum(n for k, n in r["hit"].items() if isinstance(k, int)) == 10


def test_a_jump_at_vacuum_is_kept(tmp_path, monkeypatch):
    S, L = lab(tmp_path)
    J = {"S": S, "L": L, "m": S["map"], "out": {}, "seconds": Counter(), "peak": Counter(), "tell": lambda *_: None}
    for name in ("write", "prove", "rests"):
        monkeypatch.setattr(judge, name, lambda *_, **__: None)
    monkeypatch.setattr(judge, "smooth", lambda J: [])
    judge.v_all(J)
    whole = J["out"]["V4"]
    assert whole["verdict"] == "FACT" and "stopped" not in whole["reason"] + J["out"]["V1 rho = 0"]["reason"]
    told, at, found = hunts.told, hunts.at, []

    def tell(*args, **kw):                                                   # used only for something found
        found.append(told(*args, **kw))
        return found[-1]

    def until(*args):
        if len(found) >= 2:
            raise proofs.Late(STOP)
        return at(*args)
    monkeypatch.setattr(hunts, "told", tell)
    monkeypatch.setattr(hunts, "at", until)
    judge.v_all(J)
    part = J["out"]["V4"]
    assert part["verdict"] == "FACT" and [part["witness"]["before"], part["witness"]["after"]] == found
    assert part["reason"].endswith(f"; the search was stopped: {STOP}")


def test_the_states_with_an_empty_side_are_kept(tmp_path, monkeypatch):
    S, L = lab(tmp_path)
    assert hunts.v1_empty(S, L)[0] > 5
    seen, at = [], hunts.at

    def until(*args):
        if seen and seen[-1][0] == 5:
            raise proofs.Late(STOP)
        return at(*args)
    monkeypatch.setattr(hunts, "at", until)
    assert judge.searched(lambda: hunts.v1_empty(S, L, seen)) == (None, STOP) and seen[-1][0] == 5


def test_the_mirror_count_is_kept(tmp_path, monkeypatch):
    S, L = lab(tmp_path)
    list(hunts.pool(S, L, "any"))
    stop_at(monkeypatch, hunts, "at", 8)
    text = judge.mirrors({"S": S, "L": L})
    assert text.endswith(f" of 8 states (exact formulas); the count was stopped: {STOP}")


def test_a_state_that_a_stop_interrupts_is_drawn_again(tmp_path, monkeypatch):
    """The pool is the same wherever the stop of an earlier search fell."""
    S, L = lab(tmp_path / "a")
    want = [(r["WL"], r["WR"]) for r in hunts.pool(S, L, "any")]
    S, L = lab(tmp_path / "b")
    for n in (3, 0, 7):
        back = stop_at(monkeypatch, hunts, "at", n)
        assert judge.searched(lambda: list(hunts.pool(S, L, "any")))[1] == STOP
        back()
    assert [(r["WL"], r["WR"]) for r in hunts.pool(S, L, "any")] == want


def test_the_floors_and_the_roles_that_were_found_are_kept(tmp_path, monkeypatch):
    assert "at 2 of 9 states" in hunts.wrong_roles(Counter(states=9, wrong=2))[0] and hunts.wrong_roles(Counter(states=9)) == []
    S, L = lab(tmp_path)
    S["floors"] = {"rho": hunts.Q(1, 2), "p": hunts.Q(1, 2)}                 # neither is in the code
    whole = sp.floor_remarks(S, L["entry"])
    assert len(whole) == 2
    stop_at(monkeypatch, sp, "floor_states", 1)
    out = []
    assert judge.searched(lambda: sp.floor_remarks(S, L["entry"], out)) == (None, STOP) and out == whole[:1]


def test_a_witness_found_before_the_stop_is_a_fault(tmp_path):
    S, L = lab(tmp_path, SWAP)
    seen = []

    def until(*args, **kw):
        for x in hunts.h3(*args, **kw):
            seen.append(x)
            yield x
            raise proofs.Late(STOP)
    found, message = judge.collect(until, S, L)
    (k, x), = found.items()
    assert message == STOP and x.cut == STOP and k == seen[0][0] and x.row()["witness"] == seen[0][1]
