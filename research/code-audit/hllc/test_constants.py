"""Decimals that are gamma as a machine number (PROPERTIES.md, the section with this name): which literals are read as another
number, which are not, and where the C keeps its own constant.

The tests with "judge" in their name run the whole judge, about a minute or two each: -k judge, -k "not judge".
"""
import os
import struct
import sys
from fractions import Fraction as Q

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import constants  # noqa: E402
import double  # noqa: E402
import mapping  # noqa: E402
import own_estimates as own  # noqa: E402
import reading  # noqa: E402
import stored  # noqa: E402
import test_judge as tj  # noqa: E402
from creader import CFile  # noqa: E402
from cvalues import doubles, exact_view, nearest  # noqa: E402
from pycparser import c_ast  # noqa: E402

sys.path[:] = before


class Read:
    """`return <body>` read with the numbers of g known, or none."""

    def __init__(self, tmp, body, g="5/3", kind="float", before=""):
        path = tmp / "c.c"
        path.write_text(f"#include <math.h>\n{before}\nvoid f({kind} x, {kind} *out) {{ out[0] = {body}; }}\n")
        self.file = CFile(str(path))
        self.file.known = constants.known(g) if g else ()
        r = self.file.extract_paths("f")
        self.table, (self.path,) = self.file.table, r["paths"]
        self.rows = list(self.file.literals.values())

    def numbers(self, roots=None):
        """The constants in the exact view of the result."""
        t = self.table
        return {t.nodes[i][1] for i in t.reach(exact_view(t, roots or self.path.out)) if t.nodes[i][0] == "num"}

    def rounded(self, **env):
        return doubles(self.table, self.path.out, env)[0]


def one(tmp, literal, g="5/3", **k):
    """(the number in the exact view, the rows of the record) for one literal."""
    r = Read(tmp, f"x * {literal}", g, **k)
    (x,) = r.numbers()
    return x, r.rows


# which decimals are read as another number -----------------------------------------------------------------------------
SAME = [  # literal, g, name, number
    ("1.66666666666666667f", "5/3", "g", "5/3"), ("1.6666666666666667f", "5/3", "g", "5/3"), ("1.666666666667f", "5/3", "g", "5/3"),
    ("1.6666666f", "5/3", "g", "5/3"), ("1.66666666666666667F", "5/3", "g", "5/3"), ("166.666666666667e-2f", "5/3", "g", "5/3"),
    ("1.6666666666666667", "5/3", "g", "5/3"), ("1.66666666666666667", "5/3", "g", "5/3"),
    ("0.66666667f", "5/3", "g-1", "2/3"), ("0.6666667f", "5/3", "g-1", "2/3"), ("0.66666666666666667", "5/3", "g-1", "2/3"),
    ("2.6666666667f", "5/3", "g+1", "8/3"), ("0.33333333f", "5/3", "(g-1)/2", "1/3"), ("1.3333333333f", "5/3", "(g+1)/2", "4/3"),
    ("1.40000001f", "7/5", "g", "7/5"), ("0.71428571f", "7/5", "1/g", "5/7"), ("0.142857143f", "7/5", "(g-1)/(2g)", "1/7"),
    ("0.85714286f", "7/5", "(g+1)/(2g)", "6/7"), ("0.16666667f", "7/5", "(g-1)/(g+1)", "1/6"), ("1.16666667f", "7/5", "2g/(g+1)", "7/6"),
    ("0.41666667f", "7/5", "1/(g+1)", "5/12"), ("0.83333333f", "7/5", "2/(g+1)", "5/6"),
]
OTHER = [  # literal, g, the row names it
    ("1.6666667f", "5/3", True), ("1.666667f", "5/3", True), ("1.66667f", "5/3", True), ("1.6667f", "5/3", True), ("1.67f", "5/3", True),
    ("1.666f", "5/3", True),
    ("1.666666666667", "5/3", True), ("1.666666666666667", "5/3", True), ("1.6666666f", "1.6666667", False),
    ("0.6667f", "5/3", True), ("0.66666667", "5/3", True), ("0.6666666666666667", "5/3", True), ("1.40000001", "7/5", False), ("1.6666666666666667f", "7/5", False),
    ("0.14285714f", "7/5", True), ("1.1666667f", "7/5", True),
    ("1.4f", "5/3", False), ("0.7f", "5/3", False), ("1.7f", "5/3", False), ("0.1f", "5/3", False), ("1e-20f", "5/3", False),
]
EQUAL = [  # the decimal is the number itself: nothing to read, nothing to say
    ("1.4f", "7/5"), ("1.4", "7/5"), ("1.40f", "7/5"), ("0.4f", "7/5"), ("0.2f", "7/5"), ("1.6666667f", "1.6666667"),
    ("1.666666666667f", "1.666666666667"), ("0.6f", "5/3"), ("2.5f", "5/3"), ("1.25", "5/3"),
]


