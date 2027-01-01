"""One swap on one side only, PROPERTIES.md (ii-d): our own C with the mistake on the left and on the right, and the list itself.

The correct C of each estimate is judged in `test_judge_join.py::test_accepted_estimate` (VERIFIED, no plant missed).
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
import judge_join as jj  # noqa: E402
import mapping  # noqa: E402
import own_estimates as own  # noqa: E402
import reading  # noqa: E402
import speeds as sp  # noqa: E402
import symbolic  # noqa: E402
import textbook  # noqa: E402
import wiring as w  # noqa: E402
sys.path[:] = before

G = Q(7, 5)
P, F, S2, A = own.P, own.F, own.S, own.A
ONE_OF_TWO = " in place of "


def estimate_of(folder, name, changes):
    m = mapping.load(str(own.solver(folder, own.c_file(name, *changes))))
    J, S = w.reading_of(m, 0, str(folder)), reading.read(m, 0)
    rs, _ = sp.readings(J, S, jj.states_for(J, 60))
    out = sp.judge_estimate(J, S, rs)
    print(out["verdict"], out["reason"])
    return out


# the C of each swap: {(letter, place): (changes for a wrong left side, changes for a wrong right side)} -----------------------
def one(old, left, right):
    return [(old, left)], [(old, right)]


def each(left, right):
    return [left], [right]


def factor(where, new):
    both = [("factor(float ps, float p)", "factor(float ps, float p, float other)"), (where, new)]
    return tuple([*both, ("factor(ps, pl)", f"factor(ps, pl, {a})"), ("factor(ps, pr)", f"factor(ps, pr, {b})")]
                 for a, b in (("pr", "pr"), ("pl", "pl")))


def joined(*pairs):
    return tuple(sum((p[i] for p in pairs), []) for i in (0, 1))


Q_AND_SPEEDS = {
    (2, "the test of q only"): factor("if (ps <= p)", "if (ps <= other)"),
    (2, "the ratio of q only"): factor("(ps / p - 1.0f)", "(ps / other - 1.0f)"),
    ("q", "SL, SR"): each((own.SL, "  left = ul - al * fr;"), (own.SR, "  right = ur + ar * fl;")),
    (1, "SL, SR"): each((own.SL, "  left = ur - al * fl;"), (own.SR, "  right = ul + ar * fr;")),
    (3, "SL, SR"): each((own.SL, "  left = ul - ar * fl;"), (own.SR, "  right = ur + al * fr;")),
    ("state", "SL, SR"): each((own.SL, "  left = ur - ar * fr;"), (own.SR, "  right = ul + al * fl;")),
}
LINEAR = {
    0: one("0.5f * (rl + rr)", "0.5f * (rr + rr)", "0.5f * (rl + rl)"),
    2: one("0.5f * (pl + pr)", "0.5f * (pr + pr)", "0.5f * (pl + pl)"),
    3: one("0.5f * (al + ar)", "0.5f * (ar + ar)", "0.5f * (al + al)"),
    "state": one(own.LINEAR, "  float ps = pr;\n", "  float ps = pl;\n"),
}
FAN = "fan(ul, pl, al, ur, pr, ar)"
RAREFACTIONS = {
    (2, "the pressure"): one(FAN, "fan(ul, pr, al, ur, pr, ar)", "fan(ul, pl, al, ur, pl, ar)"),
    (3, "the pressure"): one(FAN, "fan(ul, pl, ar, ur, pr, ar)", "fan(ul, pl, al, ur, pr, al)"),
    ("state", "the pressure"): one(FAN, "pr", "pl"),
    (3, "the numerator of the pressure"): one("al + ar -", "ar + ar -", "al + al -"),
    (3, "the denominator of the pressure"): each(("(al / powf(pl, z)", "(ar / powf(pl, z)"), ("ar / powf(pr, z))", "al / powf(pr, z))")),
    ("state", "the denominator of the pressure"): each(("(al / powf(pl, z)", "(ar / powf(pr, z)"),
                                                       ("ar / powf(pr, z))", "al / powf(pl, z))")),
}
CALL = "shocks(ps, rl, ul, pl, rr, ur, pr)"
SHOCKS = {
    (0, "the pressure"): one(CALL, "shocks(ps, rr, ul, pl, rr, ur, pr)", "shocks(ps, rl, ul, pl, rl, ur, pr)"),
    (2, "the pressure"): one(CALL, "shocks(ps, rl, ul, pr, rr, ur, pr)", "shocks(ps, rl, ul, pl, rr, ur, pl)"),
    (0, "the weights"): each((own.WEIGHTS[0], "weight(p0, rr, pl)"), (own.WEIGHTS[1], "weight(p0, rl, pr)")),
    (2, "the weights"): each((own.WEIGHTS[0], "weight(p0, rl, pr)"), (own.WEIGHTS[1], "weight(p0, rr, pl)")),
    ("state", "the weights"): each((own.WEIGHTS[0], "weight(p0, rr, pr)"), (own.WEIGHTS[1], "weight(p0, rl, pl)")),
    (2, "the weighted sum"): each(("(gl * pl", "(gl * pr"), ("gr * pr", "gr * pl")),
    ("w", "the weighted sum"): each(("(gl * pl", "(gr * pl"), ("gr * pr", "gl * pr")),
    ("w", "the sum of the weights"): one("(gl + gr)", "(gr + gr)", "(gl + gl)"),
}
TERMS = {(1, 0): ("ur - al", "ul + ar"), (3, 0): ("ul - ar", "ur + al")}
ROE = {
    (1, "the mean velocity"): each(("(wl * ul", "(wl * ur"), ("wr * ur)", "wr * ul)")),
    ("w", "the mean velocity"): each(("(wl * ul", "(wr * ul"), ("wr * ur)", "wl * ur)")),
}
ENTHALPY = {
    (1, "the mean enthalpy"): each(("(ul * ul + vl * vl)", "(ur * ur + vl * vl)"), ("(ur * ur + vr * vr)", "(ul * ul + vr * vr)")),
    (3, "the mean enthalpy"): each(("al * al / (GAMMA", "ar * ar / (GAMMA"), ("ar * ar / (GAMMA", "al * al / (GAMMA")),
}
TAKE_U = each(("ul = ql->u[dim]", "ul = qr->u[dim]"), ("ur = qr->u[dim]", "ur = ql->u[dim]"))
TAKE_A = each(("al = sqrtf(GAMMA * pl / rl)", "al = sqrtf(GAMMA * pr / rr)"), ("ar = sqrtf(GAMMA * pr / rr)", "ar = sqrtf(GAMMA * pl / rl)"))
CONTROLS = {
    P: {**Q_AND_SPEEDS, **{(i, "the pressure"): c for i, c in LINEAR.items()}},
    F: {**Q_AND_SPEEDS, **RAREFACTIONS},
    S2: {**Q_AND_SPEEDS, **{k: joined(c, LINEAR[k[0]]) if k[1] == "the pressure" else c for k, c in SHOCKS.items()},
         (3, "the pressure"): LINEAR[3], ("state", "the pressure"): one(CALL, "pr", "pl"),
         **{(i, "the linearised pressure"): c for i, c in LINEAR.items()}},
    A: {**Q_AND_SPEEDS, **{(i, "the linearised pressure and in p0 of the shock branch"): c for i, c in LINEAR.items()},
        **{(i, f"{place}, in the rarefaction branch"): c for (i, place), c in RAREFACTIONS.items()},
        **{(i, f"{place}, in the shock branch"): c for (i, place), c in SHOCKS.items() if place != "the pressure"},
        (2, "the choice of the branch"): ([("fminf(pl, pr)", "pr"), ("fmaxf(pl, pr)", "pr")],
                                          [("fminf(pl, pr)", "pl"), ("fmaxf(pl, pr)", "pl")])},
    "one-sided": {(1, "the estimate"): each(("ul - al", "ur - al"), ("ur + ar", "ul + ar")),
                  (3, "the estimate"): each(("ul - al", "ul - ar"), ("ur + ar", "ur + al")),
                  ("state", "the estimate"): each(("ul - al", "ur - ar"), ("ur + ar", "ul + al"))},
    "min/max": {(1, "SL"): each(("fminf(ul - al", "fminf(ur - al"), ("ur - ar)", "ul - ar)")),
                (3, "SL"): each(("fminf(ul - al", "fminf(ul - ar"), ("ur - ar)", "ur - al)")),
                (1, "SR"): each(("fmaxf(ul + al", "fmaxf(ur + al"), ("ur + ar)", "ul + ar)")),
                (3, "SR"): each(("fmaxf(ul + al", "fmaxf(ul + ar"), ("ur + ar)", "ur + al)")),
                ("state", "SL"): (one("fminf(ul - al, ur - ar)", "ur - ar", "")[0], None),
                ("state", "SR"): (None, one("fmaxf(ul + al, ur + ar)", "", "ul + al")[1]),
                (1, "the estimate"): TAKE_U, (3, "the estimate"): TAKE_A},
    "Roe average": {**ROE, **ENTHALPY, (1, "the estimate"): TAKE_U},
    "Einfeldt": {**ROE, (3, "the mean of a^2"): each(("(wl * al * al", "(wl * ar * ar"), ("wr * ar * ar)", "wr * al * al)")),
                 ("w", "the mean of a^2"): each(("(wl * al * al", "(wr * al * al"), ("wr * ar * ar)", "wl * ar * ar)"))},
    "one-sided and Roe": {**ROE, **ENTHALPY, (1, "the estimate"): TAKE_U, (3, "the estimate"): TAKE_A,
                          (1, "the one-sided terms"): each(("ul - al", "ur - al"), ("ur + ar", "ul + ar")),
                          (3, "the one-sided terms"): each(("ul - al", "ul - ar"), ("ur + ar", "ur + al")),
                          ("state", "the one-sided terms"): each(("ul - al", "ur - ar"), ("ur + ar", "ul + al"))},
    "one wave": {(1, "the estimate"): each(("fabsf(ul)", "fabsf(ur)"), ("fabsf(ur)", "fabsf(ul)")),
                 (3, "the estimate"): each(("fabsf(ul) + al", "fabsf(ul) + ar"), ("fabsf(ur) + ar", "fabsf(ur) + al")),
                 ("state", "the estimate"): one("fmaxf(fabsf(ul) + al, fabsf(ur) + ar)", "(fabsf(ur) + ar)", "(fabsf(ul) + al)")},
}
ROWS = {(e, sp.named(i, side, place)): changes[k]
        for e, table in CONTROLS.items() for (i, place), changes in table.items() for k, side in enumerate(sp.ONE_SIDE)
        if changes[k] is not None}
ONE_PRESSURE = {sp.named("state", side, "the pressure") for side in sp.ONE_SIDE}
NO_C = {  # one-sided swaps of the list without a C control, and why
    # the adaptive C computes its linearised pressure once, for the choice and for p0
    A: {"the linearised pressure": "needs a second linearised pressure", "the linearised pressure, in the shock branch": "the same",
        "the pressure": "both branches at once: each branch alone is in the table",
        "the pressure, in the shock branch": "that includes p0: each place of it is in the table"},
}


def test_every_one_sided_swap_has_a_control():
    for e in textbook.ACCEPTED:
        have = {name for name, _ in sp.swaps(e) if ONE_OF_TWO in name}
        rows = {name for known, name in ROWS if known == e.name}
        assert rows <= have, (e.name, rows - have)
        assert {name.partition(" in place of ")[2].partition(" in ")[2] for name in have - rows} == set(NO_C.get(e.name, {})), e.name


@pytest.mark.parametrize("row", list(ROWS), ids=" - ".join)
def test_one_side(tmp_path, row):
    """FAULT with the name and a witness in the compiled flux."""
    out = estimate_of(tmp_path, row[0], ROWS[row])
    assert out["verdict"] == "FAULT" and out["witness"], out["reason"]
    assert f'{row[1]} in "{row[0]}"' in out["reason"] or f'{row[1]}, in "{row[0]}"' in out["reason"]
    if row[1] in ONE_PRESSURE:                                       # then pL or pR is the pressure of every kind: all are named
        assert out["base"].name.startswith("pressure")
        for e in (P, F, S2, A):
            assert f'{row[1]} in "{e}"' in out["reason"] or f'{row[1]}, in "{e}"' in out["reason"]
    else:
        assert out["base"].name == row[0]                            # also where a variant has the same numbers


# no false FAULT -------------------------------------------------------------------------------------------------------------
def two(a, b):
    """The left change of one row of ROWS and the right change of another, in one file."""
    return [*a, *b]


U_A = (own.SL, "  left = ur - ar * fl;")
TWO_SWAPS = {
    "u and a of SL, without q": (P, [U_A]),
    "q in SL, a in SR": (P, two(Q_AND_SPEEDS["q", "SL, SR"][0], Q_AND_SPEEDS[3, "SL, SR"][1])),
    "the test of qL, a in SR": (P, two(Q_AND_SPEEDS[2, "the test of q only"][0], Q_AND_SPEEDS[3, "SL, SR"][1])),
    "rho in the pressure, u in SL": (P, two(LINEAR[0][0], Q_AND_SPEEDS[1, "SL, SR"][0])),
    "p in the pressure, the ratio in qR": (F, two(RAREFACTIONS[2, "the pressure"][0], Q_AND_SPEEDS[2, "the ratio of q only"][1])),
    "rho in the left weight, p in the sum": (S2, two(SHOCKS[0, "the weights"][0], SHOCKS[2, "the weighted sum"][1])),
    "a in SL, a in SR of min/max": ("min/max", two(CONTROLS["min/max"][3, "SL"][0], CONTROLS["min/max"][1, "SR"][1])),
    "mean velocity and mean enthalpy": ("Roe average", two(ROE[1, "the mean velocity"][0], ENTHALPY[3, "the mean enthalpy"][1])),
    "u and the weight in Einfeldt": ("Einfeldt", two(ROE[1, "the mean velocity"][0], CONTROLS["Einfeldt"]["w", "the mean of a^2"][1])),
}
CORRECT = {  # speeds somebody may choose, not on the list: no swap may be read into them
    "only SL has both bounds": ("one-sided", [("left = ul - al;", "left = ul - al;\n  if (ur - ar < left) left = ur - ar;")]),
    "the larger sound speed, by a branch": ("one-sided", [
        ("left = ul - al;", "float big = al;\n  if (ar > big) big = ar;\n  left = ul - big;"), ("right = ur + ar;", "right = ur + big;")]),
    "the smaller velocity, by a branch": ("one-sided", [
        ("left = ul - al;", "left = (ur < ul ? ur : ul) - al;"), ("right = ur + ar;", "right = (ul > ur ? ul : ur) + ar;")]),
    "both bounds with the factors q, by a branch": (P, [
        (own.SR, own.SR + "\n  if (ur - ar * fr < left) left = ur - ar * fr;")]),
    "the mean sound speed": ("one-sided", [("ul - al", "ul - 0.5f * (al + ar)"), ("ur + ar", "ur + 0.5f * (al + ar)")]),
}


@pytest.mark.parametrize("row", list(TWO_SWAPS) + list(CORRECT))
def test_other_speeds(tmp_path, row):
    out = estimate_of(tmp_path, *{**TWO_SWAPS, **CORRECT}[row])
    assert out["verdict"] == "FACT" and "other speeds" in out["reason"] and not out["swaps covered"]


@pytest.mark.parametrize("changes,name", [
    ([(own.SL, own.SL + "\n  if (fl > 1.0f && fr > 1.0f) left = ur - al * fl;")], "uR in place of uL in SL, SR"),
    ([(own.SL, own.SL + "\n  if (fl > 1.0f && fr > 1.0f) left = ul - ar * fl;")], "aR in place of aL in SL, SR"),
    ([(own.SL, own.SL + "\n  if (fl > 1.0f && fr > 1.0f) left = ul - al * fr;")], "qR in place of qL in SL, SR"),
    ([(own.SR, own.SR + "\n  if (fl > 1.0f && fr > 1.0f) { left = ur - al * fl; right = ul + ar * fr; }")], "uL and uR in SL, SR"),
], ids=lambda x: x if isinstance(x, str) else "")
def test_swap_only_on_the_path_with_two_shocks(tmp_path, changes, name):
    """There uR < uL, so with u exchanged both speeds lie farther out at every state of the path. It is a swap all the same."""
    out = estimate_of(tmp_path, P, changes)
    assert out["verdict"] == "FAULT" and name in out["reason"] and out["witness"]


# the list itself ------------------------------------------------------------------------------------------------------------
def numbers(f):
    out = []
    for WL, WR in [c[:2] for c in textbook.SWAP_CASES] + list(sp.extra_states(G)):
        try:
            with symbolic.across(WR[2] - WL[2]):
                a, b = f(sp.side(WL, G), sp.side(WR, G), G)
            out.append((float(a), float(b)))
        except ZeroDivisionError:
            out.append(None)
    return out


def differ(x, y):
    """At how many states."""
    return sum(a != b if None in (a, b) else max(abs(a[0] - b[0]), abs(a[1] - b[1])) > 1e-9 * (1 + abs(a[0]) + abs(a[1]))
               for a, b in zip(x, y, strict=True))


ENTRY = "left and right state at the entry of the estimator"
RHO, P_BOTH, A_BOTH = "rhoL and rhoR", "pL and pR", "aL and aR"
# equal to the accepted estimate itself, so no swap. Each from the formula: the quantity does not occur, or only in a sum in
# which both sides have the same factor (the mean rho, a and p; a in the linearised pressure that is p0), or in a min or max
EQUAL = {
    P: {f"{x} in the pressure" for x in (RHO, P_BOTH, A_BOTH)},
    F: set(),
    S2: {f"{A_BOTH} in the pressure"},
    A: {f"{A_BOTH} in the pressure, in the shock branch"},
    "one-sided": {f"{x} in the estimate" for x in (RHO, P_BOTH)},
    "min/max": {ENTRY, *(f"{x} in the estimate" for x in (RHO, P_BOTH))},
    "Roe average": {ENTRY, f"{P_BOTH} in the estimate"},
    "Einfeldt": {ENTRY, f"{P_BOTH} in the estimate"},
    "one-sided and Roe": {f"{P_BOTH} in the estimate"},
    "one wave": {ENTRY, *(f"{x} in the estimate" for x in (RHO, P_BOTH))},
    P + ", mean of rho a": {f"{P_BOTH} in the pressure"},
    P + ", characteristic form": set(),
}


@pytest.fixture(scope="module")
def table():
    """[(known estimate, name of the swap, its numbers)], and the numbers of the known estimates, clipped ones too."""
    rows, known = [], {}
    for name, pair, base, _, cut in sp.candidates():
        known[name] = numbers(pair)
        got = sp.swaps(base)
        assert len({x for x, _ in got}) == len(got), name
        rows += [(name, x, numbers(sp.clip(f) if cut else f)) for x, f in got]
    return rows, known


def test_what_equals_an_accepted_estimate(table):
    """Only exchanges on both sides do. All others differ at more than three states, so no near miss is hidden."""
    rows, known = table
    found = {name: set() for name in known}
    for name, swap, x in rows:
        for other, y in known.items():
            n = differ(x, y)
            assert n == 0 or n > 3, (name, swap, other, n)
            if n == 0:
                assert ONE_OF_TWO not in swap, (name, swap, other)
                # the clip at zero changes nothing in -s, s
                assert other == name or {name, other} == {"one wave", "one wave, clipped at zero"}, (name, swap, other)
                found[name].add(swap)
    assert found == {**EQUAL, **{name + ", clipped at zero": x for name, x in EQUAL.items()}}


def test_one_sided_swaps_that_are_equal(table):
    """Two names for the same numbers: the verdict gives both. For one estimate there are these, and no others."""
    rows, found = [x for x in table[0] if ONE_OF_TWO in x[1] and not x[0].endswith("zero")], set()
    for i, (name, swap, x) in enumerate(rows):
        for other, swap2, y in rows[i + 1:]:
            if name == other and differ(x, y) == 0:
                found.add((name, swap, swap2))
    want = set()
    for i, side in ((3, sp.LEFT), (3, sp.RIGHT)):              # a stands in the two-shock pressure only inside p0
        for name, more in ((S2, ""), (A, ", in the shock branch")):
            want.add((name, sp.named(i, side, "the pressure") + more, sp.named(i, side, "the linearised pressure") + more))
    assert found == want


@pytest.mark.parametrize("name,place,i", [(P, "the pressure", 1), (F, "the pressure", 1), (S2, "the pressure", 1)])
def test_u_on_one_side_of_the_pressure_is_no_swap_of_one_side(name, place, i):
    """uR - uL becomes 0 from either side: the two formulas are the same, so neither names a side."""
    e = next(x for x in textbook.ACCEPTED if x.name == name)
    left, right = (numbers(sp.with_swap(type(e), place, i, side).outer) for side in sp.ONE_SIDE)
    assert differ(left, right) == 0 and differ(left, numbers(e.outer)) > 3
    assert not {sp.named(i, side, place) for side in sp.ONE_SIDE} & {x for x, _ in sp.swaps(e)}


def test_formulas_written_out():
    """Four one-sided swaps written by hand, in rationals and doubles, against the list."""
    root = textbook.root

    def q(p, own, test):
        return Q(1) if p <= test else root(1 + (G + 1) / (2 * G) * (p / own - 1))

    def pressure(L, R, g):
        return next(x for x in textbook.ACCEPTED if x.name == P).pressure(L, R, g)

    def test_of_right(L, R, g):
        p = pressure(L, R, g)
        return L[1] - L[3] * q(p, L[2], L[2]), R[1] + R[3] * q(p, R[2], L[2])

    def ratio_of_left(L, R, g):
        p = pressure(L, R, g)
        return L[1] - L[3] * q(p, R[2], L[2]), R[1] + R[3] * q(p, R[2], R[2])

    def rho_left(L, R, g):
        p = max(Q(0), (L[2] + R[2]) / 2 - (R[1] - L[1]) / 2 * R[0] * (L[3] + R[3]) / 2)
        return L[1] - L[3] * q(p, L[2], L[2]), R[1] + R[3] * q(p, R[2], R[2])

    def q_right(L, R, g):
        p = pressure(L, R, g)
        return L[1] - L[3] * q(p, L[2], L[2]), R[1] + R[3] * q(p, L[2], L[2])
    have = dict(sp.swaps(next(x for x in textbook.ACCEPTED if x.name == P)))
    for name, f in {"pL in place of pR in the test of q only": test_of_right, "pR in place of pL in the ratio of q only": ratio_of_left,
                    "rhoR in place of rhoL in the pressure": rho_left, "qL in place of qR in SL, SR": q_right}.items():
        assert differ(numbers(have[name]), numbers(f)) == 0, name
