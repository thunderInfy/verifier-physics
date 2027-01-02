"""How many elements a pointer parameter has when it goes on to an opaque function (hllc/PROPERTIES.md, "How many elements a
pointer parameter has at a cut call"). What is read is joined again and compared with the compiled C and with the function
read whole; everything else is refused.
uv run --with pycparser python -m pytest -q research/code-audit/test_pointer_length.py"""
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
pytest.importorskip("pycparser")

import pieces  # noqa: E402
from creader import CFile, Refused  # noqa: E402
from test_constructs import changed_reader, disagreements, on, source  # noqa: E402

UNKNOWN = "how many elements {} has for the opaque est is not known"
F = "double x, double y, double *s, double *f"
THREE = "static void est(double x, double *w) { w[0] = x; w[2] = 2.0 * x; w[1] = w[0] - w[2] * x; }"
USE = "est(x, s); if (s[1] > y) f[0] = s[0]; else f[0] = s[2] - y;"


def cut(folder, text, fixed=None, scratch=(), reader=CFile):
    f = reader(source(folder, text))
    f.scratch = {"f": frozenset(scratch)}
    return f, f.extract_paths("f", fixed or {}, None, ("est",))


def joined(f, r, outputs=None):
    return pieces.compose(f.table, r, pieces.read_pieces(f, r, outputs or {}))


def argument(r, name, path=0, call=0):
    [a] = [a for a in r["paths"][path].calls[call].arguments if a.name == name]
    return a


# name: (C text, fixed, elements of s, length of w at the (first) call)
READ = {
    "written and read": (on(F, USE, THREE), {}, 3, 3),
    "one number": (on(F, "est(x, s); f[0] = *s * y;", "static void est(double x, double *w) { *w = x + 1.0; }"), {}, 1, 1),
    "read only, const": (on("double x, const double *s, double *f", "double a; est(s, &a); f[0] = a * x;",
                            "static void est(const double *w, double *a) { *a = w[0] - w[3]; }"), {}, 4, 4),
    "read only, without const": (on(F, "double a; est(s, &a); f[0] = a * x; s[0] = y;",
                                    "static void est(double *w, double *a) { *a = w[0] - w[3]; }"), {}, 4, 4),
    "index from a fixed int": (on("double x, double *s, int d, double *f", "est(x, s, d); f[0] = s[1 + d];",
                                  "static void est(double x, double *w, int k) { w[1 + k] = x; }"), {"d": 1}, 3, 3),
    "index from a comparison": (on(F, "est(x, s); f[0] = s[0] + s[1];", "static void est(double x, double *w)"
                                   " { int k = x > 1.0; w[k] = x; w[1 - k] = 3.0; }"), {}, 2, 2),
    "in a function that the callee calls": (on(F, USE, "static void deep(double x, double *v) { v[0] = x; v[1] = x * x; v[2] = 1.0; }\n"
                                               "static void est(double x, double *w) { deep(x, w); w[1] = w[1] - x; }"), {}, 3, 3),
    "one element handed on by the callee": (on(F, "est(x, s); f[0] = s[2];", "static void deep(double x, double *v) { *v = x; }\n"
                                               "static void est(double x, double *w) { deep(x, &w[2]); }"), {}, 3, 3),
    "through a function between": (on(F, "mid(x, s); f[0] = s[1] - y;", THREE + "\nstatic void mid(double x, double *m) { est(x, m); }"),
                                   {}, 3, 3),
    "a declared length in the callee only": (on(F, USE, THREE.replace("*w)", "w[3])")), {}, 3, 3),
    "the callee reads first": (on(F, "s[0] = y; est(x, s); f[0] = s[0];", "static void est(double x, double *w) { w[0] = w[0] + w[1] * x; }"),
                               {}, 2, 2),
    "an element between that nobody reaches": (on(F, "s[1] = y; est(x, s); f[0] = s[1] + s[0];",
                                                  "static void est(double x, double *w) { w[0] = x; w[2] = 1.0; }"), {}, 3, 3),
    "the caller reads past what the callee reaches": (on(F, "est(x, s); f[0] = s[3] + s[0];", THREE), {}, 4, 3),
    "one branch writes": (on(F, "est(x, s); f[0] = s[1] + s[0];",
                             "static void est(double x, double *w) { w[0] = x; if (x > 1.0) w[1] = x * x; }"), {}, 2, 2),
    "never reached": (on(F, "est(x, s); f[0] = x; s[0] = y;", "static double no(const double *v) { return 1.0; }\n"
                         "static void est(double x, double *w) { double a = no(w); }"), {}, 1, 0),
    "twice, with other ints": (on("double x, double *s, double *f", "est(x, s, 0); est(s[0], s, 1); f[0] = s[2] + s[0];",
                                  "static void est(double x, double *w, int k) { w[2 * k] = x + 1.0; }"), {}, 3, 1),
}
NO_JOIN = {  # refused by the piece read alone or by the join, as with a known length
    "one branch writes": "est never sets w[1]",
    "never reached": "est never writes to w, which is not const",
}
# elements that the callee may write and never does: the join lists them as outputs with their own old value, as with a known length
MORE = {"the callee reads first": {"s[1]"}, "index from a fixed int": {"s[0]", "s[1]"}, "one element handed on by the callee": {"s[0]", "s[1]"},
        "twice, with other ints": {"s[1]"}}


