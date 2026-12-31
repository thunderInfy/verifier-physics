"""A path of the estimator that a state reaches is never said to be empty: `empty_control.py` on small estimators of our own.

The prover is asked about the paths that states hit, with and without a floor on the pressure and with states that form vacuum.
The last tests put a wrong step into the prover: the control has to notice it.
"""
import functools
import os
import sys
from fractions import Fraction as Q

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import empties  # noqa: E402
import empty_control as ec  # noqa: E402
import judge_join as jj  # noqa: E402
import mapping  # noqa: E402
import own_estimates as own  # noqa: E402
import reading  # noqa: E402
import reals as R  # noqa: E402
import wiring as w  # noqa: E402
sys.path[:] = before

FIRST = [("  if (empties(ql, qr, dim)) {\n", "  estimate(ql, qr, dim, &sl, &sm, &sr);\n  if (empties(ql, qr, dim)) {\n"),
         ("  } else {\n    estimate(ql, qr, dim, &sl, &sm, &sr);\n", "  } else {\n")]      # the estimator before the vacuum test
FLOOR = ("if (ps < 0.0f) ps = 0.0f;", "if (ps < 0.001f) ps = 0.001f;")
EQUAL = (own.BEFORE, "  if (pl <= pr && pr <= pl) right = right + al;")           # a path that only pL = pR takes
CASES = {  # name: (estimator, its changes, changes of the entry function, kinds of states that reach it)
    "no floor": (own.P, [], [], {"novac"}),
    "equal pressures": ("one-sided", [EQUAL], [], {"novac"}),
    "floor": (own.P, [FLOOR], [], {"novac"}),
    "floor, vacuum": (own.P, [FLOOR], FIRST, {"novac", "vac"}),
}
G = Q(5, 3)
LOW = [((Q(1), Q(0), Q(0), p), (Q(1), Q(0), Q(0), q)) for p in (Q(1, 4096), Q(1, 2048)) for q in (Q(1, 4096), Q(1, 2048), Q(1))]
APART = [((Q(1), -Q(v), Q(0), Q(1)), (Q(1), Q(v), Q(0), Q(q))) for v in (1, 2, 3, 5, 20) for q in (1, 2)]


@pytest.fixture(scope="module")
def read(tmp_path_factory):
    @functools.lru_cache(maxsize=None)
    def go(name):
        estimate, changes, face, _ = CASES[name]
        folder = tmp_path_factory.mktemp("s")
        m = mapping.load(str(own.solver(folder / "s", own.c_file(estimate, *changes), face=face)))
        J, S = w.reading_of(m, 0, str(folder)), reading.read(m, 0)
        found, count = ec.hits(J, [*jj.states_for(J, 60), *w.inputs_for(J, LOW + APART)])
        assert set(count) <= {"equal in both builds", "skipped"}
        return J, S, {key: envs[:20] for key, envs in found.items()}
    return go


def fresh(S):
    """S without the results that earlier proofs left in it."""
    return {n: x for n, x in S.items() if n not in ("settings", "nine", "everywhere")}


@pytest.mark.parametrize("name", CASES)
def test_no_path_that_is_hit_is_said_to_be_empty(read, name):
    J, S, found = read(name)
    rows = ec.control(J, S, found)
    print([(r["path"], r["kind"], r["states"], r["exact"], r["answers"]) for r in rows])
    assert {(r["path"], r["kind"]) for r in rows} == set(found) and {kind for _, kind in found} == CASES[name][3]
    assert all(r["exact"] for r in rows)                                        # not only rounded states
    assert all(a == ("gave up", None) for r in rows for a in r["answers"].values())


def broken(monkeypatch, wrong):
    """The prover reads each condition of a path with another comparison. The rest of the judge keeps the right one."""
    right = R.compare

    class Wrong:
        def __getattr__(self, name):
            return getattr(R, name)

        def compare(self, op, x):
            return right(wrong.get(op, op), x)
    monkeypatch.setattr(empties, "R", Wrong())


def test_a_comparison_turned_round_is_noticed(read, monkeypatch):
    J, S, found = read("no floor")
    broken(monkeypatch, {">": "<", "<": ">", ">=": "<=", "<=": ">="})
    rows = ec.control(J, fresh(S), found)
    wrong = [r for r in rows if r["wrong"]]
    print([(r["path"], r["kind"], r["answers"]) for r in wrong])
    assert any(r["answers"]["empties.no_state"][0] == "empty" for r in wrong)


def test_at_least_taken_as_above_is_noticed(read, monkeypatch):
    """"At least" is taken as "above": the states with equality are lost."""
    J, S, found = read("equal pressures")
    broken(monkeypatch, {">=": ">", "<=": "<"})
    rows = ec.control(J, fresh(S), found)
    print([(r["path"], r["kind"], r["answers"], len(r["wrong"])) for r in rows])
    assert any(r["wrong"] and r["answers"]["empties.no_state"][0] == "empty" for r in rows)


def test_what_rounding_turns_is_explained(read):
    """At an input that takes another path in exact arithmetic, `explain` names the condition and both its sides."""
    J, S, found = read("no floor")
    A = w._anywhere(S)
    (k, _), envs = next(iter(found.items()))
    other = next(n for n in range(len(A["est"][0]["paths"])) if n != k)
    exact = [env for env in envs if not ec.explain(A, A["est"][0], k, env)]
    why = ec.explain(A, A["est"][0], other, exact[0])
    assert why and all(what == "rounding" and x != y for what, _, x, y in why)


def test_the_kind_of_a_state_is_exact():
    """2 (aL + aR)/(g - 1) = uR - uL is vacuum; a little less is not. With g = 5/3 and a = 1 the front is at 6."""
    side = lambda u: (Q(5, 3), Q(u), Q(0), Q(1))  # noqa: E731
    assert [ec.kind_of(G, side(0), side(u)) for u in (-9, 0, 6 - Q(1, 10**40), 6, 7)] == ["novac"] * 3 + ["vac"] * 2
    assert ec.kind_of(G, (Q(1), Q(0), Q(0), Q(0)), side(0)) is None
