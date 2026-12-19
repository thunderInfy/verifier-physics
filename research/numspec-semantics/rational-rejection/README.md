# Rejected Rusanov certificates

[Rejection.lean](Rejection.lean) proves two equivalences in the Lean kernel
for any rejection by [checkFirstCenter](../rational-center-validation/CenterValidation.lean).

- One call means exactly that the witness fails validation or its depth differs from `N`.
- More than one call means exactly that the witness passes at depth `N` and
  monotonicity already fails on `levels (N - 1)`.

For a [replayPair](../rational-roundtrip/Roundtrip.lean) rejection with extra
calls, `replayPair_reject_many` recovers the counterexample from the file
and refutes the local Rusanov claim over the reals. If `c ≤ 8/23`, the
[cap theorem](../rational-cap/Cap.lean) would give monotonicity on
`levels 64` and hence on the failed predecessor. Thus `8/23 < c`.
With the same argument bytes, [exportCodes](../rational-formatter/Formatter.lean)
then replays successfully at the least failing depth `M < N`.

## Offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory
containing the [pinned prebuilt packages](../../../lean/lake-manifest.json).

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-rejection/replay.py
```

[Replay](replay.py) extends the round-trip transcript once with the
[pinned Lean](../../../lean/lean-toolchain). It checks 62 kernel examples,
347 ordered axiom reports and 182 evaluations. These four concrete
`#eval` controls use the raw argument `1/2`.

| File | Depth | Accepted | Calls |
| --- | ---: | --- | ---: |
| Valid counterexample | 24 | No | 14 |
| Lean export | 12 | Yes | 31 |
| Same valid counterexample with wrong depth | 23 | No | 1 |
| Zero step ratio | 24 | No | 1 |

The wrong-depth case shows why one call alone establishes neither witness
invalidity nor the truth of the claim.
