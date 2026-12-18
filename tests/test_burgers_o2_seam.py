"""The seam between lean/PhysVerify/BurgersOrder2.lean and the checker: the step the Lean theorems are about is,
cell for cell and exactly, the step the checker computes for burgers-wave-propagation-minmod-roe and -mc-roe.

`lean_step` below transcribes, in Fraction arithmetic on a periodic grid (Python's index % n plays ZMod n), the
definitions of BurgersOrder2.lean:

- bSpeed (line 43): s_j = (u_j + u_{j+1}) / 2;
- bRatio (lines 46-48): (u_j - u_{j-1}) / (u_{j+1} - u_j) if 0 < s_j (strict), else
  (u_{j+2} - u_{j+1}) / (u_{j+1} - u_j); Lean's field division has x / 0 = 0, so a zero wave gives r = 0;
- bCorr (lines 51-52): nu |s_j| (1 - nu |s_j|) / 2 * (phi(r_j) (u_{j+1} - u_j));
- burgersStep (lines 55-57): u_i - nu (max(s_{i-1}, 0) (u_i - u_{i-1}) + min(s_i, 0) (u_{i+1} - u_i))
  - (bCorr_i - bCorr_{i-1});
- minmod (line 366): max 0 (min 1 r); mc (line 369): max 0 (min (min (2 r) ((1 + r) / 2)) 2).

nu in the Lean file is dt/dx (the spec's lam); the theorems bound nu |s_j|, the spec's Courant number
lam * max_j |s_j| (claims.courant_speed, physverify/schemes/courant.py).

The checker side is both steps courant.py takes: replay.scalar_step(checks.update(spec), u, lam), which confirms a
REFUTED witness, and limiters._step on the interned update and numerical flux, which the TV search runs. _step runs
on every case; scalar_step (slow, uninterned) on every third case and on every witness case. The cases:
every periodic array of length 5 over {-1, -1/2, 0, 1/2, 1} (every sign pattern of s, zero waves and zero upwind
waves), 200 seeded periodic arrays of length 4..9 with small rational entries (repeats and zeros on purpose), the
supplied states of courant.SEEDS and the frozen witnesses of the broken efix-off specs, and arrays with
u_{j+1} = u_j at every kind of interface. lam: 1/2 and the lam putting the Courant number at 7/8 for the length-5
grid arrays; lam in {1/4, 1/2, 9/10, 1} and the lams putting it at 3/4, 7/8, 9/10 and 1 for all the others (the
witnesses also at their own lam)."""
from __future__ import annotations

import itertools
import json
import random
from fractions import Fraction as Fr
from pathlib import Path

import pytest

from physverify.expr import intern
from physverify.schemes import checks, courant, limiters, replay

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "specs" / "wave-propagation"
LEAN = ROOT / "lean" / "PhysVerify" / "BurgersOrder2.lean"
SPECS = {"minmod": "burgers-wave-propagation-minmod-roe", "mc": "burgers-wave-propagation-mc-roe"}
LAMS = (Fr(1, 4), Fr(1, 2), Fr(9, 10), Fr(1))
COURANTS = (Fr(3, 4), Fr(7, 8), Fr(9, 10), Fr(1))


# --- the Lean side ----------------------------------------------------------------------------------------------

def div(a: Fr, b: Fr) -> Fr:
    """Lean's field division: x / 0 = 0."""
    return Fr(0) if b == 0 else a / b


def b_speed(u: list, j: int) -> Fr:                                   # line 43
    n = len(u)
    return (u[j % n] + u[(j + 1) % n]) / 2


def b_ratio(u: list, j: int) -> Fr:                                   # lines 46-48
    n = len(u)
    den = u[(j + 1) % n] - u[j % n]
    if 0 < b_speed(u, j):
        return div(u[j % n] - u[(j - 1) % n], den)
    return div(u[(j + 2) % n] - u[(j + 1) % n], den)


def b_corr(phi, nu: Fr, u: list, j: int) -> Fr:                       # lines 51-52
    n = len(u)
    a = abs(b_speed(u, j))
    return nu * a * (1 - nu * a) / 2 * (phi(b_ratio(u, j)) * (u[(j + 1) % n] - u[j % n]))


def burgers_step(phi, nu: Fr, u: list, i: int) -> Fr:                 # lines 55-57
    n = len(u)
    return (u[i] - nu * (max(b_speed(u, i - 1), Fr(0)) * (u[i] - u[(i - 1) % n])
                         + min(b_speed(u, i), Fr(0)) * (u[(i + 1) % n] - u[i]))
            - (b_corr(phi, nu, u, i) - b_corr(phi, nu, u, i - 1)))


def minmod(r: Fr) -> Fr:                                              # line 366
    return max(Fr(0), min(Fr(1), r))


