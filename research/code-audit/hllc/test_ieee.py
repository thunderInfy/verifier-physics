"""ieee.py on small C functions, compiled in the audited and in the IEEE build.

    uv run --with pycparser --with sympy==1.13.3 python -m pytest -q research/code-audit/hllc/test_ieee.py
"""
import math
import pathlib
import sys
from fractions import Fraction as Q

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = pathlib.Path(__file__).parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
try:
    import branches as b
    import ieee
    import wiring
    from creader import CFile
    from cvalues import Comparison, Path, Table
finally:
    del sys.path[:2]

INF, NAN = math.inf, math.nan
AUDITED = ["-ffinite-math-only", "-fno-signed-zeros"]
CLIP = "fminf(fmaxf({}, -3.0f), 5.0f)"


class Lab:
    """float f(args) with this body: our reading of `read` (the same body, or a misreading), and the body in both builds."""

    def __init__(self, tmp, args, body, read=None, cflags=AUDITED):
        head = "#include <math.h>\nfloat f(" + ", ".join(f"float {a}" for a in args.split()) + ") { "
        for name, text in (("c", body), ("read", read or body)):
            (tmp / f"{name}.c").write_text(f"{head}{text if 'return' in text else f'return {text};'} }}\n"
                                           + "void entry(" + ", ".join(f"float {a}" for a in args.split())
                                           + ", float *out) { out[0] = f(" + ", ".join(args.split()) + "); }\n")
        self.file = CFile(str(tmp / "c.c"), cflags=cflags)
        mine = CFile(str(tmp / "read.c"), cflags=cflags)
        self.r = mine.extract_paths("entry")
        self.table, self.paths = mine.table, self.r["paths"]
        names = self.paths[0].out_names
        first = wiring.compiled({"cfile": self.file}, "entry", None, str(tmp / "first"), names, self.r["outputs"])
        flags = wiring.audited_flags({"build": None, "cfile": self.file})
        self.code = {n: wiring.rebuilt(first, str(tmp / n), fl)[0]
                     for n, fl in (("audited", flags), ("ieee", ieee.ieee_flags(flags)))}

    def out(self, env):
        return [self.code[n].call("entry", env) for n in ("audited", "ieee")]

    def __call__(self, **env):
        return ieee.check(self.table, self.paths, env, *self.out(env))


@pytest.fixture
def lab(tmp_path):
    return lambda *a, **k: Lab(tmp_path, *a, **k)


def one(op, *x, zero=None):
    """One operation in double, on numbers."""
    t = Table()
    env = {f"v{k}": y for k, y in enumerate(x)}
    node = t.add(op, *(t.var(v) for v in env))
    return ieee.values(t, [node], env, {}, {node: zero})[0]


# single operations ---------------------------------------------------------------------------------------------------
def test_what_python_raises_on():
    assert one("/", 1.0, 0.0) == one("/", -1.0, -0.0) == INF
    assert one("/", -1.0, 0.0) == one("/", 1.0, -0.0) == one("/", -INF, 0.0) == -INF
    assert all(map(math.isnan, (one("/", 0.0, 0.0), one("/", NAN, 0.0), one("/", INF, INF), one("sqrt", -1.0), one("sqrt", NAN),
                                one("pow", -0.5, 1.5), one("-", INF, INF), one("*", 0.0, INF))))
    assert one("pow", 0.0, -1.5) == one("pow", 10.0, 400.0) == one("*", 1e200, 1e200) == one("sqrt", INF) == INF
    assert one("pow", -0.0, -1.0) == -INF
    assert one("*f", 1e30, 1e30) == one("float", 1e39) == INF and one("*f", 1e30, -1e30) == -INF
    assert one("powf", 10.0, 39.0) == INF


def test_zeros_keep_their_signs():
    def sign(x):
        assert x == 0
        return math.copysign(1, x)

    assert sign(one("-", 0.0, 0.0)) == sign(one("+", -0.0, 0.0)) == sign(one("fabs", -0.0)) == 1
    assert sign(one("neg", 0.0)) == sign(one("+", -0.0, -0.0)) == sign(one("sqrt", -0.0)) == sign(one("*", -1.0, 0.0)) == -1


def test_fmin_and_fmax():
    for op in ("fmin", "fmax", "fminf", "fmaxf"):
        assert one(op, NAN, 2.0) == one(op, 2.0, NAN) == 2.0 and math.isnan(one(op, NAN, NAN))
        for x, y in ((0.0, -0.0), (-0.0, 0.0)):
            assert [math.copysign(1, one(op, x, y, zero=z)) for z in (0.0, -0.0)] == [1, -1]
            with pytest.raises(ieee._Choose):
                one(op, x, y)
        assert math.copysign(1, one(op, -0.0, -0.0)) == -1
    assert one("fmin", 1.0, 2.0) == one("fmax", 1.0, -INF) == 1.0


def test_constants_too_large_for_their_type():
    t = Table()
    nodes = [t.add("decimal", Q(10)**60, "float"), t.add("decimal", -Q(10)**400, "double"), t.add("decimal", Q(1, 10**60), "float")]
    assert ieee.values(t, nodes, {}, {}) == [INF, -INF, 0.0]


