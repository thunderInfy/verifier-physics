"""Tests of lists in braces and of whole structs: `T a = {x, y};`, `*out = (T){...};`, `a = b;`, `T a = *p;`, `double v[3] = {...};`.
The rules are in creader.py (`_whole`, `_listed`, `_local_array`).
uv run --with pycparser python -m pytest -q research/code-audit/test_ordinary_initialisers.py"""
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
pytest.importorskip("pycparser")

import branches  # noqa: E402
from creader import CFile, Refused  # noqa: E402
from test_constructs import changed_reader, disagreements, source  # noqa: E402
from test_ordinary_assignment import shape  # noqa: E402

HEAD = """
typedef struct { REAL r; REAL u; REAL v[2]; } gas;
typedef struct { REAL a; REAL b; REAL c; } flux;
typedef struct { gas in; REAL t; } outer;
typedef struct { double d; float s; } mixed;
typedef struct { int n; REAL x; } counted;
static REAL sum(const REAL v[2]) { return v[0] + 2 * v[1]; }
static void put(REAL x, REAL *v) { v[0] = x; v[1] = x * x; }
static REAL jump(const gas *l, const gas *r) { return r->u - l->u; }
static void set(flux *f, REAL x) { *f = (flux){ .c = x, .a = 2 * x }; }
static REAL write_out(REAL *r) { r[0] = 1; return 2; }
"""
SIGNATURE = "(const gas *p, const gas *q, REAL s, REAL *r, flux *f)"
UNSET = "f->a = f->b = f->c = s; "

