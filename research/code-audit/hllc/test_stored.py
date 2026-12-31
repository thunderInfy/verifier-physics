"""The quantity a verdict is computed from is the quantity compared with the C: speeds and S* that the output does not show.

At equal states with u > a the flux is F(W) whatever SL is. The speeds are read by calling the estimator, or, where it cannot be
called alone, from a copy of the source with added lines (stored.py). A misreading is made by changing the C file on disk after
the mapping (and with it our reading) was loaded.

    uv run --with pycparser --with sympy==1.13.3 python -m pytest -q research/code-audit/hllc/test_stored.py
"""
import os
import sys
from fractions import Fraction as Q

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import gate  # noqa: E402
import hunts as H  # noqa: E402
import ieee  # noqa: E402
import judge  # noqa: E402
import mapping  # noqa: E402
import own_estimates as own  # noqa: E402
import reading  # noqa: E402
import stored  # noqa: E402
import witness  # noqa: E402
from creader import CFile  # noqa: E402
from cvalues import Refused  # noqa: E402
from pycparser.c_parser import CParser  # noqa: E402
sys.path[:] = before

LEFT, RIGHT = "left = ul - al;", "right = ur + ar;"
WRONG = LEFT, "left = ul + 0.5f * al;"                                                 # SL > u: H8 and H14 fail at every state
LOST = LEFT, "left = (ul - al) + 1e12f * ((1.0f + 1e-12f * al) - 1.0f);"               # the last term is 0 in float, about a in double
STAR = own.SSTAR, own.SSTAR + " * 1.25f"
WAYS = ["direct call", "copy"]


@pytest.fixture
def lab(tmp_path, monkeypatch):
    """(S, L) of our solver with the one-sided speeds. way: "copy" makes the estimator's own build fail. misread: changes in
    estimate.c that our reading does not see."""
    monkeypatch.setattr(H, "SIZE", dict.fromkeys(H.SIZE, 40))

    def make(way, *changes, misread=()):
        folder = tmp_path / "solver"
        m = mapping.load(str(own.solver(folder, own.c_file("one-sided", *changes))))
        S = reading.read(m, 0)
        if misread:                                          # the program is the changed C, parsed anew; S stays the reading of the old one
            (folder / "estimate.c").write_text(own.changed((folder / "estimate.c").read_text(), *misread))
            S["cfile"] = S["map"]["cfile"] = mapping.load(str(folder / "map.json"))["cfile"]
        if way == "copy":
            def alone(m, F, *args, **kw):
                if F["function"] == "estimate":
                    raise Refused("stubbed: not compiled alone")
                return gate.Gate(m, F, *args, **kw)
            monkeypatch.setattr(H, "Gate", alone)
        build = tmp_path / "build"
        build.mkdir()
        L = H.lab(S, str(build))
        assert L["est gate"], L["note"]
        assert isinstance(L["est gate"], stored.Stored) == (way == "copy")
        assert (way == "copy") == bool(L["note"] and "added lines only" in L["note"])
        return S, L
    return make


def fast(S, L):
    """The two gates at the equal state with u > a."""
    names = {n: x for n, x in S["map"]["entry"]["inputs"].items()}
    by = {"rho": 5.0, "u0": 3.0, "u1": 0.0, "p": 3.0}
    env = {n: by.get(x.split(".")[-1], 0.0) for n, x in names.items()}
    entry, G = L["gate"].see(env), L["est gate"]
    given = {n: env[n] for n in S["raw"]["estimator"]["names"]}
    return entry, (G.see(env, given) if isinstance(G, stored.Stored) else G.see(given))


def gates(S, L):
    return judge.why_blocked({}, {"differ": 0}, [L["gate"], L["est gate"]])


