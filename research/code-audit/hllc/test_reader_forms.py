"""The searches by order, side by side, for underflow and for exact zeros on code written with calls that write inside a condition,
with pointers to an element and with pointers chosen by a condition. The same formula written plainly must get the same answer, and
code that a state reaches must not be called empty because the write was missed.

    uv run --with pycparser --with sympy==1.13.3 python -m pytest -v -rs research/code-audit/hllc/test_reader_forms.py
"""
import os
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
import own_estimates as own  # noqa: E402
import reading  # noqa: E402
import sides  # noqa: E402
import wiring as w  # noqa: E402
import zeros  # noqa: E402
sys.path[:] = before

SAMPLE = "static void sample("
HELPERS = """static int cut(float *x) { if (*x > 0.0f) { *x = 0.0f; return 1; } return 0; }
static int lift(float *x) { if (*x < 0.0f) { *x = 0.0f; return 1; } return 0; }
static int put(float *x, float y) { *x = y; return 1; }
static int nothing(float *x) { if (*x <= 0.0f) { *x = 0.0f; return 1; } return 0; }
"""
CALL = "    estimate(ql, qr, dim, &sl, &sm, &sr);\n"
SEVEN = "{ out->f[0] = 7.0f; out->f[1] = 7.0f; out->f[2] = 7.0f; out->f[3] = 7.0f; return; }"


def read(folder, estimate, *face):
    m = mapping.load(str(own.solver(folder, estimate, face=[(SAMPLE, HELPERS + SAMPLE), *face])))
    return w.reading_of(m, 0, str(folder / "built")), reading.read(m, 0)


# side by side: the entry function clips SL > 0 and SR < 0 --------------------------------------------------------------
CLIPS = {
    "a writing call as a condition": "    if (cut(&sl)) { }\n    if (lift(&sr)) { }\n",
    "an element": "    float s[2] = {sl, sr};\n    if (cut(&s[0])) { }\n    if (lift(&s[1])) { }\n    sl = s[0];\n    sr = s[1];\n",
    "a chosen pointer": "    float spare;\n    float *k = sl > 0.0f ? &sl : &spare;\n    *k = 0.0f;\n"
                        "    k = sr < 0.0f ? &sr : &spare;\n    *k = 0.0f;\n",
}
FAN = "pressure, two rarefactions"


def shown_empty(J, S):
    J["S"] = S
    return [i for i, p in enumerate(J["entry"]["paths"]) if w._empty(J, S, "entry", (), i, p, False) is True]


@pytest.mark.parametrize("form", CLIPS)
def test_speeds_that_cannot_cross(tmp_path, form):
    J, S = read(tmp_path, own.c_file(FAN), (CALL, CALL + CLIPS[form]))
    assert len(shown_empty(J, S)) == 1 and list(J["by sides"].values()) == [Q(5, 3)]


@pytest.mark.parametrize("form", CLIPS)
def test_speeds_that_cross(tmp_path, form):
    """The left wave speed does not have the factor of a shock: the speeds cross at a state (test_sides.py), so nothing is shown."""
    J, S = read(tmp_path, own.c_file(FAN, ("left = ul - al * fl;", "left = ul - al;")), (CALL, CALL + CLIPS[form]))
    assert shown_empty(J, S) == []


# order -----------------------------------------------------------------------------------------------------------------
FIRST = "  if (sl >= at) {\n"
STILL = (Q(1), Q(0), Q(0), Q(1))
CONTRADICTION = {
    "a writing call as a condition": "float x; if (put(&x, sl)) { if (at <= sl) { if (!(at <= x)) SEVEN } }",
    "an element": "float x[2]; if (put(&x[1], sl)) { if (at <= sl) { if (!(at <= x[1])) SEVEN } }",
    "a chosen pointer": "const float *k = sm > at ? &sl : &sl; if (at <= sl) { if (!(at <= *k)) SEVEN }",
}
WRITTEN = {  # x/t = -9: sl >= at holds, and then the write puts sl below x/t
    "a writing call as a condition": "if (sl >= at) { if (put(&sl, sm - 100.0f)) { if (!(sl >= at)) SEVEN } }",
    "an element": "float x[2] = {sl, sl}; if (x[1] >= at) { if (put(&x[1], sm - 100.0f)) { if (!(x[1] >= at)) SEVEN } }",
    "a chosen pointer": "float x = 0.0f; float *k = sl >= at ? &sl : &x; if (sl >= at) { *k = sm - 100.0f; if (!(sl >= at)) SEVEN }",
}


