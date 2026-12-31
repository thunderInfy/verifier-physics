"""The searches by order, side by side, at small sizes and for exact zeros run under the limits of time and memory, and the record that
is written as it comes has what they found and why they stopped (PROPERTIES.md, "Limits of memory").

    uv run --with pycparser --with sympy==1.13.3 python -m pytest -v -rs research/code-audit/hllc/test_search_limits.py

Each search is replaced by one that grows, or goes on, without end. The limits are small ones."""
import json
import os
import sys
import time

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import clock  # noqa: E402
import judge  # noqa: E402
import judge_join as jj  # noqa: E402
import mapping  # noqa: E402
import own_estimates as own  # noqa: E402
import reading  # noqa: E402
import records  # noqa: E402
import sides  # noqa: E402
import speeds as sp  # noqa: E402
import tiny  # noqa: E402
import wiring as w  # noqa: E402
sys.path[:] = before
MB = 2**20
PLANT = ("  } else if (ur + ar <= at) {\n", "    if (rho <= 0.0f) {\n    rho = 0.0f;\n    un = 0.0f;\n    ut = 0.0f;\n    p = 0.0f;\n  }\n"
         "  } else if (ur + ar <= at) {\n")                       # only underflow takes this branch

CALL = "    estimate(ql, qr, dim, &sl, &sm, &sr);\n"
CLIP = CALL + "    if (sl > 0.0f) sl = 0.0f;\n    if (sr < 0.0f) sr = 0.0f;\n"         # a path that asks for both needs the proof side by side


def grow(*_):
    held = []
    while len(held) < 3000:
        held.append(bytearray(b"x") * MB)
        for _ in range(20000):
            pass
    raise AssertionError("no limit of memory")


def go_on(*_):
    end = time.process_time() + 60
    while time.process_time() < end:
        pass
    raise AssertionError("no limit of time")


BOTH = pytest.mark.parametrize("endless, cause", [(grow, w.MEMORY), (go_on, w.LIMIT)])


@pytest.fixture
def small(monkeypatch):
    """300 MB more than now, and 2 seconds."""
    for name in ("ORDER", "SEARCH", "PROOF", "SMALL"):
        monkeypatch.setattr(w, name, 2)
    monkeypatch.setattr(sp, "ZEROS", 2)
    with clock.watched(soft=clock.resident() + 300 * MB):
        yield


def solver(folder, estimate="one-sided", face=()):
    path = str(own.solver(folder, own.c_file(estimate), face=face))
    m = mapping.load(path)
    return path, w.reading_of(m, 0, str(folder / "built")), reading.read(m, 0)


@BOTH
def test_order(tmp_path, small, monkeypatch, endless, cause):
    """The path is not called empty by a comparison that was stopped, and the reason names the stop."""
    _, J, S = solver(tmp_path / "s")
    monkeypatch.setattr(w, "_by_order", endless)
    r = w._at(J, "sampler", J["axis"])
    fixed = tuple(r["fixed"].items())
    monkeypatch.setattr(w, "_empty_by_proof", lambda *a: w.NOT_FOUND)
    why = w._empty(J, S, "sampler", fixed, 0, r["paths"][0], False)
    assert why is not True and why.cause == cause and "by order" in why and w.NOT_FOUND in why
    monkeypatch.setattr(w, "_empty_by_proof", lambda *a: True)                 # the other proofs are still tried
    assert w._empty(J, S, "sampler", fixed, 0, r["paths"][0], False) is True and not J.get("by order")


@BOTH
def test_side_by_side(tmp_path, small, monkeypatch, endless, cause):
    _, J, S = solver(tmp_path / "s", "pressure, two rarefactions", [(CALL, CLIP)])
    J["S"] = S
    monkeypatch.setattr(sides, "no_state", endless)
    monkeypatch.setattr(w, "_no_state", lambda *a: False)
    got = [w._empty(J, S, "entry", (), k, p, False) for k, p in enumerate(J["entry"]["paths"])]
    late = [x for x in got if x is not True and "side by side" in x]
    assert late and all(x.cause == cause for x in late) and not J.get("by sides")


@BOTH
def test_small_sizes_keep_what_was_found(tmp_path, small, monkeypatch, endless, cause):
    """The search is stopped after its first hit. The path is run and counted, and the row tells both."""
    monkeypatch.setattr(w, "SMALL", 40)
    _, J, S = solver(tmp_path / "s", face=[PLANT])
    search = tiny.states

    def states(wanted, kind, g, build, run, *more):
        def until(env):
            got = run(env)
            return endless() if got[1] and wanted & got[0] else got
        return search(wanted, kind, g, build, until, *more)
    monkeypatch.setattr(tiny, "states", states)
    out = w.as_joined(J, jj.states_for(J, 5), S, True)
    row = out["small sizes"]
    assert row["found"] and row["stopped"]["cause"] == cause and row["runs"] > 0
    assert f"{len(row['found'])} found, stopped: " in out["reason"]
    assert "only the arithmetic of floats" in out["reason"]
    json.dumps(jj.plain(out))


@BOTH
def test_exact_zeros(small, monkeypatch, endless, cause):
    """The states that others found are judged all the same."""
    seen = []
    monkeypatch.setattr(sp, "exact_zeros", endless)
    monkeypatch.setattr(sp, "judge_division", lambda J, S, rs, zero, found: seen.append(zero) or {"verdict": "TESTED", "reason": "r"})
    row = sp.division({}, {}, [], ["a state"], {})
    assert seen == [["a state"]] and row["exact zeros"]["stopped"]["cause"] == cause and row["exact zeros"]["found"] == 0
    assert "search for exact zeros was stopped" in row["reason"]


class Enough(BaseException):
    """Ends the run from outside, like a kill."""


def test_the_record_so_far_has_what_the_searches_found(tmp_path):
    """Before the first property is proved."""
    path, _, _ = solver(tmp_path / "s", face=[PLANT])
    out = tmp_path / "out.json"

    def progress(record):
        records.write(out, record)
        if record.get("in progress"):
            raise Enough
    with pytest.raises(Enough):
        judge.judge(path, progress)
    now = json.loads(out.read_text())["in progress"]
    joining = now["joining"]
    assert not now["verdicts"] and joining["(ii-a)"]["small sizes"]["found"] and joining["(ii-a)"]["small sizes"]["stopped"] is None
    assert joining["H13 at the speeds"]["exact zeros"]["stopped"] is None and "never run" in json.dumps(joining["(ii-a)"]["counts"])


@pytest.mark.parametrize("name", ["test_order", "test_exact_zeros"])
def test_a_search_without_limits_is_caught(tmp_path, small, monkeypatch, name):
    """Planted: `limited` calls the search and nothing else."""
    monkeypatch.setattr(w, "limited", lambda J, what, f, seconds: (f(), None))
    more = () if name == "test_exact_zeros" else (tmp_path,)

    def endless(*_):
        raise AssertionError("no limit")
    with pytest.raises(AssertionError, match="no limit"):
        globals()[name](*more, small, monkeypatch, endless, w.MEMORY)
