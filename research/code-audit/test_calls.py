"""Tests of known integers, arrays in structs, calls with a value, scalar pointers, constants, several files and named
outputs in the reader. The cut at a function is tested in test_pieces.py.
uv run --with pycparser python -m pytest -q research/code-audit/test_calls.py"""
import ctypes
import os
import random
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
pytest.importorskip("pycparser")

import branches  # noqa: E402
import pieces  # noqa: E402
from creader import CFile, Refused  # noqa: E402
from evaluate import Compiled  # noqa: E402
from test_constructs import changed_reader, disagreements, on, source  # noqa: E402

BODIES = """
typedef struct { double u[3]; double p; } state;
static const double THIRD = 1.0 / 3.0;
static const double G = 9.81, BIG = -2.0e3;
void index_from_int(const double u[3], int d, double *o) { int k = (d + 1) % 3; int m = k * 2 - d; o[0] = u[d] - u[k]; o[1] = u[m % 3 * 0 + 1]; }
void negative_remainder(double x, int d, double *o) { int k = -(d + 4) % 3; o[0] = x * k; o[1] = x + (d - 5) % -3; }
void int_to_double(double x, int d, double *o) { double y = d; o[0] = x / 3 + d * 2; o[1] = y * x - (d - 7); o[2] = (double)d / 2 * x; }
void int_per_path(double x, const double u[3], double *o) { int k = 0; if (x > 0.0) k = 2; else k = k + 1; o[0] = u[k] * k; }
void int_compound(double x, int d, double *o) { int k = d; k += 3; k *= 2; k -= 1; o[0] = x * k; }
void struct_array(const state *s, int d, double *o) { o[0] = s->u[d] / s->p; o[1] = s->u[2] - s->u[(d + 1) % 3]; }
void local_struct_array(const state *s, double *o) { state t; t.u[0] = s->u[1]; t.u[1] = s->u[2] * t.u[0]; t.p = s->p; t.u[2] = t.p; t.u[2] += t.p; o[0] = t.u[2] - t.u[0]; }
void to_struct_array(const state *s, int d, state *r) { r->p = s->p; r->u[d] = s->u[2]; r->u[(d + 1) % 3] = s->u[0]; r->u[(d + 2) % 3] = s->p * 2; }
static double larger(double a, double b) { if (a > b) return a; return b; }
static double clip(double a, double lo) { if (a < lo) { return lo; } else { return larger(a, 1.0) * 2; } }
static double speed(const state *s, int d) { double v = s->u[d]; if (v < 0) return -v; else return v; }
void in_an_expression(double x, double y, double *o) { o[0] = larger(x, y) - y * larger(x + y, 1); }
void nested(double x, double y, double *o) { o[0] = clip(larger(x, y), larger(y, 0.5)); }
void by_struct(const state *s, int d, double *o) { double w = speed(s, d) + speed(s, 1); o[0] = w / s->p; }
static int positive(const state *s) { if (s->p <= 0.0) return 0; return 1; }
static int sign(double x) { if (x > 0) return 1; if (x < 0) return -1; return 0; }
static int always(double x) { return 1; }
void call_condition(const state *s, double *o) { if (positive(s)) o[0] = s->u[0] / s->p; else o[0] = 7.0; }
void call_sign(double x, double y, double *o) { if (sign(x - y)) o[0] = x; else o[0] = y + 1.0; if (always(x)) o[1] = x; }
static void two(double x, double *a, double *b) { *a = x + 1.0; if (x > *a - 2.0) *b = *a * x; else *b = x; }
void to_scalars(double x, double *s) { double p; double q; two(x, &p, &q); *s = p - q; }
void through_two(double x, double *s) { two(x, s, &x); *s += x; }
static void both(double *a) { *a = *a * 2.0; }
void in_out(double x, double *s) { double t = x + 1; both(&t); both(&t); *s = t; }
void set_on_this_path(double x, double *s) { double t; if (x > 0.0) t = x; else t = -x; both(&t); *s = t; }
void constants(double x, double *o) { o[0] = x * THIRD + G; o[1] = x / BIG; double G = 2.0; o[2] = G * x; }
void reads_through(const double *a, double *o) { *o = *a - 1.0; o[1] = *o * a[1]; }
void unwritten(state *s, double *o) { o[0] = s->u[1] - s->p; }
void unwritten_array(double *u, double *o) { o[0] = u[1] - u[0]; }
"""
D = {"d": 1}
RUNS = {"index_from_int": D, "negative_remainder": D, "int_to_double": D, "int_per_path": {}, "int_compound": D, "struct_array": D,
        "local_struct_array": {}, "to_struct_array": D, "in_an_expression": {}, "nested": {}, "by_struct": D, "call_condition": {},
        "call_sign": {}, "to_scalars": {}, "through_two": {}, "in_out": {}, "set_on_this_path": {}, "constants": {},
        "reads_through": {}, "unwritten": {}, "unwritten_array": {}}
OUTPUTS = {"unwritten": ["o"], "unwritten_array": ["o"]}


@pytest.mark.parametrize("d", [0, 1, 2])
def test_each_construct_against_the_compiler(tmp_path, d):
    f = CFile(source(tmp_path, BODIES))
    results = {fn: (f.table, f.extract_paths(fn, {"d": d} if fixed else {}, OUTPUTS.get(fn))) for fn, fixed in RUNS.items()
               if d == 1 or fixed}
    apart = {fn: results.pop(fn) for fn in OUTPUTS if fn in results}  # their s and u are not outputs, those of others are
    bad, used = disagreements(tmp_path, f, results, 300)
    if apart:
        more, their = disagreements(tmp_path, f, apart, 300)
        bad, used, results = bad + more, used | their, results | apart
    assert bad == [] and set(used) == set(results) and min(used.values()) > 60


@pytest.mark.parametrize("name, paths", [
    ("in_an_expression", 4), ("nested", 12), ("call_condition", 2), ("call_sign", 3), ("to_scalars", 2), ("int_per_path", 2)])
