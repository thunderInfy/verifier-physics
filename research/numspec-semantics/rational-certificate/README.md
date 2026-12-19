# Certifying the first failing rational prefix

For any rational `Claim`, [`checkFirstPrefix s N w`](Certificate.lean)
checks the supplied [CFL witness](../Checker.lean) and requires its depth
to equal `N`. Either failure stops the check. A successful certificate needs
one full unsuccessful [quadratic search](../rational-quadratic/Quadratic.lean)
on `levels (N - 1)`. It skips the search at `N` and the discovery trace.

## Why one predecessor suffices

Depth is one plus the maximum of the six state codes. Index zero fails
to decode and [defaults to zero](../rational-search/Search.lean), so zero
has first code 0. All other states use [`Encodable.encode`](../rational-encoding/Encoding.lean).
The step ratio contributes no code. `witnessDepth_le_iff` proves that depth
is at most `B` exactly when both triples lie in `levels B`.

By [finite search correctness](../rational-levels/Levels.lean), a miss
proves `HoldsOn` for every positive real step ratio. Every shorter prefix
lies in the predecessor, while the witness proves failure at `N`.
Conversely, at the least failing length any valid witness supported there
must have exactly that depth, since it already proves failure at its own
positive depth. These are the two directions of `checkFirstPrefix_iff`.

A certificate exists exactly at the least failing length.
`searchQuadratic_onLevels` tracks the returned witness through the shortlist
on any input list. Hence the actual result at that length passes the check.
Minimality concerns only decoded prefix length. It gives no minimum height,
bit length or step size and makes no runtime claim.

## Offline replay

From the repository root, set `LEAN_PATH` to the colon-separated absolute
library directories of the [pinned](../../../lean/lean-toolchain) prebuilt
packages and run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-certificate/replay.py
```

[The replay](replay.py) requires 47 ordered axiom reports and two exact
evaluation results with warnings treated as errors. It checks the witness
returned at length 12 for `Paper.spec`, a wrong length, a zero ratio and
a valid depth-24 witness rejected because length 23 already has a hit.
