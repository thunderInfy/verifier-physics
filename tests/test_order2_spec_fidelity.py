"""The order-2 Burgers specs of specs/wave-propagation/ against PyClaw's classic order-2 step, exactly.

`pyclaw_order2` below is a transcription, in Fraction arithmetic, of the update the vendored (unedited) PyClaw
files compute for one cell with the Python kernel, order 2, no capacity function (dtdx = dt/dx everywhere),
burgers_1D_py with fwave = False and efix = True (the minmod, mc and unlimited specs) or efix = False (their
"-roe" counterparts: Roe's flux, no entropy fix):

- riemann/burgers_1D_py.py lines 46-58: wave W = q_r - q_l, speed s = (q_r + q_l)/2, amdq = min(s, 0) W,
  apdq = max(s, 0) W, and with efix the transonic interfaces (q_l < 0 and q_r > 0, both strict) get
  amdq = -q_l^2/2, apdq = q_r^2/2;
- pyclaw/limiters/tvd.py lines 106-137 (limit): r = W_up . W / |W|^2 with W_up the wave of the interface to the left
  when s > 0 (strict, line 116) and to the right otherwise; a zero wave is masked (r filled with 0, line 125) and
  kept as its own value 0 (line 136); the others become phi(r) W. Only interfaces with a neighbour on both sides are
  limited (the slices 1:-1); minmod_limiter (lines 141-152) is max(0, min(1, r)), mc_limiter (lines 172-185)
  max(0, min((1 + r)/2, 2, 2 r)); a limiter number without a function (0, "none") leaves the wave as it is, and
  classic/solver.py line 359 does not call limit at all when no limiter is > 0;
- pyclaw/classic/solver.py lines 328 (the Riemann solve at every interface), 342-344 (the first-order update:
  cell i loses dtdx*apdq of its left interface and dtdx*amdq of its right one), 363 (dtdxave = (dtdx + dtdx)/2,
  0.5 being exact in binary), 371-376 (fwave False: f at the left face of cell i += 0.5 |s| (1 - |s| dtdxave) W of
  that face) and 379-380 (cell i -= dtdx (f of its right face - f of its left face)).

One exactness note on tvd.py line 123: numpy's masked division masks where |b| <= |a| * finfo(float).tiny, not only
where b = 0. For the states here (|W| <= 4, rationals of small denominator) that is b = 0 exactly; on such data the
two agree.

The spec side is u_i <- H(u_{i-2}, ..., u_{i+2}, lam), H = checks.update(spec), evaluated exactly by replay.value
(as physverify/solvers/pyclaw_step.spec_steps does for the order-1 link). The cases cover every sign pattern of s at
the two faces of the cell (s < 0, s = 0, s > 0, and transonic rarefactions and shocks at either face), zero waves
and zero upwind waves, the limiter kinks (r = 0, 1/3, 1, 3), and random small rationals in [-2, 2]; the equality
must be exact for every case and every lam in {1/4, 1/2, 9/10, 1}.

The vendored step itself, run on exact rationals (pyclaw_step.pyclaw(True), order 2, from arbitrary cells, with
problem_data["efix"] set as the spec says), is
also compared with both, cell for cell and exactly, so the transcription is not only read but run against the code
it copies."""
from __future__ import annotations

import itertools
import json
import random
import types
from fractions import Fraction as Fr
from pathlib import Path

import pytest

from physverify.schemes import checks, replay

ROOT = Path(__file__).resolve().parent.parent
L = ROOT / "specs" / "wave-propagation"
SPECS = {"minmod": "burgers-wave-propagation-minmod", "mc": "burgers-wave-propagation-mc",
         "none": "broken-burgers-wave-propagation-unlimited-tvd",
         "minmod-roe": "burgers-wave-propagation-minmod-roe", "mc-roe": "burgers-wave-propagation-mc-roe",
         "none-roe": "broken-burgers-wave-propagation-unlimited-roe-tvd"}
