"""The whole-run theorem for Roe's scheme with the second Harten-Hyman fix in Lean (research/next-paper/hh2-run-lean),
checked here without Lean.

The link to the code of ROE_EFIX.md is a test: the flux strings of the problem file are evaluated in binary64 and both
components are compared with `middle_flux` of research/milestone-sw/roe_efix.py on seeded random faces. At a face where
a wave has l = d = 0 the formula divides 0 by 0 and Python refuses it, while the flux of the script is finite.
"""
import json
import math
import random
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "research" / "next-paper" / "hh2-run-lean"
HH1 = ROOT / "research" / "next-paper" / "hh1-run-lean" / "problem.json"
EFIX = ROOT / "research" / "milestone-sw" / "roe_efix.py"

TOLERANCE = 1e-11       # times the size of the terms of the flux, see `size`
FACES = 6000
NAMES = ("hL", "mL", "hR", "mR", "g")


@pytest.fixture(scope="module")
def problem():
    return json.loads((HERE / "problem.json").read_text())


@pytest.fixture(scope="module")
def middle_flux():
    """The function of the script behind ROE_EFIX.md, read without leaving a name in sys.modules."""
    names = {"__name__": "roe_efix_for_hh2", "__file__": str(EFIX)}
    exec(compile(EFIX.read_text(), str(EFIX), "exec"), names)
    return names["middle_flux"]


def compiled(text):
    """One formula as a function of its names, in binary64."""
    code = compile(text.replace("^", "**"), "formula", "eval")
    names = {"sqrt": math.sqrt, "abs": abs, "min": min, "__builtins__": {}}
    return lambda env: eval(code, names, env)


@pytest.fixture(scope="module")
def faces():
    """Seeded faces (hL, mL, hR, mR, g): depths over six decades, cell speeds up to five times sqrt(g h)."""
    rng, out = random.Random(20261223), []
    for _ in range(FACES):
        g = 10 ** rng.uniform(-1, 1)
        hL, hR = 10 ** rng.uniform(-3, 3), 10 ** rng.uniform(-3, 3)
        if rng.random() < 0.5:
            hR = hL * rng.uniform(0.5, 2)
        cL, cR, drift = math.sqrt(g * hL), math.sqrt(g * hR), rng.uniform(-4, 4)
        other = drift if rng.random() < 0.5 else -drift     # half of the faces: the cells move apart or collide
        out.append((hL, hL * cL * (drift + rng.uniform(-1, 1)), hR, hR * cR * (other + rng.uniform(-1, 1)), g))
    return out


def reference(faces, middle_flux, fix="hh2"):
    """`middle_flux` has g = 1: for other g, scale depth and momentum by g, and divide both components by g."""
    hL, mL, hR, mR, g = np.array(faces).T
    return [f / g for f in middle_flux(g * hL, g * mL, g * hR, g * mR, fix)]


def size(hL, mL, hR, mR, g):
    """For each component, the size of the terms the flux is made of: rounding errors are relative to these."""
    S = max(abs(mL / hL) + math.sqrt(g * hL), abs(mR / hR) + math.sqrt(g * hR))
    return S * (hL + hR), S * S * (hL + hR)


def worst_errors(flux, faces, middle_flux, fix="hh2"):
    """The largest error of each component over all faces, relative to `size`."""
    want = reference(faces, middle_flux, fix)
    functions, worst = [compiled(f) for f in flux], [0.0, 0.0]
    for i, face in enumerate(faces):
        env = dict(zip(NAMES, face))
        for c, scale in enumerate(size(*face)):
            worst[c] = max(worst[c], abs(functions[c](env) - want[c][i]) / scale)
    return worst


def waves(hL, mL, hR, mR, g):
    """(l, d) of the two waves, by the definition."""
    a, b, uL, uR = math.sqrt(hL), math.sqrt(hR), mL / hL, mR / hR
    u, c = (a * uL + b * uR) / (a + b), math.sqrt(g * (hL + hR) / 2)
    out = []
    for sign in (-1, 1):
        lam, left, right = u + sign * c, uL + sign * math.sqrt(g * hL), uR + sign * math.sqrt(g * hR)
        out.append((lam, max(0, lam - left, right - lam)))
    return out


