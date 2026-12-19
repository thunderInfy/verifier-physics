# Checker savings on missed rational prefixes

Let `d` count the distinct rationals in [`levels B`](../rational-search/Search.lean).
For every claim, [`RunCost.lean`](RunCost.lean) proves that if
[`searchQuadratic`](../rational-quadratic/Quadratic.lean) returns `none`,
[`searchRuns`](../rational-runs/Runs.lean) makes exactly `3 * d * (d - 1)`
checker calls. [`searchCounted`](../rational-miss/Miss.lean) makes
`3 * B * (d - 1)` on the same miss. Subtraction is on natural numbers.
These counts give no runtime or bit complexity bound.

With the [pinned decoder](../rational-encoding/Encoding.lean), every nonzero
value determines its index. Only zero can repeat, and decreasing magnitude
puts all zeros together. Thus collapsing runs leaves exactly `d` entries.
For an arbitrary list such as `[1, -1, 1]`, all magnitudes tie and the two
copies of `1` stay in separate runs.

Since `levels 4 = [0, 0, 0, -1]`, every prefix of length `B ≥ 4` has
`2 ≤ d < B`, so the saving on a miss is strict. Shorter prefixes have
no strict transition. The strict inequality makes no claim about hits.

## Misses for `Paper.spec`

| Prefix | Distinct values | `searchRuns` calls | `searchCounted` calls |
| --- | ---: | ---: | ---: |
| `levels 0` | 0 | 0 | 0 |
| `levels 3` | 1 | 0 | 0 |
| `levels 4` | 2 | 6 | 12 |
| `levels 11` | 6 | 90 | 165 |

## Offline replay

From the repository root, set `LEAN_PATH` to the colon-separated absolute
library directories of the [pinned](../../../lean/lean-toolchain) prebuilt
packages and run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-run-cost/replay.py
```

[The replay](replay.py) retains all kernel examples, the 63 axiom reports
and 17 evaluations from the [Runs replay](../rational-runs/replay.py).
It checks three public Encoding reports, four new reports and the four
prefixes above, rejecting any unexpected output.