def test_each_path_of_a_callee_is_a_path_of_the_caller(tmp_path, name, paths):
    f = CFile(source(tmp_path, BODIES))
    r = f.extract_paths(name, RUNS[name])
    assert len(r["paths"]) == paths
    r = branches.test_paths(f, name, f.table, r["paths"], r["names"], {}, 400, {}, r["outputs"])
    assert r["bad"] == [] and r["counts checked"] > 0


def test_the_fixed_value_is_in_the_result_and_only_that_value_is_right(tmp_path):
    f = CFile(source(tmp_path, BODIES))
    r = f.extract_paths("int_to_double", {"d": 2})
    assert r["fixed"] == {"d": 2} and "d" not in r["names"]
    assert disagreements(tmp_path, f, {"int_to_double": (f.table, r)}, 60)[0] == []
    assert disagreements(tmp_path, f, {"int_to_double": (f.table, {**r, "fixed": {"d": 1}})}, 60)[0]


STATE = "typedef struct { double u[2]; double p; } state;"
ADD = "static double w(double x, double *o) { *o = x; return x; }"
REFUSED = [
    # 1 integers
    ("int not fixed", on("double x, int d, double *f", "f[0] = x * d;"), {}, "it is an int and needs a fixed value"),
    ("fixed double", on("double x, double *f", "f[0] = x;"), {"x": 1}, "f has no int parameter x to fix"),
    ("fixed too large", on("double x, int d, double *f", "f[0] = x * d;"), {"d": 2**31}, "is not an int"),
    ("int division", on("double x, int d, double *f", "f[0] = x * (d / 2);"), {"d": 4}, "integer arithmetic"),
    ("int %=", on("double x, int d, double *f", "int k = d; k %= 2; f[0] = x * k;"), {"d": 4}, "assignment with %="),
    ("remainder by zero", on("double x, int d, double *f", "f[0] = x * (4 % d);"), {"d": 0}, "which C does not define"),
    ("int overflow", on("double x, int d, double *f", "f[0] = x * (d + 1);"), {"d": 2**31 - 1}, "integer overflow"),
    ("minus overflow", on("double x, int d, double *f", "f[0] = x * -d;"), {"d": -(2**31)}, "integer overflow"),
    ("int not set", on("double x, double *f", "int k; f[0] = x * k;"), {}, "value read before it is set"),
    ("int from a double", on("double x, double *f", "int k = x; f[0] = k;"), {}, "x is a double where an int is needed"),
    ("unsigned", on("double x, double *f", "unsigned i = 1; f[0] = x * i;"), {}, "not a plain double, int or struct"),
    ("index is a double", on("const double *u, double x, double *f", "f[0] = u[x];"), {}, "index x is not"),
    # 2 arrays in structs
    ("member index outside", on("const state *s, double *f", "f[0] = s->u[2];", STATE), {}, "index 2 is outside s->u, which has 2 elements"),
    ("member index negative", on("const state *s, int d, double *f", "f[0] = s->u[d];", STATE), {"d": -1}, "is not in the array: it is -1"),
    ("index on a double member", on("const state *s, double *f", "f[0] = s->p[0];", STATE), {}, "index on s->p, which is not an array"),
    ("array member as a pointer", on("const state *s, double *f", "g(s->u, f);", STATE + " static void g(const double *u, double *f) { f[0] = u[0]; }"),
     {}, "neither a parameter nor &local"),
    ("struct copied and never set", on("const state *s, double *f", "state t, w; t = w; f[0] = t.p + s->p;", STATE), {}, "w is copied before all of it is set"),
    # 3 and 4 calls
    ("write inside an expression", on("double x, double *f", "double t = 1.0; f[0] = t + w(x, &t);", ADD), {}, "write through a pointer in w"),
    ("deeper write inside an expression", on("double x, double *f", "f[0] = 1.0 + v(x, f);",
                                             ADD + " static double v(double x, double *o) { return w(x, o); }"), {}, "write through a pointer in v, called inside"),
    ("write inside a condition", on("double x, double *f", "if (w(x, f) + 1 && x > 0.0) f[0] = 2.0;", ADD.replace("double w", "int w").replace("return x", "return 1")),
     {}, "write through a pointer in w"),
    ("no value on one path", on("double x, double *f", "f[0] = h(x);", "static double h(double x) { if (x > 0.0) return x; }"), {}, "h returns no value here"),
    ("recursion", on("double x, double *f", "f[0] = h(x);", "static double h(double x) { return h(x); }"), {}, "nested more than 20 deep"),
    ("double as condition", on("double x, double *f", "if (h(x)) f[0] = 1.0; else f[0] = 2.0;", "static double h(double x) { return x; }"), {}, "only comparisons of doubles and own int functions"),
    ("long double result", on("double x, double *f", "f[0] = h(x);", "static long double h(double x) { return x; }"), {}, "h returns long double"),
    # 5 scalar pointers
    ("local not set by the callee", on("double x, double *f", "double t; h(x, &t); f[0] = t;",
                                       "static void h(double x, double *o) { if (x > 0.0) *o = x; }"), {}, "value read before it is set"),
    ("local read by the callee", on("double *f", "double t; h(&t); f[0] = t;", "static void h(double *o) { *o = *o + 1.0; }"), {}, "value read before it is set"),
    ("same local twice", on("double x, double *f", "double t; h(x, &t, &t); f[0] = t;",
                            "static void h(double x, double *o, double *p) { *o = x; *p = x; }"), {}, "passed twice"),
    ("element beyond a local", on("double x, double *f", "double t = x; h(&t); f[0] = t;", "static void h(double *o) { o[1] = 1.0; }"), {}, "index 1 is outside o"),
    ("write to const", on("double x, double *f", "double t = x; h(&t); f[0] = t;", "static void h(const double *o) { *o = 1.0; }"), {}, "const"),
    # 6 globals
    *((f"global {text}", on("double x, double *f", "f[0] = x * K;", text), {}, "K is a global that is not one static const double")
      for text in ("double K = 2.0;", "static double K = 2.0;", "const double K = 2.0;", "static const double K;", "extern const double K;",
                   "static const long double K = 2.0;", "static const double K = sqrt(2.0);", "static const volatile double K = 2.0;")),
    # 8 pointers that are not const
    ("array never written", on("double *u, double *f", "f[0] = u[0];"), {}, "never writes to u, which is not const; name the expected outputs"),
]


