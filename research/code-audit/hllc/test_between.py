"""Speeds that cross inside the estimator: paths with p* between the two pressures (`between`), and the scan with colliding gases.

The estimators are ours: a guessed pressure p*, then SL > 0 and SR < 0 are tested. Each change below is a mistake, or another
correct spelling, and the rule must either prove that the path is still empty or say nothing. Which of the two it does is written in CASES.
Whatever it calls empty is tried with many states with colliding gases, and no state may take the path."""
import functools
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
import between  # noqa: E402
import fields_check  # noqa: E402
import mapping  # noqa: E402
import own_estimates as own  # noqa: E402
import reading  # noqa: E402
import reals as R  # noqa: E402
import scan  # noqa: E402
import speeds  # noqa: E402
import wiring as w  # noqa: E402
sys.path[:] = before

CLIP = (own.BEFORE, own.CLIP)
VACUUM = "  if (empties(ql, qr, dim)) {\n"
WIDE = "(GAMMA + 1.0f) / (2.0f * GAMMA)"
GUESS = own.LINEAR + own.POSITIVE
SHOCKS = "  ps = shocks(ps, rl, ul, pl, rr, ur, pr);\n"
LEFT, RIGHT = "left > 0.0f", "right < 0.0f"


def clip(left, right):
    return (own.BEFORE, f"  if ({left}) left = 0.0f;\n  if ({right}) right = 0.0f;")


BOTH, NONE = {1, -1}, set()
CASES = {  # name: (estimate, its changes, g, the conditions of a path on which the speeds cross,
    #               the signs of pR - pL for which the rule leaves p* between the pressures open, those that our states take)
    "two shocks": (own.S, [CLIP], "5/3", (LEFT, RIGHT), NONE, NONE),
    "two shocks, g = 7/5": (own.S, [CLIP], "7/5", (LEFT, RIGHT), NONE, NONE),
    "two shocks, g = 101/100": (own.S, [CLIP], "101/100", (LEFT, RIGHT), BOTH, NONE),
    "linearised": (own.P, [CLIP], "5/3", (LEFT, RIGHT), BOTH, NONE),                     # the other proofs show these
    "linearised, g = 11/10": (own.P, [CLIP], "11/10", (LEFT, RIGHT), BOTH, NONE),       # reached: see CROSSING
    # gases that fly apart have no speeds that both clips touch, so the test for vacuum is no premise here
    "no test for vacuum": (own.S, [CLIP], "5/3", (LEFT, RIGHT), NONE, NONE),
    "larger or equal": (own.S, [clip("left >= 0.0f", "right <= 0.0f")], "5/3", ("left >= 0.0f", "right <= 0.0f"), NONE, NONE),
    "widening with a wrong factor": (own.S, [CLIP, (WIDE, "0.01f")], "5/3", (LEFT, RIGHT), BOTH, BOTH),
    # pR > pL: the left speed is the one that must be widened. With pR < pL it is right as it stands
    "no widening on the left": (own.S, [CLIP, (own.SL, "  left = ul - al;")], "5/3", (LEFT, RIGHT), {1}, {1}),
    "no widening on the right": (own.S, [CLIP, (own.SR, "  right = ur + ar;")], "5/3", (LEFT, RIGHT), {-1}, {-1}),
    # then p* falls when the gases collide, and p* above the lower pressure still bounds uL - uR
    "uL and uR exchanged in p*": (own.S, [CLIP, ("gr * pr - (ur - ul)", "gr * pr - (ul - ur)")], "5/3", (LEFT, RIGHT), NONE, NONE),
    "no half in the linearised p*": (own.P, [CLIP, ("0.5f * (ur - ul)", "(ur - ul)")], "5/3", (LEFT, RIGHT), BOTH, NONE),
    "small factor in the linearised p*": (own.P, [CLIP, ("0.5f * (ur - ul)", "0.01f * (ur - ul)")], "5/3", (LEFT, RIGHT), BOTH, BOTH),
    "clips away from 0": (own.S, [clip("left > -2.0f", "right < 2.0f")], "5/3", ("left > (-2.0f)", "right < 2.0f"), BOTH, BOTH),
    "only the left clip": (own.S, [(own.BEFORE, "  if (left > 0.0f) left = 0.0f;")], "5/3", (LEFT,), BOTH, BOTH),
    "only the right clip": (own.S, [(own.BEFORE, "  if (right < 0.0f) right = 0.0f;")], "5/3", (RIGHT,), BOTH, BOTH),
    # open only where the floor acts: see the test below
    "a floor that lifts p*": (own.S, [CLIP, (SHOCKS, SHOCKS + "  if (ps < 2.0f) ps = 2.0f;\n")], "5/3", (LEFT, RIGHT), BOTH, NONE),
}