def float_of(text):
    """The value that the C compiler stores, found without the code under test."""
    kind = "f" if text[-1] in "fF" else "d"
    return struct.unpack(kind, struct.pack(kind, float(text.rstrip("fF"))))[0]


@pytest.mark.parametrize("literal, g, name, number", SAME)
def test_read_as_the_number(tmp_path, literal, g, name, number):
    x, (row,) = one(tmp_path, literal, g)
    kind = "float" if literal[-1] in "fF" else "double"
    assert x == Q(number) and float_of(literal) == nearest(Q(number), kind)
    assert row == {"literal": literal, "type": kind, "read as": number, "which is": name, "used at": ["line 3"]}
    assert constants.note([row]) == [f"{literal} read as {number} ({name}), the same {kind}"]


@pytest.mark.parametrize("literal, g, named", OTHER)
def test_another_machine_number_stays_the_decimal(tmp_path, literal, g, named):
    x, rows = one(tmp_path, literal, g)
    kind = "float" if literal[-1] in "fF" else "double"
    assert x == Q(literal.rstrip("fF"))
    assert all(float_of(literal) != nearest(e, kind) for _, e in constants.known(g))
    assert len(rows) == named and constants.note(rows) == []
    for row in rows:
        assert row["read as"] == "the decimal" and "is not" in constants.shown(rows)[0] and "which is" not in row


@pytest.mark.parametrize("literal, g", EQUAL)
def test_a_decimal_that_is_the_number(tmp_path, literal, g):
    assert one(tmp_path, literal, g) == (Q(literal.rstrip("fF")), [])


@pytest.mark.parametrize("literal", ["1.66666666666666667f", "1.6666666666666667", "0.66666667f"])
def test_without_a_gamma_nothing_is_compared(tmp_path, literal):
    """The general audit has no mapping file."""
    assert one(tmp_path, literal, g=None) == (Q(literal.rstrip("f")), [])


@pytest.mark.parametrize("kind", ["float", "double"])
@pytest.mark.parametrize("g", ["5/3", "7/5", "1.1", "4/3"])
def test_one_unit_in_the_last_place_away(tmp_path, g, kind):
    """For each number of the list: decimals close to both ends of what rounds to it, inside and outside, and the two neighbours."""
    code, whole = ("f", "I") if kind == "float" else ("d", "Q")
    known, file = constants.known(g), Read(tmp_path, "x", g).file
    for name, e in known:
        c = nearest(e, kind)
        bits, = struct.unpack(whole, struct.pack(code, c))
        down, up = (Q(struct.unpack(code, struct.pack(whole, bits + k))[0]) for k in (-1, 1))
        half = (Q(c) - down) / 2, (up - Q(c)) / 2
        for k, (v, same) in enumerate(((Q(c) - half[0] * Q(999, 1000), True), (Q(c) + half[1] * Q(999, 1000), True),
                                       (Q(c) - half[0] * Q(1001, 1000), False), (Q(c) + half[1] * Q(1001, 1000), False), (down, False), (up, False))):
            text = f"{v.numerator * 10**80 // v.denominator:081d}"
            literal = f"{text[:-80] or 0}.{text[-80:]}" + "f" * (kind == "float")
            t = file.table
            (i,) = exact_view(t, [file._literal_value(c_ast.Constant(kind, literal))])
            x = t.nodes[i][1]
            first = next(y for _, y in known if nearest(y, kind) == c)
            assert x == (first if same else Q(literal.rstrip("f"))), (name, k, literal)


def test_the_type_is_that_of_the_literal(tmp_path):
    """A float literal in double arithmetic is compared as a float, and a double literal in float arithmetic as a double."""
    a = Read(tmp_path, "0.5 * (1.6666666666666667f - 1.0) * x", before="")
    assert a.numbers() == {Q(1, 2), Q(5, 3), Q(1)} and a.rows[0]["type"] == "float"
    c = struct.unpack("f", struct.pack("f", 5 / 3))[0]
    assert a.rounded(x=1.0) == nearest(Q(0.5 * (c - 1.0)), "float") != nearest(Q(1, 3), "float")   # C computes with its float
    b = Read(tmp_path, "x * 1.6666666666666667")
    assert b.numbers() == {Q(5, 3)} and b.rows[0]["type"] == "double"
    d = Read(tmp_path, "x * 1.666666666667")       # as a float it is 5/3, but it is a double
    assert d.numbers() == {Q("1.666666666667")} and "is not" in d.rows[0]