def test_a_comparison_with_nan_is_false_except_unequal():
    t = Table()
    x, y = t.var("x"), t.var("y")
    for op in ("<", "<=", ">", ">=", "==", "!="):
        for taken in (True, False):
            p = Path([(Comparison(op, x, y, 1, 1, "")
                       , taken)], [], [], [t.num(1)])
            for env in ({"x": NAN, "y": 1.0}, {"x": 1.0, "y": NAN}, {"x": NAN, "y": NAN}):
                assert (ieee.carry(t, [p], env).problem is None) == (taken == (op == "!="))


def test_the_same_output():
    assert ieee.same([0.0, 1.0, NAN, INF], [-0.0, 1.0, -INF, NAN])
    assert not ieee.same([1.0], [math.nextafter(1, 2)]) and not ieee.same([1.0], [1.0, 2.0]) and not ieee.same([INF], [1e38])


def test_our_reading_agrees_with_the_one_that_stops(tmp_path):
    """On finite steps `values` and branches.numbers are the same function."""
    L = Lab(tmp_path, "x y", "if (x > y) return sqrtf(x)/y + 0.1f; return powf(x*x, 1.5f) - fmaxf(x, y);")
    met = 0
    for env in b.make_inputs(L.table, L.paths, ["x", "y"], {}, 400, floats={"x", "y"}):
        r = ieee.carry(L.table, L.paths, env)
        try:
            hit, memo = b.classify(L.table, L.paths, env)
        except b.NotFinite:
            met += 1
            assert not r.finite
            continue
        assert r.finite and [r.ways[0][0]] == hit and r.outputs == [memo[i] for i in L.paths[hit[0]].out]
        assert L(**env).status == ieee.AGREES
    assert met > 20


# in both builds ------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("body", ["fmaxf(d/e, SL)", "fmaxf(SL, d/e)", "fminf(d/e, SL)", "fminf(SL, d/e)"])
def test_nan_in_fmin_and_fmax(lab, body):
    L = lab("d e SL", body, cflags=())
    a = L(d=0.0, e=0.0, SL=-2.0)
    assert a.status == ieee.AGREES and a.reading == [-2.0] and "meets inf or NaN" in a.reason


@pytest.mark.parametrize("test, value", [("x > y", 2), ("!(x < y)", 1), ("x != y", 1), ("x == y", 2), ("!(x >= y)", 1)])
def test_comparisons_with_nan(lab, test, value):
    L = lab("d e y", f"float x = d/e; if ({test}) return 1.0f; return 2.0f;", cflags=())
    a = L(d=0.0, e=0.0, y=1.0)
    assert (a.status, a.reading) == (ieee.AGREES, [value])


def test_not_less_is_not_greater_or_equal(lab):
    """The misreading a tool makes that turns not (x < y) into x >= y."""
    L = lab("d e y", "float x = d/e; if (!(x < y)) return 1.0f; return 2.0f;",
            "float x = d/e; if (x >= y) return 1.0f; return 2.0f;", cflags=())
    assert L(d=0.0, e=0.0, y=1.0).status == ieee.BLOCKED and L(d=1.0, e=1.0, y=1.0).status == ieee.AGREES


def test_division_by_zero_with_both_signs(lab):
    L = lab("x d", CLIP.format("x/d"), cflags=())
    assert [L(x=x, d=d).reading for x in (2.0, -2.0) for d in (0.0, -0.0)] == [[5], [-3], [-3], [5]]
    assert all(L(x=x, d=d).status == ieee.AGREES for x in (2.0, -2.0) for d in (0.0, -0.0))


def test_the_sign_of_a_zero_divisor(lab):
    """Whether the audited build differs is up to the compiler. If it does the state does not count; it never blocks."""
    L = lab("x", CLIP.format("1.0f/(0.0f - x)"))
    a = L(x=0.0)
    assert a.reading == a.outputs["IEEE"] == [5]
    assert a.status == (ieee.AGREES if a.outputs["audited"] == [5] else ieee.UNKNOWN)
    print(a)


def test_the_sign_of_a_sum_of_zeros(lab):
    L = lab("x", CLIP.format("1.0f/(x + 0.0f)"))
    a = L(x=-0.0)
    assert a.reading == a.outputs["IEEE"] == [5]
    assert a.status == (ieee.AGREES if a.outputs["audited"] == [5] else ieee.UNKNOWN)
    print(a)


@pytest.mark.parametrize("op", ["fmaxf", "fminf"])
@pytest.mark.parametrize("clip", [False, True])
def test_the_zero_of_fmax_as_a_divisor(lab, op, clip):
    text = f"1.0f/{op}(x, y)"
    L = lab("x y", CLIP.format(text) if clip else text, cflags=())
    for x, y in ((0.0, -0.0), (-0.0, 0.0)):
        a = L(x=x, y=y)
        assert a.status == ieee.UNKNOWN and "which zero" in a.reason
    assert L(x=0.0, y=0.0).status == L(x=-0.0, y=-0.0).status == ieee.AGREES


