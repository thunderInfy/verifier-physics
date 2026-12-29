"""Tests of the branch reader. uv run --with pycparser python -m pytest -q research/code-audit/test_branches.py"""
import dataclasses
import json
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
pytest.importorskip("pycparser")

import branches  # noqa: E402
import surfaces  # noqa: E402
from algebra import Ring  # noqa: E402
from creader import CFile, Comparison, Refused, Table  # noqa: E402
from evaluate import root  # noqa: E402

EXAMPLES = os.path.join(HERE, "examples")
with open(os.path.join(EXAMPLES, "branches.json")) as f:
    CASES = {c["file"]: c for c in json.load(f)}
with open(os.path.join(EXAMPLES, "branch_plants.json")) as f:
    PLANTS = json.load(f)
SAMPLES = 600
HEAD = """#include <math.h>
typedef struct { double x; double y; } given;
typedef struct { double f; } result;
"""


@pytest.fixture(scope="module")
def results():
    with ProcessPoolExecutor(2) as pool:
        planted = pool.map(branches.run_plant, [(EXAMPLES, CASES[p["file"]], p, SAMPLES) for p in PLANTS])
        rows = pool.map(branches.run_case, [(EXAMPLES, c, SAMPLES) for c in CASES.values()])
        return {r["file"]: r for r in rows}, {p["name"]: p for p in planted}


def paths_of(tmp_path, body, before="", name="f"):
    source = tmp_path / "t.c"
    source.write_text(HEAD + before + "void f(const given *a, result *o)\n{\n" + body + "\n}\n")
    f = CFile(str(source))
    return f, f.extract_paths(name)["paths"]


# the examples ------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("file, paths, hit", [("burgers_flux.c", 5, 5), ("burgers_state.c", 5, 5), ("shallow_hll.c", 3, 3),
                                              ("advection_minmod.c", 12, 6), ("donor_cell.c", 7, 7)])
def test_paths_agree_with_the_compiled_code(results, file, paths, hit):
    r = results[0][file]
    assert r["bad"] == [] and r["counts checked"] > 0
    assert len(r["per path"]) == paths and sum(n > 0 for n in r["per path"]) == hit
    assert sum(r["per path"]) + r["skipped"] == r["inputs"]
    assert all(x["impossible"] for x in r["not hit"])  # every path and tie without input is shown impossible


def test_extract_still_refuses_branches():
    for c in CASES.values():
        with pytest.raises(Refused, match="line"):
            CFile(os.path.join(EXAMPLES, c["file"])).extract(c["function"])


def test_a_branch_free_function_is_one_path():
    f = CFile(os.path.join(EXAMPLES, "shallow.c"))
    with open(os.path.join(EXAMPLES, "shallow.json")) as g:
        name = json.load(g)["flux"]
    one, = f.extract_paths(name)["paths"]
    assert one.conditions == [] and one.out == f.extract(name)["out"]


def test_where_paths_meet(results):
    def verdicts(file):
        return {tuple(m["paths"]): m for m in results[0][file]["meet"]}

    for file in ("burgers_flux.c", "shallow_hll.c", "advection_minmod.c"):
        assert {m["verdict"] for m in verdicts(file).values()} <= {"VERIFIED", "DO NOT MEET"}
    v = verdicts("burgers_state.c")
    assert [k for k, m in v.items() if m["verdict"] == "REFUTED"] == [(1, 2)]
    w = v[1, 2]["witness"]
    l, r = (Fraction(w["state"][x]) for x in ("l.u", "r.u"))
    assert l == -r and l > r and Fraction(w["jump"]) == l - r  # the shock stands still
    assert w["compiled"] == [[float(r)], [float(l)]]
    v = verdicts("donor_cell.c")
    assert {k for k, m in v.items() if m["verdict"] == "REFUTED"} == {
        (1, 4), (1, 5), (1, 6), (1, 7), (2, 4), (2, 7), (4, 5), (5, 7)}
    assert {m["verdict"] for m in v.values()} == {"VERIFIED", "REFUTED"}