FORMS = {  # name: (body, the same without lists and copies)
    "a list": ("flux w = {s, p->r, 3}; *f = w;", "f->a = s; f->b = p->r; f->c = 3;"),
    "a short list": ("flux w = {s}; f->a = w.a; f->b = w.b; f->c = w.c;", "f->a = s; f->b = 0; f->c = 0;"),
    "names": ("flux w = {.c = s, .a = p->r * p->u}; *f = w;", "f->a = p->r * p->u; f->b = 0; f->c = s;"),
    "names and the ones after them": ("flux w = {.b = s, 4, .a = p->r}; *f = w;", "f->a = p->r; f->b = s; f->c = 4;"),
    "zero": ("flux w = {0}; w.b += s; *f = w;", "f->a = 0; f->b = 0; f->b += s; f->c = 0;"),
    "zero with a point": ("flux w = {0.0}; *f = w; f->b = s;", "f->a = 0; f->b = s; f->c = 0;"),
    "zero for an inner struct": ("outer w = {0}; w.t = s; f->a = w.in.r + w.in.v[1]; f->b = w.t; f->c = w.in.u;", "f->a = 0.0f + 0.0f; f->b = s; f->c = 0;"),
    "braces in braces": ("gas w = {s, 2, {p->r, q->r}}; outer o = {{1, s, {3}}, .t = 5}; f->a = w.v[1] - w.v[0]; f->b = w.r * w.u + o.in.v[0]; f->c = o.in.v[1] + o.t * o.in.u;",
                         "f->a = q->r - p->r; f->b = s * 2 + 3; f->c = 0 + 5 * s;"),
    "an inner struct by name": ("outer o = {.in = *p, .t = s}; outer n = {*q}; f->a = o.in.v[1]; f->b = o.t; f->c = n.in.u + n.t;",
                                "f->a = p->v[1]; f->b = s; f->c = q->u + 0;"),
    "an inner list by type": ("outer o = {(gas){1, s}, 2}; f->a = o.in.r; f->b = o.in.u; f->c = o.in.v[0];", "f->a = 1; f->b = s; f->c = 0;"),
    "a conversion": ("mixed m = {s * 0.1, s * 0.1}; mixed n = {.s = 0.1, .d = 0.1}; f->a = m.d - m.s; f->b = n.s; f->c = n.d;",
                     "float a = s * 0.1; double b = s * 0.1; float c = 0.1; f->a = b - a; f->b = c; f->c = 0.1;"),
    "an int": ("int i = 3; flux w = {i, s > 0, -i}; *f = w;", "f->a = 3; if (s > 0) f->b = 1; else f->b = 0; f->c = -3;"),
    "a list into an output": ("*f = (flux){s, .c = p->r};", "f->a = s; f->b = 0; f->c = p->r;"),
    "on more lines": ("\n*f = (flux){\n .a = s,\n .b = p->r *\n p->u,\n .c = q->r\n };\n", "f->a = s; f->b = p->r * p->u; f->c = q->r;"),
    "members exchanged": ("*f = (flux){s, 2, p->u}; *f = (flux){f->c, f->a, f->b};", "f->a = p->u; f->b = s; f->c = 2;"),
    "set again": ("flux w = {s, s, s}; w = (flux){w.b * 2, .c = w.a}; *f = w;", "f->a = s * 2; f->b = 0; f->c = s;"),
    "a copy": ("gas w = *p; w.r *= 2; w.v[1] = s; gas z = w; w.r = 0; f->a = z.r; f->b = z.v[1] + w.r; f->c = p->r + z.v[0];",
               "f->a = p->r * 2; f->b = s + 0; f->c = p->r + p->v[0];"),
    "a copy assigned": ("gas w, z; w = *p; z = w; w = *q; f->a = z.u; f->b = w.u; f->c = w.v[1];", "f->a = p->u; f->b = q->u; f->c = q->v[1];"),
    "a copy of itself": ("flux w = {s, 1, 2}; w = w; *f = w; *f = *f;", "f->a = s; f->b = 1; f->c = 2;"),
    "an inner struct copied": ("outer o; o.in = *p; o.t = 1; o.in.u += s; gas w = o.in; o.in = *q; f->a = w.u; f->b = o.in.u; f->c = o.t;",
                               "f->a = p->u + s; f->b = q->u; f->c = 1;"),
    "element 0 of a pointer": ("gas w = p[0]; flux z = {w.r, w.u, s}; f[0] = z;", "f->a = p->r; f->b = p->u; f->c = s;"),
    "a choice": ("gas w = s > 0 ? *p : *q; f->a = w.r; f->b = w.u; f->c = s;", "if (s > 0) { f->a = p->r; f->b = p->u; } else { f->a = q->r; f->b = q->u; } f->c = s;"),
    "a choice in a list": ("*f = (flux){s > 0 ? p->r : q->r, .c = s < 1 && p->r > 1};",
                           "f->b = 0; if (s > 0) f->a = p->r; else f->a = q->r; if (s < 1 && p->r > 1) f->c = 1; else f->c = 0;"),
    "on a branch": ("*f = (flux){0}; if (s > 0) *f = (flux){.b = s}; else { flux w = {1}; *f = w; }",
                    "if (s > 0) { f->a = 0; f->b = s; } else { f->a = 1; f->b = 0; } f->c = 0;"),
    "through a local pointer": ("flux w = {0}; flux *k = &w; *k = (flux){s, 2}; k->b += 1; flux *m = f; *m = *k; const gas *a = p; gas z = *a; m->c = z.u;",
                                "f->a = s; f->b = 3; f->c = p->u;"),
    "a pointer to a choice, copied": ("const gas *k = s > 0 ? p : q; gas w = *k; f->a = w.r; f->b = w.v[0]; f->c = s;",
                                      "if (s > 0) { f->a = p->r; f->b = p->v[0]; } else { f->a = q->r; f->b = q->v[0]; } f->c = s;"),
    "an array": ("REAL v[3] = {s, p->r}; v[2] += v[0]; f->a = v[0]; f->b = v[1]; f->c = v[2];", "f->a = s; f->b = p->r; f->c = 0; f->c += s;"),
    "an array without a size": ("const REAL v[] = {s, 2, p->r}; f->a = v[0]; f->b = v[1]; f->c = v[2];", "f->a = s; f->b = 2; f->c = p->r;"),
    "an array with indices": ("REAL v[4] = {[2] = s, 5, [0] = 1}; f->a = v[0] + v[1]; f->b = v[2]; f->c = v[3];", "f->a = 1 + 0; f->b = s; f->c = 5;"),
    "an array without a value": ("REAL v[2]; put(s, v); v[0] *= 2; f->a = v[0]; f->b = sum(v); f->c = *v;", "f->a = s * 2; f->b = s * 2 + 2 * (s * s); f->c = s * 2;"),
    "an array and a pointer": ("REAL v[2] = {1, 2}; REAL *k = v; k[1] = s; const REAL *m = s > 0 ? k : r; f->a = v[1]; f->b = m[0]; f->c = v[0];",
                               "f->a = s; if (s > 0) f->b = 1; else f->b = 0; f->c = 1;"),
    "an array in a chain": ("REAL v[2]; f->a = v[0] = v[1] = s; f->b = v[0]; f->c = v[1];", "f->a = s; f->b = s; f->c = s;"),
    "as arguments": ("gas w = {.u = s}; gas z = *p; flux y; set(&y, jump(&w, &z)); *f = y;", "REAL x = p->u - s; f->a = 2 * x; f->b = 0; f->c = x;"),
    "all together": ("const gas *k = p->r > 1 ? p : q; flux w = {.a = k->r}; REAL t; w.b = t = k->u; w.c += t > 0; *f = w;",
                     "if (p->r > 1) { f->a = p->r; f->b = p->u; } else { f->a = q->r; f->b = q->u; } if (f->b > 0) f->c = 1; else f->c = 0;"),
}