@pytest.mark.parametrize("text, fixed, message", [r[1:] for r in REFUSED], ids=[r[0] for r in REFUSED])
def test_refused(tmp_path, text, fixed, message):
    with pytest.raises(Refused, match=message):
        CFile(source(tmp_path, text)).extract_paths("f", fixed)


@pytest.mark.parametrize("body, outputs, message", [
    ("o[0] = s->p; s->p = 1.0;", ["o"], "write through s, which is not expected as output"),
    ("o[0] = s->p;", ["o", "s"], "read before it is set"), ("o[0] = s->p;", ["s"], "read before it is set"),
    ("o[0] = s->p;", ["o", "q"], "f cannot write to q, expected as output"),
    ("s->p = o[0];", ["s"], "never sets s->u.0."), ("s->p = o[0]; s->u[0] = 1.0;", ["s"], "never sets s->u.1.")],
    ids=["one more", "one forgotten", "the wrong one", "no such parameter", "a member not set", "another member not set"])
def test_outputs_other_than_the_expected_ones_are_refused(tmp_path, body, outputs, message):
    with pytest.raises(Refused, match=message):
        CFile(source(tmp_path, on("state *s, double *o", body, STATE))).extract_paths("f", {}, outputs)


# what a function writes comes from the bodies: the same with and without const

WRITES = {  # name: (parameters of f, body, other functions, written, not clear)
    "itself": ("double *p, double *q", "q[0] = p[0];", "", "q", ""),
    "a member": ("state *p, state *q", "q->u[1] = p->p;", STATE, "q", ""),
    "the whole struct": ("state *p, state *q", "*q = *p;", STATE, "q", ""),
    "brackets and a star": ("double *p, double *q", "(*q) += *p; (*q)++;", "", "q", ""),
    "on one branch only": ("double *p, double *q", "if (p[0] > 0.0) { q[0] = 1.0; } else { p[1] = 2.0; }", "", "pq", ""),
    "two calls down": ("double *p, double *q", "g(q, p);", "static void h(double *a, double *b) { a[0] = b[0]; }\nstatic void g(double *a, double *b) { h(b, a); }", "p", ""),
    "in a condition": ("double *p, double *q", "if (g(p) > 0.0) q[0] = 1.0;", "static double g(double *a) { *a = 1.0; return 2.0; }", "pq", ""),
    "a function that calls itself": ("double *p, double *q", "g(p, q);", "static void g(double *a, double *b) { b[0] = 1.0; g(b, a); }", "pq", ""),
    "values only": ("state *p, double *q", "q[0] = g(p->u[0]) + sqrt(p->p) + g(*q);", STATE + "\nstatic double g(double x) { x = x + 1.0; return x; }", "q", ""),
    "const": ("const double *p, double *q", "q[0] = p[0];", "", "q", ""),
    "const in the callee": ("double *p, double *q", "g(p); q[0] = 1.0;", "void g(const double *a);", "q", ""),
    "a callee without a body": ("double *p, double *q", "g(p, q);", "void g(double *a, const double *b);", "p", ""),
    "a callee that is not declared": ("double *p, double *q", "g(p); q[0] = 1.0;", "", "q", "p"),
    "another pointer": ("double *p, double *q", "double *r = p; r[0] = q[0];", "", "p", ""),
    "pointer arithmetic": ("double *p, double *q", "*(p + 1) = q[0];", "", "", "p"),
    "address of a member": ("state *p, double *q", "g(&p->p); q[0] = 1.0;", STATE + "\nstatic void g(double *a) { *a = 1.0; }", "q", "p"),
    "a member that is an array": ("state *p, double *q", "g(p->u); q[0] = 1.0;", STATE + "\nstatic void g(double *a) { *a = 1.0; }", "q", "p"),
    "a member that is an array, to const": ("state *p, double *q", "g(p->u); q[0] = 1.0;", STATE + "\nstatic void g(const double *a) { }", "q", ""),
    "a local of the same name": ("double *p, double *q", "{ double p[2]; p[0] = 1.0; q[0] = p[0]; }", "", "pq", "p"),
}


@pytest.mark.parametrize("params, body, others, written, unclear", WRITES.values(), ids=list(WRITES))
def test_what_a_function_writes(tmp_path, params, body, others, written, unclear):
    found, open_ = CFile(source(tmp_path, on(params, body, others))).stores("f")
    assert (set(found), open_) == (set(written), set(unclear))
    assert all("line" in where for where in found.values())


CUT = on("double *u, double *f", "double a = u[0]; double b = u[1]; g(&a, &b); f[0] = a + b;", "CALLEE")
KNOWN = "static void g(double *p, double *q) { *q = *p * 2.0; }"
CALLEES = {  # name: (g, what g writes at the cut)
    "it can be read": (KNOWN, "q"), "it has no body": ("void g(double *p, double *q);", "pq"),
    "no body, one const": ("void g(const double *p, double *q);", "q"),
    "a loop": (KNOWN.replace("{", "{ while (*p > 9.0) *q = 1.0;"), "pq"),
    "another pointer": (KNOWN.replace("{", "{ double *r = p; r[0] = 1.0;"), "pq"),
    "not on every path": (KNOWN.replace("*q =", "if (*p > 0.0) *q ="), "pq"),
}


@pytest.mark.parametrize("g, written", CALLEES.values(), ids=list(CALLEES))
def test_what_a_call_that_is_not_read_may_write(tmp_path, g, written):
    """From the body if the callee can be read alone, and else from const."""
    call, = CFile(source(tmp_path, CUT.replace("CALLEE", g))).extract_paths("f", {}, ["f"], ("g",))["paths"][0].calls
    assert "".join(a.name for a in call.arguments if a.after) == written


