"""Speeds that cannot cross, shown side by side (PROPERTIES.md, (ii-a)): the proof, and changed codes that it must not accept.

The entry function clips SL > 0 and SR < 0 to 0, so it has paths that ask for both. For each changed code a state is searched
that crosses, and the formulas read from the code are evaluated there: where one crosses, the rule must say "not shown"."""
import json
import os
import sys
import time
from fractions import Fraction as Q
from itertools import product

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import judge_join as jj  # noqa: E402
import mapping  # noqa: E402
import own_estimates as own  # noqa: E402
import reading  # noqa: E402
import sides  # noqa: E402
import speeds as sp  # noqa: E402
import wiring as w  # noqa: E402
from cvalues import exact_view  # noqa: E402
from sympy import QQ, Poly  # noqa: E402
sys.path[:] = before

CALL = "    estimate(ql, qr, dim, &sl, &sm, &sr);\n"
CLIP = CALL + "    if (sl > 0.0f) sl = 0.0f;\n    if (sr < 0.0f) sr = 0.0f;\n"
FAN = "pressure, two rarefactions"
WIDER = "(GAMMA + 1.0f) / (2.0f * GAMMA) * (ps / p - 1.0f)"


def read(folder, *changes, name=FAN):
    m = mapping.load(str(own.solver(folder, own.c_file(name, *changes), face=[(CALL, CLIP)])))
    return m, reading.read(m, 0)


def crossing(S):
    """The conditions, in the exact view, of each entry path that asks for SL > 0 and SR < 0, for each path of the estimator."""
    t = S["table"]
    for p in S["paths"]:
        role = {x: r for r, x in p.get("symbols", {}).items()}
        asked = {(c[0], role.get(c[1])) for c in p["conds"] if t.nodes[c[2]] == ("num", 0)}
        if p["route"] == "hllc" and {(">", "SL"), ("<", "SR")} <= asked:
            for e in S["est"][p["est"]]["paths"]:
                put = {x: e["role"][r] for r, x in p["symbols"].items()}
                yield [*e["conds"], *((c[0], *exact_view(t, t.substitute(list(c[1:3]), put)), c[3]) for c in p["conds"])]


def shown(S):
    rows = list(crossing(S))
    assert rows
    return [sides.no_state(S, x) for x in rows]


def crosses(S):
    """(u, rhoR, pR) of a state without vacuum with SL > SR, by the formulas of the code, or None. Left is (1, u, 0, 1)."""
    g = S["g"]
    for share, pr, rr in product((Q(1, 2), Q(3, 4), Q(1), Q(3, 2), Q(2), Q(4), Q(9), Q(-1)), (Q(1), Q(1, 100), Q(100)), (Q(1), Q(100), Q(1, 100))):
        u = Q(round(float(share) * 1024 * (float(g) ** .5 + float(g * pr / rr) ** .5)), 1024)      # uL - uR = 2 u
        WL, WR = (Q(1), u, Q(0), Q(1)), (rr, -u, Q(0), pr)
        try:
            r = sp.read_at(S, sp.entry_env(S, WL, WR), WL, WR)
        except ZeroDivisionError:
            continue
        if r and r["SL"] > r["SR"]:
            return u, rr, pr
    return None


def test_the_estimate_with_two_rarefactions(tmp_path):
    _, S = read(tmp_path)
    assert all(shown(S)) and crosses(S) is None


WRONG = {
    "exponent of the last power": [("1.0f / z)", "2.0f)")],
    "exponent of the pressures": [("float z = (GAMMA - 1.0f) / (2.0f * GAMMA)", "float z = (GAMMA - 1.0f) / GAMMA")],
    "factor in q": [(WIDER, "(GAMMA - 1.0f) / (2.0f * GAMMA) * (ps / p - 1.0f)")],
    "left side not widened": [("left = ul - al * fl;", "left = ul - al;")],
    "right side not widened": [("right = ur + ar * fr;", "right = ur + ar;")],
    "uL and uR exchanged in p*": [("fan(ul, pl, al, ur, pr, ar)", "fan(ur, pl, al, ul, pr, ar)")],
    "factor of uR - uL": [("0.5f * (GAMMA - 1.0f) * (ur - ul)", "0.25f * (GAMMA - 1.0f) * (ur - ul)")],
}


@pytest.mark.parametrize("name", list(WRONG))
def test_a_code_whose_speeds_cross_is_not_shown_empty(tmp_path, name):
    _, S = read(tmp_path, *WRONG[name])
    state = crosses(S)
    print(name, "crosses at u, rhoR, pR =", state and [float(x) for x in state])
    assert not all(shown(S))
    assert state is not None, "no state that crosses was found: the control shows a refusal only"


@pytest.mark.parametrize("floor", ["1.0e-6f", "3.0f"])
def test_a_floor_on_the_pressure(tmp_path, floor):
    """It only raises p*, so the speeds do not cross either. The rule has no relation between p* and D there: not shown."""
    _, S = read(tmp_path, (own.OUTER, f"  ps = fmaxf(ps, {floor});\n" + own.OUTER))
    got = shown(S)
    print(got)
    assert crosses(S) is None and False in got


@pytest.mark.parametrize("name", ["pressure, linearised", "min/max"])
def test_another_estimate_says_nothing(tmp_path, name):
    _, S = read(tmp_path, name=name)
    assert not any(shown(S))


