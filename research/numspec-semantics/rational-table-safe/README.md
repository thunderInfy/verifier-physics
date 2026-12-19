# Safe predecessor prefixes for local Rusanov

[TableSafe.lean](TableSafe.lean) proves `NumSpec.Edge.table_safe_B` for each
prefix length below. The conclusion is [`HoldsOn`](../rational-levels/Levels.lean)
on the first `B` [decoded slots](../rational-search/Search.lean). Every cut is
inclusive. At `B = 3` all entries are zero, so every rational `c` works.

| B | Upper bound on c | ρ | Exceptional magnitude | Signed interval |
| ---: | ---: | ---: | ---: | --- |
| 5 | 1 | 0 | | |
| 8 | 2/3 | 1/4 | 1 | `[-1/2, 0]` |
| 11 | 1/2 | 1/2 | 1/2 | `[-1/3, 0]` |
| 15 | 3/7 | 2/3 | | |
| 27 | 2/5 | 3/4 | 1/4 | `[-1/5, 0]` |
| 28 | 5/13 | 4/5 | | |
| 34 | 3/8 | 5/6 | | |
| 47 | 9/25 | 8/9 | 2/3 | `[-3/5, 1/2]` |
| 54 | 5/14 | 9/10 | | |
| 61 | 15/43 | 14/15 | | |

The kernel checks pairs in each deduplicated prefix. For each magnitude
`|y|`, all states of strictly smaller magnitude lie in `[-ρ|y|, ρ|y|]` or,
at the indicated exception, in the signed interval shown. Either interval
has width at most `2ρ|y|`. Thus [`local_span_safe`](../rational-cap/Cap.lean)
applies for `c ≤ 1/(1 + 2ρ)`. These are sufficient bounds only.

## Offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory
containing the [prebuilt packages](../../../lean/lake-manifest.json)
for the [pinned Lean](../../../lean/lean-toolchain).

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-table-safe/replay.py
```

[Replay](replay.py) extends the [file checks](../rational-files/replay.py)
once and compares the entire output of `lean -j1 -DwarningAsError=true --stdin`.
It retains 62 kernel examples and checks 394 axiom reports and 198 evaluations,
including signed controls at lengths 27 and 47.