def test_a_double_literal_that_is_stored_in_a_float(tmp_path):
    """G holds the float nearest to 5/3, but the literal is a double, and not the one nearest to 5/3: it stays the decimal."""
    r = Read(tmp_path, "x * G", before="static const float G = 1.666666666667;")
    assert r.numbers() == {Q("1.666666666667")} and nearest(Q("1.666666666667"), "float") == nearest(Q(5, 3), "float")
    (row,) = r.rows
    assert row["type"] == "double" and row["is not"] == "g = 5/3" and "which is" not in row


@pytest.mark.parametrize("literal, g", [("1.6666666666666667f", "5/3"), ("1.6666667f", "1.6666667"), ("1.666666666667", "1.666666666667")])
def test_what_the_mapping_should_give(tmp_path, literal, g):
    """The examples of MAPPING.md, "`g`": with this g the literal is read as g, and nothing is said against it."""
    x, rows = one(tmp_path, literal, g)
    assert x == Q(g) and not [r for r in rows if "is not" in r]


def test_the_same_text_with_and_without_f(tmp_path):
    r = Read(tmp_path, "x * 1.666666666667f + 1.666666666667")
    assert r.numbers() == {Q(5, 3), Q("1.666666666667")}
    assert [(x["type"], x["read as"]) for x in r.rows] == [("float", "5/3"), ("double", "the decimal")]


def test_two_numbers_of_the_list_that_are_stored_alike(tmp_path):
    """g - 1 and 1/g are one float for g near the golden ratio: the first of the list is taken, and the other is named."""
    g = "1.618033988749895"
    x, (row,) = one(tmp_path, "0.61803399f", g)
    assert x == Q(g) - 1 != 1 / Q(g) and nearest(x, "float") == nearest(1 / Q(g), "float")
    assert row["which is"] == "g-1" and row["also stored as it"] == [f"1/g = {1 / Q(g)}"]
    assert "(so is 1/g = " in constants.note([row])[0]


# where the C keeps its constant ----------------------------------------------------------------------------------------
@pytest.mark.parametrize("literal", ["1.66666666666666667f", "1.666666666667f", "1.6666666666666667"])
def test_the_rounded_view_and_the_copy_in_double_keep_the_constant(tmp_path, literal):
    r = Read(tmp_path, f"x * {literal}", kind="double")
    assert r.numbers() == {Q(5, 3)}
    assert r.rounded(x=1.0) == float_of(literal) and r.file.inexact == [f"line 3: {literal}"]
    two = double.double_paths(r.table, [r.path])[0].out
    assert doubles(r.table, two, {"x": 1.0}) == [float(literal.rstrip("f"))]    # what the C says when its f is taken away
    if literal == "1.666666666667f":
        assert float(literal[:-1]) != nearest(Q(5, 3), "double")


GAS = "(5.0f / 3.0f)"


def solver(folder, gamma, g="5/3", name="pressure, two rarefactions"):
    path = own.solver(folder, own.c_file(name), g=g)
    gas = folder / "gas.h"
    gas.write_text(own.changed(gas.read_text(), (GAS, gamma)))
    return mapping.load(str(path))


@pytest.mark.parametrize("gamma, g", [("1.66666666666666667f", "5/3"), ("1.666666666667f", "5/3"), ("1.40000001f", "7/5")])
def test_the_formulas_read_from_a_solver_have_the_exact_gamma(tmp_path, gamma, g):
    S = reading.read(solver(tmp_path, gamma, g), 0)
    t, (row,) = S["table"], S["literals"].values()
    roots = [i for p in S["paths"] for i in (*p["out"], *(x for c in p["conds"] for x in c[1:3]))]
    roots += [i for e in S["est"] for p in e["paths"] or () for i in (*p["role"].values(), *(x for c in p["conds"] for x in c[1:3]))]
    nodes = [t.nodes[i] for i in t.reach(roots)]
    assert not [n for n in nodes if n[0] == "decimal"] and ("num", Q(g)) in nodes and ("num", Q(gamma[:-1])) not in nodes
    assert row["read as"] == g and len(row["used at"]) > 5


def test_a_copy_of_the_reader_knows_the_numbers(tmp_path):
    """stored.py reads a changed copy of the files with a reader of its own."""
    import inspect
    assert "known" in inspect.getsource(stored)
    m = solver(tmp_path, "1.666666666667f")
    assert m["cfile"].known == constants.known("5/3")