OUTER = on("CONST double u[2], double f[2]", "f[0] = 1.0; g(u, f); f[1] = u[0];", "static void g(CONST double p[2], double q[2]) { q[0] = p[1]; q[1] = p[0]; }")


def test_a_call_that_is_not_read_keeps_its_pairs_and_writes_without_const(tmp_path):
    got = []
    for const in ("const ", ""):
        r = CFile(source(tmp_path, OUTER.replace("CONST", const))).extract_paths("f", {}, ["f"], ("g",))
        got.append((r["assumes"], [(a.name, a.before, a.after) for a in r["paths"][0].calls[0].arguments], r["outputs"], r["names"]))
    assert got[0] == got[1] and [x["apart"] for x in got[0][0]] == [["u", "f"]]


@pytest.mark.parametrize("const", ["const ", ""])
def test_an_argument_that_is_written_is_not_passed_twice(tmp_path, const):
    text = on("double x, double *f", "double t = x; g(&t, &t); f[0] = t;", f"static void g(double {const}*p, double *q) {{ *q = *p * 2.0; }}")
    for opaque in ((), ("g",)):
        with pytest.raises(Refused, match="passed twice"):
            CFile(source(tmp_path, text)).extract_paths("f", {}, ["f"], opaque)


# the same whole array passed twice to a function that is read and writes through one of the two parameters

HALF = "static void h(const REAL *p, REAL *f) { f[0] = p[1] + p[2]; f[1] = p[0] * 2; f[2] = p[1] - p[0]; }\n"
IN_PLACE = {  # name: (other functions, body of in(w); in apart(w), the first argument NAME is a copy of w made before)
    "read after the write": ("static void g(const REAL *p, int i, REAL *f) { REAL u = p[i] / p[0]; f[0] = p[1]; f[1] = p[1] * u + p[0]; f[2] = p[2] * u - p[1]; }",
                             "g(NAME, 1, w);"),
    "read before and after": ("static void g(const REAL *p, REAL *f) { REAL a = p[1]; f[1] = a * p[0]; f[0] = p[1] - a; f[2] = p[2] + p[1] * p[0]; }", "g(NAME, w);"),
    "written in one arm": ("static void g(const REAL *p, REAL *f) { if (p[0] > 0) f[1] = p[0] * 3; f[0] = p[1] + 1; f[1] = p[1] - p[2]; f[2] = p[0]; }", "g(NAME, w);"),
    "a condition after the write": ("static void g(const REAL *p, REAL *f) { f[0] = p[1] - p[2]; if (p[0] > 0) f[1] = p[0]; else f[1] = p[2]; f[2] = p[1]; }", "g(NAME, w);"),
    "swap without a temporary": ("static void g(const REAL *p, REAL *f) { f[0] = p[1]; f[1] = p[0]; f[2] = p[2]; }", "g(NAME, w);"),
    "swap with a late temporary": ("static void g(const REAL *p, REAL *f) { f[0] = p[1]; REAL t = p[0]; f[1] = t; f[2] = p[2]; }", "g(NAME, w);"),
    "both passed on": (HALF + "static void g(const REAL *p, REAL *f) { f[1] = p[0] + p[1]; h(p, f); f[2] += p[1]; }", "g(NAME, w);"),
    "the written one passed on twice": (HALF + "static void g(const REAL *p, REAL *f) { f[0] = p[1] * 3; h(f, f); f[2] = p[1] - p[0]; }", "g(NAME, w);"),
    "the written one first": ("static void g(REAL *f, const REAL *p) { f[2] = p[0]; f[1] = p[2]; f[0] = p[1]; }", "g(w, NAME);"),
    "without const": ("static void g(REAL *p, REAL *f) { f[0] = p[1]; f[1] = p[0] * p[2]; f[2] = p[1]; }", "g(NAME, w);"),
    "compound": ("static void g(const REAL *p, REAL *f) { f[0] += p[0]; f[0] *= p[0]; f[1] -= p[0]; f[2] /= p[1]; }", "g(NAME, w);"),
    "through a local pointer": ("static void g(const REAL *p, REAL *f) { const REAL *k = p; REAL *m = f; m[0] = k[1]; m[1] = k[0]; m[2] = p[1]; }",
                                "REAL *q = w; g(NAME, q);"),
    "twice in a row": ("static void g(const REAL *p, REAL *f) { f[0] = p[1]; f[1] = p[0] + p[2]; f[2] = p[1]; }",
                       "g(NAME, w); w[0] *= 2; g(NAME, w); w[2] -= w[0];"),
    "a returned number": ("static REAL g(const REAL *p, REAL *f) { f[0] = p[1]; f[1] = p[2]; f[2] = p[0]; return p[0] + p[1]; }", "REAL x = g(NAME, w); w[2] += x;"),
    "the condition of an if": ("static int g(const REAL *p, REAL *f) { f[0] = p[1]; f[1] = p[2]; f[2] = p[1]; return p[0] > 0; }",
                               "if (g(NAME, w)) return; w[2] = w[0] * 3;"),
}
ORDER_FREE = {
    "copied to locals first": ("static void g(const REAL *p, int i, REAL *f) { REAL a = p[0], b = p[1], c = p[2], u = p[i] / p[0]; f[0] = b; f[1] = b * u + a; f[2] = c * u; }",
                               "g(NAME, 1, w);"),
    "swap with a temporary": ("static void g(const REAL *p, REAL *f) { REAL t = p[0]; f[0] = p[1]; f[1] = t; f[2] = p[2]; }", "g(NAME, w);"),
}
ALL_IN_PLACE = {**IN_PLACE, **ORDER_FREE}


