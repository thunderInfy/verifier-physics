"""Paths of the estimator that no state reaches when a floor on the guessed pressure acts, or when the gases collide too fast.

The estimators are ours. In each the same proof has to close paths that are empty, and leave open those that a state reaches
after a small change: no guard in the entry function, another comparison, another coefficient. Every path shown empty is also
tried with many states: at the constant, beside it, and ordinary ones.

This is a cut version, to keep it short. The estimator with the floor has 16 of its 56 paths: the branch `ps <= high` is taken
out (`TWO`). In four changed cases ("no guard", "guard lower than the floor", "guard turned", "coefficient turned") the prover is
asked only about the 8 paths that have the changed condition (`ASKED`). The other paths are not tested here."""
import functools
import math
import os
import random
import sys
from fractions import Fraction as Q

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import certificates  # noqa: E402
import empties  # noqa: E402
import mapping  # noqa: E402
import own_estimates as own  # noqa: E402
import reading  # noqa: E402
import reals as R  # noqa: E402
import speeds  # noqa: E402
import wiring as w  # noqa: E402
sys.path[:] = before

F = Q("0.002")                                       # the floor of our estimators
FACE = "  if (empties(ql, qr, dim)) {\n"
GUARD = [(FACE, FACE.replace("empties", "ql->p < 0.002f || qr->p < 0.002f || empties"))]
TWO = [("  float high = fmaxf(pl, pr);\n", ""),         # 16 paths instead of 56; the split is still needed
       ("  if (!(high <= 2.0f * low && low <= ps && ps <= high)) {\n", "  {\n")]
FLOOR = [*TWO, (own.LINEAR, own.LINEAR + "  if (ps < 0.002f) ps = 0.002f;\n")]
LINEAR = [(own.LINEAR + own.POSITIVE, own.LINEAR + "  if (ps < 0.002f) ps = 0.002f;\n")]
CROSS = [(own.BEFORE, "  if (left > 0.0f && right < 0.0f) right = right + al;")]
HALF = "0.5f * (ur - ul)", "0.01f * (ur - ul)"
CASES = {  # name: (estimate, its changes, changes of the entry function)
    "floor": (own.A, FLOOR, GUARD),
    "no guard": (own.A, FLOOR, []),
    "guard lower than the floor": (own.A, FLOOR, [(a, b.replace("0.002f", "0.001f")) for a, b in GUARD]),
    "guard turned": (own.A, FLOOR, [(a, b.replace("p < ", "p > ")) for a, b in GUARD]),
    "coefficient turned": (own.A, [*FLOOR, ("al + ar - 0.5f", "al + ar + 0.5f")], GUARD),
    "cross": (own.P, CROSS, []),
    "cross, small coefficient": (own.P, [HALF, *CROSS], []),
    "cross, floor": (own.P, [*LINEAR, *CROSS], GUARD),
}
ACTS = "ps < 0.002f"
ASKED = {  # the paths that the prover is asked about, where not all: each of these has one of the conditions
    # The others have the formulas of "floor", which is asked about every path; only the guard of the entry function differs. A
    # path that a state reaches costs most, because the whole search is made before it is left open.
    "no guard": {ACTS}, "guard lower than the floor": {ACTS}, "guard turned": {ACTS},
    "coefficient turned": {"ps < low"},              # where the changed formula is used
}


@pytest.fixture(scope="module")
def shown(tmp_path_factory):
    @functools.lru_cache(maxsize=None)
    def go(name):
        """(J, S, the paths shown empty, among those of ASKED)"""
        estimate, changes, face = CASES[name]
        folder = tmp_path_factory.mktemp("s")
        m = mapping.load(str(own.solver(folder / "s", own.c_file(estimate, *changes), face=face)))
        J, S = w.reading_of(m, 0, str(folder)), reading.read(m, 0)
        r = w._at(J, "estimator", 0)
        asked = [k for k in range(len(r["paths"])) if name not in ASKED or ASKED[name] & set(conditions(S, k))]
        empty = [k for k in asked if w._empty(J, S, "estimator", tuple(r["fixed"].items()), k, r["paths"][k], False) is True]
        print(name, len(r["paths"]), "paths, asked", len(asked), "empty", empty, "split", {k: x for k, x in J["split"].items() if x})
        return J, S, empty
    return go