@pytest.mark.parametrize("way", WAYS)
@pytest.mark.parametrize("misread", [(LEFT, "left = ul - 0.5f * al;"), STAR], ids=["SL", "star value"])
def test_a_misread_value_that_the_output_does_not_show_blocks(lab, way, misread):
    S, L = lab(way, misread=[misread])
    entry, speeds = fast(S, L)
    assert entry.counts and not L["gate"].blocked                                  # the outputs have the same bits
    assert speeds.status == ieee.BLOCKED and "estimate" in gates(S, L)[0]
    for hunt in (H.h8, H.h14, *(lambda S, L, x=x: H.h9(S, L, x) for x in ("density", "energy", "pressure"))):
        assert not list(hunt(S, L))


@pytest.mark.parametrize("way", WAYS)
def test_a_speed_of_the_c_that_is_wrong(lab, way):
    S, L = lab(way, WRONG)
    entry, speeds = fast(S, L)
    assert entry.counts and speeds.counts and not gates(S, L)
    faults, facts = [x for _, x in H.h8(S, L)], [x for _, x in H.h14(S, L)]
    assert any(x["violated"] == "u - a - SL" for x in faults) and any(x["violated"] == "uL - SL" for x in facts)
    assert "H8" in judge.FAULTS and "H14" in judge.FACTS


@pytest.mark.parametrize("way", WAYS)
def test_correct_speeds(lab, way):
    S, L = lab(way)
    entry, speeds = fast(S, L)
    assert entry.counts and speeds.counts
    assert not list(H.h8(S, L)) and not list(H.h9(S, L, "density")) and not list(H.h9(S, L, "energy"))
    assert not {"uL - SL", "SR - uR"} & {x["violated"] for _, x in H.h14(S, L)}   # one-sided speeds do put S* outside: a FACT
    assert not gates(S, L) and L["est gate"].states > 20


@pytest.mark.parametrize("way", WAYS)
def test_a_term_of_a_speed_that_only_double_shows(lab, way):
    S, L = lab(way, misread=[LOST])
    entry, speeds = fast(S, L)
    assert entry.counts and speeds.status == ieee.UNKNOWN and "float does not show" in speeds.reason and not gates(S, L)
    assert not list(H.h8(S, L)) and not list(H.h14(S, L))


def test_the_copy_gives_the_speeds_of_the_direct_call(lab, monkeypatch, tmp_path):
    S, L = lab("copy")
    F = S["map"]["pieces"]["estimator"]
    alone = gate.Gate(S["map"], F, S["raw"]["estimator"], str(tmp_path / "alone"), S["table"], S["raw"]["estimator"]["paths"])
    n = 0
    for r in H.pool(S, L, "any"):
        if r["CS"] and r["route"] == "hllc":
            env = {k: float(x) for k, x in H.inputs(S["map"]["entry"], r["WL"], r["WR"], S["axis"], S["g"], Q(0)).items()}
            seen = alone.see({k: env[k] for k in S["raw"]["estimator"]["names"]})
            want = {F["out"][k]: x for k, x in zip(alone.names, seen.C)}
            assert want == r["CS"]
            n += 1
    assert n > 10


def test_a_copy_with_other_output_bits(lab, monkeypatch):
    """Then no state gives a speed, and the note says why."""
    run = gate.Gate.run

    def other(self, which, env):
        out, on = run(self, which, env)
        return ([out[0] + 1.0, *out[1:]] if isinstance(self, stored.Stored) else out), on
    monkeypatch.setattr(gate.Gate, "run", other)
    with pytest.raises(AssertionError, match="does not give the outputs and flags"):
        lab("copy", WRONG)


# an estimator written inside the entry function -------------------------------------------------------------------------
INSIDE = """#include <math.h>
void entry(float u, float a, float *out)
{
  float left, right;
  left = u - a;
  right = u + a;
  if (left >= 0.0f) {
    out[0] = u;
  } else if (right <= 0.0f) {
    out[0] = 2.0f * u;
  } else {
    out[0] = (right * u - left * a) / (right - left);
  }
}
"""
SPEEDS = """#include <math.h>
void speeds(float u, float a, float *sl, float *sr)
{
  sl[0] = u - a;
  sr[0] = u + a;
}
"""
AT = {"u": 3.0, "a": 1.0}


