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
static REAL first(const REAL *x) { return x[0]; }
static REAL twice(REAL x) { return x * 2; }
static REAL scaled(REAL x, flux *f) { f->r = x; f->E = x; return x * 2; }
static int outer(const gas *q, flux *f) { if (side(q, f)) return 1; f->E = f->E - f->r; return 0; }
static REAL asks(const gas *q, flux *f) { if (side(q, f)) return 1; return 0; }
static int sided(int k, flux *f) { f->r = k; f->E = 1; return k; }
static REAL either(const gas *q, REAL s, flux *f) { return s > 0 ? both(q, f) : (REAL)wide(q, f); }
static int joined(const gas *q, REAL s, flux *f) { return s > 0 && side(q, f); }
#define YES 1
"""
END = " f->E = f->E + s * e; f->r = f->r - e;"
BY_POINTER = "REAL e; apart(q, f, &e);" + END


def by_side(yes, no="", then=""):
    """`side(q, f)` written out, then one of two pieces of C where it returns 1 or 0, then the rest."""
    return f"if (q->u > 0) {{ f->r = q->p; f->E = q->p; {yes} }} else {{ f->r = q->r; f->E = q->p; {no} }}{then}"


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
    # the condition and the arms of ?:, and truth values: C fixes the order, and only one arm is evaluated
    "the condition of a choice": ("REAL e = side(q, f) ? s : 1; f->E = e;", by_side("f->E = s;", "f->E = 1;")),
    "a choice": ("f->r = s; f->E = s; REAL e = s > 0 ? both(q, f) : s;" + END,
                 "REAL e; if (s > 0) apart(q, f, &e); else { f->r = s; f->E = s; e = s; }" + END),
    "a choice that is returned": ("f->r = s; f->E = s; REAL e = either(q, s, f);" + END,
                                  "REAL e; if (s > 0) apart(q, f, &e); else { f->r = q->r; f->E = q->p; e = (double)q->p / 3; }" + END),
    "a truth value as a number": ("int k = !side(q, f); f->E = s * k;", by_side("f->E = s * 0;", "f->E = s * 1;")),
    "a comparison as a number": ("int k; k = side(q, f) == 0; f->E = s * k;", by_side("f->E = s * 0;", "f->E = s * 1;")),
    "&& that is returned": ("f->r = s; f->E = s; int k = joined(q, s, f); f->E = f->E + k;",
                            "f->r = s; f->E = s; if (s > 0) { " + by_side("f->E = f->E + 1;", "f->E = f->E + 0;") + " } else f->E = f->E + 0;"),
    # the condition of an `if`: the branch comes after the call has returned
    "an int condition": ("if (side(q, f)) f->E = s;", by_side("f->E = s;")),
    "a condition in parentheses": ("if (((side(q, f)))) f->E = s; else f->r = s;", by_side("f->E = s;", "f->r = s;")),
    "not": ("if (!side(q, f)) f->E = s; else f->r = s;", by_side("f->r = s;", "f->E = s;")),
    "not not": ("if (!(!side(q, f))) f->E = s;", by_side("f->E = s;")),
    "not of a comparison": ("if (!(side(q, f) == 0)) f->E = s;", by_side("f->E = s;")),
    "!=": ("if (side(q, f) != 0) f->E = s;", by_side("f->E = s;")),
    "==": ("if (side(q, f) == 0) f->E = s;", by_side("", "f->E = s;")),
    ">": ("if (side(q, f) > 0) f->E = s;", by_side("f->E = s;")),
    ">=": ("if (side(q, f) >= 1) f->E = s;", by_side("f->E = s;")),
    "<": ("if (side(q, f) < 1) f->E = s;", by_side("", "f->E = s;")),
    "<=": ("if ((side(q, f)) <= 0) f->E = s;", by_side("", "f->E = s;")),
    "a constant on the left": ("if (0 == side(q, f)) f->E = s;", by_side("", "f->E = s;")),
    "a constant on the left, <": ("if (0 < side(q, f)) f->E = s;", by_side("f->E = s;")),
    "a constant with a sign": ("if (side(q, f) > -1) f->E = s; else f->r = s;", by_side("f->E = s;", "f->E = s;")),
    "a constant from a macro": ("if (side(q, f) == YES) f->E = s;", by_side("f->E = s;")),
    "an early return": ("if (side(q, f)) return; f->E = f->E + s;", by_side("return;", "", " f->E = f->E + s;")),
    "the arms read what was written": ("if (side(q, f)) f->E = f->r * s; else f->E = f->r - f->E;",
                                       by_side("f->E = q->p * s;", "f->E = q->r - q->p;")),
    "a later if": ("if (side(q, f)) { if (f->r > s) f->E = s; else return; } f->r = f->r + s;",
                   by_side("if (q->p > s) f->E = s; else return;", "", " f->r = f->r + s;")),
    "else if": ("if (s > 0) { f->r = s; f->E = s; } else if (side(q, f)) f->E = s; else f->r = f->E * s;",
                "if (s > 0) { f->r = s; f->E = s; } else { " + by_side("f->E = s;", "f->r = q->p * s;") + " }"),
    "two calls one after the other": ("if (side(q, f)) f->E = s; else if (side(q, f) == 0) f->r = s;",
                                      by_side("f->E = s;", by_side("", "f->r = s;"))),
    "nested": ("if (s > 1) { if (!side(q, f)) { if (side(q, f) == 0) f->E = s; } } else { f->r = s; f->E = s; }",
               "if (s > 1) { " + by_side("", by_side("", "f->E = s;")) + " } else { f->r = s; f->E = s; }"),
    "a condition in a callee": ("if (outer(q, f)) f->E = s; else f->r = s;", by_side("f->E = s;", "f->E = q->p - q->r; f->r = s;")),
    "a double compared with a constant": ("if (both(q, f) > 0) f->E = s;", "REAL e; apart(q, f, &e); if (e > 0) f->E = s;"),
    "an int call compared with 0.0": ("if (side(q, f) != 0.0) f->E = s;", by_side("if (1 != 0.0) f->E = s;", "if (0 != 0.0) f->E = s;")),
    "compared with a cast constant": ("if (both(q, f) <= -(REAL)2) f->E = s;", "REAL e; apart(q, f, &e); if (e <= -(REAL)2) f->E = s;"),
    "not, compared": ("if (!side(q, f) == 1) f->E = s;", by_side("", "f->E = s;")),
    # && and ||: the call on the right is made only if the left side does not decide, and what it wrote stays if it returns 0
    "and": ("if (side(q, f) && s > 0) f->E = s;", by_side("if (s > 0) f->E = s;")),
    "and, on the right": ("f->r = s; f->E = s; if (s > 0 && side(q, f)) f->E = s;", "f->r = s; f->E = s; if (s > 0) { " + by_side("f->E = s;") + " }"),
    "and, on the right, with an early return": ("f->r = s; f->E = s; if (s > 0 && q->r > 0 && side(q, f)) return; f->E = f->E - f->r;",
                                                "f->r = s; f->E = s; if (s > 0) { if (q->r > 0) { " + by_side("return;") + " } } f->E = f->E - f->r;"),
    "and with a constant": ("if (side(q, f) && 1) f->E = s;", by_side("f->E = s;")),
    "and that never calls": ("f->r = s; f->E = 1; if (0 && side(q, f)) f->E = s;", "f->r = s; f->E = 1;"),
    "or": ("if (side(q, f) || s > 0) f->E = s;", by_side("f->E = s;", "if (s > 0) f->E = s;")),
    "or, on the right": ("f->r = s; f->E = s; if (s > 0 || side(q, f)) f->E = f->E * 2;",
                         "f->r = s; f->E = s; if (s > 0) f->E = f->E * 2; else { " + by_side("f->E = f->E * 2;") + " }"),
    "or with a constant": ("if (0 || side(q, f)) f->E = s;", by_side("f->E = s;")),
    "or that never calls": ("f->r = s; f->E = 1; if (1 || side(q, f)) f->E = s;", "f->r = s; f->E = s;"),
    "not of and": ("if (!(side(q, f) && s > 0)) f->E = s;", by_side("if (!(s > 0)) f->E = s;", "f->E = s;")),
    "a comparison below and": ("if (side(q, f) == 1 && s > 0) f->E = s;", by_side("if (s > 0) f->E = s;")),
    "the right side reads what the left wrote": ("if (side(q, f) && f->r > s) f->E = s;", by_side("if (q->p > s) f->E = s;")),
    "two calls below and": ("if (sided(1, f) && side(q, f)) f->E = s;", by_side("f->E = s;")),
    "two calls below or": ("if (side(q, f) || sided(1, f)) f->E = f->E + s;", by_side("f->E = f->E + s;", "f->r = 1; f->E = 1 + s;")),
    "the condition of a choice in an if": ("if (side(q, f) ? 1 : 0) f->E = s;", by_side("f->E = s;")),
    "an arm of a choice in an if": ("f->r = s; f->E = s; if (s > 0 ? side(q, f) : 0) f->E = s;", "f->r = s; f->E = s; if (s > 0) { " + by_side("f->E = s;") + " }"),
    "both arms of a choice in an if": ("if (s > 0 ? side(q, f) : sided(0, f)) f->E = s;", "if (s > 0) { " + by_side("f->E = s;") + " } else { f->r = 0; f->E = 1; }"),
}
NEVER = ["and that never calls", "or that never calls"]
CONDITIONS = [x for x in list(FORMS)[list(FORMS).index("an int condition"):] if x not in NEVER]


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
SIDE = INSIDE.replace("both", "side")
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
    "a comparison of a double with a variable, below and": ("f->r = s; f->E = s; if (s > 0 && both(q, f) > s) f->E = s;", INSIDE),
    "a sum below and": ("if (side(q, f) + 1 && s > 0) f->E = s;", SIDE),
    "an argument below and": ("if (s > 0 && sided(side(q, f), f)) f->E = s;", SIDE),
    "an operand in an arm": ("REAL e = s > 0 ? both(q, f) + 1 : s; f->E = e;", INSIDE),
    "a choice below an operand": ("f->r = s; REAL e = 1 + (s > 0 ? both(q, f) : s); f->E = e;", INSIDE),
    "and below an operand": ("f->r = s; int k = 1 + (s > 0 && side(q, f)); f->E = k;", SIDE),
    "a truth value as an argument": ("REAL e = twice(!side(q, f)); f->E = e;", SIDE),
    "a truth value compared with a variable": ("int k = 0; if (!side(q, f) == k) f->E = s;", SIDE),
    "a truth value in a member": ("f->r = s; f->E = s > 0 && side(q, f);", SIDE),
    "a choice in a compound assignment": ("f->r = s; REAL e = s; e += s > 0 ? both(q, f) : s; f->E = e;", INSIDE),
    "the condition of a chosen pointer": ("REAL a = 1, b = 2; REAL *m = side(q, f) ? &a : &b; f->E = *m;", SIDE),
    "the condition of a chosen argument": ("REAL a = 1, b = 2; f->E = first(side(q, f) ? &a : &b);", SIDE),
    "and in a function inside an expression": ("f->E = s; int k = 1 + joined(q, s, f); f->E = k;", INSIDE.replace("both", "joined")),
    "compared with a variable": ("int k = 0; if (side(q, f) == k) f->E = s;", SIDE),
    "compared with a member": ("if (side(q, f) < f->r) f->E = s;", SIDE),
    "compared with a call": ("if (side(q, f) == side(q, f)) f->E = s;", SIDE),
    "compared with a sum of constants": ("if (side(q, f) == 1 - 1) f->E = s;", SIDE),
    "a sum in a condition": ("if (side(q, f) + 1) f->E = s;", SIDE),
    "a sum that is compared": ("if (side(q, f) - 1 == 0) f->E = s;", SIDE),
    "a sign in a condition": ("if (-side(q, f)) f->E = s;", SIDE),
    "a cast in a condition": ("if ((int)side(q, f)) f->E = s;", "expression of kind Cast used as a condition"),
    "an argument of the condition": ("if (sided(side(q, f), f)) f->E = s;", SIDE),
    "an if in a function inside an expression": ("REAL e = s + asks(q, f); f->E = e;", INSIDE.replace("both", "asks")),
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


def followed(f, name):
    """What the reader keeps of a function, how often it runs `side`, and in which function each condition is decided."""
    runs, running, call, decided = [], [], f._call, f._decided
    f._call = lambda fn, *rest: (runs.append(fn), call(fn, *rest))[1]
    f._decided = lambda node, taken: (running.append(f.running), decided(node, taken))[1]
    paths = f.extract_paths(name)["paths"]
    del f._call, f._decided
    return paths, runs.count("side"), running


@pytest.mark.parametrize("condition, plain", [("side(q, f)", "k"), ("!side(q, f)", "!k"), ("side(q, f) != 0", "k != 0"), ("1 == side(q, f)", "1 == k")])
def test_the_call_runs_once_and_leaves_what_a_declared_int_leaves(tmp_path, condition, plain):
    """Two things differ: the text and place of the decided condition, and the line of the declaration. A declaration is a
    statement of its own in Path.lines, and an `if` never is."""
    rest = " {\nf->E = s;\n}\nelse\nf->r = s;"
    path = source(tmp_path, text("double", one=f"\nif ({condition})" + rest, two=f"int k = side(q, f);\nif ({plain})" + rest))
    f = CFile(path)
    with open(path) as g:
        made = g.read()
    first, second = (1 + made[:made.index(f"void {x}(")].count("\n") for x in ("one", "two"))
    (a, runs, running), (b, runs_b, running_b) = followed(f, "one"), followed(f, "two")
    assert len(a) == len(b) == runs == runs_b == 2                             # once on each path
    assert (running, running_b) == (["one"] * 2, ["two"] * 2)                  # the function in which the `if` stands
    for p, r in zip(a, b):
        assert p.conditions == r.conditions and p.needs == r.needs             # with the lines, which are those of `side`
        assert p.loose == r.loose == set() and p.calls == r.calls == []
        (_, line, _, said, taken), = p.known
        (_, line_b, _, said_b, taken_b), = r.known
        assert (said, said_b, taken) == (condition.lstrip("!"), plain.lstrip("!"), taken_b)
        assert (line, line_b) == (first + 1, second + 1)
        own, own_b = ([x[1] - start for x in q.lines if x[1] >= first] for q, start in ((p, first), (r, second)))
        assert own_b == [0] + own and len(own) == 1
        assert [x for x in p.lines if x[1] < first] == [x for x in r.lines if x[1] < first] != []


def test_a_call_that_is_not_read_is_no_condition(tmp_path):
    f = CFile(source(tmp_path, text("double", one=FORMS["an int condition"][0])))
    with pytest.raises(Refused, match="the value of side, which is opaque and does not return a double or float"):
        f.extract_paths("one", opaque=("side",))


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
    "all": ("        if whole:\n            self.inside = before\n", "", [x for x in FORMS if x not in NEVER]),
    "value that is stored or returned": ("value = self._expr(node, env, all(isinstance(x.lvalue, c_ast.ID) for x in links))", "value = self._expr(node, env)",
                                         ["initial value", "an int", "assignment", "an int assigned", "return"]),
    "cast": ("return kind, self._to(kind, self._expr(node.expr, env, whole))", "return kind, self._to(kind, self._expr(node.expr, env))", ["cast"]),
    "if": ("self._condition(st.cond, env, whole=True)", "self._condition(st.cond, env)", CONDITIONS),
    "not": ("return not self._condition(node.expr, env, value, whole)", "return not self._condition(node.expr, env, value)",
            ["not", "not of and", "a truth value as a number", "not not", "not of a comparison"]),
    "comparison": ("alone = whole and ", "alone = False and ",
                   ["!=", "==", ">", ">=", "<", "<=", "a constant on the left", "not of a comparison"]),
    "a condition that is the call": ("self._known(node, env, whole)", "self._known(node, env)",
                                     ["an int condition", "not", "an early return", "else if"]),
    "&& and ||, left": ("left = self._condition(node.left, env, value, whole)", "left = self._condition(node.left, env, value)",
                        ["and", "and with a constant", "or", "not of and", "a comparison below and", "two calls below and"]),
    "&& and ||, right": ("else self._condition(node.right, env, value, whole)", "else self._condition(node.right, env, value)",
                         ["and, on the right", "or, on the right", "or with a constant", "two calls below or", "&& that is returned"]),
    "the condition of ?: in an if": ("arm = node.iftrue if self._condition(node.cond, env, plain, whole) else node.iffalse\n            return",
                                     "arm = node.iftrue if self._condition(node.cond, env, plain) else node.iffalse\n            return",
                                     ["the condition of a choice in an if"]),
    "the arms of ?: in an if": ("return self._condition(arm, env, value, whole)", "return self._condition(arm, env, value)",
                                ["an arm of a choice in an if", "both arms of a choice in an if"]),
    "the condition of ?:": ("arm = node.iftrue if self._condition(node.cond, env, plain, whole) else node.iffalse\n            value",
                            "arm = node.iftrue if self._condition(node.cond, env, plain) else node.iffalse\n            value", ["the condition of a choice"]),
    "the arms of ?:": ("value = self._expr(arm, env, whole)", "value = self._expr(arm, env)", ["a choice", "a choice that is returned"]),
    "a truth value": ("T.num(int(self._condition(node, env, True, whole)))", "T.num(int(self._condition(node, env, True)))",
                      ["a truth value as a number", "a comparison as a number", "&& that is returned", "not, compared"]),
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
    ("all(isinstance(x.lvalue, c_ast.ID) for x in links)", "True", ["a member", "an element"]),
    ("value = self._expr(st.rvalue, env)\n", "value = self._expr(st.rvalue, env, True)\n", ["compound assignment"]),
    ("alone = whole and (_literal_number(node.left) or _literal_number(node.right))", "alone = whole",
     ["a condition", "a comparison of a double with a variable, below and", "compared with a variable", "compared with a member", "compared with a call",
      "compared with a sum of constants", "a truth value compared with a variable"]),
    ("T.num(int(self._condition(node, env, True, whole)))", "T.num(int(self._condition(node, env, True, True)))",
     ["and below an operand", "a truth value as an argument", "a truth value in a member"]),
    ("value = self._expr(arm, env, whole)", "value = self._expr(arm, env, True)", ["a choice below an operand", "a choice in a compound assignment"]),
], ids=["a callee inside an expression", "every call", "every assignment", "every compound assignment", "every comparison", "every truth value", "every arm of ?:"])
def test_a_reader_that_is_too_loose_is_seen(tmp_path, now, wrong, forms):
    """Planted: each of these readers accepts a form that must stay refused."""
    reader = changed_reader(now, wrong)
    for form in forms:
        reader.CFile(source(tmp_path, text("double", one=REFUSED[form][0]))).extract_paths("one")


# planted misreadings: the reader accepts the same forms, and the formulas are not what the C does

SHORT = "return left if left == (node.op == \"||\") else self._condition(node.right, env, value, whole)"
BODY = "            result = self._call(fn, given, node)\n        elif"
UNDONE = """            kept = [(a.store, dict(a.store)) for a in given if isinstance(a, Ref)]
            result = self._call(fn, given, node)
            if result and result[1] == self.table.num(0):
                for store, old in kept:
                    store.clear()
                    store.update(old)
        elif"""
MISREAD = {  # name: (text now, planted text, forms that show it)
    "the right side is always evaluated": (
        SHORT, "right = self._condition(node.right, env, value, whole)\n            return (left or right) if node.op == \"||\" else (left and right)",
        ["and, on the right", "and, on the right, with an early return", "or, on the right", "two calls below or", "&& that is returned", "and that never calls"]),
    "the right side is evaluated first": (
        "left = self._condition(node.left, env, value, whole)\n            " + SHORT,
        "right = self._condition(node.right, env, value, whole)\n            return right if right == (node.op == \"||\") else self._condition(node.left, env, value, whole)",
        ["and, on the right", "or, on the right"]),
    "&& and || decide the wrong way": (SHORT, SHORT.replace('"||"', '"&&"'), ["and, on the right", "or, on the right", "and", "or"]),
    "what is written is lost when the call returns 0": (
        BODY, UNDONE, ["and, on the right", "and, on the right, with an early return", "or, on the right", "an arm of a choice in an if", "&& that is returned"]),
    "the other arm of ?: in a condition": ("return self._condition(arm, env, value, whole)",
                                           "return self._condition(node.iffalse if arm is node.iftrue else node.iftrue, env, value, whole)",
                                           ["an arm of a choice in an if", "both arms of a choice in an if"]),
    "the other arm of ?:": ("value = self._expr(arm, env, whole)", "value = self._expr(node.iffalse if arm is node.iftrue else node.iftrue, env, whole)",
                            ["a choice", "a choice that is returned"]),
}


@pytest.mark.parametrize("fault", list(MISREAD))
def test_a_planted_misreading_is_caught_by_the_compiled_code(tmp_path, fault):
    now, wrong, forms = MISREAD[fault]
    bodies = {f"one{k}": FORMS[form][0] for k, form in enumerate(forms)}
    path = source(tmp_path, text("double", **bodies))
    for reader, seen in ((CFile, []), (changed_reader(now, wrong).CFile, list(bodies))):
        f = reader(path)
        bad, used = disagreements(tmp_path, CFile(path), {fn: (f.table, f.extract_paths(fn)) for fn in bodies}, 150)
        assert [fn for fn in bodies if any(line.startswith(fn + " ") for line in bad)] == seen and min(used.values()) > 40
