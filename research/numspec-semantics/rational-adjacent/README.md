# Adjacent levels suffice for rational CFL search

[Adjacent.lean](Adjacent.lean) adds `NumSpec.Edge.searchAdjacent s xs`.
It sorts the levels, pairs the sorted list with its tail and skips ties.
For each strict pair it takes both fixed values independently from the
original list and tries the three [placements](../rational-search/Search.lean).
The pair list has linear size. Nested searches try candidates on demand.
They stop at the first accepted candidate. For N ≥ 1 input levels, the
N − 1 consecutive pairs, N² fixed choices per pair and three placements
give at most **3 (N − 1) N²** calls to [`check`](../Checker.lean).
This count gives no runtime guarantee.

## Why adjacent pairs suffice

Every returned witness passes the checker by `searchAdjacent_sound`.
For any claim and list, `searchAdjacent_iff` proves that the two searches
agree on whether a witness exists. Each adjacent pair already occurs among
the choices of [`searchList`](../rational-search/README.md).

Conversely, take an accepted edge and hold its positive ratio and two
fixed coordinates constant. Every intermediate level stays in the box
because its absolute value is bounded by the larger endpoint magnitude.
If no consecutive step dropped, the final update would be at least the
initial one. A dropping step must increase the level strictly since ties
give identical updates. Only now do we raise the ratio to the shorter
edge's own `s.bound / m`. The [edge lemmas](../rational-edge/Edge.lean)
give a positive denominator, show the new ratio is admissible and at
least the original, and preserve the strict drop.

By `searchAdjacent_eventually`, every false claim yields a hit on
`levels B` for all sufficiently large B. A finite miss leaves the claim
open. Increasing the budget gives no stopping rule for true claims.

## Offline replay

From the repository root, set `LEAN_PATH` to the absolute library directories
of the [pinned](../../../lean/lean-toolchain) prebuilt packages, separated
by colons. Run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-adjacent/replay.py
```

[replay.py](replay.py) appends the fragment after `Search.lean` and runs
`lean -j1 -DwarningAsError=true --stdin`. It requires the 13 inherited
axiom reports followed by the three new reports in order, each listing
only `propext`, `Classical.choice` and `Quot.sound`.

Lean examples cover empty and singleton inputs, a hit for `Paper.spec`
on `[-2/5, 1/2, 2/5, 2/5]` and a miss for zero flux on `[1, 0]`.
For `F(p,q) = −p` at bound one on `[0, 2, 1]`, the first hits differ.
The original search changes the left slot from 0 to 2 at ratio 1/2.
The adjacent search changes it from 0 to 1 at ratio 1.
