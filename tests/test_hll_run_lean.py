"""The whole-run theorem for HLL in Lean (research/next-paper/hll-run-lean), checked here without Lean.

The link to the real solver is a test: the flux strings of the problem file are evaluated in binary64 and both
components are compared with f(q_l) + amdq of the vendored `shallow_hll_1D` on seeded random faces.
"""
import json
import math
import random
from pathlib import Path

import numpy as np
import pytest

from physverify.solvers import pyclaw_step

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "research" / "next-paper" / "hll-run-lean"
MODEL = ROOT / "research" / "next-paper" / "derived-cfl" / "fixtures" / "problem.json"

TOLERANCE = 1e-11       # times the size of the terms of the flux, see `size`
FACES = 6000


@pytest.fixture(scope="module")
def problem():
    return json.loads((HERE / "problem.json").read_text())


def compiled(text):
    """One formula as a function of its names, in binary64."""
    code = compile(text.replace("^", "**"), "formula", "eval")
    names = {"sqrt": math.sqrt, "abs": abs, "min": min, "__builtins__": {}}
    return lambda env: eval(code, names, env)


def random_faces():
    """Seeded faces (hL, mL, hR, mR, g): depths over six decades, cell speeds up to five times sqrt(g h)."""
    rng = random.Random(20261223)
    for _ in range(FACES):
        g = 10 ** rng.uniform(-1, 1)
        hL, hR = 10 ** rng.uniform(-3, 3), 10 ** rng.uniform(-3, 3)
        if rng.random() < 0.5:
            hR = hL * rng.uniform(0.5, 2)
        cL, cR, drift = math.sqrt(g * hL), math.sqrt(g * hR), rng.uniform(-4, 4)
        yield hL, hL * cL * (drift + rng.uniform(-1, 1)), hR, hR * cR * (drift + rng.uniform(-1, 1)), g


@pytest.fixture(scope="module")
def solved():
    """(face, f(q_l) + amdq, s1, s2) of the vendored solver, one call for all faces."""
    module = pyclaw_step._exec("riemann/shallow_1D_py.py", {"numpy": np}, "clawpack.riemann.shallow_1D_py")
    faces = list(random_faces())
    hL, mL, hR, mR, _ = np.array(faces).T
    out = []
    for i, face in enumerate(faces):
        q_l, q_r = np.array([[hL[i]], [mL[i]]]), np.array([[hR[i]], [mR[i]]])
        _, s, amdq, _ = module.shallow_hll_1D(q_l, q_r, None, None, {"grav": face[4]})
        f = (face[1], face[1] ** 2 / face[0] + face[4] * face[0] ** 2 / 2)
        out.append((face, [f[c] + float(amdq[c, 0]) for c in (0, 1)], float(s[0, 0]), float(s[1, 0])))
    return out


def size(hL, mL, hR, mR, g):
    """For each component, the size of the terms the flux is made of: rounding errors are relative to these."""
    S = max(abs(mL / hL) + math.sqrt(g * hL), abs(mR / hR) + math.sqrt(g * hR))
    return S * (hL + hR), S * S * (hL + hR)


def worst_errors(flux, solved):
    """The largest error of each component over all faces, relative to `size`."""
    functions, worst = [compiled(f) for f in flux], [0.0, 0.0]
    for face, want, _, _ in solved:
        env = dict(zip(("hL", "mL", "hR", "mR", "g"), face))
        for c, scale in enumerate(size(*face)):
            worst[c] = max(worst[c], abs(functions[c](env) - want[c]) / scale)
    return worst


def test_the_file_differs_from_the_roe_file_only_in_the_flux_and_the_pair_condition(problem):
    roe = json.loads(MODEL.read_text())
    assert list(problem) == list(roe)
    assert {k for k in roe if roe[k] != problem[k]} == {"numerical_flux", "pair_hypotheses"}
    assert problem["pair_hypotheses"] == []


def test_the_flux_of_the_file_is_the_flux_of_the_solver(problem, solved):
    assert max(worst_errors(problem["numerical_flux"], solved)) < TOLERANCE


def test_the_faces_reach_every_branch(solved):
    right = sum(s1 > 0 for _, _, s1, _ in solved)
    left = sum(s2 < 0 for _, _, _, s2 in solved)
    middle = sum(s1 < 0 < s2 for _, _, s1, s2 in solved)
    assert min(right, left, middle) > FACES // 20
    assert right + left + middle == FACES


def test_the_comparison_rejects_a_wrong_flux(problem, solved):
    """The speed uR + cR dropped from s2, in each component in turn."""
    roe = "-((mL/sqrt(hL) + mR/sqrt(hR))/(sqrt(hL) + sqrt(hR)) + sqrt(g*(hL + hR)/2))"
    old = f"min({roe}, -(mR/hR + sqrt(g*hR)))"
    for c in (0, 1):
        flux = list(problem["numerical_flux"])
        assert flux[c].count(old) == 3
        flux[c] = flux[c].replace(old, roe)
        worst = worst_errors(flux, solved)
        assert worst[c] > 1e-3 and worst[1 - c] < TOLERANCE


def test_the_two_speeds_that_the_file_leaves_out_never_matter(solved):
    """The solver takes both the min and the max over four numbers. The file drops ubar + cbar and uL + cL from the
    min, ubar - cbar and uR - cR from the max: each lies on the wrong side of one that stays, as the c are positive."""
    for (hL, mL, hR, mR, g), _, s1, s2 in solved:
        a, b = math.sqrt(hL), math.sqrt(hR)
        u, c = (mL / a + mR / b) / (a + b), math.sqrt(g * (hL + hR) / 2)
        lo, hi = min(u - c, mL / hL - math.sqrt(g * hL)), max(u + c, mR / hR + math.sqrt(g * hR))
        scale = abs(u) + c + abs(mL / hL) + abs(mR / hR) + math.sqrt(g * hL) + math.sqrt(g * hR)
        assert abs(s1 - lo) <= 1e-14 * scale and abs(s2 - hi) <= 1e-14 * scale
