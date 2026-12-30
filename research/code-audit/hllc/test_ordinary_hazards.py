"""What the judge relies on beside the reading, in ordinary C: chains, comparisons as values, lists in braces, whole structs.

flags.py must see a constant that becomes 0 in float in every new form, stored.py a change of a variable in every new form, and
double.py must change `d = f = 0.1` in the C and in our reading alike.

    uv run --with pycparser --with sympy==1.13.3 python -m pytest -q research/code-audit/hllc/test_ordinary_hazards.py
"""
import os
import sys

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import double  # noqa: E402
import flags  # noqa: E402
import ieee  # noqa: E402
import stored  # noqa: E402
from creader import CFile  # noqa: E402
from cvalues import Refused  # noqa: E402
from pycparser.c_parser import CParser  # noqa: E402
import test_double  # noqa: E402
from test_double import Lab  # noqa: E402
sys.path[:] = before

TYPES = "typedef struct { float x, y; } two;\ntypedef struct { float x; double d; } mixed;\n"

# flags.py: (statements of `void entry(float x, float *out)`, the constants that are lost). 1e-60 is lost in float, not in double.
LOST = {
    "chain, float inside": ("float f; double d; d = f = 1e-60; out[0] = x + d + f;", {"1e-60"}),
    "chain, float outside": ("float f; double d; f = d = 1e-60; out[0] = x + d + f;", {"1e-60"}),     # f is 0; the text does not say that d is not
    "chain in a declaration": ("float f; double d = f = 1e-60; out[0] = x + d + f;", {"1e-60"}),
    "chain of three": ("float f, g, h; f = g = h = -1e-60; out[0] = x + f + g + h;", {"1e-60"}),
    "comparison as a value": ("int v = x > 1e-60f; out[0] = v ? x : -x;", {"1e-60f"}),
    "comparison in double": ("int v = x > 1e-60; out[0] = v ? x : -x;", set()),
    "logic as a value": ("int v = x > 1.0f && x > 1e-60f; out[0] = v ? x : -x;", {"1e-60f"}),
    "list of an array": ("float v[2] = {x, 1e-60}; out[0] = v[0] + v[1];", {"1e-60"}),
    "list of an array of double": ("double v[2] = {x, 1e-60}; out[0] = v[0] + v[1];", set()),
    "list of a struct": ("two w = {1e-60, x}; out[0] = w.x + w.y;", {"1e-60"}),
    "list with a name": ("two w = {.y = 1e-60}; out[0] = w.x + w.y + x;", {"1e-60"}),
    "compound literal": ("two w; w = (two){x, 1e-60}; out[0] = w.x + w.y;", {"1e-60"}),
    "compound literal with a name": ("two w; w = (two){.x = x > 0 ? 1e-60 : x}; out[0] = w.x + w.y;", {"1e-60"}),
    "compound literal in a choice": ("two w; w = x > 0 ? (two){1e-60, x} : (two){x, x}; out[0] = w.x + w.y;", {"1e-60"}),
    "through a local pointer": ("float f; float *p = &f; *p = 1e-60; out[0] = x + f;", {"1e-60"}),
}


def c_file(tmp, body, name="c"):
    path = tmp / f"{name}.c"
    path.write_text(f"{TYPES}void entry(float x, float *out)\n{{\n  {body}\n}}\n")
    return CFile(str(path))


@pytest.mark.parametrize("name", list(LOST))
def test_a_lost_constant_is_seen_in_every_form(tmp_path, name):
    body, lost = LOST[name]
    f = c_file(tmp_path, body)
    found = flags.lost_constants(f)
    assert {x.text.lstrip("-") for x in found} == lost
    paths = f.extract_paths("entry")["paths"]
    assert paths
    if lost:                                                     # and it is known to be on the path that runs it
        assert any(flags.on_path(f, "entry", p) for p in paths)


@pytest.mark.parametrize("first, second, lost", [("x + 1e-60f", "x", [True, True]), ("x", "x + 1e-60f", [False, True])])
def test_a_constant_lost_in_the_condition_of_an_if(tmp_path, first, second, lost):
    """`if (side(x, out)) return;`: the statements of side belong to the paths that run them."""
    path = tmp_path / "c.c"
    path.write_text(f"""static int side(float x, float *o)
{{
  *o = {first};
  if (x > 1.0f) return 1;
  *o = {second};
  return 0;
}}
void entry(float x, float *out)
{{
  if (side(x, out)) return;
  out[0] = -out[0];
}}
""")
    f = CFile(str(path))
    assert {x.text for x in flags.lost_constants(f)} == {"1e-60f"}
    paths = f.extract_paths("entry")["paths"]                                     # the first returns inside the if
    assert [p.conditions[0][1] for p in paths] == [True, False] and [bool(flags.on_path(f, "entry", p)) for p in paths] == lost


