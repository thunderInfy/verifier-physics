# Checker calls for raw Rusanov certificates

For every [raw pair](../rational-roundtrip/Roundtrip.lean) returning
`some (c, N, ok, calls)`, [`replayPair_bounds`](ReplayBound.lean) proves
the numerical guards in [`decision`](../rational-roundtrip/check.py).
With `d = (levels (N - 1)).dedup.length`, both verdicts satisfy

- `1 ≤ N ≤ 64`, `d < N` and `d = 0 ↔ N = 1`
- `1 ≤ calls ≤ 1 + d * (d - 1)`

Acceptance reaches the upper bound. Since `d ≤ 63`, `replayPair_calls_le`
gives a coarse four-digit ceiling of `3907`.

Each strict transition in the sorted predecessor prefix costs at most
`d` checks, even when the [center search](../rational-center/Center.lean)
stops early. There are `d - 1` such transitions, with subtraction in ℕ.
[Validation](../rational-center-validation/CenterValidation.lean) checks
the supplied witness once. It can reject immediately or find an earlier
witness. Acceptance requires exhausting the predecessor search.

The proof covers Lean checker counts on lists of naturals. It excludes
`none`, external I/O, Python, runtime and bit complexity.

## Offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory of
the [pinned prebuilt packages](../../../lean/lake-manifest.json) and run

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-replay-bound/replay.py
```

[Replay](replay.py) extends the [round trip](../rational-roundtrip/replay.py)
once. It checks 349 axiom reports and 182 evaluations with warnings as errors.
The four added controls use the returned depth to compute `d`.

| Proposal | File | Verdict | d | Calls |
| --- | --- | --- | ---: | ---: |
| 1/2 | [Half fixture](../rational-check/half.json) | Accepted | 6 | 31 |
| 1/3 | Same fixture | Rejected | 6 | 1 |
| 1/2 | [Nonminimal witness](../rational-center-validation/replay.py) at depth 24 | Rejected | 12 | 14 |
| 1/2 | Half witness encoded at depth 1 | Rejected | 0 | 1 |
