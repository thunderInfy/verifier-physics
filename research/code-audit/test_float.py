"""Tests of float, constant powers and compiler options: the rounded view against gcc, the exact view, the witness rule.
uv run --with pycparser python -m pytest -q research/code-audit/test_float.py"""
import json
import os
import re
import sys
from fractions import Fraction as Q

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
pytest.importorskip("pycparser")

import audit  # noqa: E402
import branches  # noqa: E402
import creader  # noqa: E402
import cvalues  # noqa: E402
import float_witness  # noqa: E402
import pieces  # noqa: E402
import surfaces  # noqa: E402
from creader import CFile, Refused  # noqa: E402
from cvalues import exact_view, narrow, nearest  # noqa: E402
from evaluate import Compiled  # noqa: E402
from test_constructs import changed_reader, disagreements, on, source  # noqa: E402

EXAMPLES = os.path.join(HERE, "examples")
with open(os.path.join(EXAMPLES, "floats.json")) as f:
    CASES = {c["name"]: c for c in json.load(f)}
FLOATS = os.path.join(EXAMPLES, "floats.c")
TWIN = os.path.join(EXAMPLES, "join_float")
with open(os.path.join(TWIN, "join.json")) as f:
    TWINS = json.load(f)


# the examples ------------------------------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def rows():
    return {name: branches.run_case((EXAMPLES, c, 300)) for name, c in CASES.items()}


@pytest.mark.parametrize("name, verdict", [("settle", "VERIFIED"), ("settle, other options", "VERIFIED"), ("grown", "VERIFIED"),
                                           ("dropped", "REFUTED"), ("split", "UNKNOWN")])
def test_example(rows, name, verdict):
    r = rows[name]
    assert r["bad"] == [] and r["skipped"] == 0 and r["counts checked"] > 0 and min(r["per path"]) > 50
    assert [m["verdict"] for m in r["meet"]] == [verdict]
    assert r["cflags"] == CASES[name].get("cflags", []) and r["exact view"]["undecided"] == 0


@pytest.mark.parametrize("name", CASES)
def test_example_at_edge_values(tmp_path, name):
    """At -O0 and at -O2, with subnormal and huge values."""
    f, r = branches.read(EXAMPLES, CASES[name])
    bad, used = disagreements(tmp_path, f, {CASES[name]["function"]: (f.table, r)}, 900)
    assert bad == [] and used[CASES[name]["function"]] > 100


def test_the_two_views_can_take_different_paths(rows):
    """That is reported, with one input, and is not a disagreement."""
    v = rows["settle"]["exact view"]
    assert v["other path"] > 0 and rows["settle"]["bad"] == []
    f, r = branches.read(EXAMPLES, CASES["settle"])
    at = v["for example"]["at"]
    q = Q(at["p.speed"]) * Q(2, 3) + Q(1, 10)
    exact = 1 if q > Q(at["p.limit"]) else 2  # path 1 is the one with the condition true
    assert v["for example"]["exact"] == exact and v["for example"]["rounded"] == 3 - exact
    assert branches.classify(f.table, r["paths"], at)[0] == [2 - exact]


def test_the_witness_of_the_jump(rows):
    w = rows["dropped"]["meet"][0]["witness"]
    r = Q(w["state"]["r"])
    assert r == Q(w["state"]["s"]) and w["jump"].startswith("about ")
    assert abs(float(w["jump"][6:]) - float(r) ** (1 / 3)) < 1e-6
    assert all(narrow(x) == x for at in w["compiled at"] for x in at.values())


def test_the_proof_for_powers_needs_the_surface_inside_the_bases(monkeypatch):
    f, r = branches.read(EXAMPLES, CASES["grown"])
    real = [cvalues.exact_path(f.table, p) for p in r["paths"]]

    def reason():
        ring = surfaces.Ring({"r": "pos", "s": "pos"})
        c = real[0].conditions[0][0]
        return surfaces.agree(ring, f.table, surfaces.surface(ring, f.table, c.left, c.right), [], [(real[0].out[0], real[1].out[0])])

    assert not reason()
    once = surfaces._put
    monkeypatch.setattr(surfaces, "_put", lambda ring, p, t, v: p if any(ring.atoms[a][0] == "pow" for m in p for a, _ in m)
                        else once(ring, p, t, v))
    assert reason()


