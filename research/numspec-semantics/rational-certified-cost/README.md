# Checker calls for the first witness from direct bisection

[`localDirectCertificate_cost`](CertifiedCost.lean) assumes only that the
[direct Rusanov producer](../rational-producer/README.md) returned
`some (N, bs, w)`. Its specification identifies the saved witness and
shows that this trace probes both `N` and `B = N - 1`.

[Independent replay](../rational-validation/README.md) accepts `w` at
depth `N`. It checks the witness once and exhausts the compressed search
at `B`, using **`1 + 3 * d * (d - 1)` calls** in total for `d` distinct
rationals in `levels B`. The two probes alone cost at least this many calls.

On the returned trace `bs`, compressed discovery saves at least
[`prefixSaving B = 3 * (B - d) * (d - 1)`](../rational-replay-cost/README.md)
calls over the original search. A successful result implies `c > 1/3`.
If also `c ≤ 1`, the [bracket index](../rational-bracket/Bracket.lean)
is at least one, so the [interior bound](../rational-interior/Interior.lean)
gives `B > 4` and compression strictly reduces the total.

At `c = 1/3` the producer returns `none`. Each row below uses the witness
and probes returned by the producer at the indicated bound.

| c | N | d | Replay | Compressed | Original | Saving at B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 4 | 1 | 1 | 8 | 14 | 0 |
| 1/2 | 12 | 6 | 91 | 260 | 487 | 75 |
| 3/8 | 35 | 19 | 1027 | 2494 | 4474 | 810 |

Counts exclude sorting, construction, encoding and time.

## Offline replay

Set `LEAN_PATH` to the colon-separated absolute library directories of the
[pinned prebuilt packages](../../../lean/lake-manifest.json).
From the repository root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-certified-cost/replay.py
```

[The replay](replay.py) checks the exact ordered output of 230 axiom
reports and 91 evaluations in one Lean invocation.