def meetings(tmp_path, body):
    f, paths = paths_of(tmp_path, body)
    names = ["a.x", "a.y"]
    return branches.meet(f, "f", f.table, paths, names, {}, branches.make_inputs(f.table, paths, names, {}, 200))


@pytest.mark.parametrize("body", [
    # equal at every real y, but the algebra has no rule for the square of a square root of a square
    "if (a->x > 0.0) o->f = sqrt(a->y * a->y + 2.0 * fabs(a->y) + 1.0); else o->f = fabs(a->y) + 1.0;",
    # a jump of 1e-9: real, but below the size the search reports
    "if (a->x > 0.0) o->f = a->y; else o->f = a->y + 1e-9;",
])
def test_unknown_when_neither_is_shown(tmp_path, body):
    row, = meetings(tmp_path, body)
    assert row["verdict"] == "UNKNOWN" and row["why"]


def test_a_jump_in_one_output_or_at_one_point_is_not_verified(tmp_path):
    row, = meetings(tmp_path, "if (a->x > a->y) o->f = a->x * a->y; else o->f = a->x;")
    assert row["verdict"] == "REFUTED"  # equal at x = y = 0 and 1 only
    row, = meetings(tmp_path, "if (a->x > a->y) o->f = a->x * a->y; else o->f = a->x * a->x;")
    assert row["verdict"] == "VERIFIED"


CANCELS = ("if (a->x * a->y / (a->x * a->x) > 0.0) { if (a->y > -1.0) o->f = a->x; else o->f = a->x + %s; }"
           " else o->f = 0.0;")


@pytest.mark.parametrize("jump, verdict", [("1e-9", "UNKNOWN"), ("1.0", "REFUTED")])
def test_a_divisor_that_cancels_to_a_negative_factor(tmp_path, jump, verdict):
    """The paths meet at every x < 0, y = -1. x*y/(x*x) > 0 was once read as y >= 0, which "proved" that they do not."""
    row = meetings(tmp_path, CANCELS % jump)[0]
    assert row["paths"] == (1, 2) and row["verdict"] == verdict
    if verdict == "REFUTED":
        w = row["witness"]
        assert Fraction(w["state"]["a.x"]) < 0 and Fraction(w["state"]["a.y"]) == -1 and w["jump"] == "1"
        assert "undefined there" not in w


@pytest.mark.parametrize("shared", ["(1.0 / a->x) > 0.0", "(sqrt(a->x - (a->y * a->y)) / a->x) > 0.0"])
def test_a_jump_where_a_shared_condition_is_undefined_is_not_a_witness(tmp_path, shared):
    """Among the tested states the outputs differ only at x = y = 0, where the shared condition divides by 0. The jump is
    real at small x > 0, but that state does not show it."""
    body = f"if ({shared}) {{ if (a->y > 0.0) o->f = fmax(1.0 - 100.0 * a->x, 0.0); else o->f = 0.0; }} else o->f = 0.0;"
    row = meetings(tmp_path, body)[0]
    assert row["paths"] == (1, 2) and row["verdict"] == "UNKNOWN"
    limit = row["jump at a limit"]
    assert limit["state"] == {"a.x": "0", "a.y": "0"} and limit["undefined there"] == [f"line 6: {shared}"]


def test_a_witness_names_a_later_condition_that_is_undefined_there(tmp_path):
    """Only path 1 evaluates y/x > 1. At x = 0 < y its value 1 is seen beside the state, not at it."""
    rows = meetings(tmp_path, "if (a->x > 0.0) { if ((a->y / a->x) > 1.0) o->f = 1.0; else o->f = 0.0; } else o->f = 0.0;")
    row, = (r for r in rows if r["paths"] == (1, 3))
    assert row["verdict"] == "REFUTED" and row["witness"]["state"]["a.x"] == "0"
    assert row["witness"]["undefined there"] == ["line 6: (a->y / a->x) > 1.0"]