@pytest.fixture
def inside(tmp_path):
    """The gate of `left` and `right`, local variables of the C, against our reading of them in SPEEDS (with `read` changed)."""
    def make(c=(), read=(), also=(), names=("left", "right")):
        for name, text in (("c.c", own.changed(INSIDE, *c)), ("mine.c", own.changed(SPEEDS, *read)),
                           ("reading.c", own.changed(INSIDE, *c, *also))):
            (tmp_path / name).write_text(text)
        f = CFile(str(tmp_path / "c.c"), cflags=["-ffinite-math-only", "-fno-signed-zeros"])
        r = CFile(str(tmp_path / "reading.c"), table=f.table).extract_paths("entry")
        paths = CFile(str(tmp_path / "mine.c"), table=f.table).extract_paths("speeds")["paths"]
        m, F = {"cfile": f, "build": None}, {"function": "entry"}
        whole = gate.Gate(m, F, r, str(tmp_path / "entry"), f.table, r["paths"])
        return whole, stored.Stored(m, F, r, str(tmp_path / "stored"), whole, names, f.table, paths)
    return make


def fails(terms, C):
    return witness.inequality(float(sum(C)), terms).counts


def test_inside_correct(inside):
    whole, G = inside()
    assert G.accept([AT, {"u": 0.5, "a": 1.0}, {"u": -3.0, "a": 1.0}]) and len(G.added) == 3
    seen = G.see(AT)
    assert whole.see(AT).counts and seen.counts and seen.C == [2.0, 4.0]
    assert not fails([Q(3), Q(-1), -Q(2)], [3.0, -1.0, -seen.C[0]]) and not G.blocked


def test_inside_really_wrong(inside):
    """The C has SL = u + a/2 and we read that: H8 (SL <= u - a) and H14 (SL < u) fail for the value the C itself has."""
    bad = "u - a;", "u + 0.5f * a;"
    whole, G = inside(c=[("left = " + bad[0], "left = " + bad[1])], read=[bad])
    seen = G.see(AT)
    assert whole.see(AT).counts and seen.counts and seen.C[0] == 3.5
    assert fails([Q(3), Q(-1), -Q(7, 2)], [3.0, -1.0, -seen.C[0]]) and fails([Q(3), -Q(7, 2)], [3.0, -seen.C[0]])


def test_inside_misread(inside):
    whole, G = inside(c=[("left = u - a;", "left = u - 0.5f * a;")])
    assert whole.see(AT).counts                                                    # u either way
    seen = G.see(AT)
    assert seen.status == ieee.BLOCKED and G.blocked[0]["audited"] == [2.5, 4.0] and "stored values left, right" in G.blocked[0]["function"]


def test_inside_only_double_differs(inside):
    whole, G = inside(c=[("left = u - a;", "left = (u - a) + 1e12f * ((1.0f + 1e-12f * a) - 1.0f);")])
    seen = G.see(AT)
    assert whole.see(AT).counts and seen.status == ieee.UNKNOWN and "float does not show" in seen.reason and not G.blocked


def test_inside_not_stored_on_the_path(inside):
    """A path that returns before the variable is set gives no value; it is not derived from the output."""
    _, G = inside(c=[("  left = u - a;", "  if (u > 2.0f) { out[0] = u; return; }\n  left = u - a;")])
    seen = G.see(AT)
    assert seen.status == ieee.UNKNOWN and "not stored on the path" in seen.reason
    assert G.see({"u": 0.5, "a": 1.0}).counts


EARLY = """static int early(float u, float a, float *l, float *out)
{
  *l = u - a;
  if (u > 2.0f) { out[0] = u; return 1; }
  return 0;
}
void entry("""