def test_the_zero_of_fmax_where_it_does_not_matter(lab):
    L = lab("x y d", "(2.0f + fmaxf(x, y))/d", cflags=())
    for x, y in ((0.0, -0.0), (-0.0, 0.0)):
        r = ieee.carry(L.table, L.paths, {"x": x, "y": y, "d": 0.0})
        assert len(r.ways) == 2 and not r.depends
        assert L(x=x, y=y, d=0.0).status == L(x=x, y=y, d=4.0).status == ieee.AGREES


def test_the_zero_as_the_output_itself(lab):
    """Either zero is accepted in an output, so an output that is the zero does not depend on it."""
    L = lab("x y", "fmaxf(x, y)", cflags=())
    assert L(x=0.0, y=-0.0).status == L(x=-0.0, y=0.0).status == ieee.AGREES


def test_the_zero_that_decides_the_path(lab):
    L = lab("x y", "if (1.0f/fmaxf(x, y) > 0.0f) return 1.0f; return 2.0f;", cflags=())
    r = ieee.carry(L.table, L.paths, {"x": 0.0, "y": -0.0})
    assert sorted(out for _, out in r.ways) == [[1], [2]] and L(x=0.0, y=-0.0).status == ieee.UNKNOWN


def test_too_many_choices():
    t = Table()
    env, total = {}, t.num(0)
    for k in range(7):
        env |= {f"x{k}": 0.0, f"y{k}": -0.0}
        total = t.add("+", total, t.add("fmax", t.var(f"x{k}"), t.var(f"y{k}")))
    r = ieee.carry(t, [Path([], [], [], [total])], env)
    assert "choices" in r.problem and ieee.compare(r, [0.0], [0.0]).status == ieee.UNKNOWN


# the answers ---------------------------------------------------------------------------------------------------------
def test_not_finite_in_both(lab):
    """The case of the remark "rounding": the exact 1e60 has a value and x*x has none in float."""
    a = lab("x", "x*x")(x=2.0**100)
    assert a.status == ieee.AGREES and a.reading == [INF] and not ieee.finite(a.outputs["audited"])


def test_reading_finite_and_the_c_inf(lab):
    a = lab("x d", "x/d", "x + d")(x=1.0, d=0.0)
    assert a.status == ieee.BLOCKED and a.reading == [1.0]


def test_reading_inf_and_the_c_finite(lab):
    a = lab("x d", "x + d", "x/d")(x=1.0, d=0.0)
    assert a.status == ieee.BLOCKED and a.reading == [INF]


def test_both_finite_and_different_bits(lab):
    L = lab("x y", "x*y + 0.1f", "x*y + 0.10000001f*1.0000001f")
    assert L(x=0.0, y=0.0).status == ieee.BLOCKED and L(x=2.0**60, y=1.0).status == ieee.AGREES


def test_no_path_or_two():
    t = Table()
    x = t.var("x")
    less, more = (Comparison(op, x, t.num(1), 1, 1, "") for op in ("<", ">="))
    paths = [Path([(c, True)], [], [], [x]) for c in (less, more)]
    a = ieee.check(t, paths, {"x": NAN}, [NAN], [NAN])
    assert a.status == ieee.UNKNOWN and "no path" in a.reason
    twice = [Path([], [], [], [x])] * 2
    assert ieee.check(t, twice, {"x": INF}, [INF], [INF]).status == ieee.UNKNOWN
    assert ieee.check(t, twice, {"x": 1.0}, [1.0], [1.0]).status == ieee.BLOCKED  # rule 5: a wrong list of paths


def test_an_operation_without_a_rule():
    t = Table()
    p = Path([], [], [], [t.add("fma", t.var("x"), t.var("x"))])
    a = ieee.check(t, [p], {"x": 1.0}, [1.0], [1.0])
    assert a.status == ieee.UNKNOWN and "fma" in a.reason


def test_the_two_builds_stubbed():
    t = Table()
    x = t.var("x")
    clipped = [Path([], [], [], [t.add("fmin", t.add("/", t.num(1), x), t.num(5))])]

    def at(value, audited, other):
        return ieee.check(t, clipped, {"x": value}, [audited], [other])

    assert at(0.0, 5.0, 5.0).status == ieee.AGREES
    a = at(0.0, -3.0, 5.0)                                             # both finite, and different
    assert a.status == ieee.UNKNOWN and a.outputs == {"audited": [-3.0], "IEEE": [5.0]}
    assert at(0.0, NAN, 5.0).status == ieee.UNKNOWN
    assert at(0.0, 5.0, -3.0).status == ieee.BLOCKED                   # the IEEE build decides on the reading
    assert at(1.0, 1.0, NAN).status == ieee.UNKNOWN                    # finite reading, inf or NaN only in the IEEE build
    assert at(1.0, NAN, 1.0).status == at(1.0, 2.0, 1.0).status == ieee.BLOCKED
    b_ = at(1.0, 1.0, 2.0)                                             # not covered by the rule: reported
    assert b_.status == ieee.AGREES and "another finite output" in b_.note and not at(1.0, 1.0, 1.0).note