# planted faults ----------------------------------------------------------------------------------------------------
COUNTS_ONLY = {"> read as >=, arms agree at the tie", "< read as <= in a called function, arms agree",
               "operands of && in the wrong order"}


@pytest.mark.parametrize("name", [p["name"] for p in PLANTS])
def test_planted_fault_is_caught(results, name):
    by = results[1][name]["caught by"]
    assert by == ["counts"] if name in COUNTS_ONLY else "values" in by


def path_test(file, change):
    c = CASES[file]
    signs = {**dict.fromkeys(c.get("positive", []), "pos"), **dict.fromkeys(c.get("nonneg", []), "nonneg")}
    f, r = branches.read(EXAMPLES, c)
    change(f.table, r["paths"])
    return branches.test_paths(f, c["function"], f.table, r["paths"], r["names"], signs, 200)["bad"]


def test_paths_that_overlap_or_leave_a_gap_are_caught():
    def flip(table, paths):
        c, taken = paths[0].conditions[-1]
        paths[0].conditions[-1] = (c, not taken)

    def forget(table, paths):
        paths[0] = dataclasses.replace(paths[0], conditions=paths[0].conditions[:-1])

    bad = path_test("burgers_flux.c", flip)
    assert any(b.startswith("0 paths") for b in bad) and any(b.startswith("2 paths") for b in bad)
    assert any(b.startswith("2 paths") for b in path_test("burgers_flux.c", forget))


def test_a_wrong_formula_on_an_impossible_path_is_missed():
    """No input runs it, so no test can see it. This is a limit, not a success."""
    def spoil(table, paths):
        paths[1] = dataclasses.replace(paths[1], out=[table.num(7)])

    assert path_test("advection_minmod.c", spoil) == []


# reading -----------------------------------------------------------------------------------------------------------
def test_short_circuit_records_only_what_c_evaluates(tmp_path):
    _, paths = paths_of(tmp_path, "if (!(a->x == 0.0 || 1.0 / a->x > a->y)) o->f = 1.0; else o->f = 2.0;")
    assert [[(c.op, t) for c, t in p.conditions] for p in paths] == [
        [("==", True)], [("==", False), (">", True)], [("==", False), (">", False)]]
    assert [len(p.needs) for p in paths] == [0, 1, 1]


def test_only_the_taken_arm_is_evaluated(tmp_path):
    f, paths = paths_of(tmp_path, "o->f = a->x > 0.0 ? sqrt(a->x) : a->y / (a->x - 1.0);")
    assert [[k for k, _ in p.needs] for p in paths] == [["nonneg"], ["nonzero"]]


def test_scope_and_return_in_a_called_function(tmp_path):
    before = "static void g(const given *a, result *o)\n{\n  o->f = 1.0;\n  if (a->x > 0.0) { return; }\n  o->f = 2.0;\n}\n"
    source = "double t = 3.0; { double t = 4.0; t = 5.0; } { t = t + a->y; } result q; g(a, &q); o->f = q.f + t;"
    (tmp_path / "t.c").write_text(HEAD + before + "void f(const given *a, result *o)\n{\n" + source + "\n}\n")
    f = CFile(str(tmp_path / "t.c"))
    paths = f.extract_paths("f")["paths"]
    assert [branches.numbers(f.table, p.out, {"a.x": 0.0, "a.y": 10.0}, {}) for p in paths] == [[14.0], [15.0]]


def compare(tmp_path, body, before=""):
    f, paths = paths_of(tmp_path, body, before)
    r = branches.test_paths(f, "f", f.table, paths, ["a.x", "a.y"], {}, 300)
    return r, branches.not_hit(f.table, paths, {}, r)


