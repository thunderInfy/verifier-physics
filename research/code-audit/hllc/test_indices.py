"""The value of a direction argument is not the axis: examples/indices, a solver whose functions get the direction as an index
into the state, as two indices, or not at all because they get normal and transverse velocities, and the same solver with
fixed axes everywhere (plain.c). Both halves must give the same verdicts for both, and find the mistakes planted here.

Groups to run side by side: -k test_same, -k test_planted, -k "not test_same and not test_planted".
"""
import functools
import json
import os
import shutil
import sys
import tempfile
from fractions import Fraction as Q

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.join(HERE, "examples", "indices")
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import judge  # noqa: E402
import judge_join as jj  # noqa: E402
import mapping  # noqa: E402
import reading  # noqa: E402
import wiring as w  # noqa: E402

sys.path[:] = before


def given(name="map.json"):
    with open(os.path.join(FOLDER, name)) as f:
        return json.load(f)


def loaded(folder, edits=(), change=None, name="map.json"):
    """The mapping after edits (old, new) of the C file and a change of the mapping."""
    m, folder = given(name), tempfile.mkdtemp(dir=folder)
    for file in ("solver.c", "plain.c"):
        shutil.copy(os.path.join(FOLDER, file), folder)
    path = os.path.join(folder, m["file"])
    with open(path) as f:
        text = f.read()
    for old, new in edits:
        assert text.count(old) == 1, (old, text.count(old))
        text = text.replace(old, new)
    with open(path, "w") as f:
        f.write(text)
    if change:
        change(m)
    with open(os.path.join(folder, "map.json"), "w") as f:
        json.dump(m, f)
    return mapping.load(os.path.join(folder, "map.json"))


def table(m, axis):
    """Every verdict of both halves at one direction."""
    d = m["directions"][axis]
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
        A, B = judge.judge_direction(m, d, a), jj.direction(m, d, b)[0]
    out = {n: x["verdict"] for x in (A["verdicts"], B) for n, x in x.items()}
    assert len(out) == len(A["verdicts"]) + len(B)
    print({n: x["reason"] for x in (A["verdicts"], B) for n, x in x.items() if x["verdict"] in ("FAULT", "UNKNOWN", "BLOCKED")})
    return {"verdicts": out, "roles": A.get("role_check"), "not checked": A.get("roles_not_checked"), "remarks": A.get("remarks")}


@functools.cache
def plain(axis):
    with tempfile.TemporaryDirectory() as folder:
        return table(loaded(folder, name="plain.json"), axis)


# the same verdicts ----------------------------------------------------------------------------------------------------
def one_two(m):
    """dim is 1 or 2 at the entry (shape 4); the pieces get what they got before."""
    m["defines"], m["directions"] = ["FIRST=1"], [1, 2]


def two_one(m):
    m["defines"], m["directions"] = ["FIRST=1", "TURNED=1"], [2, 1]


# every function works in the frame of the face: states and fluxes are (rho, un, ut, p) and (rho, mn, mt, E), and the
# direction argument of the entry is there but says nothing about where the components are
FRAME = [("static void sample(const float ql[4], const float qr[4], int in, int it, float at,",
          "static void sample(const float ql[4], const float qr[4], float at,"),
         ("  float ul = ql[in];\n  float ur = qr[in];\n  float el", "  int in = 1;\n  int it = 2;\n  float ul = ql[in];\n  float ur = qr[in];\n  float el"),
         ("static int empties(const float ql[4], const float qr[4], int k)\n{", "static int empties(const float ql[4], const float qr[4])\n{\n  int k = 1;"),
         ("const float qr[4], int k, float at, rotated *w)\n{", "const float qr[4], float at, rotated *w)\n{\n  int k = 1;"),
         ("static void put(int axis, float rho,", "static void put(float rho,"),
         ("  int other = (axis + 1) % 2;", "  int axis = 0;\n  int other = 1;"),
         ("  int axis = dim - FIRST;\n  int in = axis + 1;\n  int it = 2 - axis;\n", "  int in = 1;\n"),
         ("empties(ql, qr, in)", "empties(ql, qr)"), ("vacuum(ql, qr, in, at, &w)", "vacuum(ql, qr, at, &w)"),
         ("put(axis, w.rho", "put(w.rho"), ("sample(ql, qr, in, it, at", "sample(ql, qr, at")]


