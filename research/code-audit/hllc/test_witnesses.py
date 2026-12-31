"""The witnesses that the judge keeps for one path and one property (witness.Found): how many, in which order, and that calling the
compiled function with the stored `inputs` gives the stored `C`, bit for bit.

    uv run --with pycparser --with sympy==1.13.3 python -m pytest -v -rs research/code-audit/hllc/test_witnesses.py
"""
import copy
import os
import sys

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import hunts  # noqa: E402
import judge  # noqa: E402
import mapping  # noqa: E402
import own_estimates as own  # noqa: E402
import reading  # noqa: E402
import speeds as sp  # noqa: E402
import wiring as w  # noqa: E402
import witness  # noqa: E402
sys.path[:] = before

STAR = "float m = ql->rho * (sl - ul);\n    float rs = m / (sl - sm);"
FLOOR = STAR, "float m = ql->rho * (sl - ul);\n    float rs = fmaxf(m / (sl - sm), 1.0f);"        # not in the mapping
TRANSVERSE = "(rs * ql->u[other] - ql->rho * ql->u[other])", "(0.0f - ql->rho * ql->u[other])"
SAMPLE = "    sample(ql, qr, dim, at, sl, sm, sr, out);\n"
SWAP = SAMPLE, "    sample(ql, qr, dim, at, sr, sm, sl, out);\n"


# the list -------------------------------------------------------------------------------------------------------------
def test_the_first_twenty_and_the_number_of_all():
    x = witness.Found()
    for k in range(57):
        x.add(k)
    row = x.row()
    assert row == {"witness": 0, "witnesses": list(range(20)), "witnesses seen": 57}
    assert judge.kept({3: row, 4: {"verdict": "UNKNOWN"}}) == ["witnesses: 20 kept of 57 seen, path 3"]


def test_a_finite_witness_found_last_is_kept_and_first():
    x = witness.Found()
    many = [{"n": k, "class": c} for k, c in enumerate([witness.GAP, witness.NOT_COMPARED, witness.ORDINARY] * 10)]
    for y in [*many, {"n": 30}, {"n": 31}]:
        x.add(y)
    row = x.row()
    assert row["witness"] == {"n": 30} and row["witnesses seen"] == 32 and len(row["witnesses"]) == witness.KEEP
    assert [y["n"] for y in row["witnesses"]] == [30, 31, *range(2, 30, 3), *range(1, 24, 3)]


def test_between_paths_a_finite_witness_is_named_first():
    rows = {1: {"verdict": "FAULT", "reason": "x", "witness": {"class": witness.GAP}}, 2: {"verdict": "UNKNOWN", "reason": "y"},
            3: {"verdict": "FAULT", "reason": "x", "witness": {"class": witness.ORDINARY}}, 4: {"verdict": "FAULT", "reason": "x", "witness": {"n": 1}}}
    assert list(witness.finite_first(rows)) == [2, 4, 3, 1]
    assert judge.worst(rows) == ("FAULT", "path 1, 3, 4: x")
    assert judge.worst(witness.finite_first(rows)) == ("FAULT", "path 4, 3, 1: x")


def hunt(*found, why=None, then=None):
    def f(S, L):
        yield from found
        if then:
            raise then
        return why
    return f


@pytest.mark.parametrize("why, on_7, on_8", [(None, None, None), ("it ends early", "it ends early", "it ends early"),
                                             ({8: "8 ends early"}, None, "8 ends early")])
def test_collect(why, on_7, on_8):
    a, b, c = {"n": 1}, {"n": 2}, {"n": 3}
    found, message = judge.collect(hunt((7, a), (8, b), (7, c), why=why), None, None)
    assert message is None and list(found) == [7, 8]
    assert found[7].kept == [a, c] and found[7].kept[0] is a and found[8].kept == [b]
    assert [found[k].row().get("witnesses seen is a lower bound") for k in (7, 8)] == [on_7, on_8]