def states(count, seed, floor=F):
    """Admissible states, the pressures at the floor, beside it and far from it, the velocities apart, together and equal."""
    rng = random.Random(seed)
    for _ in range(count):
        p = [floor * rng.choice((1, 1, 1 + Q(1, 10**9), 1 - Q(1, 10**9), 2, Q(1, 3), Q(rng.randint(1, 10**4), 7))) for _ in "LR"]
        if rng.random() < .3:
            p[1] = p[0] * rng.choice((1, 1 + Q(1, 10**9), 1 - Q(1, 10**9), Q(rng.randint(50, 250), 100)))
        r = [x * Q(10 ** rng.uniform(-3, 3)) for x in p]
        a = [math.sqrt(5 / 3 * float(x / y)) for x, y in zip(p, r)]
        du = Q(rng.choice((0, 1, 1, -1, -1)) * 10 ** rng.uniform(-6, 1) * (a[0] + a[1]))
        u = Q(rng.choice((0, -float(du) / 2, a[0] * rng.uniform(.9, 3), rng.uniform(-3, 3))))
        yield (r[0], u, Q(0), p[0]), (r[1], u + du, Q(0), p[1])


def reached(S, count=1500, seed=3):
    """The paths of the estimator that these states take if the entry function calls it, in high precision."""
    t, out = S["table"], set()
    for L, W in states(count, seed):
        env, memo = speeds.entry_env(S, L, W), {}
        for e in S["est"]:
            if speeds.follows(t, e["pre"], env, memo):
                hit = [k for k, p in enumerate(e["paths"]) if speeds.follows(t, p["conds"], env, memo)]
                assert len(hit) == 1
                out |= set(hit)
    return out


def path_of(S, L, W):
    env = speeds.entry_env(S, L, W)
    e, = S["est"]
    assert speeds.follows(S["table"], e["pre"], env, {})
    k, = [k for k, p in enumerate(e["paths"]) if speeds.follows(S["table"], p["conds"], env, {})]
    return k


@pytest.mark.parametrize("name", CASES)
def test_no_state_takes_a_path_that_is_shown_empty(shown, name):
    _, S, empty = shown(name)
    hit = reached(S)
    print(name, "reached", sorted(hit), "neither", sorted(set(range(len(S["est"][0]["paths"]))) - hit - set(empty)))
    assert hit and not hit & set(empty)


def conditions(S, k):
    e, = S["est"]
    return [c[3].split(" (line")[0] for c in e["paths"][k]["conds"]]


def paths_with(S, *texts):
    """The paths of the estimator that have all these conditions."""
    e, = S["est"]
    return [k for k in range(len(e["paths"])) if set(texts) <= set(conditions(S, k))]


def gas(p, a, u):
    """Density from g p / a^2 with g = 5/3."""
    return Q(5, 3) * p / Q(a)**2, Q(u), Q(0), Q(p)


def above_both(S, *texts):
    """Paths on which the pressure in the speed formulas is above both pressures: `ps <= p` fails twice."""
    return [k for k in paths_with(S, *texts) if conditions(S, k).count("not ps <= p") == 2]


def test_the_floor_acts_and_the_pressure_is_above_both(shown):
    """With the guard the lower pressure is at least the floor, so the gases move apart and the fan's pressure is below both.
    The nine cases alone do not show it: the lower pressure has to be split at the floor."""
    J, S, empty = shown("floor")
    ks = above_both(S, ACTS)
    assert len(ks) == 2 and set(ks) <= set(empty)
    assert all(J["split"][k] == [F] for k in ks)


