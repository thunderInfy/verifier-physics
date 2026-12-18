"""The shallow-water specs of specs/shallow-water/ are PyClaw's order-1 Roe and HLL steps, exactly.

Each spec's update, q_i - lam (F(q_i, q_{i+1}) - F(q_{i-1}, q_i)) with F the spec's numerical_flux, is evaluated by
replay.step in Fractions on the periodic data of tests/sw_corpus.py; the vendored step (riemann/shallow_1D_py.py
with the classic ClawSolver1D, efix off, grav 1) runs on the same data through the exact bridge there. Both must
agree in every cell, depth and momentum, with no tolerance. The corpus: SCOPE.md's witnesses R1, R2, R3 and D, and
generated wet states whose depths and interface means are rational squares, under seven velocity patterns (at rest,
sign changes, transonic, supersonic) at three state CFL numbers. On a periodic grid the wave CFL equals the state
CFL for HLL and is at most the state CFL for Roe. Both perturbed fluxes must produce different numerical updates.
The HLL perturbation drops the Roe estimates, leaving the one-sided local speed pair (uL - cL, uR + cR).
These speeds can coincide. The Roe perturbation replaces the Roe average sound speed with the left sound speed."""
from __future__ import annotations

import json
from fractions import Fraction as F
from pathlib import Path

import pytest
from sw_corpus import SOLVERS, corpus, root, state_speed, step, wet

from physverify.expr import intern
from physverify.schemes import replay, sw_lean, systems

ROOT = Path(__file__).resolve().parents[1]
SPECS = {"roe": ROOT / "specs/shallow-water/broken-shallow-water-roe-order1.json",
         "hll": ROOT / "specs/shallow-water/shallow-water-hll-order1.json"}
UBAR = "(mL/sqrt(hL) + mR/sqrt(hR))/(sqrt(hL) + sqrt(hR))"
CBAR = "sqrt(g*(hL + hR)/2)"
CASES = corpus()


def _spec(k: str) -> dict:
    return json.loads(SPECS[k].read_text())


def spec_step(spec: dict, h, m, lam) -> dict:
    """One step of the spec's own update on the periodic state, in Fractions (g = 1)."""
    upd = systems.read(spec)["update"]
    new = replay.step({"h": intern(upd[0]), "m": intern(upd[1])},
                      [{"h": F(a), "m": F(b)} for a, b in zip(h, m)], {"lam": F(lam), "g": F(1)})
    return {"h": [c["h"] for c in new], "m": [c["m"] for c in new]}


def test_corpus_size_and_shape():
    gen = [c for c in CASES if c["label"].startswith("roots")]
    assert len(CASES) - len(gen) == 5
    assert len(gen) == 291
    assert sum("roe" in c["solvers"] for c in CASES) == 296 and sum("hll" in c["solvers"] for c in CASES) == 295
    # transonic interfaces: some interface where u - c changes sign
    def transonic(c):
        n = len(c["h"])
        s = [F(c["m"][j]) / F(c["h"][j]) - root(c["h"][j]) for j in range(n)]
        return any(s[j] < 0 < s[(j + 1) % n] or s[(j + 1) % n] < 0 < s[j] for j in range(n))
    assert sum(map(transonic, gen)) >= 30
    assert sum(all(x == 0 for x in c["m"]) for c in gen) >= 30
    assert all(c["lam"] * state_speed(c["h"], c["m"]) <= 1 for c in CASES if c["label"] != "R2 (Roe nu = 1/2)")


@pytest.mark.parametrize("k", ["roe", "hll"])
def test_spec_is_the_vendored_step(k):
    spec = _spec(k)
    n = 0
    for c in CASES:
        if k not in c["solvers"]:
            continue
        got = step(SOLVERS[k], c["h"], c["m"], c["lam"])
        assert got["cflmax"] <= 1, c["label"]                     # PyClaw accepts the step
        state_cfl = c["lam"] * state_speed(c["h"], c["m"])
        if k == "hll":
            assert got["cflmax"] == state_cfl, c["label"]
        else:
            assert got["cflmax"] <= state_cfl, c["label"]
        assert spec_step(spec, c["h"], c["m"], c["lam"]) == {"h": got["h"], "m": got["m"]}, c["label"]
        n += 1
    assert n == {"roe": 296, "hll": 295}[k]