def test_a_search_that_is_stopped_gives_a_lower_bound():
    found, message = judge.collect(hunt((7, {}), (7, {}), then=judge.P.Late("time limit of 60 s reached")), None, None)
    row = found[7].row()
    assert row["witnesses seen"] == 2 and row["witnesses seen is a lower bound"] == message
    assert "2 kept of at least 2 seen (" in witness.how_many(row) and "time limit" in witness.how_many(row)


# two mistakes ---------------------------------------------------------------------------------------------------------
def lab(folder, *face):
    m = mapping.load(own.solver(str(folder), own.c_file("min/max"), face=face))
    S = reading.read(m, m["directions"][0])
    return S, hunts.lab(S, str(folder / "b"))


def flux(L, env):
    G = L["gate"]
    out = dict(zip(G.order, G.run("audited", env)[0]))
    return [out[n] for n in G.names]


@pytest.mark.parametrize("name", ["h3", "h4"])
def test_a_floor_and_a_second_mistake_on_one_path(tmp_path, name):
    """The cause of a witness: with only this mistake left in the code, the same inputs still give another flux."""
    S, L = lab(tmp_path / "both", FLOOR, TRANSVERSE)
    right, floor, second = (lab(tmp_path / n, *x)[1] for n, x in (("right", ()), ("floor", [FLOOR]), ("second", [TRANSVERSE])))
    found, message = judge.collect(getattr(hunts, name), S, L)
    assert message is None and len(found) == 1
    (x,) = found.values()

    def causes(y):
        good = flux(right, y["inputs"])
        assert [repr(v) for v in flux(L, y["inputs"])] == y["C"]
        return {n for n, one in (("floor", floor), ("second", second))
                if any(abs(p - q) > 1e-4 * (1 + abs(q)) for p, q in zip(flux(one, y["inputs"]), good))}
    of = [causes(y) for y in x.kept]
    assert len(of) == witness.KEEP < x.seen and len(of[0]) == 1                       # the first shows one of the two
    assert {"floor"} in of and {"second"} in of
    assert ("at least" in witness.how_many(x.row())) == (name == "h4")               # it tries 26 states of a path


# inputs ---------------------------------------------------------------------------------------------------------------
def witnesses(x, at=()):
    """(where, the dict) of each part of the record with a flux of the C at a state."""
    if isinstance(x, dict):
        if "C" in x and "WL" in x:
            yield at, x
        for k, y in x.items():
            yield from witnesses(y, (*at, k))
    elif isinstance(x, list):
        for k, y in enumerate(x):
            yield from witnesses(y, (*at, k))


def audited(folder, monkeypatch, path):
    """The record of direction 0 and the number of witnesses of each kind, all of them called again in a new build."""
    monkeypatch.setattr(hunts, "SIZE", dict.fromkeys(hunts.SIZE, 60))
    load = mapping.load

    def one(p):
        m = load(p)
        m["directions"] = m["directions"][:1]
        return m
    monkeypatch.setattr(mapping, "load", one)
    r = judge.judge(path)["directions"][0]
    m = load(path)
    J, kinds = w.reading_of(m, m["directions"][0], str(folder / "again")), {}
    for where, x in witnesses({"joining": r["joining"], "verdicts": r["verdicts"]}):
        assert "inputs" in x, where
        C = w.call(J, x.get("build", "audited"), x["inputs"])
        assert [repr(v) for v in C[:len(x["C"])]] == [v if isinstance(v, str) else repr(v) for v in x["C"]], where
        kind = where[1] if where[0] == "joining" else next((k for k in ("mirrored", "changed", "other_side", "before", "after", "with_floors")
                                                            if k in where), "one state")
        kinds[kind] = kinds.get(kind, 0) + 1
    rows = [x for part in (r["joining"], *(v.get("paths", {}) for v in r["verdicts"].values())) for x in part.values() if "witnesses" in x]
    rows += [v["with_floors"] for v in r["verdicts"].values() if "witnesses" in v.get("with_floors", {})]
    for x in rows:
        assert x["witness"] == x["witnesses"][0] and len(x["witnesses"]) == min(witness.KEEP, x["witnesses seen"])
    print(kinds)
    return r, kinds


