"""Tests of local pointers to structs and numbers: `const T *q = left;`, `q = c ? left : right;`. The rules are in creader.py
(`_aim`, `_ref`, `_Uses`).
uv run --with pycparser python -m pytest -q research/code-audit/test_ordinary_pointers.py"""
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
static REAL jump(const gas *l, const gas *r) { return r->u - l->u; }
static void add(REAL x, REAL *o) { o[0] += x; }
static void fill(const gas *l, flux *f) { const gas *k = l; flux *g = f; g->a = k->r; g->b = k->u; g->c = 0; }
"""
SIGNATURE = "(const gas *p, const gas *q, REAL s, REAL *r, flux *f)"

FORMS = {  # name: (body, the same without the local pointers)
    "a const alias": ("const gas *k = p; f->a = k->r * k->v[1]; f->b = (*k).u; f->c = s;", "f->a = p->r * p->v[1]; f->b = p->u; f->c = s;"),
    "an alias of an output": ("flux *g = f; g->a = s; f->b = g->a * 3; (*g).c = q->r; g->c *= 2; g->b += f->c;",
                              "f->a = s; f->b = f->a * 3; f->c = q->r; f->c *= 2; f->b += f->c;"),
    "a choice": ("const gas *k = s > 0 ? p : q; f->a = k->r; f->b = k->u; f->c = k->v[0];",
                 "if (s > 0) { f->a = p->r; f->b = p->u; f->c = p->v[0]; } else { f->a = q->r; f->b = q->u; f->c = q->v[0]; }"),
    "a choice of choices": ("const gas *k; k = s > 1 ? p : s < 0 ? q : p; f->a = k->r; f->b = f->c = k->u;",
                            "if (s > 1) { f->a = p->r; f->c = p->u; } else if (s < 0) { f->a = q->r; f->c = q->u; } else { f->a = p->r; f->c = p->u; } f->b = f->c;"),
    "with logic": ("const gas *k = s > 0 && p->r > q->r ? p : q; f->a = k->r; f->b = f->c = s;",
                   "if (s > 0 && p->r > q->r) f->a = p->r; else f->a = q->r; f->b = f->c = s;"),
    "set again on a branch": ("const gas *k = p; if (s > 0) k = q; f->a = k->r; f->b = k->u; f->c = p->r;",
                              "if (s > 0) { f->a = q->r; f->b = q->u; } else { f->a = p->r; f->b = p->u; } f->c = p->r;"),
    "set on both branches": ("const gas *k, *m; if (s > 0) { k = p; m = q; } else { k = q; m = p; } f->a = k->r - m->r; f->b = k->u; f->c = m->u;",
                             "if (s > 0) { f->a = p->r - q->r; f->b = p->u; f->c = q->u; } else { f->a = q->r - p->r; f->b = q->u; f->c = p->u; }"),
    "a local struct": ("gas w; gas *k = &w; k->r = s; k->v[1] = k->r * 3; w.u = k->v[1]; f->a = w.r; f->b = w.v[1]; f->c = k->u;",
                       "gas w; w.r = s; w.v[1] = w.r * 3; w.u = w.v[1]; f->a = w.r; f->b = w.v[1]; f->c = w.u;"),
    "a local number": ("REAL x = s, y = 2; REAL *k = &x; *k = *k * 3; k = &y; k[0] += x; *k -= 1; f->a = x; f->b = y; f->c = *k;",
                       "REAL x = s, y = 2; x = x * 3; y += x; y -= 1; f->a = x; f->b = y; f->c = y;"),
    "an array": ("REAL *k = r; int i = 1; k[i] = s; *k = k[1] * 2; f->a = r[0]; f->b = k[1]; f->c = s;",
                 "r[1] = s; r[0] = r[1] * 2; f->a = r[0]; f->b = r[1]; f->c = s;"),
    "an output or a local": ("REAL x = 1; REAL *k = s > 0 ? &x : r; r[0] = 2; *k = 5; f->a = x; f->b = r[0]; f->c = *k;",
                             "REAL x = 1; r[0] = 2; if (s > 0) { x = 5; f->c = x; } else { r[0] = 5; f->c = r[0]; } f->a = x; f->b = r[0];"),
    "from another local pointer": ("const gas *k = p; const gas *m = k; k = q; f->a = m->r; f->b = k->r; f->c = s;", "f->a = p->r; f->b = q->r; f->c = s;"),
    "swapped": ("const gas *k = p, *m = q, *t; if (p->r > q->r) { t = k; k = m; m = t; } f->a = k->r; f->b = m->r; f->c = s;",
                "if (p->r > q->r) { f->a = q->r; f->b = p->r; } else { f->a = p->r; f->b = q->r; } f->c = s;"),
    "as an argument": ("const gas *k = q; flux *g = f; fill(k, g); f->a = jump(p, k); add(s, &g->b);".replace("add(s, &g->b);", "g->b += s;"),
                       "fill(q, f); f->a = jump(p, q); f->b += s;"),
    "to a number, as an argument": ("REAL x = s; REAL *k = &x; add(2, k); add(s, k); f->a = x; f->b = f->c = *k;",
                                    "REAL x = s; x += 2; x += s; f->a = x; f->b = f->c = x;"),
    "in a chain": ("flux *g = f; REAL *k = r; g->a = k[0] = g->b = q->u; f->c = *k;", "f->b = q->u; r[0] = f->b; f->a = r[0]; f->c = r[0];"),
    "a value of a comparison": ("const gas *k = p; int v = k->r > q->r; k = v ? q : p; f->a = k->u; f->b = v; f->c = s;",
                                "if (p->r > q->r) { f->a = q->u; f->b = 1; } else { f->a = p->u; f->b = 0; } f->c = s;"),
    "in an inner block": ("const gas *k; { const gas *m = q; k = m; } f->a = k->r; { REAL x = s; REAL *n = &x; *n += 1; f->b = x; } f->c = s;",
                          "f->a = q->r; f->b = s + 1; f->c = s;"),
    "of the name of another": ("const gas *k = p; { const gas *k = q; f->a = k->r; } f->b = k->r; f->c = s;", "f->a = q->r; f->b = p->r; f->c = s;"),
    "const itself": ("const gas *const k = q; REAL *const n = r; n[0] = k->r; f->a = f->b = f->c = r[0];", "r[0] = q->r; f->a = f->b = f->c = r[0];"),
}


def text(real, **functions):
    return (HEAD + "\n".join(f"void {name}{SIGNATURE} {{ r[0] = 0; r[1] = 0; {body} }}" for name, body in functions.items())).replace("REAL", real)


@pytest.mark.parametrize("real", ["double", "float"])
@pytest.mark.parametrize("form", list(FORMS))
def test_as_the_long_way_and_as_the_compiled_code(tmp_path, form, real):
    body, other = FORMS[form]
    f = CFile(source(tmp_path, text(real, one=body, two=other)))
    got = {name: f.extract_paths(name) for name in ("one", "two")}
    assert [x[:3] for x in shape(got["one"])] == [x[:3] for x in shape(got["two"])]
    assert got["one"]["names"] == got["two"]["names"] and apart(got["one"]) == apart(got["two"])
    assert f.stores("one") == f.stores("two") or set(f.stores("one")[0]) == set(f.stores("two")[0]) and f.stores("one")[1] == f.stores("two")[1]
    bad, used = disagreements(tmp_path, f, {n: (f.table, r) for n, r in got.items()}, 300)
    assert bad == [] and used["one"] == used["two"] > 100
    r = got["one"]
    report = branches.test_paths(f, "one", f.table, r["paths"], r["names"], {}, 60)
    assert report["bad"] == [] and all(report["per path"])
    assert report["counts checked"] > 0 or not any(p.conditions for p in r["paths"])


def apart(r):
    return {frozenset(x["apart"]) for x in r["assumes"]}


PLACE = "only another pointer, the address of a local variable, or \\?: between these is read"
KIND = "a local pointer is read if it points to a struct, a double or a float"
UNSET, DEAD, CONST = "is used before it is set", "is used after the end of the block", "write through a const pointer"
NUMBER = "is a pointer; it is read in"
REFUSED = {  # name: (body, message)
    "not set": ("REAL *k; f->a = *k;", UNSET), "not set, a member": ("const gas *k; f->a = k->r;", UNSET),
    "not set, a write": ("flux *k; k->a = s;", UNSET), "not set, an argument": ("flux *k; fill(p, k);", UNSET),
    "not set, copied": ("const gas *k, *m; m = k; f->a = s;", UNSET), "its own initial value": ("const gas *k = k; f->a = s;", UNSET),
    "set on one path": ("const gas *k; f->b = f->c = 0; if (s > 0) k = p; f->a = k->r;", UNSET),
    "dead": ("REAL *k; { REAL x = s; k = &x; } f->a = *k;", DEAD),
    "dead on one path": ("REAL y = s; REAL *k = &y; if (s > 0) { REAL x = 1; k = &x; } f->a = *k;", DEAD),
    "dead, a write": ("gas *k; { gas x; x.r = s; k = &x; } k->r = 1; f->a = s;", DEAD),
    "dead, copied": ("REAL *k, *m; { REAL x = s; k = &x; } m = k; f->a = s;", DEAD),
    "dead, an argument": ("REAL *k; { REAL x = s; k = &x; } add(s, k); f->a = s;", DEAD),
    "write through const": ("const flux *k = f; k->a = s;", CONST),
    "write through const, from const": ("gas *k = p; k->r = s;", CONST),
    "write through const, from const twice": ("const flux *k = f; flux *m = k; m->a = s;", CONST),
    "write through const, on one path": ("const REAL x = 1; REAL y = 2; REAL *k = s > 0 ? &x : &y; *k = 3; f->a = y;", CONST),
    "const pointer set again": ("REAL *const k = r; k = r; f->a = s;", "assignment to k; only a local pointer that is not const"),
    "a parameter set again": ("p = q; f->a = p->r;", "assignment to p; only a local pointer"),
    "arithmetic in the initial value": ("REAL *k = r + 1; f->a = *k;", PLACE), "arithmetic in an assignment": ("REAL *k; k = r + 1; f->a = *k;", PLACE),
    "moved": ("REAL *k = r; k += 1; f->a = *k;", NUMBER), "increment": ("REAL *k = r; k++; f->a = *k;", "statement of kind UnaryOp"),
    "increment, a value": ("REAL *k = r; f->a = *k++;", "operator|is not|kind"), "an offset": ("REAL *k = r; f->a = *(k + 1);", "index|operator|not"),
    "pointer to a pointer": ("REAL *k = r; REAL **m = &k; f->a = **m;", KIND), "address of a pointer": ("REAL *k = r; REAL *m = &k; f->a = *m;", "pointer argument that is neither"),
    "pointer to int": ("int i = 1; int *k = &i; f->a = *k;", KIND), "address of an int": ("int i = 1; REAL *k = &i; f->a = *k;", "pointer argument that is neither"),
    "pointer to void": ("void *k = r; f->a = s;", KIND), "volatile": ("volatile REAL *k = r; f->a = *k;", KIND), "restrict": ("REAL *restrict k = r; f->a = *k;", KIND),
    "static": ("static REAL *k; k = r; f->a = *k;", KIND), "cast": ("const gas *k = (const gas *)f; f->a = k->r;", PLACE), "null": ("REAL *k = 0; f->a = s;", PLACE),
    "a member": ("REAL *k = &f->a; *k = s;", PLACE), "an array member": ("const REAL *k = p->v; f->a = k[0];", PLACE),
    "an element": ("REAL *k = &r[1]; *k = s; f->a = s;", PLACE), "another type": ("const gas *k = f; f->a = s;", "which points to another type"),
    "another number": ("double y = s; float *k = &y; double x = s; double *m = &x; m = k; f->a = s;", "which points to another type"),
    "compared": ("const gas *k = p; if (k == q) f->a = s; else f->a = 1;", NUMBER), "compared, a value": ("const gas *k = p; int v = k == q; f->a = v;", NUMBER),
    "as a condition": ("const gas *k = p; if (k) f->a = s;", "used as a condition|" + NUMBER), "as a number": ("REAL *k = r; f->a = k;", NUMBER),
    "assigned in a chain": ("const gas *k, *m; k = m = p; f->a = k->r;", PLACE), "assigned in a chain with a number": ("REAL *k = r; k[0] = k = s;", NUMBER),
    "an index outside": ("REAL x = s; REAL *k = &x; f->a = k[1];", "outside|is not in the array"), "a member of a number": ("REAL *k = r; f->a = k->x;", "field|member|has no|struct"),
    "an index into a struct": ("const gas *k = p; f->a = k[0].r;", "index on something that is not an array"),
    "a star on a struct": ("const gas *k = p; f->a = *k;", "index on something that is not an array|whole struct"),
    "a real choice": ("const gas *k = s ? p : q; f->a = k->r;", "used as a condition"), "a choice as an argument": ("fill(s > 0 ? p : q, f);", "pointer argument that is neither"),
    "declared twice": ("const gas *k = p; const gas *k = q; f->a = k->r;", "k is declared twice"), "a write in an address": ("REAL *k; f->a = *(k = r);", "operator|index|not|kind"),
    "twice in one chain": ("REAL *k = r; k[1] = r[1] = s; f->a = s;", "writes the same object twice"), "a loop": ("REAL *k = r; for (;;) *k = s;", "kind For"),
}


@pytest.mark.parametrize("real", ["double", "float"])
@pytest.mark.parametrize("form", list(REFUSED))
def test_refused(tmp_path, form, real):
    body, message = REFUSED[form]
    with pytest.raises(Refused, match=message):
        CFile(source(tmp_path, text(real, one=body))).extract_paths("one")


SMALL = "typedef struct { double x; double y; } two;\nstatic void set(double *o) { *o = 1; }\nstatic void look(const double *o);\n"
STORES = {  # name: (body of f(double *a, double *b, double s), written through, not followed)
    "read only": ("const double *k = a; b[0] = k[0];", "b", ""), "read only, no const": ("double *k = a; b[0] = k[0];", "b", ""),
    "written": ("double *k = a; k[0] = s;", "a", ""), "a choice": ("double *k = s > 0 ? a : b; *k = s;", "ab", ""),
    "a nested choice": ("double x; double *k = s > 0 ? &x : s < 0 ? a : b; *k = s;", "ab", ""), "set later": ("double *k = a; k = b; *k = s;", "ab", ""),
    "written first": ("double *k = a; *k = s; k = b; look(k);", "ab", ""), "through a second one": ("double *k = a; double *m; m = k; *m = s; k = b;", "ab", ""),
    "through a second one, in a cycle": ("double *k = a, *m = b; k = m; m = k; *m = s;", "ab", ""), "in a call": ("double *k = a; set(k);", "a", ""),
    "in a call to const": ("double *k = a; look(k); b[0] = 1;", "b", ""), "of a local": ("double x = s; double *k = &x; *k = 2; a[0] = x;", "a", ""),
    "in a condition of a choice": ("double *k = set(a) > 0 ? b : b; look(k);", "a", ""), "arithmetic": ("double *k = a + 1; *k = s;", "", "a"),
    "a cast": ("double *k = (double *)a; *k = s;", "", "a"), "an address": ("double *k = &a[1]; *k = s;", "", "a"),
    "in another block": ("double *k; if (s > 0) { k = a; } else { double *k = b; *k = s; }", "ab", ""), "increment": ("double *k = a; (*k)++; b[0] = 1;", "ab", ""),
    "a pointer moved": ("double *k = a; k += 1; *k = s;", "a", ""), "a pointer in a comparison": ("double *k = a; b[0] = k == b;", "b", "ab"),
    "the name of a parameter": ("{ double *a = b; *a = s; }", "ab", "ab"), "a pointer to a pointer": ("double *k = a; double **m = &k; **m = s;", "", "a"),
}


@pytest.mark.parametrize("form", list(STORES))
def test_a_write_counts_for_every_parameter_that_the_pointer_can_be(tmp_path, form):
    body, stored, unclear = STORES[form]
    found, unknown = CFile(source(tmp_path, f"{SMALL}void f(double *a, double *b, double s) {{ {body} }}")).stores("f")
    assert set(stored) <= set(found) and set(unclear) <= set(unknown)  # no write is missed
    assert set(found) | set(unknown) <= set(stored) | set(unclear)


def test_the_overlap_and_the_same_place_twice_are_seen_through_other_names(tmp_path):
    f = CFile(source(tmp_path, """