def mc(r: Fr) -> Fr:                                                  # line 369
    return max(Fr(0), min(min(2 * r, (1 + r) / 2), Fr(2)))


PHI = {"minmod": minmod, "mc": mc}


def lean_step(limiter: str, u: list, nu: Fr) -> list:
    return [burgers_step(PHI[limiter], nu, u, i) for i in range(len(u))]


def tv(u: list) -> Fr:
    return sum((abs(u[(i + 1) % len(u)] - u[i]) for i in range(len(u))), Fr(0))


# --- the checker side -------------------------------------------------------------------------------------------

def load(name: str) -> dict:
    return json.loads((D / f"{name}.json").read_text())


@pytest.fixture(scope="module")
def checker():
    out = {}
    for lim, name in SPECS.items():
        spec = load(name)
        H, F = checks.update(spec), checks.numerical_flux(spec)
        out[lim] = (spec, H, intern(H), None if F is None else intern(F), courant.speed_expr(spec))
    return out


# --- the cases --------------------------------------------------------------------------------------------------

GRID = (Fr(-1), Fr(-1, 2), Fr(0), Fr(1, 2), Fr(1))


def random_arrays(n: int = 200, seed: int = 20261218) -> list:
    rng, out = random.Random(seed), []
    for _ in range(n):
        u = []
        for _ in range(rng.randint(4, 9)):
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


def zero_wave_arrays() -> list:
    """u_{j+1} = u_j with s_j > 0, s_j = 0 and s_j < 0, next to nonzero waves on both sides (so the upwind wave of
    a neighbouring interface is zero too), and an all-constant array."""
    out = []
    for c in (Fr(1), Fr(0), Fr(-1), Fr(1, 2), Fr(-3, 2)):
        for a, b in ((Fr(2), Fr(-2)), (Fr(-1, 2), Fr(1, 2)), (Fr(0), Fr(3)), (Fr(-3), Fr(0))):
            out.append([a, c, c, b])
            out.append([a, c, c, b, Fr(0)])
            out.append([c, c, a, c, c, b])
    out.append([Fr(1, 3)] * 5)
    return out


def witness_arrays() -> list:
    """(u, nu) pairs: courant.SEEDS and the frozen witnesses of tests/test_courant.py (nu = Courant number)."""
    seeds = [([Fr(x) for x in u], Fr(nu)) for u, nu, _ in courant.SEEDS]
    frozen = [(["0", "0", "-1", "-2"], "1"), (["-1/2", "-1/2", "-3/2", "-2"], "9/10"),
              (["0", "0", "-3/2", "-2"], "4/5"), (["2", "0", "-2"], "1/2")]
    return seeds + [([Fr(x) for x in u], Fr(nu)) for u, nu in frozen]


def lams_for(u: list) -> list:
    m = max(abs(b_speed(u, j)) for j in range(len(u)))
    extra = [c / m for c in COURANTS] if m else []
    return list(dict.fromkeys([*LAMS, *extra]))


def all_cases() -> list:
    out = []
    for u in itertools.product(GRID, repeat=5):        # 3125 arrays: two lam each (the time is in these)
        u = list(u)
        m = max(abs(b_speed(u, j)) for j in range(5))
        out += [(u, Fr(1, 2))] + ([(u, Fr(7, 8) / m)] if m else [])
    out += [(u, lam) for u in random_arrays() + zero_wave_arrays() for lam in lams_for(u)]
    return out


def witness_cases() -> list:
    out = []
    for u, nu in witness_arrays():
        m = max(abs(b_speed(u, j)) for j in range(len(u)))
        out += [(u, nu / m)] + [(u, lam) for lam in lams_for(u)]
    return out


N_PLAIN = len(all_cases())
CASES = all_cases() + witness_cases()


# --- the tests --------------------------------------------------------------------------------------------------

def test_burgers_o2_seam_transcribes_the_lean_file():
    """The definitions transcribed above are in the Lean file as quoted (a change there must show up here)."""
    text = LEAN.read_text()
    for line in ("def bSpeed (u : ZMod N → α) (j : ZMod N) : α := (u j + u (j + 1)) / 2",
                 "  if 0 < bSpeed u j then (u j - u (j - 1)) / (u (j + 1) - u j)",
                 "  else (u (j + 1 + 1) - u (j + 1)) / (u (j + 1) - u j)",
                 "  ν * |bSpeed u j| * (1 - ν * |bSpeed u j|) / 2 * (φ (bRatio u j) * (u (j + 1) - u j))",
                 "  u i - ν * (max (bSpeed u (i - 1)) 0 * (u i - u (i - 1)) + min (bSpeed u i) 0 * (u (i + 1) - u i))",
                 "    - (bCorr φ ν u i - bCorr φ ν u (i - 1))",
                 "def minmod (r : α) : α := max 0 (min 1 r)",
                 "def mc (r : α) : α := max 0 (min (min (2 * r) ((1 + r) / 2)) 2)"):
        assert line in text.splitlines(), line


