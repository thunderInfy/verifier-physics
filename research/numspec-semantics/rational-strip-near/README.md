# Near-center order at the compact CFL limit

[StripNear.lean](StripNear.lean) proves `NumSpec.Edge.strip214_near`
**conditional on the integer comparison** supplied as its `grid` argument.
Set `N = 10^32`, `C = N/(3N−2)`, `B = max(|s|, |t|)` and
`M = max(B, |a|, |c|)`. At every precision `p ≥ 214`, for any positive
rational step `r`, the conclusion is

```text
center214J p r a t c − center214J p r a s c ≤ t−s
```

The four states satisfy [MarginState](../rational-verdict-margins/VerdictMargins.lean).
Each reduced denominator is a power of two, and both it and the absolute
reduced numerator are strictly below `N`. The remaining hypotheses are
`s < t`, `r M ≤ C`, `M/2 < B` and `0 ≤ s+t`. This compares the rounded
corrections with fixed neighbors `a,c`. The
[rounded safety proof](../rational-strip-upper/README.md#proof)
supplies `grid` using [`strip214_integer`](../rational-strip-integer/StripInteger.lean)
and [`strip214_quarters`](../rational-strip-quarters/StripQuarters.lean).

## Proof

Write `h = t−s`, `u = 2⁻²¹⁴` and let `Δ(b)` denote the exact flux difference
`center214Delta a b c`. The margin is `L = 3 M h − (Δ(t)−Δ(s))`.
Apply `margin_neighbor` to each neighbor and combine the two estimates
using [center214_change](../rational-center-geometry/CenterGeometry.lean).
Since `s+t ≥ 0` and `M ≥ t`, this gives `L ≥ h (M−(s+t)/2) ≥ h²/2`.

* **Large margin**. For `L ≥ 100 u M²`, expand the nonnegative square
  `(h/2−2M/N)²`. Then `2 M h/N ≤ h²/4 + 4 M²/N² ≤ L/2 + 11 u M²`.
  Thus `L−2 M h/N ≥ 39 u M²`. After multiplication by `r` this covers
  the two [center214_error](../rational-center-bounds/CenterBounds.lean)
  estimates totaling `36 r u M²`. The step bound gives
  `r (3 M h−2 M h/N) ≤ h`. This branch uses no integer comparison.
* **Small margin**. For `L < 100 u M²`, use `100 u ≤ 10⁻⁶²` and
  `M < 2 B ≤ 2 N h` from compact spacing. They give
  `L < M²/10^62` and `L < M h/10^29`. The midpoint bound forces
  `s > 0.99 M` and `h < M/10^28`. Each neighbor contributes a
  nonnegative deficit to their sum `2 L`. Applying `center214_neighbor`
  to each shows `a,c < −0.99 M` and `|a|, |c| ≤ s`, hence `M = t`.

In the second branch the [near-center helpers](../rational-center-near/CenterNear.lean)
use [exact pre-flux arithmetic](../rational-flux-grid/FluxGrid.lean)
to identify both corrections with
[center214GridStep](../rational-center-integer/CenterInteger.lean).
Multiplying the states by the largest reduced denominator `d` makes all
four integral. Compactness gives `d t ≤ 1.02 N` and the positive integer
gap `d h ≥ 1` gives `10^28 < d t`. Multiplying `t ≤ B ≤ N h` by `d` gives
the required spacing `d t ≤ N (d t−d s)`, including equality.
The step changes to `r/d`, preserving its product with the upper center.
Apply `grid` at these arguments. [Power-of-two scaling](../rational-round-binade/RoundBinade.lean)
multiplies each correction by `d`, so cancellation proves the result.

## Controls

[replay.py](replay.py) computes the [exact update](../rational-output-family/replay.py)
and [operation trace](../rational-operation-rounding/replay.py) independently
of Lean using Python `Fraction`. Lean checks both exact differences and
updates, both rounded faces at each center, their rounded difference,
the correction and the final rounded update. Each evaluation checks the
branch, exact order, correction inequality and rounded order. The large
branch checks the reserve and the small branch checks scaled spacing,
correction scaling and grid order.

The 24 cases pair each precision in `214, 215, 239` with both
`r M = 1/3 + (5/13)(C−1/3)` and `r M = C`. Each pair exercises four inputs.

* With `t = N/2`, `s = (N−1)/2` and `a = c = −s`, scaling by two gives
  `d t = N` and `d h = 1`.
* With `t = N−1`, `s = N−2` and `c = −s`, changing `a` from `−s+71`
  to `−s+72` moves `L` from `37.5` to `38`, across the cutoff.
* The case `(a,s,t,c) = (−7,−4,4,2)` has zero center sum and `B < M`.

These evaluations supply no proof premises. The
[rounding model](../rational-operation-rounding/OperationRounding.lean)
uses binary nearest rounding with ties to even and unbounded exponents.

## Pinned offline replay

From the repository root, point `LEAN_PACKAGES` at an absolute prebuilt
package directory for the [pinned toolchain](../../../lean/lean-toolchain).
For a local package tree run

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-strip-near/replay.py
```

`replay()` calls [the verdict replay](../rational-verdict-sharp/replay.py)
once and appends only `stage()`, keeping the private helpers accessible in
one Lean module. The standalone suffix consists of the source, `REPORTS`
and `CASES` in [checked_stage](../rational-shared-precision/replay.py)
order. The driver checks both streams against the sizes and SHA-256
digests below and [rejects duplicate commands](../rational-outcomes/replay.py).

| Part | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Verdict prefix | 922 | 1,052 | 1,681,225 | 100,639 |
| Near suffix | 3 | 24 | 67,903 | 425 |
| Full module | 925 | 1,076 | 1,749,128 | 101,064 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Verdict prefix | `6901b3ee36408be62040dfdbc5b67de66a1d544561058b3575e5ac2669e22239` | `f5e7fe2412f916190de925e0e8712394f3b2e3db45a697a7403efca62cbaa878` |
| Near suffix | `44624097e703d4ced5c0b7930d0c33c3ac2715b46a9c8ea28da889d759aba048` | `47942c276cbdc8e4c6e4b0861537abcd020dab66bede6021d7287b5ae26a5372` |
| Full module | `b4b1aacbd0e6312c1053d82f1248f716fd57f76b92dabdb05d7808d12a213f98` | `bc94b0fc6213f586895dffc2fb33145fd3646543bbc6af5913011e807de35257` |

The inherited [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` through `verify(*replay(), timeout=1800)`.
It requires exit zero, exact stdout and empty stderr. The reports for
`stripNear_large`, `stripNear_budget` and `strip214_near` must list exactly
`propext`, `Classical.choice` and `Quot.sound`. The proof relies on the Lean
kernel and pinned libraries. The replay additionally relies on Python,
the local source files and subprocess transport.
