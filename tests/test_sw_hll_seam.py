"""The seam between lean/PhysVerify/ShallowWaterHLL.lean and PyClaw: the depth row of the step the Lean theorems are
about is, cell for cell and exactly, the depth row of the vendored order-1 ClawSolver1D step with
riemann/shallow_1D_py.py's shallow_hll_1D and shallow_roe_1D (g = 1, dx = 1, periodic, efix off).

The functions below transcribe, in Fraction arithmetic on a periodic grid (Python's index % n plays ZMod n), the
definitions of ShallowWaterHLL.lean (line numbers of that file):

- stepH (lines 57-58): h_i - lam (apdqH_{i-1} + amdqH_i);
- roeU (lines 61-62): (hu_j / r_j + hu_{j+1} / r_{j+1}) / (r_j + r_{j+1});
- hllHatH (lines 65-66): (hu_{j+1} - hu_j - s2_j h_{j+1} + s1_j h_j) / (s1_j - s2_j);
- hllAmdqH, hllApdqH (lines 69-74): min / max (s1_j, 0) (hat_j - h_j) + min / max (s2_j, 0) (h_{j+1} - hat_j);
- hllS1, hllS2 (lines 77-83): the Einfeldt speeds, min (resp. max) of roeU +- cb and u_j +- c_j (resp. u_{j+1} +- c_{j+1});
- roeA1, roeA2 (lines 86-91) and roeAmdqH, roeApdqH (lines 94-99).

The roots are inputs there (c with c^2 = g h, r with r^2 = h, cb with cb^2 = g (h_j + h_{j+1}) / 2); here g = 1 and
they are the exact roots of sw_corpus.root, the same numbers sw_corpus.sqrt_exact hands the vendored solver. Lean's
field division has x / 0 = 0; `div` below does the same and counts the times a denominator is 0, and the test
asserts it never is on these cases (h > 0, r > 0, cb > 0 and s1 < s2 hold on every one).

The PyClaw side is tests/sw_corpus.py's `step` (the pinned source, executed unedited, in exact arithmetic). The
cases: the rest state, R3 (SCOPE.md section c), every periodic all-square dataset of length 3 and 4 over
{1, 49, 289, 961, 2401} (h_j and every (h_j + h_{j+1}) / 2 rational squares) with velocities 0, 1/3 and +-3/2, and
exactly the states of sw_corpus.corpus(). The checker side replays the depth updates of specs/shallow-water/ in
Fractions, and evaluates the written denominators on each periodic interface and cell."""
from __future__ import annotations

import itertools
from fractions import Fraction as Fr
from pathlib import Path

import pytest

import sw_corpus as C
from physverify import schemes
from physverify.expr import intern
from physverify.schemes import replay, sw_lean, systems

ROOT = Path(__file__).resolve().parent.parent
LEAN = ROOT / "lean" / "PhysVerify" / "ShallowWaterHLL.lean"
ZERO_DIVS = []


# --- the Lean side ----------------------------------------------------------------------------------------------

def div(a: Fr, b: Fr) -> Fr:
    """Lean's field division: x / 0 = 0 (recorded: these cases must never need it)."""
    if b == 0:
        ZERO_DIVS.append(a)
        return Fr(0)
    return a / b


def step_h(lam, h, amdq, apdq, i):                                    # lines 57-58
    n = len(h)
    return h[i] - lam * (apdq[(i - 1) % n] + amdq[i])


def roe_u(r, hu, j):                                                  # lines 61-62
    n = len(r)
    return div(div(hu[j], r[j]) + div(hu[(j + 1) % n], r[(j + 1) % n]), r[j] + r[(j + 1) % n])


def hll_hat_h(h, hu, s1, s2, j):                                      # lines 65-66
    n = len(h)
    return div(hu[(j + 1) % n] - hu[j] - s2[j] * h[(j + 1) % n] + s1[j] * h[j], s1[j] - s2[j])


def hll_amdq_h(h, hu, s1, s2, j):                                     # lines 69-70
    n, hat = len(h), hll_hat_h(h, hu, s1, s2, j)
    return min(s1[j], Fr(0)) * (hat - h[j]) + min(s2[j], Fr(0)) * (h[(j + 1) % n] - hat)