@functools.lru_cache(maxsize=None)
def made(name, folder):
    estimate, changes, g, crossing = CASES[name][:4]
    face = [(VACUUM, "  if (0) {\n")] if name == "no test for vacuum" else []
    path = str(own.solver(os.path.join(folder, name.replace("/", "_")), own.c_file(estimate, *changes), face=face, g=g))
    header = os.path.join(os.path.dirname(path), "gas.h")
    with open(header) as f:
        text = own.changed(f.read(), ("(5.0f / 3.0f)", "({}.0f / {}.0f)".format(*g.split("/"))))
    with open(header, "w") as f:
        f.write(text)
    m = mapping.load(path)
    J, S = w.reading_of(m, 0, os.path.dirname(path)), reading.read(m, 0)
    r = w._at(J, "estimator", 0)
    return J, S, r, [k for k in range(len(r["paths"])) if set(crossing) <= set(conditions(S, k))]


@pytest.fixture(scope="module")
def case(tmp_path_factory):
    folder = str(tmp_path_factory.mktemp("s"))
    return lambda name: made(name, folder)


def conditions(S, k):
    e, = S["est"]
    return [c[3].split(" (line")[0] for c in e["paths"][k]["conds"]]


def facts(S, k):
    e, = S["est"]
    return [tuple(c[:3]) for c in e["pre"] + e["paths"][k]["conds"]]


def above(S, k):
    """Above how many of the two pressures the conditions put p*."""
    return conditions(S, k).count("not ps <= p")


def rule(S, ks):
    """{(path, sign of pR - pL)} that the rule shows empty for colliding gases."""
    return {(k, dp) for k in ks for dp in (1, -1) if between.empty(S, facts(S, k), dp)}


def path_of(S, L, W):
    """The path of the estimator in high precision, or None if the entry function does not call it."""
    env, (e,) = speeds.entry_env(S, L, W), S["est"]
    if not speeds.follows(S["table"], e["pre"], env, {}):
        return None
    k, = [k for k, p in enumerate(e["paths"]) if speeds.follows(S["table"], p["conds"], env, {})]
    return k


def taken(J, S, r, ks, count=6000, seed=11):
    """{(path, sign of pR - pL)} that states with colliding gases take: found in floats, kept if high precision agrees."""
    rng, s, out = random.Random(seed), scan.Scan(J, r), set()
    for _ in range(count):
        size = rng.choice((0.5, 2, 6))
        L, W = ((2.0**rng.uniform(-size, size), 2.0**rng.uniform(-size, size)) for _ in "LR")
        N = s.sound(L, W) * 2.0**rng.uniform(-3, 5)
        uL = N * rng.choice((rng.random(), s.sound(L, L) / (2 * s.sound(L, W)), 2.0**rng.uniform(0, 6), -2.0**rng.uniform(0, 6)))
        k, dp = s.path(L, W, uL, uL - N), 1 if W[1] > L[1] else -1
        if k in ks and (k, dp) not in out:
            state = (Q(L[0]), Q(uL), Q(0), Q(L[1])), (Q(W[0]), Q(uL - N), Q(0), Q(W[1]))
            out |= {(path_of(S, *state), dp)}
    return out


