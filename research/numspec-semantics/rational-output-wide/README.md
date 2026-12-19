# One extra step denominator digit saves one witness

A single list of **105** witnesses suffices for every positive precision
when the reduced step denominator may have 34 decimal digits. No shorter
list works, even with more denominator digits. The first saving occurs at
precision ceiling 106.

| Step denominator | Ceiling N ≥ 105 | All positive precisions with one list |
| --- | --- | --- |
| Below `10^33` | `min(N, 106)` | 106 |
| Below `10^d` for any d ≥ 34 | 105 | 105 |

## What varies

[OutputWide.lean](OutputWide.lean) defines `OutputCoverBelow D N ws` in
`NumSpec.Edge`. A list is fixed before choosing a precision from 1 through N
or a [decoded proposal](../rational-proposal/Proposal.lean). At least one
member must pass [checkOutput](../rational-output/Output.lean) exactly when
the local Rusanov monotonicity claim fails. Repetitions count as positions.
Both triples keep reduced numerator magnitudes and denominators below
`10^32`. The step numerator magnitude stays below `10^33`. Only the step
denominator bound `den < D` changes.

At `D = 10^33`, `outputCoverBelow_iff` holds by definition.
The first row follows from the [existing minima](../rational-output-saturation/OutputSaturation.lean)
`output_minimum_saturation` and `output_minimum_all` via
`output_minimum_below_33` and `output_minimum_below_33_all`.

The second row is a counterfactual field budget. It leaves the file
format and checker policy unchanged and implies nothing about file
acceptance or machine solvers. Arithmetic and guards are exact. Only the
two completed [updates](../Checker.lean) are rounded, using the
[uniform grid](../rational-proposal-rounding/ProposalRounding.lean)
`Iₚ(z) = floor(2^(p+1) z + 1/2)` with ties upward.

## Why the last position suffices

`outputWithTail` appends one witness to members 1 through 104 of
[outputFamily](../rational-output-family/OutputFamily.lean).
`outputWithTail_length` counts the positions. For any cap at least
`10^33`, `outputWithTail_cover` needs only the last witness's field
bounds and its decoded equivalence at every p ≥ 105.

For `outputWide`, take `M = 10^32 − 1`, `x = M − 3`, `y = x + 1`,
`u = (−x, x, −x)` and `v = (−x, y, −x)`. The step `r = 18/(54x + 1)`
has reduced numerator 18 and a 34-digit denominator. The triples are
compact and ordered, r is positive and both guards hold at
`(1 + 1/M)/3`. Every false decoded proposal exceeds 1/3, so
[refutation_gap](../rational-refutation/Refutation.lean) puts it at or
above this guard bound.

The exact output drop is `H(u) − H(v) = 17/(54x + 1) > 2^(−108)`.
At 105 and 106, `decide +kernel` verifies the two strict index comparisons.
From 107 onward the drop exceeds one grid spacing. Adding the same
half-unit offset and taking floors preserves a difference of at least one
index. Thus `outputWide_checkOutput_iff` covers every decoded false claim
from 105 onward. `checkOutput_sound` excludes false positives.

`outputWide_cover` uses `OutputCoverBelow.mono` to lift the 34-digit
construction to every d ≥ 34. `outputWide_iff` states the result directly
for every positive precision. For the lower bound, `heightProposal_missed`
supplies one [false decoded claim](../rational-probe-height/ProbeHeight.lean).
Covering it through 105 already needs 105 positions by
[compact_heightProposal_cover_length](../rational-output-minimum/OutputMinimum.lean),
which uses only the state bounds. This gives `output_minimum_wide` for
each N ≥ 105 and `output_minimum_wide_all` with one list for every N.

## Offline replay

From the repository root use the installed [pinned Lean toolchain](../../../lean/lean-toolchain)
and set `LEAN_PACKAGES` to the absolute directory of prebuilt packages.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-output-wide/replay.py
```

The [driver](replay.py) keeps the [saturation replay](../rational-output-saturation/replay.py)
once as the exact prefix. It checks 635 reports, 450 evaluations and
66,249 transcript bytes with SHA-256
`0262099da537d86761dc1b5dd6121d475f6c65f08c17445d7eaa6688569869a4`.
It checks counts and rejects duplicates in the prefix, new stage and
combined module. The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` and requires success, exact
stdout and empty stderr.

Python `Fraction` controls evaluate both interface fluxes for each triple.
The expected differences `Iₚ(H(u)) − Iₚ(H(v))` at 104 through 108 are
0, 1, 1, 1 and 2. Lean compares both exact outputs and both indices.
Further checks cover the step fields, the true proposal 1/3 and the
false height proposal. For this witness's reduced denominator b the
strict comparison fails at D = b and succeeds at D = b + 1. This tests
only this witness and makes no claim of an optimal integer cutoff.

The new stage adds 20 reports and 9 evaluations for a total of 655 reports
and 459 evaluations. All 20 new declarations, including the private gap
lemma, report only `propext`, `Classical.choice` and `Quot.sound`. The
combined transcript has 68,264 bytes and SHA-256
`65243e2e5122d089a5e2fdb6165ebf98ad01b5407dad33f6558a1fb5f5fe55c2`.
