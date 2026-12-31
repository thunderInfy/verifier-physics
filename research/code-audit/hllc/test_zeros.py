"""The search for exact zeros of the divisors on the path in use (zeros.py; PROPERTIES.md, H13, 31 December 2026).

    uv run --with pycparser --with sympy==1.13.3 python -m pytest -v -rs research/code-audit/hllc/test_zeros.py

`which_zero` computes mL - mR and the two mass fluxes of the averaged estimates by hand, in fractions, without the reader and without textbook.py.
"""
import math
import os
import re
import sys
from fractions import Fraction as Q

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import hunts  # noqa: E402
import judge  # noqa: E402
import judge_join as jj  # noqa: E402
import mapping  # noqa: E402
import own_estimates as own  # noqa: E402
import reading  # noqa: E402
import speeds as sp  # noqa: E402
import wiring as w  # noqa: E402
import witness  # noqa: E402
import zeros  # noqa: E402
sys.path[:] = before

ROE = "Roe average"
# the weighted mean of the kinetic energies in place of the kinetic energy of the mean velocity
MEAN = "0.5f * (um * um + vm * vm)", "0.5f * (wl * (ul * ul + vl * vl) + wr * (ur * ur + vr * vr)) / (wl + wr)"
G = Q(5, 3)


def lab(folder, name, *changes):
    m = mapping.load(own.solver(str(folder), own.c_file(name, *changes)))
    S = reading.read(m, m["directions"][0])
    return m, S, hunts.lab(S, str(folder / "b"))


def matched(name, clipped=False):
    base = next(e for e in sp.ACCEPTED if e.name == name)
    return {"pair": base.outer, "base": base, "clipped": clipped}


def root(x):
    r = Q(math.isqrt(x.numerator), math.isqrt(x.denominator))
    assert r * r == x, f"{x} is not a square"
    return r


def middle(WL, WR, mean, g=G):
    """(u, c2) of SL = u - c, SR = u + c; rational when rhoL/rhoR is a square."""
    s = root(WL[0] / WR[0])                                       # sqrt(rhoL) in units of sqrt(rhoR)
    average = lambda f: (s * f(WL) + f(WR)) / (s + 1)  # noqa: E731
    u, v = average(lambda W: W[1]), average(lambda W: W[2])
    kinetic = lambda W: (W[1] ** 2 + W[2] ** 2) / 2  # noqa: E731
    if mean == "Einfeldt":
        return u, average(lambda W: g * W[3] / W[0]) + s / (2 * (s + 1) ** 2) * (WR[1] - WL[1]) ** 2
    h = average(lambda W: g * W[3] / W[0] / (g - 1) + kinetic(W))
    return u, (g - 1) * (h - (average(kinetic) if mean else (u * u + v * v) / 2))


def which_zero(WL, WR, mean):
    """"mL - mR", or "mL" / "mR" where SL = uL / SR = uR and x/t = 0 lies between S* and that wave (the energy there has p/m); or None."""
    u, c2 = middle(WL, WR, mean)
    is_c = lambda x: x >= 0 and x * x == c2  # noqa: E731
    if is_c((WL[0] * (u - WL[1]) - WR[0] * (u - WR[1])) / (WL[0] + WR[0])):
        return "mL - mR"
    for name, c in (("mL", u - WL[1]), ("mR", WR[1] - u)):
        if is_c(c):                                               # so c is rational here, and S* with it
            mL, mR = WL[0] * (u - c - WL[1]), WR[0] * (u + c - WR[1])
            star = (WR[3] - WL[3] + mL * WL[1] - mR * WR[1]) / (mL - mR)
            if u - c < 0 <= star if name == "mL" else star <= 0 < u + c:
                return name
    return None


def is_zero(WL, WR, mean):
    return which_zero(WL, WR, mean) is not None


def false_ones(S, mean):
    return [W for W in zeros.states(S) if not is_zero(*W, mean)]


