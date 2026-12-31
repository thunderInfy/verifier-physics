"""Tests of pointer arguments that are &a[i] or ?:. The rules are in the docstring of creader.py ("Pointer arguments").
uv run --with pycparser python -m pytest -q research/code-audit/test_ordinary_arguments.py"""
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
typedef struct { REAL r; REAL m[2]; } cell;
static void two(REAL x, REAL y, REAL *p, REAL *q) { *p = x + y; *q = x * y - *p; }
static void add(const REAL *p, REAL *q) { *q = *q + *p; q[0] = *q * p[0]; }
static void put(REAL *q, REAL v) { q[0] = v; }
static void put3(REAL q[3], REAL v) { *q = v; }
static void deep(REAL *q, REAL v) { put(q, v); *q = *q - 1; }
static void again(REAL *q, REAL v) { put(&q[0], v); *q = *q * 3; }
static void local(REAL *q) { REAL *m = q; *m = *m * 3; }
static void flow(const REAL u[3], REAL *g) { g[0] = u[1]; g[1] = u[1] * u[0]; g[2] = u[2] - u[0]; }
static void mix(REAL *w, REAL *e) { w[0] = w[1] + 1; *e = w[0] * 2; w[2] = w[1] - *e; }
static REAL at(const REAL *p) { return *p * 2; }
static int ask(const REAL *p, REAL *q) { *q = *p; if (*p > 1) { *q = *q + 1; return 1; } return 0; }
static void of(const cell *c, REAL *q) { *q = c->r + c->m[1]; }
"""
PARAMS = "const REAL a[3], const REAL b[3], REAL s, REAL g[3]"
START = "g[0] = b[1] - s; g[1] = a[2] + b[0]; g[2] = s * 3; "  # stands before every body, so each path sets each element
FORMS = {  # name: (body, the same without the construct)
    # &a[i]
    "two elements": ("two(s, a[0], &g[0], &g[1]); g[2] = g[0];", "g[0] = s + a[0]; g[1] = s * a[0] - g[0]; g[2] = g[0];"),
    "the same element twice": ("g[0] = 1; g[2] = 2; two(s, a[0], &g[1], &g[1]);", "g[0] = 1; g[2] = 2; g[1] = s + a[0]; g[1] = s * a[0] - g[1];"),
    "read and written": ("g[1] = s; add(&g[1], &g[1]);", "g[1] = s; g[1] = g[1] + g[1]; g[1] = g[1] * g[1];"),
    "two neighbours, one read": ("add(&g[2], &g[1]);", "g[1] = g[1] + g[2]; g[1] = g[1] * g[2];"),
    "with the whole array, its first element": ("mix(g, &g[0]);", "g[0] = g[1] + 1; g[0] = g[0] * 2; g[2] = g[1] - g[0];"),
    "with the whole array, the element that is read": ("mix(g, &g[1]);", "g[0] = g[1] + 1; g[1] = g[0] * 2; g[2] = g[1] - g[1];"),
    "with the whole array, its last element": ("mix(g, &g[2]);", "g[0] = g[1] + 1; g[2] = g[0] * 2; g[2] = g[1] - g[2];"),
    "of a const array": ("add(&a[2], &g[0]);", "g[0] = g[0] + a[2]; g[0] = g[0] * a[2];"),
    "of a local array": ("REAL w[2] = {s, 1}; add(&w[0], &w[1]); g[0] = w[1]; g[1] = w[0];", "REAL x = s, y = 1; y = y + x; y = y * x; g[0] = y; g[1] = x;"),
    "of a local array that is not set": ("REAL w[2]; two(s, a[1], &w[1], &w[0]); g[0] = w[1]; g[1] = w[0];",
                                         "REAL x = s + a[1]; REAL y = s * a[1] - x; g[0] = x; g[1] = y;"),
    "of an array in a block": ("{ REAL w[2] = {s, 1}; add(&w[0], &g[0]); }", "g[0] = g[0] + s; g[0] = g[0] * s;"),
    "of a local pointer": ("REAL *q = g; put(&q[2], s);", "g[2] = s;"),
    "into two calls": ("deep(&g[1], s); g[2] = g[1];", "g[1] = s; g[1] = g[1] - 1; g[2] = g[1];"),
    "of an element": ("again(&g[2], s);", "g[2] = s; g[2] = g[2] * 3;"),
    "into a local pointer": ("local(&g[1]);", "g[1] = g[1] * 3;"),
    "into a parameter with a size": ("put3(&g[1], s);", "g[1] = s;"),
    "in an expression": ("g[0] = at(&a[1]) * s - at(&g[2]);", "g[0] = a[1] * 2 * s - g[2] * 2;"),
    "an index that is computed": ("int k = s > 0; put(&g[k + 1], s);", "if (s > 0) g[2] = s; else g[1] = s;"),
    "all elements": ("two(a[0], b[0], &g[2], &g[0]); add(&g[0], &g[1]);", "g[2] = a[0] + b[0]; g[0] = a[0] * b[0] - g[2]; g[1] = g[1] + g[0]; g[1] = g[1] * g[0];"),
    # c ? p : q
    "a chosen input": ("flow(s <= 1 ? a : b, g);", "if (s <= 1) flow(a, g); else flow(b, g);"),
    "a chosen output": ("put(s > 0 ? g : &g[1], s);", "if (s > 0) g[0] = s; else g[1] = s;"),
    "chosen elements": ("add(s > 0 ? &a[0] : &b[2], &g[1]);", "if (s > 0) add(&a[0], &g[1]); else add(&b[2], &g[1]);"),
    "a choice in a choice": ("flow(s > 1 ? a : (s > 0 ? b : g), g);", "if (s > 1) flow(a, g); else if (s > 0) flow(b, g); else { REAL x = g[0], y = g[1]; g[0] = y; "
                             "g[1] = g[1] * g[0]; g[2] = g[2] - g[0]; }"),
    "two choices": ("add(s > 0 ? &a[0] : &b[0], a[1] > 1 ? &g[0] : &g[1]);",
                    "if (s > 0) { if (a[1] > 1) add(&a[0], &g[0]); else add(&a[0], &g[1]); } else { if (a[1] > 1) add(&b[0], &g[0]); else add(&b[0], &g[1]); }"),
    "the same in both arms": ("flow(s > 0 ? a : a, g);", "if (s > 0) flow(a, g); else flow(a, g);"),
    "chosen numbers": ("REAL x = 1, y = 2; put(s > 0 ? &x : &y, s); g[0] = x; g[1] = y;", "if (s > 0) { g[0] = s; g[1] = 2; } else { g[0] = 1; g[1] = s; }"),
    "a number or an element": ("REAL x = 1; put(s > 0 ? &x : &g[2], s); g[0] = x;", "if (s > 0) g[0] = s; else { g[2] = s; g[0] = 1; }"),
    "chosen and also given": ("add(&g[0], s > 0 ? &g[0] : &g[1]);", "if (s > 0) { g[0] = g[0] + g[0]; g[0] = g[0] * g[0]; } else { g[1] = g[1] + g[0]; g[1] = g[1] * g[0]; }"),
    "a const arm that is read": ("g[0] = at(s > 0 ? &a[1] : &g[2]);", "if (s > 0) g[0] = a[1] * 2; else g[0] = g[2] * 2;"),
    "a known condition": ("flow(1 > 0 ? a : b, g);", "if (1 > 0) flow(a, g); else flow(b, g);"),
    "chosen structs": ("cell l = {s, {1, 2}}, r = {1, {s, a[0]}}; of(a[1] > 0 ? &l : &r, &g[0]);", "if (a[1] > 0) g[0] = s + 2; else g[0] = 1 + a[0];"),
    "chosen local pointers": ("const REAL *p = a; const REAL *q = b; flow(s > 0 ? q : p, g);", "if (s > 0) flow(b, g); else flow(a, g);"),
    # with a call that writes in a condition
    "in a condition": ("g[0] = s; if (s > 0 && ask(&a[1], &g[0])) return; g[1] = g[0];",
                       "g[0] = s; if (s > 0) { g[0] = a[1]; if (a[1] > 1) { g[0] = g[0] + 1; return; } } g[1] = g[0];"),
    "chosen in a condition": ("if (ask(s > 0 ? a : b, &g[2]) || ask(&a[1], &g[1])) g[0] = g[2];",
                              "if (s > 0) { g[2] = a[0]; if (a[0] > 1) { g[2] = g[2] + 1; g[0] = g[2]; return; } } else { g[2] = b[0]; if (b[0] > 1) { "
                              "g[2] = g[2] + 1; g[0] = g[2]; return; } } g[1] = a[1]; if (a[1] > 1) { g[1] = g[1] + 1; g[0] = g[2]; }"),
}


def text(real, bodies, params=PARAMS, start=START):
    return (HEAD + "\n".join(f"void {name}({params}) {{ {start}{body} }}" for name, body in bodies.items())).replace("REAL", real)


def formulas(r):
    return [(p.out, p.out_names, Counter(p.needs), [(c.op, c.left, c.right, taken) for c, taken in p.conditions]) for p in r["paths"]]


def functions(which=FORMS):
    return {f"{x}{k}": FORMS[form][x == "two_"] for k, form in enumerate(which) for x in ("one_", "two_")}


@pytest.mark.parametrize("real", ["double", "float"])
def test_read_as_the_same_code_without_the_construct(tmp_path, real):
    """The same paths and formulas, and those are what the compiled code gives at -O0 and -O2, bit for bit."""
    f = CFile(source(tmp_path, text(real, functions())))
    got = {fn: (f.table, f.extract_paths(fn)) for fn in functions()}
    for k, form in enumerate(FORMS):
        assert formulas(got[f"one_{k}"][1]) == formulas(got[f"two_{k}"][1]), form
    bad, used = disagreements(tmp_path, f, got)
    assert bad == [] and len(used) == len(got) and min(used.values()) > 100


@pytest.mark.parametrize("form", ["a chosen input", "a choice in a choice", "two choices", "chosen and also given", "in a condition", "chosen in a condition"])
def test_each_path_is_the_one_the_program_takes(tmp_path, form):
    """The counts of the branches in the compiled program are those of the conditions of the paths."""
    f = CFile(source(tmp_path, text("double", {"one": FORMS[form][0]})))
    r = f.extract_paths("one")
    report = branches.test_paths(f, "one", f.table, r["paths"], r["names"], {}, 400, None, r["outputs"])
    assert report["bad"] == [] and all(report["per path"]) and report["counts checked"] > 0


@pytest.mark.parametrize("d", [0, 1])
def test_an_index_from_a_fixed_parameter(tmp_path, d):
    """The form for both directions of a grid: the elements that are written trade places."""
    body = "two(s, a[1 + d], &g[1 + d], &g[2 - d]); g[0] = g[1];"
    f = CFile(source(tmp_path, text("double", {"one": body}, PARAMS + ", int d")))
    r = f.extract_paths("one", {"d": d})
    bad, used = disagreements(tmp_path, f, {"one": (f.table, r)})
    assert bad == [] and used["one"] > 100
    plain = CFile(source(tmp_path, text("double", {"one": f"g[{1 + d}] = s + a[{1 + d}]; g[{2 - d}] = s * a[{1 + d}] - g[{1 + d}]; g[0] = g[1];"}), "p.c")).extract_paths("one")
    assert len(r["paths"]) == len(plain["paths"]) == 1 and r["out_names"] == plain["out_names"]


NAMED, ELEMENT, ARM = "pointer argument that is neither", "points to one element of an array here", "as an arm of \\?: in a pointer argument"
CONST, INSIDE = "write through a const pointer", "called inside an expression"
REFUSED = {  # name: (body, other functions, message)
    # &a[i]: the next element, though the array goes on
    "the next element": ("h(&g[0]);", "static void h(REAL *q) { q[1] = 1; }", ELEMENT),
    "the next element is read": ("g[0] = h(&a[0]);", "static REAL h(const REAL *q) { return q[1]; }", ELEMENT),
    "the element before": ("h(&g[1]);", "static void h(REAL *q) { q[-1] = 1; }", "index -1 is not in the array"),
    "the pointer is moved": ("h(&g[0]);", "static void h(REAL *q) { *(q + 1) = 1; }", "operator \\* on the left of an assignment"),
    "the next element further down": ("h(&g[0]);", "static void k(REAL *q) { q[1] = 1; } static void h(REAL *q) { k(q); }", ELEMENT),
    "the next element by its address": ("h(&g[0]);", "static void h(REAL *q) { put(&q[1], 1); }", ELEMENT),
    "the next element by a local pointer": ("h(&g[0]);", "static void h(REAL *q) { REAL *m = q; m[1] = 1; }", ELEMENT),
    "one element where three are used": ("flow(&a[0], g);", "", ELEMENT),
    "behind the end": ("put(&g[3], s);", "", "index 3 is outside g"),
    "behind the end of a local array": ("REAL w[2]; put(&w[2], s); g[0] = s;", "", "index 2 is outside w"),
    "before the start": ("put(&g[-1], s);", "", "index -1 is not in the array"),
    "before the start, known": ("int k = 0; put(&g[k - 1], s);", "", "is not in the array: it is -1"),
    "an index that is a double": ("put(&g[s], s);", "", "index s is not"),
    "an offset": ("put(g + 1, s);", "", NAMED),
    "the address of *": ("put(&*g, s);", "", NAMED),
    "the index first": ("put(&1[g], s);", "", NAMED),
    "a cast": ("put((REAL *)&g[1], s);", "", NAMED),
    "a member": ("cell c = {s, {1, 2}}; put(&c.r, s); g[0] = c.r;", "", NAMED),
    "an element of a member": ("cell c = {s, {1, 2}}; put(&c.m[1], s); g[0] = c.m[1];", "", NAMED),
    "an element of a const array that is written": ("put(&a[1], s);", "", CONST),
    "an element of a const local array that is written": ("const REAL w[2] = {1, 2}; put(&w[1], s); g[0] = w[1];", "", CONST),
    "an element by a const pointer": ("const REAL *p = g; put(&p[1], s);", "", CONST),
    "an element that is not set": ("REAL w[2]; w[0] = 1; add(&w[1], &g[0]);", "", "value read before it is set"),
    "a neighbour that is not set": ("REAL w[2]; put(&w[1], s); g[0] = w[0];", "", "value read before it is set"),
    "a local pointer": ("REAL *q = &g[1]; put(q, s);", "", "pointer q is set to"),
    "of the other type": ("h(&g[1]);", "static void h(OTHER *q) { *q = 1; }", "argument for q of h points to another type"),
    "an address that is stored": ("REAL *q; q = &g[1]; *q = s;", "", "pointer q is set to"),
    "the index has an effect": ("put(&g[ask(&a[0], &g[0])], s);", "", INSIDE),
    # c ? p : q
    "arms of two types": ("OTHER x = 1; g[0] = at(s > 0 ? &a[0] : &x);", "", "point to different types"),
    "an arm of the wrong type that is never taken": ("OTHER x = 1; g[0] = at(1 > 0 ? &a[0] : &x);", "", "point to different types"),
    "an arm that is an offset": ("flow(s > 0 ? a : b + 1, g);", "", ARM),
    "an arm that is 0": ("flow(s > 0 ? a : 0, g);", "", ARM),
    "an arm that is a cast": ("flow(s > 0 ? a : (const REAL *)b, g);", "", ARM),
    "an arm that is a member": ("cell c = {s, {1, 2}}; flow(s > 0 ? a : c.m, g);", "", ARM),
    "an arm that is not taken is out of bounds": ("put(s > 0 ? &g[0] : &g[3], s);", "", "index 3 is outside g"),
    "one arm is const": ("put(s > 0 ? &g[0] : &a[0], s);", "", CONST),
    "the other arm is const": ("put(s > 0 ? &a[0] : &g[0], s);", "", CONST),
    "an arm in the arm is const": ("put(s > 1 ? &g[0] : (s > 0 ? &g[1] : &a[0]), s);", "", CONST),
    "a const arm that is never taken": ("put(1 > 0 ? &g[0] : &a[0], s);", "", CONST),
    "a chosen element goes on": ("flow(s > 0 ? a : &b[0], g);", "", ELEMENT),
    "the choice has an effect": ("flow(ask(&a[0], &g[0]) ? a : b, g);", "", INSIDE),
    "chosen by a pointer": ("flow(g ? a : b, g);", "", "expression of kind ID used as a condition"),
    "a chosen array inside an expression": ("g[0] = s + ask(a, s > 0 ? &g[1] : &g[2]);", "", INSIDE),
    "an array written by both names": ("flow(s > 0 ? g : a, g); h(s > 0 ? g : g, g);", "static void h(REAL *p, REAL *q) { p[0] = q[1]; q[1] = p[0]; }", "passed twice"),
}


@pytest.mark.parametrize("real, other", [("double", "float"), ("float", "double")])
@pytest.mark.parametrize("form", list(REFUSED))
def test_still_refused(tmp_path, form, real, other):
    body, others, message = REFUSED[form]
    path = source(tmp_path, HEAD.replace("REAL", real) + f"{others}\nvoid one({PARAMS}) {{ {START}{body} }}".replace("REAL", real).replace("OTHER", other))
    with pytest.raises(Refused, match=message):
        CFile(path).extract_paths("one")


@pytest.mark.parametrize("argument, message", [("&g[1]", "points to one element of an array, and the body of put is not read here"),
                                               ("s > 0 ? &g[1] : &g[0]", "points to one element of an array, and the body of put is not read here")])
def test_an_element_for_a_function_whose_body_is_not_read_is_refused(tmp_path, argument, message):
    f = CFile(source(tmp_path, text("double", {"one": f"put({argument}, s);"})))
    assert f.extract_paths("one")["paths"]
    with pytest.raises(Refused, match=message):
        f.extract_paths("one", opaque=("put",))


def test_which_arguments_are_outputs(tmp_path):
    """A write behind &p[i] or ?: is one through p, so p is an output, and a function that should not write there is refused."""
    params = "REAL *a, REAL *b, REAL *c, REAL s"
    f = CFile(source(tmp_path, text("double", {"one": "put(&a[0], s);", "second": "b[0] = c[0] = 1; put(s > 0 ? b : &c[0], s);", "third": "a[0] = at(s > 0 ? b : &c[0]);"}, params, "")))
    assert [sorted(f._may_store(fn)) for fn in ("one", "second", "third")] == [["a"], ["b", "c"], ["a"]]
    for fn, wanted, missing in (("one", "a", "b"), ("second", ["b", "c"], "b")):
        assert f.extract_paths(fn, {}, list(wanted))["outputs"]
        with pytest.raises(Refused, match="not expected as output"):
            f.extract_paths(fn, {}, [missing])


# planted misreadings ------------------------------------------------------------------------------------------------
AT = "return Ref(ref.store, ref.const, (1,), (ref.at or 0) + i)"
CHOICE = "ref = self._pointer(self._chosen(node, env), env)"
MISREAD = {  # name: (text now, planted text, forms that show it)
    "always the first element": (AT, AT.replace("(ref.at or 0) + i", "0"), ["two elements", "of a const array", "of a local pointer", "an index that is computed"]),
    "the element before": (AT, AT.replace("+ i)", "+ max(i - 1, 0))"), ["two elements", "with the whole array, its last element", "all elements"]),
    "the element of an element from the start": (AT, AT.replace("(ref.at or 0) + i", "i"), ["of an element"]),
    "the place is not used": ("i += base.at or 0", "i += 0", ["two elements", "the same element twice", "in an expression"]),
    "the place is lost in a local pointer": ("ref.sizes, ref.at\n", "ref.sizes, None\n", ["into a local pointer"]),
    "the place is lost at the call": ("out.append(Ref(ref.store, ref.const, ref.sizes, ref.at))", "out.append(Ref(ref.store, ref.const, ref.sizes))",
                                      ["two elements", "into two calls"]),
    "the element is a copy": (AT, "copy_ = type(ref.store)(None, ref.store.root, None, False, ref.store.element)\n                copy_.update(ref.store)\n"
                              "                return Ref(copy_, ref.const, (1,), (ref.at or 0) + i)", ["read and written", "with the whole array, the element that is read"]),
    "the other arm": (CHOICE, "arm = self._chosen(node, env)\n            ref = self._pointer(node.iffalse if arm is node.iftrue else node.iftrue, env)",
                      ["a chosen input", "a chosen output", "chosen numbers", "chosen in a condition"]),
    "always the first arm": (CHOICE, "self._chosen(node, env)\n            ref = self._pointer(node.iftrue, env)", ["a chosen input", "chosen elements", "two choices"]),
}


def with_every_output(wrong, right):
    """The result of a wrong reader with the outputs of the right one, so that an element it does not write is compared too."""
    return {**wrong, "outputs": right["outputs"]}


@pytest.mark.parametrize("fault", list(MISREAD))
def test_a_planted_misreading_is_caught_by_the_compiled_code(tmp_path, fault):
    now, wrong, forms = MISREAD[fault]
    bodies = {f"one{k}": FORMS[form][0] for k, form in enumerate(forms)}
    path = source(tmp_path, text("double", bodies))
    reader = changed_reader(now, wrong)
    right, planted, results, seen = CFile(path), reader.CFile(path), {}, set()
    for fn in bodies:
        good = right.extract_paths(fn)
        try:
            results[fn] = planted.table, with_every_output(planted.extract_paths(fn), good)
            if results[fn][1]["out_names"] != good["out_names"]:
                seen.add(fn)                                                       # it says that another element is written
        except reader.Refused:
            seen.add(fn)
    bad, _ = disagreements(tmp_path, right, results, 150) if results else ([], {})
    seen |= {fn for fn in results if any(line.startswith((fn + " ", fn + ":")) for line in bad)}
    assert seen == set(bodies)
    assert bad or fault == "the place is lost at the call"


@pytest.mark.parametrize("now, wrong, forms", [
    ("if ref.at is not None and i > 0:", "if False:", ["the next element", "one element where three are used"]),
    ("return Ref(ref.store, any(const for _, const in arms), ref.sizes, ref.at)", "return ref",
     ["a const arm that is never taken"]),
    (AT, AT.replace("ref.const", "False"), ["an element of a const array that is written"]),
    ("if any(to != arms[0][0] for to, _ in arms):", "if False:", ["an arm of the wrong type that is never taken"]),
], ids=["the next element", "const of the other arm", "const of the array", "types of the arms"])
def test_a_reader_without_a_check_does_not_give_that_refusal(tmp_path, now, wrong, forms):
    """Planted: the text of the refusal comes from the check that is taken out."""
    reader = changed_reader(now, wrong)
    for form in forms:
        body, others, message = REFUSED[form]
        path = source(tmp_path, (HEAD + f"{others}\nvoid one({PARAMS}) {{ {START}{body} }}").replace("REAL", "double").replace("OTHER", "float"))
        try:
            reader.CFile(path).extract_paths("one")
        except reader.Refused as e:
            assert message not in str(e)


def test_planted_the_outputs_do_not_follow_an_element(tmp_path):
    """The analysis of which parameters are written must follow &p[i] and both arms of ?:."""
    path = source(tmp_path, text("double", {"one": "put(&a[0], s);", "second": "put(s > 0 ? b : c, s);"}, "REAL *a, REAL *b, REAL *c, REAL s", ""))
    for old, new, fn, missed in (("            self.passed.append((at.name, callee, k))\n            if element:",
                                  "            if not element:\n                self.passed.append((at.name, callee, k))\n            if element:", "one", "a"),
                                 ("            self.argument(a.iffalse, callee, k)\n", "", "second", "c")):
        assert missed in CFile(path)._may_store(fn)
        assert missed not in changed_reader(old, new).CFile(path)._may_store(fn)