@pytest.mark.parametrize("length", ["*s", "s[2]"])
def test_a_reading_that_is_thrown_away_leaves_no_literal(tmp_path, length):
    """To find how many elements s has, est is read alone, and that reading is not kept. Its literals come into the record with the
    reading of est itself, not before."""
    path = tmp_path / "c.c"
    path.write_text("static void est(float x, float *w) { w[0] = 1.6666667f * x; w[1] = 0.66666667f; }\n"
                    f"void f(float x, float {length}, float *out) {{ est(x, s); out[0] = 1.66666666666666667f * s[1]; }}\n")
    f = CFile(str(path))
    f.known = constants.known("5/3")
    r = f.extract_paths("f", {}, None, ("est",))
    [call] = r["paths"][0].calls
    assert [len(a.before) for a in call.arguments if a.name == "w"] == [2]
    assert [x["literal"] for x in f.literals.values()] == ["1.66666666666666667f"]
    f.extract_paths("est", {})
    assert [x["literal"] for x in f.literals.values()] == ["1.66666666666666667f", "1.6666667f", "0.66666667f"]


# the whole judge -------------------------------------------------------------------------------------------------------
def judged(tmp, gamma, g="5/3", edits=()):
    return tj.judged(tmp, "struct", [("gas.h", GAS, gamma), *([("map.json", '"g": "5/3"', f'"g": "{g}"')] if g != "5/3" else ()), *edits])


@pytest.mark.parametrize("gamma", ["1.66666666666666667f", "1.666666666667f", "1.6666666666666667"])
def test_judge_a_correct_solver(tmp_path, gamma):
    """The same verdicts as with (5.0f / 3.0f): test_judge.py, test_correct. Each that is not UNKNOWN names the literal once."""
    r = judged(tmp_path, gamma)
    said = tj.short(r)
    assert {n: v for n, v in said.items() if v != "VERIFIED"} == tj.SEARCHED and not r["blocked"]
    (row,), kind = r["constants"], "float" if gamma[-1] == "f" else "double"
    text = f"{gamma} read as 5/3 (g), the same {kind}"
    assert row["which is"] == "g" and {n: r["verdicts"][n].get("notes", []).count(text) for n in said} == {n: int(v != "UNKNOWN") for n, v in said.items()}


# The properties whose statement has no g, so that one of them can hold for this C whatever g the mapping gives:
WITHOUT_G = {
    "H5": "the flux formulas of the C meet where a speed is 0", "H7": "the C against itself, mirrored",
    "H12": "the C against itself in other units", "H13": "no undefined operation in the C", "H14": "the order of the speeds of the C",
    "H15": "the C against itself with another transverse velocity", "V2": "as H7", "V3": "as H13",
    "H9 density": "the sign of a density", "H9 pressure": "the sign of a pressure"}


@pytest.mark.parametrize("gamma, g, wider, said_of_it", [
    ("1.6666667f", "5/3", True, [("1.6666667f", "g = 5/3")]), ("1.666666666667", "5/3", True, [("1.666666666667", "g = 5/3")]),
    (GAS, "1.6666667", False, [])], ids=["float", "double", "the mapping has the decimal"])
def test_judge_another_machine_number(tmp_path, gamma, g, wider, said_of_it):
    """A correct solver whose g is not quite the g of the mapping. That alone is no FAULT, and no property that compares the C with a
    textbook value with g in it is VERIFIED. H8 is an inequality: u - a and u + a with the g of the mapping lie inside the
    speeds of the C if the C has the larger g (`wider`), so it is true there and may be proved. With the smaller g it is false.
    The record names a decimal of the C that is near g. The fraction in the C is no such literal, so there the record says nothing."""
    r = judged(tmp_path, gamma, g)
    said = tj.short(r)
    print(said)
    assert "FAULT" not in said.values() and said["H2"] == said["V1"] == "UNKNOWN"
    assert {n for n, v in said.items() if v == "VERIFIED"} <= {*WITHOUT_G, *(["H8"] if wider else [])}
    assert [(x["literal"], x["is not"]) for x in r["constants"]] == said_of_it
    assert not [n for x in r["verdicts"].values() for n in x.get("notes", []) if "read as" in n]


ELSEWHERE = ("estimate.c", "  float al = sqrtf(GAMMA * ql->p / ql->rho);",
             "  float gamma = GAMMA;\n  float al;\n  if (dim == 1) gamma = 1.6666666666666667f;\n  al = sqrtf(gamma * ql->p / ql->rho);")
