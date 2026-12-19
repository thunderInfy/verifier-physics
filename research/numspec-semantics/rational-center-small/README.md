# First center checks for local Rusanov flux

[CenterSmall.lean](CenterSmall.lean) proves the exact result of
[searchCenter](../rational-center/Center.lean) on four decoded
[prefixes](../rational-search/Search.lean). Counts measure calls to the
[checker](../Checker.lean) only. They give no runtime bound.

| Prefix length | Rational bound | First witness `⟨lam, u, v⟩` | Calls |
| --- | --- | --- | --- |
| 2 | Any `c` | None | 0 |
| 3 | Any `c` | None | 0 |
| 4 | `1 < c` | `⟨c, (-1,-1,-1), (-1,0,-1)⟩` | 1 |
| 8 | `1 < c` | `⟨c, (0,-1,0), (0,-1/2,0)⟩` | 1 |

The two shortest prefixes contain only zeros. At lengths four and eight,
the first numeric steps are `(-1,0)` and `(-1,-1/2)`. After stable magnitude
sorting and [run collapse](../rational-runs/Runs.lean), the lists are
`[-1,0]` and `[-1,1,-1/2,0]`. The first [score maximizers](../rational-pairs/Pairs.lean)
give sums of `1` and `3/4`. Both denominators are one, so the maximal ratio
is `c`. The [strict center test](../rational-scores/Scores.lean) reduces
to `1 < c` and `1/2 < c * (3/4)`, respectively.

## Offline replay

From the repository root, set `LEAN_PATH` to the colon-separated absolute
library directories of the [pinned](../../../lean/lean-toolchain) prebuilt
packages and run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-center-small/replay.py
```

The [replay](replay.py) includes the [center replay](../rational-center/replay.py)
once and requires exactly 86 axiom reports and 34 evaluations. It checks both
witnesses and counts at `c = 2` and `c = 1001/1000`, both zero-call misses
at `c = 2` and the two-call miss at length four when `c = 1`.