# the independent formula itself, at two states worked out by hand
def test_the_check_by_hand():
    assert is_zero((Q(5), Q(-3), Q(0), Q(18)), (Q(5), Q(3), Q(0), Q(18)), False)       # c^2 = a^2 + U^2/3 = 6 + 3 = U^2
    assert is_zero((Q(1), Q(-5), Q(0), Q(15)), (Q(1), Q(5), Q(0), Q(15)), True)        # c^2 = a^2 = 25 = U^2
    assert not is_zero((Q(1), Q(-5), Q(0), Q(15)), (Q(1), Q(5), Q(0), Q(15)), False)
    assert not is_zero((Q(1), Q(5), Q(0), Q(15)), (Q(1), Q(-5), Q(0), Q(15)), True)    # SL = -5, SR = 5: mL - mR = -20
    # c = 2/3, u = 1/3: SR = 1 = uR, S* = -1, so the energy behind the right wave divides by mR = 0
    assert which_zero((Q(45), Q(-1), Q(0), Q(8)), (Q(180), Q(1), Q(0), Q(8)), False) == "mR"


@pytest.mark.parametrize("changes", [(), (MEAN,)], ids=["Roe average", "mean of the kinetic energies"])
def test_the_zeros_are_zeros_and_the_compiled_c_shows_them(tmp_path, changes):
    mean = bool(changes)
    m, S, L = lab(tmp_path, ROE, *changes)
    found = zeros.states(S)
    assert found and not false_ones(S, mean)
    assert {which_zero(*W, mean) for W in found} >= {"mL - mR"}
    assert any(WL[0] != WR[0] for WL, WR in found) and any(WL[2] != WR[2] for WL, WR in found)
    S["matched"] = None if mean else matched(ROE)
    shown = list(hunts.at_zeros(S, L, False))
    assert shown
    for r in shown:
        assert all(any(not math.isfinite(float(x)) for x in r["seen"].outputs[build]) for build in ("audited", "IEEE"))
        assert ("no accepted estimate matched" if mean else "has no value at this state either" if r["WL"][2] == r["WR"][2]
                else "is written for equal transverse velocities") in hunts.classed(S, r)["textbook"]
        assert hunts.classed(S, r)["class"] == (witness.ORDINARY if mean else witness.GAP if r["WL"][2] == r["WR"][2]
                                                else witness.NOT_COMPARED)
    assert shown[0]["WL"][2] == shown[0]["WR"][2]


@pytest.mark.parametrize("name", ["one-sided", "min/max", "Einfeldt", "pressure, linearised", "pressure, two rarefactions",
                                  "pressure, two shocks", "one-sided and Roe", "one wave"])
def test_the_other_estimates(tmp_path, name):
    m, S, L = lab(tmp_path, name)
    found = zeros.states(S)
    if name == "Einfeldt":
        assert found
        assert not false_ones(S, "Einfeldt")
    else:
        assert found == []


@pytest.mark.parametrize("changes", [(), (MEAN,)], ids=["Roe average", "mean of the kinetic energies"])
def test_a_search_that_accepts_a_near_zero_is_caught(tmp_path, monkeypatch, changes):
    """Planted: every guess counts, and it is read as the nearest fraction with a denominator up to 16."""
    monkeypatch.setattr(zeros, "exact", lambda S, WL, WR: True)
    monkeypatch.setattr(zeros, "CLOSE", 0.1)
    monkeypatch.setattr(zeros, "SMALL", 16)
    m, S, L = lab(tmp_path, ROE, *changes)
    false = false_ones(S, bool(changes))
    assert false                                                  # the check by hand sees the plant
    S["zeros"] = false
    S["matched"] = None
    assert list(hunts.at_zeros(S, L, False)) == []                # and rule 6 shows none of them: the C gives finite values


def test_near_zeros_are_refused_by_exact(tmp_path):
    m, S, L = lab(tmp_path, ROE)
    WL, WR = (Q(5), Q(-3), Q(0), Q(18)), (Q(5), Q(3), Q(0), Q(18))
    assert zeros.exact(S, WL, WR)
    for e in (Q(1, 2**10), Q(1, 2**18)):
        assert not zeros.exact(S, (*WL[:3], WL[3] + e), WR)
    assert not zeros.exact(S, (Q(1), Q(-3), Q(0), Q(18, 5)), (Q(1), Q(3), Q(0), Q(18, 5)))     # a zero, but 3.6 is no float