@pytest.mark.parametrize("body", [
    "o->f = (a->x > 0.0 ? 1 : 2.5) / 2;",  # the integer arm becomes a double before the division
    "o->f = a->x > 0.0 ? a->y > 0.0 ? 1.0 : 2.0 : a->y > 1.0 ? 3.0 : 4.0;",
    "if (a->x > 0.0) if (a->y > 0.0) o->f = 1.0; else o->f = 2.0; else o->f = 3.0;",  # else goes with the nearest if
    "if (a->x > 0.0 || a->y > 0.0 && a->x > a->y) o->f = 1.0; else o->f = 2.0;",  # && binds tighter than ||
    "if (!(!(a->x < a->y)) || !(a->x != a->y)) o->f = 1.0; else o->f = 2.0;",
    "double t = a->x; if (a->x > 0.0) { double t = 2.0; t = t * a->y; o->f = t; } else { t = a->y; o->f = t; } o->f = o->f + t;",
    "double t = a->y; o->f = (a->x != 0.0 ? t / a->x : t) - (a->x >= 1.0 ? t : -t);",
    "if (-0.0 == a->x) o->f = 1.0; else o->f = a->x;",
])
def test_c_rules_against_the_compiler(tmp_path, body):
    r, missing = compare(tmp_path, body)
    assert r["bad"] == [] and all(x["impossible"] for x in missing)


@pytest.mark.parametrize("condition", ["2.0 > 1.0", "2.0 > 1.0 && a->x > 0.0"])
def test_a_condition_the_compiler_folds_gives_an_alarm(tmp_path, condition):
    r, _ = compare(tmp_path, f"if ({condition}) o->f = a->x; else o->f = a->y;")
    assert r["bad"] and all("branch counts" in b for b in r["bad"])


def test_inputs_that_meet_nan_or_inf_are_skipped_and_counted(tmp_path):
    r, _ = compare(tmp_path, "if (sqrt(a->x) > 1.0) o->f = 1.0 / a->y; else o->f = a->y;")
    assert r["skipped"] > 50 and sum(r["per path"]) + r["skipped"] == r["inputs"] and r["bad"] == []


def test_a_path_without_input_that_is_possible_is_not_called_impossible(tmp_path):
    r, missing = compare(tmp_path, "if (fmax(a->x, 1000.0) > 1000.0) o->f = 1.0; else o->f = 2.0;")
    assert r["per path"][0] == 0
    assert {"what": "path 1", "impossible": None} in missing


