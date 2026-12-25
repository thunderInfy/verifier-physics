"""The quartic oscillator's step equation m = g(m): the recorded Lean run belongs to these files, and a test of the bounds.

Lean is not run here. The random draws are a test on finitely many points; the proof is research/lagrangian-to-code/
lean/QuarticUnique.lean, checked by research/lagrangian-to-code/quartic_unique_check.py."""
import importlib.util
import json
import random
from decimal import Decimal, localcontext
from fractions import Fraction as Fr
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "research/lagrangian-to-code"
RECORD = json.loads((DIR / "quartic_unique_check.json").read_text())
_spec = importlib.util.spec_from_file_location("quartic_unique_check", DIR / "quartic_unique_check.py")
check = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check)


# ------------------------------------------------------------------------------------------------------- the record

def test_the_record_belongs_to_these_files():
    assert RECORD["sources"] == check.hashes()
    assert RECORD["check_py_sha256"] == check.sha256(DIR / "quartic_unique_check.py")
    assert RECORD["toolchain"] == (ROOT / "lean/lean-toolchain").read_text().strip()
    assert RECORD["lake_manifest_sha256"] == check.sha256(ROOT / "lean/lake-manifest.json")


def test_the_proofs_compiled_with_the_standard_axioms_only():
    assert [r["exit"] for r in RECORD["runs"].values()] == [0, 0] and list(RECORD["axioms"]) == list(check.THEOREMS)
    assert all(set(ax) <= {"Classical.choice", "Quot.sound", "propext"} for ax in RECORD["axioms"].values())
    assert not check.FORBIDDEN.search(check.STEP.read_text() + check.UNIQUE.read_text())


def test_lean_rejected_every_changed_statement():
    """The changes still apply to the source (`mutate` counts the text), and the record keeps Lean's verdict apart from ours by hand."""
    assert len(check.MUTANTS) == 2 and list(RECORD["changed_statements"]) == list(check.MUTANTS)
    for name, run in RECORD["changed_statements"].items():
        assert check.mutate(name) != check.UNIQUE.read_text()
        assert run["exit"] != 0 and {t for t, _ in run["errors"]} == {check.MUTANTS[name][3]}
        assert "does not show the statement false. By hand" in run["meaning"]


# ------------------------------------------------------------------------------------------ the bounds, on random draws

def energy(lam, w, q, p):
    return p * p / 2 + w * w * q * q / 2 + lam * q * q * q * q / 4


def g(h, lam, w, q, p, m):
    y = q + h * m
    return p - h / 2 * ((q + y) * (w * w / 2 + lam * (q * q + y * y) / 4))


def draws():
    """(h, lam, w, q, p) in the range of statement 4: corners, the start at rest, then seeded ones, many with H near 2.02."""
    corners = [(Fr(1, 8), Fr(4), Fr(2), Fr(0), Fr(0)), (Fr(0), Fr(4), Fr(2), Fr(1, 2), Fr(1)),
               (Fr(1, 8), Fr(0), Fr(0), Fr(50), Fr(2)), (Fr(1, 8), Fr(4), Fr(2), Fr(0), Fr(2)),
               (Fr(1, 8), Fr(4), Fr(2), Fr(4, 5), Fr(-4, 5)), (Fr(1, 8), Fr(4), Fr(0), Fr(-119, 100), Fr(0))]
    rng, out = random.Random(2734), corners
    while len(out) < 300:
        h, lam, w = Fr(rng.randint(0, 64), 512), Fr(rng.randint(0, 64), 16), Fr(rng.randint(0, 64), 32)
        q, p = Fr(rng.randint(-300, 300), 100), Fr(rng.randint(-201, 201), 100)
        if energy(lam, w, q, p) <= Fr(202, 100):
            out.append((h, lam, w, q, p))
    assert all(energy(*d[1:]) <= Fr(202, 100) for d in out)
    return out


def wide_draws():
    """(h, lam, w, q, p) with lam >= 0 and nothing else: large h and H, both signs of h, and h = 0 and lam = 0."""
    big = Fr(1000)
    out = [(Fr(0), big, big, big, -big), (Fr(0), Fr(0), Fr(0), Fr(3), Fr(5)), (big, Fr(0), Fr(0), big, big),
           (big, Fr(0), Fr(7), Fr(-2), big), (-big, big, big, big, big), (big, big, Fr(0), Fr(0), big)]
    rng = random.Random(2735)

    def number(scale):
        return Fr(rng.randint(-1000, 1000), 1000) * scale

    for i in range(300):
        h, w, q, p = (number(rng.choice((1, 10, 1000))) for _ in range(4))
        lam = abs(number(rng.choice((1, 10, 1000))))
        out.append((h * (i % 10 != 0), lam * (i % 10 != 1), w, q, p))
    assert max(abs(d[0]) for d in out) == 1000 and max(energy(*d[1:]) for d in out) > 10 ** 12
    assert any(d[0] < 0 for d in out) and any(d[0] == 0 != d[1] for d in out) and any(d[1] == 0 != d[0] for d in out)
    return out


