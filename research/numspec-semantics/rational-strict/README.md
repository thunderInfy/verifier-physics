# Strict local Rusanov cutoff

[`NumSpec.Edge.local_cutoff_strict`](Strict.lean) applies to any two
componentwise ordered rational triples `u ≤ v`. Write `x ≤ y` for their
centers, `M = m u v` for the largest absolute coordinate, and `k` for the
increase in [flux imbalance](../rational-edge/Edge.lean) under
[`Paper.localFlux`](../Checker.lean). When `k > 0`, the pair's drop threshold
satisfies

```text
1/3 < (y − x) M / k.
```

For `Paper.witness` the threshold is exactly `5/13`. The theorem concerns
one pair at a time and gives no uniform positive gap.

## Where strictness enters

For fixed `q`, factor the flux differences on the three intervals cut at
`±|q|`. The flux is nondecreasing in its first argument. Reflection
`F(p,q) = F(−q,−p)` gives the opposite order in the second. Increasing
either neighbor can only decrease imbalance, so fixing both at their
initial values bounds `k` from above. Thus `k > 0` forces `x < y`.

For each fixed neighbor `z`, put `s(t) = max(|t|, |z|)` and
`g(t) = s(t)(t − z)`. The two increments of `g` sum to twice the
fixed-neighbor imbalance increase. Equal speeds give an increment at most
`M(y − x)`. Otherwise expand using the larger speed times `y − x`. The
remaining term has magnitude `|s(y) − s(x)| |t − z|` at the slower endpoint
`t`. The speed difference is at most `y − x`, and `|t − z| ≤ 2s(t) < 2M`.
Hence each increment is strictly below `3M(y − x)`, as is `k`.

## Offline replay

From the repository root, set `LEAN_PATH` to the colon-separated absolute
library directories of the [pinned](../../../lean/lean-toolchain) prebuilt
packages and run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-strict/replay.py
```

[The replay](replay.py) appends the proof after the
[quadratic search](../rational-quadratic/README.md) and runs
`lean -j1 -DwarningAsError=true --stdin`. It requires the 35 inherited
axiom reports unchanged, followed by the cutoff theorem's report with
only `propext`, `Classical.choice` and `Quot.sound`.
