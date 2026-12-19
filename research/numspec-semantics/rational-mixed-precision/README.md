# Minimum state precision for rounded local Rusanov proposals

**At 107 proposal bits the list needs 107 state bits. At 108 proposal
bits the minimum drops to 106 and stays there.** The answer is the same
for every nearest tie rule.

| Proposal bits `p` | Minimum state budget `q` | Fixed list at the minimum |
| --- | --- | --- |
| 1–104 | Impossible | — |
| 105 | 105 | `binaryLevels 105` |
| 106 | Impossible | — |
| 107 | 107 | `binaryLevels 107` |
| 108 and above | 106 | `binaryLevels 106` |

## What the table means

Fix positive integers `p` and `q`. The [decoder](../rational-proposal/Proposal.lean)
accepts canonical positive reduced ASCII fractions with at most 32
decimal digits per component. On decoded inputs `1/4 ≤ c < 1/2`,
a [nearest selector](../rational-proposal-ties/ProposalTies.lean)
`R : ℚ → ℤ` satisfies `|2^(p+1) c − R c| ≤ 1/2`. It may choose either
endpoint independently at each tie. The rounded bound `R c / 2^(p+1)`
may reach `1/2`. The theorem places no condition on other inputs.

For each such selector, `NumSpec.Edge.mixedPrecision_iff` in
[MixedPrecision.lean](MixedPrecision.lean) says the following property
holds exactly when the table gives a minimum at most `q`.

```text
∃ xs, BinaryStates xs q ∧
  ∀ arg c, unpackProposal arg = some c → 1/4 ≤ c → c < 1/2 →
    (HoldsOn ⟨Paper.localFlux, (R c : ℚ) / 2^(p+1)⟩ xs ↔
      (⟨Paper.localFlux, c⟩ : Claim).holds)
```

Choose the list once before seeing the input. Each state has magnitude
`m · 2^e` with natural `m < 2^q` and its own unrestricted integer exponent.
Both bit counts include the leading bit. [HoldsOn](../rational-levels/Levels.lean)
uses ordered pairs of triples from the list at the rounded CFL bound.
The [original claim](../Checker.lean) uses all real triples at the exact
input. Both quantify over all positive real step ratios. Arithmetic and
comparisons after proposal rounding are exact. This result does not
analyze floating point evaluation of the solver.

`binaryLevels_mixed` supplies the three states `[−x, x, 1]` with
`x = 1 − 2^(−r)` at each minimum `r`. Larger budgets can keep this list.
`nearestSharedPrecision_iff` sets `q = p` and gives exactly
`p = 105 ∨ 107 ≤ p` for arbitrary nearest selectors.

## Proof

Write `L = 10^32 − 1`. The [real threshold](../rational-gap/Gap.lean)
is `a = 1/3`, the [decoded failure gap](../rational-refutation/Refutation.lean)
puts every failing input at or above `g = (1 + 1/L)/3`, and the decoded
[height proposal](../rational-probe-height/ProbeHeight.lean)
`h = L/(3(L − 1))` fails.

* At 1 through 104 bits and at 106 bits, `nearestProposal_collision`
  gives `R a = R h`. Substitution makes the two finite propositions
  identical on any list. Their real verdicts differ. This argument
  needs no decision procedure for `HoldsOn`.
* At every successful precision, `NearestProposal.agrees` gives the
  [upward index](../rational-proposal-rounding/ProposalRounding.lean)
  throughout the decoded binade. Write `C(c) = proposalCell p c` for
  its monotone rounded value. At 105 and 107 bits,
  [binaryLevels_shared](../rational-shared-precision/SharedPrecision.lean)
  gives the list at `r = p`.
* The [binary cutoff](../rational-binary/Binary.lean) is
  `T(s) = 2^s/(3 · 2^s − 2)`. The list `binaryLevels s` passes precisely
  up to that cutoff for positive `s`. For `p ≥ 108` we prove
  `C(a) ≤ T(106) < C(g)`. Monotonicity then settles all decoded
  inputs with the same 106-bit list.
* For **every** list of at most `s` bits per state, `local_binary_safe`
  guarantees a pass up to `T(s)`. At every successful precision
  `C(h) ≤ T(r − 1)`. If `q < r`, `BinaryStates.mono` therefore forces
  a pass at this decoded failure, regardless of list length.

Lean checks the boundary inequalities at 105, 107 and 108 by
`decide +kernel`. For `p ≥ 109`, `proposalIndex_nearest` bounds
`|c − C(c)|` by `ε = 2^(−111)`. The remaining comparisons reduce to
`a + ε ≤ T(106) < g − ε` and `h + ε ≤ T(105)`.

The budget distinction matters even for a true proposal.
`binaryLevels_overspecified` shows that at `p = 108`, the rounded
`1/3` passes on `binaryLevels 106` and fails on `binaryLevels 109`.
Both lists fit a 109-bit budget.

## Offline replay

From the repository root, use the installed [pinned toolchain](../../../lean/lean-toolchain)
and set `LEAN_PACKAGES` to the absolute directory holding its prebuilt
packages. For local packages run

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-mixed-precision/replay.py
```

The [driver](replay.py) reuses the [fixed prefix](../rational-fixed-witness/replay.py).
It reconstructs both complete modules and both expected transcripts
from their stages and requires byte equality with the parent drivers.
The [shared replay](../rational-shared-precision/replay.py) contains
fixed, binary, proposal, grid and shared stages in order. The
[ties replay](../rational-proposal-ties/replay.py) contains the same
fixed and proposal stages followed by ties. Only the verified ties
suffix is appended to the shared replay. Duplicate reports and
evaluations are rejected.

| Stage | Axiom reports | Evaluations |
| --- | ---: | ---: |
| Shared replay | 501 | 279 |
| Ties suffix | 15 | 12 |
| Mixed precision | 8 | 11 |
| Total | 524 | 302 |

One `lean -j1 -DwarningAsError=true --stdin` invocation must exit zero
with empty stderr and exactly the expected ordered stdout. All eight
new declarations, including the four private lemmas, report only
`propext`, `Classical.choice` and `Quot.sound`. The proofs rely on the
kernel, pinned libraries and these axioms. Their physical interpretation
assumes the stated decoder, flux and CFL definitions.

The controls additionally trust the local sources and fixtures,
Python assembly, Lean evaluation and process transport. Python
`Fraction` computes the cells of `a`, `h` and `g` and the cutoffs at
the minimum and one bit below for `p = 105, 107, 108, 109, 110`.
It also checks the 109-bit list at `p = 108`. Each case compares the
predicted verdicts at rounded `a` and `h` with
[searchQuadratic](../rational-quadratic/Quadratic.lean). These checks
supply no premises to the proofs.

## Source trees

Both original tips are direct children of
`d25ff89816f6fe7b62ce6d5f63d5a6ed2dd91710`. The directory trees
under `research/numspec-semantics` match the originals after applying
the ties change as `3110349fe1fab214d0c73a49d9d3665a0fb757a8` on the
shared tip.

| Directory | Original tip | Directory tree |
| --- | --- | --- |
| rational-shared-precision | `5b226ac1525935e5768aec72b851b0ddba4b07a6` | `79059829ceedc2cfa6a05290a7f8b02e96344e35` |
| rational-proposal-ties | `bb460a831c51f0d88006028db6499a62e6b4d645` | `7177a6fc5e0551882ebb974fa264b09f2e8d422d` |