def test_with_the_floor_every_path_is_shown_empty_or_reached(shown):
    """Pressures 1 and 100, sound speeds 1, u2 - u1 = 1.19: the linearised guess is 0.42, below both, and the fan's pressure is
    between them. The random states miss these two paths."""
    _, S, empty = shown("floor")
    wide = {path_of(S, gas(p, 1, 0), gas(101 - p, 1, Q("1.19"))) for p in (1, 100)}
    assert len(wide) == 2 and all("ps < low" in conditions(S, k) for k in wide)
    assert sorted([*empty, *(reached(S) | wide)]) == list(range(16))


def test_at_the_floor_a_path_is_reached_and_stays_open(shown):
    """Both pressures at the floor and gases that move apart: the floor acts, and the guess is not below the lower pressure."""
    _, S, empty = shown("floor")
    k = path_of(S, gas(F, 1, 0), gas(F, 1, Q(1, 10)))
    assert k in paths_with(S, ACTS, "not ps < low") and k not in empty


@pytest.mark.parametrize("name, p, du", [
    # Both pressures are p, below the floor F, and the gases collide slowly: p < P < F. So the floor acts, and the second
    # estimate, (gL p + gR p - du) / (gL + gR), is above p. With du > 0 it would be below p.
    ("no guard", F / 2, -Q(1, 1000)),
    ("guard lower than the floor", F * Q(3, 4), -Q(1, 1000)),
    ("guard turned", F / 2, -Q(1, 1000)),            # only pressures of at most the floor are let through
    ("coefficient turned", F * Q(101, 100), 1),      # the fan's pressure rises when the gases move apart
])
def test_after_a_small_change_the_path_is_reached(shown, name, p, du):
    """The floor acts and the pressure in the speed formulas is above both. The original has the same path, and it is empty."""
    _, S, empty = shown(name)
    k = path_of(S, gas(p, 1, 0), gas(p, 1, du))
    assert k in above_both(S, ACTS) and k not in empty
    _, T, closed = shown("floor")
    assert k in closed and conditions(S, k) == conditions(T, k)


@pytest.mark.parametrize("name", ["cross", "cross, floor"])
def test_a_collision_turns_the_speeds_round_only_with_a_shock_on_both_sides(shown, name):
    """left > 0 and right < 0: no state if the guess is above one pressure or none. If it is above both there are states, since
    the linearised guess is too low for a strong shock. Pressures 1, sound speeds 1, u = 2 and -2: ps = 13/3 and
    fl^2 = 1 + 4/5 (ps - 1) = 11/3 < 4, so left = 2 - fl > 0 and right = -left. This path must stay open."""
    _, S, empty = shown(name)
    ks = paths_with(S, "left > 0.0f", "right < 0.0f")
    k = path_of(S, gas(1, 1, 2), gas(1, 1, -2))
    assert conditions(S, k).count("not ps <= p") == 2
    assert len(ks) == 8 and set(ks) - set(empty) == {k}


@pytest.mark.parametrize("p", [(1, 4), (4, 1)])
def test_with_a_small_coefficient_a_shock_on_one_side_is_enough(shown, p):
    """The guessed pressure rises a fiftieth as fast with the collision, and the shock speeds stay behind the gases. The path with
    the guess between the pressures is reached, and in the original it is empty."""
    _, S, empty = shown("cross, small coefficient")
    k = path_of(S, gas(p[0], 1, 3), gas(p[1], 1, -3))
    assert k in paths_with(S, "left > 0.0f", "right < 0.0f") and k not in empty
    _, T, closed = shown("cross")
    assert conditions(S, k).count("not ps <= p") == 1 and k in closed and conditions(S, k) == conditions(T, k)


def test_what_the_row_says_the_proof_takes_for_granted(shown):
    J, S, empty = shown("floor")
    said = w._assumed(J, S, empty)
    split = [k for k in empty if J["split"][k]]
    assert "ql->p < 0.002f" in said and f"for paths {split} the lower pressure is taken below, at and above 0.002" in said
    J, S, empty = shown("no guard")
    assert "p < 0.002f" not in w._assumed(J, S, empty)
    assert w._assumed({}, {"est": [{"pre": []}]}, [0]) == ", among all with rho > 0 and p > 0"


