"""Kernel tests of physverify/phi_box.py: a limiter phi(r) read with box semantics against L1..L4.

Every expected verdict below is derived by hand in its comment, from the definitions in the module docstring:
  L1  phi = 0 for r <= 0, 0 <= phi <= min(2r, 2) for r > 0;  L2  phi(1) = 1;  L3  phi(1/r) = phi(r)/r for r > 0;
  L4  phi = 0 for r <= 0, r <= phi <= min(2r, 1) on (0, 1], 1 <= phi <= min(r, 2) on [1, inf).
check() re-checks every VERIFIED/REFUTED certificate before printing; the tests call the re-check again to make it
visible, and damage certificates to see the re-check reject them."""

from __future__ import annotations

import copy
from fractions import Fraction

import pytest

from physverify import phi_box as B
from physverify import phi_box_recheck as RC

# the textbook limiters as phi(r) (sources in tests/test_phi_normalise.py, where each is also a slope limiter)
LIMITERS = {
    "minmod": "max(0, min(1, r))",
    "superbee": "max(0, max(min(2*r, 1), min(r, 2)))",
    "MC": "max(0, min(min(2*r, (1 + r)/2), 2))",
    "van Leer": "(r + abs(r))/(1 + abs(r))",
    # van Albada et al. 1982 (Astron. Astrophys. 108), as usually printed: no clipping for r < 0
    "van Albada": "(r^2 + r)/(r^2 + 1)",
    # the variant with phi = 0 for r <= 0
    "van Albada (clipped)": "max(0, r)*(r + 1)/(r^2 + 1)",
    # Koren 1993 (in: Numerical Methods for Advection-Diffusion Problems, Vieweg), the third-order kappa = 1/3 limiter
    "Koren": "max(0, min(min(2*r, (1 + 2*r)/3), 2))",
}

V, R_, U_ = B.VERIFIED, B.REFUTED, B.UNKNOWN
EXPECTED = {
    # minmod = max(0, min(1, r)): 0 for r <= 0; r on (0, 1], 1 after. L1: r <= 2r and 1 <= 2. L2: min(1, 1) = 1.
    # L3: min(1, 1/r) = min(r, 1)/r. L4: it is the lower edge: phi = r on (0, 1] (<= min(2r, 1)), 1 on [1, inf).
    ("minmod", "L1"): V, ("minmod", "L2"): V, ("minmod", "L3"): V, ("minmod", "L4"): V,
    # superbee = max(0, min(2r, 1), min(r, 2)): 2r on (0, 1/2], 1 on [1/2, 1], r on [1, 2], 2 after. L1: each piece
    # <= min(2r, 2). L2: max(0, 1, 1) = 1. L3: phi(1/r) = max(min(2/r, 1), min(1/r, 2)) = max(min(2, r), min(1, 2r))/r.
    # L4: the upper edge: min(2r, 1) on (0, 1], min(r, 2) on [1, inf), and >= r resp. >= 1 there.
    ("superbee", "L1"): V, ("superbee", "L2"): V, ("superbee", "L3"): V, ("superbee", "L4"): V,
    # MC = max(0, min(2r, (1 + r)/2, 2)): 2r on (0, 1/3], (1 + r)/2 on [1/3, 3], 2 after. L1: (1 + r)/2 <= 2r iff
    # r >= 1/3. L2: min(2, 1, 2) = 1. L3: min(2/r, (1 + 1/r)/2, 2) = min(2, (r + 1)/2, 2r)/r. L4: on [1/3, 1]
    # (1 + r)/2 >= r and <= 1; on [1, 3] (1 + r)/2 >= 1 and <= r; 2 <= r after 3.
    ("MC", "L1"): V, ("MC", "L2"): V, ("MC", "L3"): V, ("MC", "L4"): V,
    # van Leer = (r + |r|)/(1 + |r|): 0 for r <= 0, 2r/(1 + r) for r > 0. L1: 2r/(1 + r) <= 2r and < 2. L2: 2/2.
    # L3: (2/r)/(1 + 1/r) = 2/(r + 1) = phi(r)/r. L4: 2r/(1 + r) >= r iff r <= 1, <= 1 iff r <= 1; on [1, inf)
    # >= 1 and <= r iff r >= 1, < 2.
    ("van Leer", "L1"): V, ("van Leer", "L2"): V, ("van Leer", "L3"): V, ("van Leer", "L4"): V,
    # van Albada (r^2 + r)/(r^2 + 1): at r = -2 it is 2/5 != 0, so L1 and L4 fail on r <= 0. L2: 2/2 = 1.
    # L3: (1/r^2 + 1/r)/(1/r^2 + 1) = (1 + r)/(1 + r^2) = phi(r)/r.
    ("van Albada", "L1"): R_, ("van Albada", "L2"): V, ("van Albada", "L3"): V, ("van Albada", "L4"): R_,
    # clipped: 0 for r <= 0; r > 0: (r^2 + r)/(r^2 + 1) <= 2r iff r(2r^2 - r + 1) >= 0 (discriminant -7), <= 2
    # iff r^2 - r + 2 >= 0; L4: >= r iff r^2 >= r^3 (r <= 1), <= 1 iff r <= 1; on [1, inf) >= 1, <= r, < 2.
    ("van Albada (clipped)", "L1"): V, ("van Albada (clipped)", "L2"): V, ("van Albada (clipped)", "L3"): V,
    ("van Albada (clipped)", "L4"): V,
    # Koren = max(0, min(2r, (1 + 2r)/3, 2)): 2r on (0, 1/4], (1 + 2r)/3 on [1/4, 5/2], 2 after. L1 and L2
    # (min(2, 1, 2) = 1) hold. L3 fails: phi(3) = 2, phi(1/3) = min(2/3, 5/9, 2) = 5/9, so at r = 1/3
    # phi(1/r) - phi(r)/r = 2 - 5/3 = 1/3 != 0. L4: (1 + 2r)/3 >= r iff r <= 1, <= 2r iff r >= 1/4, <= 1 on
    # (0, 1]; on [1, 5/2] >= 1 and <= r; 2 <= r after 5/2.
    ("Koren", "L1"): V, ("Koren", "L2"): V, ("Koren", "L3"): R_, ("Koren", "L4"): V,
}


