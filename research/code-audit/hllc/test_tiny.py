"""Paths that only underflow reaches (PROPERTIES.md, "The same through underflow or overflow"): the search, the proof factor by
factor, what (ii-a) says, and codes for which one of them must find or claim nothing."""
import os
import random
import sys
from fractions import Fraction as Q

import pytest

pytest.importorskip("pycparser")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import judge_join as jj  # noqa: E402
import mapping  # noqa: E402
import own_estimates as own  # noqa: E402
import reading  # noqa: E402
import tiny  # noqa: E402
import wiring as w  # noqa: E402
from cvalues import Table  # noqa: E402
sys.path[:] = before

OUT = "  out->f[0] = rho * un;\n"
FAN = "  } else if (ur + ar <= at) {\n"
NOTHING = " {\n    rho = 0.0f;\n    un = 0.0f;\n    ut = 0.0f;\n    p = 0.0f;\n  }\n"
PLANTS = {  # name: (old, new) in the vacuum solution
    "density in the fan": (FAN, "    if (rho <= 0.0f)" + NOTHING + FAN),
    "density in the fan, not above 0": (FAN, "    if (!(rho > 0.0f))" + NOTHING + FAN),
    "product of inputs": (OUT, "  if (ql->rho * ql->p == 0.0f)" + NOTHING + OUT),
    "cannot underflow": (OUT, "  if ((double)ql->rho * (double)ql->p <= 0.0)" + NOTHING + OUT),
    "number is inf": (OUT, "  if (ql->rho * ql->p == 0.0f) un = 1.0f / (ql->rho * ql->p);\n" + OUT),
    "may be negative": (OUT, "  if (ql->rho * ql->p * (ql->p - 7.0e9f) * (ql->p - 7.0e9f) * (ql->p - 7.0e9f) <= 0.0f)" + NOTHING + OUT),
}


@pytest.fixture(scope="module")
def judged(tmp_path_factory):
    """name -> (J, S, the verdict of (ii-a))."""
    known = {}

    def get(name):
        if name not in known:
            folder = tmp_path_factory.mktemp("tiny")
            m = mapping.load(str(own.solver(folder, own.c_file("one-sided"), face=[PLANTS[name]] if name else [])))
            J, S = w.reading_of(m, 0, str(folder / "built")), reading.read(m, 0)
            known[name] = J, S, w.as_joined(J, jj.states_for(J, 20), S, True)
        return known[name]
    return get


def found(out):
    return [x for x in out["reason"].split("; ") if "only the arithmetic of floats" in x]


@pytest.mark.parametrize("name", ["density in the fan", "density in the fan, not above 0", "product of inputs"])
def test_path_that_only_underflow_reaches_is_run(judged, name):
    """It is hit, compared in both builds, not counted as "never run", and named as empty over the reals."""
    J, S, out = judged(name)
    assert out["verdict"] == "TESTED" and "not hit" not in out, out["reason"]
    assert found(out) and "a verdict over all states does not cover such states" in out["reason"]
    row = next(x for x in out["counts"] if x["piece"] == "vacuum_solution")
    assert row["open"] == 0 and row["hit"] + row[w.NEVER_RUN] == row["in all"]


def test_state_takes_the_path_in_the_compiled_code(judged):
    """Not only in our reading: the function gives the zeros of the planted branch, where the density before it was positive."""
    J, S, out = judged("density in the fan")
    note, zero = {}, 0
    for env, WL, WR in w._small(J, {}, note):
        r = w.joined(J, env)
        assert all(w.same(J, w.call(J, build, env), r["out"]) for build in ("reading", "audited"))
        zero += r["out"] == [0.0] * 4 and WL[0] > 0 and WL[3] > 0
    assert zero and note["found"]


def test_product_that_cannot_underflow_is_only_shown_empty(judged):
    J, S, out = judged("cannot underflow")
    assert out["verdict"] == "TESTED" and not found(out) and "floats reach" not in out["reason"], out["reason"]
    assert next(x for x in out["counts"] if x["piece"] == "vacuum_solution")[w.NEVER_RUN] > 0
    assert ", 0 found" in out["reason"]


def test_path_of_skipped_states_only_is_not_run(judged):
    """Rule 5 skips these states: the path keeps "empty over the reals", and the report says that floats reach it."""
    J, S, out = judged("number is inf")
    assert out["verdict"] == "TESTED" and not found(out)
    assert "floats reach vacuum_solution paths" in out["reason"] and "rule 5 leaves out" in out["reason"]
    assert next(x for x in out["counts"] if x["piece"] == "vacuum_solution")[w.NEVER_RUN] > 0


def test_product_that_may_be_negative_is_not_shown_empty(judged):
    """The path is taken over the reals too, at a pressure below 7e9. No path that a state hits may be called empty."""
    J, S, out = judged("may be negative")
    assert not found(out)
    r = J["pieces"]["vacuum"][0]
    fixed = tuple(r["fixed"].items())
    taken = {k for env, _, _ in jj.states_for(J, 20) for p, f, k in hits(J, env) if p == "vacuum_solution"}
    assert taken and all(w._empty(J, S, "vacuum_solution", fixed, k, r["paths"][k], True) is not True for k in taken)


def hits(J, env):
    try:
        return w.joined(J, env)["hits"]
    except w.b.NotFinite:
        return []


def test_no_search_without_a_product(judged):
    J, S, out = judged(None)
    assert "small sizes" not in out["reason"] and "floats reach" not in out["reason"]


