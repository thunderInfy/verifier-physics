# Ordered neighbor motion at steps five and seven

[Range57Motion.lean](Range57Motion.lean) proves
`NumSpec.Edge.compactDyadic_57_motion` for the exact rational update.
The result is conditional on localization and a cost budget. It makes
no claim about verdicts, precision or a guard interval.

## Statement

Write `B = 2^106`, `k ∈ {5,7}`, `r = k/(8B)`, `R = 16B/(5k)` and
`T = R + 3081006/k`. The centers satisfy `T-2000000 < s < t`.
The four neighbors satisfy `a ≤ A` and `d ≤ D`. Each neighbor and
`s` satisfies `MarginState`, which bounds both the absolute reduced
numerator and the dyadic denominator strictly below `10^32`.

At one endpoint the small neighbor has magnitude below `5/4` and the
far neighbor is below `-T+8000000` with magnitude at most `s`. Use
`b = t` when this holds at the lower endpoint and `b = s` when it holds
at the upper endpoint. Assume the cost
`2(H(A,b,D) - H(a,b,d))/r` is at most `C < 10^12` for that choice.
There is no upper bound or grid condition on `t`, and the opposite
neighbors have no assumed box.

The small values are `X/B` and `(X+n)/B` for integers `X,n` with
`0 ≤ n` and `319n ≤ 100kC`. Both lie in `[-2,2]`. The far values
lie in `[-s,-T+20000000)`. A far right neighbor stays fixed.

## Proof

[Outer monotonicity](../rational-high-geometry/HighGeometry.lean)
bounds the cost of every subinterval on either side by the total
cost. For `-b ≤ p ≤ q ≤ b`, expansion gives
`(q-p)(b+(p+q)/2)` on the left and `(q-p)(b-(p+q)/2)` on the right.

If the small neighbor moved at least half a unit, the half unit next
to the known endpoint would lie in `[-2,2]` and cost at least
`(b-2)/2 > C`. Hence both small values lie in that interval.
The [dyadic scaling lemma](../rational-guard-grid/GuardGrid.lean)
puts them on the grid with spacing `1/B`. Applying the cost bound to
the full displacement gives `n(b-2)/B ≤ C`. The lower center bound
gives `100k(b-2) > 319B` for either step.

When the lower far value is known, a trial of length `12000000`
starting there stays in `[-b,0]`. Its cost on either side is at
least `12000000 × 6000000`, so the upper value is below
`-T+20000000`. When the upper value is known, this already holds.

Both far magnitudes now exceed `T-20000000 > 10^32/4`. A denominator
of four or more would violate the numerator bound. Dyadicity puts
both values and `s` on the half grid. If the lower value were below
`-s`, the known endpoint would be upper and `b = s`. The interval
would contain `[-b-1/2,-b]`, costing `b+1/8` on the left or
`2b+3/8` on the right. This exceeds the budget. The far interval
therefore lies in `[-b,0]`, where any right increase costs at least
`b/2 > C`.

## Controls

[replay.py](replay.py) computes the flux with Python `Fraction` and
checks the two contributions against the interior or exterior
formulas. Lean evaluates the parent flux and update on the same
inputs. The comparisons cover both endpoint choices, individual
costs, the scaled total, the signed update gap, compactness, budget
tests and the proposed witnesses.

Four evaluations use two exact ties, each with both choices of `b`.
Let `j = floor(16MB/(5k))`, `t = (j+5)/M`, `s = t-h/M`,
`a = i/M-s`, `A = a+1/M` and `d = D = X/B`.
In each row `H(A,t,D) = H(a,s,d)`.

| k | M | h | i | X |
| --- | --- | --- | --- | --- |
| 5 | 1 | 5 | 3 | B/2 |
| 7 | 2 | 7 | 2 | -B/4 |

The other 56 evaluations are synthetic. They cover speed ties,
stationary neighbors, a moving far left neighbor, a fixed far right
neighbor, a small displacement of `10^12/B` and a large nondyadic
`t`. Rejections for the selected branch include a budget short by
`1/B`, equality at the strict cap, half-unit trials on the small
side and the far right,
the exterior half step and the `12000000` trial. At five the far
half-step trials also fail the reduced numerator bound. They test
the flux costs even there.

## Offline replay and trust

The [next verdict driver](../rational-next-verdict/replay.py) is
the sole parent. Run from the repository root with the pinned Lean
toolchain and `LEAN_PATH` set to the absolute prebuilt package library
directories separated by the platform path separator.

```sh
flock -x /tmp/numspec-boundary-E-launch.lock uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-57-motion/replay.py
```

The driver calls the parent once, checks command uniqueness and pins
the lengths and SHA-256 digests of both streams at each stage.
`checked_stage` reconstructs the suffix against the cached result.
The [verifier](../rational-diagnosis/replay.py) runs single-threaded
Lean with warnings as errors and a 5400 second timeout. It requires
exit zero, empty stderr and byte-exact stdout. The ten private
declarations and the public theorem report only `propext`,
`Classical.choice` and `Quot.sound`. The evaluations check examples
independently of the proof.

| Stage | Reports | Evaluations | Source bytes | Expected stdout bytes |
| --- | --- | --- | --- | --- |
| Parent | 1486 | 3493 | 6883645 | 171295 |
| Motion suffix | 11 | 60 | 125273 | 1469 |
| Full module | 1497 | 3553 | 7008918 | 172764 |

| Stage | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Parent | `a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a` | `47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a` |
| Motion suffix | `5f3fb05247aab5bb16a981c52b83b4d7284064b73809d9c74047f69803b21dec` | `ae0da821432cbe3f22b4d90adf9dadce9497c4d60c2f0c60c58c62b60b88ffea` |
| Full module | `952428c20d62a4523140853a3f395a73c6c7156d6c5595f6c5303e49007f8b5c` | `94cff01a0efdb50e63d174d39d75c645c015a8bf6370f3e57354f5471fd7bf49` |
