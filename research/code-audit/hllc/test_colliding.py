"""Gases that collide so fast that the estimated speeds cross: SL > 0 > SR. An entry function that clips both at zero then takes
a path of its own. Whether a state reaches it depends on the estimator: with min/max speeds none does, with one-sided speeds
or a pressure factor many do. The path must then be run, and a mistake that sits only on it must be seen."""
import os
import sys

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import judge_join as jj  # noqa: E402
import mapping  # noqa: E402
import own_estimates as own  # noqa: E402
import proofs  # noqa: E402
import reading  # noqa: E402
import wiring as w  # noqa: E402
sys.path[:] = before

E = "    estimate(ql, qr, dim, &sl, &sm, &sr);\n"
CLIP = "    if (sl > 0.0f) sl = 0.0f;\n    if (sr < 0.0f) sr = 0.0f;\n"
BOTH = 1                                             # the entry path with SL > 0 and SR < 0
CROSSING = ("one-sided", "pressure, linearised")
LEFT, RIGHT = ("".join(f"    out->f[{i}] = f{s}{x};\n" for i, x in (("0", "0"), ("1 + dim", "n"), ("1 + other", "t"), ("3", "3")))
               for s in "lr")
RIGHT_FIRST = [("  if (sl >= at) {\n" + LEFT, "  if (sr <= at) {\n" + RIGHT),
               ("  } else if (sr <= at) {\n" + RIGHT, "  } else if (sl >= at) {\n" + LEFT)]
SAMPLERS = {"left edge first": [], "right edge first": RIGHT_FIRST}


def only_there(line):
    """The correct clip, but with this line where both speeds would be clipped."""
    return f"    if (sl > 0.0f && sr < 0.0f) {{ {line} }} else {{\n{CLIP}    }}\n"


def loaded(folder, estimate, lines=CLIP, sampler=(), **more):
    return mapping.load(str(own.solver(folder, own.c_file(estimate), face=[(E, E + lines), *sampler], **more)))


def paths_hit(J):
    return {w.joined(J, env)["path"] for env, _, _ in w.inputs_for(J, w.colliding(J["m"]["g"]))}


@pytest.mark.parametrize("g", ["7/5", "5/3"])
def test_the_states(g):
    from fractions import Fraction as Q
    states = w.colliding(Q(g))
    assert len(states) == len(set(states)) == 26 and states == w.colliding(Q(g))
    for L, W in states:
        assert all(float(x) == x for x in (*L, *W)) and L[0] > 0 and L[3] > 0 and W[0] > 0 and W[3] > 0
        a, c = (float(Q(g) * x[3] / x[0]) ** 0.5 for x in (L, W))
        assert L[1] - a > 0 > W[1] + c               # so uR - uL < 0: no vacuum
    assert sum(L[0] != W[0] and L[3] != W[3] for L, W in states) >= 20


@pytest.mark.parametrize("d", [0, 1])
@pytest.mark.parametrize("estimate", [*CROSSING, "min/max"])
def test_the_states_reach_the_path_where_speeds_cross(tmp_path, estimate, d):
    J = w.reading_of(loaded(tmp_path / "s", estimate), d, str(tmp_path))
    assert (BOTH in paths_hit(J)) == (estimate in CROSSING)


@pytest.mark.parametrize("estimate", [*CROSSING, "min/max"])
def test_the_path_is_shown_empty_only_if_no_state_reaches_it(tmp_path, estimate):
    m = loaded(tmp_path / "s", estimate)
    J, S = w.reading_of(m, 0, str(tmp_path)), reading.read(m, 0)
    why = w._empty(J, S, "entry", (), BOTH, J["entry"]["paths"][BOTH], False)
    assert why is True if estimate == "min/max" else why.startswith("a proof that no state reaches it was not found")