def test_the_split_leaves_out_no_pressure():
    """Every positive number is in one part, with its letter positive."""
    numbers = [Q(1, 1000), Q(1, 2), Q(7)]
    for p in [*numbers, Q(1, 10**9), Q(1, 100), Q(3), Q(8), *(c * (1 + s) for c in numbers for s in (Q(1, 10**12), -Q(1, 10**12)))]:
        inside = 0
        for low, facts in empties.around(numbers):
            letter = next((n for n in ("rL", "rR") if n in R.letters(low.numer)), None)
            at = {} if letter is None else {letter: p if letter == "rL" else p - value(low, {"rR": 0})}
            inside += (all(x > 0 for x in at.values()) and value(low, at) == p and all(value(x, at) > 0 for x, _ in facts))
        assert inside == 1, p


def value(x, at):
    """A rational function at a point {letter: number}, exactly."""
    x = R.F(x)
    n, d = (sum(Q(int(c.numerator), int(c.denominator)) * math.prod(at[R.NAMES[i]]**e for i, e in enumerate(m) if e)
                for m, c in p.terms()) for p in (x.numer, x.denom))
    return n / d


a, b, x, u = R.G["aL"], R.G["aR"], R.G["ss"], R.G["uL"]
FALSE = {  # facts that no positive a, b, x and no u fulfil
    "a square": [(2 * a * b - a**2 - b**2, ">")],
    "a number above and below": [(u - a, ">"), (-u - b, ">")],
    "a sum of positive terms": [(-a * x - b, ">=")],
    "an equation and half of it": [(a * x - b, "="), (b - 2 * a * x, ">=")],
    "the same turned round": [(b - a * x, "="), (b - 2 * a * x, ">=")],
}
TRUE = {  # facts that some numbers fulfil
    "a square that may be 0": [(2 * a * b - a**2 - b**2, ">=")],
    "less than a square": [(3 * a * b - a**2 - b**2, ">")],
    "a number between": [(u - a, ">"), (b - u, ">")],
    "an equation and more than it": [(a * x - b, "="), (3 * b - 2 * a * x, ">=")],
}


@pytest.mark.parametrize("name", FALSE)
def test_certificate_found(name):
    assert certificates.contradiction(FALSE[name], {}, ("uL", "ss"))


@pytest.mark.parametrize("name", TRUE)
def test_no_certificate_for_facts_that_hold_somewhere(name):
    assert not certificates.contradiction(TRUE[name], {}, ("uL", "ss"))


def test_no_certificate_for_random_facts_that_hold_at_a_point(monkeypatch):
    monkeypatch.setattr(certificates, "WORK", 10**5)
    rng = random.Random(1)
    for _ in range(100):
        at = {n: Q(rng.randint(1, 9), rng.randint(1, 9)) for n in ("aL", "aR", "ss")} | {"uL": Q(rng.randint(-9, 9), 3)}
        facts = []
        for _ in range(4):
            e = sum((R.num(rng.randint(-5, 5)) * a**rng.randint(0, 2) * b**rng.randint(0, 2) * x**rng.randint(0, 1) * u**rng.randint(0, 1)
                     for _ in range(3)), R.num(0))
            v = value(e, at)
            if rng.random() < .3:
                e, v = e - R.num(v), 0
                facts.append((e, "="))
            else:
                facts.append((e if v >= 0 else -e, ">" if v else ">="))
        facts = [f for f in facts if f[0]]
        assert not certificates.contradiction(facts, {}, ("uL", "ss")), (facts, at)


LONGER = [(a + x - 3 * b, ">"), (b - a, ">"), (2 * b - x, ">")]


def test_the_search_ends_after_its_work(monkeypatch):
    rows = [({0: Q(-1)}, Q(-1)), ({0: Q(1), 1: Q(-1)}, Q(-1))]      # x >= 1 and y >= x + 1
    assert certificates.simplex(rows, 2) == {0: 1, 1: 2}
    assert certificates.simplex(rows, 2, [0]) is None
    assert certificates.contradiction(LONGER, {}, ())
    monkeypatch.setattr(certificates, "WORK", 1)
    assert not certificates.contradiction(LONGER, {}, ())
