"""A path is "shown empty" only by what the entry function really passes, at every position and with no floor assumed.

The solvers here are wrong on purpose. `plant` writes fluxes of 7 where a concrete state gets; the compiled C is asked."""
import functools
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
import judge  # noqa: E402
import judge_join as jj  # noqa: E402
import mapping  # noqa: E402
import own_estimates as own  # noqa: E402
import reading  # noqa: E402
import wiring as w  # noqa: E402
sys.path[:] = before

CALL = "    vacuum(ql, qr, dim, at, out);\n"
TURNED = "    vacuum(qr, ql, dim, at, out);\n"
TEST = "  if (qr->u[dim] - ql->u[dim] >= 2.0f * (al + ar) / (GAMMA - 1.0f)) return 1;\n"
LOOSE = TEST.replace("2.0f *", "1.0f *")                # half of the front: states without vacuum pass as well
FACE = "  if (empties(ql, qr, dim)) {\n"
SAMPLE = "  if (sl >= at) {\n"
FIRST = "  if (ul - al >= at) {\n"
SEVEN = "  if (%s) {\n    out->f[0] = 7.0f; out->f[1] = 7.0f; out->f[2] = 7.0f; out->f[3] = 7.0f;\n    return;\n  }\n"
MARK = "ql->rho > 0.30f && ql->rho < 0.31f"             # few drawn states are there, and none of them in the planted branch
BELOW = "ql->rho > 0.0004f && ql->rho < 0.0005f"
FLOORS = {"floors": {"rho": "0.001", "p": "0.0001"}}
LOW = "(%s->rho < 1e-6f || %s->p < 1e-6f)"
BOTH, ONE = (sign.join(LOW % (x, x) for x in ("ql", "qr")) for sign in (" && ", " || "))


def plant(where, when):
    return where, SEVEN % when + where


def cells(both, flux="0.0f", one=ONE):
    """An empty cell goes to the vacuum function, which has a branch of its own for `both`."""
    zero = "  if (%s) {\n    rho = 0.0f;\n    un = 0.0f;\n    ut = 0.0f;\n    p = %s;\n  } else if (ul - al >= at) {\n" % (both, flux)
    return [(FACE, FACE.replace("empties", one + " || empties")), (FIRST, zero)]


LEFT, RIGHT = (Q("0.305"), Q(-4), Q(0), Q(1)), (Q(1), Q(0), Q(0), Q(1))
THIN = Q("0.00045")
TWO_CALLS = "    if (ql->rho > 2.0f) {\n  %s    } else {\n  %s    }\n" % (TURNED, CALL)
CASES = {  # name: (changes of face.c, changes of estimate.c, keys of the mapping)
    "correct": ([], [], {}),
    "exchanged": ([(CALL, TURNED)], [], {}),
    "loose": ([(TEST, LOOSE)], [], {}),
    "cells": (cells(BOTH), [], {}),
    "cells wrong": (cells(BOTH, "7.0f"), [], {}),
    "cells rho": (cells("ql->rho < 1e-6f && qr->rho < 1e-6f", one="ql->rho < 1e-6f || qr->rho < 1e-6f"), [], {}),
    "cells never": (cells("ql->rho < 1e-6f && ql->rho > 1e-3f"), [], {}),
    "cells negative": (cells("ql->rho <= 0.0f"), [], {}),
}
PLANTS = {  # name: (the same three, then left state, right state, position, piece that has the planted branch)
    "exchanged call": ([(CALL, TURNED), plant(FIRST, "ul > ur && " + MARK)], [], {},
                       (Q(1), Q(-4), Q(0), Q(1)), (Q("0.305"), Q(8), Q(0), Q(1)), 0, "vacuum_solution"),
    "one of two calls exchanged": ([(CALL, TWO_CALLS), plant(FIRST, "ul > ur && " + MARK)], [], {},
                                   (Q(3), Q(-4), Q(0), Q(1)), (Q("0.305"), Q(8), Q(0), Q(1)), 0, "vacuum_solution"),
    "vacuum test lets others through": ([(TEST, LOOSE), plant(FIRST, "ur - ul < 1.9f * (al + ar) / (GAMMA - 1.0f) && " + MARK)], [], {},
                                        (Q("0.305"), Q(-2), Q(0), Q(1)), (Q(1), Q(4), Q(0), Q(1)), 0, "vacuum_solution"),
    "position": ([plant(FACE, "at > 1.0f && " + MARK)], [], {}, LEFT, (Q(1), Q(-4), Q(0), Q(1)), Q(3, 2), "entry"),
    "below a floor, entry": ([plant(FACE, BELOW)], [], FLOORS, (THIN, Q(0), Q(0), Q(1)), RIGHT, 0, "entry"),
    "below a floor, vacuum": ([plant(FIRST, BELOW)], [], FLOORS, (THIN, Q(-200), Q(0), Q(1)), (Q(1), Q(200), Q(0), Q(1)), 0, "vacuum_solution"),
    "below a floor, sampler": ([plant(SAMPLE, BELOW)], [], FLOORS, (THIN, Q(0), Q(0), Q(1)), RIGHT, 0, "sampler"),
    "below a floor, estimator": ([], [(own.BEFORE, "  if (%s) left = left - 1000.0f;" % BELOW)], FLOORS,
                                 (THIN, Q(0), Q(0), Q(1)), RIGHT, 0, "estimator"),
}


