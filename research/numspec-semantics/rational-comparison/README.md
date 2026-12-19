# Least prefix length and minimum state height for local Rusanov

For the same local Rusanov CFL bound `c = 1/3 + δ`, the two exact minima satisfy
**N/h² → 2** as positive rational δ tends to zero.

- [`localLeast c`](../rational-least/Least.lean) returns the shortest prefix
  length N admitting a checked refutation. N counts [decoder slots](../rational-search/Search.lean),
  including repeats.
- [`localMinHeight c`](../rational-minimal/Minimal.lean) returns the least
  failing height h. [Height](../rational-height/Height.lean) bounds both the
  numerator magnitude and the positive denominator of each state. It leaves
  the step ratio unrestricted. By `localHeightWitness_spec`, at most three
  levels suffice for a checked refutation at height h.

At `c = 1/2`, `localLeast_half` gives N = 12 and the
[minimum evaluation](../rational-minimal/replay.py) gives h = 3.
Thus N/h² = 12/9 = 4/3.

## Proof

In [Comparison.lean](Comparison.lean), `localLeast_scaled_tendsto` converts
the [ε estimate](../rational-inverse-rate/InverseRate.lean) to δN → 4/9.
On the same filter of positive rationals approaching zero,
[δh² → 2/9](../rational-height-limit/HeightLimit.lean). Since 2/9 is nonzero,
`localLeast_div_height_sq_tendsto` divides the limits and cancels δ where δ > 0.
For every ε > 0, `localLeast_div_height_sq_eventually` gives actual results
`some N` and `some h` with `|N/h² − 2| < ε` for all sufficiently small
positive rational δ. Neither default zero is used there.

## Offline replay

Set `LEAN_PATH` to the colon-separated absolute library directories of the
[pinned prebuilt packages](../../../lean/lake-manifest.json). From the repository root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-comparison/replay.py
```

The [replay](replay.py) combines [InverseRate](../rational-inverse-rate/replay.py)
and [HeightLimit](../rational-height-limit/replay.py) with each fragment included
once. It requires exactly 145 inherited axiom reports, 38 evaluations and three
comparison axiom reports in that order.