OK = "o->f = 1.0;"
REFUSED = [
    ("assignment as a condition", "double t; if (t = a->x) o->f = 1.0; else o->f = 2.0;", "line 6.*Assignment|line 6.*operator ="),
    ("assignment inside a comparison", "double t; if ((t = a->x) > 0.0) o->f = 1.0; else o->f = 2.0;", "line 6: operator ="),
    ("double as truth value", "if (a->x) o->f = 1.0; else o->f = 2.0;", "line 6: .*used as a condition"),
    ("negated double", "if (!a->x) o->f = 1.0; else o->f = 2.0;", "line 6: .*used as a condition"),
    ("double in &&", "if (a->x > 0.0 && a->y) o->f = 1.0; else o->f = 2.0;", "line 6: .*used as a condition"),
    ("constant condition", "if (1) o->f = 1.0; else o->f = 2.0;", "line 6: .*used as a condition"),
    ("call as a condition", "if (fabs(a->x)) o->f = 1.0; else o->f = 2.0;", "line 6: .*used as a condition"),
    ("call of an unknown function in a comparison", "if (exp(a->x) > 0.0) o->f = 1.0; else o->f = 2.0;", "line 6: call of exp"),
    ("comparison of integers", "if (1 < 2) o->f = 1.0; else o->f = 2.0;", "line 6: comparison of integers"),
    ("comparison as a number", "o->f = a->x > 0.0;", "line 6: operator >"),
    ("chained comparison", "if (0.0 < a->x < 1.0) o->f = 1.0; else o->f = 2.0;", "line 6: operator <"),
    ("?: between integers in arithmetic", "o->f = a->x * ((a->x > 0.0 ? 1 : 2) / 2);", "line 6: integer arithmetic"),
    ("integer flag from a double", "int s = a->x; o->f = 1.0;", "line 6: "),
    ("long double", "long double s = 1.0; o->f = 1.0;", "line 6: declaration of s"),
    ("array", "double s[2]; o->f = 1.0;", "line 6: declaration of s"),
    ("function pointer", "double (*s)(double) = sqrt; o->f = 1.0;", "line 6: declaration of s"),
    ("call through a pointer", "if (a->x > 0.0) (*o->g)(a); o->f = 1.0;", "line 6: call through a function pointer"),
    ("for", "for (;;) { o->f = 1.0; }", "line 6: statement of kind For"),
    ("while in a branch", "o->f = 1.0; if (a->x > 0.0) while (a->x > 0.0) o->f = 1.0;", "line 6: statement of kind While"),
    ("do", "do { o->f = 1.0; } while (a->x > 0.0);", "line 6: statement of kind DoWhile"),
    ("switch", "switch (1) { default: o->f = 1.0; }", "line 6: statement of kind Switch"),
    ("goto", "o->f = 1.0; if (a->x > 0.0) goto end; end: o->f = 2.0;", "line 6: statement of kind Goto"),
    ("empty statement", "o->f = 1.0; if (a->x > 0.0) ;", "line 6: statement of kind EmptyStatement"),
    ("compound assignment for integers in a branch", "o->f = 1.0; if (a->x > 0.0) o->f %= 2.0;", "line 6: assignment with %="),
    ("output unset on one path", "if (a->x > 0.0) o->f = 1.0;", r"never sets o->f \[path: line 6: a->x > 0.0 is false\]"),
    ("output unset on an impossible path", "if (a->x > 0.0) o->f = 1.0; if (a->x <= 0.0) o->f = 2.0;",
     r"never sets o->f \[path: line 6: a->x > 0.0 is false, line 6: a->x <= 0.0 is false\]"),
    ("local unset on one path", "double t; if (a->x > 0.0) t = 1.0; o->f = t;", r"line 6: value read before it is set \[path:.*false"),
    ("block variable used after its block", "if (a->x > 0.0) { double t = 1.0; } o->f = t;", "line 6: t is not a local double"),
    ("shadowing variable read in its own initial value", "double t = 1.0; { double t = t; o->f = t; }", "line 6: value read before it is set"),
    ("declared twice in a block", "{ double t = 1.0; double t = 2.0; o->f = t; }", "line 6: t is declared twice"),
    ("return with a value in a branch", "o->f = 1.0; if (a->x > 0.0) return 1.0;", "line 6: return with a value"),
    ("statement after return", "o->f = 1.0; return; o->f = 2.0;", "line 6: return before the end"),
    ("statement never reached", "o->f = 1.0; if (a->x > 0.0) { return; o->f = 2.0; }", "line 6: .*not reached on any path"),
    ("512 paths", OK + " if (a->x > 0.0) o->f = 2.0;" * 9, "f has 512 paths; the limit is 256"),
    ("too many paths to count", OK + " if (a->x > 0.0) o->f = 2.0;" * 14, "at least 4096 paths; the limit is 256"),
]


@pytest.mark.parametrize("body, message", [r[1:] for r in REFUSED], ids=[r[0] for r in REFUSED])
def test_refused(tmp_path, body, message):
    with pytest.raises(Refused, match=message):
        paths_of(tmp_path, body)


def test_256_paths_are_read(tmp_path):
    assert len(paths_of(tmp_path, OK + " if (a->x > 0.0) o->f = 2.0;" * 8)[1]) == 256


def test_a_branch_that_returns_a_value_in_a_called_function_is_a_path_of_the_caller(tmp_path):
    g = "static double g(const given *a) { if (a->x > 0.0) return 1.0; return 2.0; }\n"
    f, paths = paths_of(tmp_path, "o->f = g(a);", g)
    assert [f.table.nodes[p.out[0]] for p in paths] == [("num", 1), ("num", 2)]


