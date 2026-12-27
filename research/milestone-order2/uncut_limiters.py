"""Limiters that are not set to 0 for r <= 0, such as entries 7 and 8 of PyClaw's Python table.

    uv run python research/milestone-order2/uncut_limiters.py [three] [five] [table] [fix]     (default: all four)

The proof is Lean, exact-limit-lean/Uncut.lean. This script checks and measures around it:

three   the three cells [-lam, lam, 0] in the vendored step, entries 7 and 8, against the formula, in fractions
five    the five cells of the main theorem with random phi, in fractions
table   the same five cells through every entry of PyClaw's table that runs in fractions
fix     with the entropy fix on: a search with entry 7 (SEARCHED), and the data that fail just above 7/8

EXACT_LIMIT.md, section "Limiters that are not cut", has the results.
"""
import importlib.util
import random
import sys
from fractions import Fraction as Fr
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("order2_limit_formula_for_uncut", HERE / "limit_formula.py")
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)
X = F.X

LAMS = (Fr(1, 10**6), Fr(1, 100), Fr(1, 20), Fr(3, 10), Fr(1, 2), Fr(7, 8), Fr(1))


def entry7(r):
    return (r * r + r) / (1 + r * r)


def entry8(r):
    return (1 + r) * (1 - abs(1 - r) ** 3 / (1 + abs(r) ** 3)) / 2


UNCUT = {7: entry7, 8: entry8}


def step(u, nu, phi, efix):
    """`exact_limit.step`, but phi is applied at every ratio r. (`exact_limit.interfaces` replaces phi(r) by 0 for
    r <= 0, so it cannot run these limiters.) At a zero jump phi is not called: the flux is 0 whatever it is."""
    n, minus, plus, flux = len(u), [], [], []
    for j in range(n):
        a, b = u[j], u[(j + 1) % n]
        s, d = (a + b) / 2, b - a
        up = a - u[j - 1] if s > 0 else u[(j + 2) % n] - b
        fan = efix and a < 0 < b
        minus.append(-a * a / 2 if fan else min(s, 0) * d)
        plus.append(b * b / 2 if fan else max(s, 0) * d)
        flux.append(abs(s) * (1 - nu * abs(s)) / 2 * phi(up / d) * d if d else Fr(0))
    return [u[i] - nu * (plus[i - 1] + minus[i]) - nu * (flux[i] - flux[i - 1]) for i in range(n)]


