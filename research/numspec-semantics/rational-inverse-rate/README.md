# First successful prefix near the local Rusanov CFL radius

For every real `ε > 0`, [`localLeast_scaled_limit`](InverseRate.lean) gives a real
`η > 0` such that every rational `0 < δ < η` satisfies

```text
localLeast (1/3 + δ) = some N     and     |Nδ − 4/9| < ε
```

Here `N` is the first length at which the [local Rusanov search](../rational-least/Least.lean)
returns a checked refutation. It counts slots in the [pinned decoder](../rational-search/Search.lean).
The result concerns only this enumeration and gives no runtime estimate.

## Finite bound

[`localLeast_scaled_epsilon`](InverseRate.lean) takes any natural `m ≥ 2` with
`5 < (ε/2)m`. Put `L = (2m + 2)²`. If `Lδ ≤ 1/4` and `δ < ε/2`, then
`N > L` and the same error bound holds. These inequalities use real casts of
the natural lengths and rational gap. Taking `η = min(ε/2, 1/(4L))` suffices.

The [scaled search bound](../rational-rate/Rate.lean) guarantees a miss at
`L ≥ 36`. Thus both `N` and `N − 1` meet the threshold for the scaled optimum
estimate with tolerance `ε/2`. By [search completeness](../rational-levels/Levels.lean)
and the [optimum specification](../rational-optimum/Optimum.lean), a prefix
with optimum `t` misses exactly when `1/3 + δ ≤ t`. The hit at `N` and miss at
`N − 1` therefore give

```text
4/9 − ε/2 < N(t_N − 1/3) < Nδ
Nδ ≤ (N − 1)(t_{N−1} − 1/3) + δ < 4/9 + ε
```

Equality at the cutoff is safe. The proof allows consecutive equal optima.

## Offline replay

Set `LEAN_PATH` to the colon-separated absolute library directories of the
[pinned prebuilt packages](../../../lean/lake-manifest.json). From the repository root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-inverse-rate/replay.py
```

[The replay](replay.py) checks the complete Lean transcript in order.
It combines [Least](../rational-least/replay.py) with the additional
[Rate](../rational-rate/replay.py) items for 136 inherited axiom reports
and 24 distinct evaluations, followed by the two new reports.