# exact reasoning ---------------------------------------------------------------------------------------------------
SIGNS = {"x": "real", "y": "real", "h": "nonneg", "g": "pos"}


def true_at(ring, fact, point) -> bool:
    """A fact evaluated at exact numbers. ZeroDivisionError if it divides by an atom that is 0 there."""
    def atom(i):
        kind, *a = ring.atoms[i]
        return (point[a[0]] if kind == "var" else root(value(dict(a[0]))) if kind == "sqrt"
                else min(value(dict(side)) for side in a))

    def value(p):
        return sum((c * math.prod((atom(a) ** e for a, e in m), start=Fraction(1)) for m, c in p.items()), Fraction(0))

    v = value(fact[0])
    return {">": v > 0, ">=": v >= 0, "=": v == 0, "!=": v != 0}[fact[1]]


def random_nodes(rng, t, point, ops, steps=7):
    """Random nodes that are defined at the point. Any node that is not 0 there may be a divisor."""
    x, y, h = (t.var(v) for v in "xyh")
    nodes = [t.var(v) for v in SIGNS] + [t.num(0), t.num(1), t.add("*", x, x), t.add("*", x, y), t.add("*", x, h)]
    for _ in range(steps):
        op = rng.choice(ops)
        new = t.add(op, *(rng.choice(nodes) for _ in range(1 if op in ("fabs", "neg", "sqrt") else 2)))
        try:
            branches.exact(t, [new], point)
        except (ZeroDivisionError, branches.Irrational):
            continue
        nodes.append(new)
    return nodes


def outcome(t, l, r, point) -> str:
    x, y = branches.exact(t, [l, r], point)
    return "<" if x < y else "==" if x == y else ">"


def draw_point(rng):
    return {v: Fraction(rng.randint(0 if s != "real" else -3, 3) or (s == "pos")) for v, s in SIGNS.items()}


def test_infeasible_never_contradicts_a_real_point():
    """Facts read off at a random rational point hold together, so no contradiction may be found."""
    rng, divided = random.Random(5), 0
    for _ in range(1500):
        t, point = Table(), draw_point(rng)
        nodes = random_nodes(rng, t, point, ["+", "-", "*", "fmin", "fmax", "fabs", "neg", "sqrt", "/", "/", "/", "/"])
        ring, facts = Ring(SIGNS), []
        for _ in range(4):
            l, r = rng.choice(nodes), rng.choice(nodes)
            for closed in (False, True):
                f = surfaces.fact(ring, t, Comparison(outcome(t, l, r, point), l, r, 1, 1, ""), True, closed)
                if f:
                    facts.append(f)
                    divided += closed and not surfaces.defined(ring, t, [l, r])
        assert not surfaces.infeasible(ring, facts), (point, facts)
        for f in facts:
            assert true_at(ring, f, point), (point, f)
    assert divided > 300  # closed facts whose divisors were cleared


def test_closed_facts_hold_at_limits():
    """The outcome of a comparison just beside a point, as a closed fact, holds at the point, also where a side is
    undefined there. Along a line a side is piecewise rational in the step, with small coefficients, so the outcome at a
    step of 1e-60 is taken to be the outcome at all smaller steps."""
    rng, limits, step = random.Random(7), 0, Fraction(1, 10**60)
    for _ in range(1500):
        t, tie = Table(), draw_point(rng)
        move = {v: rng.randint(0 if s != "real" and tie[v] == 0 else -2, 2) for v, s in SIGNS.items()}
        beside = {v: tie[v] + step * move[v] for v in tie}
        nodes = random_nodes(rng, t, beside, ["+", "-", "*", "fmin", "fmax", "fabs", "neg", "/", "/", "/", "/"])
        ring, facts = Ring(SIGNS), []
        for _ in range(4):
            l, r = rng.choice(nodes), rng.choice(nodes)
            f = surfaces.fact(ring, t, Comparison(outcome(t, l, r, beside), l, r, 1, 1, ""), True, True)
            if f:
                facts.append(f)
                try:
                    branches.exact(t, [l, r], tie)
                except ZeroDivisionError:
                    limits += 1
        assert not surfaces.infeasible(ring, facts), (tie, move, facts)
        for f in facts:
            assert true_at(ring, f, tie), (tie, move, f)
    assert limits > 100  # facts about a comparison that is undefined at the tie


