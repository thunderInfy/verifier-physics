"""(iii) for an estimator whose own S* is wrong: a plant that moves S* alone. PROPERTIES.md, "(iii) Plants", 31 December 2026.

The C files are our own. Symmetric speeds, min/max of the two sides, do not change when the states are exchanged at the entry.
"""
import os
import sys

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import ieee  # noqa: E402
import judge_join as jj  # noqa: E402
import mapping  # noqa: E402
import own_estimates as own  # noqa: E402
import reading  # noqa: E402
import speeds as sp  # noqa: E402
import wiring as w  # noqa: E402
sys.path[:] = before

ONE, TWO, EST, H13, PLANTS = jj.SPEED_CHECKS
ENTRY = "left and right state at the entry of the estimator"
PUT_IN = "with the textbook S* put in for the code's"
WRONG = ("ml = rl * (left", "ml = rr * (left")
MR = "  mr = rr * (right - ur);"
CASES = {
    "symmetric, wrong": ("min/max", [WRONG]),
    "symmetric, right": ("min/max", []),
    "one-sided, wrong": ("one-sided", [WRONG]),
    "symmetric, wrong on some paths": ("min/max", [(MR, MR + "\n  if (pl > pr) ml = rr * (left - ul);")]),
    "symmetric, S* of the exchanged states": ("min/max", [own.STATES]),
}


@pytest.fixture(scope="module")
def judged(tmp_path_factory):
    """case -> (J, S, samples, verdicts), each judged once."""
    kept = {}

    def get(case):
        if case not in kept:
            name, changes = CASES[case]
            folder = tmp_path_factory.mktemp("solver")
            m = mapping.load(str(own.solver(folder, own.c_file(name, *changes))))
            J, S = w.reading_of(m, 0, str(folder)), reading.read(m, 0)
            given = jj.states_for(J, 60)
            out = jj.judge_speeds(J, S, given)[0]
            for c, v in out.items():
                print(c, v["verdict"], v["reason"])
            kept[case] = J, S, sp.readings(J, S, given)[0], out
        return kept[case]
    return get


def again(judged, case):
    """(iii) once more, for a test that has replaced something."""
    J, S, rs, out = judged(case)
    plants = sp.speed_plants(J, S, rs, out[EST])
    return plants, sp.judge_plants(plants, out[EST])


def test_symmetric_speeds_with_a_wrong_sstar(judged):
    out = judged("symmetric, wrong")[3]
    assert (out[ONE]["verdict"], out[EST]["verdict"]) == ("FAULT", "VERIFIED") and out[ONE]["witness"]
    assert out[PLANTS]["verdict"] == "TESTED", out[PLANTS]["reason"]
    x = out[PLANTS]["plants"][ENTRY]
    assert x["changes the flux"] and x["seen by"] == ["(ii-c)(1)"] and "undoes" not in x
    assert PUT_IN in x["planted in"] and f"{[ENTRY]} only {PUT_IN}" in out[PLANTS]["reason"]
    assert [n for n, x in out[PLANTS]["plants"].items() if PUT_IN in x["planted in"]] == [ENTRY]


def test_the_direction_judged_second(judged):
    """The proofs are then those of the first direction, and (iii) still has to know that (ii-c)(1) is a FAULT."""
    J, S, _, _ = judged("symmetric, wrong")
    given, known = jj.states_for(J, 60), {}

    def fresh():
        return {k: x for k, x in S.items() if k not in ("sstar paths", "speed views", "proved")}
    jj.judge_speeds(J, fresh(), given, known=known)
    second = jj.judge_speeds(J, fresh(), given, known=known)[0]
    assert "same as" in second[ONE] and second[PLANTS]["verdict"] == "TESTED"
    assert PUT_IN in second[PLANTS]["plants"][ENTRY]["planted in"]


@pytest.mark.parametrize("case,one", [("symmetric, right", "VERIFIED"), ("one-sided, wrong", "FAULT"), ("symmetric, wrong on some paths", "FAULT")])
def test_the_ordinary_route_where_it_works(judged, case, one):
    out = judged(case)[3]
    assert (out[ONE]["verdict"], out[PLANTS]["verdict"]) == (one, "TESTED")
    x = out[PLANTS]["plants"][ENTRY]
    assert x["changes the flux"] and x["planted in"] == "the pieces"
    assert ("(ii-d)" if case.startswith("one-sided") else "(ii-c)(1)") in x["seen by"]
    assert PUT_IN not in out[PLANTS]["reason"] and not any("S* put in" in x for x in out[PLANTS]["plants"].values())


def test_a_swap_of_the_code_itself_is_still_undone(judged):
    out = judged("symmetric, S* of the exchanged states")[3]
    x = out[PLANTS]["plants"][ENTRY]
    assert out[ONE]["verdict"] == "FAULT" and out[PLANTS]["verdict"] == "TESTED"
    assert x["undoes"] and x["seen by"] == [] and x["planted in"] == "the pieces"


@pytest.mark.parametrize("case", ["symmetric, wrong", "symmetric, right"])
@pytest.mark.parametrize("answer", [True, False], ids=["always fine", "always wrong"])
def test_a_dead_check_blocks(judged, monkeypatch, case, answer):
    judged(case)
    monkeypatch.setattr(sp, "textbook_star", lambda r: answer)
    plants, row = again(judged, case)
    assert plants[ENTRY]["changes the flux"] and plants[ENTRY]["seen by"] == [] and plants[ENTRY]["planted in"] == "the pieces"
    assert (row["verdict"], row["kind"]) == ("BLOCKED", ieee.PLANT_MISSED) and ENTRY in row["reason"]


@pytest.mark.parametrize("stub", [lambda *_: {"verdict": "VERIFIED"}, lambda *_: {"verdict": "UNKNOWN"}, lambda *_: 1 / 0],
                         ids=["verified", "unknown", "stopped"])
def test_nothing_is_put_in_without_the_fault(judged, monkeypatch, stub):
    judged("symmetric, wrong")
    monkeypatch.setattr(sp, "judge_sstar", stub)
    plants, row = again(judged, "symmetric, wrong")
    assert plants[ENTRY]["seen by"] == [] and row["verdict"] == "BLOCKED"


def test_a_repair_after_the_plant_would_hide_it(judged, monkeypatch):
    """The S* of the states as they are, put in after the exchange, is right again: the plant is then missed."""
    judged("symmetric, wrong")
    real = sp._starred
    monkeypatch.setattr(sp, "_starred", lambda plant, sides: real(plant, ("L", "R")))
    assert again(judged, "symmetric, wrong")[1]["verdict"] == "BLOCKED"


def test_the_row_names_both_kinds():
    seen = {"changes the flux": True, "seen by": ["(ii-c)(1)"], "S* put in": True}
    lost = {"changes the flux": True, "seen by": []}
    row = sp.judge_plants({"one": seen, "two": lost}, {})
    assert row["verdict"] == "BLOCKED" and "no check sees them: ['two']" in row["reason"] and f"['one'] only {PUT_IN}" in row["reason"]
    row = sp.judge_plants({"one": seen, "two": lost}, {"swaps covered": False})
    assert row["verdict"] == "TESTED" and "not seen: ['two']" in row["reason"] and f"['one'] only {PUT_IN}" in row["reason"]