def text(real, **functions):
    return (HEAD + "\n".join(f"void {name}{SIGNATURE} {{ r[0] = 0; r[1] = 0; {body} }}" for name, body in functions.items())).replace("REAL", real)


@pytest.mark.parametrize("real", ["double", "float"])
@pytest.mark.parametrize("form", list(FORMS))
def test_as_the_long_way_and_as_the_compiled_code(tmp_path, form, real):
    body, other = FORMS[form]
    f = CFile(source(tmp_path, text(real, one=body, two=other)))
    got = {name: f.extract_paths(name) for name in ("one", "two")}
    if form not in LONGER:
        assert shape(got["one"]) == shape(got["two"])
    wrong, tried = disagreements(tmp_path, f, {name: (f.table, r) for name, r in got.items()}, 300)
    assert wrong == [] and tried["one"] == tried["two"] > 100
    r = got["one"]
    report = branches.test_paths(f, "one", f.table, r["paths"], r["names"], {}, 60)
    assert report["bad"] == [], report["bad"]


LONGER = {"zero for an inner struct", "through a local pointer", "an array with indices", "all together"}  # 0 + s there is s in the long way


@pytest.mark.parametrize("real", ["double", "float"])
def test_the_two_ways_give_the_same_bits(tmp_path, real):
    """Both functions compiled, in one library: no reading of ours in between."""
    import ctypes
    import random
    import subprocess
    bodies = {f"{name}{k}": body for k, form in enumerate(FORMS) for name, body in zip(("one", "two"), FORMS[form])}
    path = source(tmp_path, text(real, **bodies))
    subprocess.run(["gcc", "-std=c11", "-O0", "-shared", "-fPIC", path, "-o", str(tmp_path / "x.so"), "-lm"], check=True)
    lib, number, rng = ctypes.CDLL(str(tmp_path / "x.so")), getattr(ctypes, "c_" + real), random.Random(5)
    for _ in range(50):
        p, q = ((number * 4)(*(rng.uniform(-3, 3) for _ in range(4))) for _ in range(2))
        s = number(rng.uniform(-3, 3))
        for k, form in enumerate(FORMS):
            out = []
            for name in ("one", "two"):
                r, f = (number * 2)(), (number * 3)(7, 7, 7)
                getattr(lib, f"{name}{k}")(p, q, s, r, f)
                out.append((list(r), list(f)))
            assert out[0] == out[1], form