static void g(const double *p, double *q) { *q = *p * 2; *q += *p; }
static void put(double *p, double *q) { *q = *p * 2; *p = 1; }
void apart(const double *a, double *o) { const double *k = a; double *m = o; m[0] = k[0]; m[1] = k[1]; }
void twice(double *o) { double *k = o; o[0] = o[1]; g(k, o); }
void both(double *o) { double *k = o; o[0] = 1; put(k, o); }
void local(double x, double *o) { double t = x; const double *k = &t; g(k, &t); o[0] = t; }
void same(double x, double *o) { double t = x; double *k = &t; g(k, &t); o[0] = t; }"""))
    assert [set(x["apart"]) for x in f.extract_paths("apart")["assumes"]] == [{"a", "o"}]
    assert disagreements(tmp_path, f, {"twice": (f.table, f.extract_paths("twice"))}, 100)[0] == []  # one whole array, read in place
    for fn in ("both", "local", "same"):
        with pytest.raises(Refused, match="passed twice"):
            f.extract_paths(fn)


def test_a_write_in_a_called_function_through_its_own_pointer(tmp_path):
    f = CFile(source(tmp_path, """
static void put(double *a, const double *b) { double *k = a; k[0] = b[0]; }
static double get(double *a, double x) { double *k = a; *k = x; return x + 1; }
void one(double x, double *o) { put(o, &x); o[0] *= 3; }
void two(double x, double *o) { o[1] = get(o, x); }"""))
    r = f.extract_paths("one")
    assert disagreements(tmp_path, f, {"one": (f.table, r)}, 100)[0] == [] and r["outputs"] == ["o"]
    try:
        r = f.extract_paths("two")
    except Refused as e:
        assert "write through" in str(e)
    else:
        assert disagreements(tmp_path, f, {"two": (f.table, r)}, 100)[0] == []


# one rule broken at a time
CHOICE = "node = node.iftrue if self._condition(node.cond, env, same) else node.iffalse"
SPREAD = "                if q in self.direct:\n                    self.direct.setdefault(p, self.direct[q])\n"


@pytest.mark.parametrize("now, wrong, form", [
    (CHOICE, "node = (self._condition(node.cond, env, same), node.iftrue)[1]", "a choice"),
    (CHOICE, "node = node.iffalse if self._condition(node.cond, env, same) else node.iftrue", "a choice"),
    ("                self._aim(target, st.rvalue, env, st)\n", "                target.store or self._aim(target, st.rvalue, env, st)\n", "set again on a branch"),
], ids=["both arms the same", "the arms exchanged", "the second target forgotten"])
def test_a_broken_rule_is_seen(tmp_path, now, wrong, form):
    path = source(tmp_path, text("double", one=FORMS[form][0]))
    r = (reader := changed_reader(now, wrong).CFile(path)).extract_paths("one")
    assert disagreements(tmp_path, CFile(path), {"one": (reader.table, r)}, 200)[0]


def test_an_alias_that_is_forgotten_in_the_uses(tmp_path):
    """`stores` then misses the write; the write itself is still refused, since the parameter is taken as const."""
    path = source(tmp_path, f"{SMALL}void f(double *a, double *b, double s) {{ {STORES['a choice'][0]} }}")
    reader = changed_reader(SPREAD, "").CFile(path)
    assert reader.stores("f") == ({}, {}) or not any(reader.stores("f"))
    with pytest.raises(Exception, match="write through"):
        reader.extract_paths("f")


@pytest.mark.parametrize("now, wrong, forms", [
    ("                x.dead = True\n", "                pass\n", ["dead", "dead on one path", "dead, copied"]),
    ("q.readonly or ref.const, ref.sizes", "False, ref.sizes", ["write through const, on one path", "write through const, from const twice"]),
    ("q.readonly or ref.const, ref.sizes", "q.readonly, ref.sizes", ["write through const, from const twice", "write through const, on one path"]),
    ("        if ref.to != q.to:\n", "        if False:\n", ["another type"]),
], ids=["dead", "const", "const of the source", "type"])
def test_a_reader_without_the_check_accepts_it(tmp_path, now, wrong, forms):
    reader = changed_reader(now, wrong)
    for form in forms:
        reader.CFile(source(tmp_path, text("double", one=REFUSED[form][0] + " f->a = f->b = f->c = s;"))).extract_paths("one", outputs=["f", "r"])
