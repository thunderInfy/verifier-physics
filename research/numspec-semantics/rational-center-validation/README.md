# Center validation for local Rusanov flux

[`checkFirstCenter c N w`](CenterValidation.lean) checks the supplied witness
once. A failed check or wrong depth costs one call. Otherwise it runs one
[center search](../rational-center/Center.lean) on `levels (N - 1)` and
accepts exactly when that search misses. The witness can change multiple
coordinates. Validation requires no discovery trace.

The result agrees with [`checkFirstPrefix`](../rational-certificate/Certificate.lean)
on every input and costs at most as many checker calls as
[`checkFirstRuns`](../rational-validation/Validation.lean). For an accepted
certificate, let `d` count the distinct predecessor values. Center validation
costs `1 + d * (d - 1)` calls. Three times this count equals the
[run validation count](../rational-replay-cost/ReplayCost.lean) plus two.

For any schedule containing both `N` and `N - 1`, in any order and with
repeats allowed, `checkFirstCenter_schedule` bounds accepted validation by
`scheduleCenter c bs`. Compared with `scheduleRuns`, the center schedule
saves at least one call per [distinct value](../rational-run-cost/RunCost.lean)
at the hit and another `2 * d * (d - 1)` calls at the predecessor miss.
The hit makes the schedule saving strict even when `d = 1`.

| Bound | Depth | `d` | Center validation | Run validation | Schedule | Center calls | Run calls |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| 1/2 | 12 | 6 | 31 | 91 | `[20, 12, 8, 10, 11]` | 82 | 260 |
| 2 | 4 | 1 | 1 | 1 | `[4, 3]` | 1 | 3 |

## Offline replay

From the repository root, set `LEAN_PATH` to the colon-separated absolute
library directories of the [pinned](../../../lean/lean-toolchain) prebuilt
packages and run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-center-validation/replay.py
```

[The replay](replay.py) combines [replay cost](../rational-replay-cost/replay.py),
[the strict cutoff](../rational-strict/Strict.lean) and
[center search](../rational-center/replay.py) once each. It requires exactly
111 ordered axiom reports and 43 evaluations.