def test_vanishes_only_where_the_difference_is_zero():
    """Facts that hold at a point, mostly equations, never show that a difference is 0 if it is not 0 at the point."""
    rng, shown = random.Random(9), 0
    for _ in range(1500):
        t, point = Table(), draw_point(rng)
        nodes = random_nodes(rng, t, point, ["+", "-", "*", "fmin", "fmax", "neg", "/", "/"], 5)
        ring, facts = Ring(SIGNS), []
        for _ in range(12):
            l, r = rng.choice(nodes), rng.choice(nodes)
            op = outcome(t, l, r, point)
            if l != r and len(facts) < 3 and (op == "==" or rng.random() < 0.2):
                facts.append(surfaces.fact(ring, t, Comparison(op, l, r, 1, 1, ""), True))
        facts = [f for f in facts if f]
        l, r = rng.choice(nodes), rng.choice(nodes)
        try:
            d = ring.fadd(surfaces.value(ring, t, l), surfaces.value(ring, t, r), -1)[0]
        except surfaces.Unsupported:
            continue
        if d and surfaces.vanishes(ring, d, facts):
            assert outcome(t, l, r, point) == "==", (point, facts, d)
            shown += 1
    assert shown > 30


@pytest.mark.parametrize("top, bottom, sign, want", [
    ("xy", "xx", "real", "xy"),  # y/x > 0 gives x y >= 0, not y >= 0
    ("y", "x", "real", "xy"), ("y", "xx", "real", "y"), ("y", "x", "nonneg", "y"), ("xy", "xx", "nonneg", "y"),
])
def test_a_cleared_divisor_is_not_negative(top, bottom, sign, want):
    t, ring = Table(), Ring({"x": sign})

    def product(s):
        return t.var(s) if len(s) == 1 else t.add("*", t.var(s[0]), t.var(s[1]))

    c = Comparison(">", t.add("/", product(top), product(bottom)), t.num(0), 1, 1, "")
    assert surfaces.fact(ring, t, c, True, True) == (surfaces.value(ring, t, product(want))[0], ">=")


def test_no_closed_fact_through_a_kink_or_a_root():
    t, ring = Table(), Ring({})
    q = t.add("/", t.num(1), t.var("x"))
    for node in (t.add("fmin", q, t.num(1)), t.add("fabs", q), t.add("sqrt", q)):
        assert surfaces.fact(ring, t, Comparison(">", node, t.num(0), 1, 1, ""), True, True) is None


@pytest.mark.parametrize("facts, impossible", [
    ([("x", ">", "y"), ("y", ">", "z"), ("z", ">=", "x")], True),
    ([("x", ">=", "y"), ("y", ">=", "z"), ("z", ">=", "x")], False),
    ([("x", ">", "y"), ("x", "==", "y")], True),
    ([("h", "<", "0")], True), ([("h", "<=", "0")], False), ([("h", "!=", "0"), ("h", "<=", "0")], True),
])
def test_infeasible_on_known_cases(facts, impossible):
    t, ring = Table(), Ring({"h": "nonneg"})

    def node(s):
        return t.num(0) if s == "0" else t.var(s)

    got = surfaces.infeasible(ring, [surfaces.fact(ring, t, Comparison(op, node(a), node(b), 1, 1, ""), True)
                                     for a, op, b in facts])
    assert got == impossible
