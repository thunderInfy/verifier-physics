# Direct bisection for local Rusanov prefixes

[`localDirect`](Direct.lean) returns `none` for rational CFL proposals
`c ≤ 1/3`. Otherwise it computes `r = localBracketIndex c` and bisects the
[certified interval](../rational-bracket/Bracket.lean) `( (2r)², (2r + 4)² ]`.
Each probe runs `searchQuadratic` on `levels B` for the chosen length `B`.
The result pairs the first successful length with the probes in order.
Neither endpoint needs a probe.

At `c = 1/2` the interval is `(4, 36]`. Both methods find length 12.

| Method | Prefix lengths queried |
| --- | --- |
| [Direct bisection](Direct.lean) | `20, 12, 8, 10, 11` |
| [Doubling and bisection](../rational-bisect/Bisect.lean) | `1, 2, 4, 8, 16, 12, 10, 11` |

## Proof and scope

By [`localLeast_spec`](../rational-least/Least.lean) and
[`searchQuadratic_sound`](../rational-quadratic/Quadratic.lean), a probe
at length `B` succeeds exactly when `N ≤ B`, where `localLeast c = some N`.
The squares enclose `N` and differ by `16(r + 1)`. Applying
[`plan_trace` and `plan_bounds`](../rational-halving/Halving.lean) gives
`localDirect_bound`. Whenever `16(r + 1) ≤ 2^k`, the trace has at most `k`
probes. All lie strictly inside the interval and none repeat.
Dropping the trace gives `localLeast c` and agrees with the first projection
of `localBisect c` for every rational `c`. Execution calls neither search.

`localBracket_exists_plan_iff` gives the same inequality as a necessary and
sufficient condition for a plan of depth at most `k` to identify **every**
threshold in the interval using only Boolean answers to `N ≤ B`.
The lower bound does not cover CFL methods with extra arithmetic information.

## Offline replay

Set `LEAN_PATH` to the colon-separated absolute library directories of the
[pinned prebuilt packages](../../../lean/lake-manifest.json).
From the repository root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-direct/replay.py
```

[The replay](replay.py) retains all kernel examples and checks the exact
ordered transcript of 165 axiom reports and 47 evaluations. The direct
cases include `1/3`, `1/2`, `2` with `r = 0` and the exact cutoff `3/8`
with `r = 2`.