@pytest.mark.parametrize("first", ["", "left = 0.0f;\n  "], ids=["", "set before"])
@pytest.mark.parametrize("misread", [False, True])
def test_inside_written_in_the_condition_of_an_if(inside, first, misread):
    """`if (early(u, a, &left, out)) return;`: the store comes after the if. The path that returns has no value, not an old one."""
    c = [("void entry(", EARLY), ("  left = u - a;\n  right", f"  {first}if (early(u, a, &left, out)) return;\n  right")]
    wrong = [("*l = u - a;", "*l = u - 0.5f * a;")] if misread else []
    whole, G = inside(c=c + wrong, names=("left",), read=[("float *sl, float *sr", "float *sl"), ("  sr[0] = u + a;\n", "")])
    seen = G.see(AT)
    assert whole.see(AT).counts and seen.status == ieee.UNKNOWN and "not stored on the path" in seen.reason and not G.blocked
    seen = G.see({"u": 0.5, "a": 1.0})
    if misread:
        assert seen.status == ieee.BLOCKED and G.blocked[0]["audited"] == [0.0]
    else:
        assert seen.counts and seen.C == [-0.5]


def test_inside_other_bits(inside, monkeypatch):
    whole, G = inside()
    run = gate.Gate.run
    monkeypatch.setattr(gate.Gate, "run", lambda self, which, env: (
        ([7.0], set()) if self is G and which == "IEEE" else run(self, which, env)))
    seen = G.see(AT)
    assert seen.status == ieee.UNKNOWN and "in the IEEE build" in seen.reason and not G.blocked
    assert not G.accept([AT]) and G.see({"u": 0.5, "a": 1.0}).status == ieee.UNKNOWN


def test_inside_other_flags(inside, monkeypatch):
    whole, G = inside()
    run = gate.Gate.run
    monkeypatch.setattr(gate.Gate, "run", lambda self, which, env: (
        run(self, which, env)[0], {"INVALID"} if self is G else set()))
    assert G.see(AT).status == ieee.UNKNOWN


# added lines only -------------------------------------------------------------------------------------------------------
def test_only_added_lines():
    old = "a;\nb;\nc;"
    assert stored.only_added(old, "double stored_0;\na;\nb;\nstored_0 = b;\nc;") == ["double stored_0;", "stored_0 = b;"]
    for new in ("a;\nb2;\nc;", "a;\nc;", "a;\nc;\nb;", "a;\nb;\nx = 1;\nc;", "a;\nb;\nstored_0 = b, b = 1;\nc;",
                "a;\nb;\nstored_0 = b = 1;\nc;", "a;\nb;\nstored_0 = g(b);\nc;"):
        with pytest.raises(Refused):
            stored.only_added(old, new)


def test_a_copy_with_a_changed_original_line_is_refused(inside, monkeypatch):
    insert = stored._insert
    monkeypatch.setattr(stored, "_insert", lambda lines, spots: insert(lines, spots).replace("right = u + a;", "right = u + a ;"))
    with pytest.raises(Refused, match="changed a line|not the original's"):
        inside()


def test_a_store_at_another_place_is_refused(inside, monkeypatch):
    """The added line is of the right form, but before the last assignment."""
    insert = stored._insert
    monkeypatch.setattr(stored, "_insert", lambda lines, spots: insert(lines, [(5, s) for _, s in spots]))
    with pytest.raises(Refused, match="after the last change"):
        inside()


@pytest.mark.parametrize("c,why", [
    ([("  left = u - a;", "  float *p = &left + 0;\n  left = u - a;"), ("  if (left >=", "  *p = 1.0f;\n  if (left >=")], "address"),
    ([("  if (left >= 0.0f) {", "  { float left = 1.0f; right = right * left; }\n  if (left >= 0.0f) {")], "declared 2 times"),
], ids=["kept address", "two variables of one name"])
def test_a_variable_that_can_change_unseen_is_refused(c, why):
    text = "\n".join(x for x in own.changed(INSIDE, *c).split("\n") if not x.startswith("#"))
    function = CParser().parse(text).ext[0]
    with pytest.raises(Refused, match=why):
        stored.place(function, "left")