def frame(m):
    m["state"] = {"[0]": "rho", "[1]": "un", "[2]": "ut", "[3]": "p"}
    m["flux"] = {"[0]": "rho", "[1]": "mn", "[2]": "mt", "[3]": "E"}
    for name, F in m["pieces"].items():
        F.pop("directions", None)
        F["arguments"] = {k: r for k, r in F["arguments"].items() if r not in ("direction", "transverse")}
        F["absent"] = sorted({*F.get("absent", []), "direction"})


TURNED = [("int axis = dim - FIRST;", "int axis = 1 - (dim - FIRST);")]
VARIANTS = {"entry 0 1": ([], None), "entry 1 2": ([], one_two), "entry 2 1": (TURNED, two_one), "frame of the face": (FRAME, frame)}


@pytest.mark.parametrize("axis", [0, 1])
@pytest.mark.parametrize("name", list(VARIANTS))
def test_same_verdicts(tmp_path, name, axis):
    edits, change = VARIANTS[name]
    got, want = table(loaded(tmp_path, edits, change), axis), plain(axis)
    assert "FAULT" not in got["verdicts"].values() and "BLOCKED" not in got["verdicts"].values()
    assert got == want


# planted mistakes -----------------------------------------------------------------------------------------------------
SAMPLE, VAC = "sample(ql, qr, in, it, at, sl, sm, sr, f);", "vacuum(ql, qr, in, at, &w);"
PUT, SPEEDS = "put(axis, w.rho, w.un, w.ut, w.p, f);", "speeds(ql[0], ql[in], ql[3], qr[0], qr[in], qr[3],"
# name: (edits, change of the mapping, axes where it matters, piece, argument, words of the reason of (i))
PLANTED = {
    "index off by one, vacuum": ([(VAC, VAC.replace("in", "axis"))], None, (0, 1), "vacuum_solution", "k", "where the direction is"),
    "in and it": ([(SAMPLE, SAMPLE.replace("in, it", "it, in"))], None, (0, 1), "sampler", "in", "where the direction is"),
    "un and ut": ([(PUT, PUT.replace("w.un, w.ut", "w.ut, w.un"))], None, (0, 1), "state_to_flux", "un", "the ut of the vacuum solution"),
    "ut for un, estimator": ([(SPEEDS, SPEEDS.replace("[in]", "[it]"))], None, (0, 1), "estimator", "unl", ""),
    "axis of put": ([(PUT, PUT.replace("axis", "1 - axis"))], None, (0, 1), "state_to_flux", "axis", "where the direction is"),
    "fixed roles, estimator": ([], lambda m: (m["pieces"]["estimator"]["arguments"].update(unl="left.u0", unr="right.u0"),
                                              m["pieces"]["estimator"].update(absent=["left.u1", "right.u1", "direction"])),
                               (1,), "estimator", "unl", ""),
    "fixed roles, put": ([], lambda m: m["pieces"]["state_to_flux"]["arguments"].update(un="state.u0", ut="state.u1"),
                         (1,), "state_to_flux", "un", "the un of the vacuum solution"),
}


def wired(folder, m, axis):
    d = m["directions"][axis]
    J, S = w.reading_of(m, d, str(folder)), reading.read(m, d)
    out = jj.judge_wiring(J, S, jj.states_for(J, 30), True)
    for c, v in out.items():
        print(c, v["verdict"], v["reason"])
    return out


@pytest.mark.parametrize("axis", [0, 1])
@pytest.mark.parametrize("name", list(PLANTED))
def test_planted(tmp_path, name, axis):
    edits, change, where, piece, argument, words = PLANTED[name]
    out = wired(tmp_path, loaded(tmp_path, edits, change), axis)
    if axis in where:
        assert out["(i)"]["verdict"] == "FAULT"
        assert piece in out["(i)"]["reason"] and f"{argument}" in out["(i)"]["reason"] and words in out["(i)"]["reason"]
        assert out["(ii-b)"]["verdict"] == "FAULT" or not edits
    else:
        assert out["(i)"]["verdict"] == "VERIFIED"
        assert out["(ii-b)"]["verdict"] == "TESTED"


@pytest.mark.parametrize("axis", [0, 1])
@pytest.mark.parametrize("name", list(VARIANTS))
def test_wiring_of_the_correct_solver(tmp_path, name, axis):
    out = wired(tmp_path, loaded(tmp_path, *VARIANTS[name]), axis)
    assert {c: v["verdict"] for c, v in out.items()} == {"(i)": "VERIFIED", "(ii-a)": "TESTED", "(ii-b)": "TESTED", "(iii) wiring": "TESTED"}