REFUSED = {  # name: (body, message)
    "a member twice": ("flux w = {.a = s, .a = 1};", "a is set twice in one list"),
    "a member twice, once by its place": ("flux w = {s, 2, .a = 1};", "a is set twice in one list"),
    "a member twice, by the place after a name": ("flux w = {.b = s, .a = 1, 2};", "b is set twice in one list"),
    "an element twice": ("REAL v[2] = {[1] = s, [1] = 2};", "1 is set twice in one list"),
    "too many": ("flux w = {1, 2, 3, 4};", "more values in the list than members"),
    "too many after a name": ("flux w = {.c = 1, 2};", "more values in the list than members"),
    "too many in an array": ("REAL v[2] = {1, 2, 3};", "more values in the list than members"),
    "no braces of its own, array": ("gas w = {1, 2, 3, 4};", "for the member v, which is a struct or an array; its values need braces"),
    "no braces of its own, struct": ("outer o = {1, 2, {3, 4}};", "for the member in, which is a struct or an array; its values need braces"),
    "not the zero": ("outer o = {1};", "for the member in, which is a struct or an array; its values need braces"),
    "braces around a number": ("flux w = {{1}, 2};", "braces around the value of the single number a"),
    "nothing in braces": ("flux w = {}; ", "without a value is not C11"),
    "a name in a name": ("outer o = {.in.r = 1};", "only one name of a member"),
    "an element of a member": ("gas w = {.v[1] = 1};", "only one name of a member"),
    "no such element": ("REAL v[2] = {[2] = 1};", "only one name of a member, or one index"),
    "an int member": ("counted c = {1, 2};", "struct counted: member n is not"),
    "an int member, zero": ("counted c = {0};", "struct counted: member n is not"),
    "an int member, copied": ("counted c; counted d = c;", "struct counted: member n is not"),
    "a copy before it is set": ("flux w; flux z = w;", "w is copied before all of it is set"),
    "a copy that is half set": ("flux w; w.a = s; w.b = 1; *f = w;", "w is copied before all of it is set"),
    "a copy set on one path": ("flux w; if (s > 0) w = (flux){1}; *f = w;", "w is copied before all of it is set"),
    "a copy of an output before it is set": ("flux w = *f;", r"\*f is copied before all of it is set"),
    "a list of itself": ("flux w = {s, w.a};", "read before it is set"),
    "a copy of itself before it is set": ("flux w = w;", "w is copied before all of it is set"),
    "an array of itself": ("REAL v[2] = {s, v[0]};", "read before it is set"),
    "an element that is not set": ("REAL v[2]; v[0] = s; f->a = v[1];", "read before it is set"),
    "an element outside": ("REAL v[2] = {1, 2}; f->a = v[2];", "index 2 is outside v, declared with 2 elements"),
    "another type": ("flux w = *p;", "has another type than the struct flux"),
    "a list of another type": ("gas w = (flux){1};", "has another type than the struct gas"),
    "another type, assigned": ("*f = *p;", "has another type than the struct flux"),
    "write through const": ("*p = *q;", "write through"),
    "write through const, a list": ("*p = (gas){1};", "write through"),
    "write through a const local pointer": ("const flux *k = f; *k = (flux){1};", "write through a const pointer"),
    "write to a const struct": ("const flux w = {1}; w = *f;", "copied before|const"),
    "write to a const struct, a list": ("const flux w = {1}; w = (flux){2};", "write to w, which is const"),
    "write to a member of a const struct": ("const flux w = {1}; w.a = 2;", "write to w, which is const"),
    "write to an inner member of a const struct": ("const outer w = {0}; w.in.v[0] = 2;", "write to w, which is const"),
    "write to a const struct through a pointer": ("const flux w = {1}; flux *k = &w; k->a = 2;", "write through a const pointer"),
    "write to a const array": ("const REAL v[2] = {1, 2}; v[0] = 2;", "write through a const pointer"),
    "write to a const array through a pointer": ("const REAL v[2] = {1, 2}; REAL *k = v; k[0] = 2;", "write through a const pointer"),
    "a chain of structs": ("flux w, z; w = z = (flux){1};", "as the value of a struct|whole struct is assigned inside"),
    "a struct in a chain of numbers": ("flux w; REAL x; x = w = *f;", "a whole struct is assigned inside another assignment"),
    "a struct as a number": ("flux w = {1}; REAL x = w;", "a whole struct or array used as a number|not a local double|w"),
    "a member of a list": ("f->a = (flux){1, 2}.b;", "place of kind CompoundLiteral"),
    "the address of a list": ("set(&(flux){1}, s);", "neither a parameter nor &local"),
    "a pointer to a list": ("const flux *k = &(flux){1};", "only another pointer, the address"),
    "a list that is a number": ("f->a = (REAL){1};", "expression of kind CompoundLiteral"),
    "a number in braces": ("REAL x = {1};", "expression of kind InitList"),
    "a write in a list": ("flux w = {write_out(r), 1};", "write through a pointer in write_out, called inside an expression"),
    "an assignment in a list": ("REAL x; flux w = {x = 1, 2};", "an assignment is read as a statement"),
    "an array assigned": ("REAL v[2] = {1, 2}; v = r;", "only a local pointer"),
    "an array of an array": ("REAL v[2] = r;", "not a list in braces"),
    "an array of two sizes": ("REAL v[2][2];", "a local array is read if"),
    "an array of ints": ("int v[2] = {1, 2};", "a local array is read if"),
    "an array of structs": ("flux v[2];", "a local array is read if"),
    "an array of a size that is not written": ("int n = 2; REAL v[n];", "a local array is read if"),
    "an array that is static": ("static REAL v[2] = {1, 2};", "a local array is read if"),
    "an array without a size or values": ("REAL v[];", "a local array is read if"),
    "an array declared twice": ("REAL v[2]; REAL v[2];", "declared twice"),
    "an array after its block": ("const REAL *k; { REAL v[2] = {1, 2}; k = v; } f->a = k[0];", "after the end of the block"),
    "a list after its block": ("const flux *k; { flux w = {1}; k = &w; } *f = *k;", "after the end of the block"),
    "a pointer that is not set, copied": ("const flux *k; *f = *k;", "used before it is set"),
    "two structs of a pointer": ("gas w = p[1];", "as the value of a struct"),
    "a struct plus": ("flux w = {1}; w += w;", "w is not a local double"),
    "a loop": ("for (int i = 0; i < 2; i++) r[i] = s;", "statement of kind For"),
    "a while": ("while (s > 0) r[0] = s;", "statement of kind While"),
    "a do": ("do { r[0] = s; } while (s > 0);", "statement of kind DoWhile"),
    "a switch": ("switch (1) { case 1: r[0] = s; }", "statement of kind Switch"),
    "a goto": ("goto end; end: r[0] = s;", "statement of kind Goto"),
    "pointer arithmetic": ("*(r + 1) = s;", "place of kind|operator|pointer"),
}