def _check(phi, prop, form="phi"):
    v = B.check({"phi": phi, "form": form, "property": prop})
    if v["verdict"] in (V, R_):
        assert RC.recheck(v["certificate"]) == (True, None), v
    return v


@pytest.mark.parametrize("name, prop", sorted(EXPECTED))
def test_textbook_limiter_verdicts(name, prop):
    v = _check(LIMITERS[name], prop)
    assert v["verdict"] == EXPECTED[(name, prop)], v["text"]
    assert v["exact"] and not v["normalised"]
    assert v["text"].startswith(f"{v['verdict']}: this limiter ")


def test_refutations_carry_an_exact_counterexample():
    v = _check(LIMITERS["Koren"], "L3")
    c = v["certificate"]
    r0 = Fraction(c["r0"])
    phi, _ = B.read(LIMITERS["Koren"], "phi")
    lhs = B.ev_point(phi, {"r": 1 / r0}) - B.ev_point(phi, {"r": r0}) / r0
    assert lhs != 0 and c["enclosure"] == [str(lhs), str(lhs)]
    v = _check(LIMITERS["van Albada"], "L1")
    r0 = Fraction(v["certificate"]["r0"])
    assert r0 <= 0 and (r0 * r0 + r0) / (r0 * r0 + 1) != 0


def test_an_irrational_switch_point_is_isolated_and_covered_by_continuity():
    # min(r^2, 2r, 3/2) switches at r = sqrt(3/2) (irrational): L1 holds (r^2 <= 2r on (0, 2) and 3/2 <= 2)
    v = _check("max(0, min(min(r*r, 2*r), 3/2))", "L1")
    assert v["verdict"] == V
    bps = v["certificate"]["decision"]["breakpoints"]
    assert any("root_in" in b for b in bps)
    a, b = (Fraction(x) for x in next(b["root_in"] for b in bps if "root_in" in b and Fraction(b["root_in"][0]) > 0))
    assert a * a < Fraction(3, 2) < b * b


# ---------------------------------------------------------------- box semantics

MC_BOX = "max(0, min(min(2*r, {c}*(1 + r)), 2))"


def test_mc_with_a_short_decimal_is_exact_by_the_s6_rule():
    # "0.50" has 2 significant digits < S = 6: typed_entry reads it as exactly 1/2, so there is no box
    v = _check(MC_BOX.format(c="0.50"), "L4")
    assert v["verdict"] == V and v["exact"] and v["certificate"]["box"] == {}


@pytest.mark.parametrize("prop", ["L1", "L2", "L3", "L4"])
def test_mc_printed_to_six_digits_is_verified_with_witness_one_half(prop):
    # "0.500000" has 6 significant digits: the box [0.4999995, 0.5000005]; its simplest rational is 1/2, and
    # with 1/2 this is MC, which satisfies L1..L4 (above)
    v = _check(MC_BOX.format(c="0.500000"), prop)
    assert v["verdict"] == V, v["text"]
    assert v["certificate"]["witness"] == {"c1": "1/2"}
    assert v["text"] == f"VERIFIED: a limiter in the box satisfies {prop} (witness: c1 = 1/2)"