SEEN = "typedef struct { float x, y; } in; typedef struct { float x, y, v[2]; in in; } S; void g(float *); void h(const float *);\n"
PLACES = [  # (parameters, statements, variable, the statement after which it is stored)
    ("float u", "float left = u; float *p = &left; *p = u + 1; u = 2;", "left", 2),
    ("float u", "float left = u; float *p = &left; left = 1; if (u > 0) { p[0] = u; } u = 2;", "left", 3),
    ("float u", "float left = u, r; float *p = &left; float *q; q = p; *q = 3; r = *p;", "left", 4 + 1),
    ("float u", "float left = u, r; float *p = &r; float *q = u > 0 ? p : &left; *q = 3; r = 1;", "left", 4),
    ("float u", "float left = u; const float *p = &left; float r; r = *p; h(p); r = p[0];", "left", 1),
    ("float u", "float left; float *p; p = &left; g(p); u = *p;", "left", 3),
    ("float u", "float left; float *p; p = &left; (*p)++; u = *p;", "left", 3),
    ("float u", "float left, r; left = r = u; r = 2;", "left", 2),
    ("float u", "float left, r; r = left = u; r = 2;", "left", 2),
    ("S *s, float u", "s->x = 1; S *q = s; q->x = 2; q->y = 3; u = q->x; q->x + 1;", "s->x", 2),
    ("S *s, float u", "s->x = 1; const S *q = s; u = q->x; s->y = 2;", "s->x", 1),
    ("S *s, float u", "s->x = 1; *s = (S){.y = 1}; u = s->x; s->y = 2;", "s->x", 1),
    ("S *s, S *t", "s->x = 1; S *q = s; *q = *t; s->y = 2;", "s->x", 2),
    ("S *s, float u", "s->in.x = 1; in w = {u}; s->in = w; u = 2;", "s->in.x", 2),
    ("S *s, int i", "s->v[0] = 1; s->v[i] = 2; i = 2;", "s->v[0]", 1), ("S *s, int i", "s->v[0] = 1; g(s->v); i = 2;", "s->v[0]", 1),
    ("S *s, int i", "s->v[0] = 1; S *q = s; g(q->v); i = 2;", "s->v[0]", 2),
    ("float u", "S w = {u}; u = 2; w = (S){.x = u}; u = 3;", "w.x", 2), ("float u", "S w = {u}; S *q = &w; q->x = u; u = 3;", "w.x", 2),
    ("float *sr, float u", "*sr = u; float *p = sr; p[0] = 2; u = 1;", "*sr", 2),
    # a pointer to one element, a chosen pointer, and a call that writes inside a condition or a choice
    *[("float *w, float *v, float u", f"w[1] = u; {x} u = 2;", "w[1]", 1) for x in (
        "g(&w[1]);", "g(&w[0]);", "g(u > 0 ? w : v);", "if (u > 0 && t(&w[1])) u = 3;", "u = t(&w[1]) ? 1 : 4;")],
    ("float u", "float w[2]; w[1] = u; g(&w[1]); u = 2;", "w[1]", 2),
    ("float u", "float left = u; if (u > 0 && t(&left)) u = 3; u = 2;", "left", 1),
    ("float u", "float left = u; if (!(u > 0 || t(&left))) { u = 3; } u = 2;", "left", 1),
    ("float u", "float left = u; u = u > 0 ? t(&left) : 1; u = 2;", "left", 1),
]


@pytest.mark.parametrize("params,body,name,at", PLACES)
def test_the_store_comes_after_a_change_in_every_form(params, body, name, at):
    function = CParser().parse(f"{SEEN}void f({params}) {{ {body} }}").ext[-1]
    block, k = stored.place(function, name)
    assert block is function.body and k == at


@pytest.mark.parametrize("body,name", [("float left = u, r = u; g(u > 0 ? &left : &r);", "left"), ("w[1] = u; g(u > 0 ? w : &w[1]);", "w[1]")])
def test_the_address_as_an_arm_of_a_chosen_argument_is_refused(body, name):
    function = CParser().parse(f"{SEEN}void f(float *w, float u) {{ {body} }}").ext[-1]
    with pytest.raises(Refused, match="the address of .* is kept"):
        stored.place(function, name)


