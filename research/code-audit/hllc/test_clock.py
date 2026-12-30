"""The time limits (clock.py): they count the CPU seconds of this process, with a limit of clock time behind each one.

    uv run --with pycparser --with sympy==1.13.3 python -m pytest -v -rs research/code-audit/hllc/test_clock.py
"""
import os
import signal
import subprocess
import sys
import time
import types

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import clock  # noqa: E402
import judge  # noqa: E402
import proofs  # noqa: E402
import scan  # noqa: E402
import speeds as sp  # noqa: E402
sys.path[:] = before


def compute(seconds=60):
    end = time.process_time() + seconds
    while time.process_time() < end:
        pass
    return "done"


def rest(seconds=3):
    time.sleep(seconds)
    return "done"


def child():
    subprocess.run(["sleep", "60"], check=True)


def in_judge(f):
    return judge.limited(1, f)


def in_a_path(f):
    """The limit of a path, inside a longer one of the property."""
    r, message = judge.limited(50, lambda: proofs.per_path([{"k": 0}], lambda p: (f(), "")))
    assert message is None
    return (r[0][0], None) if r[0][0] else (None, r[0][1])


def in_a_step(f):
    return sp.timed({}, "x", f, 1)


ALL = pytest.mark.parametrize("run", [in_judge, in_a_path, in_a_step])


@pytest.fixture(autouse=True)
def quiet(monkeypatch):
    monkeypatch.setitem(judge.LIMITS, "path", 1)
    monkeypatch.setattr(proofs, "GRACE", 0)
    yield
    assert [signal.getitimer(t)[0] for _, t in clock.TIMERS] == [0, 0]       # no limit is left behind


@ALL
def test_waiting_is_not_counted(run):
    assert run(rest) == ("done", None)


@ALL
def test_computing_is_stopped(run):
    r, message = run(compute)
    assert r is None and message.startswith("time limit of 1 s")


@ALL
def test_a_child_that_hangs_is_stopped_by_the_clock(run, monkeypatch):
    monkeypatch.setattr(clock, "FACTOR", 2)
    t = time.monotonic()
    r, message = run(child)
    assert r is None and time.monotonic() - t < 30
    assert message.startswith("clock limit of 2 s") and message.endswith("the machine was busy or a child process hung")


def test_the_grace_has_the_same_factor(monkeypatch):
    """With the same 5 s on both clocks, a limit of 1 s was 6 s of CPU and 15 s of clock time: the clock ended it on a busy machine."""
    monkeypatch.setattr(proofs, "GRACE", 5)
    cpu, by_clock = proofs.grace(clock.End(1).seconds)
    assert cpu == 6 and by_clock == clock.FACTOR * cpu


def steps(wait):
    def hunt():
        while True:
            wait(0.3)
            yield 0, {}
    return hunt


def test_a_search(monkeypatch):
    monkeypatch.setitem(judge.LIMITS, "property", 1)
    monkeypatch.setattr(proofs, "GRACE", 50)                                 # so the search itself looks at the time
    found, message = judge.collect(steps(compute))
    assert message == "time limit of 1 s per search reached" and found[0].cut == message
    monkeypatch.setattr(clock, "FACTOR", 2)
    found, message = judge.collect(steps(rest))
    assert message.startswith("clock limit of 2 s per search reached: ") and found[0].seen >= 2


@pytest.mark.parametrize("wait, text", [(compute, "time limit of 1 s reached"), (rest, "clock limit of 2 s reached: ")])
def test_a_scan(monkeypatch, wait, text):
    if wait is rest:                                                         # a busy machine gives us less than half a CPU
        monkeypatch.setattr(clock, "FACTOR", 2)
    s = object.__new__(scan.Scan)
    s.found, s.runs, s.kind, s.g = {}, 0, "float", 1.4

    def tree(*_):
        wait(0.3)
        raise OverflowError                                                  # a state without a path
    s.env, s.tree, s.still = tree, {}, []
    s.run([0], seconds=1)
    assert s.ended.startswith(text)


# one limit inside another ---------------------------------------------------------------------------------------------
def test_an_outer_limit_goes_on_after_an_inner_one():
    """It was lost: the inner one set the same timer to 0 at its end."""
    def f():
        assert sp.timed({}, "x", lambda: compute(0.3), 0.8) == ("done", None)
        return compute()
    t = time.process_time()
    r, message = judge.limited(1, f)
    assert r is None and message == "time limit of 1 s per property reached"
    assert time.process_time() - t < 1.6                                      # the time of the inner one was counted


def test_an_outer_limit_that_ends_first():
    """The inner one neither delays it nor takes it for its own."""
    after = []

    def f():
        after.append(sp.timed({}, "x", compute, 30))
    assert judge.limited(1, f) == (None, "time limit of 1 s per property reached") and not after
    r, message = sp.timed({}, "outer", lambda: after.append(sp.timed({}, "inner", compute, 30)), 1)
    assert r is None and message == "time limit of 1 s reached" and not after


def test_an_inner_limit_that_ends_first():
    got = judge.limited(20, lambda: sp.timed({}, "x", compute, 1))
    assert got == ((None, "time limit of 1 s reached"), None)


# the report -----------------------------------------------------------------------------------------------------------
def test_the_report_says_which_seconds(tmp_path, monkeypatch):
    m = {"sha256": "", "build": None, "notes": [], "directions": [0]}
    monkeypatch.setattr(judge, "mapping", types.SimpleNamespace(load=lambda p: m))
    monkeypatch.setattr(judge.wiring, "audited_flags", lambda m: [])

    def direction(m, d, build, memory):
        rest(1)
        return {"direction": d, "verdicts": {}}
    monkeypatch.setattr(judge, "judge_direction", direction)
    r = judge.judge("x.json")
    assert r["limits_in_seconds"] == judge.LIMITS and r["limits_count"].startswith("CPU seconds of this process")
    for x in (r, r["directions"][0]):
        assert x["seconds"] >= 1 > x["cpu_seconds"]