@pytest.mark.parametrize("name", READ)
def test_what_is_read_is_what_the_compiled_code_does(tmp_path, name):
    text, fixed, elements, length = READ[name]
    f, r = cut(tmp_path, text, fixed)
    a = argument(r, "w")
    assert r["elements"]["s"] == elements
    assert list(a.before) == [f"w[{i}]" for i in range(length)] and (not a.after or list(a.after) == list(a.before))
    if name in NO_JOIN:
        with pytest.raises(Refused) as e:
            joined(f, r)
        assert NO_JOIN[name] in str(e.value)
        return
    whole = joined(f, r, {"est": ["a"]} if name == "read only, without const" else None)
    bad, used = disagreements(tmp_path, f, {"f": (f.table, whole)})
    assert bad == [] and used["f"] > 100
    plain = f.extract_paths("f", fixed)
    assert plain["elements"]["s"] == elements
    if name in MORE:
        assert set(whole["out_names"]) - set(plain["out_names"]) == MORE[name]
    else:
        assert pieces.differences(whole, plain) == []


# not compared below: two calls that reach different lengths; and an entry function that sets s[0] only, which is refused for an array
# of 4 that is not const ("never sets s[1]"), an older rule about the outputs of a function that has nothing to do with the call
LENGTH_MATTERS = {"twice, with other ints", "read only, without const"}


@pytest.mark.parametrize("name", [n for n, x in READ.items() if x[3] and n not in LENGTH_MATTERS])
def test_the_call_is_recorded_as_with_that_length_declared(tmp_path, name):
    """The rule finds a length and does nothing else: with that length declared, the record of the call is the same. Without an
    element that lies between, a reader of the record that takes the callee at another int would miss it."""
    text, fixed, _, length = READ[name]
    got = []
    for t in (text, text.replace("double *s", f"double s[{length}]", 1)):
        if name == "the caller reads past what the callee reaches":
            t = t.replace("s[3] + ", "")
        f, r = cut(tmp_path, t, fixed)
        say = lambda x: None if x is None else pieces.text(f.table, x)  # noqa: B023, E731
        got.append([(a.name, {k: say(x) for k, x in a.before.items()}, {k: say(x) for k, x in a.after.items()})
                    for p in r["paths"] for c in p.calls for a in c.arguments] + [r["inputs"], r["out_names"], r["elements"]])
    assert got[0] == got[1]


BOTH = {"est": ({"d": 0}, {"d": 1})}        # what mapping.load sets


def at(tmp_path, d, length, callee, directions):
    """f at this d, which hands q and d on to est."""
    f = CFile(source(tmp_path, on(f"const double {length}, int d, double *f", "double a; est(q, d, &a); f[0] = a;",
                                  "static void est(const double *q, int d, double *a) { " + callee + " }")))
    f.directions = directions
    return f, f.extract_paths("f", {"d": d}, None, ("est",))