def test_which_conditions_count():
    t = Table()
    x, y = (t.add("var", n, "double") for n in "xy")
    n = {k: t.num(Q(k)) for k in (0, 1, 3, -2)}
    xy, power, single = t.add("*", x, y), t.add("pow", x, n[3]), t.add("*", n[3], x)
    turned = t.add("*", n[-2], xy)
    for c, want in ((("<=", xy, n[0]), True), (("==", xy, n[0]), True), ((">=", n[0], xy), True), (("<=", power, n[0]), True),
                    (("<=", t.add("/", x, y), n[0]), True), ((">=", turned, n[0]), True), (("==", turned, n[0]), True),
                    (("<=", turned, n[0]), False), (("<", xy, n[0]), False), ((">=", xy, n[0]), False), (("<=", single, n[0]), False),
                    (("<=", x, n[0]), False), (("<=", xy, n[1]), False), (("<=", t.add("-", xy, y), n[0]), False),
                    (("<=", t.add("*", n[0], xy), n[0]), False)):
        assert (tiny.product(t, (*c, "text")) is not None) == want, (c[0], t.nodes[c[1]], t.nodes[c[2]])
    assert not tiny.split(t, [(">=", turned, n[0], "text")]), "a product with a negative constant is left to the prover"


def test_a_minus_inside_a_power():
    """(-x)^3 turns the sign of the product and (-x)^2 does not. Even powers, others and roots of a negative product are refused."""
    t = Table()
    x, y = (t.add("var", n, "double") for n in "xy")
    zero, minus = t.num(Q(0)), t.add("neg", x)
    times = t.add("*", t.num(Q(-2)), x)
    for base in (minus, times):
        for e, turns in ((3, True), (1, True), (-3, True), (2, None), (4, None), (-2, None), (0, None), (Q(1, 2), None), (Q(7, 2), None)):
            p = t.add("*", t.add("pow", base, t.num(Q(e))), y)
            some, positive = tiny.factors(t, p)
            assert (set(some) >= {x, y}) == bool(turns) and not positive, e
            assert (tiny.product(t, (">=", p, zero, "text")) is not None) == bool(turns), e
            assert tiny.product(t, ("<=", p, zero, "text")) is None, e
        assert tiny.factors(t, t.add("*", t.add("sqrt", base), y)) == ([], False)
    twice = t.add("*", t.add("pow", minus, t.num(Q(3))), t.add("neg", y))       # two signs: (-x)^3 (-y) = x^3 y
    assert tiny.factors(t, twice)[1] and tiny.product(t, ("<=", twice, zero, "text")) == twice
    deep = t.add("*", t.add("pow", t.add("pow", minus, t.num(Q(2))), t.num(Q(3))), y)
    assert tiny.factors(t, deep) == ([], False)
    plain = t.add("*", t.add("pow", x, t.num(Q(2))), y)
    assert tiny.factors(t, plain)[1] and len(tiny.factors(t, plain)[0]) == 3    # without a minus nothing changes


def test_split_loses_no_state():
    """Wherever all conditions hold, one of the cases of every split holds: random products, checked in fractions."""
    t, rng = Table(), random.Random(5)
    var = {n: t.add("var", n, "double") for n in "xyz"}
    zero, tested = t.num(Q(0)), 0

    def value(i, env):
        op, *a = t.nodes[i]
        if op == "num":
            return a[0]
        if op == "var":
            return env[a[0]]
        x, y = value(a[0], env), value(a[-1], env)
        if op == "neg":
            return -x
        return x * y if op == "*" else x / y if op == "/" else x ** int(y) if op == "pow" else x - y
    for _ in range(400):
        parts = [rng.choice([*var.values(), t.add("-", var["x"], var["y"]), t.add("pow", var["z"], t.num(Q(3)))]) for _ in range(3)]
        p = t.add(rng.choice("*/"), t.add("*", parts[0], parts[1]), parts[2])
        conds = [("<=", p, zero, "text"), ("<=", var["x"], t.num(Q(2)), "x <= 2")]
        env = {n: Q(rng.randint(-3, 3)) for n in "xyz"}
        try:
            if not all(value(a, env) <= value(c, env) for _, a, c, _ in conds):
                continue
        except ZeroDivisionError:
            continue
        cases = tiny.split(t, conds)
        assert cases and all(any(all(value(a, env) <= value(c, env) for _, a, c, _ in x) for x in some) for some in cases)
        tested += 1
    assert tested > 60
    tested, minus = 0, [t.add(op, *a) for v in var.values() for op, *a in (("neg", v), ("*", t.num(Q(-2)), v))]
    powers = [t.add("pow", m, t.num(Q(e))) for m in minus for e in (2, 3)]
    for _ in range(4000):                           # the same with minus signs, also inside powers; a refused product has no case
        p = t.add(rng.choice("*/"), t.add("*", rng.choice(powers), rng.choice([*var.values(), *minus])), rng.choice([*powers, *minus]))
        op = rng.choice(("<=", ">="))
        env = {n: Q(rng.randint(-3, 3)) for n in "xyz"}
        try:
            if value(p, env) * (1 if op == "<=" else -1) > 0:
                continue
        except ZeroDivisionError:
            continue
        cases = tiny.split(t, [(op, p, zero, "text")])
        assert all(any(all(value(a, env) <= value(c, env) for _, a, c, _ in x) for x in some) for some in cases)
        tested += bool(cases)
    assert tested > 60


def test_search_finds_a_narrow_range():
    """The bisection meets a path between two others that no point of the grid takes."""
    from cvalues import nearest

    def run(env):
        return frozenset({"low" if env < 1.2345 else "in" if env < 1.23451 else "high"}), True
    found, _, runs = tiny.states({"in"}, "float", Q(5, 3), lambda WL, WR, x: nearest(x, "float"), run)
    assert 1.2345 <= found["in"] < 1.23451 and runs < 500
    assert not tiny.states({"none"}, "float", Q(5, 3), lambda WL, WR, x: nearest(x, "float"), run, 300)[0]
