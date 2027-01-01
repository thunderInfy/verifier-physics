"""The role "scratch" (PROPERTIES.md, "Scratch arguments and further outputs") on scratch_arguments/, where the entry function has work space
and `split` gives the conserved state beside the flux, and on scratch_arguments/struct, with a struct and pointers to one number.

The variants are in scratch_cases.py. Slow (minutes each): -k table.
"""
import json
import os
import shutil
import sys
import time
from pathlib import Path

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import judge  # noqa: E402
import judge_join as jj  # noqa: E402
import mapping  # noqa: E402
import reading  # noqa: E402
import scratch  # noqa: E402
import scratch_cases as sc  # noqa: E402
import test_judge as tj  # noqa: E402
import test_without_const as tw  # noqa: E402
import wiring  # noqa: E402
from cvalues import Refused  # noqa: E402
sys.path[:] = before

H = [f"H{k}" for k in range(1, 8)]
STRUCTS = ("STRUCT", "STRUCT_RIGHT")


def solver(folder, group, name):
    """The mapping of a variant."""
    edits, in_map = getattr(sc, group)[name]
    shutil.copytree(Path(HERE) / "scratch_arguments" / ("struct" if group in STRUCTS else ""), folder)
    for wanted, files in ((edits, sorted(folder.glob("*.[ch]"))), (in_map, [folder / "map.json"])):
        for old, new in wanted:
            [path] = [p for p in files if old in p.read_text()]
            assert path.read_text().count(old) == 1, old
            path.write_text(path.read_text().replace(old, new))
    return mapping.load(str(folder / "map.json"))


def both(folder, group, name, d):
    """(the report of the properties, the report of the joining), with both tables and the times printed."""
    m, start = solver(folder / "s", group, name), time.time()
    a = tw.part_a(folder, m, d)
    middle = time.time()
    b = tw.part_b(folder, m, d)
    print(f"\n{name}, direction {d}: properties {middle - start:.0f} s, joining {time.time() - middle:.0f} s")
    for r in (a, b):
        for n, x in r["verdicts"].items():
            print(f"  {n}: {x['verdict']}  {str(x.get('reason', ''))[:300]}")
    print(json.dumps({k: a[k] for k in ("role_check", "refused", "remarks", "blocked", "roles_not_checked")}, indent=1, default=str))
    return a, b


def params(*groups):
    return [pytest.param(g, n, id=f"{g}-{n}") for g in groups for n in getattr(sc, g)]


SET = "value read before it is set: {} is in {}, which is scratch, so its value from before the call may not be used"
SAID = {        # (group, name): (the function refused, what is said)
    **{("ENTRY", n): ("entry", SET.format("work[0]", "work")) for n in sc.ENTRY},
    ("ENTRY", "vacuum path only"): ("entry", SET.format("q[in]", "work")),
    ("ENTRY", "one component"): ("entry", SET.format("q[3]", "work")),
    ("ENTRY", "left in scratch"): ("entry", SET.format("work[1]", "work")),
    ("PIECE", "flux"): ("state_to_flux", SET.format("u[0]", "u")),
    ("PIECE", "not written, then read"): ("state_to_flux", SET.format("u[3]", "u")),
    ("PIECE", "times zero"): ("state_to_flux", SET.format("u[0]", "u")),
    ("JOINED", "some paths, caller's not set"): ("sampler", "value read before it is set"),
    ("JOINED", "a piece leaves nothing, the entry reads it"): ("entry", "value read before it is set"),
    ("OVERLAP", "with an input"): ("entry", "a struct or array that is written to is passed twice, and u is scratch"),
    ("OVERLAP", "with an output"): ("entry", "a struct or array that is written to is passed twice, and u is scratch"),
    # refused by an older rule, before the overlap is looked at
    ("OVERLAP", "with a part of an input"): ("entry", "on u, which points to one element of an array here"),
    ("MAPPED", "flux and work exchanged"): ("entry", "face never sets work[0]"),
    ("STRUCT", "number, in a piece"): ("sampler", SET.format("ratio[0]", "ratio")),
    ("STRUCT", "number, in the entry"): ("entry", SET.format("ratio[0]", "ratio")),
    ("STRUCT", "member"): ("vacuum_solution", SET.format("w->p", "w")),
    ("STRUCT", "member, by copy of the struct"): ("vacuum_solution", "*w is copied before all of it is set"),
    ("STRUCT", "what the estimator left"): ("entry", "uses what the estimator estimate leaves in scratch span[0]"),
    ("STRUCT", "the estimator reads it"): ("estimator", SET.format("span[0]", "span")),
    ("STRUCT", "a pointer parameter for the estimator"): ("entry", "how many elements ratio has for the opaque estimate is not known"),
    ("STRUCT", "a number twice"): ("entry", "a struct or array that is written to is passed twice"),
}