# C leaves open which zero fmin(-0, +0) is; + 0.0 makes it +0 and changes nothing else.
# one construct at a time -------------------------------------------------------------------------------------------
BODIES = """
typedef struct { float a; double b; float c[3]; } mixed;
typedef struct { mixed m; float last; } nested;
static const float THIRD = 1.0 / 3.0;
static const float TENTH = 0.1f;
static const double WIDE = 0.1f;
void locals(double x, double y, double *o) { float a = x * y; float b; b = x - y; o[0] = a; o[1] = b; o[2] = a * b; }
void parameters(float x, double y, double *o) { o[0] = x * x; o[1] = x * y; o[2] = x + x * x; }
void compound(float x, double y, double *o) { x += y; o[0] = x; x *= 0.1; o[1] = x; x /= 3; o[2] = x; }
void elements(const float u[3], float *v, double *o) { v[0] = u[0] * u[1] + u[2]; o[0] = u[0] * u[1] + u[2]; v[1] = o[0]; }
void members(const mixed *p, mixed *o) { o->a = p->a * p->c[1]; o->b = p->a * p->c[2] + p->b; o->c[0] = p->b;
  o->c[1] = p->c[2]; o->c[2] = p->c[0] / 3.0; }
void inner(const nested *p, nested *o) { o->m.a = p->last * p->m.b; o->m.b = p->last * p->m.a; o->last = p->m.c[2] - p->m.b;
  o->m.c[0] = p->m.b; o->m.c[1] = p->m.c[1]; o->m.c[2] = p->m.b * p->m.c[0]; }
static float shorter(double x) { return x / 3.0; }
static double longer(float x) { return x / 3.0f; }
void returned(double x, float y, double *o) { o[0] = shorter(x); o[1] = longer(x); o[2] = longer(y) * shorter(y); }
void constants(float x, double *o) { o[0] = THIRD; o[1] = x * TENTH; o[2] = WIDE * x; o[3] = THIRD + 1.0; }
void literals(float x, double *o) { o[0] = 0.1f; o[1] = x * 0.1f; o[2] = x * 0.1; o[3] = 3.0F * x; o[4] = -0.7f; }
void integers(float x, double *o) { o[0] = 16777217 * x; o[1] = x + 1; o[2] = 3 / x; o[3] = 16777217 * 1.0; }
void casts(double x, float y, double *o) { o[0] = (float)x; o[1] = (double)y * y; o[2] = (float)(y * x) * y; o[3] = (float)16777217; }
void library(double x, float y, double *o) { o[0] = sqrtf(fabsf(x)); o[1] = fabsf(y); o[2] = fminf(x, y) + 0.0f; o[3] = fmaxf(y, x) + 0.0f;
  o[4] = sqrt(fabs(y)); o[5] = fmin(y, x) + 0.0; }
void powers(float r, double s, double *o) { if (r > 0.0f && s > 0.0) { o[0] = pow(s, 1.0 / 3.0); o[1] = powf(s, 1.0 / 3.0);
  o[2] = pow(r, -5.0f / 7.0f); o[3] = powf(r, 0.3f); o[4] = pow(s, THIRD); o[5] = pow(s, 0.5); }
  else { o[0] = r; o[1] = s; o[2] = 0.0; o[3] = 0.0; o[4] = 0.0; o[5] = 0.0; } }
void whole_powers(float r, double s, double *o) { o[0] = pow(s, 2.0); o[1] = powf(r, 3); o[2] = pow(r, 0); o[3] = pow(s, -2); }
void choice(float x, double y, double *o) { o[0] = x > y ? x : 0.1; o[1] = x > 0.0f ? x : 0.1f; o[2] = x > 1.0f ? 1 : x * x; }
void tested(float x, float y, double *o) { if (x > 0.1) o[0] = 1.0; else o[0] = 2.0; if (x * y >= 0.1f) o[1] = 1.0; else o[1] = 2.0; }
void negative(float x, double *o) { o[0] = -x * x; o[1] = -(x * 0.1f); }
"""


