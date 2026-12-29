"""The judge on a solver whose state-to-flux function `phys` also returns the total energy density (returned_number/face.c).

The rest of the solver is that of examples/struct. Slow (minutes each): -k "same and d0", -k "same and d1", -k "not same".
"""
import os
import sys
import types
from pathlib import Path

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import mapping  # noqa: E402
import reading  # noqa: E402
import test_judge as tj  # noqa: E402
import test_without_const as tw  # noqa: E402
import wiring  # noqa: E402
from cvalues import Refused  # noqa: E402
sys.path[:] = before

FACE = (Path(HERE) / "returned_number" / "face.c").read_text()
STAR = "float e = phys(q, dim, out);"
VOID = [("static float phys(", "static void phys("), ("  return e;\n}", "}"), (STAR, "float e = energy(q); phys(q, dim, out);")]
ENTRY = "    phys(&w, dim, out);"


def mapped(m):
    m["pieces"]["vacuum_solution"]["arguments"] = {"ql": "left", "qr": "right", "dim": "direction", "at": "position", "w": "state"}
    m["pieces"]["state_to_flux"] = {"function": "phys", "arguments": {"q": "state", "dim": "direction", "out": "flux"}}


def solver(folder, edits=(), estimate=(), change=mapped):
    folder.mkdir(exist_ok=True)
    path = tj.built(folder, "struct", estimate, change)
    text = FACE
    for old, new in edits:
        assert text.count(old) == 1, (old, text.count(old))
        text = text.replace(old, new)
    (Path(path).parent / "face.c").write_text(text)
    return mapping.load(path)


def words(x):
    """The report as text, without times and folders."""
    return str(tw.plain(x))


@pytest.mark.parametrize("d", [0, 1], ids=["d0", "d1"])
def test_same_part_a(tmp_path, d):
    got = [tw.part_a(tmp_path, solver(tmp_path / n, edits), d) for n, edits in (("number", ()), ("void", VOID))]
    assert tj.short(got[0]) == tj.short(got[1])
    assert {n: v for n, v in tj.short(got[0]).items() if v != "VERIFIED"} == tj.CORRECT["struct"]
    for r in got:
        assert r["role_check"] == [] and r["refused"] == {} and r["remarks"] == []
        assert r["join_check"]["differ"] == 0 and r["join_check"]["compared"] > 1000
    assert words(got[0]["roles_not_checked"]) == words(got[1]["roles_not_checked"])
    assert ".return" not in words(got[0])


@pytest.mark.parametrize("d", [0, 1], ids=["d0", "d1"])
def test_same_part_b(tmp_path, d):
    got = [tw.part_b(tmp_path, solver(tmp_path / n, edits), d) for n, edits in (("number", ()), ("void", VOID))]
    table = [{c: v["verdict"] for c, v in r["verdicts"].items()} for r in got]
    assert table[0] == table[1] and set(table[0].values()) <= {"VERIFIED", "TESTED"}, table
    assert ".return" not in words(got[0])


# ---------------------------------------------------------------- planted mistake

WRONG = [("  return e;\n}", "  return q->p / (GAMMA - 1.0f) + 0.5f * q->rho * (q->u[dim] * q->u[dim]);\n}")]


@pytest.mark.parametrize("d", [0, 1])
def test_returned_energy_without_the_transverse_velocity(tmp_path, d):
    """The flux that phys writes is right, only the number it returns is wrong."""
    r = tw.part_a(tmp_path, solver(tmp_path / "s", WRONG), d)
    faults = {n: x for n, x in r["verdicts"].items() if x["verdict"] == "FAULT"}
    assert {"H3", "H4"} <= set(faults), tj.short(r)
    for x in faults.values():
        rows = [row for row in x["paths"].values() if row["verdict"] == "FAULT"]
        assert rows and all(row["witness"] for row in rows)


# ---------------------------------------------------------------- the number is used where a piece is left out

USED = [(ENTRY, "    float e = phys(&w, dim, out);\n    out->f[3] = w.u[dim] * (e + w.p);")]


def test_the_entry_uses_the_number_of_a_piece(tmp_path):
    """phys is then read as a part of the entry function: no symbol of its number is left in what is judged."""
    m = solver(tmp_path / "s", USED)
    S = reading.read(m, 0)
    assert S["refused"] == {}
    entry, uncut = cut(m)
    assert list(uncut) == ["state_to_flux"] and "the number that phys returns is used" in uncut["state_to_flux"]
    assert symbols(m, entry) == []
    r = tw.part_a(tmp_path, m, 0)
    assert {n: v for n, v in tj.short(r).items() if v != "VERIFIED"} == tj.CORRECT["struct"]
    x = tw.part_b(tmp_path, m, 0)
    assert "FAULT" not in {v["verdict"] for v in x["verdicts"].values()} and ".return" not in words(x)


RETURNS = [("static void sample(", "static float sample("),
           ("    star(qr, dim, sr, sm, out);\n  }\n", "    star(qr, dim, sr, sm, out);\n  }\n  return out->f[3];\n"),
           ("    sample(ql, qr, dim, at, sl, sm, sr, out);", "    float e = sample(ql, qr, dim, at, sl, sm, sr, out);\n    out->f[3] = e;")]