# the element of one direction, with the density first and the pressure last, or the pressure before the velocities
@pytest.mark.parametrize("length, callee, directions, missing", [
    ("*q", "q[0] + q[1 + d] * q[3]", {}, set()), ("q[4]", "q[0] + q[1 + d] * q[3]", {}, set()),
    ("*q", "q[0] + q[2 + d] * q[1]", {}, {"q[3]"}), ("q[4]", "q[0] + q[2 + d] * q[1]", {}, set()),
    ("*q", "q[0] + q[2 + d] * q[1]", BOTH, set()), ("*q", "q[0] + q[2 + d] * q[1]", {"deep": BOTH["est"]}, {"q[3]"}),
], ids=["pressure last", "pressure last, with a length", "velocities last", "velocities last, with a length", "velocities last, both directions",
        "velocities last, both directions of another function"])
def test_the_callee_taken_at_the_other_int(tmp_path, length, callee, directions, missing):
    """A control of the joining step puts the callee at d = 1 in the place of the one at d = 0, and needs its inputs in the record
    of the call. What lies between is there. What lies past the length is there if the length is declared or if both directions are
    known from a mapping."""
    f, r = at(tmp_path, 0, length, f"*a = {callee};", directions)
    other = f.extract_paths("est", {"d": 1})
    assert set(other["names"]) - set(argument(r, "q").before) == missing


@pytest.mark.parametrize("d", [0, 1])
def test_both_directions_give_one_length_and_it_is_as_declared(tmp_path, d):
    """The record of the call is that of the same file with the longer length declared, and so is the assumption on the caller's memory."""
    got = []
    for length, directions in (("*q", BOTH), ("q[4]", {})):
        f, r = at(tmp_path, d, length, "*a = q[0] + q[2 + d] * q[1];", directions)
        whole = joined(f, r)
        bad, used = disagreements(tmp_path, f, {"f": (f.table, whole)})
        assert bad == [] and used["f"] > 100
        got.append([{k: pieces.text(f.table, x) for k, x in argument(r, "q").before.items()}, r["inputs"], r["elements"],
                    [pieces.text(f.table, x) for p in whole["paths"] for x in p.out]])
    assert got[0] == got[1] and len(got[0][0]) == got[0][2]["q"] == 4


def test_a_written_parameter_gets_no_element_that_the_caller_may_use_unset(tmp_path):
    """The longer length is that of a declared one on the output side too: what the piece does not set at this direction is not set."""
    text = on("double x, double *s, int d, double *f", "est(x, s, d); f[0] = s[{}];", "static void est(double x, double *w, int d) {{ w[0] = x; w[1 + d] = x * x; }}")
    for index, said in ((1, None), (2, "est#1.w[2] is used but not set")):
        for length in ("*s", "s[3]"):
            f = CFile(source(tmp_path, text.replace("{}", str(index)).replace("{{", "{").replace("}}", "}").replace("*s,", f"{length},", 1)))
            f.scratch, f.directions = {"f": frozenset("s")}, BOTH
            r = f.extract_paths("f", {"d": 0}, None, ("est",))
            assert list(argument(r, "w").after) == ["w[0]", "w[1]", "w[2]"]
            if said is None:
                bad, used = disagreements(tmp_path, f, {"f": (f.table, joined(f, r))})
                assert bad == [] and used["f"] > 100
            else:
                with pytest.raises(Refused) as e:
                    joined(f, r)
                assert said in str(e.value)


def test_a_direction_that_cannot_be_read_alone(tmp_path):
    """The other one counts for nothing, this one is refused."""
    callee = "if (d == 1) *a = q[(int)q[0]]; else *a = q[1];"
    f, r = at(tmp_path, 0, "*q", callee, BOTH)
    assert r["elements"]["q"] == 2
    with pytest.raises(Refused) as e:
        at(tmp_path, 1, "*q", callee, BOTH)
    assert UNKNOWN.format("q") in str(e.value)


@pytest.mark.parametrize("length", ["*s", "s[2]"])
def test_an_element_that_is_only_read_beside_one_that_is_written(tmp_path, length):
    """The join lists it as an output with its own old value: so it is with a known length too."""
    f, r = cut(tmp_path, on(F.replace("*s", length), "s[0] = y; est(x, s); f[0] = s[0];", EST + "{ w[0] = w[0] + w[1] * x; }"))
    whole = joined(f, r)
    [path] = whole["paths"]
    assert sorted(whole["out_names"]) == ["f[0]", "s[0]", "s[1]"]
    assert pieces.text(f.table, path.out[whole["out_names"].index("s[1]")]) == "s[1]"


