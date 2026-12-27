"""research/milestone-order2/exact_limit.py on smaller samples: the step limit 1 - P/8 of PyClaw's order-2 Burgers step."""
from __future__ import annotations

import importlib.util
import random
import re
from fractions import Fraction as Fr
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("order2_exact_limit",
                                               ROOT / "research" / "milestone-order2" / "exact_limit.py")
X = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(X)


def test_own_step_is_pyclaws():
    assert X.against_pyclaw(samples=15) > 1000


def test_safe_at_the_limit_in_every_case():
    X.limiter_conditions()
    seen = X.sufficiency(samples=150)
    assert {k[2] for k in seen if k[0] == "R"} == {"speeds agree", "speeds meet", "speeds part",
                                                  "fix, neighbour same way", "fix, neighbour opposed"}
    assert {k[2] for k in seen if k[0] == "T"} == {"at most one neighbour", "both neighbours, u_j >= 0",
                                                  "both neighbours, u_j < 0", "fix"}


def test_fails_above_the_limit():
    rows = X.sharpness()
    assert [r[0] for r in rows] == list(X.LIMITERS)
    assert all(up > 0 and rise > 0 for *_, up, rise in rows)
    X.control(samples=60)


def test_the_check_can_fail(monkeypatch):
    """MC (P = 2, limit 3/4) entered with P = 1, so run at 7/8, is refused."""
    monkeypatch.setattr(X, "LIMITERS", {"MC": (4, 1, X.LIMITERS["MC"][2])})
    with pytest.raises(AssertionError):
        X.sufficiency(samples=300)


def test_excess_bound_and_named_data():
    X.excess_bound(samples=60)
    X.measures()
    X.wave_courant()
    phi, nu = X.LIMITERS["minmod"][2], Fr(9, 10)
    u = X.family(nu, Fr(1, 36), B=Fr(1, 9) + Fr(1, 36))
    v = X.step(u, nu, phi, False)
    assert X.excess(u, v) == Fr(1, 2880) and X.tv(v) - X.tv(u) == Fr(1, 1440)


def test_excess_at_nine_tenths():
    """1/80 of max|u| is reached by MC and both superbees at nu = 9/10; van Leer gives 3/1040 on the same data."""
    assert Fr(1, 80) == (Fr(9, 10) - Fr(3, 4)) ** 2 / (2 * Fr(9, 10))
    assert X.excess_at_nine_tenths() == {"MC": Fr(1, 80), "PyClaw's Python superbee": Fr(1, 80),
                                         "textbook superbee": Fr(1, 80), "van Leer": Fr(3, 1040)}


FULL = {  # name: (phi for r > 0, exact limit, (r, c) at which the condition fails `d` above the limit)
    "van Albada": (lambda r: (r * r + r) / (1 + r * r), Fr(7, 8), lambda d: (d, Fr(1, 2))),
    "steep": (lambda r: min(r + 8 * r * r, 2 * r, Fr(2)), Fr(31, 40), lambda d: (Fr(1, 8), Fr(11, 20))),
}


def fail_data(lam, r, c):
    """`failData` of ClassLimitFull.lean: the inner interface has Courant number c and jump ratio r at nu = 1."""
    t = (lam - c) / (1 + 2 * r)
    return [lam, lam, lam - 2 * r * t] + [lam - 2 * (1 + r) * t] * 3


@pytest.mark.parametrize("name", FULL)
def test_whole_class_fails_just_above_the_limit(name):
    """TESTED: (R) and (T) both fail on six cells just above the limit, with the fix off and on."""
    phi, limit, worst = FULL[name]
    for d in (Fr(1, 10**9), Fr(1, 10**6), Fr(1, 1000), Fr(1, 100)):
        lam = limit + d
        u = fail_data(lam, *worst(d))
        assert max(map(abs, u)) == lam
        for efix in (False, True):
            v = X.step(u, Fr(1), phi, efix)
            assert v[2] > lam and v[4] == u[4] and not X.in_range(u, v) and X.tv(v) > X.tv(u), (name, d, efix)
    if name == "van Albada":        # the data of `vanAlbada_876`
        u = fail_data(Fr(219, 250), Fr(1, 1000), Fr(1, 2))
        assert u == [Fr(219, 250)] * 2 + [Fr(877, 1002)] + [Fr(125, 1002)] * 3
        assert Fr(55, 10**8) < X.step(u, Fr(1), phi, False)[2] - u[0] < Fr(57, 10**8)