@pytest.fixture(scope="module")
def read(tmp_path_factory):
    @functools.lru_cache(maxsize=None)
    def go(name):
        face, estimate, more = {**CASES, **PLANTS}[name][:3]
        folder = tmp_path_factory.mktemp("s")
        m = mapping.load(str(own.solver(folder / "s", own.c_file("min/max", *estimate), face=face, **more)))
        return w.reading_of(m, 0, str(folder)), reading.read(m, 0)
    return go


def every_path(J, *pieces):
    """[(piece, integers, k, path)] of the entry function and of the pieces as it calls them in this direction."""
    out = [("entry", (), k, p) for k, p in enumerate(J["entry"]["paths"])]
    called = {c.function: w._take(J, c) for q in J["entry"]["paths"] for c in q.calls}
    out += [(J["by"][f], tuple(r["fixed"].items()), k, p) for f, r in called.items() for k, p in enumerate(r["paths"])]
    return [x for x in out if not pieces or x[0] in pieces]


def taken(r):
    """[(piece, its integers, path)] of what `wiring.joined` returned."""
    return [("entry", (), r["path"]), *r["hits"]]


# what the entry function passes, the position, the floors ---------------------------------------------------------------
@pytest.mark.parametrize("name", PLANTS)
def test_a_path_that_a_state_reaches_is_not_empty(read, name):
    J, S = read(name)
    left, right, at, where = PLANTS[name][3:]
    env = w.entry_input(J, left, right, Q(at))
    r = w.joined(J, env)
    for build in ("reading", "audited"):
        assert w.same(J, w.call(J, build, env), r["out"])
    if where != "estimator":
        assert r["out"] == [7.0] * 4                     # the planted branch, by the compiled C
    used = taken(r)
    ways = {(p, k): w._empty(J, S, p, f, k, path, True) for p, f, k, path in every_path(J) if (p, f, k) in used}
    print(ways)
    assert len(ways) == len(used) and where in {p for p, _ in ways}
    assert True not in ways.values()


def test_exchanged_call_does_not_block(read):
    J, S = read("exchanged")
    out = jj.judge_wiring(J, S, jj.states_for(J, 20), True)
    assert out["(ii-a)"]["verdict"] == "TESTED" and "not hit" not in out["(ii-a)"], out["(ii-a)"]["reason"]
    assert out["(ii-a)"]["paths"]["vacuum_solution"] == "3 hit, 2 empty, 5 in all"
    assert out["(i)"]["verdict"] == out["(ii-b)"]["verdict"] == "FAULT"


def test_order_of_the_speeds_is_used_only_where_it_is_proved(tmp_path):
    m = mapping.load(str(own.solver(tmp_path / "s", own.c_file("min/max"), face=[plant(SAMPLE, "sl > ul")])))
    J, S = w.reading_of(m, 0, str(tmp_path)), reading.read(m, 0)
    ways = {ordered: [w._empty(J, S, *x, ordered) is True for x in every_path(J, "sampler")] for ordered in (True, False)}
    print(ways)
    assert ways == {True: [True, False, False, False, False], False: [False] * 5}


