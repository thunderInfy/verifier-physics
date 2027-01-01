"""States on the wrong route: a wrong vacuum test must give H3 or V1, a right one nothing, however it is written and rounded.

    uv run --python 3.12 --with pycparser --with sympy==1.13.3 pytest -q -p no:cacheprovider research/code-audit/hllc/test_misrouted.py
"""
import json
import math
import os
import struct
import sys
from collections import Counter
from fractions import Fraction as Q
from random import Random

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import hunts  # noqa: E402
import judge  # noqa: E402
import mapping  # noqa: E402
import misrouted  # noqa: E402
import misrouted_cases as cases  # noqa: E402
import reading  # noqa: E402
from evaluate import Compiled  # noqa: E402
from textbook import V, T  # noqa: E402
sys.path[:] = before


def solver(tmp_path, case, direction=0):
    path = case(str(tmp_path / "s")) if callable(case) else cases.write(str(tmp_path / "s"), *case)
    m = mapping.load(path)
    S = reading.read(m, (m["directions"] or [None])[direction])
    assert S["paths"], S["refused"]
    return S, hunts.lab(S, str(tmp_path / "b"))


def found(hunt, S, L):
    """All witnesses of the hunt."""
    out, message = judge.collect(hunt, S, L)
    assert message is None
    return [x for f in out.values() for x in f.row()["witnesses"]]


def both(S, L):
    return found(hunts.h3, S, L), found(hunts.v1, S, L)


def exact_states(x):
    return [tuple(map(Q, x[side])) for side in ("WL", "WR")]


def number(x):
    return float(Q(x.strip("[]() ").split(",")[0].split(" ")[0]))


def replayed(S, L, x):
    """The compiled C, called again at the inputs of the witness, gives its flux, far from the right one. Returns the ratio of
    uR - uL to the border."""
    C = L["entry"].call(S["map"]["entry"]["function"], x["inputs"])
    assert [repr(c) for c in C[:len(x["C"])]] == x["C"]
    right = [number(e) for e in x["expected"]]
    assert any(abs(c - e) > 1e-3 * max(map(abs, [*C, *right])) for c, e in zip(C, right))
    WL, WR = exact_states(x)
    g = S["g"]
    return (WR[1] - WL[1]) / (2 * (T.sound(WL, g) + T.sound(WR, g)) / (g - 1))


# 1, 2: states without vacuum on the vacuum route ------------------------------------------------------------------------
@pytest.mark.parametrize("name", [*cases.BRACKETS, *cases.LOW])
def test_a_border_too_low_is_a_fault_of_h3(tmp_path, name):
    S, L = solver(tmp_path, {**cases.BRACKETS, **cases.LOW}[name])
    h3, v1 = both(S, L)
    assert h3 and not v1
    for x in h3[:5]:
        assert replayed(S, L, x) < 1
        assert hunts.good(*exact_states(x), Q(x["SL"]), Q(x["SR"]))
    assert L["misrouted"]["without vacuum"]["draws"] <= misrouted.DRAWS and "border" not in L


# 6: states with vacuum on the ordinary route ----------------------------------------------------------------------------
@pytest.mark.parametrize("name", cases.HIGH)
def test_a_border_too_high_is_a_fault_of_v1(tmp_path, name):
    S, L = solver(tmp_path, cases.HIGH[name])
    h3, v1 = both(S, L)
    assert v1 and not h3
    assert all(replayed(S, L, x) >= 1 and x["route"] == "hllc" and x["in_G"] in (True, False) for x in v1[:5])


# 7 ----------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("style", cases.NEVER)
def test_a_vacuum_test_that_is_never_true(tmp_path, style):
    S, L = solver(tmp_path, cases.NEVER[style])
    h3, v1 = both(S, L)
    assert v1 and not h3


@pytest.mark.parametrize("style", cases.EXCHANGED)
def test_a_vacuum_test_with_its_sides_exchanged(tmp_path, style):
    S, L = solver(tmp_path, cases.EXCHANGED[style])
    h3, v1 = both(S, L)
    assert v1 and h3
    assert all(replayed(S, L, x) < 0 for x in h3[:5])


