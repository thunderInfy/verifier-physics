# Every nearest tie policy gives the same reversal

**105 bits suffice, 106 fail, and every precision from 107 onward
suffices.** At 1 through 104 bits, ties really occur, but the two
proposals that defeat every predictor are never ties.

## What the theorem observes

Fix a significand precision `p ≥ 1` including the leading bit and write
`S = 2^(p+1)`. The [decoder](../rational-proposal/Proposal.lean) accepts
canonical positive reduced fractions written in ASCII with at most 32
digits per component. In [ProposalTies.lean](ProposalTies.lean),
`NumSpec.Edge.NearestProposal p R` asks only that

```text
|S c − R c| ≤ 1/2
```

whenever `unpackProposal arg = some c` and `1/4 ≤ c < 1/2`.
The function `R : ℚ → ℤ` may choose either endpoint independently at
each tie. An index representing the upper binade endpoint is allowed.
There is no constraint on other inputs.

For **each** such `R`, `nearestProposalPredictor_iff` says that a single
function `predict : ℤ → Bool` satisfying

```text
predict (R c) = true ↔ ¬ (⟨Paper.localFlux, c⟩ : Claim).holds
```

for every such decoded proposal exists iff `p = 105 ∨ 107 ≤ p`.
The predictor receives only the index. The verdict concerns the
[real local Rusanov claim](../Checker.lean). The proof models exact
nearest-cell observation of the proposal. It makes no claim about
shared state precision, IEEE arithmetic or evaluation of the flux
in any implementation.

## Where ties can occur

`ProposalTie p c` means that `2^(p+2) c = 2j + 1` for some integer
`j`. The odd numerator is coprime to every power of two, so
`proposalTie_den` gives the exact reduced denominator `2^(p+2)`.
Since `2^106 < 10^32 ≤ 2^107`, decoding forces `p ≤ 104`.

Conversely, for every `1 ≤ p ≤ 104`, take

```text
c = (2^p + 1) / 2^(p+2) = 1/4 + 1/2^(p+2).
```

This lies in the binade and has `j = 2^(p−1)`. Its reduced denominator
fits, and its positive numerator is smaller. The decoder accepts
`proposalBytes c`. Together these arguments prove `decodedProposalTie_iff`.

The [upward index](../rational-proposal-rounding/ProposalRounding.lean)
is `floor(S c + 1/2)` and is always nearest. For a nearest integer
`i`, we have `i ≤ S c + 1/2 ≤ i + 1`. Equality on the right would
give a tie with `j = i`. Thus `nearest_eq_proposalIndex` and
`nearestProposal_unique` give agreement and uniqueness off ties.
`NearestProposal.agrees` applies this to all decoded inputs in the
binade from 105 bits onward.

For a concrete policy, `evenProposalIndex` lowers an odd upward index
by one when it is exactly half a cell above the scaled input.
`evenProposalIndex_nearest` and `evenProposalIndex_even` prove that
this selector qualifies and chooses the even endpoint on every tie.

## Why tie choices cannot help

The [exact threshold](../rational-gap/Gap.lean) is `1/3`. Its claim
holds, while the claim fails for the decoded
[heightProposal](../rational-probe-height/ProbeHeight.lean)
`(10^32 − 1) / (3 (10^32 − 2))`. Their reduced denominators are
`3` and `10^32 − 2`. Both have an odd factor greater than one.
In fact neither is divisible by four, which already rules out every
tie denominator. This is `boundaryProposals_not_ties`.

`nearestProposal_collision` transfers the earlier
[`proposalIndex_collision`](../rational-proposal-rounding/README.md)
to every nearest selector through 104 bits and at 106 bits. The two
opposite verdicts then share one index. From 105 bits onward, agreement
on the entire domain also lets us apply `proposalPredictor_iff`
directly, including at 106. At every successful precision,
`roundedRefutes_iff` supplies the predictor that returns true exactly
when the index exceeds `proposalIndex p (1/3)`.

## Offline replay and trust

Use the installed [pinned Lean toolchain](../../../lean/lean-toolchain)
and matching prebuilt packages. From the repository root, set
`LEAN_PACKAGES` to their absolute package directory. For local builds
the command is

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-proposal-ties/replay.py
```

The [driver](replay.py) appends one stage to the exact module and
expected transcript of the [rounding replay](../rational-proposal-rounding/replay.py).
It runs `lean -j1 -DwarningAsError=true --stdin` once, requiring zero
exit status, empty standard error and exact ordered output. There are
489 distinct axiom reports and 259 distinct evaluations. All 15 new
reports, including the private bound, list only `propext`,
`Classical.choice` and `Quot.sound`.

The 12 new controls use exact Python `Fraction` arithmetic. They check
the halfway witness accepted at 104 bits and rejected at 105, both
nearest endpoints at 104 and 1 bits, and the decoded threshold and
height proposal at 104 through 107 bits. Ties to even choose the lower
endpoint at 104 bits and the upper at 1 bit. The proofs are independent
of these examples. Replay trusts the local sources, Python assembly and
process transport, and the pinned Lean toolchain.
