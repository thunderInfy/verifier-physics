# Unique Rusanov results from distinct certificates

For a fixed raw argument, [Outcomes.lean](Outcomes.lean) proves that all
accepted files return the same `(c, N, true, calls)`. The
[decoder and soundness theorem](../rational-roundtrip/Roundtrip.lean)
fix the proposal and the least failing depth. The
[accepted cost](../rational-replay-bound/ReplayBound.lean) is
`1 + d * (d - 1)` for the `d` distinct predecessor levels.
Some file returns a given accepted tuple exactly when replaying
[`exportCodes c`](../rational-formatter/Formatter.lean) returns that tuple.
After a [rejection](../rational-rejection/Rejection.lean)
with more than one call, that export succeeds at a strictly smaller depth.

Keep both triples of [halfWitness](../rational-canonical/Canonical.lean)
and vary only the rational step ratio `r`. The drop is `(7*r - 6)/36`
and the largest state magnitude is `1/2`, so the witness passes
`check Paper.spec` exactly for `6/7 < r ≤ 1`. At `9/10`, the canonical
depth-12 bytes differ from the [fixture](../rational-check/half.json)
with `r = 1`. The kernel proves both return `some (1/2, 12, true, 31)` for
the argument `1/2`. At `6/7`, evaluation gives `some (1/2, 12, false, 1)`.

The interval describes witness validation alone. File size and digit
limits still apply. The proofs cover Lean lists of naturals and checker
calls. They exclude Python, external I/O and runtime.

## Offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory
containing the [pinned prebuilt packages](../../../lean/lake-manifest.json).

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-outcomes/replay.py
```

[Replay](replay.py) verifies both drivers against the shared
[round trip](../rational-roundtrip/replay.py) and runs [Lean](../../../lean/lean-toolchain)
once with warnings as errors. It checks 359 ordered axiom reports and
190 evaluations. The evaluations serve as regression checks.
