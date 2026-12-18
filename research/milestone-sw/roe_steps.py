"""Finite exact checks for ROE_STEPS.md. Run from the repository root with uv run python."""

import sys
from fractions import Fraction as F
from pathlib import Path

from physverify import schemes
from physverify.expr import intern
from physverify.schemes import replay, systems

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests"))
import sw_corpus as corpus


def check_step(updates, h, m, lam, state_cfl, wave_cfl, expected_h, expected_m):
    """Only rational-root inputs reach either implementation."""
    assert corpus.square_means(h)
    assert 0 < wave_cfl <= state_cfl == lam * corpus.state_speed(h, m) <= F(1, 2)
    got = corpus.step(corpus.SOLVERS["roe"], h, m, lam)
    assert got["cflmax"] == wave_cfl
    state = [{"h": x, "m": y} for x, y in zip(h, m, strict=True)]
    cells = replay.step(updates, state, {"g": F(1), "lam": lam})
    for key, expected in (("h", expected_h), ("m", expected_m)):
        assert [cell[key] for cell in cells] == got[key] == expected, (lam, key, got)
    assert min(got["h"]) > 0
    return got["h"], got["m"]


def check_family(updates, t, outer_root=None):
    assert 0 < t <= F(1, 6)
    v, a = 2 - t, 1 - t
    h, m = [F(1)] * 4, [-v, -v, v, v]
    assert corpus.wet(h, m)
    cfl = t * (1 + v)
    assert cfl < 3 * t
    outer, p = 1 + t * v, a * v
    assert 1 - t * v == a**2 and p - 2 * a**3 == a * t * (3 - 2 * t) > 0
    h, m = check_step(updates, h, m, t, cfl, cfl, [outer, a**2, a**2, outer], [-p, -p, p, p])

    # Three strict compressions, including 3 -> 0. Only the middle jump needs roots.
    u = [y / x for x, y in zip(h, m, strict=True)]
    jumps = [u[(j + 1) % 4] - u[j] for j in range(4)]
    assert max(jumps[0], jumps[2], jumps[3]) < 0
    assert jumps[1] == 2 * v / a > 4 * a
    print(f"t={t}  both CFLs={cfl}  central jump={jumps[1]} > {4 * a}")

    if outer_root is None:
        return
    b = outer_root
    assert b > 1 and b**2 == outer and (a**2 + b**2) / 2 == 1
    assert not corpus.wet(h, m)
    assert v / b > 1 and 1 + v / b > b
    lam = 1 / (2 * (v / a + a))
    wave_cfl = lam * (1 + v / b)

    # At 0 -> 1 both speeds are negative. The momentum fluctuation is the flux jump.
    def flux_m(depth):
        return p**2 / depth + depth**2 / 2

    exterior = p - lam * b * p + lam * (flux_m(a**2) - flux_m(outer))
    interior = p - lam * a * p
    gain = lam * p
    h2, _ = check_step(updates, h, m, lam, F(1, 2), wave_cfl,
                       [outer + gain, a**2 - gain, a**2 - gain, outer + gain],
                       [-exterior, -interior, interior, exterior])
    print(f"  step 2  state CFL=1/2  wave CFL={wave_cfl}  central depth={h2[1]}")


def main():
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    spec = schemes.load(ROOT / "specs/shallow-water/broken-shallow-water-roe-order1.json")
    system = systems.read(spec)
    assert system["state"] == ["h", "m"] and system["domain"] == {"h"} and system["params"] == {"g"}
    updates = dict(zip(system["state"], map(intern, system["update"]), strict=True))
    for t in (F(1, 6), F(1, 30), F(1, 3_000_000)):
        check_family(updates, t)
    # Choose a² + b² = 2 so both steps have only rational roots.
    for n in (13, 401):
        check_family(updates, F(2 * (n + 1), n * n + 1), F(n * n + 2 * n - 1, n * n + 1))
    print("PASS  periodic Roe depths, momenta, CFLs and interface signs")


if __name__ == "__main__":
    main()
