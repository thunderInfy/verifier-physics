"""Tests of a function that writes through a pointer and also returns a number that is used. The reasons by the C standard are
in the docstring of creader.py ("Order").
uv run --with pycparser python -m pytest -q research/code-audit/test_returned_number.py"""
import os
import sys
from collections import Counter

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
pytest.importorskip("pycparser")

import pieces  # noqa: E402
from creader import CFile, Refused  # noqa: E402
from test_constructs import changed_reader, disagreements, source  # noqa: E402

# `both` returns the energy and writes the flux. `apart` does the same without a returned number.
HEAD = """
typedef struct { REAL r; REAL u; REAL p; } gas;
typedef struct { REAL r; REAL E; } flux;
typedef struct { REAL v[2]; } pair;
static REAL both(const gas *q, flux *f) { REAL e = q->p / 2 + q->r * q->u * q->u; f->r = q->r * q->u; if (q->u > 1) f->E = q->u * e; else f->E = q->u * (e + q->p); return e; }
static void apart(const gas *q, flux *f, REAL *o) { REAL e = q->p / 2 + q->r * q->u * q->u; f->r = q->r * q->u; if (q->u > 1) f->E = q->u * e; else f->E = q->u * (e + q->p); *o = e; }
static REAL onto(const gas *q, flux *f, REAL *o) { *o = q->r; f->r = *o * q->u; f->E = q->p; *o = q->u; return q->p - q->r; }
static int side(const gas *q, flux *f) { f->r = q->r; f->E = q->p; if (q->u > 0) { f->r = q->p; return 1; } return 0; }
static void side_apart(const gas *q, flux *f, int *k) { f->r = q->r; f->E = q->p; if (q->u > 0) { f->r = q->p; *k = 1; return; } *k = 0; }
static REAL chain(const gas *q, flux *f) { return both(q, f); }
static REAL chain2(const gas *q, flux *f) { REAL e = (chain(q, f)); f->r = f->r + e; return (REAL)(e); }
static double wide(const gas *q, flux *f) { f->r = q->r; f->E = q->p; return (double)q->p / 3; }
static REAL twice(REAL x) { return x * 2; }
static REAL scaled(REAL x, flux *f) { f->r = x; f->E = x; return x * 2; }
"""
END = " f->E = f->E + s * e; f->r = f->r - e;"
BY_POINTER = "REAL e; apart(q, f, &e);" + END
FORMS = {  # name: (body, the same with no returned number)
    "initial value": ("REAL e = both(q, f);" + END, BY_POINTER),
    "const initial value": ("const REAL e = both(q, f);" + END, BY_POINTER),
    "assignment": ("REAL e; e = both(q, f);" + END, BY_POINTER),
    "assignment over an older value": ("REAL e = s; f->r = e; e = both(q, f);" + END, BY_POINTER),
    "parentheses": ("REAL e = ((both(q, f)));" + END, BY_POINTER),
    "cast": ("REAL e; e = (REAL)(both(q, f));" + END, BY_POINTER),
    "narrowing cast": ("REAL e = (float)both(q, f);" + END, "REAL a; apart(q, f, &a); REAL e = (float)a;" + END),
    "a parameter": ("REAL e = s; s = both(q, f); f->E = f->E + e * s; f->r = f->r - s;", BY_POINTER),
    "return": ("REAL e = chain(q, f);" + END, BY_POINTER),
    "return of a chain": ("REAL e = chain2(q, f);" + END, "REAL e; apart(q, f, &e); f->r = f->r + e;" + END),
    "on one path": ("REAL e; if (s > 0) { both(q, f); return; } e = both(q, f);" + END,
                    "REAL e; if (s > 0) { apart(q, f, &e); return; } apart(q, f, &e);" + END),
    "a double into the type": ("REAL e = wide(q, f);" + END, "f->r = q->r; f->E = q->p; REAL e = (double)q->p / 3;" + END),
    # the callee also writes to the variable that is assigned: its writes come first, the returned number stays
    "assigned and written": ("REAL e; e = onto(q, f, &e);" + END, "REAL a; REAL e; f->r = q->r * q->u; f->E = q->p; a = q->u; e = q->p - q->r;" + END),
    "initialised and written": ("REAL e = onto(q, f, &e);" + END, "REAL e; f->r = q->r * q->u; f->E = q->p; e = q->p - q->r;" + END),
    "an int": ("int k = side(q, f); f->E = f->E + s * k;", "if (q->u > 0) { f->r = q->p; f->E = q->p + s * 1; } else { f->r = q->r; f->E = q->p + s * 0; }"),
    "an int assigned": ("int k = 5; k = (side(q, f)); f->E = f->E + s * k;",
                        "if (q->u > 0) { f->r = q->p; f->E = q->p + s * 1; } else { f->r = q->r; f->E = q->p + s * 0; }"),
}


