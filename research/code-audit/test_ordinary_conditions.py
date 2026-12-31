"""Tests of comparisons and logic as int values, 0 or 1: return x > 0; int v = a > b && c < d; (a > b) * c.
uv run --with pycparser python -m pytest -q research/code-audit/test_ordinary_conditions.py"""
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
static int above(REAL x, REAL y) { return x > y; }
static int not_above(REAL x, REAL y) { return !(x > y); }
static int within(REAL x, REAL y) { return x > y && x < 3 * y; }
static int side(REAL x) { return x > 0 ? 1 : -1; }
static int equal(REAL x, REAL y) { return x == y; }
static int part(REAL x) { return x > 0 ? x > 1 : 0; }
static REAL root(REAL x) { return sqrt(x); }
"""
PLAIN = "if (a > b) f[0] = c; else f[0] = d;"
BOTH = "if (a > b) { if (c < d) f[0] = c; else f[0] = d; } else f[0] = d;"
EITHER = "if (a > b) f[0] = c; else { if (c < d) f[0] = c; else f[0] = d; }"

FORMS = {  # name: (body, the same with if, or None)
    "an int variable": ("int v = a > b; if (v) f[0] = c; else f[0] = d;", PLAIN),
    "an int variable, not": ("int v = a > b; if (!v) f[0] = d; else f[0] = c;", PLAIN),
    "assigned later": ("int v; v = a > b; f[0] = v ? c : d;", PLAIN),
    "not not": ("int v = !!(a > b); if (!!v) f[0] = c; else f[0] = d;", PLAIN),
    "and": ("int v = a > b && c < d; if (v) f[0] = c; else f[0] = d;", BOTH),
    "or": ("int v = a > b || c < d; if (v) f[0] = c; else f[0] = d;", EITHER),
    "not of or": ("int v = !(a > b || c < d); if (v) f[0] = d; else f[0] = c;", EITHER),
    "a value and a comparison": ("int v = a > b; if (v && c < d) f[0] = c; else f[0] = d;", BOTH),
    "values with or": ("int v = a > b; int w = v || c < d; f[0] = w ? c : d;", EITHER),
    "the second is evaluated only if needed": ("int v = a > 0 && root(a) > b; f[0] = v ? c : d;",
                                               "if (a > 0) { if (root(a) > b) f[0] = c; else f[0] = d; } else f[0] = d;"),
    "a returned comparison": ("if (above(a, b)) f[0] = c; else f[0] = d;", PLAIN),
    "a returned not": ("f[0] = not_above(a, b) ? d : c;", PLAIN),
    "a returned and": ("if (within(a, b)) f[0] = c; else f[0] = d;", "if (a > b) { if (a < 3 * b) f[0] = c; else f[0] = d; } else f[0] = d;"),
    "a returned choice of ints": ("f[0] = side(a) * c;", "if (a > 0) f[0] = 1 * c; else f[0] = -1 * c;"),
    "a returned choice of comparisons": ("f[0] = part(a) ? c : d;", "if (a > 0) { if (a > 1) f[0] = c; else f[0] = d; } else f[0] = d;"),
    "a choice as a condition": ("if (a > 0 ? a > 1 : 0) f[0] = c; else f[0] = d;", "if (a > 0) { if (a > 1) f[0] = c; else f[0] = d; } else f[0] = d;"),
    "times a number": ("f[0] = (a > b) * c;", "if (a > b) f[0] = 1 * c; else f[0] = 0 * c;"),
    "two in one expression": ("f[0] = (a > b) * c + (c < d) * d;", None),
    "a sign": ("f[0] = ((a > 0) - (a < 0)) * b;", None),
    "a cast": ("f[0] = (REAL)(a > b) / 3;", "if (a > b) f[0] = (REAL)1 / 3; else f[0] = (REAL)0 / 3;"),
    "a number of it": ("REAL v = a > b; f[0] = v - c;", "REAL v; if (a > b) v = 1; else v = 0; f[0] = v - c;"),
    "added to an int": ("int n = 1; n += a > b; f[0] = n * c;", None),
    "an int of comparisons compared": ("int n = (a > 0) + (b > 0); if (n == 2) f[0] = c; else if (n >= 1) f[0] = d; else f[0] = 1;", None),
    "comparisons compared": ("if ((a > 0) == (b > 0)) f[0] = c; else f[0] = d;", None),
    "comparisons compared, as a value": ("int v = (a > 0) != (b > 0); f[0] = v ? c : d;", None),
    "compared with 0": ("if ((a > b) != 0) f[0] = c; else f[0] = d;", PLAIN),
    "known ints": ("int n = 2; if (n > 1 && n != 3) f[0] = c; else f[0] = d;", "f[0] = c;"),
    "literals": ("if (1) f[0] = c; else f[0] = d;", "f[0] = c;"),
    "a literal and a comparison": ("if (1 && a > b) f[0] = c; else f[0] = d;", PLAIN),
    "a literal and a comparison, as a value": ("int v = 0 || a > b; f[0] = v ? c : d;", PLAIN),
    "an index": ("int i = a > b; f[0] = g[i];", None),
    "an index, at once": ("f[0] = g[a > b];", None),
    "equality": ("int v = a == b; f[0] = v ? c : d; f[0] += equal(b, c);", None),
    "in a chain": ("int v; REAL x; x = v = a > b; f[0] = v ? x + c : d;", "if (a > b) f[0] = 1 + c; else f[0] = d;"),
    "an argument": ("f[0] = root(a > b) + c;", None),
}


def text(real, **functions):
    return (HEAD + "\n".join(f"void {name}(REAL a, REAL b, REAL c, REAL d, const REAL *g, REAL *f) {{ {body} }}"
                             for name, body in functions.items())).replace("REAL", real)


@pytest.mark.parametrize("real", ["double", "float"])
@pytest.mark.parametrize("form", list(FORMS))
def test_as_the_long_way_and_as_the_compiled_code(tmp_path, form, real):
    body, other = FORMS[form]
    both = {"one": body, **({"two": other} if other else {})}
    f = CFile(source(tmp_path, text(real, **both)))
    got = {name: f.extract_paths(name) for name in both}
    if other:
        assert shape(got["one"]) == shape(got["two"])
    bad, used = disagreements(tmp_path, f, {n: (f.table, r) for n, r in got.items()}, 300)
    assert bad == [] and used["one"] > 80
    for name, r in got.items():
        report = branches.test_paths(f, name, f.table, r["paths"], r["names"], {}, 200)
        assert report["bad"] == [], name
        assert sum(map(bool, report["per path"])) >= min(2, len(r["paths"]))


REFUSED = {
    "a real number as a condition": ("if (a) f[0] = c; else f[0] = d;", "used as a condition"),
    "a real variable as a condition": ("REAL v = a > b; if (v) f[0] = c; else f[0] = d;", "used as a condition"),
    "not of a real number": ("f[0] = !a;", "used as a condition"),
    "a real number after and": ("int v = a > b && c; f[0] = v;", "used as a condition"),
    "a real choice": ("if (a > b ? c : d) f[0] = c; else f[0] = d;", "used as a condition"),
    "a real number for an int": ("int v = (a > b) * c; f[0] = v;", "where an int is needed"),
    "an int that is not set": ("int v; if (v) f[0] = c; else f[0] = d;", "value read before it is set"),
    "an int set on one path": ("int v; if (a > b) v = 1; f[0] = v ? c : d;", "value read before it is set"),
    "a comparison of pointers": ("int v = f == g; f[0] = v;", "f is a pointer; it is read in"),
    "a bit operation": ("int v = (a > b) & (c > d); f[0] = v;", "operator &"),
    "a write in an operand": ("int v = 1; int w = a > b && (v = 2); f[0] = w;", "operator = used as a condition"),
    "a condition in an index that is read and written": ("f[a > b] += c;", r"a condition inside the left side of \+="),
    "an index outside": ("REAL w = f[-(a > b)]; f[0] = w;", "is not in the array"),
    "an arm that is never read and not known": ("float w = 1.5f; f[0] = (1 > 0 ? w : 'c') * w;", "is not clear"),
}


@pytest.mark.parametrize("real", ["double", "float"])
@pytest.mark.parametrize("form", list(REFUSED))
def test_refused(tmp_path, form, real):
    body, message = REFUSED[form]
    with pytest.raises(Refused, match=message):
        CFile(source(tmp_path, text(real, one=body))).extract_paths("one")


def test_straight_line_reading_still_refuses(tmp_path):
    with pytest.raises(Refused, match="operator >"):
        CFile(source(tmp_path, text("double", one="f[0] = (a > b) * c;"))).extract("one")


@pytest.mark.parametrize("n, conditions", [(1, 1), (0, 0), (-1, 0)])
def test_a_fixed_int_decides(tmp_path, n, conditions):
    f = CFile(source(tmp_path, "void one(double x, int d, double *f) { int v = d > 0 && x > 1; if (v) f[0] = x; else f[0] = d; }"))
    r = f.extract_paths("one", {"d": n})
    assert [len(p.conditions) for p in r["paths"]] == [conditions] * (1 + conditions)
    assert branches.test_paths(f, "one", f.table, r["paths"], r["names"], {}, 60, fixed={"d": n})["bad"] == []


def test_a_comparison_is_recorded_once(tmp_path):
    f = CFile(source(tmp_path, text("double", one="int v = a > b; int w = v; f[0] = v && w ? c : d; f[0] += v * w;")))
    assert [len(p.conditions) for p in f.extract_paths("one")["paths"]] == [1, 1]


def test_the_type_is_int(tmp_path):
    """(a > b) * w and 1.5f * !v are float, and a choice between a comparison and a float is float."""
    body = "float w = a; int v = c > d; f[0] = (a > b) * w / 3 + 0.1f * !v; f[0] += (a > b ? v : w) / 3;"
    f = CFile(source(tmp_path, text("float", one=body)))
    r = f.extract_paths("one")
    assert disagreements(tmp_path, f, {"one": (f.table, r)}, 400)[0] == []


def test_an_opaque_call_and_its_piece_keep_the_loose_comparisons(tmp_path):
    import pieces
    f = CFile(source(tmp_path, """static void set(double x, double *o) { int v = x > 1; *o = v ? 2 : x; }
