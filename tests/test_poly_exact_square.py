"""The normal form's square root of an exact square (physverify/schemes/poly.py: square_root, sqrt).

sqrt(r^2) is r when r is non-negative by form, and otherwise c * sqrt(r0^2) with r = c * r0 primitive: one atom
for r, -r, 4r^2, r^2/4. Nothing may use |r| = r where r can be negative."""
import json
import random
from fractions import Fraction
from pathlib import Path

import pytest

from physverify.expr import parse
from physverify.schemes import checks, load, poly as P

ROOT = Path(__file__).resolve().parent.parent
MAX_FORM = ROOT / "specs" / "generated" / "burgers" / "godunov-max-form.json"


def _p(s):
    return P.from_expr(parse(s))


def _same(a, b):
    return P.add(a, b, -1) == {}


@pytest.mark.parametrize("p, r", [
    ("u^2 + 2*u + 1", "u + 1"),
    ("u^6", "u^3"),
    ("x^2/9 + 2*x/3 + 1", "x/3 + 1"),                          # rational coefficients
    ("4*x^2*y^2 - 4*x*y*z + z^2", "2*x*y - z"),               # multivariate; the leading coefficient is > 0
    ("(uL - uR)^2", "uL - uR"),
    ("(uR - uL)^2", "uL - uR"),                                # the sign of r is fixed: the same root
    ("u^2/v^2", "u/v"),                                        # Laurent exponents
    ("(u^2/2 + v^2/2)^2", "u^2/2 + v^2/2"),
    ("(a + b + c)^2 / 4", "a/2 + b/2 + c/2"),
])
def test_square_root_finds_the_root(p, r):
    got = P.square_root(_p(p))
    assert got is not None and _same(got, _p(r)) and P.mul(got, got) == _p(p)


@pytest.mark.parametrize("p", ["u^2 + 2*u + 2", "x^2 + y^2", "2*u^2", "u^3", "-u^2", "u^2 - 1", "u^4 + u^2",
                               "x^2*y", "u^2 + 2*u*v", "1/2", "sqrt(u^2 + 1)"])
def test_square_root_refuses_a_non_square(p):
    assert P.square_root(_p(p)) is None


def test_square_root_round_trips_random_polynomials():
    rng = random.Random(1534)
    names = ["u", "v", "w"]
    for _ in range(200):
        r = {}
        for _ in range(rng.randint(1, 5)):
            m = P._mono({("v", n): rng.randint(-1, 3) for n in rng.sample(names, rng.randint(0, 3))})
            r[m] = r.get(m, 0) + Fraction(rng.randint(-9, 9), rng.randint(1, 5))
        r = {m: c for m, c in r.items() if c}
        if not r:
            continue
        p = P.mul(r, r)
        got = P.square_root(p)
        assert got is not None and (got == r or got == P.scale(r, -1)), (P.show(r), got and P.show(got))
        q = P.add(p, P.mul(P.var("u"), P.var("v")))          # r^2 + u*v: rarely a square; never a wrong root
        got = P.square_root(q)
        assert got is None or P.mul(got, got) == q


@pytest.mark.parametrize("e, nf", [("sqrt(u^4/4)", "u^2/2"), ("sqrt(u^4)", "u^2"), ("sqrt((u^2 + v^2)^2)", "u^2 + v^2"),
                                   ("sqrt((u^2/2)^2) - u^2/2", "0")])
def test_sqrt_of_a_nonnegative_square_is_its_root(e, nf):
    assert _same(_p(e), _p(nf))


def test_sqrt_of_any_other_square_keeps_one_canonical_atom():
    atom = _p("sqrt(u^2)")
    assert P.variables(atom) == {"u"} and list(atom.values()) == [1] and len(atom) == 1      # still an atom: |u|
    assert _same(_p("sqrt(4*u^2)"), P.scale(atom, 2)) and _same(_p("sqrt(u^2/4)"), P.scale(atom, Fraction(1, 2)))
    assert _same(_p("sqrt((-u)^2)"), atom)
    d = _p("sqrt((uL - uR)^2)")
    for e in ("sqrt((uR - uL)^2)", "sqrt(uL^2 - 2*uL*uR + uR^2)"):     # the expanded form was refused before
        assert _same(_p(e), d)
    assert _same(_p("sqrt((2*uL - 2*uR)^2/9)"), P.scale(d, Fraction(2, 3)))
    assert _same(_p("sqrt(u^4/4) - sqrt(u^4)/2"), {})
    assert _same(_p("sqrt(u^4*v^2/9)"), _p("sqrt(u^4*v^2)/3"))                     # v to an odd power: an atom


def test_no_absolute_value_is_dropped_where_r_can_be_negative():
    rng = random.Random(15)
    for e, r in (("sqrt((u - 1)^2)", "u - 1"), ("sqrt(4*u^2)", "2*u"), ("sqrt((uL - uR)^2/4)", "(uL - uR)/2"),
                 ("sqrt(u^2*v^2)", "u*v"), ("sqrt(u^2/v^2)", "u/v"), ("sqrt((u^2 - v^2)^2)", "u^2 - v^2")):
        p, q = _p(e), _p(r)
        for _ in range(30):
            pt = {n: Fraction(rng.randint(-20, 20) or 1, rng.randint(1, 6)) for n in ("u", "v", "uL", "uR")}
            assert P.evaluate(p, pt) == abs(P.evaluate(q, pt)), (e, pt)


def test_substitution_closes_an_atom_on_an_exact_square():
    p = _p("sqrt(uL^2) + sqrt((uL - uR)^2)")
    assert _same(P.subst(p, {"uL": _p("u^2"), "uR": _p("u^2")}), _p("u^2"))
    assert _same(P.subst(p, {"uL": _p("2*u"), "uR": _p("u")}), P.scale(_p("sqrt(u^2)"), 3))


def test_godunov_max_form_is_consistent_and_a_broken_twin_is_refuted():
    spec = load(MAX_FORM)
    r = checks.consistency(spec)
    assert r["status"] == checks.VERIFIED and "normalizes to 0" in r["detail"]
    flux = json.loads(MAX_FORM.read_text())["scheme"]["numerical_flux"]
    assert flux.endswith("^2))/2")
    for broken in (flux[:-1] + "3",                                           # max(a, b) * 2/3
                   flux.replace(" + sqrt((((", " - sqrt((((", 1)):           # min(a, b) = (a + b - |a - b|)/2
        twin = {**spec, "scheme": {**spec["scheme"], "numerical_flux": broken}}
        assert checks.consistency(twin)["status"] == checks.REFUTED, broken


def test_lean_proof_rewrites_only_the_nonnegative_exact_root():
    """The planner's consistency proof for the max form rewrites sqrt(arg) = u^2/2 before `ring` (Lean's
    simp set cannot); sqrt(u^2), whose root u can be negative, gets no step."""
    from physverify.schemes import lean_cert, lean_planner
    spec = load(MAX_FORM)
    obs = lean_cert.obligations(spec, checks.consistency(spec), "s0")
    proof = dict((n, p) for n, _, p in obs)["s0_consistency_0"]
    steps = [line for line in proof.splitlines() if line.startswith("try (have ")]
    assert len(steps) == 1 and steps[0].startswith("try (have hK0 : Real.sqrt ")
    assert " = (((1 : ℝ) / 2) * (q 0) ^ (2 : ℕ)) := (by rw [show " in steps[0]
    assert steps[0].endswith("exact Real.sqrt_sq (by positivity)); rw [hK0])")
    assert proof.endswith(lean_planner.RING)
