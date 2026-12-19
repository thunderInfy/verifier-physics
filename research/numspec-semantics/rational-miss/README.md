# Exact checker calls on a miss

For any claim and any list of rational levels, if
[`searchQuadratic`](../rational-quadratic/Quadratic.lean) returns `none`,
[`searchCounted_miss`](Miss.lean) proves that
[`searchCounted`](../rational-counted/Counted.lean) makes exactly
`3 * n * (d - 1)` checker calls. Here `n` counts all entries and `d` counts
distinct values. Natural subtraction gives zero for empty input.

On a miss, induction on the flattened candidate list shows that every
entry is checked. Sorting preserves the distinct values. In a nonempty
sorted list, each run of equal values contributes one distinct value.
An equal neighbor adds no transition, while a strictly smaller head is
absent from the tail and adds one transition. Thus there are `d - 1`
strict transitions. Repeated levels still count toward the `3 * n`
entries in every [shortlist](../rational-shortlist/Shortlist.lean).

The count covers [checker](../Checker.lean) calls only. It excludes
sorting and shortlist construction. A hit can stop the search early.

## Evaluated misses for `Paper.spec`

| Input | Distinct values | Strict transitions | Checker calls |
| --- | ---: | ---: | ---: |
| [`levels 11`](../rational-search/Search.lean) | 6 | 5 | 165 |
| `[1, 1, 1]` | 1 | 0 | 0 |
| `[]` | 0 | 0 | 0 |

## Offline replay

From the repository root, set `LEAN_PATH` to the colon-separated absolute
library directories of the [pinned](../../../lean/lean-toolchain) prebuilt
packages and run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-miss/replay.py
```

[The replay](replay.py) retains the [counted replay](../rational-counted/replay.py)
kernel examples, 45 ordered axiom reports and eight evaluations. It checks
four more reports including all three private helpers and evaluates each
row for a miss, the distinct count and the checker count. Extra output fails.