def hll_apdq_h(h, hu, s1, s2, j):                                     # lines 73-74
    n, hat = len(h), hll_hat_h(h, hu, s1, s2, j)
    return max(s1[j], Fr(0)) * (hat - h[j]) + max(s2[j], Fr(0)) * (h[(j + 1) % n] - hat)


def hll_s1(h, hu, c, r, cb, j):                                       # lines 77-78
    u = roe_u(r, hu, j)
    return min(min(u + cb[j], u - cb[j]), min(div(hu[j], h[j]) + c[j], div(hu[j], h[j]) - c[j]))


def hll_s2(h, hu, c, r, cb, j):                                       # lines 81-83
    n, u = len(h), roe_u(r, hu, j)
    k = (j + 1) % n
    return max(max(u + cb[j], u - cb[j]), max(div(hu[k], h[k]) + c[k], div(hu[k], h[k]) - c[k]))


def roe_a1(h, hu, r, cb, j):                                          # lines 86-87
    n = len(h)
    k = (j + 1) % n
    return div(-(hu[k] - hu[j]) + (roe_u(r, hu, j) + cb[j]) * (h[k] - h[j]), 2 * cb[j])


def roe_a2(h, hu, r, cb, j):                                          # lines 90-91
    n = len(h)
    k = (j + 1) % n
    return div((hu[k] - hu[j]) - (roe_u(r, hu, j) - cb[j]) * (h[k] - h[j]), 2 * cb[j])


def roe_amdq_h(h, hu, r, cb, j):                                      # lines 94-95
    u = roe_u(r, hu, j)
    return min(u - cb[j], Fr(0)) * roe_a1(h, hu, r, cb, j) + min(u + cb[j], Fr(0)) * roe_a2(h, hu, r, cb, j)


def roe_apdq_h(h, hu, r, cb, j):                                      # lines 98-99
    u = roe_u(r, hu, j)
    return max(u - cb[j], Fr(0)) * roe_a1(h, hu, r, cb, j) + max(u + cb[j], Fr(0)) * roe_a2(h, hu, r, cb, j)


def roots(h):
    """c, r, cb of the Lean statements at g = 1: c_j = r_j = sqrt(h_j), cb_j = sqrt((h_j + h_{j+1}) / 2)."""
    n = len(h)
    r = [C.root(x) for x in h]
    return r, r, [C.root((h[j] + h[(j + 1) % n]) / 2) for j in range(n)]


def lean_step(solver: str, h, hu, lam):
    """The Lean step's depths and the speeds whose lam * |s| PyClaw's Courant number is the maximum of."""
    n = len(h)
    c, r, cb = roots(h)
    if solver == "hll":
        s1 = [hll_s1(h, hu, c, r, cb, j) for j in range(n)]
        s2 = [hll_s2(h, hu, c, r, cb, j) for j in range(n)]
        am = [hll_amdq_h(h, hu, s1, s2, j) for j in range(n)]
        ap = [hll_apdq_h(h, hu, s1, s2, j) for j in range(n)]
    else:
        s1 = [roe_u(r, hu, j) - cb[j] for j in range(n)]
        s2 = [roe_u(r, hu, j) + cb[j] for j in range(n)]
        am = [roe_amdq_h(h, hu, r, cb, j) for j in range(n)]
        ap = [roe_apdq_h(h, hu, r, cb, j) for j in range(n)]
    return [step_h(lam, h, am, ap, i) for i in range(n)], s1, s2


# --- the cases --------------------------------------------------------------------------------------------------

SQUARES = (1, 49, 289, 961, 2401)
REST = {"label": "rest", "h": (289, 289, 289, 289), "m": (0, 0, 0, 0), "lam": Fr(1, 17), "solvers": ("roe", "hll")}


def all_square() -> list[dict]:
    """Every periodic all-square dataset of length 3 and 4 over SQUARES, with u_j = 0, u_j = 1/3 and
    u_j = (-1)^j 3/2, at state CFL number 1 (lam = 1 / max_j (|u_j| + sqrt(h_j)))."""
    out = []
    for n in (3, 4):
        for h in itertools.product(SQUARES, repeat=n):
            if not C.square_means(h):
                continue
            for name, u in (("u = 0", [Fr(0)] * n), ("u = 1/3", [Fr(1, 3)] * n),
                            ("u = +-3/2", [(-1) ** j * Fr(3, 2) for j in range(n)])):
                m = tuple(Fr(x) * y for x, y in zip(h, u))
                out.append({"label": f"{h}, {name}", "h": h, "m": m, "lam": 1 / C.state_speed(h, m),
                            "solvers": ("roe", "hll")})
    return out


