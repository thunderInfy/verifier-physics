"""The distance of the midpoint oscillator from the true solution, against running code.

`research/lagrangian-to-code/lean/MidpointAccuracy.lean` proves that the distance after N rounded steps is
`2 |sin(N delta/2)| ||z_0||` up to `20 N u ||z_0||`. These tests check on examples that Python's binary64 run does what the
theorem says of every rounded run, and that the recorded Lean run belongs to the files. They are tests, not proof. That
Python rounds each operation to nearest is tested in test_midpoint_rounding.py."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import mpmath
import pytest

from physverify.kernel import load_kernel, run_float

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "research/lagrangian-to-code/lean"
SOURCE = (DIR / "MidpointAccuracy.lean").read_text()
RECORD = json.loads((DIR / "check_midpoint_accuracy.json").read_text())
NOTE = (DIR.parent / "ROUNDING.md").read_text()
K = load_kernel(ROOT / "benchmark/kernels/oscillator-implicit-midpoint.json")
MP = mpmath.MPContext()
MP.dps = 50
U = MP.mpf(2) ** -53
DEMO = {"q": 1.0, "p": 0.0, "h": 0.1, "w": 1.0}

# The ends of the ranges of h, w and the energy, and values between.
STARTS = [DEMO,
          {"q": 1.0, "p": 0.0, "h": 0.5243195694118027, "w": 3.890329528554307},      # the largest energy drift we saw
          {"q": 1.0, "p": 0.5, "h": 1.0, "w": 4.0},
          {"q": 1.0, "p": -0.5, "h": 2.0 ** -10, "w": 0.25},
          {"q": 0.001, "p": 0.001, "h": 0.3, "w": 3.3},
          {"q": 200.0, "p": 1300.0, "h": 0.7, "w": 1.1}]


def norm(w, a, b):
    return MP.sqrt((MP.mpf(w) * a) ** 2 + b ** 2)


def turned(start, angle):
    """The start turned by `angle`: the true solution for w t, exact midpoint steps for 2 N arctan(h w/2)."""
    q, p, w = (MP.mpf(start[s]) for s in "qpw")
    c, s = MP.cos(angle), MP.sin(angle)
    return q * c + p / w * s, p * c - w * q * s


def run(start, steps):
    """(n, distance from the true solution, distance from n exact midpoint steps, phase term), relative to ||z_0||."""
    h, w = MP.mpf(start["h"]), MP.mpf(start["w"])
    size = norm(w, start["q"], start["p"])
    step = 2 * MP.atan(h * w / 2)
    env = dict(start)
    for n in range(1, steps + 1):
        env = {**start, **{s: run_float(K.program, env)[s] for s in K.state}}

        def off(angle):
            q, p = turned(start, angle)
            return norm(w, env["q"] - q, env["p"] - p) / size
        yield n, off(n * h * w), off(n * step), 2 * abs(MP.sin(n * (h * w - step) / 2))


def test_the_literal_is_the_double_nearest_to_a_tenth():
    m, d = re.search(r"def tenth : ℝ := (\d+) / (\d+)\n", SOURCE).groups()
    assert Fraction(int(m), int(d)) == Fraction(0.1) != Fraction(1, 10)


def test_the_demonstration():
    """Within 1 % up to step 120, over 1 % at step 121, at the time n h with h the double itself."""
    distance = {n: d for n, d, *_ in run(DEMO, 121)}
    assert max(distance[n] for n in range(1, 121)) == distance[120]
    assert round(float(100 * distance[120]), 5) == 0.99850
    assert round(float(100 * distance[121]), 5) == 1.00682
    # the linear bound N x^3/12 gives 1 % at step 120 and leaves nothing for the rounding, so with it the proof needs the
    # next term; inside the sine, 2 sin(N x^3/24), the cubic bound leaves about 4e-8, and the rounding is below 3e-13
    cubic = 120 * MP.mpf(0.1) ** 3 / 12
    assert abs(cubic - MP.mpf("0.01")) < 1e-15
    assert 4e-8 < MP.mpf("0.01") - 2 * MP.sin(cubic / 2) < 4.2e-8 and 20 * 120 / 2 ** 53 < 3e-13


@pytest.mark.parametrize("start", STARTS, ids=lambda s: f"h={s['h']:.4g},w={s['w']:.4g}")
def test_the_rounding_term_is_below_the_bound(start):
    h, w = (Fraction(start[s]) for s in "hw")
    energy = (Fraction(start["p"]) ** 2 + w ** 2 * Fraction(start["q"]) ** 2) / 2
    assert Fraction(1, 2 ** 10) <= h <= 1 and Fraction(1, 4) <= w <= 4 and Fraction(1, 2 ** 20) <= energy <= 2 ** 20
    x = MP.mpf(start["h"]) * MP.mpf(start["w"])
    worst = 0
    for n, distance, rounding, phase in run(start, 1000):
        assert abs(distance - phase) <= rounding + MP.mpf(10) ** -40       # the last step of the proof
        assert rounding <= 20 * n * U
        assert distance <= n * (x ** 3 / 12 + 20 * U)
        worst = max(worst, rounding / (n * U))
    assert worst > 0.01      # rounding is visible: the bound is not met by a zero


# ------------------------------------------------------------ the recorded Lean run belongs to these files (no Lean here)

def ask(expression: str):
    """The value of an expression about check_midpoint_accuracy.py, in a process of its own."""
    code = ("import json, sys; sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1])\n"
            f"import check_midpoint_accuracy as check; print(json.dumps({expression}))")
    done = subprocess.run([sys.executable, "-c", code, str(DIR)], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def test_the_record_belongs_to_these_files():
    assert RECORD["sources"] == ask("check.hashes()")
    assert RECORD["scripts"] == ask("check.scripts()")
    assert RECORD["header"] == ask("check.HEADER")
    assert RECORD["toolchain"] == (ROOT / "lean/lean-toolchain").read_text().strip()
    assert RECORD["lake_manifest_sha256"] == ask("check.sha256(check.LEAN / 'lake-manifest.json')")
    assert ask("[p for p in check.hashes() if check.FORBIDDEN.search((check.ROOT / p).read_text())]") == []


def test_lean_accepted_the_theorems_with_the_standard_axioms():
    assert RECORD["run"]["exit"] == 0
    assert list(RECORD["axioms"]) == ask("list(check.THEOREMS)")
    assert {"midpoint_trajectory_error", "no_phase_term_false", "demo_within_121_false"} <= set(RECORD["axioms"])
    assert all(set(ax) <= {"Classical.choice", "Quot.sound", "propext"} for ax in RECORD["axioms"].values())


def test_lean_rejected_every_changed_statement():
    """The changes still apply to the source: check.mutate counts the text it replaces."""
    changed = ask("{n: [check.mutate(n) != check.source(), m[3]] for n, m in check.MUTANTS.items()}")
    assert len(changed) == 3 and list(changed) == list(RECORD["changed_statements"])
    for name, (differs, must_fail) in changed.items():
        entry = RECORD["changed_statements"][name]
        assert differs and entry["exit"] != 0 and must_fail in entry["errors_in"]


def test_the_note_names_the_theorems():
    section = re.search(r"\n## Distance from the true solution\n(.*?)\n## ", NOTE, re.S)[1]
    for name in ask("list(check.THEOREMS)"):
        assert f"`{name}`" in section and f"\ntheorem {name} " in SOURCE
