# First local Rusanov failure through 64 slots

[NumSpec.Edge.localTable](Table.lean) takes any rational `c` and returns
`some (N, k)` at the first cut strictly below `c`, without searching the
[decoded slots](../rational-search/Search.lean). Each interval is open at
the lower cut and closed at the previous cut. For example, `c = 1/2`
skips depth 9 and gives `some (12, 31)`.

| Lower cut < c | c ≤ upper cut | First depth N | Accepted calls k |
| ---: | ---: | ---: | ---: |
| 1 | unbounded | 4 | 1 |
| 2/3 | 1 | 6 | 3 |
| 1/2 | 2/3 | 9 | 13 |
| 3/7 | 1/2 | 12 | 31 |
| 2/5 | 3/7 | 16 | 57 |
| 5/13 | 2/5 | 28 | 183 |
| 3/8 | 5/13 | 29 | 211 |
| 9/25 | 3/8 | 35 | 343 |
| 5/14 | 9/25 | 48 | 651 |
| 15/43 | 5/14 | 55 | 931 |
| 8/23 | 15/43 | 62 | 1191 |

`localTable_spec` combines [safety at depth N − 1](../rational-table-safe/TableSafe.lean)
with [failure at N](../rational-table-fail/TableFail.lean). Every earlier
prefix lies in the safe one. `localTable_none_iff` gives `none` exactly
when `c ≤ 8/23`. This certifies [finite safety through 64 slots](../rational-cap/Cap.lean)
only.

`localTable_iff` characterizes each returned pair by least failure at
`N ≤ 64` and `k = 1 + d * (d - 1)`, where `d` counts distinct states in
`levels (N - 1)`. The kernel checks these counts and `k ≤ 1191`.
The formula counts [checker calls on acceptance](../rational-replay-bound/ReplayBound.lean)
only. It makes no claim about rejection costs or runtime.

## Offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory
containing the [prebuilt packages](../../../lean/lake-manifest.json)
for the [pinned Lean](../../../lean/lean-toolchain).

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-table/replay.py
```

[Replay](replay.py) checks both copies of the [shared prefix](../rational-files/replay.py)
and expected output, then runs `lean -j1 -DwarningAsError=true --stdin` once.
It retains 62 kernel examples and checks 411 axiom reports and 212 evaluations,
including every cut, `2` and `1/3`.
