# Sharp local Rusanov CFL cutoff at bounded rational height

**Height 3 is the first height at which the paper bound can fail.**
For every natural `H`, [`paper_min_height_iff`](Height.lean) proves

```text
(∃ xs : List ℚ, HeightBound xs H ∧ ¬ HoldsOn Paper.spec xs) ↔ 3 ≤ H.
```

`HeightBound xs H` requires each state magnitude to have a representation
`p/q` with natural `0 ≤ p ≤ H` and `1 ≤ q ≤ H`. Fractions need not be
reduced. Signs, order and repetitions are unrestricted. Height counts
neither bits nor entries in an [encoding prefix](../rational-search/Search.lean).
It imposes no uniform mesh on the states.

[`HoldsOn`](../rational-levels/Levels.lean) fixes the state list and quantifies
over every positive real step ratio and every ordered pair of listed triples
satisfying both box conditions. [`Paper.spec`](../Checker.lean) uses the local
Rusanov flux with CFL bound `c = 1/2`.

## Heights 1 and 2

At height 1 the denominator is 1. The [uniform grid results](../rational-spacing/Spacing.lean)
with `n = h = 1` give safety for `c ≤ 1` and necessity when `0, 1` occur.
`local_levelOptimum_height_one` gives optimum `1` on `[−1, 0, 1]`.

At height 2, taking `p ∈ {0, 1, 2}` and `q ∈ {1, 2}` gives magnitudes
`0, 1/2, 1, 2`. The smaller of any two distinct magnitudes is at most
half the larger. The spacing bound gives safety for `c ≤ 1/(1 + 2·(1/2)) = 1/2`,
including equality. The cutoff is sharp whenever `−1/2, 1/2, 1` occur.
`local_levelOptimum_height_two` gives optimum `1/2` on the full list
`[−2, −1, −1/2, 0, 1/2, 1, 2]`.

By `HeightBound.mono`, height 2 safety covers every lower height, including 0.
At height 3 the triple `[−1/2, 1/2, 2/3]` has cutoff `2/5 < 1/2` by
`local_height_iff` with `n = 2`. The same triple witnesses failure for every
larger height bound. Other lists can remain safe.

## Heights H = n + 1 with n ≥ 2

For every list of height at most `n + 1`, `local_height_safe` proves order
preservation at every rational bound `c ≤ n² / (3n² − 2)`.

Set `x = (n−1)/n` and `y = n/(n+1)`. On any height-bounded list containing
`−x, x, y`, `local_height_iff` makes the inequality necessary as well.
`local_levelOptimum_height` identifies the [optimizer](../rational-optimum/Optimum.lean)
result as `some (n² / (3n² − 2), w)` for some witness `w`. By `height_three`,
the list `[−x, x, y]` itself meets the bound. Thus the sharp cutoffs for
heights 3, 4 and 5 are respectively `2/5`, `9/25` and `8/23`.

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
in order, including the original 70 axiom reports and seven evaluations.
The ten new reports use only `propext`, `Classical.choice` and `Quot.sound`.
Three new evaluations check the full height-2 optimum and two
[`searchQuadratic`](../rational-quadratic/Quadratic.lean) results. Checking
the returned witness gives `some true` on the height-3 triple. The full
height-2 list gives `none`.