# with these the sampler leaves an element of the flux unset, so it cannot be read at all, and the refusal names the argument
UNREADABLE = {
    "index off by one": ([(SAMPLE, SAMPLE.replace("in, it", "in - 1, it"))], None, ("in gets 0 where the direction is 1", "in gets 1 where the direction is 2")),
    "transverse index off by one": ([(SAMPLE, SAMPLE.replace("in, it", "in, it - 1"))], None,
                                    ("it gets 1 where the transverse index is 2", "it gets 0 where the transverse index is 1")),
    "indices of the entry in the mapping": ([], lambda m: m["pieces"]["sampler"].pop("directions"),
                                            ("in gets 1 where the direction is 0", "in gets 2 where the direction is 1")),
}


@pytest.mark.parametrize("axis", [0, 1])
@pytest.mark.parametrize("name", list(UNREADABLE))
def test_planted_so_that_a_piece_is_unreadable(tmp_path, name, axis):
    edits, change, words = UNREADABLE[name]
    m = loaded(tmp_path, edits, change)
    verdicts = jj.direction(m, m["directions"][axis], str(tmp_path))[0]
    assert {v["verdict"] for v in verdicts.values()} == {"UNKNOWN"}
    assert all("sampler: " + words[axis] in v["reason"] for v in verdicts.values())


# the two small functions ----------------------------------------------------------------------------------------------
def test_axis_and_integers():
    m = mapping.load(os.path.join(FOLDER, "map.json"))
    P = m["pieces"]
    assert [mapping.axis_of(m, d) for d in m["directions"]] == [0, 1]
    assert [mapping.integers(P["sampler"], a) for a in (0, 1)] == [{"in": 1, "it": 2}, {"in": 2, "it": 1}]
    assert [mapping.integers(P["state_to_flux"], a) for a in (0, 1)] == [{"axis": 0}, {"axis": 1}]
    assert mapping.integers(P["estimator"], 1) == {}
    assert [mapping.axis_of(m | {"directions": pair}, d) for pair in ([1, 2], [2, 1]) for d in pair] == [0, 1, 0, 1]
    assert mapping.axis_of(m | {"directions": None}, None) == 0


def test_a_direction_value_is_not_taken_for_an_axis():
    for wrong in (None, 2):
        with pytest.raises(ValueError, match="not an axis"):
            reading.along("u0", wrong)


@pytest.mark.parametrize("axis", [0, 1])
@pytest.mark.parametrize("kind", mapping.STATES, ids=" ".join)
def test_components(kind, axis):
    """A state written in each form and read back, on both axes."""
    F = {"inputs": {f"{s}{x}": f"{s}.{x}" for s in ("left", "right") for x in kind}}
    WL, WR, g = (Q(2), Q(3), Q(-5), Q(7)), (Q(1, 2), Q(-1), Q(4), Q(3)), Q(7, 5)
    env = reading.inputs(F, WL, WR, axis, g, Q(0))
    assert w.states_of(F, env, axis, g) == [WL, WR]
    normal = {"u": Q(3), "m": Q(6)}[kind[1][0]]
    assert env["left" + (kind[1] if kind[1][1] == "n" or axis == 0 else kind[2])] == normal


# what the mapping refuses ---------------------------------------------------------------------------------------------
def change(*path, value):
    def do(m):
        for k in path[:-1]:
            m = m[k]
        if value is None:
            del m[path[-1]]
        else:
            m[path[-1]] = value
    return do


SAM, EST, FLUX = ("pieces", "sampler"), ("pieces", "estimator"), ("pieces", "state_to_flux")
NO_AXIS = [("void face(const float ql[4], const float qr[4], int dim,", "void face(const float ql[4], const float qr[4],"),
           ("int axis = dim - FIRST;", "int axis = 0;")]


def no_direction(m):
    m["directions"] = "none"
    del m["entry"]["arguments"]["dim"]
    m["entry"]["absent"] = ["direction"]


def also(*changes):
    return lambda m: [c(m) for c in changes] and None


