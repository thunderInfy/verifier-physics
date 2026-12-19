# Scaled error of the local Rusanov prefix optimum

For every natural `B ≥ 36`, [`local_levelOptimum_scaled`](Rate.lean) proves that
`levelOptimum Paper.localFlux (levels B)` returns `some (t, w)`. With
`E = B(t − 1/3)` in real arithmetic and
[`n = windowIndex B`](../rational-window/Window.lean), the
[real prefix bounds](../rational-prefix/Prefix.lean) and
[scalar squeeze](../rational-squeeze/Squeeze.lean) give

```text
1/4 < E < 3       |E − 4/9| < 5/n
```

For real `ε > 0`, choose any natural `m ≥ 2` with `εm > 5`.
Then `B ≥ (2m + 2)²` guarantees `|E − 4/9| < ε`.
[Rate.lean](Rate.lean) proves this bound, the limit with an explicit
optimizer witness, and `Tendsto` to `4/9` with zero assigned to unbounded prefixes.

For rational `c > 1/3` and `B ≥ 36`, `searchQuadratic_local_scaled_budget`
combines the [optimum specification](../rational-optimum/Optimum.lean)
with [search completeness on the levels](../rational-levels/Levels.lean)
and [soundness](../rational-quadratic/Quadratic.lean).

| Condition | Result of `searchQuadratic ⟨Paper.localFlux, c⟩ (levels B)` |
| --- | --- |
| `3 < B(c − 1/3)` | `some w` with `check ⟨Paper.localFlux, c⟩ w = true` |
| `B(c − 1/3) ≤ 1/4` | `none` |

The constants depend on the [rational enumeration](../rational-search/Search.lean).
`B` counts decoded slots. Spatial refinement is outside the result.
[`localBudget δ`](../rational-modulus/Modulus.lean) separately ensures inclusion
of `[-1, 1, 1 + δ]`. These bounds give no minimum budget or runtime estimate.

## Offline replay

Set `LEAN_PATH` to the colon-separated absolute library directories of the
[pinned prebuilt packages](../../../lean/lake-manifest.json). From the repository root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-rate/replay.py
```

[The replay](replay.py) requires exactly 111 ordered axiom reports and 16 evaluations.
It retains the [Prefix transcript](../rational-prefix/replay.py) checks and adds both
[Squeeze reports](../rational-squeeze/replay.py) and five new reports.