def rho(h, lam, w, q, p, m):
    return m - g(h, lam, w, q, p, m)


def solution_within(draw, m, r) -> bool:
    """Is the one solution in [m - r, m + r]? Exact: the residual increases, so it changes sign there or not."""
    return rho(*draw, m - r) <= 0 <= rho(*draw, m + r)


def real_roots(h, lam, w, q, p) -> int:
    """How many real m solve m = g(m), exactly: the residual is a cubic in m, or linear. Its coefficients are read
    from its values at 0, 1, -1, 2."""
    f0, f1, f_, f2 = (m - g(h, lam, w, q, p, m) for m in map(Fr, (0, 1, -1, 2)))
    d, b = f0, (f1 + f_) / 2 - f0
    a = (f2 - 4 * b - d - (f1 - f_)) / 6
    c = (f1 - f_) / 2 - a
    if a == 0:
        assert b == 0 and c > 0
        return 1
    disc = 18 * a * b * c * d - 4 * b ** 3 * d + b * b * c * c - 4 * a * c ** 3 - 27 * a * a * d * d
    assert disc != 0
    return 3 if disc > 0 else 1


def test_exactly_one_real_solution_on_random_draws():
    assert {real_roots(*d) for d in draws() + wide_draws()} == {1}


def test_the_root_count_can_say_three():
    """With lam < 0 the same count finds three solutions."""
    assert real_roots(Fr(1), Fr(-4), Fr(0), Fr(0), Fr(0)) == 3


def test_the_residual_moves_at_least_as_far_as_m():
    """Statement 1, in exact fractions."""
    rng = random.Random(1)
    for draw in draws() + wide_draws():
        for scale in (1, 1000):
            m, n = (Fr(rng.randint(-1000, 1000), 1000) * scale for _ in range(2))
            assert abs(m - n) <= abs(rho(*draw, m) - rho(*draw, n))


def test_the_program_is_within_the_residual_of_the_solution():
    """Statement 3, in exact fractions, for J = 0 to 3: q' - q* = h (m - m*) and p' - p* = 2 (m - m*), so both bounds
    say that the solution is within |rho(m)| of m. With half of that they fail on many draws."""
    halved = 0
    for draw in draws() + wide_draws():
        m = draw[4]
        for _ in range(4):
            r = abs(rho(*draw, m))
            assert solution_within(draw, m, r)
            halved += draw[0] != 0 and not solution_within(draw, m, r / 2)
            m = g(*draw, m)
    assert halved > 100


def test_the_example_against_the_constant_one_half():
    """J = 0: m = p = 0, m* = -2/5, |q' - q*| = 2/5, and |h| |rho| / 2 = 1/4."""
    draw = (Fr(1), Fr(0), Fr(1), Fr(1), Fr(0))
    assert rho(*draw, Fr(-2, 5)) == 0 and rho(*draw, Fr(0)) == Fr(1, 2)


def test_statement_4_and_the_energy_on_random_draws():
    """On the range of statement 4, in 160-digit decimals: the solution is the limit of the iteration, the program is 18 iterations from m = p."""
    halved = 0
    with localcontext() as ctx:
        ctx.prec = 160
        tiny = Decimal(10) ** -140
        for draw in draws():
            h, lam, w, q, p = (Decimal(x.numerator) / x.denominator for x in draw)
            m = p
            for _ in range(18):
                m = g(h, lam, w, q, p, m)
            star = m
            for _ in range(170):
                star = g(h, lam, w, q, p, star)
            assert abs(star - g(h, lam, w, q, p, star)) < tiny
            H = energy(lam, w, q, p)
            P, r = (2 * H).sqrt(), abs(rho(h, lam, w, q, p, m))
            assert abs(energy(lam, w, q + h * star, 2 * star - p) - H) < tiny
            dq, dp = abs((q + h * m) - (q + h * star)), abs((2 * m - p) - (2 * star - p))
            assert dq <= h * r + tiny and dp <= 2 * r + tiny
            assert r <= P / 2 ** 55 + tiny
            assert dq <= h * P / 2 ** 55 + tiny and dp <= 2 * P / 2 ** 55 + tiny
            halved += dq > h * r / 2 + tiny
    assert halved > 100  # the changed constant 1/2 is wrong on these draws, so they can tell the two apart
