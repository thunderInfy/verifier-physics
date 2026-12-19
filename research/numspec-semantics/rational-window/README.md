# Rectangular bounds for rational prefixes

[Window.lean](Window.lean) uses the [encoding lemmas](../rational-encoding/Encoding.lean)
to bound the entries of [`levels B`](../rational-search/Search.lean).
For every `B ≥ 36`, set `n = windowIndex B = Nat.sqrt B / 2 - 1`.
Then `windowIndex_spec` gives `n ≥ 2` and `(2n + 2)² ≤ B < (2n + 4)²`.

* `rectangle_of_mem_levels` expresses every entry's absolute value as
  `p/q` with natural `p ≤ n + 2` and `1 ≤ q ≤ 2n + 3`. This also holds at
  `B = (2n + 4)²`. For example, `levels 64` contains `-4/7`, which fits
  the bounds for `n = 2`. Failed decodes contribute zero, represented by `0/1`.
* `mem_levels_of_rectangle` includes every rational with absolute value
  `p/q` for `p ≤ n` and `1 ≤ q ≤ 2n + 1` as soon as `B ≥ (2n + 2)²`.
  The fraction may be unreduced.

For `x = (n - 1)/(2n - 1)` and `y = n/(2n + 1)` in the rationals,
`window_subset_levels` gives `[-x, x, y] ⊆ levels B` from the lower
budget bound alone when `n ≥ 2`. We have `0 < x < y` and
`x/y = 1 - 1/(n(2n - 1))`. For example, budgets 36 through 63 select
`n = 2`, with states `[-1/3, 1/3, 2/5]` and ratio `5/6`. Budget 64 selects
`n = 3`.

## Offline replay

From the repository root, set `LEAN_PATH` to the colon-separated absolute
library directories of the [pinned packages](../../../lean/lake-manifest.json).
Run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-window/replay.py
```

[replay.py](replay.py) preserves all examples and 16 axiom reports from the
[encoding replay](../rational-encoding/replay.py). It checks the examples
above and the exact axiom reports for all ten new public declarations.
The index uses no axioms. All other reports list exactly `propext`,
`Classical.choice` and `Quot.sound`. Any extra output fails the replay.