@pytest.mark.parametrize("g, tried", [("7/5", True), ("1.40000001", False), ("1.666667", False)])
def test_a_g_with_many_digits_is_refused(tmp_path, monkeypatch, g, tried):
    """With g = 1.40000001 the power z = (g - 1) / (2 g) has a denominator far above LARGEST. The answer is "not shown", at once:
    the part whose work grows with N is not entered. With g = 7/5 (N = 7) it is."""
    path = own.solver(tmp_path, own.c_file(FAN), face=[(CALL, CLIP)], g=g)
    text = (tmp_path / "gas.h").read_text()
    (tmp_path / "gas.h").write_text(own.changed(text, ("(5.0f / 3.0f)", f"({float(Q(g))!r}f)")))
    S, asked = reading.read(mapping.load(str(path)), 0), []
    real = sides.contradiction
    monkeypatch.setattr(sides, "contradiction", lambda *a: asked.append(a[-1]) or tried and real(*a))
    rows = list(crossing(S))[:1 if tried else None]
    start = time.process_time()
    got = [sides.no_state(S, x) for x in rows]
    seconds = time.process_time() - start
    print(g, got, asked, seconds)
    assert tried or seconds < 5
    assert rows and bool(asked) == tried and all(n <= sides.LARGEST for n in asked)
    assert all(got) if tried else not any(got)


NO_ROUTE = ("  if (empties(ql, qr, dim)) {\n    vacuum(ql, qr, dim, at, out);\n  } else {\n", "  {\n")
TURNED = ("  float ps = fan(ul, pl, al, ur, pr, ar);\n" + own.OUTER,
          "  if (ur - ul >= 2.0f * (al + ar) / (GAMMA - 1.0f)) {\n    left = ur + ar;\n    right = ul - al;\n  } else {\n"
          "  float ps = fan(ul, pl, al, ur, pr, ar);\n" + own.OUTER + "\n  }")


@pytest.mark.parametrize("route", [True, False])
def test_a_crossing_that_only_vacuum_reaches(tmp_path, route):
    """Two rarefactions, but where vacuum forms SL = uR + aR > 0 > uL - aL = SR. The proof side by side covers the states without
    vacuum. In a file without a vacuum route the others reach the estimator: the entry path with both clips is not empty."""
    with open(os.path.join(own.STRUCT, "map.json")) as f:
        pieces = {n: x if route or not n.startswith("vacuum") else "none" for n, x in json.load(f)["pieces"].items()}
    path = own.solver(tmp_path, own.c_file(FAN, TURNED), face=[(CALL, CLIP), *(() if route else (NO_ROUTE,))], pieces=pieces)
    m = mapping.load(str(path))
    S, J = reading.read(m, 0), w.reading_of(m, 0, str(tmp_path))
    J["S"] = S
    got = [w._empty(J, S, "entry", (), i, p, False) for i, p in enumerate(J["entry"]["paths"])]
    print(got, J.get("by sides"))
    assert J.get("by sides"), "the proof without vacuum is not reached: the test shows nothing"
    k, = J["by sides"]
    WL, WR = (Q(1), Q(-10), Q(0), Q(1)), (Q(1), Q(10), Q(0), Q(1))
    if route:
        assert got[k] is True
        return
    r = sp.read_at(S, sp.entry_env(S, WL, WR), WL, WR)
    taken = w.joined(J, sp.entry_env(S, WL, WR))["path"]
    print(float(r["SL"]), float(r["SR"]), taken)
    assert got[k] is not True and taken == k and r["SL"] > 0 > r["SR"]


def q_only(text):
    """An element of the field from a polynomial in q."""
    return sum((sides.const(Q(str(c))) * sides.q ** m for (m,), c in Poly(text, sides.X, domain=QQ).terms()), sides.FIELD(0))


def test_the_sign_for_all_q():
    x = sides.X
    strict, weak = (x - 1) ** 2 + QQ(1, 10**12), (x - 1) ** 2
    assert sides.never_positive(q_only(-strict), {}, []) == "<"
    assert sides.never_positive(q_only(-weak), {}, []) == "<="
    assert sides.never_positive(q_only(-weak + QQ(1, 10**12)), {}, []) is None              # positive on a width of 2e-6 only
    premise = [(Poly(x - 1, x, domain=QQ), True)]
    assert sides.never_positive(q_only(1 - x), {}, premise) == "<"
    assert sides.never_positive(q_only(1 - x), {}, [(premise[0][0], False)]) == "<="
    assert sides.never_positive(q_only(1 - x + QQ(1, 10**9)), {}, premise) is None


def test_the_sign_with_a_root():
    """3 (q - 1) - sqrt(1/5 + 4/5 q^5) for q > 1, and near misses: the curves touch at a factor near 4.8564."""
    x, w0 = sides.X, sides.LETTER["w0"]
    root = {"w0": (q_only(QQ(1, 5) + QQ(4, 5) * x**5), 2)}
    for factor, want in ((3, "<"), (QQ(485, 100), "<"), (QQ(486, 100), None), (5, None)):
        got = sides.never_positive(q_only(factor * (x - 1)) - w0, root, [(Poly(x - 1, x, domain=QQ), True)])
        z = [i / 1000 for i in range(1, 5000)]
        assert (got == "<") == all(float(factor) * a < (.2 + .8 * (1 + a) ** 5) ** .5 for a in z), factor
        assert got == want, factor


def test_the_verdict_names_g(tmp_path):
    """Through (ii-a): the entry path with both speeds clipped is empty, and only this one; the text says for which g."""
    m, S = read(tmp_path)
    J = w.reading_of(m, 0, str(tmp_path))
    J["S"] = S
    got = [w._empty(J, S, "entry", (), i, p, False) is True for i, p in enumerate(J["entry"]["paths"])]
    assert got.count(True) == 1 and J["by sides"] == {got.index(True): Q(5, 3)}
    out = w.as_joined(J, jj.states_for(J, 40), S)
    print(out)
    assert "side by side for g = 5/3 only" in str(out)
