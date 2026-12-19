# Candidate checks on local Rusanov traces

[`scheduleChecks`](../rational-counted/Counted.lean) starts a fresh search on
[`levels B`](../rational-search/Search.lean) for each supplied probe `B`.
It counts calls to [`check`](../Checker.lean) through the first success or
the entire search on a miss. The count excludes sorting and allocation.
It gives no timing or bit complexity bound.

## Certified bounds

Each prefix has length `B`, so `searchCounted_bound` gives at most
`3 B (B − 1)` checks. [`scheduleChecks_bound`](TraceCost.lean) sums this
over at most `k` probes of length at most `M` to get `3 k M²`.

Suppose `localLeast c = some N`, `r = localBracketIndex c ≥ 4` and
`16(r + 1) ≤ 2^k`. The [square bracket](../rational-bracket/Bracket.lean)
gives `N ≤ (2r + 4)² ≤ 9r²`. Also `2r + 4 ≤ 16(r + 1)`, so `N ≤ 2^(2k)`.
[`local_trace_checks`](TraceCost.lean) bounds the traces returned with
`N` by both methods.

| Method | Probes at most | Prefix length at most | Checks at most |
| --- | ---: | ---: | ---: |
| [Direct bisection](../rational-direct/Direct.lean) | k | 9r² | 243 k r⁴ |
| [Doubling then bisection](../rational-bisect/Bisect.lean) | 5k | 18r² | 4860 k r⁴ |

Direct probes lie inside the bracket. Doubling probes are below `2N`,
and their count is at most `4k + 1 ≤ 5k` since the size assumption forces
`k ≥ 1`. These estimates need not be sharp.

## Example at c = 1/2

Here `r = 1`, outside the theorem's range. The [replay](replay.py) maps
each result to the least successful prefix length, probe count and
candidate checks for `Paper.spec`.

| Method | Least length | Probes | Checks |
| --- | ---: | ---: | ---: |
| Direct | 12 | 5 | 487 |
| Doubling then bisection | 12 | 8 | 483 |
| Linear | 12 | 13 | 619 |

The [linear scan](../rational-least/Least.lean) starts at zero and can
return its fuel endpoint without probing it. Here
[`localBudget (1/2 - 1/3)`](../rational-modulus/Modulus.lean) is 217 and
`localLeast_half` gives 12.
Since 12 is strictly below 217, the scan probes 12 and its schedule is
`List.range 13`. Fewer probes can cost more checks. Direct bisection
starts at 20, while doubling starts at 1 and never goes above 16.

## Offline replay

From the repository root, set `LEAN_PATH` to the colon-separated absolute
library directories of the [pinned prebuilt packages](../../../lean/lake-manifest.json)
and run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-trace-cost/replay.py
```

The replay combines both source sets once, treats warnings as errors and
requires exactly 177 axiom reports and 58 evaluations in order.
