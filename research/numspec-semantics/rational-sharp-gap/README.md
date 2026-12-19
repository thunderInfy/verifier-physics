# When direct Rusanov replay saves one checker call

Suppose the [center-only producer](../rational-center-producer/README.md)
returns `localDirectCenter c = some (N, bs, w)`. For every such return,
[`localDirectCenter_gap_one_iff`](SharpGap.lean) proves

```lean
scheduleCenter c bs = (checkFirstCenter c N w).2 + 1 ↔ 1 < c
```

Discovery counts checker calls on the returned direct trace `bs`.
[Independent replay](../rational-center-validation/README.md) uses only
`c`, `N` and the returned witness `w`.

* For `c > 1`, the [bracket index](../rational-bracket/Bracket.lean) is zero.
  The [four probes](../rational-center-small/README.md) at `[8, 4, 2, 3]`
  cost `[1, 1, 0, 0]` calls. The hit at `N = 4` replaces the first hit
  with `⟨c, (-1,-1,-1), (-1,0,-1)⟩`. Replay checks it once. The predecessor
  has just one distinct value, so it adds no calls.
* For `c ≤ 1`, a successful return implies `c > 1/3` and
  `r = localBracketIndex c ≥ 1`. By the [depth bound](../rational-depth-gap/README.md),
  replay saves at least `k + 2` calls for every natural `k` with `2^k ≤ r + 1`.
  Taking `k = 1` guarantees at least three calls.

Thus replay can never save exactly two calls on a successful direct trace.

## Evaluated returns

The [script](replay.py) evaluates both counts from each actual return.
At `c = 1/3` the guard returns `none`. All three certificates below pass replay.

| c | N | Returned probes | Replay | Discovery | Saved |
| --- | ---: | --- | ---: | ---: | ---: |
| 999/1000 | 6 | `[20, 12, 8, 6, 5]` | 3 | 6 | 3 |
| 1 | 6 | `[20, 12, 8, 6, 5]` | 3 | 6 | 3 |
| 1001/1000 | 4 | `[8, 4, 2, 3]` | 1 | 2 | 1 |

At `c = 1`, six discovery calls and three replay calls attain the uniform
minimum saving of three for `c ≤ 1`. At `1001/1000`, the two discovery
calls and one replay call illustrate the exact result above one.

## Offline replay

From the repository root, set `LEAN_PATH` to the colon-separated absolute
library directories of the [pinned prebuilt packages](../../../lean/lake-manifest.json)
and run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-sharp-gap/replay.py
```

One Lean invocation checks 52 files with 61 kernel examples and requires
exactly 274 axiom reports and 122 evaluations in order. Warnings are errors.
