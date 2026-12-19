# Checker calls for first-prefix certificates

[`checkFirstRuns s N w`](Validation.lean) returns the same decision as
[`checkFirstPrefix`](../rational-certificate/Certificate.lean) on every input.
It calls the [checker](../Checker.lean) once on `w`. An invalid witness or
a depth mismatch stops replay there. Otherwise it runs one
[compressed search](../rational-runs/Runs.lean) on `levels (N - 1)`.

For an accepted certificate, that search misses. By `searchRuns_miss`,
`checkFirstRuns_exact` gives **`1 + 3 * r * (d - 1)` calls**. In the predecessor,
`r` counts consecutive runs of equal signed values after sorting by decreasing
magnitude and `d` counts distinct rational values.

## Comparison with discovery

`checkFirstRuns_le` applies to any list of probes containing both `N` and
`N - 1`, in any order and with repetitions. Acceptance proves failure at
`N`, so [search correctness](../rational-levels/Levels.lean) rules out a miss
there. A hit requires at least one checker call. Since witness depth is
positive, removing one occurrence of `N` leaves the predecessor probe in
the list. Those two probes cover the full replay cost. The theorem makes
no assumption that every discovery algorithm probes both lengths.

`scheduleRuns_le` bounds the compressed total by the
[original total](../rational-counted/Counted.lean) for the same list.
Counts exclude sorting, shortlist construction, encoding and wall time.

## Examples for `Paper.spec`

| Operation | Checker calls |
| --- | ---: |
| Validate the witness returned at length 12 | 91 |
| Search `[20, 12, 8, 10, 11]` with run compression | 260 |
| Search the same schedule without compression | 487 |

The returned triples also pass at ratio `9/10` in 91 calls. The
ratio’s [code](../rational-encoding/Encoding.lean) is 352, well above 12.
Only the six state values determine depth. Checking the original witness
at length 11 or setting its ratio to zero at length 12 costs one call.
A valid depth-24 witness costs 50 calls to reject because length 23
already has a hit.

## Offline replay

From the repository root, set `LEAN_PATH` to the colon-separated absolute
library directories of the [pinned](../../../lean/lean-toolchain) prebuilt
packages and run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-validation/replay.py
```

[The replay](replay.py) checks the entire output in order. It retains
63 reports and 17 evaluations from [runs](../rational-runs/replay.py),
adds the 12 remaining reports and two evaluations from
[certificates](../rational-certificate/replay.py), then checks eight new
reports including both private helpers and three new evaluations.