CALL = ("face.c", "estimate(ql, qr, dim, &sl", "estimate(ql, qr, 1 - dim, &sl")


@pytest.mark.parametrize("edits, literals", [([ELSEWHERE], []), ([ELSEWHERE, CALL], ["1.6666666666666667f"])], ids=["right call", "wrong call"])
def test_judge_a_literal_that_only_the_call_reaches(tmp_path, edits, literals):
    """The estimator has a decimal for direction 1 only. Read for direction 0, as the mapping says, it does not have it. A call with
    the other direction does, and then the record of direction 0 lists it. The control that reads the estimator for direction 1 does not
    bring it into the record of the right file."""
    r = judged(tmp_path, GAS, edits=edits)
    print(tj.short(r))
    assert [x["literal"] for x in r["constants"]] == literals
    assert {n for n, x in r["joining"].items() if x["verdict"] == "FAULT"} == ({"(i)", "(ii-b)"} if literals else set())
    assert "FAULT" not in tj.short(r).values()   # the speeds are checked with the integers of the mapping: the joining part sees the call


LEFT, RIGHT = (("estimate.c", f"sqrtf(GAMMA * {q}->p / {q}->rho)", f"sqrtf(1.4f * {q}->p / {q}->rho)") for q in ("ql", "qr"))
NEAR = ("estimate.c", "sqrtf(GAMMA * ql->p / ql->rho)", "sqrtf(1.67f * ql->p / ql->rho)")
ENERGY = ("face.c", "return q->p / (GAMMA - 1.0f)", "return q->p / {}")
WRONG = {"one sound speed": ([LEFT], {"H8 (i)": "FACT"}), "both sound speeds": ([LEFT, RIGHT], {"H8": "FAULT"}),
         "the energy": ([(*ENERGY[:2], ENERGY[2].format("0.4f"))], {"H1": "FAULT", "H2": "FAULT"}),
         "the energy, a near miss of g - 1": ([(*ENERGY[:2], ENERGY[2].format("0.67f"))], {"H1": "FAULT", "H2": "FAULT"})}


@pytest.mark.parametrize("name", list(WRONG))
def test_judge_a_wrong_gamma_in_one_place(tmp_path, name):
    """With gamma as a decimal, the same verdicts as with (5.0f / 3.0f), and the plant is seen. One wrong sound speed is no FAULT, with
    the fraction neither: the estimate takes the smaller of two speeds, so it is right at equal states, and a narrow one at unequal
    states is a FACT (PROPERTIES.md, H8). The correct solver has VERIFIED there: test_judge_a_correct_solver."""
    edits, seen = WRONG[name]
    old = tj.short(judged(tmp_path / "fraction", GAS, edits=edits))
    r = judged(tmp_path / "decimal", "1.66666666666666667f", edits=edits)
    print(name, old)
    assert tj.short(r) == old and {n: old[n] for n in seen} == seen
    assert [x["read as"] for x in r["constants"] if x["literal"][0] == "1" and "which is" in x] == ["5/3"]


def test_judge_a_near_miss_in_one_sound_speed(tmp_path):
    """1.67f in one sound speed, and gamma as a decimal everywhere else. The flux is right for whatever speeds it gets, so H1 to H7 hold.
    What needs the speeds of the textbook is not VERIFIED, as it is for the correct solver, and nothing VERIFIED has a witness. The
    record says that 1.67f is not g. H8 holds: 1.67f is larger than g."""
    r = judged(tmp_path, "1.66666666666666667f", edits=[NEAR])
    said = tj.short(r)
    print(said)
    lost = ("H3 outside G", "H8 (i)", "H9 density", "H9 energy", "H14")
    assert {n: v for n, v in said.items() if v != "VERIFIED"} == {**tj.SEARCHED, **dict.fromkeys(lost, "UNKNOWN")}
    assert not [n for n, x in r["verdicts"].items() if x["verdict"] == "VERIFIED"
                and (x.get("witness") or any(y.get("witness") for y in x.get("paths", {}).values()))]
    assert [(x["literal"], x.get("which is"), x.get("is not")) for x in r["constants"]] == [
        ("1.67f", None, "g = 5/3"), ("1.66666666666666667f", "g", None)]


def test_judge_the_gamma_of_another_gas(tmp_path):
    """The map says 7/5 and the file 5/3: the decimal is no number of the list, and no identity of energy is proved."""
    r = judged(tmp_path, "1.66666666666666667f", "7/5")
    said = tj.short(r)
    print(said)
    assert r["constants"] == [] and said["H2"] == "FAULT" and said["H1"] == "FAULT"