# the verdicts ---------------------------------------------------------------------------------------------------------
def test_the_three_searches(tmp_path, monkeypatch):
    """H13, and H12 and H15 with the reason that the flux has no value. The random states are left out."""
    monkeypatch.setattr(hunts, "pool", lambda *a: ())
    m, S, L = lab(tmp_path, ROE, MEAN)
    S["matched"] = None
    for search in (hunts.h12, hunts.h13, hunts.h15):
        got = [x for _, x in search(S, L)]
        assert got and all("no accepted estimate matched" in x["textbook"] and x["class"] == witness.ORDINARY for x in got)
        if search is not hunts.h13:
            assert all("the flux has no value at the first state" in x["note"] for x in got)


def stopped_early(monkeypatch, L):
    """The search goes on without end after its first state that rule 6 shows. The list has one entry for each time it was begun."""
    exact, begun, search = zeros.exact, [], zeros._search
    enough = []

    def until(S, WL, WR):
        while enough:
            pass
        ok = exact(S, WL, WR)
        if ok and undefined(L, S, (WL, WR))[1] == [True, True]:
            enough.append((WL, WR))
        return ok
    monkeypatch.setattr(zeros, "exact", until)
    monkeypatch.setattr(zeros, "_search", lambda S: begun.append(1) or search(S))
    monkeypatch.setattr(sp, "ZEROS", 3)
    return begun


def test_a_stopped_search_is_used_and_never_begun_again(tmp_path, monkeypatch):
    """What was found before the stop makes H13 a FAULT, at the speeds and in the search on the pool's side."""
    _, _, L = lab(tmp_path / "a", ROE)
    begun, known = stopped_early(monkeypatch, L), {}
    m = mapping.load(own.solver(str(tmp_path / "b"), own.c_file(ROE)))
    (tmp_path / "j").mkdir()
    v = jj.direction(m, 0, str(tmp_path / "j"), 30, 30, known)[0]["H13 at the speeds"]
    assert begun == [1] and v["exact zeros"]["found"] >= 1 and v["exact zeros"]["stopped"]["cause"] == w.LIMIT
    assert v["verdict"] == "FAULT" and "The search for exact zeros was stopped (" in v["reason"]
    S = reading.read(m, m["directions"][0])
    S |= known["zeros"][0]
    S["matched"] = matched(ROE)
    assert list(hunts.at_zeros(S, L, False)) and begun == [1]
    assert "found before that are used" in zeros.stopped(S)
    J = {"m": m, "gate": L["gate"]}
    monkeypatch.setattr(zeros, "missed", lambda *_: None)
    assert jj.not_in_floats(J, S) == "" and begun == [1]
    monkeypatch.setattr(zeros, "missed", lambda *_: (Q(1, 8), None))
    text = jj.not_in_floats(J, S)
    assert "0 scaled states were tried" in text and "The search for exact zeros was stopped (" in text and begun == [1]


# the class of a witness and the order (PROPERTIES.md, "Exact zeros: the class and the order of a witness") ----------------
OTHER = [("(rs * ql->u[other] - ql->rho * ql->u[other])", "(rs * qr->u[other] - ql->rho * ql->u[other])"),
         ("(rs * qr->u[other] - qr->rho * qr->u[other])", "(rs * ql->u[other] - qr->rho * qr->u[other])")]


def finite(x):
    return all(isinstance(y["formula"], list) and all(math.isfinite(float(c)) for c in y["C"]) for y in (x, x["changed"]))


def full(folder, *face):
    """{property: {path: row}} from the ordinary states and the exact zeros together, for the Roe average."""
    m = mapping.load(own.solver(str(folder), own.c_file(ROE), face=list(face)))
    S = reading.read(m, m["directions"][0])
    S["matched"], L, out = matched(ROE), hunts.lab(S, str(folder / "b")), {}
    for name, hunt in (("H12", hunts.h12), ("H13", hunts.h13), ("H15", hunts.h15)):
        found, message = judge.collect(hunt, S, L)
        assert message is None
        kind = "FAULT" if name in judge.FAULTS else "FACT"
        out[name] = judge.decide(kind, [p["k"] for p in S["paths"]], {}, found, None, {}, {})
    return out