CASES = [REST, C.R3] + all_square() + C.corpus()


def lean_args(case):
    return [Fr(x) for x in case["h"]], [Fr(x) for x in case["m"]], Fr(case["lam"])


# --- the tests --------------------------------------------------------------------------------------------------

def test_sw_hll_seam_transcribes_the_lean_file():
    """The definitions transcribed above are in the Lean file as quoted (a change there must show up here)."""
    lines = LEAN.read_text().splitlines()
    for line in (
            "def stepH (lam : α) (h amdqH apdqH : ZMod N → α) (i : ZMod N) : α :=",
            "  h i - lam * (apdqH (i - 1) + amdqH i)",
            "  (hu j / r j + hu (j + 1) / r (j + 1)) / (r j + r (j + 1))",
            "  (hu (j + 1) - hu j - s2 j * h (j + 1) + s1 j * h j) / (s1 j - s2 j)",
            "  min (s1 j) 0 * (hllHatH h hu s1 s2 j - h j) + min (s2 j) 0 * (h (j + 1) - hllHatH h hu s1 s2 j)",
            "  max (s1 j) 0 * (hllHatH h hu s1 s2 j - h j) + max (s2 j) 0 * (h (j + 1) - hllHatH h hu s1 s2 j)",
            "  min (min (roeU r hu j + cb j) (roeU r hu j - cb j)) (min (hu j / h j + c j) (hu j / h j - c j))",
            "  max (max (roeU r hu j + cb j) (roeU r hu j - cb j))",
            "      (max (hu (j + 1) / h (j + 1) + c (j + 1)) (hu (j + 1) / h (j + 1) - c (j + 1)))",
            "  (-(hu (j + 1) - hu j) + (roeU r hu j + cb j) * (h (j + 1) - h j)) / (2 * cb j)",
            "  ((hu (j + 1) - hu j) - (roeU r hu j - cb j) * (h (j + 1) - h j)) / (2 * cb j)",
            "  min (roeU r hu j - cb j) 0 * roeA1 h hu r cb j + min (roeU r hu j + cb j) 0 * roeA2 h hu r cb j",
            "  max (roeU r hu j - cb j) 0 * roeA1 h hu r cb j + max (roeU r hu j + cb j) 0 * roeA2 h hu r cb j"):
        assert line in lines, line
    for k, name in ((57, "stepH"), (61, "roeU"), (65, "hllHatH"), (69, "hllAmdqH"), (73, "hllApdqH"),
                    (77, "hllS1"), (81, "hllS2"), (86, "roeA1"), (90, "roeA2"), (94, "roeAmdqH"), (98, "roeApdqH")):
        assert lines[k - 1].startswith(f"def {name} "), (k, name)          # the line numbers cited above


def test_sw_hll_seam_cases():
    assert CASES[1] is C.R3 and C.R3["h"] == (49, 289, 961, 289)
    assert len(all_square()) == 3 * (35 + 107)
    assert {len(c["h"]) for c in CASES} >= {3, 4, 7}
    assert all(C.square_means(c["h"]) for c in CASES)


@pytest.mark.parametrize("solver", ["hll", "roe"])
def test_sw_hll_seam_lean_step_is_pyclaw_step(solver):
    """Cell for cell, the Lean depth row is PyClaw's; PyClaw's Courant number is lam * max_j max(|s1_j|, |s2_j|)
    over the Lean speeds; and no Lean division meets a zero denominator."""
    ZERO_DIVS.clear()
    bad, n = [], 0
    for case in CASES:
        if solver not in case["solvers"]:
            continue
        h, hu, lam = lean_args(case)
        want, s1, s2 = lean_step(solver, h, hu, lam)
        got = C.step(C.SOLVERS[solver], case["h"], case["m"], case["lam"])
        cfl = lam * max(max(abs(a), abs(b)) for a, b in zip(s1, s2))
        n += 1
        if want != got["h"] or cfl != got["cflmax"]:
            bad.append((case["label"], want, got))
    assert not bad, (len(bad), bad[:3])
    assert not ZERO_DIVS
    assert n > 700


