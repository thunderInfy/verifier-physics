# Checker savings from duplicate prefix entries

When [certificate replay](../rational-validation/Validation.lean) accepts a
witness at length `N`, the last safe prefix is [`levels B`](../rational-search/Search.lean)
with `B = N - 1`. Let `d` count its distinct rationals.
[`checkFirstRuns_levels_exact`](ReplayCost.lean) gives **`1 + 3 * d * (d - 1)`**
checker calls. One checks the supplied witness and the rest exhaust the
[compressed search](../rational-run-cost/RunCost.lean) on the predecessor.

On any missed prefix of length `B`, the [original search](../rational-miss/Miss.lean)
makes `3 * B * (d - 1)` calls. Removing the `B - d` duplicate entries saves
**`prefixSaving B = 3 * (B - d) * (d - 1)`** calls. Subtraction is on natural
numbers. For any schedule containing `B`, `scheduleRuns_saving` gives

```
scheduleRuns s bs + prefixSaving B ≤ scheduleChecks s bs
```

The proof removes one occurrence of `B` and applies the
[general schedule bound](../rational-validation/Validation.lean) to the
remaining probes in any order, including repeats.

For an accepted certificate and a schedule probing both `N` and `N - 1`,
`checkFirstRuns_saving` bounds replay by the compressed schedule cost.
Adding `prefixSaving (N - 1)` to that cost still gives at most the original
schedule cost. Compression strictly reduces the total when `N ≥ 5`.
The comparison requires both probes and counts checker calls only.

## Examples for `Paper.spec`

At `N = 12`, the predecessor has `B = 11` and `d = 6`. Its five duplicates
save 75 calls, reducing 165 to 90. Replay takes 91 calls.

| Schedule | Compressed | Original | Calls saved |
| --- | ---: | ---: | ---: |
| `[12, 11]` | 119 | 214 | 95 |
| `[11, 12, 11]` | 209 | 379 | 170 |
| Direct `[20, 12, 8, 10, 11]` | 260 | 487 | 227 |

The bound of 75 can be loose because it uses only one predecessor probe.
Even the first schedule saves another 20 calls at length 12. At length 3
there is only one distinct value and both searches make zero calls.

## Offline replay

From the repository root, set `LEAN_PATH` to the colon-separated absolute
library directories of the [pinned](../../../lean/lean-toolchain) prebuilt
packages and run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-replay-cost/replay.py
```

[The replay](replay.py) checks the ordered output of
[Validation](../rational-validation/replay.py) and the additional
[RunCost](../rational-run-cost/replay.py) cases once each, then checks five
new axiom reports and four evaluations. It rejects extra output.