@pytest.mark.parametrize("group, name", [pytest.param(*k, id="-".join(k)) for k in SAID])
def test_refused_by_the_reading(tmp_path, group, name):
    """For the reason claimed, and the joined reading does not accept it either, where the piece or the value is its business."""
    m = solver(tmp_path / "s", group, name)
    what, said = SAID[group, name]
    for d in (0, 1):
        got = reading.read(m, d)["refused"]
        assert said in got.get(what, ""), got
    if name != "what the estimator left":
        with pytest.raises(Refused):
            wiring.reading_of(m, 0, str(tmp_path / "joined"))


BAD = {
    "const input": "qr is const, so the function only reads it",
    "input": "face never writes to qr; it is an input",
    "input that is written": "the role 'right' is missing",
    "flux": "the role 'flux' is missing",
    "position": "at is passed by value, so the function can leave nothing in it",
    "never touched": "face never writes to work",
    "no role": "no role for the arguments ['work'] of face",
    "output called an input": "u is written by the function",
}


@pytest.mark.parametrize("name", BAD)
def test_refused_by_the_mapping(tmp_path, name):
    with pytest.raises(mapping.BadMapping) as e:
        solver(tmp_path / "s", "MAPPED", name)
    assert BAD[name] in str(e.value)


def test_every_variant_has_a_test():
    table = {("JOINED", n) for n in sc.JOINED} | {("MAPPED", "flux of a piece"), ("MAPPED", "flux of a piece, which is wrong")}
    for g in ("ENTRY", "PIECE", "JOINED", "OVERLAP", "MAPPED", "STRUCT"):
        for n in getattr(sc, g):
            assert (g, n) in SAID or (g == "MAPPED" and n in BAD) or (g, n) in table and (g, n) in TABLES, (g, n)


@pytest.mark.parametrize("group, name", params("ENTRY_RIGHT", "STRUCT_RIGHT"))
def test_right_files_are_read(tmp_path, group, name):
    """Nothing is refused, the compiled functions do not depend on the filling, and every scratch parameter is named in the notes."""
    m = solver(tmp_path / "s", group, name)
    fns = {F["function"] for _, F in scratch.parameters(m)}
    for d in (0, 1):
        S = reading.read(m, d)
        assert S["refused"] == {}
        done = scratch.check(m, S, str(tmp_path / f"s2-{d}"))
        assert set(done) == fns and min(done.values()) >= 60
        said = scratch.notes(m, done)
        assert len(said) == len(fns) and all("NOT JUDGED" in x and "gave the same at" in x for x in said)
        assert sum("Assumed, not checked: it overlaps no input and no output" in x for x in said) == 1
        assert wiring.reading_of(m, d, str(tmp_path / f"j{d}"))["gate"].why is None


def wrong_code(folder, group, name):
    """S2 on a file that S1 refuses: with the formulas of the right file, as if the reader had overlooked the use."""
    right = solver(folder / "right", "STRUCT_RIGHT" if group in STRUCTS else "ENTRY_RIGHT", "nothing changed")
    return solver(folder / "wrong", group, name), reading.read(right, 0)


@pytest.mark.parametrize("group, name, fn", [
    *(("ENTRY", n, "face") for n in ("flux", "times zero", "minus itself", "condition", "divisor", "vacuum path only",
                                     "one component", "written after the read")),
    *(("PIECE", n, "split") for n in sc.PIECE), ("STRUCT", "number, in a piece", "sample"), ("STRUCT", "member", "vacuum")])
def test_the_compiled_function_shows_it_too(tmp_path, group, name, fn):
    """S2 alone, independent of the reader."""
    m, S = wrong_code(tmp_path, group, name)
    with pytest.raises(Refused, match="depends on what is in its scratch parameter before the call"):
        scratch.check(m, S, str(tmp_path / "s2"))


@pytest.mark.parametrize("name", ["condition of nothing", "update", "left in scratch"])
def test_what_the_compiled_function_does_not_show(tmp_path, name):
    """A use that changes nothing in the flux: only S1 refuses it. So S2 alone proves nothing."""
    m, S = wrong_code(tmp_path, "ENTRY", name)
    assert scratch.check(m, S, str(tmp_path / "s2"))["face"] >= 60


def test_a_difference_refuses_the_file(tmp_path, monkeypatch):
    """S2 refuses by itself when S1 sees nothing: the judge then gives no verdict but UNKNOWN."""
    m, S = wrong_code(tmp_path, "ENTRY", "flux")
    monkeypatch.setattr(judge.reading, "read", lambda m, d: S)
    r = judge.judge_direction(m, 0, str(tmp_path / "b"))
    assert set(tj.short(r).values()) == {"UNKNOWN"}
    assert all(x["reason"].startswith("not audited: face depends on what is in its scratch parameter") for x in r["verdicts"].values())


