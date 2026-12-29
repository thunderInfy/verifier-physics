"""Tests of double and array parameters, compound assignment, casts, -D options and stdio.h in the reader.
uv run --with pycparser python -m pytest -q research/code-audit/test_constructs.py"""
import ctypes
import decimal
import json
import os
import random
import subprocess
import sys
import types
from decimal import Decimal

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
pytest.importorskip("pycparser")

import audit  # noqa: E402
import branches  # noqa: E402
import creader  # noqa: E402
import surfaces  # noqa: E402
from algebra import Ring, Unsupported  # noqa: E402
from creader import CFile, Refused  # noqa: E402
from cvalues import narrow  # noqa: E402
from evaluate import Compiled  # noqa: E402

EXAMPLES = os.path.join(HERE, "examples")
with open(os.path.join(EXAMPLES, "constructs.json")) as f:
    CASES = {c["name"]: c for c in json.load(f)}
SOUND = os.path.join(EXAMPLES, "sound_flux.c")
HEAD = """#include <math.h>
#include <stdio.h>
typedef struct { double x; double y; } given;
typedef struct { double f; } result;
"""
EDGES = [0.0, -0.0, 5e-324, -5e-324, 2.2250738585072014e-308, 1e-160, -1e-160, 0.1, 1 / 3, 1.0, -1.0, 1 + 2.0**-52, 3.0,
         -7.0, 2.0**53, 2.0**53 + 2, 1e154, -1e154, 1.7976931348623157e308]
FLOAT_EDGES = [0.0, -0.0, 2.0**-149, -(2.0**-149), 2.0**-126, narrow(1e-20), narrow(-1e-20), narrow(0.1), narrow(1 / 3), 1.0,
               -1.0, 1 + 2.0**-23, 3.0, -7.0, 2.0**24, 2.0**24 + 2, narrow(1e19), narrow(-1e19), 2.0**128 - 2.0**104]


def source(tmp_path, text, name="t.c"):
    path = tmp_path / name
    path.write_text(HEAD + text + "\n")
    return str(path)


def disagreements(tmp_path, original: CFile, results: dict, samples=300) -> tuple[list, dict]:
    """Compare results of extract_paths, {function: (table, result)}, with the compiled original at -O0 and -O2.
    Returns the disagreements and the number of inputs that each function was compared on."""
    where = tmp_path / f"build{len(list(tmp_path.iterdir()))}"
    fixed = {k: v for _, r in results.values() for k, v in r["fixed"].items()}
    writes = {p for _, r in results.values() for p in r["outputs"]}
    builds = {o: Compiled(original, list(results), [], str(where / o[1:]), (o,), (), fixed, writes) for o in ("-O0", "-O2")}
    bad, used = [], {}
    for fn, (table, r) in results.items():
        rng = random.Random(4)
        unlisted = {v for p in r["paths"] for v in table.variables(p.out)} - set(r["names"])
        if unlisted:
            bad.append(f"{fn}: the formulas use {sorted(unlisted)}, not listed as inputs")
            continue
        floats = builds["-O2"].floats[fn]
        for n in range(samples):
            env = {v: rng.choice(FLOAT_EDGES if v in floats else EDGES) if n % 3 == 0 else
                   rng.choice(branches.POOL) if n % 3 == 1 else rng.uniform(-5, 5) for v in r["names"]}
            env = {v: narrow(x) if v in floats else x for v, x in env.items()}
            try:
                (k,), memo = branches.classify(table, r["paths"], env)
            except branches.NotFinite:
                continue
            used[fn] = used.get(fn, 0) + 1
            mine = [memo[i] for i in r["paths"][k].out]
            for o, code in builds.items():
                code.outputs = r["out_names"]
                theirs = code.call(fn, env)
                if list(map(branches.bits, mine)) != list(map(branches.bits, theirs)):
                    bad.append(f"{fn} at {o}: formula {mine}, compiled {theirs}, at {env}")
    return bad, used


# the example -------------------------------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def rows():
    return {name: branches.run_case((EXAMPLES, c, 200)) for name, c in CASES.items()}


@pytest.mark.parametrize("name", CASES)
def test_example_agrees_with_the_compiled_code(rows, name):
    r = rows[name]
    assert r["bad"] == [] and r["skipped"] == 0 and r["counts checked"] > 0 and all(r["per path"])
    assert r["defines"] == CASES[name].get("defines", [])
    assert [m["verdict"] for m in r["meet"]] == ["VERIFIED"]
    assert [x["apart"] for x in r["assumes"]] == [["ql", "f"], ["qr", "f"], ["f", "fastest"]]