def sevens(J):
    called = {c.function: w._take(J, c) for q in J["entry"]["paths"] for c in q.calls}
    return [(tuple(r["fixed"].items()), k, p) for f, r in called.items() if J["by"][f] == "sampler" for k, p in enumerate(r["paths"])
            if all(J["table"].nodes[x][0] in ("num", "decimal") and Q(J["table"].nodes[x][1]) == 7 for x in p.out)]


def sampler(folder, code):
    return read(folder, own.c_file("Roe average"), (FIRST, "  " + code.replace("SEVEN", SEVEN) + "\n" + FIRST))


@pytest.mark.parametrize("form", CONTRADICTION)
def test_a_contradiction_by_order(tmp_path, form):
    J, _ = sampler(tmp_path, CONTRADICTION[form])
    paths = sevens(J)
    assert paths and all(w._by_order(J, "sampler", fixed, p) == ([], []) for fixed, _, p in paths)


@pytest.mark.parametrize("form", WRITTEN)
def test_a_write_between_two_tests(tmp_path, form):
    J, S = sampler(tmp_path, WRITTEN[form])
    env = w.entry_input(J, STILL, STILL, Q(-9))
    assert w.joined(J, env)["out"] == [7.0] * 4
    assert all(w.same(J, w.call(J, x, env), [7.0] * 4) for x in ("reading", "audited"))
    hit = 0
    for fixed, k, p in sevens(J):
        answer = w._by_order(J, "sampler", fixed, p), w._empty(J, S, "sampler", fixed, k, p, False)
        hit += answer[0] is None and answer[1] is not True
    assert hit                                                    # the path that this state takes is not called empty


# underflow -------------------------------------------------------------------------------------------------------------
NEXT = "  } else if (ur + ar <= at) {\n"
REST = " {\n    un = 0.0f;\n    ut = 0.0f;\n    p = 0.0f;\n  }\n"
UNDERFLOW = {
    "a writing call as a condition": "    if (nothing(&rho))" + REST,
    "an element": "    float x[2] = {1.0f, rho};\n    if (nothing(&x[1]))" + REST + "    rho = x[1];\n",
    "a chosen pointer": "    const float *k = ql->rho > qr->rho ? &rho : &rho;\n    if (*k <= 0.0f)" + REST,
}


@pytest.mark.parametrize("form", UNDERFLOW)
def test_a_path_that_only_underflow_reaches(tmp_path, form):
    """rho is a density times a power, so it is 0 only by underflow. The path is run, and named as empty over the reals."""
    J, S = read(tmp_path, own.c_file("one-sided"), (NEXT, UNDERFLOW[form] + NEXT))
    out = w.as_joined(J, jj.states_for(J, 20), S, True)
    assert out["verdict"] == "TESTED" and "not hit" not in out, out["reason"]
    assert "only the arithmetic of floats" in out["reason"]


# exact zeros -----------------------------------------------------------------------------------------------------------
SPEEDS = {
    "a writing call as a condition": "  if (put(sl, left)) { }\n  *sr = right;",
    "an element": "  float e[2];\n  if (put(&e[0], left)) { }\n  if (put(&e[1], right)) { }\n  *sl = e[0];\n  *sr = e[1];",
    "a chosen pointer": "  const float *k = ul > ur ? &left : &left;\n  *sl = *k;\n  *sr = right;",
}


@pytest.mark.parametrize("form", SPEEDS)
def test_the_same_exact_zeros(tmp_path, form):
    include = "#include <math.h>\n"
    helper = "static int put(float *x, float y) { *x = y; return 1; }\n"
    plain = reading.read(mapping.load(own.solver(str(tmp_path / "plain"), own.c_file("Roe average"))), 0)
    text = own.c_file("Roe average", (own.OUT, SPEEDS[form]), (include, include + helper))
    other = reading.read(mapping.load(own.solver(str(tmp_path / "other"), text)), 0)
    found = zeros.states(other)
    assert found and found == zeros.states(plain)