# 3, 9: the border itself ------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("style", cases.STRICT)
def test_greater_for_greater_or_equal_stays_a_fault_of_v1(tmp_path, style):
    S, L = solver(tmp_path, cases.STRICT[style])
    h3, v1 = both(S, L)
    assert not h3 and v1 and all(replayed(S, L, x) == 1 for x in v1) and "border" not in L


# 4, 5 -------------------------------------------------------------------------------------------------------------------
def test_the_wrong_route_with_the_right_flux_is_no_fault(tmp_path):
    S, L = solver(tmp_path, cases.HARMLESS)
    h3, v1 = both(S, L)
    assert h3 == v1 == [] and L["misrouted"]["without vacuum"]["chosen"] > 50


def test_states_on_the_wrong_route_outside_G_are_no_fault(tmp_path):
    S, L = solver(tmp_path, cases.outside)
    h3, v1 = both(S, L)
    n = L["misrouted"]["without vacuum"]
    assert h3 == v1 == [] and n["wrong"] > 1000 and n["draws"] == misrouted.DRAWS
    assert found(hunts.v5, S, L), "the FACT stays"


# 3, 8: right tests ------------------------------------------------------------------------------------------------------
def ulps(x, k):
    """The float k steps from the float x."""
    n = struct.unpack("<i", struct.pack("<f", x))[0]
    n = n if n >= 0 else -(n & 0x7FFFFFFF)
    n += k
    return struct.unpack("<f", struct.pack("<I", n if n >= 0 else 0x80000000 | -n))[0]


def forms(WL, WR, g):
    """Does a vacuum form? Exact: the sign of du (g-1)/2 - aL - aR by squaring, for sound speeds that may be irrational."""
    x, a2, b2 = (WR[1] - WL[1]) * (g - 1) / 2, g * WL[3] / WL[0], g * WR[3] / WR[0]
    rest = x * x - a2 - b2                                       # x >= a + b: x >= 0, rest >= 2 a b
    return x >= 0 and rest >= 0 and rest * rest >= 4 * a2 * b2


def at_the_border(g, n):
    """Pairs of float states on the border of vacuum, and each of their inputs up to 3 steps off, one at a time."""
    rnd = Random("at the border")
    for _ in range(n):
        WL, WR = hunts.gas(g, rnd, 1), hunts.gas(g, rnd, rnd.choice((1, 1, Q(1, 2**7), 2**5)))
        uL = Q(rnd.randint(-96, 32), 16)
        uR = uL + 2 * (T.sound(WL, g) + T.sound(WR, g)) / (g - 1)
        W = [float(x) for x in (WL[0], uL, *WL[2:], WR[0], uR, *WR[2:])]
        yield W
        for i in (0, 1, 3, 4, 5, 7):
            for k in (-3, -2, -1, 1, 2, 3):
                yield [ulps(x, k) if j == i else x for j, x in enumerate(W)]


def c_route(S, folder):
    """The compiled vacuum test alone: does it say vacuum?"""
    F, E = S["map"]["pieces"]["vacuum_test"], S["map"]["entry"]
    G = next(G for G in (E, *S["map"]["pieces"].values()) if G["outputs"])
    C = Compiled(S["cfile"], [G["function"]], [F["function"]], folder, (), None, 
                 hunts.integers(G, S["axis"]) | hunts.integers(F, S["axis"]), G["outputs"])

    def says(WL, WR):
        env = {k: float(x) for k, x in hunts.inputs(F, WL, WR, S["axis"], S["g"], Q(0)).items()}
        return C.check(F["function"], env) == F["one_is_vacuum"]
    return says