@pytest.fixture(scope="module")
def bodies(tmp_path_factory):
    f = CFile(source(tmp_path_factory.mktemp("bodies"), BODIES))
    names = [n for n in re.findall(r"^void (\w+)", BODIES, re.M)]
    return f, {fn: (f.table, f.extract_paths(fn)) for fn in names}


def test_each_construct_against_the_compiler(tmp_path, bodies):
    f, results = bodies
    bad, used = disagreements(tmp_path, f, results)
    assert bad == [] and used.keys() == results.keys() and min(used.values()) > 60, used


def test_float_op_int_is_done_in_float_and_float_op_double_in_double(bodies):
    f, results = bodies
    at = {"x": narrow(0.1), "y": 0.1}
    x = at["x"]
    (o0, o1, o2), = [branches.numbers(f.table, p.out, at, {}) for p in results["parameters"][1]["paths"]]
    assert (o0, o1, o2) == (narrow(x * x), x * 0.1, narrow(x + narrow(x * x))) and x * x != o0
    assert branches.numbers(f.table, results["integers"][1]["paths"][0].out[:1], {"x": 1.0}, {}) == [2.0**24]


@pytest.mark.parametrize("function, output, value", [
    ("constants", 0, Q(1, 3)), ("constants", 3, Q(4, 3)), ("literals", 0, Q(1, 10)), ("literals", 4, Q(-7, 10)),
    ("constants", 1, Q(1, 5)), ("constants", 2, Q(1, 5)), ("casts", 3, Q(16777217)), ("integers", 0, Q(2 * 16777217))])
def test_exact_values_of_constants(bodies, function, output, value):
    """At x = 2. In the exact view a constant is what its expression says, however it is stored."""
    f, results = bodies
    env = dict.fromkeys(results[function][1]["names"], Q(2))
    node = results[function][1]["paths"][0].out[output]
    assert cvalues.exact(f.table, [node], env) == cvalues.exact(f.table, exact_view(f.table, [node]), env) == [value]


def test_the_exact_view_has_no_types(bodies):
    f, results = bodies
    for _, r in results.values():
        for p in r["paths"]:
            real = cvalues.exact_path(f.table, p)
            nodes = real.out + [n for c, _ in real.conditions for n in (c.left, c.right)] + [n for _, n in real.needs]
            assert not cvalues.has_float(f.table, nodes) and exact_view(f.table, nodes) == nodes


def test_exact_powers(bodies):
    f, results = bodies
    p = next(p for p in results["powers"][1]["paths"] if all(t for _, t in p.conditions))
    third, thirdf, minus, tenths, constant, half = (f.table.nodes[i] for i in exact_view(f.table, p.out))
    exponents = [f.table.nodes[n[2]][1] for n in (third, thirdf, tenths, constant)]
    assert [n[0] for n in (third, thirdf, tenths, constant)] == ["pow"] * 4 and exponents == [Q(1, 3), Q(1, 3), Q(3, 10), Q(1, 3)]
    assert minus[0] == "/" and f.table.nodes[minus[2]][0] == "pow" and f.table.nodes[f.table.nodes[minus[2]][2]][1] == Q(5, 7)
    assert half[0] == "sqrt"
    q = results["whole_powers"][1]["paths"][0]
    r, s = f.table.var("r"), f.table.var("s")
    square = f.table.add("*", s, s)
    assert exact_view(f.table, q.out) == [square, f.table.add("*", f.table.add("*", r, r), r), f.table.num(1),
                                          f.table.add("/", f.table.num(1), square)]
    assert [f.table.nodes[i][0] for i in q.out] == ["pow", "powf", "pow", "pow"]  # the rounded view calls the function


@pytest.mark.parametrize("call, needs", [("pow(x, 1.0 / 3.0)", "positive"), ("powf(x, -0.5f)", "positive"), ("pow(x, -2)", "nonzero"),
                                         ("pow(x, 65)", "positive"), ("pow(x, 2)", None), ("sqrtf(x)", "nonneg")])
