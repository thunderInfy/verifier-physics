# Direct Rusanov certificates with center-only probes

[`localDirectCenter_eq`](CenterProducer.lean) proves that for every rational
bound `c`, [direct bisection](../rational-producer/Producer.lean) with
[center-only probes](../rational-center/Center.lean) returns the same result
as `localDirectCertificate`. This includes the first failing depth `N`, the
probe list `bs` in order and the exact witness `w`. A hit updates the cache.
The producer returns the saved witness without another search or validation.

The [cell update](../Checker.lean) adds the incoming flux and subtracts the
outgoing flux, both scaled by a positive step. For the [local Rusanov
flux](../rational-strict/Strict.lean), raising the left neighbor cannot
decrease inflow and raising the right neighbor cannot increase outflow.
Neither change can lower the updated value. Skipping these two placements
leaves every possible hit in the original center order.

## Why independent replay always costs less on this trace

Given only a successful return, [`localDirectCenter_cost`](CenterProducer.lean)
proves that [independent replay](../rational-center-validation/CenterValidation.lean)
accepts. It checks the supplied witness once, verifies its depth and searches
the predecessor prefix without consulting the trace. For `d` distinct values
in `levels (N - 1)`, this costs `1 + d * (d - 1)` checker calls.

Discovery probes both `N` and `N - 1`. Those two probes alone cover replay.
There is also a third probe that costs at least one call. The [square
bracket](../rational-bracket/Bracket.lean) has width `16 * (r + 1)`.
[Bisection](../rational-halving/Halving.lean) probes the midpoint, then
the quarter or three-quarter point. Both depths are at least four and
at least four apart, so one lies outside the consecutive pair `N - 1, N`.
A hit there checks at least one candidate. Even a miss has at least two
distinct values to search. Remove that probe and the remaining schedule
still covers replay. This proves the strict inequality for the direct trace.
An arbitrary schedule such as `[4, 3]` at `c = 2` can tie replay.

Compared with [run-compressed discovery](../rational-certified-cost/README.md),
center discovery saves at least one check per distinct value at `N` plus
`2 * d * (d - 1)` checks at the predecessor. It therefore costs strictly
less than both `scheduleRuns` and the original `scheduleChecks`.

## Evaluated certificates

At `c = 1/3` the producer returns `none`. The [replay script](replay.py)
uses the returned probes and witness for every successful case.

| c | N | Probes in order | Center discovery | Center replay | Run discovery |
| --- | ---: | --- | ---: | ---: | ---: |
| 2 | 4 | `[8, 4, 2, 3]` | 2 | 1 | 8 |
| 1/2 | 12 | `[20, 12, 8, 10, 11]` | 82 | 31 | 260 |
| 3/8 | 35 | `[40, 28, 34, 37, 35]` | 814 | 343 | 2494 |

At `1/2` the predecessor miss drops from 90 checks to 30. Both validators
also check the witness once, giving 91 and 31. The factor of three applies
to the predecessor miss alone. Neither total replay nor discovery has a
general factor of three. These counts measure calls to `check` and give
no timing guarantee for sorting, arithmetic or the search as a whole.

## Offline replay

From the repository root, set `LEAN_PATH` to the colon-separated absolute
library directories of the [pinned prebuilt packages](../../../lean/lake-manifest.json)
and run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-center-producer/replay.py
```

One Lean invocation checks 49 source files with 61 kernel examples and
requires exactly 253 axiom reports and 108 evaluations in order.