KIND = {k: (k.removesuffix("-roe"), not k.endswith("-roe")) for k in SPECS}   # spec key -> (limiter, efix)
# the broken efix-off specs differ from the two Roe specs only in claims.tvd_cfl: the same update, checked here
ROE_BROKEN = {"minmod-roe": ("broken-burgers-wave-propagation-minmod-roe-cfl-1",
                             "broken-burgers-wave-propagation-minmod-roe-cfl-9-10"),
              "mc-roe": ("broken-burgers-wave-propagation-mc-roe-cfl-1",
                         "broken-burgers-wave-propagation-mc-roe-cfl-4-5")}
LAMS = (Fr(1, 4), Fr(1, 2), Fr(9, 10), Fr(1))
HALF = Fr(1, 2)                                   # PyClaw's 0.5, exact in binary


# --- the transcription ------------------------------------------------------------------------------------------

def riemann(ql: Fr, qr: Fr, efix: bool = True) -> tuple:
    """burgers_1D_py.py lines 46-58 at one interface: (wave, s, amdq, apdq)."""
    wave = qr - ql                                # line 46
    s = HALF * (qr + ql)                          # line 47
    amdq = min(s, 0) * wave                       # lines 49-51: min over (s, 0)
    apdq = max(s, 0) * wave                       # line 52
    if efix and ql < 0 and qr > 0:                # lines 55-56, both comparisons strict
        amdq = -HALF * ql ** 2                    # line 57
        apdq = HALF * qr ** 2                     # line 58
    return wave, s, amdq, apdq


def minmod_limiter(r: Fr) -> Fr:                  # tvd.py lines 141-152
    return max(Fr(0), min(Fr(1), r))


def mc_limiter(r: Fr) -> Fr:                      # tvd.py lines 172-185
    return max(Fr(0), min((1 + r) / 2, Fr(2), 2 * r))


LIMITERS = {"minmod": minmod_limiter, "mc": mc_limiter, "none": None}


def limit(wave: list, s: list, phi) -> list:
    """tvd.limit (lines 106-137) for one equation and one wave family: interfaces 1..len-2 limited."""
    out = list(wave)
    for k in range(1, len(wave) - 1):
        norm2 = wave[k] ** 2                                          # line 106
        dot = wave[k - 1] * wave[k] if s[k] > 0 else wave[k + 1] * wave[k]   # lines 113-121, s > 0 strict
        if norm2 == 0:                                                # line 107 mask; lines 123-126 fill r with 0
            out[k] = wave[k]                                          # line 136: zero_mask keeps the (zero) wave
        else:
            out[k] = phi(dot / norm2) * wave[k]                       # line 136, nonzero branch
    return out


def pyclaw_order2(u: list, lam: Fr, limiter: str, efix: bool = True) -> Fr:
    """PyClaw's order-2 Python-kernel update of the middle cell of u = (u_{i-2}, ..., u_{i+2})."""
    assert len(u) == 5
    rs = [riemann(u[j], u[j + 1], efix) for j in range(4)]           # classic/solver.py line 328: faces j + 1/2
    wave, s, amdq, apdq = (list(x) for x in zip(*rs))
    if LIMITERS[limiter] is not None:                                 # line 359: limit only if some limiter > 0
        wave = limit(wave, s, LIMITERS[limiter])
    dtdx = lam
    dtdxave = HALF * (dtdx + dtdx)                                    # line 363
    f = [HALF * abs(s[j]) * (1 - abs(s[j]) * dtdxave) * wave[j] for j in range(4)]   # lines 372-376
    # face 1 is i - 1/2, face 2 is i + 1/2; lines 342-344 then 379-380
    return u[2] - dtdx * apdq[1] - dtdx * amdq[2] - dtdx * (f[2] - f[1])


# --- the spec side ----------------------------------------------------------------------------------------------

def spec_update(name: str):
    return checks.update(json.loads((L / f"{SPECS[name]}.json").read_text()))


@pytest.fixture(scope="module")
def updates():
    return {k: spec_update(k) for k in SPECS}


def spec_value(H, u: list, lam: Fr) -> Fr:
    return replay.value(H, {x: u[2 + k] for x, k in checks.OFFSET5.items()} | {"lam": lam})


# --- the cases --------------------------------------------------------------------------------------------------

GRID = (Fr(-1), Fr(-1, 2), Fr(0), Fr(1, 2), Fr(1))