def test_what_a_power_needs_of_its_base(tmp_path, call, needs):
    f = CFile(source(tmp_path, on("float x, double *f", f"f[0] = {call};")))
    p, = f.extract_paths("f")["paths"]
    assert [(k, f.table.nodes[n]) for k, n in p.needs if f.table.nodes[n][0] == "var"] == ([(needs, ("var", "x", "float"))] if needs else [])


def test_a_literal_is_rounded_once():
    """Through double the first one falls on the middle of two floats and goes the wrong way."""
    q = 1 + Q(1, 2**24) + Q(1, 2**60)
    assert nearest(q, "float") == 1 + 2.0**-23 and narrow(float(q)) == 1.0
    assert nearest(1 + Q(1, 2**24), "float") == 1.0
    with pytest.raises(OverflowError):
        nearest(Q(10) ** 39, "float")


# refused -----------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("text, message", [
    (on("float x, float e, double *f", "f[0] = powf(x, e);"), "the exponent e of powf is not constant"),
    (on("float x, double *f", "double e = x; f[0] = pow(2.0, e);"), "the exponent e of pow is not constant"),
    (on("float x, double *f", "f[0] = pow(x, sqrt(2.0));"), "is not a rational number"),
    (on("float x, double *f", "f[0] = 1e39f;"), "too large for a float"),
    (on("long double x, double *f", "f[0] = x;"), "parameter x of f is not a double, float or int"),
    (on("double x, double *f", "f[0] = (long double)x;"), "cast to long double"),
    (on("float x, double *f", "f[0] = x * 0.1L;"), "constant 0.1L"),
    (on("float x, double *f", "f[0] = cbrtf(x);"), "cbrtf"),
], ids=["exponent", "exponent in a local", "irrational exponent", "too large", "long double", "cast", "L literal", "other function"])
def test_refused(tmp_path, text, message):
    with pytest.raises(Refused, match=message):
        CFile(source(tmp_path, text)).extract_paths("f")


@pytest.mark.parametrize("old, new, refused", [
    ("double v = u->m / u->h;\n  out", "float v = u->m / u->h;\n  out", True), ("double c = sqrt", "float c = sqrt", True),
    ("double wh =", "float wh =", True), ("fmin(sl.lo, sr.lo)", "fminf(sl.lo, sr.lo)", True),
    ("typedef struct { double g; }", "typedef struct { float g; }", True), ("double h = u->h;", "float h = u->h;", False)],
    ids=["flux", "speeds", "update", "library", "struct", "validity check"])
def test_the_audit_of_a_mapping_refuses_float(tmp_path, old, new, refused):
    """The validity checks of the file are not read: the audit runs them compiled, so float is no question there."""
    with open(os.path.join(EXAMPLES, "shallow.c")) as f, open(os.path.join(EXAMPLES, "shallow.json")) as g:
        text, mapping = f.read(), json.load(g)
    assert text.count(old) == 1
    (tmp_path / "s.c").write_text(text.replace(old, new))
    if refused:
        with pytest.raises(Refused, match="computes in float"):
            audit.Model(str(tmp_path / "s.c"), mapping)
    else:
        audit.Model(str(tmp_path / "s.c"), mapping)


# compiler options --------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("option", ["-ffast-math", "-Ofast", "-march=native", "-mfpmath=387", "-std=c99", "-O1", "-DX", ""])
def test_other_options_are_refused(option):
    with pytest.raises(Refused, match="is not one of"):
        CFile(FLOATS, cflags=[option])


def test_flt_eval_method(monkeypatch):
    """On this machine only a target option changes it, and the job may not give one. So put it into the builds."""
    monkeypatch.setattr(creader, "BUILDS", (creader.BUILDS[0], [*creader.BUILDS[1], "-mfpmath=387"]))
    with pytest.raises(Refused, match="FLT_EVAL_METHOD is 2 with .*only 0 is read"):
        CFile(FLOATS)


