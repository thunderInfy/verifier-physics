"""The committed slope -> phi rule of physverify/phi_box.py: phi(r) := L(r, 1), only for L positively homogeneous of
degree 1 (decided from the syntax). The rule is common-mode with the second method (docs/limiters.md).

Convention: a = Delta_{i-1/2} = u_i - u_{i-1} (upwind side for a > 0 speed), b = Delta_{i+1/2} = u_{i+1} - u_i,
r = a/b, and the limited slope is L(a, b) = b phi(a/b) for b > 0.

Sources. Slope limiters: LeVeque 2002, Finite Volume Methods for Hyperbolic Problems (Cambridge), section 6.9
("slope-limiter methods": minmod, superbee as maxmod(sigma1, sigma2) with sigma1 = minmod(b, 2a), sigma2 =
minmod(2b, a), and the monotonized central (MC) limiter minmod((a + b)/2, 2a, 2b)). Flux limiters phi(theta), the
same four: LeVeque 2002 section 6.12 (the table of high-resolution limiters; we did not confirm the equation number
online and cite the section only); Sweby 1984, SIAM J. Numer. Anal. 21(5), pp. 995-1011 (the TVD region and the
limiters drawn in it, minmod and superbee among them). Superbee: Roe 1985 (Lectures in Appl. Math. 22). MC: van Leer
1977, J. Comput. Phys. 23. Van Leer's limiter: van Leer 1974, J. Comput. Phys. 14, pp. 361-370, phi(r) =
(r + |r|)/(1 + |r|); its slope form is the harmonic mean (a|b| + |a|b)/(|a| + |b|)."""

from __future__ import annotations

from fractions import Fraction

import pytest

from physverify import phi_box as B

PAIRS = {
    # minmod: L = minmod(a, b)  [LeVeque 2002 sec. 6.9];  phi = max(0, min(1, r))  [LeVeque 2002 sec. 6.12, Sweby 1984]
    "minmod": ("minmod(a, b)", "max(0, min(1, r))"),
    # MC: L = minmod((a + b)/2, 2a, 2b), the three-argument minmod written nested  [LeVeque 2002 sec. 6.9; van Leer 1977];
    #     phi = max(0, min((1 + r)/2, 2, 2r))  [LeVeque 2002 sec. 6.12]
    "MC": ("minmod(minmod((a + b)/2, 2*a), 2*b)", "max(0, min(min((1 + r)/2, 2), 2*r))"),
    # superbee: L = maxmod(minmod(b, 2a), minmod(2b, a)); for two values of one sign (or 0) maxmod(x, y) =
    #     x + y - minmod(x, y)  [LeVeque 2002 sec. 6.9; Roe 1985];  phi = max(0, min(1, 2r), min(2, r))  [LeVeque 2002
    #     sec. 6.12, Sweby 1984]
    "superbee": ("minmod(b, 2*a) + minmod(2*b, a) - minmod(minmod(b, 2*a), minmod(2*b, a))",
                 "max(0, max(min(1, 2*r), min(2, r)))"),
    # van Leer: L = (a|b| + |a| b)/(|a| + |b|);  phi = (r + |r|)/(1 + |r|)  [van Leer 1974; LeVeque 2002 sec. 6.12]
    "van Leer": ("(a*abs(b) + abs(a)*b)/(abs(a) + abs(b))", "(r + abs(r))/(1 + abs(r))"),
}

POINTS = sorted({Fraction(n, d) for n in range(-12, 13) for d in (1, 2, 3, 7)})        # 75 rational points


def _phi(text):
    e, boxes = B.read(text, "phi")
    assert not boxes
    return e


@pytest.mark.parametrize("name", sorted(PAIRS))
def test_normalised_slope_limiter_equals_the_printed_phi_at_rational_points(name):
    slope, printed = PAIRS[name]
    L, _ = B.read(slope, "slope")
    assert B.degree(L) == 1
    phi, ref = B.normalise(L), _phi(printed)
    assert len(POINTS) >= 20
    for r in POINTS:
        assert B.ev_point(phi, {"r": r}) == B.ev_point(ref, {"r": r}), (name, r)


@pytest.mark.parametrize("name", sorted(PAIRS))
def test_normalised_slope_limiter_equals_the_printed_phi_symbolically_per_piece(name):
    # the exact decision of "L(r, 1) - phi(r) = 0 for every real r": on every piece the difference is the
    # rational function 0 (N = 0), and every rational switch point is checked by exact evaluation
    slope, printed = PAIRS[name]
    phi = B.normalise(B.read(slope, "slope")[0])
    diff = B.X.E("sub", (phi, _phi(printed)))
    d = B.decide([("L(r, 1) = phi(r)", "==", diff, (None, False, None, False))], {})
    assert d["holds"], d.get("counterexample")
    pieces = d["certificate"]["pieces"]
    assert len(pieces) >= 3 and all(p["conditions"]["L(r, 1) = phi(r)"]["N"] == [] for p in pieces)


@pytest.mark.parametrize("name", sorted(PAIRS))
def test_the_slope_form_gets_the_verdicts_of_the_phi_form(name):
    slope, printed = PAIRS[name]
    for prop in B.PROPERTIES:
        a = B.check({"phi": slope, "form": "slope", "property": prop})
        b = B.check({"phi": printed, "form": "phi", "property": prop})
        assert a["verdict"] == b["verdict"] == B.VERIFIED, (prop, a["text"], b["text"])
        assert a["normalised"] is True and b["normalised"] is False
        assert a["certificate"]["normalisation"]["common_mode"] is True


@pytest.mark.parametrize("slope, why", [
    ("a + 1", "a sum of degrees 1 and 0"),
    # minmod with an absolute threshold eps = 1/1000: not homogeneous
    ("max(0, min(a, b) - 1/1000) + min(0, max(a, b) + 1/1000)", "a sum of degrees 1 and 0"),
    ("a*b/(abs(a) + 1)", "a sum of degrees 1 and 0"),
    ("a*b", "degree 2, not 1"),
    ("minmod(a, b)/b", "degree 0, not 1"),
])
def test_a_non_homogeneous_slope_limiter_is_refused(slope, why):
    v = B.check({"phi": slope, "form": "slope", "property": "L1"})
    assert v["verdict"] == B.UNKNOWN and v["normalised"] is True
    assert v["reason"].startswith("normalisation refused: ") and why in v["reason"], v["reason"]


def test_the_literal_zero_has_every_degree_and_constants_have_degree_0():
    assert B.degree(B.read("max(0, a)", "slope")[0]) == 1
    assert B.degree(B.read("0.500000*(a + b)", "slope")[0]) == 1      # a box constant has degree 0
    assert B.degree(B.read("0*a + 0", "slope")[0]) == B.ANY
