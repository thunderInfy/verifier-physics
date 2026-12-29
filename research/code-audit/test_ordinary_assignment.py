"""Tests of an assignment used as a value: a = b = c. The reasons by the C standard are in creader.py (`_assigned`).
uv run --with pycparser python -m pytest -q research/code-audit/test_ordinary_assignment.py"""
import os
import sys
from collections import Counter

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
pytest.importorskip("pycparser")

import branches  # noqa: E402
from creader import CFile, Refused  # noqa: E402
from test_constructs import changed_reader, disagreements, source  # noqa: E402

HEAD = """
typedef struct { REAL r; REAL u; REAL v[2]; } gas;
typedef struct { REAL a; REAL b; REAL c; } flux;
static REAL onto(const gas *q, REAL *o) { *o = q->r; return q->u - q->r; }
static REAL both(REAL x) { REAL a, b; return a = b = x * 3; }
static int count(const gas *q, REAL *o) { int i, k; *o = q->u; return i = k = 2; }
"""


FORMS = {  # name: (body, the same with one assignment in each statement)
    "two links": ("REAL x, y; x = y = q->r * s; f->a = x; f->b = y; f->c = x - y;", "REAL x, y; y = q->r * s; x = y; f->a = x; f->b = y; f->c = x - y;"),
    "four places": ("REAL x; f->a = x = f->b = f->c = q->r - s;", "f->c = q->r - s; f->b = f->c; f->a = f->b;"),
    "through a float": ("double d; float g; d = g = q->r / 3; f->a = d; f->b = g; f->c = d * 3;", "double d; float g; g = q->r / 3; d = g; f->a = d; f->b = g; f->c = d * 3;"),
    "a decimal through a float": ("double d; float g; d = g = 0.1; f->a = d * s; f->b = g; f->c = d;", "double d; float g; g = 0.1; d = g; f->a = d * s; f->b = g; f->c = d;"),
    "through a double": ("double d; float g; g = d = q->r / 3; f->a = d; f->b = g; f->c = d * 3;", "double d; float g; d = q->r / 3; g = d; f->a = d; f->b = g; f->c = d * 3;"),
    "an int link": ("int k; REAL x; x = k = 3; f->a = x / 2; f->b = s * k; f->c = x;", "int k; REAL x; k = 3; x = 3; f->a = x / 2; f->b = s * k; f->c = x;"),
    "an int as an index": ("int i, k; gas w; i = k = 1; w.v[i] = w.v[0] = s; f->a = w.v[k]; f->b = f->c = w.v[0];", "gas w; w.v[0] = s; w.v[1] = w.v[0]; f->a = w.v[1]; f->c = w.v[0]; f->b = f->c;"),
    "arrays and pointers": ("r[1] = *r = f->a = f->b = q->v[1]; f->c = r[0];", "f->b = q->v[1]; f->a = f->b; *r = f->a; r[1] = *r; f->c = r[0];"),
    "initial value": ("REAL y; REAL x = y = q->u; f->a = f->b = f->c = x * y;", "REAL y; y = q->u; REAL x = y; f->c = x * y; f->b = f->c; f->a = f->b;"),
    "float initial value": ("REAL y; float x = y = q->u / 3; f->a = x; f->b = y; f->c = 0;", "REAL y; y = q->u / 3; float x = y; f->a = x; f->b = y; f->c = 0;"),
    "returned": ("f->a = both(s); f->b = f->c = both(q->r);", "f->a = s * 3; f->c = q->r * 3; f->b = f->c;"),
    "the old value on the right": ("REAL x = s, y; x = y = x + 1; f->a = x; f->b = y; f->c = s;", "REAL x = s, y; y = x + 1; x = y; f->a = x; f->b = y; f->c = s;"),
    "a call that writes": ("REAL x, y, z; x = y = onto(q, &z); f->a = x; f->b = y; f->c = z;", "REAL x, y, z; z = q->r; y = q->u - q->r; x = y; f->a = x; f->b = y; f->c = z;"),
    "a call that writes to one of them": ("REAL x, y; x = y = onto(q, &y); f->a = x; f->b = y; f->c = s;", "REAL x, y; y = q->u - q->r; x = y; f->a = x; f->b = y; f->c = s;"),
    "an int of a call": ("REAL x, z; int k; x = k = count(q, &z); f->a = x * s; f->b = z; f->c = k;", "f->a = 2 * s; f->b = q->u; f->c = 2;"),
    "in the arms": ("REAL x, y; if (s > 0) x = y = q->r; else y = x = q->u; f->a = x; f->b = y; f->c = 0;",
                    "REAL x, y; if (s > 0) { y = q->r; x = y; } else { x = q->u; y = x; } f->a = x; f->b = y; f->c = 0;"),
    "with a choice": ("REAL x, y; x = y = s > 0 ? q->r : q->u; f->a = x; f->b = y; f->c = 0; f->c += x;",
                      "REAL x, y; y = s > 0 ? q->r : q->u; x = y; f->a = x; f->b = y; f->c = 0; f->c += x;"),
    "a sign of zero": ("f->a = f->b = f->c = -0.0 * s;", "f->c = -0.0 * s; f->b = f->c; f->a = f->b;"),
}