def test_an_option_that_changes_a_macro(tmp_path):
    """The reader sees the text that gcc compiles with the same options, and that alone."""
    path = source(tmp_path, "void f(float x, double *o)\n{\n#if __FINITE_MATH_ONLY__\n    o[0] = x;\n#else\n    o[0] = 2 * x;\n#endif\n}")
    for flags, other, value in (((), ("-ffinite-math-only",), 6.0), (("-ffinite-math-only",), (), 3.0)):
        f = CFile(path, cflags=flags)
        r = f.extract_paths("f")
        assert branches.numbers(f.table, r["paths"][0].out, {"x": 3.0}, {}) == [value]
        assert disagreements(tmp_path, f, {"f": (f.table, r)}, 30)[0] == []
        assert disagreements(tmp_path, CFile(path, cflags=other), {"f": (f.table, r)}, 30)[0] != []


def test_every_listed_option_is_accepted_and_used(tmp_path):
    f = CFile(FLOATS, cflags=creader.CFLAGS)
    assert disagreements(tmp_path, f, {"dropped": (f.table, f.extract_paths("dropped"))}, 60)[0] == []


# planted faults in the reader --------------------------------------------------------------------------------------
COMMON = "        kind = _common(left[0], right[0])\n        a, b = "
LIBRARY = 'kind, now = "float" if fn[-1] == "f" else "double", self.path_now'
D, F = "double x, double y, double *f", "float x, float y, double *f"
TO_FLOAT = "float x, float y, float *f"
FAULTS = [  # (name, text of the reader, planted text, C text that shows it, C text with the same bits all the same or None)
    ("rounding dropped at a store", "store[key] = self._to(store.type_of(key), value)", "store[key] = value[1]",
     on(D, "float a; a = x * y; f[0] = a;"), on(F, "float a; a = x * y; f[0] = a;")),
    ("rounding dropped at an initializer", "new[0] = self._to(kind, self._expr(st.init, env, True)) if kind",
     "new[0] = self._expr(st.init, env, True)[1] if kind", on(D, "float a = x * y; f[0] = a;"), None),
    ("rounding dropped at a return", 'if kind == "int" else self._to(kind, self._expr(st.expr, env, True))',
     'if kind == "int" else self._expr(st.expr, env, True)[1]',
     on(D, "f[0] = g(x);", "static float g(double x) { return x / 3.0; }"), None),
    ("rounding dropped at an argument", "value = self._to(p.kind, (kind, value))", "pass",
     on(D, "f[0] = g(x);", "static double g(float x) { return x / 3.0; }"), None),
    ("rounding dropped at an argument of the library", "values = [self._to(kind, a) for a in args]", "values = [a for _, a in args]",
     on(D, "f[0] = fmaxf(x, y) - sqrtf(fabsf(x));"), None),
    ("rounding dropped at a constant", "return kind, self._to(kind, self._expr(d.init, ChainMap({})))",
     "return kind, self._expr(d.init, ChainMap({}))[1]", on(D, "f[0] = K * x;", "static const float K = 5.0 / 3.0 - 1.0;"), None),
    ("rounding dropped at a cast", "return kind, self._to(kind, self._expr(node.expr, env, whole))",
     "return kind, self._expr(node.expr, env, whole)[1]", on(D, "f[0] = (float)x * y;"), None),
    ("float op float done in double", COMMON, COMMON.replace("_common(left[0], right[0])", '"double"'),
     on(F, "f[0] = x * y;"), on(TO_FLOAT, "f[0] = x * y; f[1] = x + y; f[2] = x - y; f[3] = x / y;")),
    ("an f literal read as double", "return node.type, self._literal_value(node)",
     'node.type = "double"; return node.type, self._literal_value(node)', on(TO_FLOAT, "f[0] = x * 0.1f;"),
     on(TO_FLOAT, "f[0] = x * 0.25f;")),
    ("sqrtf read as sqrt", LIBRARY, 'fn, kind, now = fn.rstrip("f"), "double", self.path_now',
     on(F, "f[0] = sqrtf(x);"), on(TO_FLOAT, "f[0] = sqrtf(x);")),
    ("double op float done in float", 'for k in ("double", "float", "int")', 'for k in ("float", "double", "int")',
     on(TO_FLOAT, "f[0] = 0.1 * x;"), on(TO_FLOAT, "f[0] = 0.5 * x;")),
]


