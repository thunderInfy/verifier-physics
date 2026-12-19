# Shared precision for local Rusanov

**105 bits work, 106 fail, and every precision from 107 onward works.**
At 105 bits rounding the proposal lets three states detect a failure
that every 105-bit list misses at the exact input. At 106 bits rounding
makes two opposite verdicts indistinguishable.

[SharedPrecision.lean](SharedPrecision.lean) proves the following results
in `NumSpec.Edge` for natural `p ≥ 1`.

| Bits | Exact-input list | Cell-only predictor | List tested at the cell |
| --- | --- | --- | --- |
| 104 | No | No | No |
| 105 | No | Yes | Yes |
| 106 | Yes | No | No |
| 107 | Yes | Yes | Yes |

* `sharedPrecision_iff` characterizes the last column by `p = 105 ∨ 107 ≤ p`.
  The list is fixed before the proposal is supplied.
* `exactAndPredictor_iff` characterizes the conjunction of the first two
  possibilities by `107 ≤ p`. [CapturesLocal](../rational-probe/Probe.lean)
  asks for a list tested at **every exact decoded bound**. The predictor
  independently reports failure from the integer cell index throughout
  the critical binade. The [state precision theorem](../rational-binary/Binary.lean)
  requires at least 106 bits for the list, and `BinaryStates.mono` carries
  the 106-bit list to all higher precisions. The [predictor theorem](../rational-proposal-rounding/ProposalRounding.lean)
  excludes 106 itself. At 105 the composed test only needs the list to
  give the right answers **after** moving the bounds onto the grid.

## Exact question

The [decoder](../rational-proposal/Proposal.lean) takes canonical positive
reduced ASCII fractions with at most 32 decimal digits per component.
For decoded `1/4 ≤ c < 1/2`, count the leading bit in `p` and set

```text
K = 2^p                     x = 1 − 1/K
I(c) = floor(2K c + 1/2)    C(p,c) = I(c)/(2K)
```

This is nearest rounding with ties upward. The result can reach `1/2`.
The last column asks whether some list `xs` with `BinaryStates xs p`
satisfies, for every such input,

```text
HoldsOn ⟨Paper.localFlux, C(p,c)⟩ xs  ↔  (⟨Paper.localFlux, c⟩ : Claim).holds.
```

Each state has magnitude `m · 2^e` with natural `m < K` and unrestricted
integer `e`. [HoldsOn](../rational-levels/Levels.lean) tests ordered pairs
of triples from the list, while the [original claim](../Checker.lean)
ranges over all real triples. Both quantify over all positive real step
ratios and impose the CFL box at their respective bounds. Only the
proposal on the left is rounded. All arithmetic and output comparisons
are exact. No exponent cap or floating point solver is modeled.

## Why the composition works

For `p ≥ 2`, `binaryLevels_cell_iff` specializes the [grid theorem](../rational-grid-cut/GridCut.lean)
at `K = 2^p ≥ 4`. The [three-state cutoff](../rational-three/Three.lean)
for `binaryLevels p = [−x, x, 1]` is `T = 1/(1 + 2x) = K/(3K − 2)`.

```text
I(1/3)/(2K) ≤ T < (I(1/3) + 1)/(2K)
HoldsOn at C(p,c) on these states  ↔  I(c) ≤ I(1/3)
```

At the working precisions, `binaryLevels_shared` supplies representability
and uses `roundedRefutes_iff` to turn this calibrated comparison into the
original real verdict. Calibration relies on the [decoded failure gap](../rational-refutation/Refutation.lean).
Every failing decoded input is at least `(1 + 1/(10^32 − 1))/3`.
The [real threshold](../rational-gap/Gap.lean) itself is `1/3`.

For necessity take the decoded inputs `1/3` and
[`heightProposal`](../rational-probe-height/ProbeHeight.lean), written as

```text
h = 33333333333333333333333333333333/99999999999999999999999999999998.
```