def text(real, **functions):
    made = "\n".join(f"void {name}(const gas *q, REAL s, REAL *r, flux *f) {{ {body} {'' if '*r =' in body else 'r[0] = 0; r[1] = 0;'} }}"
                     for name, body in functions.items())
    return (HEAD + made).replace("REAL", real)


def shape(r):
    return [(p.out, p.out_names, Counter(p.needs), [(c.op, c.left, c.right, t) for c, t in p.conditions]) for p in r["paths"]]


@pytest.mark.parametrize("real", ["double", "float"])
@pytest.mark.parametrize("form", list(FORMS))
def test_as_the_long_way_and_as_the_compiled_code(tmp_path, form, real):
    body, other = FORMS[form]
    f = CFile(source(tmp_path, text(real, one=body, two=other)))
    got = {name: f.extract_paths(name) for name in ("one", "two")}
    assert shape(got["one"]) == shape(got["two"])
    assert got["one"]["names"] == got["two"]["names"]
    bad, used = disagreements(tmp_path, f, {n: (f.table, r) for n, r in got.items()}, 300)
    assert bad == [] and used["one"] == used["two"] > 100
    r = got["one"]
    report = branches.test_paths(f, "one", f.table, r["paths"], r["names"], {}, 60)
    assert report["bad"] == [] and all(report["per path"])
    assert report["counts checked"] > 0 or not any(p.conditions for p in r["paths"])