def test_a_field_of_double_is_counted_as_lost(tmp_path):
    """The list of a struct is not split by the types of its members: a constant for a double member counts too. That is an
    alarm too many, never one too few."""
    f = c_file(tmp_path, "mixed w = {x, 1e-60}; out[0] = w.x + w.d;")
    assert {x.text for x in flags.lost_constants(f)} == {"1e-60"}


def test_a_lost_constant_belongs_to_its_branch(tmp_path):
    body = "two w;\n  if (x > 0) {\n    w = (two){x, 1e-60};\n  } else {\n    w = (two){x, 1};\n  }\n  out[0] = w.x + w.y;"
    f = c_file(tmp_path, body)
    got = [bool(flags.on_path(f, "entry", p)) for p in f.extract_paths("entry")["paths"]]
    assert sorted(got) == [False, True]


# stored.py: the store comes after the last change, in each new form ---------------------------------------------------------
SEEN = "typedef struct { float x, y; } two; typedef struct { two in; float v[2]; } deep;"
PLACES = [  # (parameters, statements, variable, the statement after which it is stored)
    ("float u", "float v[2] = {u, 1}; u = 2;", "v[0]", 0),
    ("float u", "float v[2]; v[0] = v[1] = u; u = 2;", "v[1]", 1),
    ("two *s, float u", "float left; s->x = left = u; u = 2;", "left", 1),
    ("two *s, float u", "float left; s->x = left = u; u = 2;", "s->x", 1),
    ("two *s, const two *t", "s->x = 1; *s = *t; s->y = 2;", "s->x", 1),
    ("two *s, const two *t", "s->x = 1; *s = t->x > 0 ? *t : (two){0}; s->y = 2;", "s->x", 1),
    ("two *s, const two *t", "two w = *t; w.x = 1; *s = w; w.y = 3;", "w.x", 3),       # later than needed, which is safe
    ("two *s, const two *t", "two w = *t; w = *t; *s = w;", "w.x", 2),
    ("two *s, float u", "two w = {u}; two *q; q = u > 0 ? &w : s; *q = (two){.x = u}; u = 1;", "w.x", 3),
    ("two *s, float u", "two w = {u}; two *q; q = u > 0 ? &w : s; *q = (two){.x = u}; u = 1;", "s->x", 3),
    ("deep *s, const deep *t", "s->in.x = 1; s->in = t->in; s->v[0] = 1;", "s->in.x", 1),
    ("float u", "float left = u; int v = u > left; if (v && left > 0) { left += 1; } v = !v;", "left", 2),
]


@pytest.mark.parametrize("params,body,name,at", PLACES)
def test_the_store_comes_after_the_last_change(params, body, name, at):
    function = CParser().parse(f"{SEEN} void f({params}) {{ {body} }}").ext[-1]
    block, k = stored.place(function, name)
    assert block is function.body and k == at


def test_a_kept_address_of_an_element_is_refused():
    function = CParser().parse("void f(float u) { float v[2] = {u, 1}; float *p = &v[1]; *p = u; u = 2; }").ext[-1]
    with pytest.raises(Refused, match="the address of v is kept"):
        stored.place(function, "v[1]")


# Pointers that `place` does not follow. It is called without the reader, which may refuse the C before it comes to this.
MORE = ("typedef struct { float x, y; } two; typedef struct { two in; two w[2]; float v[2]; } deep; typedef struct { two *p; float *f; } holder;"
        "typedef two *ptr; two *keep; void g(float *); void aim(two **, two *); two *pick(two *);")