def test_r3_roe_depth_negative_through_both():
    spec, c = _spec("roe"), next(c for c in CASES if c["label"].startswith("R3"))
    assert spec_step(spec, c["h"], c["m"], c["lam"])["h"][1] == F(-121, 400)


def _perturbed(k: str) -> dict:
    spec = _spec(k)
    nf = spec["scheme"]["numerical_flux"]
    if k == "hll":
        # Drop the Roe estimates to get the one-sided local speed pair (uL - cL, uR + cR).
        # Both speeds are zero when g = hL = hR = 1, uL = 1 and uR = -1.
        a = f"min(min({UBAR} + {CBAR}, {UBAR} - {CBAR}), min(mL/hL + sqrt(g*hL), mL/hL - sqrt(g*hL)))"
        b = f"max(max({UBAR} + {CBAR}, {UBAR} - {CBAR}), max(mR/hR + sqrt(g*hR), mR/hR - sqrt(g*hR)))"
        assert all(x.count(a) == 5 and x.count(b) == 5 for x in nf)
        nf = [x.replace(a, "min(mL/hL + sqrt(g*hL), mL/hL - sqrt(g*hL))")
               .replace(b, "max(mR/hR + sqrt(g*hR), mR/hR - sqrt(g*hR))") for x in nf]
    else:
        assert all(CBAR in x for x in nf)
        nf = [x.replace(CBAR, "sqrt(g*hL)") for x in nf]
    spec["scheme"]["numerical_flux"] = nf
    return spec


@pytest.mark.parametrize("k", ["roe", "hll"])
def test_negative_control_perturbed_flux_is_caught(k):
    spec = _perturbed(k)
    differ = 0
    for c in CASES[:60]:
        if k not in c["solvers"]:
            continue
        got = step(SOLVERS[k], c["h"], c["m"], c["lam"])
        mine = spec_step(spec, c["h"], c["m"], c["lam"])
        differ += mine != {"h": got["h"], "m": got["m"]}
    assert differ >= 10


@pytest.mark.parametrize("bound", ["211/360", "1/2", "1/1000", "1/1000000", F(1, 2**127), F(1, 2**128 - 1)])
def test_constructed_periodic_step(bound):
    spec = _spec("roe")
    w = sw_lean.depth_positivity_exact(spec, bound)["witness"]["counterexample"]
    r, b = w["r"], w["b"]
    U = r*b*(r - 1)
    D = F((r + 1)*U - b*(r*r - 1), 2)
    pt = {k: F(x) for k, x in w["state"].items()}
    lam = pt["lam"]
    assert pt["g"] == 1 and lam == 2/D > 0 and r*r + 1 == 2*b*b
    h, m = ([pt[k + slot] for slot in systems.SLOTS] for k in ("h", "m"))
    assert h == [1, 1, r*r] and m == [-U, -U, r*U] and not wet(h, m)
    cfl = [lam*(abs(y/x) + root(x)) for x, y in zip(h, m)]
    assert list(map(F, w["cfl_numbers"])) == cfl and max(cfl) <= F(bound)
    for solver in SPECS:
        got = step(SOLVERS[solver], h, m, lam)
        assert got["cflmax"] == max(cfl)
        assert spec_step(_spec(solver), h, m, lam) == {"h": got["h"], "m": got["m"]}
        if solver == "roe":
            E = (r + 1)*U - D
            assert got["h"] == [1 + lam*E, F(w["h_i^{n+1}"]), r*r - lam*(E - D)]
            assert got["h"][1] == -1
            assert got["m"] == [-U + lam*b*E, -U + lam*b*D, r*U - lam*b*(E + D)]
        else:
            assert min(got["h"]) > 0