def text(real, **functions):
    made = "\n".join(f"void {name}(const gas *q, REAL s, flux *f) {{ {body} }}" for name, body in functions.items())
    return (HEAD + made).replace("REAL", real)


@pytest.mark.parametrize("real", ["double", "float"])
@pytest.mark.parametrize("form", list(FORMS))
def test_read_as_the_same_code_without_a_returned_number(tmp_path, form, real):
    """The paths and formulas are the same, and those of both are what the compiled code gives, bit for bit."""
    body, other = FORMS[form]
    f = CFile(source(tmp_path, text(real, one=body, two=other)))
    got = {name: f.extract_paths(name) for name in ("one", "two")}
    a, b = ([(p.out, p.out_names, Counter(p.needs), [(c.op, c.left, c.right, taken) for c, taken in p.conditions])
             for p in got[n]["paths"]] for n in got)
    assert a == b
    assert (got["one"]["names"], got["one"]["outputs"]) == (got["two"]["names"], got["two"]["outputs"])
    bad, used = disagreements(tmp_path, f, {n: (f.table, r) for n, r in got.items()}, 400)
    assert bad == [] and used["one"] == used["two"] > 100


INSIDE = "write through a pointer in both, called inside an expression"
REFUSED = {  # name: (body, message)
    "an operand": ("REAL e = s + both(q, f); f->E = e;", INSIDE),
    "a read beside it": ("REAL e = both(q, f) + f->E; f->E = e;", INSIDE),
    "a sign": ("REAL e = -both(q, f); f->E = e;", INSIDE),
    "compound assignment": ("REAL e = s; e += both(q, f); f->E = e;", INSIDE),
    "a member": ("f->E = both(q, f);", INSIDE),
    "an element": ("pair a; a.v[1] = both(q, f); f->E = a.v[1];", INSIDE),
    "an argument of a function": ("REAL e = twice(both(q, f)); f->E = e;", INSIDE),
    "an argument of sqrt": ("REAL e = sqrt(both(q, f)); f->E = e;", INSIDE),
    "a condition": ("if (both(q, f) > s) f->E = s;", INSIDE),
    "an int condition": ("if (side(q, f)) f->E = s;", "write through a pointer in side, called inside an expression"),
    "a choice": ("REAL e = s > 0 ? both(q, f) : s; f->E = e;", INSIDE),
    "a call below an operand": ("REAL e = s + chain(q, f); f->E = e;", "write through a pointer in chain, called inside an expression"),
    "an argument that writes": ("REAL e = scaled(both(q, f), f); f->E = f->E + e;", INSIDE),
    "a const variable that is also written": ("const REAL e = onto(q, f, &e); f->E = e;", "const"),
}


@pytest.mark.parametrize("real", ["double", "float"])
@pytest.mark.parametrize("form", list(REFUSED))
def test_still_refused(tmp_path, form, real):
    body, message = REFUSED[form]
    with pytest.raises(Refused, match=message):
        CFile(source(tmp_path, text(real, one=body))).extract_paths("one")