VALUE, VOID, TAKEN, SET = "takes a pointer that is not followed", "points to void", "the address of the pointer q is taken", "the parameter s is set"
NOT_FOLLOWED = {  # name: (statements of f(deep *s, two *t, float u), variable, message)
    "an alias's member": ("deep *r = s; two *q = &r->in; q->x = u;", "s->in.x", VALUE),
    "an array member": ("two *q = s->w; q->x = u;", "s->w[0].x", VALUE),
    "an alias's array member": ("deep *r = s; two *q = r->w; q->x = u;", "s->w[0].x", VALUE),
    "an assignment": ("two *q; q = s->w; q->x = u;", "s->w[0].x", VALUE),
    "the second arm": ("two *q = u > 0 ? t : s->w; q->x = u;", "s->w[0].x", VALUE),
    "the first arm": ("two *q = u > 0 ? s->w : t; q->x = u;", "s->w[0].x", VALUE),
    "a chain": ("two *p, *q; p = q = s->w; p->x = u;", "s->w[0].x", VALUE),
    "a comma": ("two *q = (u = 1, s->w); q->x = u;", "s->w[0].x", VALUE),
    "a cast": ("two *q = (two *)s; q->x = u;", "s->in.x", VALUE),
    "the address of an element": ("deep *r = s; float *q = &r->v[0]; *q = u;", "s->v[0]", VALUE),
    "an array of numbers": ("float *q = s->v; *q = u;", "s->v[0]", VALUE),
    "arithmetic": ("deep *r = s; float *q = r->v + 1; *q = u;", "s->v[1]", VALUE),
    "a star": ("deep *r = s; two *q = (*r).w; q->x = u;", "s->w[0].x", VALUE),
    "a function's result": ("two *q = pick(t); q->x = u;", "t->x", VALUE),
    "a list of pointers": ("two *a[2] = {t, 0}; a[0]->x = u;", "t->x", VALUE),
    "an element that is a pointer": ("two *a[2]; a[0] = t; a[0]->x = u;", "t->x", VALUE),
    "a list with a pointer": ("holder h = {t}; h.p->x = u;", "t->x", VALUE),
    "a list with a named pointer": ("holder h = {.p = s->w}; h.p->x = u;", "s->w[0].x", VALUE),
    "a member that is a pointer": ("holder h; h.p = t; h.p->x = u;", "t->x", VALUE),
    "a member, an array": ("holder h; h.p = s->w; h.p->x = u;", "s->w[0].x", VALUE),
    "a member, from an alias": ("two *q = t; holder h; h.p = q; h.p->x = u;", "t->x", VALUE),
    "a compound literal": ("holder h; h = (holder){.p = t}; h.p->x = u;", "t->x", VALUE),
    "a number, by a member": ("float left = u; float *q = &left; holder h; h.f = q; *h.f = 2;", "left", VALUE),
    "a local array, by a member": ("float v[2] = {u}; holder h; h.f = v; *h.f = 2;", "v[0]", VALUE),
    "a type that is a pointer": ("ptr q = t; q->x = u;", "t->x", VALUE),
    "a global": ("keep = t; keep->x = u;", "t->x", VALUE),
    "a pointer to const, copied": ("const two *k = t; two *q = k; q->x = u;", "t->x", VALUE),
    "a pointer to void": ("void *k = s; two *q = k; q->x = u;", "s->in.x", VOID),
    "a pointer to a pointer": ("two *q; two **m = &q; *m = t; q->x = u;", "t->x", TAKEN),
    "a pointer set by a function": ("two *q; aim(&q, t); q->x = u;", "t->x", TAKEN),
    "the parameter itself": ("s->v[0] = u; s = s + 1; s->v[0] = 2;", "s->v[0]", SET),
}


@pytest.mark.parametrize("form", list(NOT_FOLLOWED))
def test_a_pointer_that_is_not_followed_is_refused(form):
    body, name, message = NOT_FOLLOWED[form]
    function = CParser().parse(f"{MORE} void f(deep *s, two *t, float u) {{ {body} }}").ext[-1]
    with pytest.raises(Refused, match=message):
        stored.place(function, name)


@pytest.mark.parametrize("body,name,at", [
    ("two *q = t; q->x = u; u = 2;", "t->x", 1), ("deep *r = s; r->in.x = u; u = 2;", "s->in.x", 1),
    ("two w; two *q = u > 0 ? t : &w; q->x = u; u = 2;", "t->x", 2),
    ("two *r = t; r->x = 1; t->x = u; u = 2;", "r->x", 2),                             # the variable named by the local pointer
    ("s->in.x = u; two w = s->in; w = s->w[0]; float z[2] = {s->v[0], w.x}; u = 2;", "s->in.x", 1),                   # copies are
    ("s->in.x = u; deep d = *s; u = 2;", "s->in.x", 1),                                # not refused; later than needed, which is safe
], ids=["plain", "plain, a member in a member", "a choice", "the other way round", "values are copied", "the whole struct is copied"])
def test_what_is_followed_is_still_read(body, name, at):
    function = CParser().parse(f"{MORE} void f(deep *s, two *t, float u) {{ {body} }}").ext[-1]
    assert stored.place(function, name) == (function.body, at)