DEEP = "typedef struct { float x, v[2]; } in; typedef struct { float x, y, v[2]; in in; } S; void g(float *); void h(float); void copy(S);\n"
ELEMENT = "s->v[0] = 1; S *r = s; {} u = 2;"           # which statement changes s->v[0]: 2 if the one in the middle can, else 1 (S *r = s)
INNER = "s->in.v[0] = 1; S *r = s; {} u = 2;"
READS = [  # (statements, the one in the middle, variable, the statement after which it is stored)
    *[(ELEMENT, f"g({x});", "s->v[0]", 2) for x in ("r->v", "(*r).v", "((*r)).v", "r[0].v", "r[1].v", "(*(r)).v", "&(*r).v[0]", "(*r).v + 1",
                                                    "s->v", "(*s).v", "((*s)).v", "s[0].v", "s[1].v")],
    *[(INNER, f"g({x});", "s->in.v[0]", 2) for x in ("r->in.v", "(*r).in.v", "r[0].in.v", "s->in.v", "(*s).in.v", "s[0].in.v")],
    *[(ELEMENT, f"g({x});", "s->v[0]", 1) for x in ("r->in.v", "(*r).in.v", "r[0].in.v", "s->in.v")],     # another array
    *[(ELEMENT, f"h({x});", "s->v[0]", 2) for x in ("r->v[0]", "(*r).v[0]", "r[0].v[0]", "(*s).v[0]", "s[0].v[0]")],   # reads, stored too late
    (ELEMENT, "h(s->v[0]);", "s->v[0]", 1), (ELEMENT, "copy(*r);", "s->v[0]", 1), (ELEMENT, "copy(r[0]);", "s->v[0]", 1),
    (ELEMENT, "copy(*s);", "s->v[0]", 2),
    *[("s->x = 1; S *r = s; {} u = 2;", f"h({x});", "s->x", 1) for x in ("r->x", "(*r).x", "r[0].x", "(*r).y", "(*r).v[0]", "s->x")],
    *[(ELEMENT, f"h(r[{x}].x);", "s->v[0]", at) for x, at in (("0", 1), ("*r[0].v", 2))],                 # in the index
    # the variable is in an array: of structs, or of arrays
    *[("S a[2]; a[0].v[0] = 1; S *r = a; {} u = 2;", f"g({x});", "a[0].v[0]", 3) for x in ("r->v", "(*r).v", "r[0].v", "a[0].v", "a->v", "(*a).v")],
    *[("S a[2]; a[0].x = 1; S *r = a; {} u = 2;", f"h({x});", "a[0].x", 2) for x in ("r->x", "(*r).x", "r[0].y")],
    *[("float a[2][2]; a[0][1] = 1; float (*r)[2] = a; {} u = 2;", f"g({x});", "a[0][1]", 3) for x in ("*r", "r[0]", "a[0]", "*a")],
]


@pytest.mark.parametrize("body,middle,name,at", READS)
def test_an_array_that_goes_to_a_function_is_no_plain_read(body, middle, name, at):
    """`(*r).v` and `r[0].v` are `r->v`: g may write the array. Too late is allowed, too early is not."""
    function = CParser().parse(f"{DEEP}void f(S *s, float u) {{ {body.format(middle)} }}").ext[-1]
    assert stored.place(function, name) == (function.body, at)


THROUGH = ["float *p = &left;\n  *p = u - a;", "float *p = &left, z;\n  z = *p = u - a;", "left = u;\n  float *p = u > 0.0f ? &left : &left;\n  p[0] -= a;"]


@pytest.mark.parametrize("new", THROUGH)
def test_inside_written_through_a_local_pointer(inside, new):
    whole, G = inside(c=[("left = u - a;", new)])
    seen = G.see(AT)
    assert whole.see(AT).counts and seen.counts and seen.C == [2.0, 4.0] and not G.blocked


@pytest.mark.parametrize("new", THROUGH)
def test_inside_misread_through_a_local_pointer(inside, new):
    _, G = inside(c=[("left = u - a;", new.replace("a;", "0.5f * a;"))])
    assert G.see(AT).status == ieee.BLOCKED and G.blocked[0]["audited"] == [2.5, 4.0]
