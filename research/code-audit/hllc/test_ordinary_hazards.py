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