def random_cases(n: int = 400, seed: int = 20261218) -> list:
    """Small rationals in [-2, 2]; each next value is, with some probability, a repeat of the last one or 0."""
    rng, out = random.Random(seed), []
    for _ in range(n):
        u = []
        for _ in range(5):
            p = rng.random()
            if u and p < 0.2:
                u.append(u[-1])
            elif p < 0.3:
                u.append(Fr(0))
            else:
                d = rng.randint(1, 6)
                u.append(Fr(rng.randint(-2 * d, 2 * d), d))
        out.append(u)
    return out


def kink_cases() -> list:
    """r exactly at the limiter kinks 0, 1/3, 1, 3 (and 2: MC's 2 r = 2 against (1 + r)/2 = 3/2), on both upwind
    sides: W = uR - uL fixed, W_up = r W."""
    out = []
    for r in (Fr(0), Fr(1, 3), Fr(1), Fr(2), Fr(3), Fr(-1)):
        for w in (Fr(1, 2), Fr(-1, 2)):
            for base in (Fr(1), Fr(-1), Fr(1, 4)):
                # face i + 1/2 with s > 0 (upwind on the left) and with s < 0 (upwind on the right)
                uL, uR = base, base + w
                out.append([uL - 2 * r * w, uL - r * w, uL, uR, uR + r * w])
                out.append([uL - r * w, uL, uR, uR + r * w, uR + 2 * r * w])
    return out


CASES = [list(u) for u in itertools.product(GRID, repeat=5)] + random_cases() + kink_cases()


def sign(x: Fr) -> int:
    return (x > 0) - (x < 0)


def test_cases_cover_the_branches():
    """Every sign pattern of s at the two faces, transonic faces of both kinds, zero waves and zero upwind waves."""
    patterns, seen = set(), {"transonic rarefaction": 0, "transonic shock": 0, "s = 0, W != 0": 0, "W = 0": 0,
                             "W != 0, W_up = 0": 0}
    for u in CASES:
        s = [(u[j] + u[j + 1]) / 2 for j in range(4)]
        patterns.add((sign(s[1]), sign(s[2])))
        for j in (1, 2):
            ql, qr = u[j], u[j + 1]
            seen["transonic rarefaction"] += ql < 0 < qr
            seen["transonic shock"] += qr < 0 < ql
            seen["s = 0, W != 0"] += s[j] == 0 and qr != ql
            seen["W = 0"] += qr == ql
            up = u[j] - u[j - 1] if s[j] > 0 else u[j + 2] - u[j + 1]
            seen["W != 0, W_up = 0"] += qr != ql and up == 0
    assert patterns == set(itertools.product((-1, 0, 1), repeat=2))
    assert all(v > 0 for v in seen.values()), seen
    assert len(CASES) == 3125 + 400 + 72


@pytest.mark.parametrize("key", list(SPECS))
def test_spec_equals_pyclaw_order2_exactly(key, updates):
    H, bad, n = updates[key], [], 0
    limiter, efix = KIND[key]
    for lam in LAMS:
        for u in CASES:
            want, got = pyclaw_order2(u, lam, limiter, efix), spec_value(H, u, lam)
            n += 1
            if want != got:
                bad.append((u, lam, want, got))
    assert n == len(CASES) * len(LAMS)
    assert not bad, f"{len(bad)} of {n} differ; first: u={bad[0][0]} lam={bad[0][1]}: PyClaw {bad[0][2]}, spec {bad[0][3]}"


def test_the_limiter_matters():
    """The six updates are distinct on the cases, so equality above is not one formula compared six times."""
    lam = Fr(1, 2)
    vals = {k: tuple(pyclaw_order2(u, lam, *KIND[k]) for u in CASES) for k in SPECS}
    assert len(set(vals.values())) == len(SPECS)


@pytest.mark.parametrize("key", list(ROE_BROKEN))
def test_broken_roe_specs_share_the_update(key):
    """The four broken limited efix-off specs carry the same numerical flux as their Roe spec; only the claimed
    Courant range differs, so the fidelity above covers them too."""
    base = json.loads((L / f"{SPECS[key]}.json").read_text())
    for name in ROE_BROKEN[key]:
        spec = json.loads((L / f"{name}.json").read_text())
        assert spec["pde"] == base["pde"] and spec["scheme"] == base["scheme"], name
        assert spec["claims"]["courant_speed"] == base["claims"]["courant_speed"] == "(uL + uR)/2"