@pytest.mark.parametrize("name", CASES)
def test_example_at_edge_values(tmp_path, name):
    f, r = branches.read(EXAMPLES, CASES[name])
    bad, used = disagreements(tmp_path, f, {"sound_flux": (f.table, r)}, 900)
    assert bad == [] and used["sound_flux"] > 100


def test_inputs_and_outputs_of_the_example():
    r = CFile(SOUND).extract_paths("sound_flux")
    assert r["names"] == ["ql[0]", "ql[1]", "qr[0]", "qr[1]", "k", "d", "fastest[0]"]  # f is written first
    assert r["out_names"] == ["f[0]", "f[1]", "fastest[0]"]


def test_the_options_change_the_formula():
    """Formulas of one configuration are not true of another: each must fail against the others' compiled code."""
    c = CASES["upwind"]
    signs = dict.fromkeys(c["positive"], "pos")
    options = [(), ("DAMP=0.5",), ("CENTRAL",)]
    for mine in options:
        f, r = branches.read(EXAMPLES, {**c, "defines": mine})
        for theirs in options:
            bad = branches.test_paths(CFile(SOUND, defines=theirs), "sound_flux", f.table, r["paths"], r["names"], signs, 40)["bad"]
            assert bool(bad) == (mine != theirs)


def test_options_on_the_command_line():
    out = subprocess.run([sys.executable, os.path.join(HERE, "branches.py"), os.path.join(EXAMPLES, "constructs.json"),
                          "-D", "UNUSED=3", "--samples", "20"], capture_output=True, text=True, check=True).stdout
    assert "only for the options -D DAMP=0.5 -D UNUSED=3" in out
    assert "only if ql and f do not overlap: line 15 reads through ql after line 14 wrote through f" in out


# one construct at a time -------------------------------------------------------------------------------------------
BODIES = """
void by_value(double x, double y, double *o) { x = x + y; o[0] = x * y; y -= x; o[1] = y; }
static void twice(double x, double *o) { x *= 2.0; o[0] = x; }
void passed(double x, double *o) { twice(x, o); o[1] = x; }
void passed_sum(double x, double *o) { twice(x + 1, o); o[1] = o[0] / 3; }
void passed_int(double x, double *o) { twice(3, o); o[0] = o[0] / x; }
void sized(const double u[3], double f[3]) { f[2] = u[0] - u[2]; f[0] = u[1] * u[2]; f[1] = u[0]; }
void swapped(double u[2]) { double t = u[0]; u[0] = u[1]; u[1] = t; }
void in_place(double *u) { u[1] = u[1] / 2 + u[0]; }
void read_after_write(double *u) { u[0] = u[1] + 1.0; u[2] = u[0] * u[0]; }
void clipped(double *u, double m) { if (u[0] > m) u[0] = m; else u[0] = u[0]; }
void read_on_one_path(double *u, double m) { if (m > 0.0) u[0] = m; else u[0] *= 2.0; }
void with_struct(const given *a, const double w[2], double *o) { o[0] = a->x * w[1] - a->y * w[0]; }
void to_struct(const double *u, double k, result *o) { o->f = u[1] / k - u[0]; }
void long_array(const double *u, double *o) { o[10] = u[2]; o[2] = u[10]; }
static void inner(const double v[2], double w[2]) { w[0] = v[1]; w[1] = v[0]; }
void through_a_call(const double *u, double *o) { inner(u, o); o[1] += u[2]; }
void times_sum(double a, double b, double c, double *o) { a *= b + c; o[0] = a; }
void minus_difference(double a, double b, double c, double *o) { a -= b - c; o[0] = a; }
void by_product(double a, double b, double c, double *o) { a /= b * c; o[0] = a; }
void by_quotient(double a, double b, double c, double *o) { a /= b / c; o[0] = a; }
void plus_all(double a, double b, double c, double *o) { a += b + c; o[0] = a; }
void itself(double a, double *o) { a *= a + 1; a += a; a -= a / 3; o[0] = a; }
void member(const given *a, result *o) { given t; t.x = a->x; t.x /= a->y; t.x -= 1; o->f = t.x; o->f *= t.x - a->y; }
void cast_literal(double x, double *o) { o[0] = (double)1 / 3 * x; o[1] = x * (double)-3; o[2] = x + (double)0; }
void cast_double(double x, double y, double *o) { o[0] = (double)x * y; o[1] = (double)(x * y) / (double)(double)y; }
void cast_minus(double x, double *o) { o[0] = -(double)0 + x; o[1] = -(double)x; o[2] = (double)-0.0 * x; }
void cast_float(double x, double *o) { o[0] = (float)x; o[1] = (float)(x / 3) * x; }
"""