def test_with_a_declared_floor_the_path_is_not_shown_empty(tmp_path):
    """The proof would leave out the states below the floor."""
    m = loaded(tmp_path / "s", "min/max")
    J, S = w.reading_of(m, 0, str(tmp_path)), reading.read(m, 0)
    S["floors"] = {"rho": w.Q(1, 10**6)}
    assert "floors are declared" in w._empty(J, S, "entry", (), BOTH, J["entry"]["paths"][BOTH], False)


def test_with_an_input_that_is_not_known_the_path_is_not_shown_empty(tmp_path, monkeypatch):
    """The entry function and the estimator both say ql.rho. If the call does not say what the estimator gets, the one is not
    taken for the other."""
    m = loaded(tmp_path / "s", "min/max")
    J, S = w.reading_of(m, 0, str(tmp_path)), reading.read(m, 0)
    real = w._given
    monkeypatch.setattr(w, "_given", lambda a: [(n, None if n == "ql.rho" else x) for n, x in real(a)])
    why = w._empty(J, S, "entry", (), BOTH, J["entry"]["paths"][BOTH], False)
    assert why is not True and "not known what the estimator gets as ql.rho" in why


def judged(folder, *args):
    m = loaded(folder / "s", *args)
    J, S = w.reading_of(m, 0, str(folder)), reading.read(m, 0)
    out = jj.judge_wiring(J, S, jj.states_for(J, 20), True)
    for c, v in out.items():
        print(c, v["verdict"], v["reason"])
    assert out["(ii-a)"]["verdict"] == "TESTED", out["(ii-a)"]["reason"]
    return J, out["(i)"], out["(ii-b)"], proofs.roles(S)


@pytest.mark.parametrize("sampler", list(SAMPLERS))
@pytest.mark.parametrize("estimate", CROSSING)
def test_a_correct_clip(tmp_path, estimate, sampler):
    _, one, two, said = judged(tmp_path, estimate, CLIP, SAMPLERS[sampler])
    assert one["verdict"] == "FACT" and one["reason"].startswith("variant: clipped at zero. ")
    assert two["verdict"] == "TESTED" and said == []


# The mistake: (the verdict with each sampler, does it change a flux at position 0 with each sampler?)
MISTAKES = {
    "SR = 1": ("sl = 0.0f; sr = 1.0f;", ("FAULT", "FAULT"), (False, True)),
    "SR = -1": ("sl = 0.0f; sr = -1.0f;", ("UNKNOWN", "FAULT"), (False, False)),
    "neither is clipped": ("", ("UNKNOWN", "UNKNOWN"), (False, False)),
}


@pytest.mark.parametrize("sampler", list(SAMPLERS))
@pytest.mark.parametrize("name", list(MISTAKES))
def test_a_mistake_on_this_path_only(tmp_path, name, sampler):
    """SR = -1 changes no flux if the sampler asks the left edge first: at x <= 0 it is the left flux, at x > 0 the right one,
    as with SR = 0. If it asks the right edge first, the flux at -1 <= x < 0 changes. Nothing is a FAULT that no state shows."""
    line, verdicts, at_zero = MISTAKES[name]
    n = list(SAMPLERS).index(sampler)
    J, one, two, said = judged(tmp_path / "a", "one-sided", only_there(line), SAMPLERS[sampler])
    right = w.reading_of(loaded(tmp_path / "b" / "s", "one-sided", CLIP, SAMPLERS[sampler]), 0, str(tmp_path / "b"))
    where = next(x for x, r in J["m"]["entry"]["inputs"].items() if r == "position")
    changed = [env[where] for env, _, _ in w.inputs_for(J, w.colliding(J["m"]["g"]))
               if not w.same(J, w.call(J, "audited", env), w.call(right, "audited", env))]
    print(len(changed), "fluxes changed,", sum(x == 0 for x in changed), "at position 0")
    assert one["verdict"] == two["verdict"] == verdicts[n] and said
    assert (0 in changed) == at_zero[n]
    if verdicts[n] == "FAULT":
        assert changed and w.joined(J, two["witness"]["inputs"])["path"] == BOTH