def higher(S, k):
    """1 if the conditions put p* above pL and not above pR, -1 the other way round: the only sign of pR - pL that fits."""
    told = [c for c in conditions(S, k) if c.endswith("ps <= p")]
    return 1 if told == ["not ps <= p", "ps <= p"] else -1


@pytest.mark.parametrize("name", CASES)
def test_the_rule_against_states(case, name):
    J, S, r, ks = case(name)
    ks = [k for k in ks if "ps < 0.0f" not in conditions(S, k)]
    empty, hit = rule(S, ks), taken(J, S, r, ks)
    one = {(k, higher(S, k)) for k in ks if above(S, k) == 1}
    print(name, "paths", ks, "empty", sorted(empty), "taken", sorted(hit), "p* between", sorted(one))
    assert {dp for _, dp in one} == BOTH and not empty & hit
    assert all(above(S, k) == 1 for k, _ in empty)                              # it speaks only of p* between the pressures
    assert ({dp for _, dp in one - empty}, {dp for _, dp in one & hit}) == CASES[name][4:]


def test_a_floor_matters_only_where_it_acts(case):
    _, S, _, ks = case("a floor that lifts p*")
    ks = [k for k in ks if above(S, k) == 1 and "ps < 0.0f" not in conditions(S, k)]
    open_ = {k for k in ks if (k, higher(S, k)) not in rule(S, [k])}
    assert open_ == {k for k in ks if "ps < 2.0f" in conditions(S, k)} and 0 < len(open_) < len(ks)


CROSSING = (Q("0.002448"), Q(6770), Q(0), Q(100000)), (Q("0.001047"), Q(-10299), Q(0), Q("0.001"))


def test_a_linearised_pressure_between_the_two_can_cross(case):
    """g = 11/10: the speeds cross, so there is nothing to prove. With g = 5/3 the same gases do not take such a path."""
    _, S, _, ks = case("linearised, g = 11/10")
    k = path_of(S, *CROSSING)
    assert k in ks and above(S, k) == 1 and not between.empty(S, facts(S, k), -1)
    _, S, _, ks = case("linearised")
    assert path_of(S, *CROSSING) not in ks


def between_paths(S, ks):
    return [k for k in ks if above(S, k) == 1 and "ps < 0.0f" not in conditions(S, k)]


def shown(J, S, r, k):
    """The whole proof of (ii-a) for one path."""
    return w._empty(J, S, "estimator", tuple(r["fixed"].items()), k, r["paths"][k], False) is True


def test_the_prover_asks_the_rule(case, monkeypatch):
    """With two shocks the whole proof stands because of the rule; the linearised p* does not need it."""
    J, S, r, ks = case("two shocks")
    k = between_paths(S, ks)[0]
    assert shown(J, S, r, k)
    monkeypatch.setattr(between, "empty", lambda *_: False)
    assert not shown(J, S, r, k)
    J, S, r, ks = case("linearised")
    assert all(shown(J, S, r, k) for k in between_paths(S, ks))


def test_colliding_gases_find_what_the_other_scans_miss(case):
    """Two shocks push p* above both pressures and the speeds still cross. That needs uL - uR and the shift to fit at once."""
    J, S, r, ks = case("two shocks")
    both, = [k for k in ks if above(S, k) == 2 and "ps < 0.0f" not in conditions(S, k)]
    notes = []
    found, said = scan.states(J, r, range(len(r["paths"])), notes=notes)
    assert [x["scan"] for x in notes] == ["random states", "colliding gases"]             # this code has no constant to start at
    first, third = notes
    assert both in first["paths not hit"] and both in third["paths sought"] and both not in third["paths not hit"]
    assert said.count("; then with colliding gases: ") == 1 and not fields_check.scans(said, notes)
    assert found[both] and {path_of(S, *x) for x in found[both]} == {both}