def test_a_function_that_returns_a_number_is_read_alone_only_if_asked(tmp_path):
    f = CFile(source(tmp_path, text("double", one="both(q, f);")))
    with pytest.raises(Refused, match="returns a value"):
        f.extract_paths("both")
    with pytest.raises(Refused, match="returns a value"):
        f.extract("onto")
    r, same = f.extract_paths("both", without_return=True), f.extract_paths("one")
    assert r["returns"] == "double" and "returns" not in same
    assert [p.out for p in r["paths"]] == [p.out for p in same["paths"]] and r["out_names"] == same["out_names"]
    with pytest.raises(Refused, match="returns a value"):                     # it is not remembered
        f.extract_paths("both")


def test_a_call_that_is_not_read(tmp_path):
    """Its returned number is a symbol, which pieces.py refuses to join. Without that number it is joined."""
    f = CFile(source(tmp_path, text("double", one="double e = both(q, f);" + END, two="both(q, f); f->r = f->r + s;")))
    r = f.extract_paths("one", opaque=("both",))
    call, = r["paths"][0].calls
    assert f.table.nodes[call.result][1] == "both#1.return"
    assert "both#1.return" in f.table.variables(r["paths"][0].out)
    with pytest.raises(Refused):
        pieces.compose(f.table, r, pieces.read_pieces(f, r, {}))
    r = f.extract_paths("two", opaque=("both",))
    assert r["paths"][0].calls[0].result is None
    joined = pieces.compose(f.table, r, pieces.read_pieces(f, r, {}))
    assert [p.out for p in joined["paths"]] == [p.out for p in f.extract_paths("two")["paths"]]
    with pytest.raises(Refused, match=INSIDE):                                 # not read, but still not inside an expression
        CFile(source(tmp_path, text("double", one="double e = s + both(q, f); f->E = e;"))).extract_paths("one", opaque=("both",))


# the old line put back, for each place where the call may now write

OLD = {  # name: (text now, text before, the forms that show it)
    "all": ("        if whole:\n            self.inside = before\n", "", list(FORMS)),
    "initial value": ("self._to(kind, self._expr(st.init, env, True)) if kind", "self._to(kind, self._expr(st.init, env)) if kind", ["initial value"]),
    "initial int": ("else self._known(st.init, env, True)", "else self._known(st.init, env)", ["an int"]),
    "assignment": ('self._expr(st.rvalue, env, st.op == "=" and isinstance(st.lvalue, c_ast.ID))', "self._expr(st.rvalue, env)", ["assignment"]),
    "int assignment": ('self._known(e, env, st.op == "=")', "self._known(e, env)", ["an int assigned"]),
    "return": ("self._to(kind, self._expr(st.expr, env, True))", "self._to(kind, self._expr(st.expr, env))", ["return"]),
    "cast": ("return kind, self._to(kind, self._expr(node.expr, env, whole))", "return kind, self._to(kind, self._expr(node.expr, env))", ["cast"]),
}


@pytest.mark.parametrize("old", list(OLD))
def test_the_old_line_refuses_the_form(tmp_path, old):
    now, before, forms = OLD[old]
    reader = changed_reader(now, before)
    for form in forms:
        with pytest.raises(reader.Refused, match="called inside an expression"):
            reader.CFile(source(tmp_path, text("double", one=FORMS[form][0]))).extract_paths("one")


@pytest.mark.parametrize("now, wrong, forms", [
    ("self.inside = before\n        if fn not in", "self.inside = None\n        if fn not in", ["a call below an operand"]),
    ("        if whole:\n            self.inside = before", "        self.inside = None", ["an operand", "a condition", "compound assignment"]),
    ('st.op == "=" and isinstance(st.lvalue, c_ast.ID)', "True", ["a member", "an element", "compound assignment"]),
], ids=["a callee inside an expression", "every call", "every assignment"])
def test_a_reader_that_is_too_loose_is_seen(tmp_path, now, wrong, forms):
    """Planted: each of these readers accepts a form that must stay refused."""
    reader = changed_reader(now, wrong)
    for form in forms:
        reader.CFile(source(tmp_path, text("double", one=REFUSED[form][0]))).extract_paths("one")
