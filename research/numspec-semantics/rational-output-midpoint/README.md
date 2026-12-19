# A local Rusanov drop visible at one bit

For [`midpointWitness`](OutputMidpoint.lean), nearest rounding with ties
up preserves the strict output drop at one significant bit, erases it
at every precision from 2 through 217, and preserves it again from 218
onward. The triples, step ratio and CFL bound stay exact. Each output is
rounded once after both [flux evaluations](../Checker.lean).

## Choosing the witness

Put `x = 9/8`, `r = 8/27`, `N = 10^31` and `y = (9N − 1)/(8N − 1)`.
The ordered triples are `u = (−x, x, −x)` and `v = (−x, y, −x)`.
For a center `z ≥ x`, both interface speeds are `z`. The quadratic
terms cancel in the flux difference, leaving the update
`z − r z (z + x)`. Choosing `3rx = 1` cancels the linear term in
the change from `x` to `y`. It also gives `H(u) = x/3`, so choosing
`x = 9/8` places the upper output exactly halfway between `1/4` and `1/2`.

Subtracting one from both components of `9N/(8N)` makes
`y − x = 1/(8(8N − 1))` positive while keeping both components
below `10^32`. This gives two useful equalities.

* The exact outputs are `a = H(u) = 3/8` and `b = H(v) = a − r(y − x)²`.
  Both lie in `[1/4, 1/2)` and `a − b = 1/(216(8N − 1)²) > 0`.
* The largest CFL product is `ry = 1/3 + 1/(27(8N − 1))`.
  Since `10^32 − 1 ≤ 9(8N − 1)`, it fits below or at
  `(1 + 1/refutationLimit)/3`, yet exceeds `1/3`.

For any [decoded proposal](../rational-proposal/Proposal.lean)
`unpackProposal arg = some c`, **`midpointWitness_check_iff`** proves

```lean
check ⟨Paper.localFlux, c⟩ midpointWitness = true ↔
  ¬ (⟨Paper.localFlux, c⟩ : Claim).holds
```

[Soundness](../Checker.lean) gives the forward direction. Failure of the
[real claim](../rational-gap/Gap.lean) implies `c > 1/3`. The decoded
denominator is below `10^32`, so [`refutation_gap`](../rational-refutation/Refutation.lean)
gives `ry ≤ c` and all six states satisfy the box constraints.
Both triples satisfy [`CompactStates`](../rational-compact/Compact.lean)
and both ratio fields fit below `10^33`. The [witness depth](../rational-certificate/Certificate.lean)
exceeds 64. This is a physical witness only. There is no prefix
certification or change to certificates or the command line.

## Why the precision reversal occurs

For every natural `p ≥ 1`, **`midpointWitness_output_iff`** proves

```lean
proposalIndex p (H Paper.localFlux midpointWitness.lam midpointWitness.v) <
  proposalIndex p (H Paper.localFlux midpointWitness.lam midpointWitness.u) ↔
p = 1 ∨ 218 ≤ p
```

The [index](../rational-proposal-rounding/ProposalRounding.lean) of
`z` is `⌊2^(p+1) z + 1/2⌋`. At one bit, `4a = 3/2` and
`1 < 4b < 3/2`. The indices of `(a, b)` are `(2, 1)` both with
ties up and with [ties to even](../rational-proposal-ties/ProposalTies.lean).
Choosing the lower endpoint at the tie gives `(1, 1)`, as witnessed
by `⌈4z − 1/2⌉` in `midpointWitness_one_bit`.

For `p ≥ 2`, the scaled upper output is the integer `i = 3 · 2^(p−2)`.
The lower index is strictly smaller than `i` exactly when
`2^(p+1) b + 1/2 < i`, or `2^(p+1) (a − b) > 1/2`.
Kernel computation checks `2^218 (a − b) < 1/2 < 2^219 (a − b)`.
Monotonicity extends the two comparisons to all remaining precisions.
This describes rounding exact rational outputs. It makes no prediction
about intermediate arithmetic in a floating-point implementation.

## Offline replay

From the repository root with the [pinned toolchain](../../../lean/lean-toolchain)
installed, use an absolute path to prebuilt packages. For a local package
directory run

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-output-midpoint/replay.py
```

The [driver](replay.py) appends one stage to the unchanged
[canonical replay](../rational-canonical-precision/replay.py) module
and transcript. The prefix has 532 axiom reports and 319 evaluations.
The combined inventory requires 542 distinct reports and 329 distinct
evaluations. A single `lean -j1 -DwarningAsError=true --stdin` run must
exit successfully with empty stderr and byte-for-byte expected stdout.

The proofs trust the Lean kernel, pinned libraries and stated definitions.
All ten new reports, including the two private lemmas, list only
`propext`, `Classical.choice` and `Quot.sound`. Replay additionally
trusts local sources and fixtures, Python assembly, evaluation and process
transport. Independent `Fraction` controls compute the interface fluxes,
compare both exact outputs, check the physical verdicts at `1/3` and
[`heightProposal`](../rational-probe-height/ProbeHeight.lean), and check
the indices at 1, 2, 53, 217, 218 and 219 bits plus the one-bit tie
choices. These evaluations supply no proof premises.
