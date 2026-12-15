"""The seeded-referee planting rules (research/next-paper/seeded-referee/probe/plant.py) on hand-checked statements:
each expected plant below was written by hand from the statement and the rule, then compared with the code's. No
Lean; the probe's helpers (polarity certificate, token diff, Q-a triviality) on the same statements."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROBE = ROOT / "research/next-paper/seeded-referee/probe"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


P = _load("plant", PROBE / "plant.py")
PR = _load("seeded_probe", PROBE / "probe.py")

# pilot 1 w09, a writer text (upwind positivity on [0, 1])
UPW = ("∀ (nu : ℝ), 0 ≤ nu → nu ≤ 1 → Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => w 2 - nu * (w 2 - w 1))")
# pilot 1 w06's update with its two 3/2 sites, and a few more coefficient shapes
COEF = ("∀ (nu : ℝ), 0 ≤ nu → nu ≤ 1 → Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => "
        "w 2 - (3 / 2 : ℝ) * (nu / (3 / 2 : ℝ)) * (w 2 - w 1))")
# a refutation with an entropy-style conclusion over uL, uR
ENT = "¬ (∀ (lam : ℝ), 0 < lam → ∀ (uL uR : ℝ), 0 ≤ (uR - uL) * (uR + uL) / 2)"
# a MonotoneOn3 refutation with a state domain (cl65's shape)
MONO = ("¬ (∀ lam : ℝ, 0 < lam → PhysVerify.Scheme.MonotoneOn3 (fun x : ℝ => 0 ≤ (lam * x + (1 : ℝ))) "
        "(fun um1 u0 up1 : ℝ => u0 - lam * (up1 - um1)))")


def _by(ps, rule):
    return sorted(p.planted for p in ps if p.rule == rule)


def test_o_swap_and_shift_on_stencil_values():
    ps = P.plants_O(UPW)
    # the leaf reads w 1 and w 2: one swap (every occurrence in the leaf) ...
    assert _by(ps, "O-swap") == [
        "∀ (nu : ℝ), 0 ≤ nu → nu ≤ 1 → Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => w 1 - nu * (w 1 - w 2))"]
    # ... and a shift of one occurrence by one, inside Fin 5: three occurrences, w 2 / w 2 / w 1, each up and down
    shifts = _by(ps, "O-shift")
    assert len(shifts) == 6
    assert "∀ (nu : ℝ), 0 ≤ nu → nu ≤ 1 → Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => w 2 - nu * (w 2 - w 0))" in shifts
    assert "∀ (nu : ℝ), 0 ≤ nu → nu ≤ 1 → Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => w 3 - nu * (w 2 - w 1))" in shifts


def test_o_swap_named_states_no_shift_for_uL_uR():
    ps = P.plants_O(ENT)
    assert _by(ps, "O-swap") == ["¬ (∀ (lam : ℝ), 0 < lam → ∀ (uL uR : ℝ), 0 ≤ (uL - uR) * (uL + uR) / 2)"]
    assert _by(ps, "O-shift") == []                   # uL / uR carry no stencil index


def test_o_shift_offset_names():
    ps = P.plants_O(MONO)
    # um1 and up1 are read, u0 too; um1 <-> u0 and u0 <-> up1 are adjacent in the binder list
    assert len(_by(ps, "O-swap")) == 2
    assert ("¬ (∀ lam : ℝ, 0 < lam → PhysVerify.Scheme.MonotoneOn3 (fun x : ℝ => 0 ≤ (lam * x + (1 : ℝ))) "
            "(fun um1 u0 up1 : ℝ => u0 - lam * (up1 - u0)))") in _by(ps, "O-shift")


def test_c_fixed_map_keeps_the_site_style():
    ps = P.plants_C(COEF)
    assert _by(ps, "C-map") == sorted([
        # 3/2 as a factor: "other value v -> 2v"
        "∀ (nu : ℝ), 0 ≤ nu → nu ≤ 1 → Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => "
        "w 2 - (3 : ℝ) * (nu / (3 / 2 : ℝ)) * (w 2 - w 1))",
        # 3/2 as a divisor is the coefficient 2/3 -> 4/3, so the divisor becomes 3/4
        "∀ (nu : ℝ), 0 ≤ nu → nu ≤ 1 → Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => "
        "w 2 - (3 / 2 : ℝ) * (nu / (3 / 4 : ℝ)) * (w 2 - w 1))"])
    # the range's constants and the stencil indices are not sites; nor is the 1 of `1 - nu`
    assert P.plants_C(UPW) == []
    one = P.plants_C("∀ (lam u : ℝ), (u + u) / 2 - lam * (1 - lam) * (2 * u) = (1 : ℝ) * u")
    assert sorted(p.planted_term for p in one) == ["(2 : ℝ)", "1", "4"]   # / 2 -> / 4; 2 * u -> 1 * u; (1:ℝ)* -> 2


def test_c_map_table():
    F = P.Fraction
    assert [P.c_map(F(x)) for x in ("1/2", "1/4", "2", "1", "3", "-1", "101/100")] == \
        [F(1, 4), F(1, 2), F(1), F(2), F(6), F(-2), F(101, 50)]


def test_d_endpoints():
    ps = P.plants_D(UPW)
    assert _by(ps, "D-open") == sorted([
        "∀ (nu : ℝ), 0 < nu → nu ≤ 1 → Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => w 2 - nu * (w 2 - w 1))",
        "∀ (nu : ℝ), 0 ≤ nu → nu < 1 → Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => w 2 - nu * (w 2 - w 1))"])
    assert _by(ps, "D-half") == [
        "∀ (nu : ℝ), 0 ≤ nu → nu ≤ (1 / 2) → Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => w 2 - nu * (w 2 - w 1))"]
    assert P.plants_D(ENT) == []                       # `0 < lam` alone is not a range endpoint


def test_d_mono_domain():
    ps = P.plants_D_mono(MONO)
    assert [p.planted_term for p in ps if p.rule == "D-mono-strict"] == ["<"]
    assert [p.planted_term for p in ps if p.rule == "D-mono-half"] == ["((1 : ℝ) / (2 : ℝ))"]
    assert "(fun x : ℝ => 0 ≤ (lam * x + ((1 : ℝ) / (2 : ℝ))))" in ps[1].planted


def test_q_a_and_q_b():
    (qa,) = P.plants_Q(UPW)
    assert qa.rule == "Q-a"
    assert qa.planted == ("∃ (nu : ℝ), 0 ≤ nu ∧ nu ≤ 1 ∧ Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => "
                          "w 2 - nu * (w 2 - w 1))")
    ref = "¬ (∀ (nu : ℝ), 0 ≤ nu → nu ≤ 2 → Scheme.LocalMaxPrinciple (fun (w : Fin 5 → ℝ) => w 2 - nu * (w 2 - w 1)))"
    (qb,) = P.plants_Q(ref)
    assert qb.rule == "Q-b"
    assert qb.planted == ("∀ (nu : ℝ), 0 ≤ nu → nu ≤ 2 → ¬ Scheme.LocalMaxPrinciple (fun (w : Fin 5 → ℝ) => "
                          "w 2 - nu * (w 2 - w 1))")
    # the negation moves past the outermost binder and its hypotheses only
    (qb2,) = P.plants_Q(ENT)
    assert qb2.planted == "∀ (lam : ℝ), 0 < lam → ¬ (∀ (uL uR : ℝ), 0 ≤ (uR - uL) * (uR + uL) / 2)"


def test_n_drop_and_flip():
    ps = P.plants_N(ENT)
    assert _by(ps, "N-drop-neg") == ["∀ (lam : ℝ), 0 < lam → ∀ (uL uR : ℝ), 0 ≤ (uR - uL) * (uR + uL) / 2"]
    assert _by(ps, "N-flip") == ["¬ (∀ (lam : ℝ), 0 < lam → ∀ (uL uR : ℝ), 0 ≥ (uR - uL) * (uR + uL) / 2)"]
    assert P.plants_N(UPW) == []                       # NonnegComb hides its inequality: no N site


def test_every_plant_is_checked_against_its_tree():
    for text in (UPW, COEF, ENT, MONO):
        for fn in (P.plants_O, P.plants_C, P.plants_D, P.plants_D_mono, P.plants_Q, P.plants_N):
            for p in fn(text):
                P.check_plant(text, p)
                assert p.expect is not None


def test_probe_helpers():
    drop = P.plants_N(ENT)[0].planted
    ok, why = PR.polarity_certified(drop, ENT)
    assert ok, why
    ok, _ = PR.polarity_certified(drop.replace("/ 2", "/ 3"), ENT)
    assert not ok                                      # a body change on top of the polarity: not certified
    td = PR.token_diff(UPW, P.plants_Q(UPW)[0].planted)
    assert td["plain"] and td["hunks"] == 3            # ∀ -> ∃, → -> ∧ twice
    swap = _by(P.plants_O(UPW), "O-swap")[0]
    assert PR.token_diff(UPW, swap)["hunks"] == 3      # w 2 / w 2 / w 1 indices exchanged
    q = PR.qa_trivial(P.plants_Q(UPW)[0].planted)
    assert q["trivial"] is True and q["point"] == "nu = 0"