@pytest.mark.parametrize("real", ["double", "float"])
@pytest.mark.parametrize("form", list(REFUSED))
def test_refused(tmp_path, form, real):
    body, message = REFUSED[form]
    with pytest.raises(Refused, match=message):
        CFile(source(tmp_path, text(real, one=body + UNSET))).extract_paths("one", outputs=["f", "r"])


@pytest.mark.parametrize("extra, body", [
    ("static flux make(double s) { flux w = {s}; return w; }", "*f = make(s);"),
    ("static flux make(double s) { return (flux){s}; }", "flux w = make(s); *f = w;"),
    ("static double take(flux w) { return w.a; }", "flux w = {s}; f->a = f->b = f->c = take(w);"),
], ids=["returned", "a list returned", "passed"])
def test_a_struct_by_value_is_refused(tmp_path, extra, body):
    with pytest.raises(Refused):
        CFile(source(tmp_path, text("double") + f"{extra}\nvoid one{SIGNATURE} {{ {body} }}")).extract_paths("one")


def test_the_overlap_of_two_structs_is_noted(tmp_path):
    """A copy reads in full and then writes; what is read through another parameter after that must be apart."""
    path = source(tmp_path, text("double").replace("REAL", "double") + """
void once(const flux *a, flux *b) { *b = *a; }
void twice(const flux *a, flux *b) { *b = *a; b->a = a->b; }
void lists(const flux *a, flux *b) { *b = (flux){a->b, a->a}; b->c = 1; }
void both(const flux *a, flux *b, double *c) { *b = *a; c[0] = 1; }""")
    f = CFile(path)
    pairs = {name: {frozenset(x["apart"]) for x in f.extract_paths(name, outputs=["b", "c"] if name == "both" else ["b"])["assumes"]}
             for name in ("once", "twice", "lists", "both")}
    assert not pairs["once"] and not pairs["lists"] and pairs["twice"] == {frozenset("ab")} and {frozenset("bc")} <= pairs["both"]