def test_the_exact_zeros_do_not_hide_a_mistake(tmp_path):
    """The star state takes the transverse momentum of the other side. Its witness of H15 is finite and comes first, though the
    correct file has undefined ones too; with the right lines back only those are left."""
    wrong, right = full(tmp_path / "wrong", *OTHER), full(tmp_path / "right")
    shown = {k: r for k, r in wrong["H15"].items() if "witness" in r and "class" not in r["witness"]}
    assert len(shown) >= 2 and all(finite(r["witness"]) for r in shown.values())
    first = next(k for k, r in witness.finite_first(wrong["H15"]).items() if r["verdict"] == "FAULT")
    assert first in shown and judge.worst(witness.finite_first(wrong["H15"]))[1].startswith(f"path {first}")
    classes = {n: {x.get("class") for r in right[n].values() for x in r.get("witnesses", [])} for n in right}
    assert classes == dict.fromkeys(right, {witness.GAP, witness.NOT_COMPARED})
    for rows in (*wrong.values(), *right.values()):
        for r in rows.values():
            places = [witness.place(x) for x in r.get("witnesses", [])]
            assert places == sorted(places)
            for x in r.get("witnesses", []):                      # words and field agree; a mistake is named only by "ordinary"
                assert ("class" in x) == ("textbook" in x)
                if x.get("class") == witness.NOT_COMPARED:
                    assert x["textbook"].startswith("not compared with the textbook") and "mistake" not in x["textbook"]
    for out in (wrong, right):                                     # H12 states what the code does. It is no FAULT
        assert judge.worst(out["H12"])[0] == "FACT" and "FAULT" not in {r["verdict"] for r in out["H12"].values()}
        assert judge.worst(out["H13"])[0] == judge.worst(out["H15"])[0] == "FAULT"


@pytest.mark.parametrize("wrong", [True, False])
def test_the_whole_judge_names_a_finite_witness_first(tmp_path, wrong):
    """The same two files from end to end: the path that the record names first has a finite witness if any path has one."""
    rows = judge.judge(own.solver(str(tmp_path), own.c_file(ROE), face=OTHER if wrong else []))["directions"][0]["verdicts"]["H15"]
    assert rows["verdict"] == "FAULT"
    shown = [k for k, r in rows["paths"].items() if "witness" in r and "class" not in r["witness"]]
    assert bool(shown) == wrong
    first = re.match(r"path (estimator [\d.]+|\d+)", rows["reason"])[1]        # "estimator": its own division has no value there
    first = next(k for k in rows["paths"] if str(k) == first)
    assert (first in shown and finite(rows["paths"][first]["witness"])) if wrong else rows["paths"][first]["witness"]["class"]


def test_an_undefined_state_of_the_ordinary_pool_has_a_class(tmp_path, monkeypatch):
    """The pool is one exact zero, and no zeros are solved for. The state without a value may be the changed one."""
    m, S, L = lab(tmp_path, ROE)
    S["matched"] = matched(ROE)
    WL, WR = (Q(5), Q(-3), Q(0), Q(18)), (Q(5), Q(3), Q(0), Q(18))
    across = next((r["WL"], r["WR"]) for r in hunts.at_zeros(S, L, False) if r["WL"][2] != r["WR"][2])
    S["zeros"] = []
    for W, name in ((WL, WR), witness.GAP), (across, witness.NOT_COMPARED):
        r = hunts.at(S, L, *W)
        assert r["f"] is None and hunts.nothing(r)
        monkeypatch.setattr(hunts, "pool", lambda *_, r=r: iter([r]))
        for search in (hunts.h12, hunts.h13, hunts.h15):
            got = [x for _, x in search(S, L)]
            assert got and {x["class"] for x in got} == {name} and all(x["textbook"] for x in got)
    good = hunts.at(S, L, (Q(5), Q(-1), Q(0), Q(18)), (Q(5), Q(1), Q(0), Q(18)))
    bad = hunts.at(S, L, WL, WR)
    assert hunts.classed(S, good) == {}
    assert hunts.classed(S, good, bad) == hunts.classed(S, bad, good) == hunts.classed(S, bad)


def test_the_class_that_comes_first_decides_between_two_states(monkeypatch):
    monkeypatch.setattr(hunts, "nothing", lambda r: r["counts"])
    monkeypatch.setattr(zeros, "class_of", lambda found, WL, WR, g: WL)
    monkeypatch.setattr(zeros, "of_the_textbook", lambda found, WL, WR, g: f"text of {WL}")
    a, b = ({"f": None, "WL": c, "WR": None, "counts": True} for c in (witness.GAP, witness.ORDINARY))
    S = {"g": G}
    assert hunts.classed(S, a, b) == hunts.classed(S, b, a) == {"class": witness.ORDINARY, "textbook": "text of ordinary"}
    assert hunts.classed(S, a, {**b, "counts": False})["class"] == witness.GAP


