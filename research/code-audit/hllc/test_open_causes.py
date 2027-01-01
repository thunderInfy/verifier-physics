"""The fields of (ii-a) that a program reads: why a path is open, which scans stopped at a limit, and the counts.

The estimators are ours. `fields_check.py` compares the fields with the texts, here and on the records of real runs.
"""
import copy
import functools
import json
import os
import sys

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import fields_check  # noqa: E402
import judge  # noqa: E402
import judge_join as jj  # noqa: E402
import mapping  # noqa: E402
import own_estimates as own  # noqa: E402
import reading  # noqa: E402
import scan  # noqa: E402
import speeds  # noqa: E402
import wiring as w  # noqa: E402
sys.path[:] = before

NO_PROOF = "  if (pl * pl * pl * pl + pr * pr * pr * pr < pl * pl * pl * pr) right = right + al;"     # holds nowhere
EMPTY = "  if (0.5f * (pl + pr) > pl && 0.5f * (pl + pr) > pr) right = right + al;"                  # shown empty
KEYS = {"piece", "fixed", "path", "cause", "text"}


def joined(folder, branch, few=None):
    """The row of (ii-a) as it is in a record. few: with this many states only, so paths of every piece are not hit."""
    m = mapping.load(str(own.solver(folder, own.c_file("min/max", ("/* before S* */", branch)))))
    J, S = w.reading_of(m, 0, str(folder)), reading.read(m, 0)
    row = json.loads(json.dumps(jj.plain(w.as_joined(J, jj.states_for(J, 60)[:few], S, True))))
    print(row["verdict"], row["open paths"], row["scans"], row["counts"], sep="\n")
    assert fields_check.disagree(row) == []
    return row


def slow(monkeypatch, piece, f):
    """The proofs for this piece do f instead of their work, under a limit of 0.2 s."""
    real, mark = speeds.timed, "path " if piece == "estimator" else f"{piece} path "

    def timed(J, what, g, seconds):
        return real(J, what, f, 0.2) if what.startswith(mark) else real(J, what, g, seconds)
    monkeypatch.setattr(speeds, "timed", timed)


def spin():
    while True:
        pass


def stop():
    raise ValueError("a time limit of our own making")


@pytest.mark.parametrize("piece", ["estimator", "vacuum_solution"])
@pytest.mark.parametrize("f, cause", [(spin, "time limit"), (stop, "error"), (lambda: False, "no proof found")])
def test_the_cause_of_an_open_path(tmp_path, monkeypatch, piece, f, cause):
    """A path forced over the limit, one whose proof raises (with a text that speaks of a time limit), one without a proof."""
    monkeypatch.setattr(scan, "QUIET", 1)
    slow(monkeypatch, piece, f)
    row = joined(tmp_path, EMPTY, few=None if piece == "estimator" else 1)
    mine = [x for x in row["open paths"] if x["piece"] == piece]
    assert row["verdict"] == "UNKNOWN" and mine and all(set(x) == KEYS and x["cause"] == cause for x in mine)
    assert cause != "error" or all("ValueError: a time limit of our own making" in x["text"] for x in mine)


def test_an_open_path_of_the_entry_function(tmp_path, monkeypatch):
    def not_known(*a):
        raise w.R.Unproved("not known")
    monkeypatch.setattr(scan, "QUIET", 1)
    monkeypatch.setattr(w, "_view", not_known)
    row = joined(tmp_path, EMPTY, few=1)
    mine = [x for x in row["open paths"] if x["piece"] == "entry"]
    assert mine and all((x["fixed"], x["cause"], x["text"]) == ({}, "error", "undecided: not known") for x in mine)


def test_a_path_with_no_proof(tmp_path, monkeypatch):
    """The real prover, nothing replaced. The counts are in the report, and paths never run have a name of their own there."""
    monkeypatch.setattr(scan, "QUIET", 2)
    row = joined(tmp_path, NO_PROOF)
    assert row["verdict"] == "UNKNOWN" and {(x["piece"], x["cause"]) for x in row["open paths"]} == {("estimator", "no proof found")}
    assert [x["path"] for x in row["open paths"]] == sorted(map(int, row["open"]))
    x = next(x for x in row["counts"] if x["piece"] == "estimator")
    line = f"{x['hit']} hit, {x[w.NEVER_RUN]} never run, empty over the reals, {x['open']} open, {x['in all']} in all"
    mine = [y for y in w.ran(row) if y.startswith("estimator")]
    assert x["open"] == len(row["open paths"]) and len(mine) == 1 and mine[0].endswith(line)
    row["skipped inputs"] = 0
    assert f"paths of {mine[0]}" in jj.show({"file": "f", "gcc": "", "notes": [], "directions": {0: {"verdicts": {"(ii-a)": row}}}})
    assert f"paths of {mine[0]}" in judge.summary({"mapping": "m", "compiler": "", "flags": [], "build": None, "directions": [
        {"direction": 0, "verdicts": {}, "joining": {"(ii-a)": row}}]})