def test_inputs_of_a_one_sided_mistake(tmp_path, monkeypatch):
    _, kinds = audited(tmp_path, monkeypatch, own.solver(str(tmp_path / "c"), own.c_file("min/max"), face=[FLOOR, TRANSVERSE]))
    assert {"one state", "mirrored", "changed", "other_side", "before", "after"} <= set(kinds)


def test_inputs_of_a_floor_of_the_mapping(tmp_path, monkeypatch):
    path = os.path.join(own.STRUCT, "..", "floor", "map.json")
    _, kinds = audited(tmp_path, monkeypatch, path)
    assert "with_floors" in kinds


def test_inputs_of_a_wrong_joining(tmp_path, monkeypatch):
    r, kinds = audited(tmp_path, monkeypatch, own.solver(str(tmp_path / "c"), own.c_file("min/max"), face=[SWAP]))
    b = r["joining"]["(ii-b)"]
    assert b["verdict"] == "FAULT" and kinds["(ii-b)"] >= witness.KEEP
    sizes = [max(abs(p - q) for p, q in zip(x["C"], x["intended"])) for x in b["witnesses"]]
    assert all(sizes) and len({tuple(x["inputs"].items()) for x in b["witnesses"]}) == len(b["witnesses"])   # one for each state
    copies = [v for v in r["joining"].values() if v.get("witnesses from") == "(ii-b)"]
    assert copies and all(v["verdict"] == "FAULT" and v["witnesses"] == b["witnesses"] for v in copies)


def test_inputs_of_wrong_speeds(tmp_path, monkeypatch):
    r, kinds = audited(tmp_path, monkeypatch, own.solver(
        str(tmp_path / "c"), own.c_file(*own.SWAPS["outputs: SL and SR, after S* is computed"][:1],
                                        *own.SWAPS["outputs: SL and SR, after S* is computed"][1])))
    for c in ("(ii-c)(1)", "(ii-c)(2)", "(ii-d)"):
        assert r["joining"][c]["verdict"] == "FAULT" and kinds[c] > 1, c


# the states after the first witness of part B -------------------------------------------------------------------------
class Counted:
    """What all_witnesses needs of a gate."""
    number_blocked = 0

    def aside(self):
        return copy.copy(self)


def test_the_states_after_the_first_witness_do_not_block():
    J = {"gate": Counted(), "est gate": None, "cache": {}}

    def shows(J, r):
        J["cache"][r] = r
        J["gate"].number_blocked += r == 3
        return {"n": r} if r % 2 else None
    row = sp.all_witnesses(J, range(6), shows)
    assert [x["n"] for x in row["witnesses"]] == [1, 3, 5] and row["witness"] == {"n": 1}
    assert row["states after the first witness where our reading is not the C"] == 1
    assert J["gate"].number_blocked == 0 and list(J["cache"]) == [0, 1]                 # as when the search ended at the first
    assert sp.all_witnesses(J, [0, 2], shows) is None


def test_a_stop_after_the_first_witness():
    def shows(J, r):
        if r == 2:
            raise ValueError("planted stop")
        return {"n": r}
    J = {"gate": Counted(), "cache": {}}
    row = sp.all_witnesses(J, [1, 2, 3], shows)
    assert row["witnesses seen"] == 1 and "planted stop" in row["witnesses seen is a lower bound"]
    with pytest.raises(ValueError):                                                    # before the first it stops the check, as it did
        sp.all_witnesses(J, [2, 1], shows)


def test_a_gate_aside_leaves_the_gate_alone(tmp_path):
    S, L = lab(tmp_path)
    G = L["gate"]
    env = next(iter(hunts.pool(S, L, "any")))["inputs"]
    was = G.states, G.number_blocked, len(G.memo), list(G.blocked), list(G.doubtful)
    other = G.aside()
    other.memo.clear()
    assert other.see(env).C == G.see(env).C
    other.blocked.append("x")
    other.doubtful.append("x")
    other.number_blocked += 1
    assert (G.states, G.number_blocked, len(G.memo), G.blocked, G.doubtful) == was