def test_no_witness_for_a_correct_file(tmp_path, monkeypatch):
    monkeypatch.setattr(hunts, "pool", lambda *a: ())
    m, S, L = lab(tmp_path, "one-sided")
    assert [list(f(S, L)) for f in (hunts.h12, hunts.h13, hunts.h15)] == [[], [], []]


@pytest.mark.parametrize("name, changes, verdict, said, kind", [
    (ROE, (), "FAULT", "not compared with the textbook", witness.NOT_COMPARED),
    (ROE, (MEAN,), "FAULT", "no accepted estimate matched", witness.ORDINARY),
    ("Einfeldt", (), "FAULT", "", None),
    ("one-sided", (), "TESTED", "no division by an exact zero", None)])
def test_h13_at_the_speeds(tmp_path, name, changes, verdict, said, kind):
    m = mapping.load(own.solver(str(tmp_path), own.c_file(name, *changes)))
    for x in jj.judge(m, 30, 30)["directions"].values():
        v = x["verdicts"]["H13 at the speeds"]
        assert v["verdict"] == verdict and said in v["reason"], v["reason"]
        assert ("class" in v) == (verdict == "FAULT") == ("textbook" in v)
        assert kind is None or v["class"] == kind
        assert "mistake" not in v["reason"] or v["class"] == witness.GAP


def test_the_speeds_ask_the_classes_in_order(monkeypatch):
    asked = []

    def division(J, S, rs, zero, found):
        asked.extend(WL for _, WL, _, _ in zero)
        return {"verdict": "FAULT", "reason": "", "witness": {"inputs": {"x": float(zero[0][0]["x"])}}}
    monkeypatch.setattr(sp, "judge_division", division)
    monkeypatch.setattr(sp, "flux_at", lambda S, r: 1 / r["d"])
    monkeypatch.setattr(zeros, "class_of", lambda found, WL, WR, g: WL)
    monkeypatch.setattr(zeros, "of_the_textbook", lambda found, WL, WR, g: f"text of {WL}")
    none = ZeroDivisionError()
    zero = [({"x": Q(k)}, c, None, none) for k, c in enumerate((witness.GAP, witness.NOT_COMPARED))]
    rs = [{"d": 1}, {"d": 0, "env": {"x": Q(7)}, "WL": witness.ORDINARY, "WR": None}]
    row = jj.at_the_speeds({}, {"g": G}, rs, zero, {})
    assert asked == [witness.ORDINARY, witness.NOT_COMPARED, witness.GAP]
    assert row["class"] == witness.ORDINARY and row["textbook"] == "text of ordinary" and row["witness"]["inputs"] == {"x": 7.0}


# zeros that floats miss (PROPERTIES.md, same section) ------------------------------------------------------------------
# the jump of the normal velocity where that of the transverse one is meant: right in direction 0, counted twice in direction 1
TWICE = "ql->u[1 - dim], vr = qr->u[1 - dim]", "ql->u[1], vr = qr->u[1]"


def twice(folder):
    m = mapping.load(own.solver(str(folder), own.c_file(ROE, TWICE)))
    S = reading.read(m, 1)
    return m, S, hunts.lab(S, str(folder / "b"))


def undefined(L, S, W):
    r = hunts.at(S, L, *W)
    return r["seen"].counts, [any(not math.isfinite(float(x)) for x in r["seen"].outputs[b]) for b in ("audited", "IEEE")]


def test_a_zero_that_floats_miss_leads_to_one_they_reach(tmp_path, monkeypatch):
    """The rounded reading says which zeros floats miss. Both builds are asked at every state, and at every scaled one."""
    m, S, L = twice(tmp_path)
    with monkeypatch.context() as c:
        c.setattr(zeros, "SCALES", [])
        plain = list(zeros.states(S))
    assert S["tries"] == 0
    lost = [W for W in plain if zeros.missed(S, *W)]
    assert lost and len(lost) < len(plain)
    for W in lost:                                                # 0 over the reals; a tiny number and a finite flux in the C
        divisor, _ = zeros.missed(S, *W)
        assert zeros.exact(S, *W) and 0 < abs(divisor) < 1e-4 and undefined(L, S, W) == (True, [False, False])
    more = list(zeros.relatives(S, lost))
    assert S["hits"] == len(more) > 0 and S["hits"] <= S["tries"] <= len(zeros.SCALES) * len(lost)
    for W in more:
        assert zeros.exact(S, *W) and undefined(L, S, W)[1] == [True, True]