@pytest.mark.parametrize("name", cases.RIGHT)
def test_a_right_test_that_rounds_the_other_way_is_no_fault(tmp_path, name):
    S, L = solver(tmp_path, cases.RIGHT[name])
    assert both(S, L) == ([], []) and "border" not in L
    says, other, judged, hits = c_route(S, str(tmp_path / "t")), 0, 0, []
    for W in at_the_border(S["g"], 12):
        WL, WR = tuple(map(Q, W[:4])), tuple(map(Q, W[4:]))
        vacuum = forms(WL, WR, S["g"])
        other += says(WL, WR) != vacuum
        try:
            r = hunts.at(S, L, WL, WR)
        except hunts.Skip:
            continue
        assert (r["route"] == "vacuum") == vacuum
        try:
            hits += list(hunts.v1_at(S, L, *next(hunts.with_flux(S, [r]))) if vacuum else hunts.h3_at(S, L, r, True))
            judged += 1
        except (hunts.NoRoot, StopIteration):                    # an irrational sound speed: the route above is all that is compared
            continue
    print(f"{name}: the C takes the other route at {other} of {12 * 37} states, {judged} judged")
    assert hits == [] and other >= 10 and judged >= 100


# 9: constants rounded on their own --------------------------------------------------------------------------------------
@pytest.mark.parametrize("name", cases.ROUNDED)
def test_a_constant_rounded_on_its_own_is_a_remark(tmp_path, name):
    S, L = solver(tmp_path, cases.ROUNDED[name])
    assert both(S, L) == ([], [])


def test_without_the_rule_a_rounded_constant_would_be_a_fault(tmp_path, monkeypatch):
    S, L = solver(tmp_path, cases.ROUNDED["struct, du >= k (aL + aR), 3.0000002f"])
    assert both(S, L) == ([], []) and L["border"]["states"] > 0
    monkeypatch.setattr(hunts, "rounded_border", lambda *_: False)
    assert found(hunts.v1, S, L)


def test_a_border_off_by_a_little_more_is_a_fault(tmp_path):
    S, L = solver(tmp_path, cases.test("struct", "du >= 3.00001f * (al + ar)"))
    assert both(S, L)[1]


# the search itself ------------------------------------------------------------------------------------------------------
def test_no_vacuum_route_costs_nothing(tmp_path, monkeypatch):
    S, L = solver(tmp_path, ("struct", []))
    S["paths"] = [p for p in S["paths"] if p["route"] == "hllc"]
    monkeypatch.setattr(misrouted, "draw", None)
    assert [list(misrouted.select(S, L, v, lambda *_: True)) for v in (False, True)] == [[], []]


def test_the_choice_is_the_same_each_time_and_ends_early_without_a_wrong_route(tmp_path):
    S, L = solver(tmp_path, cases.BRACKETS["struct, 2/(g-1) only on aL"])
    a, b = (list(misrouted.select(S, {}, False, lambda *_: True)) for _ in "ab")
    assert a == b and a
    assert list(misrouted.select(S, L, True, lambda *_: True)) == [] and L["misrouted"]["with vacuum"]["draws"] == misrouted.FIRST


def test_the_draws_are_floats_with_rational_sound_speeds_on_the_right_side():
    for g in (Q(5, 3), Q(7, 5)):
        for vacuum in (False, True):
            rnd, n, right = Random(1), 0, 0
            for _ in range(3000):
                WL, WR, _ = misrouted.draw(rnd, g, vacuum)
                E = [tuple(map(Q, W)) for W in (WL, WR)]
                n += all(struct.unpack("<f", struct.pack("<f", x))[0] == x for x in (*WL, *WR))
                right += V.forms(*E, g, *(T.sound(W, g) for W in E)) == vacuum
            assert n > 2700 and right > 2700


def test_the_judge_writes_the_remark_and_the_counts(tmp_path):
    path = cases.write(str(tmp_path / "s"), *cases.ROUNDED["plain, du >= k (aL + aR), 5.0000005f"])
    m = mapping.load(path)
    r = judge.judge_direction(m, (m["directions"] or [None])[0], str(tmp_path))
    said, = [x for x in r["remarks"] if "rounded constant at the border" in x]
    assert "within about 2^-20" in said
    C, want = [[number(x) for x in part.split(", ")] for part in said.split("flux of the C: ")[1].split(", expected: ")]
    assert len(C) == len(want) >= 3 and all(map(math.isfinite, want)) and C != want
    assert r["wrong_route"]["without vacuum"]["draws"] and "FAULT" not in {v["verdict"] for k, v in r["verdicts"].items() if k in ("H3", "V1")}
    json.dumps(r["wrong_route"])


