# Keeping the latest witness during bisection

[Cache.lean](Cache.lean) runs the [halving plan](../rational-halving/Halving.lean)
with a probe of type `ℕ → Option α`. At each query, `runCached` probes once.
A success replaces the cache and selects the true branch. A miss keeps the
cache and selects the false branch. For every plan and initial cache,
`runCached_projection` proves that the answer and ordered trace agree with
`run` using the Boolean test `(probe B).isSome`.

Assume `lo < N ≤ hi` and that a probe succeeds exactly when `N ≤ B`.
Starting with an empty cache, `bisectCached probe lo hi` returns `N` with
the same trace as `bisect`. The theorem `bisectCached_spec` also proves the following.

- If `N < hi`, the trace contains `N` and the cache returns `probe N` without
  another query.
- If `N = hi`, the trace omits `N` and the cache stays empty. A singleton
  bracket has an empty trace.
- The trace contains `N - 1` exactly when `lo < N - 1`.

For example, let a success at `B` return `some (100 + B)`. With `N = 12`
in `(4, 36]`, the trace is `[20, 12, 8, 10, 11]`. The second success
replaces `120` with `112`, which survives the last three misses.

## Offline replay

Set `LEAN_PATH` to the colon-separated absolute library directories of the
[pinned prebuilt packages](../../../lean/lake-manifest.json).
From the repository root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-cache/replay.py
```

[replay.py](replay.py) checks both fragments with warnings as errors and
requires exactly 16 ordered axiom reports, six ordinary traces and six
cached results.