def test_order_of_the_speeds_is_not_used_where_the_position_decides_about_them(tmp_path):
    """The estimator gets the states exchanged at x/t > 1 only, so SL > uL there; the proof of SL < uL is made at x/t = 0."""
    call = "    estimate(ql, qr, dim, &sl, &sm, &sr);\n"
    turned = "    if (at > 1.0f) {\n      estimate(qr, ql, dim, &sl, &sm, &sr);\n    } else {\n  %s    }\n" % call
    m = mapping.load(str(own.solver(tmp_path / "s", own.c_file(own.P), face=[(call, turned), plant(SAMPLE, "sl > ul")])))
    J, S = w.reading_of(m, 0, str(tmp_path)), reading.read(m, 0)
    env = w.entry_input(J, (Q(1), Q(0), Q(0), Q(1)), (Q(1), Q(4), Q(0), Q(1)), Q(3, 2))
    assert w.joined(J, env)["out"] == w.call(J, "audited", env) == [7.0] * 4
    assert w._empty(J, S, *every_path(J, "sampler")[0], True) is not True


# exact states against every path that is shown empty ----------------------------------------------------------------------
OPS = {">": operator.gt, ">=": operator.ge, "<": operator.lt, "<=": operator.le, "==": operator.eq, "!=": operator.ne}
ARITHMETIC = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv, "neg": operator.neg}


def exact(t, i, env):
    """The value of a node on fractions; a root has to be a fraction as well. Not the evaluator of the judge."""
    op, *x = t.nodes[i]
    if op == "num":
        return Q(x[0])
    if op == "var":
        return env[x[0]]
    v = [exact(t, j, env) for j in x]
    if op == "sqrt":
        root = Q(math.isqrt(v[0].numerator), math.isqrt(v[0].denominator))
        assert root * root == v[0]
        return root
    return ARITHMETIC[op](*v)


def holds(t, conds, env):
    return all(OPS[c[0]](exact(t, c[1], env), exact(t, c[2], env)) for c in conds)


def route(J, env):
    """[(piece, k)] that these exact inputs take: the entry path, and the path of the vacuum function if it is called."""
    t = J["table"]
    for k, p in enumerate(J["entry"]["paths"]):
        conds, c = w.plain(w.exact_path(t, p))["conds"], p.calls[0]
        if not holds(t, conds[:c.at], env):
            continue
        if J["by"][c.function] != "vacuum_solution":
            return [("entry", k)]
        given = {n: exact(t, w.exact_view(t, [x])[0], env) for a in c.arguments for n, x in w._given(a) if x is not None}
        found = [n for n, q in enumerate(w._take(J, c)["paths"]) if holds(t, w.plain(w.exact_path(t, q))["conds"], given)]
        assert len(found) == 1
        return [("entry", k), ("vacuum_solution", found[0])]
    raise AssertionError("no path")


def exact_states(count, seed):
    """(left, right, position) with rational sound speeds, on, beside and far from every border of the vacuum solution."""
    rng = random.Random(seed)

    def part(a, b):
        return Q(rng.randint(a * 12, b * 12), 12)
    for _ in range(count):
        a, c = Q(rng.randint(1, 40), 12), Q(rng.randint(1, 40), 12)
        r, q = (Q(rng.randint(1, 60), 12) * rng.choice((1, 1, 1, Q(1, 10**8))) for _ in "LR")
        gap = 3 * (a + c) * rng.choice((1, 1, Q(1, 2), Q(19, 20), Q(1001, 1000), Q(999, 1000), part(0, 3), -part(0, 3)))
        u = part(-9, 9)
        v = u + gap
        marks = [x + s * y for x, y in ((u, a), (v, c)) for s in (-3, -1, 1, 3)]
        at = rng.choice([*marks, *(x + rng.choice((-1, 1)) * Q(1, 1000) for x in marks), (u + v) / 2, part(-20, 20)])
        yield (r, u, Q(0), 3 * r * a * a / 5), (q, v, Q(0), 3 * q * c * c / 5), at