@pytest.fixture(scope="module")
def bodies(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("bodies")
    f = CFile(source(tmp, BODIES))
    names = [n for n in f.functions if n not in ("twice", "inner")]
    results = {n: (f.table, f.extract_paths(n)) for n in names}
    return f, results, disagreements(tmp, f, results)


def test_each_construct_against_the_compiler(bodies):
    f, results, (bad, used) = bodies
    assert bad == [] and all(used[n] > 100 for n in results)


@pytest.mark.parametrize("name, names, out_names", [
    ("swapped", ["u[0]", "u[1]"], ["u[0]", "u[1]"]),
    ("in_place", ["u[0]", "u[1]"], ["u[1]"]),
    ("read_after_write", ["u[1]"], ["u[0]", "u[2]"]),  # u[0] is read only after it is set: not an input
    ("read_on_one_path", ["u[0]", "m"], ["u[0]"]),
    ("sized", ["u[0]", "u[1]", "u[2]"], ["f[0]", "f[1]", "f[2]"]),
    ("long_array", ["u[2]", "u[10]"], ["o[2]", "o[10]"]),
])
def test_what_is_an_input_and_what_an_output(bodies, name, names, out_names):
    r = bodies[1][name][1]
    assert (r["names"], r["out_names"]) == (names, out_names)


def test_straight_line_reading_gives_the_same_result(bodies):
    f, results, _ = bodies
    for name in results.keys() - {"clipped", "read_on_one_path"}:
        r, one = results[name][1], f.extract(name)
        assert one["out"] == r["paths"][0].out
        assert all(one[k] == r[k] for k in ("inputs", "names", "out_names", "assumes", "defines"))


# refusals ----------------------------------------------------------------------------------------------------------
def on(params, body, before=""):
    return f"{before}\nvoid f({params})\n{{ {body} }}"  # the body is on line 7


U = "const double u[3], double *f"
REFUSED = [
    ("index is an expression outside the size", on(U, "f[0] = u[1 + 2];"), "line 7: index 3 is outside u"),
    ("index is a parameter", on("const double *u, double i, double *f", "f[0] = u[i];"), "line 7: index i is not"),
    ("negative index", on(U, "f[0] = u[-1];"), "line 7: index -1 is not"),
    ("octal index", on("const double *u, double *f", "f[0] = u[010];"), "line 7: index 010 is not"),
    ("index is a cast", on(U, "f[0] = u[(int)1];"), "line 7: index .int. 1 is not"),
    ("array and index swapped", on(U, "f[0] = 0[u];"), "line 7: index on something that is not an array"),
    ("index outside the size", on(U, "f[0] = u[3];"), "line 7: index 3 is outside u, declared with 3 elements"),
    ("write outside the size", on("double x, double f[1]", "f[0] = x; f[1] = x;"), "line 7: index 1 is outside f"),
    ("index outside the size of the caller", on(U, "g(u, f);", "static void g(const double *v, double *f) { f[0] = v[3]; }"),
     "line 5: index 3 is outside v, declared with 3"),
    ("star of a double", on(U, "f[0] = *f[1];"), "line 7: operator \\*"),
    ("write through a star of a double", on("double x, double *f", "f[0] = x; *x = x;"), "line 7: index on something that is not an array"),
    ("pointer arithmetic", on(U, "f[0] = *(u + 1);"), "line 7: operator \\*"),
    ("pointer arithmetic as an argument", on(U, "g(u + 1, f);", "static void g(const double *v, double *f) { f[0] = v[0]; }"),
     "line 7: pointer argument that is neither"),
    ("address of an element", on(U, "g(&u[1], f);", "static void g(const double *v, double *f) { f[0] = v[0]; }"),
     "line 7: pointer argument that is neither"),
    ("pointer moved", on("const double *u, double *f", "u += 1; f[0] = u[0];"), "line 7: u is not a local double"),
    ("pointer increment", on("const double *u, double *f", "f[0] = u[0]; f++;"), "line 7: statement of kind UnaryOp"),
    ("pointer used as a number", on(U, "f[0] = u;"), "line 7: u is not a local double"),
    ("write to a const array", on("const double *u, double *f", "f[0] = 1.0; u[0] = 1.0;"), "line 7: write through a const"),
    ("write to an array that is const in the caller", on(U, "g(u); f[0] = u[0];", "static void g(double *v) { v[0] = 1.0; }"),
     "line 5: write through a const pointer"),
    ("index on a double", on("double x, double *f", "f[0] = x[0];"), "line 7: index on something"),
    ("index on a struct pointer", on("const given *a, double *f", "f[0] = a[0].x;"), "line 7:"),
    ("two indices", on("const double u[2][2], double *f", "f[0] = u[0][0];"), "line 6: parameter u of f is not"),
    ("size is a name", on("double n, double *f", "f[0] = n;", "#define N (1+1)\nstatic void g(double u[N]) { }")
     .replace("f[0] = n;", "g(f); f[0] = n;"), "size 1 \\+ 1 is not a decimal"),
    ("static size", on("const double u[static 3], double *f", "f[0] = u[0];"), "line 6: parameter u of f is not"),
    ("long double array", on("const long double *u, double *f", "f[0] = u[0];"), "line 6: parameter u of f is not"),
    ("long double", on("long double x, double *f", "f[0] = x;"), "line 6: parameter x of f is not"),
    ("integer parameter", on("int x, double *f", "f[0] = x;"), "line 6: parameter x of f is not"),
    ("volatile", on("volatile double *u, double *f", "f[0] = u[0];"), "line 6: parameter u of f is not"),
    ("pointer to pointer", on("double **u, double *f", "f[0] = u[0][0];"), "line 6: parameter u of f is not"),
    ("struct by value", on("given a, double *f", "f[0] = a.x;"), "line 6: parameter a of f is not"),
    ("element unset on one path", on("double x, double *f", "f[0] = x; if (x > 0.0) f[1] = x;"),
     r"f never sets f\[1\] \[path: line 7: x > 0.0 is false\]"),
    ("element that keeps its old value on one path", on("double *u", "if (u[0] > 1.0) u[0] = 1.0;"),
     r"f never sets u\[0\] \[path: line 7: u\[0\] > 1.0 is false\]"),
    ("element unset in a declared size", on("double x, double f[3]", "f[0] = x; f[2] = x;"), r"f never sets f\[1\]"),
    ("no output", on("double x, const double *u", "x = u[0];"), "there is no output to read"),
    ("one array passed twice", on("double *f", "g(f, f);", "static void g(const double *a, double *b) { b[0] = a[1]; }"),
     "line 7: g: a struct or array that is written to is passed twice"),
    ("array for a struct", on("const double *u, double *f", "g(u, f);", "static void g(const given *a, double *f) { f[0] = a->y; }"),
     "line 7: argument for a of g points to another type"),
    ("another struct type", on("const given *a, double *f", "g(a, f);", "typedef struct { double y; double x; } turned;\n"
     "static void g(const turned *a, double *f) { f[0] = a->x; }").replace("\n\nvoid", "\nvoid"), "points to another type"),
    ("too few arguments", on("double x, double *f", "g(f);", "static void g(double *f, double x) { f[0] = x; }"),
     "line 7: call of g with 1 arguments for 2 parameters"),
    ("array for a double", on("double *f", "g(f, f);", "static void g(double x, double *f) { f[0] = x; }"), "line 7: f is not a local double"),
    ("integer argument without a prototype", "\nvoid f(double *o)\n{ g(3, o); }\nvoid g(double x, double *o) { o[0] = x; }",
     "line 7: integer argument of g, which is defined later"),
    ("remainder assignment", on("double x, double *f", "x %= 2; f[0] = x;"), "line 7: assignment with %="),
    ("shift assignment", on("double x, double *f", "x <<= 2; f[0] = x;"), "line 7: assignment with <<="),
    ("chained compound", on("double x, double *f", "f[0] = 1.0; f[0] += x += 1.0;"), "line 7: operator \\+="),
    ("compound on an unset local", on("double x, double *f", "double t; t += x; f[0] = t;"), "line 7: value read before it is set"),
    ("compound on an unset member", on("double x, result *o", "o->f += x;"), "line 7: value read before it is set"),
    ("compound of integers", on("double x, double *f", "x *= 1 / 2; f[0] = x;"), "line 7: integer arithmetic"),
    ("increment", on("double x, double *f", "x++; f[0] = x;"), "line 7: statement of kind UnaryOp"),
    ("cast of integer arithmetic", on("double x, double *f", "f[0] = x * (double)(1 / 2);"), "line 7: integer arithmetic"),
    ("cast to int", on("double x, double *f", "f[0] = (int)x;"), "line 7: cast to int"),
    ("cast to long double", on("double x, double *f", "f[0] = (long double)x * x;"), "line 7: cast to long double"),
    ("cast to a pointer", on("double x, double *f", "f[0] = x; g((double *)f);", "static void g(double *f) { f[0] = 1.0; }"),
     "line 7: pointer argument that is neither"),
    ("cast of a comparison", on("double x, double *f", "f[0] = (double)(x > 0.0);"), "line 7: operator >"),
    ("integer that is no double", on("double x, double *f", "f[0] = x * (double)9007199254740993;"), "line 7: integer .* is above 2\\^53"),
    ("printf", on("double x, double *f", 'f[0] = x; printf("%g", x);'), "line 7: call of printf, which is not defined"),
    ("printf in an expression", on("double x, double *f", 'f[0] = x + printf("a");'), "line 7: call of printf inside"),
    ("a macro of stdio.h", on("double x, double *f", "f[0] = x * BUFSIZ;"), "line 7:"),
    ("#ifdef on a macro of stdio.h", on("double x, double *f", "\n#ifdef EOF\nf[0] = x;\n#else\nf[0] = -x;\n#endif\n"),
     "with the real headers and options the compiler sees"),
    ("#ifdef on the optimisation level", on("double x, double *f", "\n#ifdef __OPTIMIZE__\nf[0] = x;\n#else\nf[0] = -x;\n#endif\n"),
     "with the real headers and options the compiler sees"),
    ("own value for a macro of math.h", on("double x, double *f", "f[0] = x * M_PI;", "#ifndef M_PI\n#define M_PI 3.0\n#endif"),
     "with the real headers and options the compiler sees"),
]


@pytest.mark.parametrize("text, message", [r[1:] for r in REFUSED], ids=[r[0] for r in REFUSED])
def test_refused(tmp_path, text, message):
    with pytest.raises(Refused, match=message):
        CFile(source(tmp_path, text)).extract_paths("f")


@pytest.mark.parametrize("option", ["", "2X", "A B", "-I/tmp", "A(x)=x", "A=1\nB"])
def test_an_option_that_is_not_a_definition_is_refused(option):
    with pytest.raises(Refused, match="is not NAME or NAME=VALUE"):
        CFile(SOUND, defines=[option])


def test_the_audit_tool_refuses_a_mapped_function_with_an_array(tmp_path):
    with open(os.path.join(EXAMPLES, "shallow.c")) as f, open(os.path.join(EXAMPLES, "shallow.json")) as g:
        text, mapping = f.read(), json.load(g)
    old = "bool state_ok(const state *u) { double h = u->h;"
    assert text.count(old) == 1
    (tmp_path / "s.c").write_text(text.replace(old, "bool state_ok(const double *u) { double h = u[0];"))
    with pytest.raises(Refused, match="state_ok: parameter u is not a pointer to a struct"):
        audit.Model(str(tmp_path / "s.c"), mapping)
    pairs = {(x["function"], *x["apart"]) for x in audit.Model(os.path.join(EXAMPLES, "shallow.c"), mapping).assumes}
    assert pairs == {("sw_flux", "u", "out"), ("sw_flux", "p", "out")}


# planted faults in the reader --------------------------------------------------------------------------------------
def changed_reader(old, new):
    """The reader with one place of its text changed."""
    with open(creader.__file__) as f:
        text = f.read()
    assert text.count(old) == 1, (old, text.count(old))
    module = types.ModuleType("changed_reader")
    sys.modules["changed_reader"] = module  # dataclasses look their module up
    try:
        exec(compile(text.replace(old, new), "changed_reader", "exec"), module.__dict__)
    finally:
        del sys.modules["changed_reader"]
    return module


COMPOUND = "value = self._arithmetic(st.op[0], self._expr(st.lvalue, env), value)"
ELEMENT = 'self.table.var(f"{base.store.root}[{i}]", base.store.element)'
UNKNOWN_CALL = "            if fn in MATH:\n                raise Refused(f\"{_where(st)}: the value of"
FAULTS = [  # (name, text of the reader, planted text, function that shows it or C text of a function f)
    ("1 a called function changes the caller's double", "out.append([value])",
     "out.append(env[a.name] if isinstance(a, c_ast.ID) else [value])", "passed"),
    ("2 the index is off by one", ELEMENT, 'self.table.var(f"{base.store.root}[{max(i - 1, 0)}]", base.store.element)',
     "sized"),
    ("2 an element read before it is written is taken as 0", ELEMENT, "self.table.num(0)", "in_place"),
    ("2 an element read before it is written is not listed as input", "base.store.read.add(i)", "pass", "in_place"),
    ("2 an element is read as its value from before the call", "if not write and i not in base.store:", "if not write:",
     "read_after_write"),
    ("2 an unwritten element silently gets a value", 'raise Refused(f"{name} never sets {p.element(i)}{label}")',
     "s[i] = self.table.num(0)", on("double x, double *f", "f[0] = x; if (x > 0.0) f[1] = x;")),
    ("3 a *= b + c is read as a * b + c", COMPOUND,
     "v = st.rvalue; value = self._arithmetic(st.op[0], self._expr(st.lvalue, env), value) if not isinstance(v, c_ast.BinaryOp) else "
     "self._arithmetic(v.op, self._arithmetic(st.op[0], self._expr(st.lvalue, env), self._expr(v.left, env)), self._expr(v.right, env))",
     "times_sum"),
    ("3 a -= b is read as b - a", COMPOUND, "value = self._arithmetic(st.op[0], value, self._expr(st.lvalue, env))", "minus_difference"),
    ("3 a += b is read as a = b", COMPOUND, 'if st.op != "+=":\n                ' + COMPOUND, "plus_all"),
    ("4 (double)(1 / 2) is read as 1/2", 'raise Refused(f"{_where(node)}: integer arithmetic")', "pass",
     on("double x, double *f", "f[0] = x * (double)(1 / 2);")),
    ("4 a cast to float is ignored", "return kind, self._to(kind, self._expr(node.expr, env, whole))",
     "return self._expr(node.expr, env, whole)",
     "cast_float"),
    ("4 a cast to long double is ignored", "if kind not in REAL:\n                raise Refused(f\"{_where(node)}: cast to", "if False:\n                raise Refused(f\"{_where(node)}: cast to",
     on("double x, double *f", "f[0] = (long double)x * x / 3.0;")),
    ("5 the difference from the real headers and options is ignored", "if own.get(at) != theirs.get(at):", "if False:",
     on("double x, double *f", "\n#ifdef __OPTIMIZE__\nf[0] = x;\n#else\nf[0] = -x;\n#endif\n")),
    ("6 a call of an unknown function is skipped", UNKNOWN_CALL,
     "            if fn not in MATH and fn not in self.functions:\n                return False\n" + UNKNOWN_CALL,
     on("double x, double *f", 'double t = x; sscanf("7", "%lf", &t); f[0] = t;')),
    ("6 a macro of the real stdio.h is ignored", "if own.get(at) != theirs.get(at):", "if False:",
     on("double x, double *f", "\n#ifdef EOF\nf[0] = x;\n#else\nf[0] = -x;\n#endif\n")),
]


@pytest.mark.parametrize("old, new, shown_by", [r[1:] for r in FAULTS], ids=[r[0] for r in FAULTS])
def test_a_planted_fault_in_the_reader_is_caught(tmp_path, old, new, shown_by):
    """By a value that differs from the compiled code, or by an input that is not listed. Where C text is given, the
    correct reader refuses it."""
    alone = shown_by.startswith("\n")
    path, fn = source(tmp_path, shown_by if alone else BODIES), "f" if alone else shown_by
    if alone:
        with pytest.raises(Refused):
            CFile(path).extract_paths(fn)
    wrong = changed_reader(old, new).CFile(path)
    bad, _ = disagreements(tmp_path, CFile(path), {fn: (wrong.table, wrong.extract_paths(fn))}, 60)
    assert bad


def test_planted_fault_5_options_not_given_to_the_reader(tmp_path):
    wrong = changed_reader('options = [f"-D{d}" for d in self.defines]', "options = []").CFile(SOUND, defines=["CENTRAL"])
    original = CFile(SOUND, defines=["CENTRAL"])
    assert disagreements(tmp_path, original, {"sound_flux": (wrong.table, wrong.extract_paths("sound_flux"))}, 60)[0]


def test_planted_fault_2_a_written_element_is_not_noted(tmp_path):
    """The reader then refuses functions that the tests above require it to read."""
    path = source(tmp_path, BODIES)
    CFile(path).extract_paths("swapped")
    wrong = changed_reader("store.written.add(key)", "store.written.add(0)")
    with pytest.raises(wrong.Refused, match="never sets"):
        wrong.CFile(path).extract_paths("swapped")


# overlap -----------------------------------------------------------------------------------------------------------
def overlap_functions(count=160) -> list[tuple]:
    """Random functions of two pointers: (C text of the parameters, body, element names in memory order)."""
    rng, out = random.Random(11), []
    for _ in range(count):
        const, struct = rng.random() < 0.6, rng.random() < 0.4
        p, q = (["p->x", "p->y"], ["q->x", "q->y"]) if struct else (["p[0]", "p[1]"], ["q[0]", "q[1]"])
        kind, body = "given" if struct else "double", []
        for at in rng.sample(p, 2) if struct else [rng.choice(p) for _ in range(rng.randint(1, 3))]:
            if not struct and rng.random() < 0.3:
                body.append("turn(q, p);")
            body.append(f"{at} {'=' if struct else rng.choice(['=', '=', '+=', '*='])} {rng.choice(q)} + {rng.choice([*q, '3.0'])};")
        if rng.random() < 0.5:  # reads that all come before the writes
            body = [f"double s = {rng.choice(q)}; double t = {rng.choice(q)};"] + [b if "turn" in b else b.split("=")[0] + "= s * t;" for b in body]
        if not const and not struct:
            body.append(f"{rng.choice(q)} = 5.0;")
        out.append((f"{'const ' if const or struct else ''}{kind} *q, {kind} *p", " ".join(body), struct))
    return out


def overlaps(tmp_path, reader):
    """For every function: whether the reader assumes the pointers apart, and whether the formulas are right in memory
    for every way in which the two can overlap."""
    made = overlap_functions()
    text = "static void turn(const double *a, double *b) { b[0] = a[1]; b[1] = a[0] - 1.0; }\n"
    for k, (params, body, struct) in enumerate(made):
        kind = "given" if struct else "double"
        text += (f"void f{k}({params}) {{ {body} }}\n"
                 f"#ifdef CALLS\nvoid at{k}(double *m, long q, long p) {{ f{k}(({kind} *)(m + q), ({kind} *)(m + p)); }}\n#endif\n")
    path = source(tmp_path, text, "overlap.c")
    f, rows = reader(path), []
    lib = str(tmp_path / "overlap.so")
    subprocess.run(["gcc", "-DCALLS", "-O2", "-ffp-contract=off", "-fno-strict-aliasing", "-w", "-shared", "-fPIC", path, "-o", lib],
                   check=True)
    code = ctypes.CDLL(lib)
    for k, (_, _, struct) in enumerate(made):
        r, right = f.extract(f"f{k}"), []
        where = {f"{s}{a}": (s, i) for s in "pq" for i in (0, 1) for a in (f"[{i}]", f".{'xy'[i]}")}
        where |= {"x": ("p", 0), "y": ("p", 1)}  # the outputs of a struct have no prefix
        for shift in (-1, 0, 1):
            base = {"q": 2, "p": 2 + shift}
            start = [2.0, 3.0, 5.0, 7.0, 11.0, 13.0]
            memory, want = (ctypes.c_double * 6)(*start), list(start)
            env = {v: start[base[where[v][0]] + where[v][1]] for v in r["names"]}
            for v, x in zip(r["out_names"], branches.numbers(f.table, r["out"], env, {})):
                want[base[where[v][0]] + where[v][1]] = x
            getattr(code, f"at{k}")(memory, ctypes.c_long(base["q"]), ctypes.c_long(base["p"]))
            right.append(list(memory) == want)
        rows.append((bool(r["assumes"]), all(right)))
    return rows


def test_formulas_hold_under_overlap_unless_the_result_says_apart(tmp_path):
    rows = overlaps(tmp_path, CFile)
    assert (False, False) not in rows  # no silent dependence on overlap
    assert rows.count((False, True)) > 20 and rows.count((True, False)) > 20  # both kinds occur


def test_planted_fault_2_an_overlap_that_matters_is_not_recorded(tmp_path):
    wrong = changed_reader("self.written.setdefault(root, _where(node))", "pass")
    assert (False, False) in overlaps(tmp_path, wrong.CFile)


@pytest.mark.parametrize("params, body, assumes", [
    ("const given *a, given *o", "o->x = a->y; o->y = a->x;", [(["a", "o"], "line 7 reads through a after line 7 wrote through o")]),
    ("const given *a, given *o", "double x = a->x; double y = a->y; o->x = y; o->y = x;", []),
    ("const double *u, double *f", "f[0] = u[0]; f[1] = u[1];", [(["u", "f"], "line 7 reads through u after line 7 wrote through f")]),
    ("double *u, double *f", "u[0] = 1.0; f[0] = 2.0;", [(["u", "f"], "line 7 writes through f after line 7 wrote through u")]),
    ("const double *u, double *f", "f[0] = u[0]; if (f[0] > 0.0) f[0] = 2.0;", []),
])
def test_what_is_assumed_apart(tmp_path, params, body, assumes):
    r = CFile(source(tmp_path, on(params, body))).extract_paths("f")
    assert [(x["apart"], x["why"]) for x in r["assumes"]] == assumes


# closed facts with square roots ------------------------------------------------------------------------------------
SIGNS = {"h": "nonneg", "g": "pos"}  # x and y have any sign
STEP, NOISE = Decimal("1e-20"), Decimal("1e-600")


def clean(v: Decimal) -> Decimal:
    return Decimal(0) if abs(v) < NOISE else v


def run_nodes(table, roots, env) -> list | None:
    """Values with 1400 digits, or None where a divisor is 0 or a radicand negative."""
    val = {}
    for i in table.reach(roots):
        op, *a = table.nodes[i]
        x = [val[j] for j in a] if op not in ("num", "var") else []
        if (op == "/" and x[1] == 0) or (op == "sqrt" and x[0] < 0):
            return None
        val[i] = clean(Decimal(int(a[0])) if op == "num" else env[a[0]] if op == "var" else x[0] + x[1] if op == "+"
                       else x[0] - x[1] if op == "-" else x[0] * x[1] if op == "*" else x[0] / x[1] if op == "/" else x[0].sqrt())
    return [val[r] for r in roots]


def poly_value(ring, p, env) -> Decimal | None:
    """The polynomial of a fact at env. None if it is undefined there."""
    total = Decimal(0)
    for m, c in p.items():
        term = Decimal(c.numerator) / c.denominator
        for a, e in m:
            kind, *key = ring.atoms[a]
            v = env[key[0]] if kind == "var" else poly_value(ring, ring.rad[a], env)
            if v is None or (kind == "sqrt" and v < 0) or (v == 0 and e < 0):
                return None
            term *= (v.sqrt() if kind == "sqrt" else v) ** e
        total += term
    return clean(total)


def root_facts(count):
    """Random comparisons with square roots, at a random state just beside a random limit. The limit has
    the declared signs too (g > 0): the claims are about such states only, and h/g has no bound as g goes to 0. Returns the number of closed
    facts that contain a root (all, and those with a state at the limit where they are a tie) and the false ones."""
    rng, found, ties, false = random.Random(8), 0, 0, []
    relation = {">": lambda v: v > 0, ">=": lambda v: v >= 0, "=": lambda v: v == 0, "!=": lambda v: v != 0}
    with decimal.localcontext(prec=1400, Emin=-10**6, Emax=10**6):
        for _ in range(count):
            t = creader.Table()
            limit = {"x": rng.randint(-2, 2), "y": rng.randint(-2, 2), "h": rng.choice((0, 0, 1, 4)), "g": rng.choice((1, 2, 4))}
            limit = {v: Decimal(n) for v, n in limit.items()}
            beside = {v: n + STEP * (rng.randint(1, 3) if v in SIGNS and n == 0 else rng.randint(-3, 3)) for v, n in limit.items()}
            nodes = [t.var(v) for v in limit] + [t.num(1), t.num(4)]
            for _ in range(rng.randint(3, 7)):
                op, a, b = rng.choice("+-**/rrr"), rng.choice(nodes), rng.choice(nodes)
                if op == "r":
                    a = t.add("sqrt", rng.choice((a, t.add("*", a, a), t.add("+", t.add("*", a, a), rng.choice(nodes[2:6])))))
                nodes.append(a if op == "r" else t.add(op, a, b))
            left, right = nodes[-1], rng.choice(nodes)
            sides = run_nodes(t, [left, right], beside)
            if sides is None or left == right:
                continue
            c = types.SimpleNamespace(op=rng.choice(list(surfaces.NOT)), left=left, right=right)
            taken = (0 if sides[0] < sides[1] else 1 if sides[0] == sides[1] else 2) in branches.TRUE[c.op]
            ring = Ring(SIGNS)
            try:
                fact = surfaces.fact(ring, t, c, taken, closed=True)
            except Unsupported:
                continue
            if fact is None or not any(ring.atoms[a][0] == "sqrt" for m in fact[0] for a, _ in m):
                continue
            found += 1
            for state in (beside, limit):
                v = poly_value(ring, fact[0], state)
                if v is None or not relation[fact[1]](v):
                    false.append((ring.show(fact[0]), fact[1], state))
            ties += poly_value(ring, fact[0], limit) == 0
    return found, ties, false


def test_closed_facts_with_roots_hold_at_limits():
    found, ties, false = root_facts(8000)
    assert false == [] and found > 500 and ties > 50


def test_planted_fault_in_closed_facts_with_roots(monkeypatch):
    """Without the check that signs alone show both sides defined, false facts appear."""
    monkeypatch.setattr(surfaces, "defined", lambda *a: True)
    assert root_facts(3000)[2]
