# The fixed witness minimum stops growing at 106

For a positive ceiling N the exact minimum is **min(N, 106)**. A single
list for **all positive precisions** has minimum length **106**.
[OutputSaturation.lean](OutputSaturation.lean) proves both statements in
`NumSpec.Edge` as `output_minimum_saturation` and `output_minimum_all`.

Choose the list before both precision and [decoded proposal](../rational-proposal/Proposal.lean).
For every precision in range and every decoded value, at least one member
must pass [checkOutput](../rational-output/Output.lean) exactly when the
real local Rusanov monotonicity claim fails. Each position counts, including
repetitions. [CompactOutputCover](../rational-output-minimum/OutputMinimum.lean)
requires both triples to have reduced numerator magnitudes and denominators
below `10^32` and both step fields below `10^33`.

All guards and [update arithmetic](../Checker.lean) are exact. Round only
the two completed outputs on the [uniform grid](../rational-proposal-rounding/ProposalRounding.lean)
with index `Iₚ(z) = floor(2^(p+1) z + 1/2)`. Ties go upward and grid
spacing is independent of magnitude. The lower bound concerns only this
fixed disjunction. It places no restriction on generating witnesses
adaptively or testing the [exact threshold](../rational-gap/Gap.lean) directly.

## Why 106 positions are necessary

Use the single false decoded [height proposal](../rational-probe-height/ProbeHeight.lean)
`c = M/(3(M − 1))` with `M = 10^32 − 1`. Through 105, the
[earlier uniqueness proof](../rational-output-minimum/OutputMinimum.lean)
already rules out two hits by the same witness. Suppose a witness hits
at p below 106 and also at 106. Write r for its step and D for the
difference `H(u) − H(v)`.

1. Each hit separates two indices. On the finer grid the two
   [separating boundaries](../rational-output-cover/OutputCover.lean)
   have opposite parity, so `2^108 D > 1`. The
   [sharp bound](../rational-drop-envelope/DropEnvelope.lean)
   `8rD ≤ (3c − 1)²` then gives `rM ≤ 41/100`. Also `rM > 1/3`,
   since otherwise the compact states would give an exact counterexample
   at the true threshold `1/3`.
2. Keep the center of v and replace both neighbors by those of u.
   Flux monotonicity makes this update no larger. Both strict index
   comparisons survive, and the widened drop still exceeds `2^(−108)`.
   By the [center difference](../rational-three/Three.lean) the new drop
   is the mean of two side contributions. Each side S satisfies
   `8rS ≤ (3c − 1)²`, hence `S < 3M(3c − 1)²/8 < 2/2^108`.
   Neither side can supply the required sum alone, so both are positive.
3. Apply [rigid_side](../rational-rigid-side/RigidSide.lean) at each
   neighbor. The ordered centers force the same sign on both sides.
   The resulting pair has one of the following forms.

| u | Modified v |
| --- | --- |
| `(−x, x, −x)` | `(−x, x+1, −x)` |
| `(x, −x−1, x)` | `(x, −x, x)` |

The lemma `compact_heightProposal_reduction` preserves the comparisons
at p and 106 for the **same row**. It assumes no step field limits.
Here x is positive with numerator below `10^32`. The faster center has
magnitude `x+1 ≤ M` by its numerator bound and denominator at least one.
Its box guard gives `r(x+1) ≤ c`. In both rows `2^108 (r(3x+1) − 1) > 1`.

Now use only the step denominator bound. [quantized_step](../rational-quantized-step/QuantizedStep.lean)
forces `x = M−1` and `r = 1/(3x)`. This exceptional drop really exceeds
`2^(−108)`, but `quantized_step_106` gives equal indices in either row.
This contradicts the preserved strict comparison.

Thus `compact_heightProposal_unique_106` needs no step numerator bound.
Choosing a hit for each precision 1 through 106 defines an injection
from `Fin 106` into list positions. This proves the lower bound for
every ceiling at least 106 and for the simultaneous cover.

## Attainment and checks

Through 105 use [output_minimum](../rational-output-minimum/OutputMinimum.lean).
For larger ceilings the same [outputList106](../rational-output-all/OutputAll.lean)
works for every N. It appends two tail entries to the first 104
[family members](../rational-output-family/OutputFamily.lean).

The [replay](replay.py) uses Python `Fraction` to evaluate both interface
fluxes for each triple and check all 106 × 108 comparisons at c. The
expected hit positions are one-based.

| Precision | Positions |
| --- | --- |
| 1 through 104 | p alone |
| 105 | 106 |
| 106 | 105 |
| 107 | 106 |
| 108 | 105 and 106 |

Lean checks the list positions at 1, 53 and 104 through 108. Both
implementations check the exceptional pair in each orientation, including
the wide drop, the hit at 105 and the collision at 106.

## Offline replay and trust

From the repository root use the installed [pinned toolchain](../../../lean/lean-toolchain)
and set `LEAN_PACKAGES` to the absolute prebuilt package directory.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-output-saturation/replay.py
```

The driver compares each complete parent module and transcript with the
[minimum prefix](../rational-output-minimum/replay.py) plus its exact stage.
It keeps that prefix once with 601 reports, 404 evaluations and 62,173
transcript bytes. Appending rigidity, quantized step and all-precision
coverage in order gives 626 reports, 441 evaluations and 65,145 bytes.
The driver pins the combined parent transcript digest and rejects duplicate
reports and evaluations.

The final inventory contains 635 reports and 450 evaluations. All nine
new declarations, including four private helpers, report only `propext`,
`Classical.choice` and `Quot.sound`. The [verifier](../rational-diagnosis/replay.py)
requires successful `lean -j1 -DwarningAsError=true --stdin`, exact stdout
and empty stderr. Lean checks the proofs in one module so private helpers
are available. The numerical controls supply no proof premises.