def full_sample(rng, top):
    """4 to 6 periodic cells with max|u| = top: whole numbers, near-flat pieces, or `fail_data` moved a little."""
    n, kind = rng.randint(4, 6), rng.randrange(3)
    if kind == 0:
        u = [Fr(rng.randint(-9, 9)) for _ in range(n)]
    elif kind == 1:
        base = [rng.choice((-20, -5, 5, 20)) for _ in range(2)]
        u = [base[i * 2 // n] + Fr(rng.randint(-10, 10), 10) for i in range(n)]
    else:
        u = fail_data(top, Fr(rng.randint(1, 60), 40), top * Fr(rng.randint(1, 39), 40))[:n]
        u[rng.randrange(n)] += Fr(rng.randint(-2, 2), 200)
        if rng.random() < 0.5:
            u = [-x for x in reversed(u)]
    m = max(map(abs, u))
    return [x * top / m for x in u] if m else full_sample(rng, top)


@pytest.mark.parametrize("name", FULL)
def test_whole_class_search_at_the_limit(name):
    """SEARCHED: 3000 seeded data sets at the limit, fix off and on, no failure. The same data scaled to lam = 1 fail."""
    phi, limit, _ = FULL[name]
    rng, broken = random.Random(27), [0, 0]
    for _ in range(3000):
        u = full_sample(rng, limit)
        for efix in (False, True):
            v = X.step(u, Fr(1), phi, efix)
            assert X.in_range(u, v) and X.tv(v) <= X.tv(u), (name, efix, u)
        w = [x / limit for x in u]
        v = X.step(w, Fr(1), phi, False)
        broken = [broken[0] + (not X.in_range(w, v)), broken[1] + (X.tv(v) > X.tv(w))]
    assert min(broken) > 50, broken


def test_pyclaw_entry_7_is_the_printed_formula_without_the_cut():
    """PyClaw's Python table evaluates (r^2 + r)/(1 + r^2) at every r. Below r = -1 that is positive, so entry 7 is
    outside the class, and the van Albada theorems are not about it."""
    table = (ROOT / "physverify/solvers/vendor/clawpack/pyclaw/limiters/tvd.py").read_text()
    assert "7:lambda r,cfl:(r**2 + r) / (1.0 + r**2)," in table
    r = Fr(-2)
    assert (r**2 + r) / (1 + r**2) == Fr(2, 5) > 0


def lean_theorems(text):
    """The whole names after `theorem` in Lean source, without line comments and (nested) block comments."""
    code, depth, i = [], 0, 0
    while i < len(text):
        if text.startswith("/-", i):
            depth, i = depth + 1, i + 2
        elif depth and text.startswith("-/", i):
            depth, i = depth - 1, i + 2
        elif not depth and text.startswith("--", i):
            i = text.find("\n", i) if "\n" in text[i:] else len(text)
        else:
            code.append(" " if depth else text[i])
            i += 1
    return set(re.findall(r"\btheorem\s+([^\s:({\[]+)", "".join(code)))


def test_cited_lean_theorems_exist():
    """Every bare name in backticks in EXACT_LIMIT.md is a theorem of exact-limit-lean, except PyClaw's `cfl_desired`.
    This compares names only; it does not run Lean."""
    sample = "/- theorem a /- b -/ theorem c -/ -- theorem d\ntheorem excess_fix {n} : x\nlemma e : y"
    assert lean_theorems(sample) == {"excess_fix"}
    here = ROOT / "research" / "milestone-order2"
    declared = set().union(*(lean_theorems(f.read_text(encoding="utf-8"))
                             for f in (here / "exact-limit-lean").glob("*.lean")))
    note = (here / "EXACT_LIMIT.md").read_text(encoding="utf-8")
    names = set(re.findall(r"`([^\W\d][\w'.]*)`", note))
    cited = {n for n in names if not n.endswith((".md", ".py", ".lean", ".json"))} - {"cfl_desired"}
    assert {"excess", "excess_fix", "excess_attained", "not_above", "changed_speed"} <= cited
    assert cited <= declared, cited - declared


def test_wave_courant_examples_are_first_order():
    """The note's two examples: the vendored order-2 step, limiters 1 to 4, equals the first-order step written out here."""
    from physverify.solvers.order2 import exact_step

    def first_order(u, nu, efix):
        left, right = [], []
        for l, r in zip(u, u[1:] + u[:1]):
            fan = efix and l < 0 < r
            left.append(-l * l / 2 if fan else min(l + r, 0) * (r - l) / 2)
            right.append(r * r / 2 if fan else max(l + r, 0) * (r - l) / 2)
        return [u[i] - nu * (right[i - 1] + left[i]) for i in range(len(u))]

    peak, pair = [Fr(-1), Fr(2), Fr(-1), Fr(0)], [Fr(1), Fr(-1)]
    want = {  # (data, nu, efix): the new cells times 40
        ("peak", Fr(7, 4), False): [-40, -25, 100, -35], ("peak", Fr(7, 4), True): [-5, -60, 100, -35],
        ("peak", Fr(9, 5), False): [-40, -28, 104, -36], ("peak", Fr(9, 5), True): [-4, -64, 104, -36],
        ("pair", Fr(10), False): [40, -40], ("pair", Fr(10), True): [-160, 160]}
    for (name, nu, efix), cells in want.items():
        u = peak if name == "peak" else pair
        v = first_order(u, nu, efix)
        assert v == [Fr(c, 40) for c in cells]
        for number in (1, 2, 3, 4):     # the step has radius 2: two wrapped cells on each side make the data periodic
            assert exact_step(u[-2:] + u + u[:2], nu, number, efix)[2:-2] == v, (name, nu, number, efix)
    assert Fr(9, 5) * max(abs(l + r) / 2 for l, r in zip(peak, peak[1:] + peak[:1])) == Fr(9, 10)
    v = first_order(peak, Fr(9, 5), True)
    assert max(v) == Fr(13, 5) and (X.tv(peak), X.tv(v)) == (8, 10)


def test_superbee_note():
    """The data of SUPERBEE.md: the vendored step is the formula without min(2, r), not textbook superbee."""
    from physverify.solvers.order2 import exact_step
    u, python, textbook = X.superbee_difference()
    assert exact_step(u, Fr(1, 4), 2, False) == python != textbook    # zeros at both ends: copied ends = periodic
