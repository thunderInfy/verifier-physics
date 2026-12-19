# Doubling and bisection for local Rusanov prefixes

[`localBisect`](Bisect.lean) returns `none` for rational CFL proposals
`c ≤ 1/3`. Above that threshold it returns the first successful
[decoded prefix](../rational-search/Search.lean) length `N` and a list
of probe lengths in call order. Each entry `B` records one call to
[`searchQuadratic`](../rational-quadratic/Quadratic.lean) on `levels B`.
At `c = 1/2` the result is `some (12, [1, 2, 4, 8, 16, 12, 10, 11])`.

* `localBisect_fst` proves that dropping the trace gives
  [`localLeast c`](../rational-least/Least.lean) for every rational `c`.
* `localBisect_bound` proves that if `localLeast c = some N` and
  `N ≤ 2^k`, there are at most `2*k + 1` probes and each satisfies
  `0 < B < 2*N`. Doubling can overshoot the first hit, while the
  linear scan stops there.

By `localLeast_spec` and `searchQuadratic_sound`, a probe succeeds
exactly when `N ≤ B`. The empty prefix misses. After a miss at 1,
searching the even lengths halves the threshold, rounding up to
`M = (N + 1) / 2` in natural numbers. On return, only `2*M - 1` and
`2*M` remain possible. Test the odd length unless it was already
tested at 1. Each halving thus adds at most two calls. The induction
keeps every probe at most `max 1 (2*N - 2)`. For odd `N > 1` this
ensures the recursive probes are at most `N - 1` before doubling.

Execution uses [`localBudget`](../rational-modulus/Modulus.lean) as
natural number fuel. It never runs the linear scan or builds a range
of fuel values. The bound counts search calls only. It makes no claim
about speed, bit complexity, allocation, distinct states or mesh size.

## Offline replay

Set `LEAN_PATH` to the colon-separated absolute library directories
of the [pinned prebuilt packages](../../../lean/lake-manifest.json).
From the repository root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-bisect/replay.py
```

[The replay](replay.py) extends the [least-prefix replay](../rational-least/replay.py)
and checks the complete ordered output of `lean -j1 -DwarningAsError=true --stdin`.
It retains 110 axiom reports and 21 evaluations, adding five reports
and five evaluations for `1/2`, `1/3` and synthetic thresholds 7, 8 and 9.
