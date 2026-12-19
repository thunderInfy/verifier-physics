# Checker calls through the first quadratic witness

[`searchCounted s xs`](Counted.lean) uses the two sorts from
[`searchQuadratic`](../rational-quadratic/Quadratic.lean). It skips ties
between consecutive levels and scans each [shortlist](../rational-shortlist/Shortlist.lean)
in order. Each call to [`check s w`](../Checker.lean) counts once, including
repeated candidates and the first success. That success ends both scans.
Empty inputs and all ties cost zero checks. Sorting and constructing
shortlists are outside the count.

## Proved in Lean

- `searchCounted_fst` gives the same `Option Witness` as `searchQuadratic`,
  including the exact first witness on a hit.
- `searchCounted_exact` gives the length of the rejected prefix plus one
  on a hit and the full candidate count on a miss. Only the proof uses a
  flattened list. Its `findIdx` returns the list length on a miss, so the
  formula caps the index plus one at that length.
- `searchCounted_bound` bounds calls by `3 * n * (n - 1)` for input length
  `n`, using the [quadratic candidate bound](../rational-quadratic/README.md).

## Evaluated for c = 1/2

For `Paper.spec`, `[-2/5, 2/5]` misses after six checks. Adding `1/2`
gives two strict steps with nine entries each. The first step misses,
and the fourth entry on the second step succeeds. The count is 13.

`scheduleChecks s bs` sums calls over every supplied prefix
[`levels B`](../rational-search/Search.lean), starting a fresh search for
each probe. The schedules are fixed inputs for `Paper.spec`.

| Schedule | Prefix lengths in order | Probes | Largest | Calls |
| --- | --- | ---: | ---: | ---: |
| Linear | 0 through 12 | 13 | 12 | 619 |
| Doubling then bisection | 1, 2, 4, 8, 16, 12, 10, 11 | 8 | 16 | 483 |
| Bisection | 20, 12, 8, 10, 11 | 5 | 20 | 487 |

Linear starts at zero. Doubling probes powers of two, then bisects.
Bisection on the known interval (4, 36] uses the lower midpoint and
omits both endpoints. Extra probes can be cheap. Here doubling uses
three more probes than bisection and four fewer checker calls.
These evaluations establish no runtime or bit complexity comparison
and make no prediction for other bounds.

## Offline replay

From the repository root with `LEAN_PATH` set to the colon-separated
absolute library directories of the [pinned](../../../lean/lean-toolchain)
prebuilt packages, run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-counted/replay.py
```

[The replay](replay.py) retains the quadratic kernel examples and all 35
ordered axiom reports. It checks ten new reports including private helpers
and eight evaluations covering empty and tied inputs, a miss, two hits and
the three totals. The only axioms reported are `propext`,
`Classical.choice` and `Quot.sound`. Any extra output fails the replay.