# double.py: the C and our reading change alike ----------------------------------------------------------------------------
IN_DOUBLE = {
    "chain": "float f; double d; d = f = 0.1; return x*d + f;",
    "chain of the argument": "float f; double d; d = f = x*0.1; return (d - x*0.1)*1e6;",
    "list": "float v[2] = {0.1, x}; double d = v[0]; return x*(d - 0.1) + v[1];",
    "struct": "two w = {.y = x*0.1}; double d = w.y; return (d - x*0.1)*1e6 + w.x;",
    "copy": "two w = {x*0.1, 1}, v; v = w; double d = v.x; return (d - x*0.1)*1e6 + v.y;",
    "comparison": "int v = x*0.1f > 0.1 && x < 1e3f; return v ? x : -x;",
    "pointer": "float f = x*0.1; const float *p = &f; double d = *p; return (d - x*0.1)*1e6;",
}


@pytest.mark.parametrize("name", list(IN_DOUBLE))
def test_our_reading_in_double_is_the_c_in_double(tmp_path, name):
    L = Lab(tmp_path, "x", IN_DOUBLE[name], before=TYPES)
    assert L.in_float(L.inputs()) == 0
    assert L.rule5().status == ieee.AGREES
    assert L.at(x=3.0)[1].status == ieee.AGREES


SIDE = """static int side(float x, float *o) {{ o[0] = x * 0.1; o[1] = 0; if (x > 1.0f) {{ o[1] = {}; return 1; }} return 0; }}
void entry(float x, float *out)
{{
  float v[2];
  out[0] = 0;
  if (side(x, v)) {{ out[0] = (v[0] - x*0.1)*1e6 + v[1]; return; }}
  out[0] = (v[0] - x*0.1)*1e6;
}}
"""


def test_what_a_condition_writes_goes_in_double(tmp_path, monkeypatch):
    """The value that side writes is the double one on both paths, and a term that only double shows is seen if we misread it."""
    def written(tmp, args, body, name="c", before=""):
        path = tmp / f"{name}.c"
        path.write_text(SIDE.format(body))
        return str(path)
    monkeypatch.setattr(test_double, "source", written)
    term = "(1.0f + 1e-12f - 1.0f)*1e12f"
    L = Lab(tmp_path, "x", term)
    assert L.in_float(L.inputs()) == 0 and L.rule5().status == ieee.AGREES
    assert L.at(x=3.0)[1].status == ieee.AGREES and L.at(x=0.5)[1].status == ieee.AGREES
    (one, ), (other, ) = L.double.call("entry", {"x": 3.0}), L.double.call("entry", {"x": 0.5})
    assert abs(one - 1) < 1e-3 and other == 0
    wrong = Lab(tmp_path, "x", term, "0.0f")
    assert wrong.in_float(wrong.inputs()) == 0 and wrong.rule5().status == ieee.BLOCKED


def test_the_float_of_a_chain_goes_in_double(tmp_path):
    """d = f = 0.1: in float d is the float 0.1, in double it is the double."""
    L = Lab(tmp_path, "x", "float f; double d; d = f = 0.1; return (float)((d - 0.1)*x*1e9);")
    in_float, = L.code["audited"].call("entry", {"x": 1.0})
    in_double, = L.double.call("entry", {"x": 1.0})
    assert abs(in_float - 1.49) < 0.01 and in_double == 0
    assert double.check_state(L.table, L.paths, L.double, "entry", {"x": 1.0}).status == ieee.AGREES


def test_a_chain_misread_is_seen_in_double(tmp_path):
    """The C loses 1e-12f through a chain; a reading without the term is not the C in double."""
    lost = "float a, b; a = b = 1.0f + 1e-12f; return x/(a - 1.0f + 1.0f) + (b - 1.0f)*1e12f;"
    L = Lab(tmp_path, "x", lost, "float a, b; a = b = 1.0f; return x/(a - 1.0f + 1.0f) + (b - 1.0f)*1e12f;")
    assert L.in_float(L.inputs()) == 0 and L.rule5().status == ieee.BLOCKED