@pytest.mark.parametrize("name, said", [
    ("the sampler gets what split left", "sampler ql[0]: split#1.u[0] has no role"),
    ("the sampler gets the density that split left", "sampler ql[0]: split#1.u[0] has no role"),
    ("a piece leaves u, the next takes it for a state", "state_to_flux q[0]: split#1.u[0] has no role")])
def test_what_one_piece_leaves_is_an_argument_of_another(tmp_path, name, said):
    """Right or wrong, its role is not settled, and (i) and (ii-b) say so. The flux is followed: see the tables."""
    b = tw.part_b(tmp_path, solver(tmp_path / "s", "JOINED", name), 0)["verdicts"]
    assert b["(ii-a)"]["verdict"] == "TESTED"
    assert b["(i)"]["verdict"] == b["(ii-b)"]["verdict"] == "UNKNOWN" and said in b["(i)"]["reason"]


@pytest.mark.parametrize("name, said", [
    ("the flux function gets 1.01 times the density", "state_to_flux q[0]"),
    ("the flux function gets the density by a detour", "state_to_flux q[0]"),
    ("the flux function gets a copy of the state", None)])
def test_a_changed_state_between_the_vacuum_solution_and_its_flux_is_named(tmp_path, name, said):
    """Right or wrong, (i) does not settle it. A copy is the same numbers, so there nothing changes."""
    b = tw.part_b(tmp_path, solver(tmp_path / "s", "JOINED", name), 0)["verdicts"]
    print(name, {k: (v["verdict"], v.get("reason")) for k, v in b.items()})
    assert b["(i)"]["verdict"] == ("UNKNOWN" if said else "VERIFIED")
    assert said is None or said in b["(i)"]["reason"] and "is made from what the vacuum solution wrote" in b["(i)"]["reason"]


# The whole judge. (group, name): the properties that must be FAULT, or () for a right solver
TABLES = {
    ("JOINED", "some paths, caller's wrong"): ("H2", "H3", "H4", "H5", "H6", "H7", "H10", "H15"),
    ("JOINED", "some paths, caller's right"): (),
    ("JOINED", "wrong component"): ("H3", "H4", "H5", "H15"),
    ("JOINED", "wrong component, not used"): (),
    ("JOINED", "a piece leaves u, the next takes it for a state"): ("V1",),
    ("JOINED", "the sampler gets what split left"): ("H1", "H2", "H3", "H4", "H5", "H6", "H7", "H10", "H15"),
    ("JOINED", "the sampler gets the density that split left"): (),
    ("JOINED", "the flux function gets 1.01 times the density"): ("V1",),
    ("JOINED", "the flux function gets the density by a detour"): (),
    ("JOINED", "the flux function gets a copy of the state"): (),
    # the two results of split are exchanged in the mapping: the flux of the entry function is judged from the code all the same
    ("MAPPED", "flux of a piece"): (),
    ("MAPPED", "flux of a piece, which is wrong"): ("H1", "H2", "H3", "V1"),
    ("JOINED", "one piece writes over what the next reads"): ("V1", "V2"),
}


@pytest.mark.parametrize("d", [0, 1])
@pytest.mark.parametrize("group, name", [pytest.param(g, "nothing changed", id=g) for g in ("ENTRY_RIGHT", "STRUCT_RIGHT")])
def test_table_of_a_right_solver(tmp_path, group, name, d):
    a, b = both(tmp_path, group, name, d)
    short = tj.short(a)
    assert "FAULT" not in {*short.values(), *(v["verdict"] for v in b["verdicts"].values())}
    assert {n: short[n] for n in H} == dict.fromkeys(H, "VERIFIED") and jj.reasons(b["verdicts"]) == [] and not a["blocked"]
    assert sum(x.startswith("scratch of") for x in a["notes"]) == len(scratch.parameters(solver(tmp_path / "again", group, name)))


@pytest.mark.parametrize("group, name", [pytest.param(*k, id="-".join(k)) for k in TABLES])
def test_table_of_joined_pieces(tmp_path, group, name):
    a, b = both(tmp_path, group, name, 0)
    short = tj.short(a)
    faults = {n for n, v in short.items() if v == "FAULT"}
    assert faults >= set(TABLES[group, name]) and bool(faults) == bool(TABLES[group, name]), short
    for n in faults:
        rows = [row for row in a["verdicts"][n]["paths"].values() if row["verdict"] == "FAULT"]
        assert rows and all(row["witness"] for row in rows)
    if not faults:
        assert {n: short[n] for n in H} == dict.fromkeys(H, "VERIFIED")