def in_place(tmp_path, name, real, reader=CFile):
    """(the correct reader, the two functions in(w) and apart(w), read by `reader`). Only the arguments of the call differ."""
    others, body = ALL_IN_PLACE[name]
    text = (f"{others}\nvoid in(REAL *w) {{ {body.replace('NAME', 'w')} }}\n"
            f"void apart(REAL *w) {{ REAL c[3] = {{w[0], w[1], w[2]}}; {body.replace('NAME', 'c')} }}")
    path = source(tmp_path, text.replace("REAL", real), f"{len(list(tmp_path.iterdir()))}.c")
    f = reader(path)
    return CFile(path), {fn: (f.table, f.extract_paths(fn)) for fn in ("in", "apart")}


def formulas(r):
    return [([(c.op, c.left, c.right, taken) for c, taken in p.conditions], p.out) for p in r["paths"]]


@pytest.mark.parametrize("real", ["double", "float"])
@pytest.mark.parametrize("name", list(ALL_IN_PLACE))
def test_a_call_that_works_in_place_against_the_compiler(tmp_path, name, real):
    """Bit for bit, at -O0 and -O2. The formulas for two arrays apart, tried on the call in place, must fail if the order counts."""
    f, r = in_place(tmp_path, name, real)
    bad, used = disagreements(tmp_path, f, r)
    assert bad == [] and min(used["in"], used["apart"]) > 60 and r["in"][1]["assumes"] == []
    assert (formulas(r["in"][1]) == formulas(r["apart"][1])) == (name in ORDER_FREE)
    assert bool(disagreements(tmp_path, f, {"in": r["apart"]})[0]) == (name not in ORDER_FREE)


BEFORE = "and (why := self._in_place(fn, x.store, twice)):", 'and (why := "") == "":'
COPIED = ("return [cell(*a, p.kind) if isinstance(a, list) else a for p, a in zip(ps, out)]",
          "return [cell(*a, p.kind) if isinstance(a, list) else Ref(copy.copy(a.store), a.const, a.sizes) if not p.struct and "
          "isinstance(a, Ref) and p.name not in self._may_store(fn) and sum(y.store is a.store for y in refs) > 1 else a for p, a in zip(ps, out)]")


@pytest.mark.parametrize("name", list(ALL_IN_PLACE))
def test_the_reader_before_this_refused_a_call_in_place(tmp_path, name):
    with pytest.raises(Refused, match="is passed twice$"):
        in_place(tmp_path, name, "double", changed_reader(*BEFORE).CFile)


@pytest.mark.parametrize("name", list(ALL_IN_PLACE))
def test_planted_fault_the_array_that_is_read_is_a_copy_made_at_the_call(tmp_path, name):
    f, r = in_place(tmp_path, name, "double", changed_reader(*COPIED).CFile)
    assert bool(disagreements(tmp_path, f, {"in": r["in"]})[0]) == (name not in ORDER_FREE)


CALLED = "static void g(const double p[2], double f[2]) { f[0] = p[1]; f[1] = p[0]; }"
OPAQUE_TWICE = on("double w[2]", "g(w, w);", CALLED)


def test_planted_fault_the_call_in_place_may_be_opaque(tmp_path):
    """The formulas of g alone, p and f apart, put in at this call, are not what the C does."""
    wrong = changed_reader('if fn in self.opaque:\n            return f", and the', 'if False:\n            return f", and the').CFile(source(tmp_path, OPAQUE_TWICE))
    cut = wrong.extract_paths("f", {}, None, ("g",))
    r = pieces.compose(wrong.table, cut, pieces.read_pieces(wrong, cut, {}))
    assert disagreements(tmp_path, wrong, {"f": (wrong.table, r)})[0]


def twice(callee, body="g(w, w);", params="double *w"):
    return on(params, body, callee)