def test_a_decimal_far_off_is_refuted_with_the_enclosure():
    # 0.700000 (1 + r) at r = 1 is 1.4 +- 1e-6, never 1: L2 fails for every point of the box
    v = _check(MC_BOX.format(c="0.700000"), "L2")
    c = v["certificate"]
    assert v["verdict"] == R_ and c["r0"] == "1" and c["condition"] == "phi(1) = 1"
    lo, hi = (Fraction(x) for x in c["enclosure"])
    assert lo == Fraction(399999, 1000000) and hi == Fraction(400001, 1000000)    # phi(1) - 1 = 2 c1 - 1
    assert "box per entry: +-5e-7 on c1" in v["text"] and v["text"].startswith("REFUTED: no limiter in the box")


def test_a_box_that_excludes_the_witness_is_refuted():
    # 0.5000001 has 7 digits: its box [0.50000005, 0.50000015] excludes 1/2, so phi(1) = 2 c1 != 1 everywhere
    v = _check(MC_BOX.format(c="0.5000001"), "L2")
    assert v["verdict"] == R_
    # but L1 holds for points of that box (c1 (1 + r) is still between the other edges): an exact witness
    v = _check(MC_BOX.format(c="0.5000001"), "L1")
    assert v["verdict"] == V and Fraction(v["certificate"]["witness"]["c1"]) != Fraction(1, 2)


# ---------------------------------------------------------------- damaged certificates

def _verified_cert():
    return B.check({"phi": MC_BOX.format(c="0.500000"), "form": "phi", "property": "L4"})["certificate"]


def test_the_recheck_rejects_a_witness_outside_the_box():
    c = _verified_cert()
    c["witness"]["c1"] = "1/3"
    assert RC.recheck(c)[0] is False


def test_the_recheck_rejects_a_missing_breakpoint():
    c = _verified_cert()
    bps = c["decision"]["breakpoints"]
    c["decision"]["breakpoints"] = [b for b in bps if b != {"r": "1/3"}]
    assert len(c["decision"]["breakpoints"]) == len(bps) - 1
    ok, why = RC.recheck(c)
    assert not ok and "root in the gap" in why


def test_the_recheck_rejects_a_shrunk_box():
    c = _verified_cert()
    c["box"]["c1"] = ["1/2", "1/2"]
    assert RC.recheck(c)[0] is False


def test_the_recheck_rejects_a_wrong_isolating_interval():
    c = B.check({"phi": "max(0, min(min(r*r, 2*r), 3/2))", "form": "phi", "property": "L1"})["certificate"]
    d = copy.deepcopy(c)
    k = next(i for i, b in enumerate(d["decision"]["breakpoints"]) if "root_in" in b)
    d["decision"]["breakpoints"][k] = {"root_in": ["100", "101"]}
    assert RC.recheck(d)[0] is False


def test_the_recheck_rejects_a_moved_r0_and_a_wrong_enclosure():
    c = B.check({"phi": MC_BOX.format(c="0.700000"), "form": "phi", "property": "L2"})["certificate"]
    d = copy.deepcopy(c)
    d["r0"] = "2"
    assert RC.recheck(d)[0] is False
    d = copy.deepcopy(c)
    d["enclosure"] = ["5", "6"]
    assert RC.recheck(d)[0] is False
    d = copy.deepcopy(c)
    d["property"] = "L1"                 # the same r0 and condition name under another property
    assert RC.recheck(d)[0] is False


def test_a_failed_recheck_makes_the_verdict_unknown(monkeypatch):
    monkeypatch.setattr(RC, "recheck", lambda c: (False, "forced"))
    v = B.check({"phi": LIMITERS["MC"], "form": "phi", "property": "L1"})
    assert v["verdict"] == U_ and v["reason"] == "certificate failed re-check: forced"


# ---------------------------------------------------------------- refusals and independence

@pytest.mark.parametrize("phi, why", [
    ("max(0, min(1, 1e-3*r))", "literal"),
    ("max(0, min(1, .5*r))", "literal"),
    ("max(0, min(1, x))", "name"),
    ("sqrt(r)", "sqrt"),
    ("exp(r)", "name"),
])
def test_inputs_outside_the_syntax_are_unknown(phi, why):
    v = B.check({"phi": phi, "form": "phi", "property": "L1"})
    assert v["verdict"] == U_ and why in v["reason"]


def test_an_unknown_property_is_unknown():
    assert B.check({"phi": "r", "form": "phi", "property": "L5"})["verdict"] == U_


def test_the_rechecker_imports_nothing_from_phi_box():
    import ast
    tree = ast.parse(open(RC.__file__).read())
    mods = {n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
    mods |= {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    names = {a.name for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) for a in n.names}
    assert mods <= {"__future__", "re", "fractions", "recheck_algebra"} and "phi_box" not in names, (mods, names)