TWICE, OTHER = "writes the same object twice, in no order that C defines", "which is assigned in the same expression"
INSIDE = "inside an expression; an assignment is read as a statement"
REFUSED = {  # name: (body, message)
    "the same variable": ("REAL x; x = x = s; f->a = x;", TWICE),
    "the same variable, not next to it": ("REAL x, y; x = y = x = s; f->a = x;", TWICE),
    "the same member": ("f->a = f->b = f->a = s;", TWICE),
    "the same element": ("r[0] = *r = s;", TWICE),
    "the same element by a computed index": ("int i = 1; r[i] = r[2 - 1] = s;", TWICE),
    "its own initial value": ("REAL x = x = s; f->a = x;", TWICE),
    "its own initial int": ("int k = k = 1; f->a = k;", TWICE),
    "an index that is written": ("int i = 0; r[i] = i = 1;", "r\\[i\\] depends on i, " + OTHER),
    "an index that is written before": ("int i = 0; i = r[i] = 1;", "r\\[i\\] depends on i, " + OTHER),
    "a call in an index": ("REAL x; x = r[count(q, &x)] = s;", "a call on the left side|write through a pointer in count"),
    "compound outside": ("REAL x = s; f->a = 1; f->a += x = s;", "operator = " + INSIDE),
    "compound inside": ("REAL x = s; f->a = x += s;", r"operator \+= inside another assignment"),
    "compound int": ("int k = 1, i; k += i = 2; f->a = k;", "operator = " + INSIDE),
    "an operand": ("REAL x; f->a = 1 + (x = s);", "operator = " + INSIDE),
    "an argument": ("REAL x; f->a = both(x = s);", "operator = " + INSIDE),
    "an argument of sqrt": ("REAL x; f->a = sqrt(x = s);", "operator = " + INSIDE),
    "a cast": ("REAL x; f->a = (REAL)(x = s);", "operator = " + INSIDE),
    "a condition": ("int k; if (k = 1) f->a = s;", "operator = used as a condition"),
    "a side of a comparison": ("REAL x; if ((x = s) > 0) f->a = s;", "operator = " + INSIDE),
    "an index": ("int k; f->a = q->v[k = 1];", "index|operator = " + INSIDE),
    "an arm of a choice": ("REAL x; f->a = s > 0 ? (x = s) : s;", "operator = " + INSIDE),
    "a real number for an int": ("int k; REAL x; k = x = 1; f->a = k;", "x = 1 is a (double|float) where an int is needed"),
    "a whole array": ("gas w; w.v = w.r = s;", "assignment to a whole struct or array"),
    "a const pointer": ("REAL x; x = q->r = s;", "write through a const pointer"),
    "a call that writes, for a member": ("REAL x, z; x = f->a = onto(q, &z);", "write through a pointer in onto, called inside an expression"),
}


@pytest.mark.parametrize("real", ["double", "float"])
@pytest.mark.parametrize("form", list(REFUSED))
def test_refused(tmp_path, form, real):
    body, message = REFUSED[form]
    with pytest.raises(Refused, match=message):
        CFile(source(tmp_path, text(real, one=body))).extract_paths("one")


def test_the_parameters_of_two_links_must_be_apart(tmp_path):
    f = CFile(source(tmp_path, "void f(double *p, double *q, const double *s) { *p = *q = s[0]; }\nvoid g(double *p, double *q, const double *s) { *q = s[0]; *p = *q; }"))
    assert [set(x["apart"]) for x in f.extract_paths("f")["assumes"]] == [{"p", "q"}]
    assert [set(x["apart"]) for x in f.extract_paths("g")["assumes"]] == [{"p", "q"}]


# one rule broken at a time
@pytest.mark.parametrize("now, wrong, form", [
    ("value = store.type_of(key), store[key]\n", "\n", "through a float"),
    ("value = store.type_of(key), store[key]\n", "\n", "a decimal through a float"),
    ("reversed([*zip(places, links)])", "zip(places, links)", "through a float"),
], ids=["no conversion", "no conversion of a decimal", "the stores from the left"])
def test_a_broken_rule_is_seen(tmp_path, now, wrong, form):
    path = source(tmp_path, text("double", one=FORMS[form][0]))
    r = (reader := changed_reader(now, wrong).CFile(path)).extract_paths("one")
    assert disagreements(tmp_path, CFile(path), {"one": (reader.table, r)}, 200)[0]


@pytest.mark.parametrize("now, forms", [
    ("            raise Refused(f\"{_where(links[0])}: {_text(links[0])} writes the same object twice, in no order that C defines\")",
     ["the same variable", "the same member", "the same element", "its own initial value"]),
    ("                    raise Refused(f\"{_where(x)}: {_text(x.lvalue)} depends on {part.name}, which is assigned in the same expression\")",
     ["an index that is written"]),
], ids=["same object", "index"])
def test_a_reader_without_the_check_accepts_undefined_c(tmp_path, now, forms):
    reader = changed_reader(now, now[:len(now) - len(now.lstrip())] + "pass")
    for form in forms:
        reader.CFile(source(tmp_path, text("double", one=REFUSED[form][0] + " f->a = f->b = f->c = s; r[0] = r[1] = 0;"))).extract_paths("one", outputs=["f", "r"])