@pytest.mark.parametrize("name, empty", [("correct", []), ("exchanged", [3, 4]), ("loose", []), ("cells never", None), ("cells negative", None)])
def test_no_exact_state_reaches_an_empty_path(read, name, empty):
    J, S = read(name)
    all_ = every_path(J, "entry", "vacuum_solution")
    shown = {(p, k) for p, f, k, path in all_ if w._empty(J, S, p, f, k, path, True) is True}
    print(name, sorted(shown), "of", len(all_))
    if empty is not None:
        assert shown == {("vacuum_solution", k) for k in empty}
    else:                                                # the branch that no positive state reaches
        assert ("vacuum_solution", 0) in shown
    reached = set()
    for left, right, at in exact_states(3000, 5):
        reached |= set(route(J, reading.inputs(J["m"]["entry"], left, right, J["axis"], J["m"]["g"], at)))
    assert not shown & reached
    if empty is not None:
        assert shown | reached == {(p, k) for p, _, k, _ in all_}


# empty cells ----------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("name, compared, count", [("cells", [0, 3], 18 * 2 + 16), ("cells rho", [0], 18 + 12)])
def test_empty_cells_are_hit(read, name, compared, count):
    J, S = read(name)
    assert [k for k, _ in w.thresholds(J)] == compared
    new = w.nearly_empty(J)
    assert len(new) == count and all(float(x) == w.nearest(x, "float") for pair in new for side in pair for x in side)
    out = w.as_joined(J, jj.states_for(J, 20), S, True)
    assert out["verdict"] == "TESTED" and "not hit" not in out, out["reason"]
    assert " 0 empty" in out["paths"]["entry"] and " 0 empty" in out["paths"]["vacuum_solution"]


def test_the_states_drawn_before_stay_first(read, monkeypatch):
    J, _ = read("cells")
    now = jj.states_for(J, 20)
    monkeypatch.setattr(w, "nearly_empty", lambda J: [])
    old = jj.states_for(J, 20)
    assert now[:len(old)] == old and len(now) > len(old)
    assert w.thresholds(read("correct")[0]) == []        # a file without such a condition: no new state


def test_wrong_flux_of_empty_cells_is_not_verified(read):
    J, S = read("cells wrong")
    out = jj.judge_wiring(J, S, jj.states_for(J, 5), True)
    for c, v in out.items():
        print(c, v["verdict"], v["reason"][:300])
    assert "not hit" not in out["(ii-a)"]
    assert out["(ii-b)"]["verdict"] in ("FAULT", "UNKNOWN") and out["(i)"]["verdict"] != "VERIFIED"


# blocks, and what the report says ---------------------------------------------------------------------------------------
def test_neither_hit_nor_empty_blocks(read, monkeypatch):
    J, S = read("correct")
    monkeypatch.setattr(w, "_empty", lambda *a: w.NOT_FOUND)
    monkeypatch.setattr(w, "_scanned", lambda *a: iter(()))
    env = w.entry_input(J, (Q(1), Q(0), Q(0), Q(1)), (Q(1), Q(0), Q(0), Q(1)), Q(0))
    hit = {(p, k) for p, _, k in taken(w.joined(J, env))}
    out = w.as_joined(J, [(env, None, None)], S, True)
    assert out["verdict"] == "UNKNOWN" and out["reason"].startswith("not hit and not shown empty: ")
    missed = [(p, k, path) for p, f, k, path in every_path(J) if (p, k) not in hit]
    assert {p for p, _, _ in missed} == {"entry", "sampler", "vacuum_solution"}
    for piece, k, path in missed:
        text = w.conditions(J, path, piece)
        assert f"{piece} path {k}: {w.NOT_FOUND}{text}" in out["reason"] and all(c.text in text for c, _ in path.conditions)
        assert (w.CUT in text) == (piece == "entry")
    assert [k for k, _ in jj.reasons({"(ii-a)": out})] == [jj.ieee.NOT_HIT]


def test_correct_solver_keeps_its_counts(read):
    J, S = read("correct")
    out = w.as_joined(J, jj.states_for(J, 40), S, True)
    assert out["verdict"] == "TESTED" and out["reason"] == "bit for bit in both builds, every path hit or shown empty"
    assert out["paths"] == {"entry": "2 hit, 0 empty, 2 in all", "vacuum_solution": "5 hit, 0 empty, 5 in all",
                            "estimator": "1 hit, 0 empty, 1 in all", "sampler": "4 hit, 0 empty, 4 in all"}
    assert out["paths of the entry"] == w.CUT != judge.WHOLE