def vendored(u, nu, number, efix) -> list:
    """One periodic step of the vendored PyClaw code: three copies of the cells side by side, the middle one read."""
    if str(HERE.parents[1]) not in sys.path:
        sys.path.insert(0, str(HERE.parents[1]))
    from physverify.solvers.order2 import exact_step
    copies = -(-3 // len(u))                            # at least three cells on each side
    return exact_step(list(u) * (2 * copies + 1), nu, number, efix)[copies * len(u):(copies + 1) * len(u)]


def fails(u, v) -> tuple:
    """(some cell left the range of its three old cells, the total variation rose)."""
    return not X.in_range(u, v), X.tv(v) > X.tv(u)


# -------------------------------------------------------------------------------------------- entropy fix off

def step_against_pyclaw(samples=60, seed=41) -> int:
    """`step` with entries 7 and 8 equals the vendored step on random data, both signs, fix off and on."""
    rng, negative = random.Random(seed), 0
    for _ in range(samples):
        u, nu = X.sample(rng, Fr(rng.randint(1, 20), 20)), Fr(1)
        for number, phi in UNCUT.items():
            for efix in (False, True):
                v = vendored(u, nu, number, efix)
                assert v == step(u, nu, phi, efix), (u, number, efix)
                negative += v != X.step(u, nu, phi, efix)       # phi at r <= 0 mattered
    assert negative > samples // 10, negative
    return negative


def three_cells(lams=LAMS) -> list:
    """[-lam, lam, 0] / nu -> [-lam - e, lam + e, 0] / nu, e = lam^2 (2 - lam) phi(-2)/8: rows (entry, lam, e)."""
    assert (entry7(Fr(-2)), entry8(Fr(-2))) == (Fr(2, 5), Fr(1))
    rows = []
    for number, phi in UNCUT.items():
        for lam in lams:
            e = lam ** 2 * (2 - lam) * phi(Fr(-2)) / 8
            for nu in (Fr(1), Fr(3, 7)):
                u = [-lam / nu, lam / nu, Fr(0)]
                v = vendored(u, nu, number, False)
                assert v == [(-lam - e) / nu, (lam + e) / nu, 0], (number, lam, nu, v)
                assert fails(u, v) == (True, True) and X.tv(v) - X.tv(u) == 4 * e / nu
            rows.append((number, lam, e))
    return rows


def five(lam, r0) -> list:
    """`uncutData` of Uncut.lean at nu = 1: [-lam, -lam, lam, b, b] with b = lam + 2 lam/r0, r0 < -1."""
    b = lam + 2 * lam / r0
    return [-lam, -lam, lam, b, b]


def weight(lam, r0) -> Fr:
    """What phi(r0) is multiplied by in the rise of the third cell."""
    q = 1 + 1 / r0
    return lam ** 2 * q * (1 - lam * q) / -r0


def five_cells(samples=3000, seed=42) -> int:
    """phi random at every ratio that occurs, positive at r0: cell 2 stays -lam, cell 3 gains weight * phi(r0)."""
    rng = random.Random(seed)
    for _ in range(samples):
        r0, lam = -1 - Fr(rng.randint(1, 60), rng.choice((7, 20, 400))), Fr(rng.randint(1, 100), 100)
        values = {r0: Fr(rng.randint(1, 40), 20)}

        def phi(r):
            return values.setdefault(r, Fr(rng.randint(-60, 60), 20))

        u = five(lam, r0)
        v = step(u, Fr(1), phi, False)
        assert v[1] == -lam and v[2] == lam + weight(lam, r0) * values[r0] > lam
        assert fails(u, v) == (True, True)
    return samples


TABLE_LAMS = (Fr(1, 100), Fr(1, 2), Fr(7, 8), Fr(1))
TABLE_RATIOS = (Fr(-2), Fr(-3, 2), Fr(-6, 5))


def table() -> dict:
    """{entry: [(r0, lam, phi at the ratio r0, phi at the ratio 0, range fails, TV rises) or (r0, lam, error)]}, entries
    0 to 24. Both values of phi are read off the vendored step, from cells 3 and 1 (the jump b -> -lam meets a flat piece,
    so its ratio is 0). They may depend on the local Courant number, and for entries 17, 18, 21 to 23 on the whole row."""
    out = {}
    for number in range(25):
        rows = out[number] = []
        for r0 in TABLE_RATIOS:
            for lam in TABLE_LAMS:
                u = five(lam, r0)
                try:
                    v = vendored(u, Fr(1), number, False)
                except (AttributeError, TypeError, ValueError, ZeroDivisionError) as err:
                    rows.append((r0, lam, f"{type(err).__name__}: {err}"))
                    continue
                c = (lam - u[4]) / 2
                rows.append((r0, lam, (v[2] - lam) / weight(lam, r0), -2 * (v[0] + lam) / (c * (1 - c) * (u[4] + lam)),
                             *fails(u, v)))
    return out


def summary(rows) -> str:
    """"fails" / "no failure on these data" / "NOT CHECKED" for the rows of one entry, with the counts."""
    ran = [row for row in rows if len(row) == 6]
    broken = [row for row in ran if row[4] or row[5]]
    if not ran:
        return "NOT CHECKED"
    text = f"fails in {len(broken)} of {len(ran)}" if broken else f"no failure in {len(ran)}"
    return text + (f", {len(rows) - len(ran)} did not run" if len(ran) < len(rows) else "")


def positive_at_zero(entries=(0, 6, 10, 24), lams=LAMS) -> dict:
    """[lam, lam, 0], all cells >= 0, so the fix never acts: cell 2 becomes lam + (lam/2)(1 - lam/2) phi(0) lam/2, which
    is above lam at every Courant number if phi(0) > 0. {entry: the smallest rise over lam^2}."""
    out = {}
    for number in entries:
        ups = []
        for lam in lams:
            u = [lam, lam, Fr(0)]
            for efix in (False, True):
                v = vendored(u, Fr(1), number, efix)
                phi0 = {6: Fr(1, 2), 10: 1 - (1 + lam / 2) / 3}.get(number, 1)
                assert v[1] - lam == lam ** 2 * (2 - lam) * phi0 / 8 > 0 and fails(u, v)[0], (number, lam, efix)
            ups.append((v[1] - lam) / lam ** 2)
        out[number] = min(ups)
    return out


# --------------------------------------------------------------------------------------------- entropy fix on

def step_np(u, efix=True):
    """`step` with entry 7 in floats, nu = 1, on rows of periodic data."""
    right = np.roll(u, -1, -1)
    d, s = right - u, (right + u) / 2
    r = np.divide(np.where(s > 0, np.roll(d, 1, -1), np.roll(d, -1, -1)), d, out=np.zeros_like(d), where=d != 0)
    minus, plus = np.minimum(s, 0) * d, np.maximum(s, 0) * d
    if efix:
        fan = (u < 0) & (right > 0)
        minus, plus = np.where(fan, -u * u / 2, minus), np.where(fan, right * right / 2, plus)
    with np.errstate(over="ignore", invalid="ignore"):
        phi = np.where(np.abs(r) < 1e100, (r * r + r) / (1 + r * r), 1.0)
    flux = np.abs(s) * (1 - np.abs(s)) / 2 * phi * d
    return u - np.roll(plus, 1, -1) - minus - flux + np.roll(flux, 1, -1)


def scores(u):
    """Per row: the largest excess over the range of the three old cells, and the rise of the TV."""
    v, left, right = step_np(u), np.roll(u, 1, -1), np.roll(u, -1, -1)
    top, low = np.maximum(np.maximum(left, u), right), np.minimum(np.minimum(left, u), right)
    return np.maximum(v - top, low - v).max(-1), F.tv_np(v) - F.tv_np(u)


SEARCH_LAMS = tuple(Fr(k, 200) for k in (2, 10, 50, 60, 100, 120, 160, 172, 173, 174, 175, 180, 200))


def search_with_fix(lams=SEARCH_LAMS, samples=30000, climbs=400, rounds=400, seed=43) -> list:
    """SEARCHED: entry 7, fix on, nu = 1, max|u| = lam. Per lam `samples` random rows of 5, 6 and 7 cells each, then
    hill climbs from the best of them, for the range and for the TV. Floats; a failure counts only if the vendored step
    confirms it in fractions. Rows (lam, range: data or None, TV: data or None)."""
    rng, out = np.random.default_rng(seed), []
    for lam in lams:
        found, top = [None, None], float(lam)
        for n in (5, 6, 7):
            u = rng.uniform(-1, 1, (samples, n))
            u[::4] = np.abs(u[::4])
            u[1::4] = np.round(u[1::4] * 4) / 4                         # equal cells, zeros, speeds 0
            u[2::4] = np.sort(np.abs(u[2::4]), -1)[:, ::-1] ** 0.2      # slowly falling, positive
            u *= top / np.maximum(np.abs(u).max(-1, keepdims=True), 1e-9)
            for which in (0, 1):
                got = scores(u)[which]
                pick = np.argsort(got)[-climbs:]
                w, best, size = u[pick].copy(), got[pick], np.full(climbs, 0.2)
                rows = np.arange(climbs)
                for _ in range(rounds):
                    t = w.copy()
                    t[rows, rng.integers(0, n, climbs)] += rng.normal(0, 1, climbs) * size * top
                    t = np.clip(t, -top, top)
                    new = scores(t)[which]
                    keep = new > best
                    size = np.where(keep, np.minimum(size * 1.5, 0.5), np.maximum(size * 0.98, 1e-4))
                    w[keep], best[keep] = t[keep], new[keep]
                k = int(best.argmax())
                if best[k] > 1e-12 and found[which] is None:
                    exact = [max(-lam, min(lam, Fr(round(float(x) * 10**9), 10**9))) for x in w[k]]
                    v = vendored(exact, Fr(1), 7, True)
                    assert v == step(exact, Fr(1), entry7, True)
                    if fails(exact, v)[which]:
                        found[which] = exact
        out.append((lam, *found))
    return out


# Found by `search_with_fix` at 87/100 and rounded: every cell is >= 0, so the fix never acts.
RANGE_AT_87 = [Fr(k, 10000) for k in (3604, 8636, 8700, 8563, 1561)]
TV_AT_87 = [Fr(k, 10000) for k in (8688, 8700, 8668, 0, 0)]


def below_seven_eighths() -> tuple:
    """Entry 7, fix off and on, at lam = 87/100 < 7/8: (how far the range is left, by how much the TV rises). The same
    formula cut at r <= 0 is safe up to 7/8."""
    for efix in (False, True):
        v, w = vendored(RANGE_AT_87, Fr(1), 7, efix), vendored(TV_AT_87, Fr(1), 7, efix)
        assert fails(RANGE_AT_87, v)[0] and fails(TV_AT_87, w)[1], efix
        for u in (RANGE_AT_87, TV_AT_87):
            assert max(u) == Fr(87, 100) and fails(u, X.step(u, Fr(1), entry7, efix)) == (False, False)
    n = len(v)
    out = max(max(v[i] - max(t), min(t) - v[i]) for i in range(n)
              for t in [(RANGE_AT_87[i - 1], RANGE_AT_87[i], RANGE_AT_87[(i + 1) % n])])
    return out, X.tv(w) - X.tv(TV_AT_87)


def above_seven_eighths() -> list:
    """`failData` of ClassLimitFull.lean (all cells positive, so the fix never acts) with entry 7 and a small ratio r:
    the range fails at 7/8 + d, fix off and on. Rows (d, third cell - largest old cell)."""
    rows = []
    for d in (Fr(1, 10**6), Fr(1, 1000), Fr(1, 40)):
        lam = Fr(7, 8) + d
        u = F.fail_data(lam, d, Fr(1, 2))
        assert min(u) > 0 and max(u) == lam
        for efix in (False, True):
            v = vendored(u, Fr(1), 7, efix)
            assert v[2] > lam and fails(u, v)[0], (d, efix)
        rows.append((d, v[2] - lam))
    return rows


def main(which) -> None:
    if "three" in which:
        print(f"own step = vendored step, entries 7 and 8; phi at r <= 0 mattered in {step_against_pyclaw()} of 240")
        for number, lam, e in three_cells():
            print(f"three cells, entry {number}, lam = {lam}: e = {e}, range and TV fail")
    if "five" in which:
        print(f"five cells, phi random away from r0: range and TV fail in all {five_cells()}")
    if "table" in which:
        for number, rows in table().items():
            ran = [row for row in rows if len(row) == 6]
            if not ran:
                print(f"entry {number}: NOT CHECKED, {rows[0][2]}")
                continue
            values = [f"{r0}: " + ", ".join(f"{float(row[2]):.4g}" for row in ran if row[0] == r0) for r0 in TABLE_RATIOS]
            values.append("0: " + ", ".join(sorted({f"{float(row[3]):.4g}" for row in ran})))
            print(f"entry {number}: {summary(rows)}; phi at " + "; ".join(values))
        for number, up in positive_at_zero().items():
            print(f"[lam, lam, 0], entry {number}, fix off and on: range fails, smallest rise / lam^2 {float(up):.4g}")
    if "fix" in which:
        for d, up in above_seven_eighths():
            print(f"entry 7, fix off and on, lam = 7/8 + {d}: third cell {float(up):.3e} above the largest")
        out, rise = below_seven_eighths()
        print(f"entry 7, fix off and on, lam = 87/100: range left by {float(out):.3e}, TV rises by {float(rise):.3e}")
        for lam, broken, rise in search_with_fix():
            print(f"SEARCHED, entry 7, fix on, lam = {lam}: range "
                  + (f"FAILS at {[round(float(x), 4) for x in broken]}" if broken else "not left") + ", TV "
                  + (f"RISES at {[round(float(x), 4) for x in rise]}" if rise else "does not rise"))


if __name__ == "__main__":
    main(sys.argv[1:] or ("three", "five", "table", "fix"))
