# When output rounding preserves a strict drop

For every [decoded proposal](../rational-proposal/Proposal.lean) `c`, both
[fixedWitness](../rational-fixed-witness/FixedWitness.lean) and
[midpointWitness](../rational-output-midpoint/OutputMidpoint.lean) pass
the exact physical check precisely when the original [real monotonicity
claim](../Checker.lean) for `Paper.localFlux` is false. This uses the
decoder's denominator bound and the [exact cutoff](../rational-gap/Gap.lean)
at `1/3`.

For **false decoded claims**, [the comparison](OutputComparison.lean) gives
these `checkOutput` verdicts. Both checks return false on every true claim.

| Output bits `p` | `fixedWitness` | `midpointWitness` |
| --- | --- | --- |
| 1 | false | true |
| 2–217 | false | false |
| 218–263 | false | true |
| ≥ 264 | true | true |

The [fixed proof](../rational-output/Output.lean) needs at least 264 bits.
For `p ≥ 1`, `midpointWitness_checkOutput_iff` combines exact completeness
with the midpoint index comparison. Hence the midpoint check is correct
on all decoded proposals iff `p = 1` or `218 ≤ p`. The decoded false claim
at `1/2` proves necessity and gives the strict one-bit example. At every
natural precision, even zero, success with the fixed witness implies
success with the midpoint witness since the former forces `264 ≤ p`.

## The boundary test

Keep the proposal, states, step ratio, positivity, CFL boxes and ordering
exact. Round each completed update once to the nearest multiple of
`2^(-(p+1))` with ties upward. The grid is uniform. Both pairs of outputs
lie in the binade `[1/4, 1/2)`, where this spacing corresponds to `p ≥ 1`
binary significant bits including the leading bit.

Write `a = H(u)`, `b = H(v)` and `I(z) = ⌊2^(p+1) z + 1/2⌋`.
For arbitrary rational outputs and natural `p`, `proposalIndex_lt_iff_boundary`
proves

```text
I(b) < I(a)  ↔  ∃ j ∈ ℤ,  2^(p+2) b < 2j + 1 ≤ 2^(p+2) a.
```

Take `j = I(a) − 1` and use the floor bounds. Conversely the inequalities
give `I(b) < j + 1 ≤ I(a)`. A tie at `a` counts and a tie at `b` does
not. For any claim and witness, `checkOutput_iff_boundary` proves that
the rounded check succeeds iff the exact check succeeds and the interval
`(b, a]` contains a midpoint. The forward proof uses
`checkOutput_implies_check`. The reverse reuses the exact guards.

At one bit the midpoint witness has `a = 3/8` on a rounding boundary
and `b` just below it. At two bits `3/8` becomes a grid point and both
outputs round there. From two bits onward separation requires
`2^(p+1) (a − b) > 1/2`, first met at 218 bits.

Both witnesses fit the [compact field limits](../rational-compact/Compact.lean)
but their [prefix depths](../rational-certificate/Certificate.lean) exceed
64, precluding prefix acceptance. These results concern physical checks
only. They give no solver bound or guarantee for rounding proposals,
states or intermediate arithmetic. The CLI and policies are unchanged.

## Offline replay

From the repository root with the [pinned toolchain](../../../lean/lean-toolchain)
and prebuilt packages, set `LEAN_PACKAGES` to their absolute directory.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-output-comparison/replay.py
```

The [driver](replay.py) builds the [canonical prefix](../rational-canonical-precision/replay.py)
once (532 reports, 319 evaluations). It compares each complete parent module
and transcript byte for byte with the prefix plus its reconstructed stage.
Appending fixed then midpoint gives 550 reports and 335 evaluations.
The final inventory requires 556 distinct reports and 353 distinct evaluations.
`lean -j1 -DwarningAsError=true --stdin` must exit zero with empty stderr
and exact ordered stdout.

The proofs rely on the Lean kernel, definitions and pinned libraries.
All six new reports list only `propext`, `Classical.choice` and `Quot.sound`.
Replay also trusts local files, Python assembly, evaluation and process
transport. Independent `Fraction` controls test ties at each endpoint
at positive and negative midpoints and compare both verdicts at `1/3`
and `1/2` across the transitions. They supply no proof premises.
