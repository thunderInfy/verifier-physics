# When a rounded third gives a false positive

For proposal precision `p ≥ 2` and state precision `q ≥ 1`, the local
Rusanov test on `binaryLevels q` has **no false positives exactly when
`q ≤ p` or `p` is odd**. A false positive means finding a violation at
the rounded bound when the [real claim](../Checker.lean) holds at the
original bound.

[CellLimit.lean](CellLimit.lean) proves this in `NumSpec.Edge`.
`binaryLevels_cell_third_iff` characterizes passing at the rounded
`1/3`. By the [real threshold](../rational-gap/Gap.lean), every safe
input satisfies `c ≤ 1/3`. The [rounding index](../rational-proposal-rounding/ProposalRounding.lean)
is monotone, so if the rounded third passes, every safe input rounds
to a cell at or below the same cutoff. Conversely, the [decoder](../rational-proposal/Proposal.lean)
accepts `[49, 47, 51]` as `1/3`. Thus `binaryLevels_cell_no_false_positives_iff`
gives the same condition for all safe decoded bounds in `[1/4, 1/2)`.
This direction alone does not guarantee detection of every false claim.

## Why parity matters

Only the proposal is rounded, to the nearest multiple of `1/2^(p+1)`
with ties upward. Write `I(p)` for the index of `1/3`.
`proposalIndex_third_error` proves `3 I(p) − 2^(p+1) = (−1)^p`.
The [grid bound](../rational-grid-cut/GridCut.lean) puts the left side
between −1 and 1 inclusive. Doubling the scale flips the sign
because the new error differs from twice the old one by a multiple of three.

* For `q ≤ p`, the [shared precision test](../rational-shared-precision/SharedPrecision.lean)
  passes at the rounded third. Its cutoff protects every list fitting
  `p` bits, including `binaryLevels q`.
* For `q > p`, the same cell has index `j = I(p) 2^(q−p)` on the finer grid.
  The triple passes exactly when `j ≤ I(q)`. The scaled error
  `3j − 2^(q+1)` is now at least two for even `p` and at most minus two
  for odd `p`, while the error for `I(q)` stays within one.

| Proposal bits | Test at q = p | Test at q = p + 1 |
| ---: | --- | --- |
| 105 | Pass | Pass |
| 106 | Pass | Fail |
| 107 | Pass | Pass |
| 108 | Pass | Fail |

`binaryLevels_cell_108` checks the original true claim and the last row
by kernel reduction of the threshold comparisons. Changing `q` replaces
the states `[−x, x, 1]` with a different triple since `x = 1 − 2^(−q)`.
Increasing the permitted budget to 109 still allows the passing 108-bit
triple by [`BinaryStates.mono`](../rational-binary/Binary.lean).

State significands count the leading bit and integer exponents are
unrestricted. [`HoldsOn`](../rational-levels/Levels.lean) checks ordered
pairs of triples in the CFL box over all positive real step ratios.
Arithmetic is exact. The result makes no claim about machine evaluation.

## Offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory
of prebuilt packages for the [pinned toolchain](../../../lean/lean-toolchain).

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-cell-limit/replay.py
```

The [driver](replay.py) appends one stage to the unchanged
[shared precision replay](../rational-shared-precision/replay.py).
It requires `lean -j1 -DwarningAsError=true --stdin` to exit zero with
empty stderr and the exact ordered output of 507 distinct axiom reports
and 287 distinct evaluations. All six new reports, including both private
helpers, list only `propext`, `Classical.choice` and `Quot.sound`.
Eight independent Python `Fraction` controls compute the cells, states and
cutoffs `1/(1 + 2x)` and compare the table with
[`searchQuadratic`](../rational-quadratic/Quadratic.lean). The proofs
use no control outputs.