@pytest.mark.parametrize("solver", ["hll", "roe"])
def test_sw_hll_seam_checker_depth_and_denominators(solver):
    """Compare the formulas even on R2 above HLL's CFL, without claiming the solver accepts that step."""
    filename = {"hll": "shallow-water-hll-order1.json", "roe": "broken-shallow-water-roe-order1.json"}[solver]
    spec = schemes.load(ROOT / "specs/shallow-water" / filename)
    depth = intern(systems.read(spec)["update"][0])
    dens = {text: intern(d) for text, d in schemes._denominators(spec).items()}
    if solver == "hll":
        assert sw_lean.settled_hll(spec).keys() == dens.keys()
    for case in CASES:
        h, hu, lam = lean_args(case)
        want, s1, s2 = lean_step(solver, h, hu, lam)
        state = [{"h": x, "m": m} for x, m in zip(h, hu)]
        env = {"g": Fr(1), "lam": lam}
        got = replay.step({"h": depth}, state, env)
        assert [cell["h"] for cell in got] == want, case["label"]
        _, _, cb = roots(h)
        for j in range(len(h)):
            k = (j + 1) % len(h)
            assert s2[j] - s1[j] >= 2 * cb[j] > 0, (case["label"], j)
            pt = {**env, **state[j], "hL": h[j], "mL": hu[j], "hR": h[k], "mR": hu[k]}
            for text, d in dens.items():
                assert replay.value(d, pt) != 0, (case["label"], j, text)


def test_sw_hll_seam_hll_hypotheses_and_conclusion():
    """On every HLL case, the hypotheses of pyclaw_hll_depth_pos hold with the Lean speeds (s1 < s2, s1 < u_j,
    u_{j+1} < s2, lam |s| <= 1; hll_speed_le_state's lam (|u_j| + c_j) <= 1 too), and so does its conclusion. The
    one case without HLL (R2 at Roe's Courant number 1/2) has HLL's Courant number 6760/6529 > 1, as sw_corpus says."""
    skipped = []
    for case in CASES:
        h, hu, lam = lean_args(case)
        if "hll" not in case["solvers"]:
            _, s1, s2 = lean_step("hll", h, hu, lam)
            skipped.append((case["label"], lam * max(max(abs(a), abs(b)) for a, b in zip(s1, s2))))
            continue
        out, s1, s2 = lean_step("hll", h, hu, lam)
        n = len(h)
        assert lam * C.state_speed(h, hu) <= 1, case["label"]
        for j in range(n):
            assert s1[j] < hu[j] / h[j] and hu[(j + 1) % n] / h[(j + 1) % n] < s2[j], case["label"]
            assert lam * abs(s1[j]) <= 1 and lam * abs(s2[j]) <= 1, case["label"]
        assert all(x > 0 for x in out), case["label"]
    assert skipped == [("R2 (Roe nu = 1/2)", Fr(6760, 6529))]


def test_sw_hll_seam_r3_is_the_lean_witness():
    """roe_r3_negative_depth's data are R3's, and the Lean Roe step there is the vendored one, cell 1 = -121/400."""
    text = LEAN.read_text()
    for line in ("    let h : ZMod 4 → ℚ := ![49, 289, 961, 289]",
                 "    let hu : ZMod 4 → ℚ := ![-7595/2, -44795/2, 29791/2, 0]",
                 "    let r : ZMod 4 → ℚ := ![7, 17, 31, 17]",
                 "    let cb : ZMod 4 → ℚ := ![13, 25, 25, 13]",
                 "    let lam : ℚ := 2/189",
                 "    stepH lam h (roeAmdqH h hu r cb) (roeApdqH h hu r cb) 1 = -121/400 := by"):
        assert line in text.splitlines(), line
    h, hu, lam = lean_args(C.R3)
    assert (h, hu, lam) == ([49, 289, 961, 289], [Fr(-7595, 2), Fr(-44795, 2), Fr(29791, 2), 0], Fr(2, 189))
    _, r, cb = roots(h)
    assert (r, cb) == ([7, 17, 31, 17], [13, 25, 25, 13])
    out, s1, s2 = lean_step("roe", h, hu, lam)
    assert tuple(out) == C.R3_ROE_H and out[1] == Fr(-121, 400)
    assert all(lam * abs(s) <= 1 for s in s1 + s2)
    hll, _, _ = lean_step("hll", h, hu, lam)
    assert all(x > 0 for x in hll)