@pytest.mark.parametrize("old, new, shown_by, hidden", [r[1:] for r in FAULTS], ids=[r[0] for r in FAULTS])
def test_a_planted_fault_is_caught_by_the_compiled_code(tmp_path, old, new, shown_by, hidden):
    """hidden: C text where rounding twice gives the same bits as rounding once, so there no input can show the fault."""
    reader = changed_reader(old, new)
    for k, text in enumerate((shown_by, hidden) if hidden else (shown_by,)):
        path = source(tmp_path, text, f"t{k}.c")
        for read, wrong in ((CFile, False), (reader.CFile, k == 0)):
            f = read(path)
            bad, used = disagreements(tmp_path, f, {"f": (f.table, f.extract_paths("f"))}, 900)
            assert bool(bad) == wrong and used["f"] > 100, bad[:1]


def test_half_of_a_float_done_in_float_shows_only_where_it_is_subnormal(tmp_path):
    """0.5 * x as a double. In float it is exact too, unless the last bit of a subnormal is lost."""
    f = changed_reader('for k in ("double", "float", "int")', 'for k in ("float", "double", "int")').CFile(
        source(tmp_path, on("float x, double *f", "f[0] = 0.5 * x;")))
    bad, used = disagreements(tmp_path, f, {"f": (f.table, f.extract_paths("f"))}, 900)
    assert bad and all(re.search(r"'x': -?1\.401298464324817e-45}", b) for b in bad) and used["f"] > 800


def test_planted_fault_the_exponent_is_rounded_in_the_exact_view(tmp_path, monkeypatch):
    """No bits can show it: the rounded view is the same. The exact value and the verdict do."""
    def cube_root():
        f = CFile(source(tmp_path, on("double x, double *f", "f[0] = pow(x, 1.0 / 3.0);")))
        r = f.extract_paths("f")
        assert disagreements(tmp_path, f, {"f": (f.table, r)}, 60)[0] == []
        return cvalues.bounds(f.table, r["paths"][0].out, {"x": Q(8)})[0]

    def verdict():
        return [m["verdict"] for m in branches.run_case((EXAMPLES, CASES["grown"], 60))["meet"]]

    assert cube_root() == (2, 2) and verdict() == ["VERIFIED"]
    monkeypatch.setattr(cvalues, "exact", lambda table, roots, env: list(map(Q, cvalues.doubles(table, roots, env))))
    low, high = cube_root()
    assert low <= high < 2 and verdict() != ["VERIFIED"]


def test_planted_fault_a_free_symbol_is_taken_for_a_witness(rows):
    """split has no jump, but its two powers as free symbols do differ from s. The true powers show no difference."""
    m, = rows["split"]["meet"]
    assert m["verdict"] == "UNKNOWN" and "witness" not in m and "jump at a limit" not in m


# the witness rule --------------------------------------------------------------------------------------------------
def test_a_mistake_counts_and_rounding_does_not(tmp_path):
    f = CFile(FLOATS)
    r = f.extract_paths("settle")
    code = Compiled(f, ["settle"], [], str(tmp_path / "b"), (), r["out_names"])
    k = r["out_names"].index("load")
    state = {"p.speed": 3.0, "p.depth": 1.0, "p.limit": 1.0}
    (path,), _ = branches.classify(f.table, r["paths"], state)
    formula = r["paths"][path].out[k]
    q = 3 * Q(2, 3) + Q(1, 10)
    right = q / 2 + Q(1, 4)

    def counts(textbook, S=2):
        return float_witness.counts(code, "settle", k, f.table, formula, state, textbook, S)

    assert counts(right).D == 0 and not counts(right).counts
    big, small = counts(right + Q(1, 1000)), counts(right + Q(1, 10**7))
    assert big.D == Q(1, 1000) and big.counts and big.R >= Q(2, 2**24)
    assert small.D == Q(1, 10**7) and not small.counts
    assert not counts(right + Q(1, 1000), 1000).counts  # S is large, so 1/1000 may be rounding
    edge = 100 * big.R
    assert counts(right + edge).counts and not counts(right + edge * Q(999, 1000)).counts
    with pytest.raises(ValueError, match="is not a float"):
        float_witness.counts(code, "settle", k, f.table, formula, {**state, "p.speed": 0.1}, right, 2)


