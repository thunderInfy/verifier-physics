# When a rounded proposal determines the local Rusanov verdict

**105 bits suffice, 106 fail, and every precision from 107 onward
suffices.** At every precision from 1 through 104 some opposite verdicts
also share an index.

[ProposalRounding.lean](ProposalRounding.lean) proves this for the
[real monotonicity claim](../Checker.lean) with `Paper.localFlux`.
The [decoder](../rational-proposal/Proposal.lean) accepts positive
reduced ASCII fractions with at most 32 decimal digits per component.
The question is how much information about a successfully decoded
proposal survives rounding. The theorem places no precision restriction
on physical states and models no IEEE implementation, ties-to-even rule
or floating point evaluation of the flux.

## What the predictor sees

Fix a precision `p ≥ 1` counting the leading bit. In the critical binade
`1/4 ≤ c < 1/2`, the cell spacing is `1/S` where `S = 2^(p+1)`.
Nearest rounding with ties upward gives the integer index

```text
Iₚ(c) = floor(S c + 1/2).
```

For example at one bit, `3/8` is halfway between `1/4` and `1/2`
and receives index 2. An index at the upper endpoint is allowed.

In `NumSpec.Edge`, `proposalPredictor_iff` quantifies over **all**
functions from integers to booleans. For a fixed `p`, one such function
returns true exactly when `(⟨Paper.localFlux, c⟩ : Claim).holds` fails,
for every `unpackProposal arg = some c` in the binade, if and only if
`p = 105 ∨ 107 ≤ p`. At those precisions `roundedRefutes_iff` proves the
following rule correct.

```text
roundedRefutes p i = decide (Iₚ(1/3) < i)
```

Calibration rounds **both** sides. Comparing `i/S` against exact `1/3`
would already misclassify `1/3` at even precisions, when it rounds up.

`proposalObservation_iff` proves the same characterization for **all**
decoded proposals with a three-way classification retained before
rounding. Below `1/4` the claim always holds. At or above `1/2` it always
fails. In those cases `proposalObservation` stores the side as
`Sum.inl false` or `Sum.inl true`. Inside it stores `Sum.inr (Iₚ(c))`.
The working predictor is `Sum.elim id (roundedRefutes p)`.

## Why the rule works

By [`local_holds_iff`](../rational-gap/Gap.lean), the claim holds
exactly for `c ≤ 1/3`. Monotonicity of the floor index puts all such
proposals at or below the calibration index. Write `M = 10^32 − 1`.
For any failing decoded fraction `a/b`, the integer `3a − b` is at least
one and `b ≤ M`. Thus [`refutation_gap`](../rational-refutation/Refutation.lean)
gives `c ≥ L = (1 + 1/M)/3`.

It suffices to separate `Iₚ(L)` strictly from `Iₚ(1/3)`. The kernel
checks these two indices directly at 105 and 107. For `p ≥ 108`,
`S ≥ 2^109` and the scaled gap `S/(3M)` exceeds one. Adding one to
the argument increases the floor by one, so monotonicity finishes the
proof for this entire range.

## Why one more bit can erase the distinction

Use `1/3` and [`heightProposal`](../rational-probe-height/ProbeHeight.lean),
the decoded fraction

```text
h = 33333333333333333333333333333333/99999999999999999999999999999998
  = 1/3 + 1/(3(M − 1)).
```

The first claim holds and the second fails. The scaled distance is
`D = S/(3(M − 1))`. Since `2 ≡ −1` modulo three, the fractional part
of `S/3` is `1/3` for odd `p` and `2/3` for even `p`. The next upward
rounding boundary lies respectively `1/6` or `5/6` of a cell away.
At 105 bits `1/4 < D < 1/3`, enough to cross the nearer boundary.
At 106 bits `D` doubles into `(1/2, 2/3)` and misses the farther one.
At 107 bits `D > 1`.

| Bits | Distance to next boundary from S/3 | Iₚ(h) − Iₚ(1/3) |
| ---: | ---: | ---: |
| 53 | 1/6 | 0 |
| 104 | 5/6 | 0 |
| 105 | 1/6 | 1 |
| 106 | 5/6 | 0 |
| 107 | 1/6 | 1 |
| 108 | 5/6 | 2 |

`proposalIndex_differences` proves the last column.
`proposalIndex_collision` checks the full list from 1 through 104 and
the separate case 106 with `decide +kernel`. Equal indices force any
predictor to give the same answer on both proposals. This only limits
observers given the rounded information. The [raw proposal bytes](../rational-probe/README.md)
still decide the verdict at every precision.

## Offline replay and trust

Use the installed [pinned Lean toolchain](../../../lean/lean-toolchain)
and matching prebuilt packages. From the repository root, set
`LEAN_PACKAGES` to the absolute package directory, for example
`"$PWD/lean/.lake/packages"` when the builds are local. Run

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-proposal-rounding/replay.py
```

The [driver](replay.py) appends one stage to the unchanged module and
expected output of the [fixed witness replay](../rational-fixed-witness/replay.py).
It runs `lean -j1 -DwarningAsError=true --stdin` once and requires zero
exit status, empty standard error and an exact ordered transcript with
474 distinct axiom reports and 247 distinct evaluations. The ten new
reports include the private gap lemma. Each lists only `propext`,
`Classical.choice` and `Quot.sound`.

Six new evaluations compare all three indices for `1/3`, `h` and `L`
with independent exact Python `Fraction` calculations. Five decode raw
bytes and test the 105-bit predictor for `1/5`, `1/4`, `1/3`, `h` and
`1/2`. One checks the upward tie at `3/8`. The Lean proofs stand
independently of these controls. Replay trusts the local files, Python
source assembly and process transport, and the pinned Lean toolchain.