DEEP = "static void g(const double *p, double *f) { f[0] = p[1]; BODY }"
WRITTEN, READ, NAMED = "passed twice, and g may write through p and f", "the body of g is not read here", "neither a parameter nor &local"
STILL_REFUSED = {  # name: (text, opaque, message)
    "opaque": (OPAQUE_TWICE, ("g",), READ),
    "opaque without a body": (twice("void g(const double p[2], double f[2]);", params="double w[2]"), ("g",), READ),
    "opaque further down": (twice(CALLED + "\nstatic void k(const double *a, double *b) { b[0] = a[1]; g(a, b); }", "k(w, w);", "double w[2]"), ("g",), READ),
    "an offset": (twice(CALLED, "g(w + 1, w);"), (), NAMED),
    "an offset by address": (twice(CALLED, "g(&w[1], w);"), (), "index 1 on p, which points to one element of an array here"),
    "partial overlap": (twice(CALLED, "g(w, w + 1);"), (), NAMED),
    "partial overlap by a local pointer": (twice(CALLED, "double *q = w + 1; g(w, q);"), (), "line 7"),
    "both written": (twice("static void g(double *p, double *f) { f[0] = p[1]; p[1] = f[0]; }"), (), WRITTEN),
    "both written further down": (twice(CALLED.replace(" g(", " h(") + "\nstatic void g(double *p, double *f) { h(p, f); h(f, p); }"), (), WRITTEN),
    "a pointer that is one or the other": (twice("static void g(double *p, double *f) { double *q = p[0] > 0 ? p : f; q[0] = 1.0; }"), (), WRITTEN),
    "none written": (twice("static double g(const double *p, const double *q) { return p[0] * q[1]; }", "w[0] = g(w, w);"), (), "g may write through neither"),
    "three times": (twice("static void g(const double *p, const double *q, double *f) { f[0] = p[1] + q[1]; }", "g(w, w, w);"), (), "twice, to 3 parameters"),
    "three times by another name": (twice("static void g(const double *p, const double *q, double *f) { f[0] = p[1] + q[1]; }", "double *q = w; g(w, q, w);"), (),
                                    "twice, to 3 parameters"),
    "a struct": (twice(STATE + "\nstatic void g(const state *p, state *f) { f->p = p->u[0]; }", "w->u[0] = 1.0; w->u[1] = 2.0; w->p = 3.0; g(w, w);", "state *w"), (),
                 "it is not an array of numbers"),
    "a single number": (twice("static void g(const double *p, double *q) { *q = *p * 2.0; }", "double t = w[0]; g(&t, &t); w[0] = t;"), (), "it is not an array of numbers"),
    "an array of the other type": (twice("static void g(const float *p, double *f) { f[0] = p[1]; }"), (), "points to another type"),
    "a loop": (twice("static void g(const double *p, double *f) { for (int k = 0; k < 2; k++) f[k] = p[k] * 2.0; }"), (), "line 5: .*[Ff]or"),
    "restrict on the one that is read": (twice(CALLED.replace("const double p[2]", "const double *restrict p")), (), "parameter p of g is not a double"),
    "restrict on the one that is written": (twice(CALLED.replace("double f[2]", "double *restrict f")), (), "parameter f of g is not a double"),
    "restrict in brackets": (twice(CALLED.replace("double f[2]", "double f[restrict 2]")), (), "parameter f of g is not a double"),
    "__restrict": (twice(CALLED.replace("double f[2]", "double *__restrict f")), (), "the C parser failed"),
    "restrict in a typedef": (twice("typedef double *restrict alone;\n" + CALLED.replace("double f[2]", "alone f")), (), "parameter f of g is not a double"),
    "restrict only in the prototype": (twice("static void g(const double *p, double *restrict f);\n" + CALLED), (), "parameter f of g is not a double"),
    "restrict on a parameter further down": (twice("static void h(double *restrict q) { q[1] = 1.0; }\n" + DEEP.replace("BODY", "h(f);")), (), "parameter q of h is not a double"),
    "restrict on both further down": (twice("static void h(const double *restrict a, double *restrict q) { q[1] = a[1]; }\n" + DEEP.replace("BODY", "h(p, f);")), (),
                                      "parameter a of h is not a double"),
    "restrict on a local pointer further down": (twice(DEEP.replace("BODY", "double *restrict q = f; q[1] = p[0];")), (), "line 5"),
    "restrict on a local pointer of the caller": (twice(CALLED, "double *restrict q = w; g(w, q);"), (), "line 7"),
    "restrict on the caller's own parameter": (twice(CALLED, params="double *restrict w"), (), "parameter w of f is not a double"),
    "unset before it is read": (twice(CALLED, "double v[2]; g(v, v); w[0] = v[0];"), (), "value read before it is set"),
    "inside an expression": (twice("static double g(const double *p, double *f) { f[0] = p[1]; return p[0]; }", "w[1] = 1.0 + g(w, w);"), (), "write through a pointer in g"),
    "in a condition with more": (twice("static int g(const double *p, double *f) { f[0] = p[1]; f[1] = p[0]; return 1; }", "if (g(w, w) > w[0]) w[1] = 2.0;"), (),
                                 "write through a pointer in g"),
}


@pytest.mark.parametrize("text, opaque, message", STILL_REFUSED.values(), ids=list(STILL_REFUSED))
def test_a_call_in_place_that_is_still_refused(tmp_path, text, opaque, message):
    with pytest.raises(Refused, match=message):
        CFile(source(tmp_path, text)).extract_paths("f", {}, None, opaque)


def test_a_write_that_was_missed_through_the_array_that_is_read_is_refused(tmp_path, monkeypatch):
    """The two names of one array have a const of their own."""
    f = CFile(source(tmp_path, twice("static void g(double *p, double *f) { f[0] = p[1]; p[1] = f[0]; }")))
    found = CFile._may_store
    monkeypatch.setattr(CFile, "_may_store", lambda self, name: found(self, name) - ({"p"} if name == "g" else set()))
    with pytest.raises(Refused, match="line 5.*const"):
        f.extract_paths("f")


SIZES = {  # name: (parameters of g, size of w, body of g, the message or None)
    "both inside": ("const double p[2], double f[3]", 3, "f[2] = p[1]; f[1] = p[0]; f[0] = f[2];", None),
    "read past the smaller": ("const double p[2], double f[3]", 3, "f[2] = p[1]; f[1] = 1.0; f[0] = p[2];", "index 2 is outside p, declared with 2 elements"),
    "write past the smaller": ("const double p[3], double f[2]", 3, "f[0] = p[2]; f[1] = 1.0; f[2] = 1.0;", "index 2 is outside f, declared with 2 elements"),
    "past the size of the caller": ("const double p[3], double f[4]", 2, "f[0] = p[1]; f[1] = p[2];", "index 2 is outside p, declared with 2 elements"),
    "written past the size of the caller": ("const double p[3], double f[4]", 2, "f[0] = p[1]; f[2] = p[1];", "index 2 is outside f, declared with 2 elements"),
}


@pytest.mark.parametrize("params, size, body, message", SIZES.values(), ids=list(SIZES))
def test_each_name_of_an_array_keeps_its_own_size(tmp_path, params, size, body, message):
    """As for two arrays apart. The size of one name is not that of the other, nor that of the caller afterwards."""
    after = f"w[{size - 1}] += w[0];"
    apart = f"double c[{size}] = {{{', '.join(f'w[{k}]' for k in range(size))}}}; g(c, w);"
    for call in ("g(w, w);", apart):
        f = CFile(source(tmp_path, twice(f"static void g({params}) {{ {body} }}", f"{call} {after}", f"double w[{size}]")))
        if message:
            with pytest.raises(Refused, match=message):
                f.extract_paths("f")
        else:
            assert disagreements(tmp_path, f, {"f": (f.table, f.extract_paths("f"))})[0] == []


def test_a_call_in_place_keeps_the_pairs_with_other_parameters(tmp_path):
    f = CFile(source(tmp_path, """
static void g(const double *p, const double *q, double *f) { f[0] = p[1]; f[1] = p[0] * q[0]; }
void one(double *w, const double *z) { g(w, z, w); }
void two(double *w, const double *z) { double c[2] = {w[0], w[1]}; g(c, z, w); }"""))
    assert [[set(x["apart"]) for x in f.extract_paths(fn)["assumes"]] for fn in ("one", "two")] == [[{"w", "z"}]] * 2


