# Strict Rusanov failures through 64 slots

In [TableFail.lean](TableFail.lean), each theorem
`NumSpec.Edge.table_fail_N` rules out `HoldsOn ⟨Paper.localFlux, c⟩ (levels N)`
whenever the rational `c` exceeds the cut. Safety and least depths are separate questions.

| N | Cut | p | q | z |
| ---: | ---: | ---: | ---: | ---: |
| 4 | 1 | -1 | 0 | 0 |
| 6 | 2/3 | -1 | -1/2 | 0 |
| 9 | 1/2 | -1 | -1/2 | 1/2 |
| 12 | 3/7 | -1/2 | -1/3 | 1/3 |
| 16 | 2/5 | -2/3 | -1/2 | 1/2 |
| 28 | 5/13 | -1/4 | -1/5 | 1/5 |
| 29 | 3/8 | -2/5 | -1/3 | 1/3 |
| 35 | 9/25 | -3/4 | -2/3 | 2/3 |
| 48 | 5/14 | -2/3 | -3/5 | 3/5 |
| 55 | 15/43 | -3/7 | -2/5 | 2/5 |
| 62 | 8/23 | -4/5 | -3/4 | 3/4 |

At ratio `r = c / |p|`, change `(z, p, z)` to `(z, q, z)`.
The kernel checks membership, `p < q ≤ 0`, `0 ≤ z ≤ -q` and the cut in each row.
Both centers dominate their neighbors in magnitude, so the secant slope is
`s = |p| + z - q`. The [center change](../rational-three/Three.lean) is
`(q - p) * (1 - r * s)`. It vanishes at `c = |p| / s` and is negative above it.

## Offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory
containing the prebuilt packages for the [pinned Lean](../../../lean/lean-toolchain).

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-table-fail/replay.py
```

[Replay](replay.py) extends the [file checks](../rational-files/replay.py)
and checks 394 ordered axiom reports and 197 evaluations in one Lean run.
The depth 28 witness returns `false` at `5/13` and `true` at `2/5`.