def test_the_row_of_h13_says_it_too(tmp_path):
    """H13's own row, when it stays UNKNOWN, has the explanation that "H13 at the speeds" has. Without such states: nothing."""
    m, S, L = twice(tmp_path)
    lost = [W for W in zeros.states(S) if zeros.missed(S, *W)]
    J = {"m": m, "S": S, "L": L, "empty": {}}
    for states, there in ((lost, True), ([], False)):
        S |= {"zeros": states, "tries": 0, "hits": 0}
        row = judge.entry(J, "H13", [0], {}, lambda S, L, low=False: iter(()), low=False)
        assert row["verdict"] == "UNKNOWN" and ("the divisor is 0 over the reals but not in floats" in row["reason"]) == there
        assert "0 scaled states were tried" in row["reason"] or not there


def test_no_exact_zero_gives_no_try_and_no_hit(tmp_path):
    m, S, L = lab(tmp_path, "one-sided")
    assert zeros.states(S) == [] and (S["tries"], S["hits"]) == (0, 0)
    for W in ((Q(5), Q(-3), Q(0), Q(18)), (Q(5), Q(3), Q(0), Q(18))), ((Q(5), Q(-1), Q(0), Q(1)), (Q(5), Q(1), Q(0), Q(1))):
        assert zeros.missed(S, *W) is None and list(zeros.relatives(S, [W])) == []


@pytest.mark.parametrize("scaled", [False, True], ids=["no scaled states", "with them"])
def test_the_row_says_what_floats_did(tmp_path, monkeypatch, scaled):
    """Only the zeros that floats miss are given. Alone they leave H13 at the speeds open; a scaled one shows it."""
    solve = zeros.states

    def only(S):
        if "only" not in S:
            with monkeypatch.context() as c:
                c.setattr(zeros, "SCALES", [])
                lost = [W for W in solve(S) if zeros.missed(S, *W)]
            S["tries"] = S["hits"] = 0
            S["zeros"] = S["only"] = lost + (list(zeros.relatives(S, lost)) if scaled else [])
        return S["only"]
    monkeypatch.setattr(zeros, "states", only)
    m = mapping.load(own.solver(str(tmp_path), own.c_file(ROE, TWICE)))
    rows = jj.judge(m, 30, 30)["directions"][1]["verdicts"]        # not m["directions"] = [1]: that is the axis 0 again
    v = rows["H13 at the speeds"]
    assert rows["(ii-d)"]["verdict"] != "VERIFIED"
    if scaled:
        assert v["verdict"] == "FAULT" and v["class"] == witness.ORDINARY and "no accepted estimate matched" in v["reason"]
    else:
        assert v["verdict"] == "UNKNOWN" and "the divisor is 0 over the reals but not in floats" in v["reason"], v["reason"]
        assert "the compiled code computes 2.980232e-07 for it, and 3355443 for the quotient" in v["reason"]
        assert "0 scaled states were tried" in v["reason"]


# H15 with the planted mean --------------------------------------------------------------------------------------------
def test_the_planted_speeds_follow_the_shift():
    """The planted term is the mean of the squares less the square of the mean: a b / (a + b)^2 (uR - uL)^2, and the same for v.
    So it does not change when v is shifted, and H15 holds wherever the flux has a value."""
    import sympy
    a, b, x, y, s = sympy.symbols("a b x y s", positive=True)
    spread = lambda x, y: (a * x**2 + b * y**2) / (a + b) - ((a * x + b * y) / (a + b)) ** 2  # noqa: E731
    assert sympy.simplify(spread(x, y) - a * b / (a + b) ** 2 * (x - y) ** 2) == 0
    # c^2 of the plant is that of the Roe average less (g - 1)/2 of the two spreads; both are free of the shift
    assert sympy.simplify(spread(x + s, y + s) - spread(x, y)) == 0
