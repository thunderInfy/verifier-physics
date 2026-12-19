# Near-center order from 214 bits

[CenterNear.lean](CenterNear.lean) proves `NumSpec.Edge.center214_near` for
the [local flux](../Checker.lean). Fix two neighbors `a,c` and increase the
center from `s` to `t`. Write `J(b) = center214J p r a b c` for the
[rounded correction](../rational-center-bounds/CenterBounds.lean).
The theorem bounds its increase by the center increment.

```text
B = max(|s|, |t|)         M = max(B, |a|, |c|)
J(t) − J(s) ≤ t − s
```

The hypotheses are `p ≥ 214`, `s < t`, `r > 0`, `r M ≤ 1/3`, `M/2 < B`
and `s + t ≥ 0`. Each of the four rational states satisfies
[`MarginState`](../rational-verdict-margins/VerdictMargins.lean).
Its reduced denominator is a power of two, and both that denominator and
the absolute reduced numerator are strictly below `10^32`. The step `r`
can be any rational satisfying the step and box inequalities.
[Operation rounding](../rational-operation-rounding/OperationRounding.lean)
uses binary nearest with ties to even and unbounded exponents.

Equivalently, `s − J(s) ≤ t − J(t)` before rounding the final subtraction.
This specialization leaves the opposite orientation, the far case and
their combination to separate arguments.

## Proof

Let `F(x,y)` be the exact flux, `Δ(b) = F(b,c) − F(a,b)` and
`L = 3 M (t − s) − (Δ(t) − Δ(s))`. If `40 · 2⁻²¹⁴ M² ≤ L`,
`center214_large_gap` proves the result directly. For the strict
complement, [`center214_localize`](../rational-center-geometry/CenterGeometry.lean)
gives `M = t > 0`, `s > 0.99 t`, `a,c < −0.99 t`,
`|a|, |c| ≤ s`, `2(t − s)² ≤ L` and `t − s < t/10^28`.

1. At both centers each input to each flux has magnitude between
   `0.9 t` and `t`.
   [`flux214_exact`](../rational-flux-grid/FluxGrid.lean) identifies each
   [pre-flux](../rational-verdict-errors/VerdictErrors.lean) with the
   exact flux on the original inputs. Thus `centerNear_exact` rewrites
   `J` as `center214GridStep`, which rounds each exact flux, the flux
   difference and the product with the step.
2. In `centerNear_grid` take the maximum `k` of the four denominator
   exponents. With `d = 2^k`, `margin_grid` gives four integers after
   multiplication by `d`. For a state `x` attaining this denominator,
   `0.99 d t ≤ d |x| < 10^32`, so `d t ≤ 1.02 · 10^32`.
   In `centerNear_lower` the positive integer `d(t − s)` is at least
   one and strictly below `d t/10^28`. Hence `10^28 < d t`.
3. Replace the step by `r/d`. The box product stays fixed.
   [`localFlux_rescale`](../rational-rescaling/Rescaling.lean) factors
   `d²` out of each flux by scaling the maximum speed and the jump by
   `d`. Both sides of the slack inequality scale by `d²`.
   [`RN_mul_zpow`](../rational-round-binade/RoundBinade.lean) commutes
   with multiplication by `d` and hence by `d²`. In `centerNear_scale`
   the rounded flux difference scales by `d²`, so the correction with
   step `r/d` scales by `d`.
4. Apply [`center214_integer`](../rational-center-integer/CenterInteger.lean)
   with `RN_abs_pow` and `RN_binade_gap_105`. Cancel `d > 0`.
   This argument requires no compactness of the scaled integers.

## Controls

[replay.py](replay.py) uses Python `Fraction`, the
[exact flux](../rational-output-family/replay.py) and an independent
[rounding trace](../rational-operation-rounding/replay.py) that finds
binades by repeated scaling. At both centers it computes the full
operation-rounded update on the original and scaled inputs, including the
last subtraction. It also computes the grid correction directly from exact
fluxes. Lean checks the pre-fluxes, rounded fluxes, exact and rounded
differences, correction, scaled exact difference, grid correction and
both updates against the rational values. It checks the gap, branch
decision and both order inequalities. These examples supply no premises.

At each of 214, 215 and 233 bits the controls use `d = 1, 2^47, 2^106`.
Equal neighbors at `−s` attain `L = 2(t − s)²` at `r = 1/(3t)`.
Moving one neighbor inward by one grid unit tests asymmetric slack
with `r = 1/(10^60 + 3)`. Further cases cover the integer cutoff
`d t = 7 · 10^31` and its successor, offsets 26 and 27 on opposite
sides of the large-gap threshold, and a large gap with `s < 0 < t < M`.
At the largest denominator the scaled upper center reaches `10^32`.

## Offline replay and trust

From the repository root set `LEAN_PACKAGES` to the absolute prebuilt
package directory for the [pinned toolchain](../../../lean/lean-toolchain).
With a local package tree run

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-center-near/replay.py
```

The driver extends [bounds](../rational-center-bounds/replay.py) once.
`stage()` returns just the added source and expected stdout as bytes.
`REPORTS` and `CASES` support the inherited
[`checked_stage`](../rational-shared-precision/replay.py). Assembly
preserves the shared private lemmas. The driver pins both streams and
[checks counts and duplicates](../rational-outcomes/replay.py).
The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 1,800-second timeout.
It requires exit zero, exact stdout and empty stderr. The theorem and
all four private helpers must report exactly `propext`, `Classical.choice`
and `Quot.sound`. The proof trusts the Lean kernel and pinned libraries.
Replay also relies on local files, Python and process transport.

| Part | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Bounds | 894 | 917 | 1,326,786 | 97,063 |
| Near | 5 | 30 | 108,034 | 674 |
| Combined | 899 | 947 | 1,434,820 | 97,737 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Bounds | `9a538c36e8b17b19945712c6926f210110802ad26e3859ba7d8864fcfd93c522` | `7d6081e1c8ebdcb4e1feddb61fb401d9ac6f7d547d8d94c1aabe70903e2f00af` |
| Near | `8c8456075794d4517aae752b7f7bc00431abcfff3e1b530f8f63627f7d7d0765` | `482fc6afcb701d979e077f7915420d03b429b6181ffd4bb4cb84f364672adc47` |
| Combined | `30baa5d81248f056169de7840ba428a13b1bb8dbf60cac40c783daabcd2d7828` | `49294e3170eb144b39d78d5db7c1c695d2619ab261a507edcd08b4482bca1dfc` |