def test_the_cause_goes_with_the_proof_to_the_other_direction(tmp_path, monkeypatch):
    m = mapping.load(str(own.solver(tmp_path, own.c_file("min/max", ("/* before S* */", EMPTY)))))
    J, S = w.reading_of(m, 0, str(tmp_path)), reading.read(m, 0)
    J["shared"], r = {}, w._at(J, "estimator", 0)

    def ask():
        return w._empty(J, S, "estimator", tuple(r["fixed"].items()), 0, r["paths"][0], True)
    slow(monkeypatch, "estimator", spin)
    assert ask().cause == "time limit"
    slow(monkeypatch, "estimator", stop)
    assert ask().cause == "time limit"


def test_a_reason_carries_only_the_three_causes():
    inner = w.Reason("a", w.LIMIT)
    assert [w.Reason("b", x).cause for x in (inner, w.ERROR, None, "time limit of 30 s reached")] == [
        w.LIMIT, w.ERROR, w.NO_PROOF, w.NO_PROOF]


def test_a_scan_over_its_limit(tmp_path, monkeypatch):
    monkeypatch.setattr(scan, "states", functools.partial(scan.states, seconds=0.02))
    row = joined(tmp_path, NO_PROOF.replace("if (", "if (pl > 0.5f && "))
    assert [(x["scan"], x["ran"], x["stopped at time limit"], x["stopped at constant limit"]) for x in row["scans"]] == [
        ("random states", True, True, False), ("constants of the code", True, True, False), ("colliding gases", True, True, False)]
    assert row["scans"][1]["constants used"] == [0.5] and row["scans"][1]["paths not hit"]


def test_a_scan_within_its_limits(tmp_path, monkeypatch):
    monkeypatch.setattr(scan, "QUIET", 1)
    row = joined(tmp_path, NO_PROOF)
    assert row["scans"] and not any(x["stopped at time limit"] or x["stopped at constant limit"] for x in row["scans"])


def test_more_than_eight_constants(tmp_path, monkeypatch):
    """Ten constants in one chain: eight are used, two are named, the time limit is not reached."""
    assert scan.MOST == 8
    monkeypatch.setattr(scan, "QUIET", 1)
    chain = "  if (pl * pl < -1.0f) right = right + al;\n" + "".join(
        f"  else if (pl == {k}.5f) right = right + {k}.0f * al;\n" for k in range(1, 11))
    row = joined(tmp_path, chain)
    x = row["scans"][1]
    assert x["stopped at constant limit"] and not x["stopped at time limit"]
    assert x["constants used"] == [k + 0.5 for k in range(1, 9)] and x["constants left out"] == [9.5, 10.5]


def test_the_comparison_notices_a_wrong_field(tmp_path, monkeypatch):
    """Each field changed in turn: `fields_check.disagree` says so."""
    monkeypatch.setattr(scan, "QUIET", 1)
    row = joined(tmp_path, NO_PROOF)

    def change(f):
        x = copy.deepcopy(row)
        f(x)
        return fields_check.disagree(x)
    assert change(lambda x: x["open paths"][0].update(cause="time limit"))
    assert change(lambda x: x["open paths"].pop())
    assert change(lambda x: x["scans"][0].update({"stopped at time limit": True}))
    assert change(lambda x: x["scans"].clear())
    assert change(lambda x: x["counts"][-1].update(hit=99))
    assert fields_check.disagree({"verdict": "BLOCKED", "reason": "stopped"}) is None


def test_the_line_of_a_report():
    counts = [{"piece": "estimator", "fixed": {"dir": 1}, "hit": 34, w.NEVER_RUN: 30, "open": 0, "in all": 64}]
    assert w.ran({"counts": counts}) == ["estimator (dir = 1): 34 hit, 30 never run, empty over the reals, 0 open, 64 in all"]