def test_a_copy_counts_as_a_write_for_every_parameter(tmp_path):
    path = source(tmp_path, text("double") + """
void f1(flux *a, flux *b, double s) { *a = *b; }
void f2(flux *a, flux *b, double s) { flux *k = s > 0 ? a : b; *k = (flux){s}; }
void f3(flux *a, flux *b, double s) { flux w = {.a = b->a}; *a = w; }""")
    f = CFile(path)
    assert [set(f.stores(name)[0]) for name in ("f1", "f2", "f3")] == [{"a"}, {"a", "b"}, {"a"}]


def test_a_member_with_the_name_of_a_pointer(tmp_path):
    path = source(tmp_path, "typedef struct { double p; double q; } two;\nvoid one(const double *x, const double *p, two *o) { *o = (two){.p = p[0], .q = *x}; }")
    f = CFile(path)
    assert f.extract_paths("one")["outputs"] == ["o"]


# one rule broken at a time
@pytest.mark.parametrize("now, wrong, form", [
    ("self._zero(fields[key], key, kind) for key in order}", "self.table.num(1) for key in order}", "a short list"),
    ("            return self._to(kind, self._expr(node, env))\n", "            return self._expr(node, env)[1]\n", "a conversion"),
    ("                at, item = order.index(key), item.expr\n", "                item = item.expr\n", "names"),
    ("            at += 1\n", "            at = len(out)\n", "names and the ones after them"),
], ids=["a member that is not named", "the conversion", "the names", "the place after a name"])
def test_a_broken_rule_is_seen(tmp_path, now, wrong, form):
    path = source(tmp_path, text("double", one=FORMS[form][0]))
    reader = changed_reader(now, wrong).CFile(path)
    try:
        r = reader.extract_paths("one")
    except Exception as e:  # noqa: BLE001
        assert "set twice" in str(e)
        return
    assert disagreements(tmp_path, CFile(path), {"one": (reader.table, r)}, 200)[0]


@pytest.mark.parametrize("now, wrong", [
    ("                values = self._whole(st.rvalue, kind, env)  # in full, before anything is stored\n",
     "                values = self._whole(st.rvalue, kind, env)\n"
     "                for x in getattr(getattr(st.rvalue, 'init', None), 'exprs', ()):\n"
     "                    pass\n"
     "                values = dict(reversed(values.items())) and dict(zip(values, [list(values.values())[0]] * 3))\n"),
], ids=["stored while it is read"])
def test_a_list_that_is_not_read_in_full(tmp_path, now, wrong):
    path = source(tmp_path, text("double", one=FORMS["members exchanged"][0]))
    r = (reader := changed_reader(now, wrong).CFile(path)).extract_paths("one")
    assert disagreements(tmp_path, CFile(path), {"one": (reader.table, r)}, 200)[0]


@pytest.mark.parametrize("now, wrong, forms", [
    ("            if key in out:\n", "            if False:\n", ["a member twice", "an element twice"]),
    ("            if None in part.values():\n", "            if False:\n", ["a copy that is half set"]),
    ("                x = x.store\n", "                pass\n", ["an array after its block"]),
    ("        if store.struct != struct:\n", "        if False:\n", ["another type"]),
], ids=["twice", "not set", "dead", "type"])
def test_a_reader_without_the_check_does_not_refuse_it(tmp_path, now, wrong, forms):
    reader = changed_reader(now, wrong)
    for form in forms:
        try:
            reader.CFile(source(tmp_path, text("double", one=REFUSED[form][0] + UNSET))).extract_paths("one", outputs=["f", "r"])
        except Exception as e:  # noqa: BLE001
            assert not isinstance(e, reader.Refused), e
