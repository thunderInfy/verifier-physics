"""research/muscl-hancock/RUSANOV_LIMIT.md: the exact identities, the written inequalities, attacks on (B) and (C), the full scheme, the Lean record."""
import hashlib
import importlib.util
import itertools
import random
import re
from fractions import Fraction as Q
from pathlib import Path

import pytest
import z3

HERE = Path(__file__).resolve().parents[1] / "research" / "muscl-hancock"


@pytest.fixture(scope="module")
def rl():
    spec = importlib.util.spec_from_file_location("rusanov_limit_under_test", HERE / "rusanov_limit.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_formula_of_every_case_is_an_identity(rl):
    assert len(rl.CASES) == 8 and all(rl.identity(name) for name in rl.CASES)


@pytest.mark.parametrize("name", ["B1", "B2", "B3", "B4", "C1", "C2", "C3", "C4"])
def test_a_wrong_formula_is_refused(rl, monkeypatch, name):
    kind, sign, sizes, formula = rl.CASES[name]
    monkeypatch.setitem(rl.CASES, name, (kind, sign, sizes, lambda w, d, k, lam: formula(w, d, k, lam) + lam * k * k * w / 1000))
    assert not rl.identity(name)


def test_written_inequalities_and_attack(rl):
    points = list(rl.grid(4)) + list(rl.ties(6))
    count, bad, least = rl.attack(points)
    assert count > 2000 and not bad and min(least.values()) >= 0
    cases, bad = rl.chain(points)
    assert not bad and min(cases.values()) > 20


def test_the_attack_can_fail(rl):
    """Just outside the stated set, lam slightly above 1, both inequalities break."""
    lam = Q(11, 10)
    assert rl.gap("B", Q(-1), Q(1, 100), Q(0), lam) < 0 and rl.gap("C", Q(99, 100), Q(1, 100), Q(0), lam) < 0


def test_solver(rl):
    """Only the cases z3 settles at once; the slow ones are run by the script."""
    assert [rl.solver(name) for name in ("B2", "B4", "C2")] == ["unsat"] * 3
    assert all(rl.solver_cover(kind, sign) == "unsat" for kind in "BC" for sign in (1, -1))
    assert rl.solver("B4", factor=z3.Q(9, 10)) == "sat"  # so the query can find points


def test_flux_is_monotone_and_mirror_symmetric(rl):
    values = [Q(i, 5) for i in range(-5, 6)]
    for a, b in itertools.product(values, repeat=2):
        assert rl.flux(-b, -a) == rl.flux(a, b)
        for up in values:
            if up > a:
                assert rl.flux(up, b) >= rl.flux(a, b)
            if up > b:
                assert rl.flux(a, up) <= rl.flux(a, b)


def test_mirror_symmetry_of_the_scheme(rl):
    rng = random.Random(1)
    for _ in range(200):
        w = [Q(rng.randint(-9, 9), 9) for _ in range(5)]
        assert rl.update([-v for v in reversed(w)], Q(3, 2), Q(1, 3)) == -rl.update(w, Q(3, 2), Q(1, 3))


def test_scheme_inside_the_range_up_to_the_limit(rl):
    count, bad = rl.scheme(3000)
    assert count == 3000 and not bad


def test_overshoot_above_the_limit(rl):
    for theta, over in itertools.product(rl.THETAS, (Q(1, 10), Q(1, 1000))):
        lam = rl.limit(theta) + over
        e, size = rl.best_e(theta, lam)
        w = rl.witness(theta, e)
        assert max(map(abs, w)) <= 1 and rl.update(w, theta, lam) == 1 + size > 1
        # at and below the limit the same data stay in range
        assert rl.update(w, theta, rl.limit(theta)) <= 1


def test_smallest_ratio(rl):
    """On the family of `tight` the ratio of (C) tends to (1 - lam)/(1 + lam), which is theta - 1 at the limit."""
    for theta in (Q(1), Q(5, 4), Q(3, 2), Q(7, 4)):
        lam = rl.limit(theta)
        assert (1 - lam) / (1 + lam) == theta - 1
        assert abs(rl.tight(lam, Q(1, 10**6), Q(1, 10**3)) - (theta - 1)) < Q(1, 10**5)


def lean_def(text, name):
    """The definition `name` with its docstring, up to the next blank line."""
    found = re.findall(rf"^/--(?:(?!-/).)*-/\ndef {name} .*?(?=\n\n)", text, re.M | re.S)
    assert len(found) == 1, name
    return found[0]


def test_the_two_lean_files_define_the_same_scheme():
    """Same text, docstrings included; only the flux (and the limit) differs."""
    rusanov, godunov = ((HERE / "lean" / f"{name}Limit.lean").read_text(encoding="utf-8") for name in ("Rusanov", "Godunov"))
    for name in ("halfSlope", "rightFace", "leftFace", "step", "StaysInRange"):
        assert lean_def(rusanov, name) == lean_def(godunov, name)
    assert lean_def(rusanov, "flux") != lean_def(godunov, "flux")


def test_the_lean_record_is_about_the_current_file():
    """Without Lean: the recorded run is of this text, which has no shortcut and only the standard axioms."""
    text = (HERE / "lean/RusanovLimit.lean").read_text(encoding="utf-8")
    record = (HERE / "lean/RusanovLimit.check.txt").read_text(encoding="utf-8")
    assert f"file sha256: {hashlib.sha256(text.encode()).hexdigest()}\n" in record and "exit status 0; no errors" in record
    assert not re.search(r"\b(sorry|native_decide|axiom|admit|unsafe|implemented_by|extern)\b", text)
    assert "theorem exact_limit : ExactLimit :=" in text
    assert "0 < lam → (StaysInRange theta lam ↔ lam ≤ 2 / theta - 1)" in lean_def(text, "ExactLimit")
    printed = re.findall(r"^#print axioms (\S+)$", text, re.M)
    assert len(printed) == 3 and all(
        f"'{name}' depends on axioms: [propext, Classical.choice, Quot.sound]\n" in record for name in printed)
