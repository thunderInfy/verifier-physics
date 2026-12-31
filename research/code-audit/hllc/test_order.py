"""Paths whose conditions contradict each other by order alone: `order.py` on letters, and `wiring._by_order` on small solvers.

Each solver has a branch that returns a flux of 7. For the controls a concrete state gets there, and the compiled C is asked."""
import itertools
import math
import operator
import os
import random
import sys
from fractions import Fraction as Q

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import judge_join as jj  # noqa: E402
import mapping  # noqa: E402
import order  # noqa: E402
import own_estimates as own  # noqa: E402
import reading  # noqa: E402
import wiring as w  # noqa: E402
sys.path[:] = before

NAN = math.nan
OPS = {"<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge, "==": operator.eq, "!=": operator.ne}


def test_against_all_small_values():
    """On three letters the answers are those of trying the values 0, 1, 2 and NaN: a weak order of three needs no more."""
    rng, seen = random.Random(5), {"every": 0, "numbers": 0, None: 0}
    for _ in range(3000):
        conds = [(rng.choice(list(OPS)), rng.choice("abc"), rng.choice("abc"), rng.random() < 0.5) for _ in range(rng.randint(1, 5))]

        def possible(values, numbers=""):
            return any(all(OPS[op](x[a], x[b]) == taken for op, a, b, taken in conds)
                       for v in itertools.product(values, repeat=3) for x in [dict(zip("abc", v))]
                       if all(x[n] == x[n] for n in numbers))
        found = order.empty(conds)
        if possible((0, 1, 2, NAN)):
            assert found != (), conds
            if possible((0, 1, 2)):
                assert found is None, conds
            else:
                assert found and not possible((0, 1, 2, NAN), found), conds
                assert all(possible((0, 1, 2, NAN), [y for y in found if y != x]) for x in found), conds
        else:
            assert found == (), conds
        seen["every" if found == () else "numbers" if found else None] += 1
    assert min(seen.values()) > 100, seen


SAMPLE = "  if (sl >= at) {\n"
SEVEN = "{ out->f[0] = 7.0f; out->f[1] = 7.0f; out->f[2] = 7.0f; out->f[3] = 7.0f; return; }"
STILL = (Q(1), Q(0), Q(0), Q(1))
EMPTY = {  # name: (code in front of the sampler, what `_by_order` returns)
    "a test and its negation": ("if (at <= sl) { if (!(at <= sl)) SEVEN }", ([], [])),
    "opposite tests": ("if (at > sm) { if (at <= sm) SEVEN }", ([], [])),
    "the same test turned round": ("if (at > sm) { if (sm >= at) SEVEN }", ([], [])),
    "a chain": ("if (at <= sl) { if (sl <= sm) { if (sm < at) SEVEN } }", ([], [])),
    "a chain of equalities": ("if (at == sl) { if (sl == sm) { if (sm != at) SEVEN } }", ([], [])),
    "both tests false": ("if (at > sm) { } else if (at <= sm) { } else SEVEN", (["S*"], ["S*"])),
    "both tests false, two speeds": ("if (sl > sm) { } else if (sl <= sm) { } else SEVEN", (["SL", "S*"], ["SL", "S*"])),
}
REACHED = {  # name: (code, left state, right state, position)
    "assigned again": ("if (sl >= at) { sl = sm - 100.0f; if (!(sl >= at)) SEVEN }", STILL, STILL, -9),
    "two variables, equal text": ("if (sl >= at) { float sl = sm - 100.0f; if (!(sl >= at)) SEVEN }", STILL, STILL, -9),
    "float and double": ("double d = (double)ql->p / 3.0; float e = (float)((double)ql->p / 3.0); double c = 0.333333335;"
                         " if (!(e <= c)) { if (d <= c) SEVEN }", STILL, STILL, 0),
    "equality": ("if (ql->p <= qr->p) { if (qr->p <= ql->p) SEVEN }", STILL, STILL, 0),
    "both at one speed": ("if (sm <= at) { if (at <= sm) SEVEN }", STILL, STILL, 0),
    "reachable": ("if (at <= sl) { if (at <= sm) SEVEN }", STILL, STILL, -9),
}


def solver(tmp_path, code, estimate="Roe average"):
    m = mapping.load(str(own.solver(tmp_path / "s", own.c_file(estimate), face=[(SAMPLE, "  " + code.replace("SEVEN", SEVEN) + "\n" + SAMPLE)])))
    return w.reading_of(m, 0, str(tmp_path)), reading.read(m, 0)


def sevens(J, piece="sampler"):
    """[(fixed, k, path)] of the paths that return the planted flux."""
    called = {c.function: w._take(J, c) for q in J["entry"]["paths"] for c in q.calls}
    return [(tuple(r["fixed"].items()), k, p) for f, r in called.items() if J["by"][f] == piece for k, p in enumerate(r["paths"])
            if all(J["table"].nodes[x][0] in ("num", "decimal") and Q(J["table"].nodes[x][1]) == 7 for x in p.out)]


@pytest.mark.parametrize("name", EMPTY)
def test_contradiction(tmp_path, name):
    code, want = EMPTY[name]
    J, S = solver(tmp_path, code)
    paths = sevens(J)
    assert paths
    for fixed, k, p in paths:
        assert w._by_order(J, "sampler", fixed, p) == want
        assert w._empty(J, S, "sampler", fixed, k, p, False) is True


@pytest.mark.parametrize("name", REACHED)
def test_a_path_that_a_state_reaches(tmp_path, name):
    code, left, right, at = REACHED[name]
    J, S = solver(tmp_path, code)
    env = w.entry_input(J, left, right, Q(at))
    r = w.joined(J, env)
    assert r["out"] == [7.0] * 4 and all(w.same(J, w.call(J, x, env), r["out"]) for x in ("reading", "audited"))
    for fixed, k, p in sevens(J):
        assert w._by_order(J, "sampler", fixed, p) is None
        # over the reals 1/3 <= c excludes 1/3 > c: that older proof holds, and its text says that rounding is not covered
        assert (w._empty(J, S, "sampler", fixed, k, p, False) is True) == (name == "float and double")


def test_a_nan_reaches_the_compiled_branch_and_the_report_says_so(tmp_path):
    """The Roe mean has mL = mR at this state, so S* = 0/0, and both comparisons with it are false in both builds."""
    J, S = solver(tmp_path, EMPTY["both tests false"][0])
    env = w.entry_input(J, (Q(5), Q(-3), Q(0), Q(18)), (Q(5), Q(3), Q(0), Q(18)), Q(0))
    assert all(list(w.call(J, x, env)) == [7.0] * 4 for x in ("reading", "audited"))
    a = jj.judge_wiring(J, S, jj.states_for(J, 20), False)["(ii-a)"]
    ks = [k for _, k, _ in sevens(J)]
    assert f"sampler paths {ks} are shown empty where S* is a number, and a NaN for S* takes them by these comparisons" in a["reason"]
    assert not [x for x in a["open paths"] if x["piece"] == "sampler" and x["path"] in ks]


def test_an_input_that_the_call_does_not_give_keeps_its_own_letter(tmp_path):
    """The entry function has a number of the same name. That is no reason to call the path empty."""
    J, S = solver(tmp_path, "if (at <= sl) { if (at <= sm) SEVEN }")
    t = J["table"]
    (fixed, k, p), = sevens(J)[:1]
    name = next(n for n, r in J["m"]["pieces"]["sampler"]["inputs"].items() if r == "position")
    x = next(c.left for c, _ in p.conditions)
    assert t.variables([x]) == {name}
    real, w._given = w._given, lambda a: [(n, y) for n, y in real(a) if n != name]
    try:
        assert w._by_order(J, "sampler", fixed, p) is None
    finally:
        w._given = real
