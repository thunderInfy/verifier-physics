# Sharp local Rusanov CFL cutoff at bounded rational height

Let `H = n + 1` with natural `n ≥ 2`. A list of rational states satisfies
[`HeightBound xs H`](Height.lean) when every magnitude has a representation
`p/q` with natural `0 ≤ p ≤ H` and `1 ≤ q ≤ H`. Fractions need not be
reduced. Signs, order and repetitions are unrestricted.

For every such list, `local_height_safe` proves order preservation for the
[local Rusanov flux](../Checker.lean) at every rational bound

```text
c ≤ n² / (3n² − 2).
```

[`HoldsOn`](../rational-levels/Levels.lean) fixes the physical state levels
and quantifies over every positive real step ratio and every ordered pair
of listed triples satisfying both box conditions. Height bounds the numerator
and denominator of each magnitude. A [Lean encoding prefix](../rational-search/Search.lean)
instead takes the first codes in an enumeration and decodes them.

Set `x = (n−1)/n` and `y = n/(n+1)`. On any height-bounded list containing
`−x, x, y`, `local_height_iff` makes the inequality necessary as well.
`local_levelOptimum_height` identifies the [optimizer](../rational-optimum/Optimum.lean)
result as `some (n² / (3n² − 2), w)` for some witness `w`. By `height_three`,
the list `[−x, x, y]` itself meets the bound. Thus the sharp cutoffs for
heights 3, 4 and 5 are respectively `2/5`, `9/25` and `8/23`.
Height 2 is excluded.

## Proof

For two listed magnitudes `p/q < r/s`, put `A = ps` and `B = rq`.
Their ratio is `A/B`. If `B ≤ n²`, then `A + 1 ≤ B` gives
`A n² + B ≤ (A + 1)n² ≤ B n²`.

Above `n²`, a product must have one factor `n+1`. The other is at least
`n`, since `(n+1)(n−1) < n²`. Thus `B = n(n+1)` forces `A ≤ n²`, and
`B = (n+1)²` forces `A ≤ n(n+1)`. In either case
`A/B ≤ n/(n+1) ≤ 1 − 1/n²` by `n+1 ≤ n²`.

This proves `height_magnitudeGap`. By `height_ratio`, we have
`0 < x < y` and `x/y = 1 − 1/n²`, so the ratio is attained.
The [spacing theorems](../rational-spacing/Spacing.lean) give safety up to
`1/(1 + 2x/y) = n²/(3n² − 2)` and sharpness when all three states occur.

## Offline replay

Set `LEAN_PATH` to the absolute library directories of the
[pinned](../../../lean/lean-toolchain) prebuilt packages, separated by colons.
From the repository root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-height/replay.py
```

[The replay](replay.py) appends `Height.lean` to the
[spacing module](../rational-spacing/replay.py) and runs
`lean -j1 -DwarningAsError=true --stdin`. It checks the entire transcript
in order, including all 64 inherited axiom reports, six new reports using
only `propext`, `Classical.choice` and `Quot.sound`, six inherited evaluations
and `some (2 / 5)` for the full height-3 list of 15 states.