# V3 and H13 on the vacuum route ------------------------------------------------------------------------------------------
def test_a_negative_base_without_vacuum_is_a_fault_of_h13(tmp_path):
    """A power of a negative number that only a state without vacuum reaches, on the vacuum route. The exact exponent is whole, so the
    formula has a value there, but the stored one is not and the compiled C gives no number."""
    S, L = solver(tmp_path, cases.NEGATIVE_BASE)
    h13 = [x for x in found(hunts.h13, S, L) if "negative number" in x["undefined"]]
    assert h13 and found(hunts.v3, S, L) == []
    for x in h13:
        C = L["entry"].call(S["map"]["entry"]["function"], x["inputs"])
        assert [repr(c) for c in C[:len(x["C"])]] == x["C"] and not all(map(math.isfinite, C))
        WL, WR = exact_states(x)
        assert not forms(WL, WR, S["g"]) and WL[1] < -3 * T.sound(WL, S["g"])


def test_the_same_file_with_the_right_vacuum_test_has_no_fault(tmp_path):
    S, L = solver(tmp_path, cases.NEGATIVE_BASE_RIGHT)
    assert all(found(hunt, S, L) == [] for hunt in (hunts.h13, hunts.v3, hunts.h3, hunts.v1, hunts.v5))


@pytest.mark.parametrize("name, verdict", [("NEGATIVE_BASE", "FAULT"), ("NEGATIVE_BASE_RIGHT", None)])
def test_the_judge_gives_the_fault_to_h13_and_not_to_v3(tmp_path, name, verdict):
    m = mapping.load(cases.write(str(tmp_path / "s"), *getattr(cases, name)))
    r = judge.judge_direction(m, (m["directions"] or [None])[0], str(tmp_path))
    got = {k: v["verdict"] for k, v in r["verdicts"].items()}
    print(got)
    assert got["V3"] != "FAULT" and (got["H13"] == "FAULT" if verdict else "FAULT" not in got.values())


def test_every_state_belongs_to_exactly_one_of_v3_and_h13(tmp_path, monkeypatch):
    """The states that each of the two searches looks at, against the exact condition of rule 10, asked here by squaring."""
    S, L = solver(tmp_path, cases.LOW["struct, 10% too low"])
    seen = []
    monkeypatch.setattr(hunts, "stored_power", lambda S, r: seen.append((r["WL"], r["WR"])))
    assert found(hunts.v3, S, L) == []
    of_v3, seen = seen, []
    monkeypatch.setattr(hunts, "stored_power", lambda S, r: seen.append((r["WL"], r["WR"])))
    assert found(hunts.h13, S, L) == []
    border = [2 * (T.sound(WL, S["g"]) + T.sound(WR, S["g"])) / (S["g"] - 1) == WR[1] - WL[1] for WL, WR in of_v3]
    assert len(of_v3) > 300 and len(seen) > 900 and sum(border) > 50
    assert all(forms(*x, S["g"]) for x in of_v3) and not any(forms(*x, S["g"]) for x in seen)


def test_the_border_belongs_to_v3_and_a_state_below_it_to_h13():
    rnd = Random("one of the two")
    for g in (Q(5, 3), Q(7, 5)):
        for _ in range(300):
            WL, WR = hunts.gas(g, rnd, 1), hunts.gas(g, rnd, 1)
            aL, aR = T.sound(WL, g), T.sound(WR, g)
            for off in (-1, -Q(1, 2**60), 0, Q(1, 2**60), 1):
                E = WR[0], WL[1] + 2 * (aL + aR) / (g - 1) + off, *WR[2:]
                assert V.forms(WL, E, g, aL, aR) == forms(WL, E, g) == (off >= 0)


