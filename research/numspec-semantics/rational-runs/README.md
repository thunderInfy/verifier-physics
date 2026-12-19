# Collapse equal runs before building shortlists

[`searchRuns`](Runs.lean) keeps the numeric sort and every adjacent step of
[`searchCounted`](../rational-counted/Counted.lean). It sorts the second list
by decreasing magnitude and calls `collapseRuns` once, before generating
any [shortlists](../rational-shortlist/Shortlist.lean).

Equality uses the rational value including its sign. For example,
`[-2, -2, 2, -2, -2, 1, 1, 1, -1]` becomes `[-2, 2, -2, 1, -1]`.
Opposite signs can tie in magnitude. Their order matters because
[`bestPairs`](../rational-pairs/Pairs.lean) favors the first entry on a
score tie. The intervening `2` keeps the two runs of `-2` separate.

## Guarantees

For every claim and rational input list, `searchRuns_fst` proves equality
with the full result of [`searchQuadratic`](../rational-quadratic/Quadratic.lean).
Multiple witnesses can pass the [checker](../Checker.lean). A caller that
records the first counterexample gets the same `lam`, `u` and `v` fields.

Prepending the same value twice to a suffix gives the same maximizing
pair twice, even on a score tie. Hence the original shortlist can be
recovered by repeating consecutive entries of the shorter one. Repeating
a rejected entry costs another check, while the first accepted entry
already ends the search. This gives `searchRuns_le` for hits and misses.
Only the proof flattens the shortlists.

On a miss, `searchRuns_miss` proves the exact count `3 * r * (d - 1)`.
Here `r` counts runs in the magnitude order and `d` counts distinct input
values. Each [strict numeric transition](../rational-miss/Miss.lean)
exhausts three blocks of length `r`. Natural subtraction handles empty
input. The count measures checker calls only and implies no runtime or
bit complexity bound.

## Evaluations for `Paper.spec`

| Input | Result | `searchRuns` checks | `searchCounted` checks |
| --- | --- | ---: | ---: |
| `[]` | Miss | 0 | 0 |
| `[2/5, 1/2, -2/5, -2/5, 2/5, 1/2]` | Hit | 17 | 25 |
| [`levels 11`](../rational-search/Search.lean) | Miss | 90 | 165 |
| `levels 12` | Hit | 29 | 49 |

At level 12 both searches return `lam = 1`, `u = (1/3, -1/2, 1/3)`
and `v = (1/3, -1/3, 1/3)`. Summing checks over `levels b` for
`b` from 0 through 12 gives 323 with run collapse and 619 without it.
These evaluations use the pinned decoder. A formula for run counts
across decoder prefixes remains separate work.

## Offline replay

From the repository root, set `LEAN_PATH` to the colon-separated absolute
library directories of the [pinned](../../../lean/lean-toolchain) prebuilt
packages and run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-runs/replay.py
```

[The replay](replay.py) keeps all kernel examples, 49 ordered axiom
reports and 11 evaluations from the [miss replay](../rational-miss/replay.py).
It adds 14 reports including the private relation and helpers, plus six
evaluations. It checks the entire output in order, including the witness
fields from both `searchRuns` and `searchQuadratic` at level 12.