def test_burgers_o2_seam_cases_cover_the_branches():
    seen = set()
    for u, _ in CASES:
        n = len(u)
        for j in range(n):
            s, w = b_speed(u, j), u[(j + 1) % n] - u[j]
            up = u[j] - u[(j - 1) % n] if s > 0 else u[(j + 2) % n] - u[(j + 1) % n]
            seen.add(((s > 0) - (s < 0), w == 0, up == 0))
    # every sign of s, with and without a zero wave (u_{j+1} = u_j), with and without a zero upwind wave
    assert seen == {(a, b, c) for a in (-1, 0, 1) for b in (False, True) for c in (False, True)}, seen
    assert {len(u) for u, _ in CASES} >= set(range(4, 10))          # and 3: the unlimited spec's witness state


@pytest.mark.parametrize("limiter", list(SPECS))
def test_burgers_o2_seam_speed_is_bspeed(limiter, checker):
    *_, s = checker[limiter]
    for u, _ in CASES[::7]:
        assert courant.speeds(s, u) == [b_speed(u, j) for j in range(len(u))], u


@pytest.mark.parametrize("limiter", list(SPECS))
def test_burgers_o2_seam_lean_step_is_the_checker_step(limiter, checker):
    spec, H, Hi, Fi, _ = checker[limiter]
    assert courant._pinned_limiter(spec) == limiter
    bad, replayed = [], 0
    for k, (u, lam) in enumerate(CASES):
        want = lean_step(limiter, u, lam)
        b = limiters._step(Hi, u, lam, Fi)
        # replay.scalar_step walks the uninterned tree (slow): every third case, and every witness
        a = replay.scalar_step(H, u, lam) if k % 3 == 0 or k >= N_PLAIN else want
        replayed += k % 3 == 0 or k >= N_PLAIN
        if not (want == a == b):
            bad.append((u, lam, want, a, b))
    assert not bad, (len(bad), bad[:3])
    assert replayed > len(CASES) // 3


@pytest.mark.parametrize("name,limiter,u,lam,tv0,tv1", [
    ("broken-burgers-wave-propagation-minmod-roe-cfl-1", "minmod", ["0", "0", "-1", "-2"], "2/3", "4", "38/9"),
    ("broken-burgers-wave-propagation-minmod-roe-cfl-9-10", "minmod", ["-1/2", "-1/2", "-3/2", "-2"], "18/35", "3",
     "7411/2450"),
    ("broken-burgers-wave-propagation-mc-roe-cfl-1", "mc", ["0", "0", "-1", "-2"], "2/3", "4", "38/9"),
    ("broken-burgers-wave-propagation-mc-roe-cfl-4-5", "mc", ["0", "0", "-3/2", "-2"], "16/35", "4", "4931/1225"),
])
def test_burgers_o2_seam_refuted_witnesses_are_lean_steps(name, limiter, u, lam, tv0, tv1):
    """Each efix-off REFUTED witness is a TV rise of the Lean step itself; the 9/10 minmod one is the state and nu
    of minmod_above_bound_raises_tv (ZMod 4, TV 3 -> 7411/2450)."""
    u, lam = [Fr(x) for x in u], Fr(lam)
    v = lean_step(limiter, u, lam)
    assert (tv(u), tv(v)) == (Fr(tv0), Fr(tv1))
    w = {r["check"]: r for r in checks_rows(load(name))}["tv_increase"]["witness"]
    assert w["u^{n+1}"] == [str(x) for x in v] and w["lam"] == str(lam)


def checks_rows(spec: dict) -> list:
    from physverify import schemes
    return schemes.check(spec)["checks"]


def test_burgers_o2_seam_lean_counterexample_is_the_file_s():
    text = LEAN.read_text()
    assert "minmod_above_bound_raises_tv" in text
    assert "TV cexU = 3 ∧ TV (burgersStep minmod (18 / 35) cexU) = 7411 / 2450" in text
    for i, x in enumerate(("-1/2", "-1/2", "-3/2", "-2")):
        assert f"have u{i} : cexU {i} = {x} := rfl" in text
    u, nu = [Fr(-1, 2), Fr(-1, 2), Fr(-3, 2), Fr(-2)], Fr(18, 35)
    assert max(nu * abs(b_speed(u, j)) for j in range(4)) == Fr(9, 10)
    assert (tv(u), tv(lean_step("minmod", u, nu))) == (3, Fr(7411, 2450))