void one(double x, double *f) { double y; int v = x > 0; set(x, &y); f[0] = v ? y : 1; }"""))
    whole, cut, piece = f.extract_paths("one"), f.extract_paths("one", opaque=["set"]), f.extract_paths("set")
    made = pieces.compose(f.table, cut, {"set": [piece]})
    assert pieces.differences(made, whole) == [] and [p.loose for p in made["paths"]] == [p.loose for p in whole["paths"]]
    assert branches.test_paths(f, "one", f.table, made["paths"], made["names"], {}, 60)["bad"] == []


def test_a_piece_called_in_the_condition_of_an_if(tmp_path):
    """The helper that is the condition calls an opaque piece, and what is read after the if depends on what the piece wrote."""
    import pieces
    f = CFile(source(tmp_path, """static void set(double x, double *o) { *o = x > 1 ? 2 : x; }
static int side(double x, double *o) { double y; set(x, &y); *o = y; if (y > 0.5) { o[1] = x; return 1; } o[1] = -x; return 0; }
void one(double x, double *f) { if (side(x, f)) return; double z; set(f[1], &z); if (f[0] < -3) f[0] = z; }"""))
    whole, cut, piece = f.extract_paths("one"), f.extract_paths("one", opaque=["set"]), f.extract_paths("set")
    assert all(p.calls for p in cut["paths"])
    made = pieces.compose(f.table, cut, {"set": [piece]})
    assert pieces.differences(made, whole) == [] and len(whole["paths"]) > 3
    assert branches.test_paths(f, "one", f.table, made["paths"], made["names"], {}, 60)["bad"] == []


# one rule broken at a time
@pytest.mark.parametrize("now, wrong, form", [
    ('return "int", T.num(int(self._condition(node, env, True, whole)))', 'return "int", T.num(1 - int(self._condition(node, env, True, whole)))', "an int variable"),
    ('return "int", T.num(int(self._condition(node, env, True, whole)))', 'return "int", T.num(int(self._condition(node, env, True, whole)) or -1)', "times a number"),
    ('return left if left == (node.op == "||") else', 'return left if left == (node.op == "&&") else', "and"),
    ('            arm = node.iftrue if self._condition(node.cond, env, plain, whole) else node.iffalse\n            value =',
     '            self._condition(node.cond, env, plain, whole); arm = node.iftrue\n            value =', "values with or"),
    ('return not self._condition(node.expr, env, value, whole)', 'return self._condition(node.expr, env, value, whole)', "not of or"),
], ids=["the opposite", "not 0", "short circuit", "both arms the same", "not"])
def test_a_broken_rule_is_seen(tmp_path, now, wrong, form):
    path = source(tmp_path, text("double", one=FORMS[form][0]))
    r = (reader := changed_reader(now, wrong).CFile(path)).extract_paths("one")
    bad = branches.test_paths(CFile(path), "one", reader.table, r["paths"], r["names"], {}, 200)["bad"]
    assert any("compiled at" in x or "paths have" in x for x in bad)


@pytest.mark.parametrize("now, wrong, form", [
    ("            self.path_now.loose.add((node.coord.file, node.coord.line, node.coord.column, _text(node)))", "            pass", "an int variable"),
    ("seen.append((Comparison(node.op, l, r,", "seen.append((Comparison({'>': '>='}.get(node.op, node.op), l, r,", "and"),
], ids=["a branch that is not there", "another comparison"])
def test_the_branch_counts_see_it(tmp_path, now, wrong, form):
    path = source(tmp_path, text("double", one=FORMS[form][0].replace("; ", ";\n")))
    r = (reader := changed_reader(now, wrong).CFile(path)).extract_paths("one")
    assert branches.test_paths(CFile(path), "one", reader.table, r["paths"], r["names"], {}, 300)["bad"]


def test_a_branch_nobody_predicted_is_still_seen(tmp_path):
    f = CFile(source(tmp_path, text("double", one="int v = a > b;\nf[0] = v ? c : d;")))
    r = f.extract_paths("one")
    for p in r["paths"]:
        p.known.clear()
    assert any("branch counts" in x for x in branches.test_paths(f, "one", f.table, r["paths"], r["names"], {}, 100)["bad"])