EST = "static void est(double x, double *w) "
DEEP = "static void deep(double x, double *v) { v[0] = x; }\n"
# name: (C text, fixed)
REFUSED = {
    "no body": (on(F, USE, "void est(double x, double *w);"), {}),
    "no body further down": (on(F, USE, "void deep(double x, double *v);\n" + EST + "{ w[0] = x; deep(x, w); }"), {}),
    "index from an int that is not bounded": (on(F, USE, EST + "{ int k = (int)x; w[k] = x; }"), {}),
    "index from a double parameter": (on(F, USE, EST + "{ w[x] = x; }"), {}),
    "loop, constant bounds": (on(F, USE, EST + "{ for (int i = 0; i < 3; i++) w[i] = x; }"), {}),
    "loop, bound is a parameter": (on("double x, double *s, int n, double *f", "est(x, s, n); f[0] = s[0];",
                                      "static void est(double x, double *w, int n) { for (int i = 0; i < n; i++) w[i] = x; }"), {"n": 3}),
    "while": (on(F, USE, EST + "{ int i = 0; while (i < 3) { w[i] = x; i = i + 1; } }"), {}),
    "s + 1 handed on": (on(F, USE, DEEP + EST + "{ w[0] = x; deep(x, w + 1); }"), {}),
    "*(s + k)": (on(F, USE, EST + "{ *(w + 1) = x; }"), {}),
    "pointer moved": (on(F, USE, EST + "{ w += 1; w[0] = x; }"), {}),
    "negative index": (on(F, USE, EST + "{ w[-1] = x; }"), {}),
    "negative index from a fixed int": (on("double x, double *s, int d, double *f", "est(x, s, d); f[0] = s[0];",
                                           "static void est(double x, double *w, int k) { w[k - 2] = x; }"), {"d": 1}),
    "past the declared length": (on(F, USE, "static void est(double x, double w[3]) { w[0] = x; w[1] = x; w[2] = x; w[3] = x; }"), {}),
    "past the declared length further down": (on(F, USE, "static void deep(double x, double v[2]) { v[2] = x; }\n" + EST + "{ deep(x, w); }"), {}),
    "recursion": (on(F, USE, EST + "{ w[0] = x; if (x > 1.0) est(x - 1.0, w); }"), {}),
    "cast": (on(F, USE, EST + "{ double *q = (double *)w; q[0] = x; }"), {}),
    "compared": (on(F, USE, EST + "{ if (w) w[0] = x; }"), {}),
    "stored": (on(F, USE, "static double *kept;\n" + EST + "{ kept = w; w[0] = x; }"), {}),
    "returned": (on(F, USE, "static double *back(double *v) { return v; }\n" + EST + "{ double *q = back(w); q[0] = x; }"), {}),
}


@pytest.mark.parametrize("name", REFUSED)
def test_everything_else_is_refused(tmp_path, name):
    text, fixed = REFUSED[name]
    with pytest.raises(Refused) as e:
        cut(tmp_path, text, fixed)
    print(name, e.value)
    assert UNKNOWN.format("s") in str(e.value) or name == "stored" and "could write to the global kept" in str(e.value)


def test_an_int_of_the_entry_function_without_a_value(tmp_path):
    text = on("double x, double *s, int d, double *f", "est(x, s, d); f[0] = s[0];",
              "static void est(double x, double *w, int k) { w[k] = x; }")
    with pytest.raises(Refused, match="needs a fixed value"):
        cut(tmp_path, text)


def test_the_same_pointer_twice(tmp_path):
    """Refused as with a known length if the callee writes there. Two that are only read are no harm."""
    two = "static void est(double x, double *v, double *w) { v[0] = x; w[0] = v[0] + w[1]; }"
    with pytest.raises(Refused, match="passed twice"):
        cut(tmp_path, on(F, "est(x, s, s); f[0] = s[0];", two))
    f, r = cut(tmp_path, on("const double *s, double *f", "double a; est(s, s, &a); f[0] = a;",
                            "static void est(const double *v, const double *w, double *a) { *a = v[0] - w[2]; }"))
    bad, used = disagreements(tmp_path, f, {"f": (f.table, joined(f, r))})
    assert bad == [] and used["f"] > 100 and r["elements"] == {"s": 3, "f": 1}