def test_the_sampler_is_read_as_a_part_of_the_entry(tmp_path):
    """Its number is used, so it is not left out. `star` in it uses the number of phys, so phys is not left out either."""
    m = solver(tmp_path / "s", RETURNS)
    assert reading.read(m, 0)["refused"] == {}
    entry, uncut = cut(m)
    assert set(uncut) == {"sampler", "state_to_flux"}
    assert symbols(m, entry) == []
    assert set(symbols(m, m["cfile"].extract_paths("face", {"dim": 0}, ["out"], ["estimate", "phys"]))) >= {"phys#1.return"}
    r = tw.part_a(tmp_path, m, 0)
    assert {n: v for n, v in tj.short(r).items() if v != "VERIFIED"} == tj.CORRECT["struct"]
    x = tw.part_b(tmp_path, m, 0)
    assert "FAULT" not in {v["verdict"] for v in x["verdicts"].values()} and ".return" not in words(x)


def symbols(m, entry):
    t = m["cfile"].table
    nodes = [x for p in entry["paths"] for x in [*p.out, *(y for c, _ in p.conditions for y in (c.left, c.right))]]
    return [v for v in t.variables(nodes) if v.endswith(".return")]


def test_an_argument_made_from_a_returned_number_is_not_compared(tmp_path):
    twice = [(ENTRY, "    float e = phys(&w, dim, out);\n    w.p = w.p + 0.0f * e;\n" + ENTRY)]
    S = reading.read(solver(tmp_path / "s", twice), 0)
    assert S["refused"] == {}
    assert [x for x in S["unchecked"] if "it depends on a number that a piece returns" in x and "state_to_flux" in x]


def cut(m, d=0, module=wiring):
    by = {F["function"]: n for n, F in m["pieces"].items() if n != "vacuum_test"}
    E = m["entry"]
    return module._cut(m["cfile"], E, {E["direction"]: d}, by)


SPEED = [("estimate.c", "void estimate(", "float estimate("), ("gas.h", "void estimate(", "float estimate("),
         ("estimate.c", "(ml - mr);\n", "(ml - mr);\n  return right;\n")]
TAKEN = [("    estimate(ql, qr, dim, &sl, &sm, &sr);", "    float fast = estimate(ql, qr, dim, &sl, &sm, &sr);\n    sr = fast;")]


def test_the_number_of_the_estimator(tmp_path):
    """Used: a clear refusal in both parts. Not used: the verdicts are those of the void function."""
    m = solver(tmp_path / "s", TAKEN, SPEED)
    r = tw.part_a(tmp_path, m, 0)
    assert "the number that the estimator estimate returns is used" in r["refused"]["entry"]
    assert set(tj.short(r).values()) == {"UNKNOWN"}
    x = tw.part_b(tmp_path, m, 0)
    assert not {"FAULT", "VERIFIED", "TESTED"} & {v["verdict"] for v in x["verdicts"].values()}
    assert "the number that estimate returns is used" in words(x)
    m = solver(tmp_path / "t", (), SPEED)
    assert reading.read(m, 0)["refused"] == {} and cut(m)[1] == {}


# ---------------------------------------------------------------- the old lines put back

def changed(module, old, new):
    text = Path(module.__file__).read_text()
    assert text.count(old) == 1, (old, text.count(old))
    out = types.ModuleType(module.__name__)
    out.__file__ = module.__file__
    exec(compile(text.replace(old, new), "changed", "exec"), out.__dict__)
    return out


def test_old_line_a_piece_that_returns_a_number_was_refused(tmp_path):
    m = solver(tmp_path / "s")
    old = changed(reading, "F[\"outputs\"], opaque, piece)", "F[\"outputs\"], opaque)")
    assert "returns a value" in old.read(m, 0)["refused"]["state_to_flux"]
    old = changed(wiring, 'F["outputs"], without_return=True)', 'F["outputs"])')
    J = {"m": m, "pieces": {}}
    assert wiring._at(J, "state_to_flux", 0)["returns"] == "float"
    with pytest.raises(Refused, match="returns a value"):
        old._at({"m": m, "pieces": {}}, "state_to_flux", 0)


def test_old_line_the_symbol_stays_in_the_entry(tmp_path):
    m = solver(tmp_path / "s", USED)
    old = changed(wiring, "for c in p.calls if c.result is not None):\n                    raise", "for c in ()):\n                    raise")
    entry, uncut = cut(m, module=old)
    assert uncut == {} and symbols(m, entry) == ["phys#1.return"]


def test_old_line_the_number_of_the_estimator_is_not_noticed(tmp_path):
    m = solver(tmp_path / "s", TAKEN, SPEED)
    old = changed(reading, "for c in p.calls if c.result is not None):\n            raise", "for c in ()):\n            raise")
    try:
        S = old.read(m, 0)
    except Exception as e:                                                  # a crash, or a reading that hides the number
        assert not isinstance(e, Refused)
    else:
        assert "the number that the estimator" not in S["refused"].get("entry", "")