def branches(face):
    """Where the two waves go: "left" if l <= -d, "right" if l >= d, "fixed" if |l| < d."""
    return tuple("fixed" if abs(lam) < d else "left" if lam < 0 else "right" for lam, d in waves(*face))


def test_the_file_differs_from_the_hh1_file_only_in_the_flux(problem):
    hh1 = json.loads(HH1.read_text())
    assert list(problem) == list(hh1)
    assert {k for k in hh1 if hh1[k] != problem[k]} == {"numerical_flux"}
    assert problem["pair_hypotheses"] == [] and problem["speed"] == "abs(m/h) + sqrt(g*h)"


def test_the_flux_of_the_file_is_the_flux_of_the_script(problem, faces, middle_flux):
    assert max(worst_errors(problem["numerical_flux"], faces, middle_flux)) < TOLERANCE


def test_the_faces_reach_every_branch(faces):
    """Each wave goes left, goes right and is fixed; and so does each pair of these that is possible. On many faces a
    wave has d = 0 and l != 0."""
    seen = [branches(face) for face in faces]
    for wave in (0, 1):
        for way in ("left", "right", "fixed"):
            assert sum(s[wave] == way for s in seen) > FACES // 50, (wave, way)
        assert sum(waves(*face)[wave][1] == 0 != waves(*face)[wave][0] for face in faces) > FACES // 50
    for pair in (("left", "left"), ("left", "right"), ("right", "right"), ("fixed", "right"), ("left", "fixed"),
                 ("fixed", "fixed")):
        assert seen.count(pair) >= 20, pair


def test_no_gap_in_both_waves(problem, middle_flux):
    """Equal cells: d = 0 for both waves, and here l != 0 for both. The formula is defined and is the flux."""
    still = [(h, h * u, h, h * u, 1.0) for h in (0.25, 1.0, 4.0) for u in (-3.0, -0.75, 0.0, 0.25, 5.0)]
    assert all(d == 0 != lam for face in still for lam, d in waves(*face))
    assert max(worst_errors(problem["numerical_flux"], still, middle_flux)) < TOLERANCE


@pytest.mark.parametrize("wave, u", [(0, 1.0), (1, -1.0)])
def test_the_formula_divides_zero_by_zero_where_l_and_d_are_zero(problem, middle_flux, wave, u):
    """The face of `undefined_face` in Hh2Flux.lean and its mirror image. The flux of the script is (m, m^2/h + h^2/2)
    there, as the flux by cases is."""
    face = (1.0, u, 1.0, u, 1.0)
    assert waves(*face)[wave] == (0, 0)
    for formula in problem["numerical_flux"]:
        with pytest.raises(ZeroDivisionError):
            compiled(formula)(dict(zip(NAMES, face)))
    assert [float(f[0]) for f in reference([face], middle_flux)] == [u, 1.5]


def test_the_comparison_rejects_a_wrong_flux(problem, faces, middle_flux):
    """No fix on wave 1, in each component in turn; the file of the first fix; and the other fixes in the script."""
    l1 = "(mL/sqrt(hL) + mR/sqrt(hR))/(sqrt(hL) + sqrt(hR)) - sqrt(g*(hL + hR)/2)"
    old = f"(-min(min(-abs({l1}), mL/hL - sqrt(g*hL) - ({l1})), {l1} - (mR/hR - sqrt(g*hR))))"
    for c in (0, 1):
        flux = list(problem["numerical_flux"])
        assert flux[c].count(old) == 2
        flux[c] = flux[c].replace(old, f"abs({l1})")
        worst = worst_errors(flux, faces, middle_flux)
        assert worst[c] > 1e-3 and worst[1 - c] < TOLERANCE
    assert min(worst_errors(json.loads(HH1.read_text())["numerical_flux"], faces, middle_flux)) > 1e-3
    for fix in ("hh1", "none"):
        assert min(worst_errors(problem["numerical_flux"], faces, middle_flux, fix)) > 1e-3
