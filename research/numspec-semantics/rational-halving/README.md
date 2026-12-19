# Exact query depth for a bracketed threshold

[Halving.lean](Halving.lean) assumes a natural threshold `lo < N ≤ hi` and
a Boolean oracle that returns true at `B` exactly when `N ≤ B`.
In `NumSpec.Edge.Halving`, `bisect hit lo hi` returns the threshold and
the probes in chronological order. A singleton bracket needs no probe.
Otherwise the plan queries `mid = (lo + hi) / 2` rounded down. Only the
selected branch runs, keeping `(lo, mid]` on true and `(mid, hi]` on false.

`bisect_spec` proves that for `hi - lo ≤ 2^k` the answer is `N` and the
trace contains at most `k` probes, all strictly between the endpoints.
`plan_trace` also proves that no probe repeats.

`exists_plan_iff` proves that a deterministic plan of depth at most `k`
can answer correctly for every threshold in the bracket exactly when
`hi - lo ≤ 2^k`. Bisection attains this bound. Conversely, a leaf can
identify at most one threshold. A query at any `B` splits the bracket at
`min hi (max lo B)`, so an outside probe leaves one branch empty.
With a budget of `k + 1` queries, each branch can identify at most
`2^k` thresholds by induction.

The bound counts Boolean queries with only the bracket known. It makes
no optimality claim for the [least Rusanov prefix search](../rational-least/README.md),
where exact arithmetic can supply additional information.

## Offline replay

Set `LEAN_PATH` to the colon-separated absolute library directories of the
[pinned prebuilt packages](../../../lean/lake-manifest.json).
From the repository root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-halving/replay.py
```

[replay.py](replay.py) checks this fragment alone with warnings as errors.
It requires the exact ordered transcript of eleven axiom reports and six
synthetic traces, including `(12, [20, 12, 8, 10, 11])` for `(4, 36]`.