def test_the_same_function_in_place_and_with_two_arrays(tmp_path):
    text = twice(CALLED, "g(a, o); g(w, w); o[0] += w[1]; g(o, w);", "const double a[2], double w[2], double o[2]")
    f = CFile(source(tmp_path, text))
    bad, used = disagreements(tmp_path, f, {"f": (f.table, f.extract_paths("f"))})
    assert bad == [] and used["f"] > 60
    with pytest.raises(Refused, match=READ):
        f.extract_paths("f", {}, None, ("g",))


# 7: several files

HEADER = "typedef struct { double u[2]; } pair;\ndouble mean(const pair *a);\nvoid f(const pair *a, double *o);\n"
MAIN = ('#include <stddef.h>\n#include "pair.h"\nstatic const double K = 2.0;\nstatic double g(double x) { return x * K; }\n'
        "void f(const pair *a, double *o) { o[0] = g(mean(a)); }\n")
OTHER = '#include "pair.h"\nstatic const double L = 0.5;\ndouble mean(const pair *a) { return (a->u[0] + a->u[1]) * L; }\n'


def files(tmp_path, main=MAIN, other=OTHER, header=HEADER, defines=(), reader=CFile):
    for folder in ("inc", "src"):
        (tmp_path / folder).mkdir(exist_ok=True)
    (tmp_path / "inc" / "pair.h").write_text(header)
    (tmp_path / "src" / "main.c").write_text(main)
    (tmp_path / "src" / "other.c").write_text(other)
    return reader(str(tmp_path / "src" / "main.c"), None, defines, [str(tmp_path / "src" / "other.c")], [str(tmp_path / "inc")])


def test_two_files_and_an_include_folder(tmp_path):
    f = files(tmp_path)
    bad, used = disagreements(tmp_path, f, {"f": (f.table, f.extract_paths("f"))})
    assert bad == [] and used["f"] > 100


@pytest.mark.parametrize("change, message", [
    ({"other": OTHER + "void f(const pair *a, double *o) { o[0] = a->u[1]; }\n"}, "f is also defined at"),
    ({"other": OTHER + "static double g(double x) { return x + 1.0; }\n"}, "g is also defined at"),
    ({"other": OTHER.replace("L", "K")}, "K is a global that is not one static const double"),
    ({"other": "#define EXTRA\n" + OTHER, "header": HEADER.replace("double u[2];", "\n#ifdef EXTRA\ndouble e;\n#endif\ndouble u[2];\n")}, "type pair is not the same"),
    ({"other": "typedef struct { double v; double u[2]; } pair;\n" + OTHER.split("\n", 1)[1]}, "type pair is not the same"),
    ({"header": HEADER.replace("double mean", "float mean")}, "does not fit its definition"),
], ids=["same function", "same static function", "same static constant", "layout depends on a macro", "another layout", "wrong prototype"])
def test_files_that_do_not_fit_are_refused(tmp_path, change, message):
    with pytest.raises(Refused, match=message):
        files(tmp_path, **change).extract_paths("f")


def test_a_file_that_is_not_given_is_named(tmp_path):
    files(tmp_path)
    with pytest.raises(Refused, match="mean"):
        CFile(str(tmp_path / "src" / "main.c"), None, (), [], [str(tmp_path / "inc")]).extract_paths("f")


# planted faults in the reader: (name, text, planted text, C text or None for BODIES, function, fixed, outputs)

FAULTS = [
    ("1 % has the sign of Python", "value = abs(a) % abs(b) * (-1 if a < 0 else 1)", "value = a % b", None, "negative_remainder", D, None),
    ("1 an overflow is not seen", "if not INT[0] <= value <= INT[1]:", "if False:",
     on("double x, int d, double *f", "f[0] = x * (d + 1);"), "f", {"d": 2**31 - 1}, None),
    ("2 the index into a struct is off by one", "i = self._number(self._known(sub, env), sub)",
     "i = max(self._number(self._known(sub, env), sub) - 1, 0)", None, "struct_array", D, None),
    ("3 a write inside an expression is read", "before, self.inside = self.inside, self.inside or f\"", "before, self.inside = self.inside, None and f\"",
     on("double x, double *f", "double t = 1.0; f[0] = t + w(x, &t);", ADD) + on("double x, double *f", "double t = 1.0; f[0] = w(x, &t) + t;").replace(" f(", " g("),
     "f g", {}, None),
    ("4 the known outcome is turned round", "self._number(self._known(node, env, whole), node) != 0)",
     "self._number(self._known(node, env, whole), node) == 0)", None, "call_condition", {}, None),
    ("5 &x passes a copy", "return Ref(store, store.const, (1,) if store.kind else ())",
     "import copy; return Ref(copy.copy(store), store.const, (1,) if store.kind else ())", None, "in_out", {}, None),
    ("6 a local is read as the global of that name", "if isinstance(node, c_ast.ID) and node.name not in env and node.name in self.globals",
     "if isinstance(node, c_ast.ID) and node.name in self.globals", None, "constants", {}, None),
    ("8 an output that was not expected", """        if ref.store.root in self.unexpected:
            raise Refused(f"{_where(node)}: write through {ref.store.root}, which is not expected as output")
        if ref.const:""", "        if ref.const and ref.store.root not in self.unexpected:",
     on("state *s, double *o", "o[0] = s->p; s->p = 1.0;", STATE), "f", {}, ["o"]),
]


