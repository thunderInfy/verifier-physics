# Local Rusanov bound with separate fraction caps

Let `P, Q ≥ 1` be natural numbers. Suppose each listed magnitude has a
representation `p/q` with natural numbers `p ≤ P` and `1 ≤ q ≤ Q`. Zero,
either sign, repeated levels and unreduced fractions are allowed.

For `p/q < r/s`, the integer cross products satisfy `ps + 1 ≤ rq ≤ PQ`.
Thus `ps + rq/(PQ) ≤ rq`. Dividing by `qs` gives the
[spacing condition](../rational-spacing/Spacing.lean) with `ρ = 1 − 1/(PQ)`,
as proved by [`rectangle_magnitudeGap`](Rectangle.lean).

[`local_rectangle_safe`](Rectangle.lean) applies `local_spacing_safe` to prove
[order preservation](../rational-levels/Levels.lean) for every rational
`c ≤ 1/(1 + 2ρ) = PQ/(3PQ − 2)`, including `c ≤ 0`.
At `P = Q = 1` the bound is 1, matching the
[optimizer](../rational-optimum/Optimum.lean) on `[0, 1]`.
The bound need not be sharp. At `P = Q = 2` it gives `2/5` on `[-1, 1]`,
where the optimizer returns 1.

## Offline replay

Set `LEAN_PATH` to the colon-separated absolute library directories of the
[pinned](../../../lean/lean-toolchain) prebuilt packages. From the repository
root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-rectangle/replay.py
```

[Replay](replay.py) appends the fragment to the
[spacing module](../rational-spacing/replay.py) and checks the exact output
of `lean -j1 -DwarningAsError=true --stdin`. It expects 64 inherited axiom
reports, two new reports listing only `propext`, `Classical.choice` and
`Quot.sound`, six inherited evaluations and the two results above.
