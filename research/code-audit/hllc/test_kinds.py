"""The kind of each reason that blocks an audit, in both halves of the judge. The same on whole audits: test_judge_double.py (a
mismatch, a stop of the check in double, both together) and test_judge_gate.py (a path that is not hit).

    uv run --with pycparser --with sympy==1.13.3 python -m pytest -v -rs research/code-audit/hllc/test_kinds.py
"""
import math

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")

import ieee  # noqa: E402
import judge  # noqa: E402
import judge_join as jj  # noqa: E402
import speeds as sp  # noqa: E402

FINITE, CARRIED = ieee.Reading(True, [(0, [1.0])]), ieee.Reading(False, [(0, [math.inf])])
UNSEEN = {"a swap": {"changes the flux": True, "seen by": [], "seen": False}}


class G:
    """What the judge reads of a gate."""
    function, number_blocked = "f", 1

    def __init__(self, *blocked):
        self.blocked = list(blocked)


def part_a(verdicts, differ=0, gates=()):
    return judge.reasons(verdicts, {"differ": differ, "first": "a state"}, gates)


@pytest.mark.parametrize("reading, audited, other", [
    (ieee.Reading(True, problem="no path has all conditions true"), [1.0], [1.0]), (FINITE, [2.0], [2.0]), (FINITE, [math.nan], [math.nan]),
    (CARRIED, [1.0], [1.0])])
def test_a_reading_that_is_not_the_c(reading, audited, other):
    a = ieee.compare(reading, audited, other)
    assert a.status == ieee.BLOCKED and a.kind == ieee.MISREAD


@pytest.mark.parametrize("audited, other", [([1.0], [1.0]), ([1.0], [math.inf])])
def test_no_kind_without_a_block(audited, other):
    a = ieee.compare(FINITE, audited, other)
    assert a.status != ieee.BLOCKED and a.kind is None


def test_a_state_of_a_gate():
    entry = {"function": "f", "reason": "it differs", "kind": ieee.MISREAD, "inputs": {}}
    (kind, text), = part_a({}, gates=[G(entry)])
    assert kind == "misread" and "'kind'" not in text                       # the text is what it was without kinds


def test_the_comparison_of_part_a():
    assert [k for k, _ in part_a({}, differ=2)] == ["misread"]


def test_a_stop_after_a_mismatch_of_the_joined_pieces():
    def stops():
        raise ValueError("no text of this says misread or double")
    row = jj.attempt(stops, {"misread": ("they differ", {"inputs": {}})})
    assert [k for k, _ in jj.reasons({"(ii-a)": row})] == [k for k, _ in part_a({"(ii-a)": row})] == ["misread"]


@pytest.mark.parametrize("plants", [jj.wiring_plants, lambda x: sp.judge_plants(x, {"verdict": "VERIFIED"})], ids=["wiring", "speeds"])
def test_a_missed_plant(plants):
    row = plants(UNSEEN)
    assert row["verdict"] == "BLOCKED"
    assert jj.kinds({"(iii)": row}) == [k for k, _ in part_a({"(iii)": row})] == ["plant missed"]


def test_a_mismatch_and_a_path_that_is_not_hit_in_one_row():
    row = {"verdict": "BLOCKED", "kind": ieee.MISREAD, "reason": "x", "not hit": ["estimator path 1"]}
    assert jj.kinds({"(ii-a)": row}) == ["misread", "not hit"] and len(jj.reasons({"(ii-a)": row})) == 1


def test_a_stop_alone_is_a_kind_but_does_not_block():
    row = {"verdict": "TESTED", "reason": "x"}
    assert jj.kinds({"(ii-a)": row}, "f: the check in double stopped") == ["double stopped"] and not jj.reasons({"(ii-a)": row})


def test_a_reason_without_a_kind():
    """Nothing is guessed from the text."""
    row = {"verdict": "BLOCKED", "reason": "our reading is not the C"}
    assert [k for k, _ in jj.reasons({"(i)": row})] == ["other"] == [k for k, _ in part_a({}, gates=[G({"reason": "misread"})])]