REFUSED = {
    "pair of equal integers": ([], change(*SAM, "directions", value=[1, 1]), "sampler.directions: two different integers"),
    "pair of booleans": ([], change(*SAM, "directions", value=[True, False]), "sampler.directions: two different integers"),
    "three integers": ([], change(*SAM, "directions", value=[0, 1, 2]), "sampler.directions: two different integers"),
    "none in a piece": ([], change(*SAM, "directions", value="none"), "sampler.directions: two different integers"),
    "piece without a direction": ([], change(*EST, "directions", value=[1, 2]), "estimator.directions: speeds has no argument"),
    "none at the top": (NO_AXIS, no_direction, 'sampler.directions: the "directions" of the mapping is "none"'),
    "on the entry": ([], change("entry", "directions", value=[0, 1]), "entry: unknown keys"),
    "transverse alone": ([], also(change(*SAM, "arguments", "in", value="other"), change(*SAM, "absent", value=["direction"])),
                         "in is an integer, it cannot be 'other'"),
    "transverse without direction": ([("int in, int it, float at,", "float in, int it, float at,"),
                                      ("  float ul = ql[in];\n  float ur = qr[in];\n  float el", "  float ul = ql[3 - it];\n  float ur = qr[3 - it];\n  float el")],
                                     also(change(*SAM, "arguments", "in", value="other"), change(*SAM, "absent", value=["direction"]),
                                          change(*SAM, "directions", value=None)), "it is the transverse index, but no argument"),
    "transverse twice": ([], change(*SAM, "arguments", "in", value="transverse"), "'transverse' is used twice"),
    "direction twice": ([], change(*SAM, "arguments", "it", value="direction"), "'direction' is used twice"),
    "transverse is no integer": ([], change(*SAM, "arguments", "at", value="transverse"), "at is not an integer"),
    "transverse on an array": ([], change(*SAM, "arguments", "ql", value="transverse"), "in a struct or an array cannot be described"),
    "other integer": ([], change(*SAM, "arguments", "it", value="other"), "the only integers that can be described"),
    "state of two kinds": ([], change("state", "[1]", value="un"), "state: the components are"),
    "flux of two kinds": ([], change("flux", "[2]", value="mt"), "flux: the components are"),
    "velocity in a flux": ([], change("flux", "[1]", value="un"), "flux: the components are"),
    "plain roles of two kinds": ([], change(*FLUX, "arguments", "un", value="state.u0"), "'state' is missing or not complete"),
    "absent of the other kind": ([], change(*EST, "absent", value=["left.u1", "right.ut", "direction"]), "'left' is missing or not complete"),
}


@pytest.mark.parametrize("name", list(REFUSED))
def test_refused(tmp_path, name):
    edits, how, message = REFUSED[name]
    with pytest.raises((mapping.BadMapping, mapping.Refused), match=message):
        loaded(tmp_path, edits, how)


def test_without_a_direction_the_normal_is_axis_0(tmp_path):
    """The same reading with u0 and with un."""
    edits = [*FRAME, NO_AXIS[0]]
    back = {"u0": "un", "u1": "ut", "m0": "mn", "m1": "mt"}

    def turned(m, names):
        frame(m)
        no_direction(m)
        text = json.dumps(m)
        for new, old in zip(names, ("un", "ut", "mn", "mt")):
            for form in ('": "{}"', '": "left.{}"', '": "right.{}"', '": "state.{}"', '["left.{}"', ' "left.{}"', ' "right.{}"'):
                text = text.replace(form.format(old), form.format(new))
        m.clear()
        m.update(json.loads(text))
    read = [loaded(tmp_path, edits, lambda m, n=n: turned(m, n)) for n in (("un", "ut", "mn", "mt"), ("u0", "u1", "m0", "m1"))]
    assert read[0]["entry"]["inputs"] != read[1]["entry"]["inputs"]
    W = (Q(2), Q(3), Q(-5), Q(7)), (Q(1), Q(4), Q(6), Q(8))
    for name in ("entry", *read[0]["pieces"]):
        F, G = (m["entry"] if name == "entry" else m["pieces"][name] for m in read)
        other = {"state": W[0], "SL": 1, "S*": 2, "SR": 3}
        assert reading.inputs(F, *W, 0, Q(7, 5), Q(0), other) == reading.inputs(G, *W, 0, Q(7, 5), Q(0), other)
        out = {k: [back.get(x, x) for x in r.split(".")] for k, r in (G["out"] or {}).items()}
        assert out == {k: r.split(".") for k, r in (F["out"] or {}).items()}