def test_two_parameters_that_may_be_one_array_are_listed(tmp_path):
    """The assumption that they are apart does not depend on a length: the same pairs with and without one."""
    got = []
    for t in (on(F, USE, THREE), on(F.replace("*s", "s[3]"), USE, THREE)):
        got.append({frozenset(x["apart"]) for x in cut(tmp_path, t)[1]["assumes"]})
    assert got[0] == got[1] == {frozenset("sf")}


# an element that has no value: s is scratch, so nothing may use what was there before the call
@pytest.mark.parametrize("length", ["*s", "s[4]"])
@pytest.mark.parametrize("body, callee, said", [
    ("est(x, s); f[0] = s[3];", THREE, "value read before it is set"),
    ("est(x, s); f[0] = s[0];", EST + "{ w[0] = w[0] + x; }", "the piece reads w[0], which is not given"),
    ("double a; est(s, &a); f[0] = a;", "static void est(const double *w, double *a) { *a = w[1]; }", "is passed to the opaque est before it is set"),
], ids=["the caller reads past what is written", "the callee reads first", "the callee only reads"])
def test_an_element_without_a_value(tmp_path, length, body, callee, said):
    """Refused with and without a length. With s[4] the callee might set s[3], so there only the join can tell."""
    with pytest.raises(Refused) as e:
        f, r = cut(tmp_path, on(F.replace("*s", length), body if "double a" not in body else "s[0] = x; " + body, callee), scratch=["s"])
        joined(f, r)
    if length == "s[4]" and callee == THREE:
        said = "est#1.w[3] is used but not set"
    assert said in str(e.value)


@pytest.mark.parametrize("length", ["*s", "s[2]"])
def test_an_element_written_on_one_branch_keeps_the_value_from_before(tmp_path, length):
    """w is scratch of the callee, so the piece may leave w[1] alone. The join puts the old value there, or refuses if there is none."""
    def read(before):
        f = CFile(source(tmp_path, on(F.replace("*s", length), before + "est(x, s, f); f[1] = s[1];",
                                      "static void est(double x, double *w, double *g) { g[0] = x; w[0] = x; if (x > 1.0) w[1] = x * x; }")))
        f.scratch = {"f": frozenset("s"), "est": frozenset("w")}
        r = f.extract_paths("f", {}, None, ("est",))
        cut_pieces = pieces.read_pieces(f, r, {})
        return f, r, pieces.not_set(f.table, r, cut_pieces), cut_pieces

    f, r, why, parts = read("s[1] = y; ")
    a = argument(r, "w")
    assert why == "" and [pieces.text(f.table, a.before["w[1]"]), a.before["w[0]"]] == ["y", None]
    whole = pieces.compose(f.table, r, parts)
    bad, used = disagreements(tmp_path, f, {"f": (f.table, {**whole, "outputs": ["f"], "names": ["x", "y"]})})
    assert bad == [] and used["f"] > 100
    f, r, why, parts = read("")
    assert "may not be set" in why
    with pytest.raises(Refused, match="is used but not set"):
        pieces.compose(f.table, r, parts)


# planted faults in the rule: (text of the reader, planted text, C text, what shows it)
@pytest.mark.parametrize("old, new, name", [
    ("max(reached, default=-1) + 1", "max(reached, default=-1)", "written and read"),
    ("max(reached, default=-1) + 1", "len(reached)", "an element between that nobody reaches"),
    ("args[k].store.read | args[k].store.written for", "args[k].store.read for", "written and read"),
    ("args[k].store.read | args[k].store.written for", "args[k].store.written for", "read only, const"),
    ("other.extract_paths(name, fixed, without_return=True)", "other.extract_paths(name, dict.fromkeys(fixed, 0), without_return=True)",
     "index from a fixed int"),
], ids=["one too few", "elements counted, not the last index", "what is written is forgotten", "what is read is forgotten", "other ints"])
def test_a_planted_fault_is_caught(tmp_path, old, new, name):
    """By the join with the pieces read alone, or by the compiled code: never silently."""
    text, fixed, *_ = READ[name]
    reader = changed_reader(old, new).CFile
    try:
        f, r = cut(tmp_path, text, fixed, reader=reader)
        whole = joined(f, r)
        bad, _ = disagreements(tmp_path, f, {"f": (f.table, whole)}, 100)
    except Exception as e:  # the changed reader has a Refused of its own
        print(type(e).__name__, e)
        return
    assert bad
