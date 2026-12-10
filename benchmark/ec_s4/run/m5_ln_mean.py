"""EC s4, M5 / N4 last bullet: float64 error of Trixi.jl's ln_mean / inv_ln_mean series branch (finding, ungraded).

Written AFTER the raw run outputs were committed (the helper's text was read then: src/auxiliary/math.jl lines
196-250 of the clone at bf8b8f74d37311527e0cd5a83a212543689bb077). The helper at that commit, for x, y of one type:

    f2 = (x * (x - 2 * y) + y * y) / (x * (x + 2 * y) + y * y)
    f2 < 1.0e-4 ?  (x + y) / @evalpoly(f2, 2, 2/3, 2/5, 2/7)          (ln_mean)
                   @evalpoly(f2, 2, 2/3, 2/5, 2/7) / (x + y)          (inv_ln_mean)
               :  (y - x) / log(y / x)   resp.   log(y / x) / (y - x)

The file is wrapped in `@muladd begin ... end`, so `a * b + c` becomes muladd(a, b, c), and @evalpoly is Horner with
muladd. Whether Julia fuses a muladd into an fma depends on the CPU and compiler, so two transcriptions are measured:
"fused" (every muladd an exact fma, rounded once) and "unfused" (a*b rounded, then + c rounded). On the N4 sample
(y = 1, x in [1 - 2^-6, 1 + 2^-6]) f2 <= ~6.1e-5 < 1e-4, so only the series branch runs (checked below).

The measurement itself is ec_m4.helper_float_error (frozen reader tree): max relative difference to a 200-bit
reference of the exact log mean, 10^4 points, seed 20261210 (READER_RULES H2).

Usage: uv run python benchmark/ec_s4/run/m5_ln_mean.py   (prints JSON; the numbers are in m5.json)
"""
from __future__ import annotations

import json
import random
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[0] / "reader"))
import ec_m4 as M  # noqa: E402  (frozen reader, read-only)

C1, C2, C3 = 2 / 3, 2 / 5, 2 / 7         # convert(Float64, 2 / 3) etc.: Julia's Float64 division, as Python's
EPS_F2 = 1.0e-4


def fma(a: float, b: float, c: float) -> float:
    return float(Fraction(a) * Fraction(b) + Fraction(c))      # exact, then one correct rounding


def unfused(a: float, b: float, c: float) -> float:
    return a * b + c


def _f2(x, y, muladd):
    return muladd(x, x - 2 * y, y * y) / muladd(x, x + 2 * y, y * y)


def _poly(f2, muladd):
    return muladd(f2, muladd(f2, muladd(f2, C3, C2), C1), 2.0)


def make(name: str, muladd):
    def impl(x: float, y: float) -> float:
        f2 = _f2(x, y, muladd)
        if not f2 < EPS_F2:
            raise AssertionError(f"log branch reached at x={x!r}, y={y!r} (f2={f2!r}); not transcribed")
        p = _poly(f2, muladd)
        return (x + y) / p if name == "ln_mean" else p / (x + y)
    return impl


def max_f2(n=10 ** 4, seed=20261210) -> float:
    rng = random.Random(seed)
    return max(_f2(1.0 + (2.0 * rng.random() - 1.0) * 2.0 ** -6, 1.0, unfused) for _ in range(n))


def main() -> dict:
    out = {"source": "src/auxiliary/math.jl:196-250 at bf8b8f74d37311527e0cd5a83a212543689bb077",
           "branch_threshold_f2": EPS_F2, "series": "(x + y) / (2 + 2/3 f2 + 2/5 f2^2 + 2/7 f2^3), f2 = f^2",
           "max_f2_on_sample": max_f2(), "results": {}}
    for name in ("ln_mean", "inv_ln_mean"):
        for label, ma in (("fused", fma), ("unfused", unfused)):
            out["results"][f"{name} {label}"] = M.helper_float_error(make(name, ma), name)
    return out


if __name__ == "__main__":
    print(json.dumps(main(), indent=1))
