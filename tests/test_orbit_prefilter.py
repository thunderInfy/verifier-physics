"""The orbit tool's pre-filter (untrusted, but it should be exact): h(r) = r³ f(r) at aphelion < at
perihelion, in exact arithmetic for a rational force law."""
from pathlib import Path

import pytest

from physverify import registry
from physverify.expr import parse
from physverify.theory import load_theory
from physverify.tools import orbit

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = registry.load(sorted((ROOT / "data").glob("**/*.json")))
ORBITS = [ev for ev in EVIDENCE if ev.extra.get("orbit")]


def proposed(name):
    return orbit.propose(load_theory(ROOT / "theories" / f"{name}.json"), EVIDENCE)


def routes(name):
    """The route lemma of each proposed candidate (of_eccentric, of_hconstant), by the obligation the judge builds."""
    from physverify.obligations import build
    th = load_theory(ROOT / "theories" / f"{name}.json")
    evs = {e.id: e for e in EVIDENCE}
    return [build(c.kind, c.args, th, evs).conclusion.removeprefix("PhysVerify.OrbitExcluded.") for c in proposed(name)]


def test_inverse_cube_never_proposed_for_eccentric_excluded_proposed_for_the_degenerate_route():
    # K/r^3: h = K at every radius, so h(aphelion) < h(perihelion) never holds. In floats r^3 * K / r^3
    # is not always exactly K, and 3 of the 9 orbits got past the filter (Lean then rejected them).
    # The degenerate route (h the same at every r > 0, PhysVerify.OrbitExcluded.of_hconstant) is proposed on every orbit.
    assert ORBITS
    assert routes("inverse-cube-force") == ["of_hconstant"] * len(ORBITS)


def test_inverse_square_never_proposed():
    assert proposed("newton-gravity") == []


def test_inverse_fourth_proposed_on_every_orbit():
    assert routes("inverse-fourth-force") == ["of_eccentric"] * len(ORBITS)


@pytest.mark.parametrize("name", ["newton-gravity", "power-law-2.1", "inverse-fourth-force"])
def test_degenerate_route_never_proposed_when_h_is_not_constant(name):
    """h = GM r, h ∝ r^0.9 (r^(-1/10) is not rational), h = K/r."""
    assert "of_hconstant" not in routes(name)
    th = load_theory(ROOT / "theories" / f"{name}.json")
    assert not any(orbit._h_equal_at_box_radii(orbit._orbit_spec(th, ev)) for ev in ORBITS)


def _spec(f, x=8.58, y=20.82):
    th = load_theory(ROOT / "theories" / "inverse-cube-force.json")
    return (th.central_force[0], parse(f), (x, x + 1, y, y + 1), {}, ["K"])


@pytest.mark.parametrize("f,constant", [
    ("K/r^3", True), ("K*r^(-3)", True), ("K/(r*r*r)", True), ("K*r^-3", True),
    ("K/r^3 + 1/1000000*K/r^4", False),     # h = K + eps K/r: a near miss, not constant
    ("K/r^3 + K/r^3", True), ("K/r^2", False), ("K/r^4", False),
    ("K/sqrt(r)^6", False),                 # not rational: the degenerate route is not tried
])
def test_degenerate_choice_is_exact_on_rational_laws(f, constant):
    assert orbit._h_equal_at_box_radii(_spec(f)) is constant


def test_exact_at_a_float_rounding_point():
    th = load_theory(ROOT / "theories" / "inverse-cube-force.json")
    rsym, _ = th.central_force
    x, y = 8.58, 20.82              # the float version of the filter let K/r^3 through here
    spec = (rsym, parse("K/r^3"), (x, x, y, y), {}, ["K"])
    assert not orbit._promising(th, spec)
    spec = (rsym, parse("K/r^4"), (x, x, y, y), {}, ["K"])
    assert orbit._promising(th, spec)
    spec = (rsym, parse("K/sqrt(r)^6"), (x, x, y, y), {}, ["K"])     # not rational: intervals, can't tell
    assert orbit._promising(th, spec)
