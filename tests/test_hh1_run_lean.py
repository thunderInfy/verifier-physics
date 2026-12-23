"""The whole-run theorem for Roe's scheme with the first Harten-Hyman fix in Lean (research/next-paper/hh1-run-lean),
checked here without Lean.

The link to the code of ROE_EFIX.md is a test: the flux strings of the problem file are evaluated in binary64 and both
components are compared with `middle_flux` of research/milestone-sw/roe_efix.py on seeded random faces.
"""
import json
import math
import random
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "research" / "next-paper" / "hh1-run-lean"
HLL = ROOT / "research" / "next-paper" / "hll-run-lean" / "problem.json"
EFIX = ROOT / "research" / "milestone-sw" / "roe_efix.py"

TOLERANCE = 1e-11       # times the size of the terms of the flux, see `size`
FACES = 6000


@pytest.fixture(scope="module")
def problem():
    return json.loads((HERE / "problem.json").read_text())


@pytest.fixture(scope="module")
def middle_flux():
    """The function of the script behind ROE_EFIX.md, read without leaving a name in sys.modules."""
    names = {"__name__": "roe_efix_for_hh1", "__file__": str(EFIX)}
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


def size(hL, mL, hR, mR, g):
    """For each component, the size of the terms the flux is made of: rounding errors are relative to these."""
    S = max(abs(mL / hL) + math.sqrt(g * hL), abs(mR / hR) + math.sqrt(g * hR))
    return S * (hL + hR), S * S * (hL + hR)


def worst_errors(flux, faces, middle_flux, fix="hh1"):
    """The largest error of each component over all faces, relative to `size`. The script has g = 1: for other g, scale
    depth and momentum by g, and divide both components of the flux by g."""
    hL, mL, hR, mR, g = np.array(faces).T
    want = [f / g for f in middle_flux(g * hL, g * mL, g * hR, g * mR, fix)]
    functions, worst = [compiled(f) for f in flux], [0.0, 0.0]
    for i, face in enumerate(faces):
        env = dict(zip(("hL", "mL", "hR", "mR", "g"), face))
        for c, scale in enumerate(size(*face)):
            worst[c] = max(worst[c], abs(functions[c](env) - want[c][i]) / scale)
    return worst


def branches(hL, mL, hR, mR, g):
    """Where the two waves go, by the definition: "left" if l <= -d, "right" if l >= d, "fixed" if |l| < d."""
    a, b, uL, uR = math.sqrt(hL), math.sqrt(hR), mL / hL, mR / hR
    u, c = (a * uL + b * uR) / (a + b), math.sqrt(g * (hL + hR) / 2)
    out = []
    for sign in (-1, 1):
        lam, left, right = u + sign * c, uL + sign * math.sqrt(g * hL), uR + sign * math.sqrt(g * hR)
        d = max(0, lam - left, right - lam)
        out.append("fixed" if abs(lam) < d else "left" if lam < 0 else "right")
    return tuple(out)


def test_the_file_differs_from_the_hll_file_only_in_the_flux(problem):
    hll = json.loads(HLL.read_text())
    assert list(problem) == list(hll)
    assert {k for k in hll if hll[k] != problem[k]} == {"numerical_flux"}
    assert problem["pair_hypotheses"] == [] and problem["speed"] == "abs(m/h) + sqrt(g*h)"


def test_the_flux_of_the_file_is_the_flux_of_the_script(problem, faces, middle_flux):
    assert max(worst_errors(problem["numerical_flux"], faces, middle_flux)) < TOLERANCE


def test_the_faces_reach_every_branch(faces):
    """Each wave goes left, goes right and is fixed; and so does each pair of these that is possible."""
    seen = [branches(*face) for face in faces]
    for wave in (0, 1):
        for way in ("left", "right", "fixed"):
            assert sum(s[wave] == way for s in seen) > FACES // 50, (wave, way)
    for pair in (("left", "left"), ("left", "right"), ("right", "right"), ("fixed", "right"), ("left", "fixed"),
                 ("fixed", "fixed")):
        assert seen.count(pair) >= 20, pair


def test_the_comparison_rejects_a_wrong_flux(problem, faces, middle_flux):
    """No fix on wave 1, in each component in turn; and the other fix and no fix in the script."""
    l1 = "(mL/sqrt(hL) + mR/sqrt(hR))/(sqrt(hL) + sqrt(hR)) - sqrt(g*(hL + hR)/2)"
    old = f"(-min(min(-abs({l1}), mL/hL - sqrt(g*hL) - ({l1})), {l1} - (mR/hR - sqrt(g*hR))))"
    for c in (0, 1):
        flux = list(problem["numerical_flux"])
        assert flux[c].count(old) == 1
        flux[c] = flux[c].replace(old, f"abs({l1})")
        worst = worst_errors(flux, faces, middle_flux)
        assert worst[c] > 1e-3 and worst[1 - c] < TOLERANCE
    for fix in ("hh2", "none"):
        assert min(worst_errors(problem["numerical_flux"], faces, middle_flux, fix)) > 1e-3