The original claim holds at the first input and fails at the second.
For `1 ≤ p ≤ 104` and for `p = 106`, `proposalIndex_collision` gives
identical cells. Substitution makes the two finite propositions identical
on any fixed list, without assuming decidability of `HoldsOn`. This also
handles `p = 1`, where the grid theorem's cutoff comparison can fail.

## The reversal on the same family

`heightProposal_reversal` proves all the verdicts below in Lean.

| Bits | Finite at h | Finite at C(p,h) | Real at h |
| --- | --- | --- | --- |
| 105 | Pass | Fail | Fail |
| 106 | Fail | Pass | Fail |

At 105 we have `h < T < C(p,h)`. A violation in the enlarged CFL box
alone would not imply failure at the original bound. The equivalence
proved above justifies that inference for these decoded inputs. At 106
we have `1/3 < C(p,1/3) = C(p,h) < T < h`. Both finite checks at that
cell pass. Evaluating the real claim at the cell would reject even the
true input `1/3`.

## Offline replay and trust

From the repository root, set `LEAN_PACKAGES` to the absolute directory
of prebuilt packages for the installed [pinned toolchain](../../../lean/lean-toolchain).
For local builds use `LEAN_PACKAGES="$PWD/lean/.lake/packages"`.

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-shared-precision/replay.py
```

The [driver](replay.py) builds the [fixed witness prefix](../rational-fixed-witness/replay.py)
once. It supplies those same bytes to the [binary](../rational-binary/replay.py),
[proposal](../rational-proposal-rounding/replay.py) and [grid](../rational-grid-cut/replay.py)
drivers. It compares each complete module and expected transcript with
the prefix plus the independently reconstructed stage, then appends each
stage once in that order. Duplicate checks are rejected.

| Stage | Axiom reports added | Evaluations added |
| --- | --- | --- |
| Fixed witness and dependencies | 464 | 235 |
| Binary | 16 | 15 |
| Proposal | 10 | 12 |
| Grid | 5 | 5 |
| Shared precision | 6 | 12 |
| Total | 501 | 279 |

One `lean -j1 -DwarningAsError=true --stdin` invocation must exit zero
with empty stderr and exactly the ordered expected stdout. The six new
reports cover the definition and every theorem. Each lists only
`propext`, `Classical.choice` and `Quot.sound`. The proofs rely on the
kernel, pinned libraries and reported axioms. The interpretation assumes
the supplied decoder, flux and CFL definitions.

The controls additionally trust local source and fixture bytes, Python
assembly, Lean evaluation and process transport. At 1 and 104 through 108
bits, Python `Fraction` computes both cells and checks collisions and
which side of the real threshold they land on. For both inputs it predicts
the exact and rounded finite verdicts directly from `1/(1 + 2x)` and compares
them with [witness search](../rational-quadratic/Quadratic.lean). These
examples supply no premises to the universal proofs.

## Reviewed inputs

All three original commits have parent `3006aa0d4b188e77d61b62a4e6249faf3e947908`.
The transferred trees under `research/numspec-semantics` match the originals.

| Directory | Original commit | Local transfer | Tree |
| --- | --- | --- | --- |
| rational-binary | `a1ab8af5b70c0e2e7f0962642893eb1ea0c88811` | `a1ab8af5b70c0e2e7f0962642893eb1ea0c88811` | `fc40044ab282526b1b467ec0322dfec0f144e808` |
| rational-proposal-rounding | `d67004dc077602668841b7d4cd25d99700cbea60` | `37a162db4ec498806c3cc026d98555ecd6a7929c` | `272376692bc610e32c7f438e89812a48e9f9b98a` |
| rational-grid-cut | `1f64c97a9d2122a25849c0d791cd103bfbf83d34` | `d25ff89816f6fe7b62ce6d5f63d5a6ed2dd91710` | `f4c0d6ae42593a69f026e13122fe6e2ace21e4f8` |
