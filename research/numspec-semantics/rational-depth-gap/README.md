# Additive savings from replaying a first witness

Suppose [the producer](../rational-producer/Producer.lean) returns
`some (N, bs, w)` and `c ≤ 1`. Such a certificate implies `1/3 < c`. Write
`r = localBracketIndex c`. For every natural `k` with `2^k ≤ r + 1`,
[`localDirect_depth_gap`](DepthGap.lean) proves

```lean
(checkFirstCenter c N w).2 + (k + 2) ≤ scheduleCenter c bs
```

The producer uses `searchRuns`. For this comparison, discovery charges
[`searchCenter`](../rational-center/Center.lean) at every prefix in the
exact returned trace `bs`. [Replay](../rational-center-validation/CenterValidation.lean)
checks the saved witness and searches the predecessor prefix. The bound
counts checker calls only.

## Why the gap grows

`Halving.bisect_length_ge` gives at least `j` probes whenever the initial
width is at least `2^j`. Either answer to a [bisection](../rational-halving/Halving.lean)
probe leaves at least half the width rounded down. On `(0, 5]`, thresholds
1 and 5 give paths `[2, 1]` and `[2, 3, 4]` respectively.

The [square bracket](../rational-bracket/Bracket.lean) has width
`16 * (r + 1) ≥ 2^(k + 4)`. The probes at `N` and `N - 1` together cover
replay. Every remaining probe costs at least one call, even on a miss,
because `r ≥ 1` and every probed prefix contains at least two distinct
values. This leaves at least `k + 2` calls. Each doubling of `r + 1`
raises the guaranteed saving by one call. Taking `k = 1` gives a saving of
at least three calls throughout the range (`localDirect_depth_gap_three`).

| c | N | Returned probes | Center discovery | Replay | Saved calls |
| --- | ---: | --- | ---: | ---: | ---: |
| 1/2 | 12 | `[20, 12, 8, 10, 11]` | 82 | 31 | 51 |
| 3/8 | 35 | `[40, 28, 34, 37, 35]` | 814 | 343 | 471 |

## Offline replay

From the repository root, set `LEAN_PATH` to the colon-separated absolute
library directories of the [pinned prebuilt packages](../../../lean/lake-manifest.json)
and run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-depth-gap/replay.py
```

[The replay](replay.py) checks the exact ordered output of 255 axiom
reports and 103 evaluations with warnings treated as errors.