def test_efix_branch_is_exercised():
    """Without efix the transcription differs on a transonic rarefaction, so the efix lines are live in the cases."""
    u = [Fr(-1), Fr(-1), Fr(-1), Fr(1), Fr(1)]
    assert pyclaw_order2(u, Fr(1, 2), "minmod", efix=True) != pyclaw_order2(u, Fr(1, 2), "minmod", efix=False)


# --- the transcription against the vendored float step ----------------------------------------------------------

def vendored_exact_step(cells: list, lam: Fr, limiter: int, efix: bool = True) -> list:
    """One step of the vendored ClawSolver1D on exact rationals, set up as pyclaw_step.run sets it up (Python
    kernel, order 2, solver.limiters = `limiter`, fixed dt = lam dx, problem_data["efix"] = `efix`, BC.extrap at
    both ends, dx = 1/len(cells)), but from arbitrary cells instead of Riemann data."""
    from physverify.solvers import pyclaw_step
    E, P, n = pyclaw_step.Exact, pyclaw_step.pyclaw(True), len(cells)
    dx = E(1, n)
    grid = types.SimpleNamespace(num_cells=[n], delta=[dx], dimensions=["x"], on_lower_boundary=[True],
                                 on_upper_boundary=[True], gauges=[])
    solver = P["ClawSolver1D"](riemann_solver=P["rp"], claw_package="clawpack.pyclaw")
    solver.kernel_language, solver.order, solver.dt_variable = "Python", 2, False
    solver.limiters = limiter
    solver.dt_initial = solver.dt = E(lam) * dx
    solver.bc_lower[0] = solver.bc_upper[0] = P["BC"].extrap
    state = P["State"](types.SimpleNamespace(num_dim=1, grid=grid), solver.num_eqn)
    state.problem_data["efix"] = efix
    state.q[0, :] = [E(c) for c in cells]
    solution = types.SimpleNamespace(state=state, states=[state], t=state.t, num_aux=state.num_aux)
    solver.evolve_to_time(solution, E(lam) * dx)
    out = list(state.q[0])
    assert all(type(v) is E for v in out), "a cell left exact arithmetic"
    return [Fr(v) for v in out]


NUMBER = {"minmod": 1, "mc": 4, "none": 0}                           # tvd.py lines 74 and 77; 0 = no limiter


def test_vendored_limiter_numbers():
    """The solver.limiters numbers used below are the vendored tvd.py's: minmod = 1, MC = 4."""
    text = (ROOT / "physverify/solvers/vendor/clawpack/pyclaw/limiters/tvd.py").read_text().splitlines()
    assert "minmod = 1" in text and "MC = 4" in text
    assert NUMBER["minmod"] == 1 and NUMBER["mc"] == 4


@pytest.mark.parametrize("key", list(SPECS))
@pytest.mark.parametrize("lam", [Fr(1, 4), Fr(1, 2)])
def test_spec_and_transcription_equal_the_vendored_step_exactly(key, lam, updates):
    """PyClaw's own order-2 step, run on exact rationals with efix on (the efix specs) or off (the -roe specs),
    against the spec's update and the transcription: equal in every cell (ghost cells by BC.extrap: two copies of
    the end cell). |u| <= 2 and lam <= 1/2 keep the CFL number at most 1, PyClaw's default cfl_max."""
    limiter, efix = KIND[key]
    rng = random.Random(7)
    for _ in range(6):
        cells = [Fr(rng.randint(-8, 8), 4) for _ in range(12)]
        cells[3] = cells[4]                                           # a zero wave
        cells[7], cells[8] = Fr(-1), Fr(1)                            # a transonic rarefaction
        got = vendored_exact_step(cells, lam, NUMBER[limiter], efix)
        pad = [cells[0]] * 2 + cells + [cells[-1]] * 2
        windows = [pad[i:i + 5] for i in range(len(cells))]
        assert got == [pyclaw_order2(w, lam, limiter, efix) for w in windows], cells
        assert got == [spec_value(updates[key], w, lam) for w in windows], cells