@pytest.mark.parametrize("old, new, text, name, fixed, outputs", [r[1:] for r in FAULTS], ids=[r[0] for r in FAULTS])
def test_a_planted_fault_in_the_reader_is_caught(tmp_path, old, new, text, name, fixed, outputs):
    """By values that differ from the compiled code. Where C text is given, the correct reader refuses it."""
    path = source(tmp_path, text or BODIES)
    if text:
        for fn in name.split():
            with pytest.raises(Refused):
                CFile(path).extract_paths(fn, fixed, outputs)
    wrong = changed_reader(old, new).CFile(path)
    results = {fn: (wrong.table, wrong.extract_paths(fn, fixed, outputs)) for fn in name.split()}
    if name == "f" and outputs:  # the write shows as a value changed beyond the outputs that were read
        code = Compiled(CFile(path), ["f"], [], str(tmp_path / "b"), ("-O0",), ["o[0]"], {}, ["o", "s"])
        env = {"s.u[0]": 3.0, "s.u[1]": 4.0, "s.p": 5.0}
        assert len(code.call("f", env)) > 1
        return
    assert disagreements(tmp_path, CFile(path), results, 60)[0]


def test_planted_fault_7_the_other_static_function_is_taken(tmp_path):
    wrong = changed_reader('raise Refused(f"{_where(ext)}: {name} is also defined at {_where(self.functions[name])}")', "pass")
    change = {"other": OTHER + "static double g(double x) { return x + 1.0; }\n"}
    f = files(tmp_path, reader=wrong.CFile, **change)
    r = f.extract_paths("f")
    code = Compiled(f, ["f"], [], str(tmp_path / "b"), ("-O0",), r["out_names"], {}, r["outputs"])
    env = {"a.u[0]": 3.0, "a.u[1]": 5.0}
    assert code.call("f", env) == [8.0] != branches.numbers(f.table, r["paths"][0].out, env, {})


# overlap: like the random test in test_constructs.py, for scalar pointers, arrays in structs and opaque calls

SHAPES = {"scalar": ("double *", ["*{0}"]), "member": ("pair *", ["{0}->u[0]", "{0}->u[1]"]), "opaque": ("double *", ["{0}[0]", "{0}[1]"])}


def overlap_functions(count=180) -> list[tuple]:
    rng, out = random.Random(5), []
    for k in range(count):
        shape = list(SHAPES)[k % 3]
        kind, cells = SHAPES[shape]
        p, q = ([c.format(x) for c in cells] for x in "pq")
        body = [f"{at} = {rng.choice(q)} {rng.choice('+-*')} {rng.choice([*q, '3.0'])};" for at in rng.sample(p, len(p))]
        if rng.random() < 0.5:  # reads that all come before the writes
            body = [f"double s = {rng.choice(q)};"] + [f"{at} = s * {k}.0;" for k, at in enumerate(rng.sample(p, len(p)), 2)]
        if shape == "opaque":
            body.insert(rng.randint(0, len(body)), rng.choice(["turn(q, p);", "turn(q, p);", "one(p, 2.0);"]))
        out.append((shape, "const double q[2], double p[2]" if shape == "opaque" else f"const {kind}q, {kind}p", " ".join(body)))
    return out


def overlaps(tmp_path, reader):
    """For every function: its shape, whether pointers are assumed apart, and whether the formulas hold in memory however
    the two overlap."""
    made = overlap_functions()
    text = ("typedef struct { double u[2]; } pair;\nstatic void turn(const double a[2], double b[2]) { b[0] = a[1]; b[1] = a[0] - 1.0; }\n"
            "static void one(double b[2], double x) { b[0] = x; b[1] = b[1] * x; }\n")
    for k, (shape, params, body) in enumerate(made):
        kind = SHAPES[shape][0]
        text += (f"void f{k}({params}) {{ {body} }}\n"
                 f"#ifdef CALLS\nvoid at{k}(double *m, long q, long p) {{ f{k}(({kind})(m + q), ({kind})(m + p)); }}\n#endif\n")
    path, lib = source(tmp_path, text, "overlap.c"), str(tmp_path / "overlap.so")
    subprocess.run(["gcc", "-DCALLS", "-O2", "-ffp-contract=off", "-fno-strict-aliasing", "-w", "-shared", "-fPIC", path, "-o", lib],
                   check=True)
    f, code, rows = reader(path), ctypes.CDLL(lib), []
    where = {f"{s}{a}": (s, i) for s in "pq" for i in (0, 1) for a in (f"[{i}]", f".u[{i}]")} | {"u[0]": ("p", 0), "u[1]": ("p", 1)}
    for k, (shape, _, body) in enumerate(made):
        if "turn" in body or "one" in body:
            r = f.extract_paths(f"f{k}", opaque=("turn", "one"))
            r = pieces.compose(f.table, r, pieces.read_pieces(f, r, {}))
        else:
            r = f.extract_paths(f"f{k}")
        (path_,), right = r["paths"], []
        for shift in (-1, 0, 1):
            base, start = {"q": 2, "p": 2 + shift}, [2.0, 3.0, 5.0, 7.0, 11.0, 13.0]
            memory, want = (ctypes.c_double * 6)(*start), list(start)
            env = {v: start[base[where[v][0]] + where[v][1]] for v in r["names"]}
            for v, x in zip(r["out_names"], branches.numbers(f.table, path_.out, env, {})):
                want[base[where[v][0]] + where[v][1]] = x
            getattr(code, f"at{k}")(memory, ctypes.c_long(base["q"]), ctypes.c_long(base["p"]))
            right.append(list(memory) == want)
        rows.append((shape, bool(r["assumes"]), all(right)))
    return rows


def test_formulas_hold_under_overlap_unless_the_result_says_apart(tmp_path):
    rows = overlaps(tmp_path, CFile)
    assert not [r for r in rows if r[1:] == (False, False)]  # no silent dependence on overlap
    assert all((shape, True, False) in rows for shape in ("member", "opaque")) and ("scalar", False, True) in rows


def test_planted_fault_an_overlap_with_an_opaque_call_is_not_recorded(tmp_path):
    wrong = changed_reader("for p, a in [*zip(ps, given)] * 2:", "for p, a in []:")
    assert ("opaque", False, False) in overlaps(tmp_path, wrong.CFile)