def test_v5_reports_the_flux_of_the_c_and_the_expected_one(tmp_path):
    """Also outside G, where a wrong flux behind a wrong vacuum test is no FAULT: the record is then all there is."""
    S, L = solver(tmp_path, cases.EXCHANGED["struct"])
    v5 = [x for x in found(hunts.v5, S, L) if x["route"] == "vacuum"]
    assert v5 and all(len(x["C"]) == len(x["expected"]) == 4 and x["exact"] == "vacuum does not form" for x in v5)
    S, L = solver(tmp_path / "high", cases.HIGH["struct, twice too high"])
    v5 = [x for x in found(hunts.v5, S, L) if x["route"] == "hllc"]
    assert v5 and all(len(x["C"]) == len(x["expected"]) == 4 and x["exact"] == "vacuum forms" for x in v5)


# the roles of the vacuum test in the mapping ------------------------------------------------------------------------------
def exchanged(path, *pairs):
    """The mapping with the roles of these arguments of the vacuum test exchanged."""
    with open(path) as f:
        m = json.load(f)
    a = m["pieces"]["vacuum_test"]["arguments"]
    for x, y in pairs:
        a[x], a[y] = a[y], a[x]
    with open(path, "w") as f:
        json.dump(m, f)
    return path


SOUND = ("rl", "rr"), ("pl", "pr")                               # density and pressure, so aL and aR


@pytest.mark.parametrize("name, pairs, wrong", [
    ("plain, 2/(g-1) only on aL", (), False), ("plain, 2/(g-1) only on aR", (), False), ("struct, 2/(g-1) only on aL", (), False),
    ("array, 2/(g-1) only on aL", (), False), ("plain, 10% too low", (), False),
    ("plain, 2/(g-1) only on aL", SOUND, True), ("plain, 2/(g-1) only on aR", SOUND, True),
    ("plain, du >= 2 (aL + aR) / (g-1)", (), False), ("plain, du >= 2 (aL + aR) / (g-1)", SOUND, False),      # symmetric: the same test
    ("plain, du >= 2 (aL + aR) / (g-1)", SOUND[:1], True), ("plain, du >= 2 (aL + aR) / (g-1)", (*SOUND, ("ul", "ur")), True)])
def test_wrong_roles_are_named_and_a_rounded_border_is_not(tmp_path, name, pairs, wrong):
    case = {**cases.BRACKETS, **cases.LOW, **cases.RIGHT}[name]
    S, L = solver(tmp_path, lambda folder: exchanged(cases.write(folder, *case), *pairs))
    seen = Counter()
    said = hunts.vacuum_roles(S, L, str(tmp_path / "t"), seen)
    print(name, pairs, dict(seen))
    assert bool(said) == wrong and (seen["wrong"] > 10) == wrong and seen["states"] > 1000


def test_states_on_the_border_of_the_codes_own_test_are_not_wrong_roles(tmp_path, monkeypatch):
    """uR - uL = 3 aL + aR, where this wrong test has its border: exactly read it says vacuum, the compiled one not always."""
    S, L = solver(tmp_path, cases.BRACKETS["struct, 2/(g-1) only on aL"])

    def pool(S, L, kind):
        rnd = Random(f"own border {kind}")
        for _ in range(60):
            WL, WR = hunts.gas(S["g"], rnd, 1), hunts.gas(S["g"], rnd, 1)
            WR = WR[0], WL[1] + 3 * T.sound(WL, S["g"]) + T.sound(WR, S["g"]), *WR[2:]
            try:
                yield hunts.at(S, L, WL, WR)
            except hunts.Skip:
                continue
    monkeypatch.setattr(hunts, "pool", pool)
    seen = Counter()
    assert hunts.vacuum_roles(S, L, str(tmp_path / "t"), seen) == [] and seen["rounded"] >= 10, seen
    monkeypatch.setattr(hunts, "tips", lambda *_: False)
    assert f"at {seen['rounded']} of" in hunts.vacuum_roles(S, L, str(tmp_path / "t2"))[0]