def test_a_jump_at_neighbouring_floats(tmp_path):
    f = CFile(FLOATS)
    results = {fn: f.extract_paths(fn) for fn in ("dropped", "split")}
    code = Compiled(f, list(results), [], str(tmp_path / "b"))

    def jump(fn, at, up=True, v="r"):
        return float_witness.jump(code, fn, 0, f.table, results[fn]["paths"], at, v, up, 2, 2)

    assert jump("dropped", {"r": 1.0, "s": 1.0})
    assert not jump("split", {"r": 1.0, "s": 1.0})  # the paths change there, the value does not
    assert not jump("dropped", {"r": 1.0, "s": 1.0}, up=False)  # the same path on both sides
    assert not jump("dropped", {"r": 3.0, "s": 1.0})
    with pytest.raises(ValueError, match="is not a float"):
        jump("dropped", {"r": 1.0 + 2.0**-29, "s": 1.0})


def test_no_jump_where_rounding_changes_the_path(tmp_path, rows):
    f = CFile(FLOATS)
    r = f.extract_paths("settle")
    code = Compiled(f, ["settle"], [], str(tmp_path / "b"), (), r["out_names"])
    at = rows["settle"]["exact view"]["for example"]["at"]
    for up in (True, False):
        assert not float_witness.jump(code, "settle", 0, f.table, r["paths"], at, "p.limit", up, 0, 0)


# the cut -----------------------------------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def joined():
    return [pieces.run_case(TWIN, c, 1000) for c in TWINS]


@pytest.mark.parametrize("k", [0, 1])
def test_the_float_twin_of_the_join(tmp_path, joined, k):
    from test_pieces import intended

    f, cut = branches.read(TWIN, TWINS[k])
    want = intended(TWINS[k]["fixed"]["dim"])
    want[1][1]["at"] = "float(xi)"  # the double xi is converted to the float parameter
    symbols = [f.table.var(f"sample#1.out.f[{i}]", "float") for i in (0, 1)]
    assert all(pieces.recorded(f.table, p) == want and p.out == symbols for p in cut["paths"])
    r = joined[k]
    assert r["bad"] == [] and r["skipped"] == 0 and r["counts checked"] > 0 and r["whole"] == []
    assert len(r["joined"]["paths"]) == 16 and min(r["per path"]) > 30
    bad, used = disagreements(tmp_path, branches.load(TWIN, TWINS[k]), {"face_flux": (r["table"], r["joined"])}, 900)
    assert bad == [] and used["face_flux"] > 100


PASSED = on("double x, double *f", "float a; est(x, &a); f[0] = a;",
            "static void est(float x, float *p) { if (x > 0.1f) *p = x / 3.0; else *p = x * 0.1; }")


def test_what_goes_into_an_opaque_call_is_converted(tmp_path):
    """Planted: the argument is passed on as a double. The values and the reading of the whole function both show it."""
    path = source(tmp_path, PASSED)
    for read, wrong in ((CFile, False), (changed_reader("value = self._to(p.kind, (kind, value))", "pass").CFile, True)):
        f = read(path)
        cut = f.extract_paths("f", {}, None, ("est",))
        r = pieces.compose(f.table, cut, pieces.read_pieces(f, cut, {}))
        assert bool(disagreements(tmp_path, f, {"f": (f.table, r)})[0]) == wrong
        if not wrong:
            assert pieces.differences(r, f.extract_paths("f")) == []


def test_a_float_output_in_terms_of_others(tmp_path):
    f = CFile(source(tmp_path, on("float x, float y, float *a, double *b", "*a = x * y; *b = x * y + 1.0;")))
    paths = f.extract_paths("f")["paths"]
    got = pieces.in_terms_of(f.table, paths, "b[0]", {"a[0]": "A"})["paths"][0]
    assert got["inputs"] == [] and f.table.nodes[got["formula"]][0] == "+"
    assert f.table.substitute([got["formula"]], {f.table.var("A", "float"): paths[0].out[0]}) == [paths[0].out[1]]
