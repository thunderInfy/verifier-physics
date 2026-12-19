# When the rounded three-state test is exact

For local Rusanov, a state budget can be large enough for a correct
fixed list even when using every bit gives the wrong verdict.
[`canonicalPrecision_iff`](CanonicalPrecision.lean) classifies the
particular list `binaryLevels q = [−x, x, 1]` with `x = 1 − 2^(−q)`.
For positive proposal and state precisions `p, q`, it works exactly when
both conditions hold.

1. [Some fixed list](../rational-mixed-precision/MixedPrecision.lean)
   works within budget `q`.
2. Either `q ≤ p` or `p` is odd.

| Proposal bits `p` | Budgets `q` for some fixed list | Exact choices of `q` for `binaryLevels q` |
| --- | --- | --- |
| 104 | None | None |
| 105 | ≥ 105 | ≥ 105 |
| 106 | None | None |
| 107 | ≥ 107 | ≥ 107 |
| 108 | ≥ 106 | 106–108 |
| 109 | ≥ 106 | ≥ 106 |
| 110 | ≥ 106 | 106–110 |

No list works for `1 ≤ p ≤ 104`. For all `p ≥ 108`, a budget
of at least 106 suffices. For even `p`, the canonical list also needs `q ≤ p`.

## What is compared

Fix any [nearest selector](../rational-proposal-ties/ProposalTies.lean)
`R : ℚ → ℤ`. For every [decoded](../rational-proposal/Proposal.lean)
canonical positive reduced ASCII fraction `1/4 ≤ c < 1/2` with at most
32 decimal digits per component, require `|2^(p+1) c − R c| ≤ 1/2`.
Either choice is allowed at each tie. Correctness means that on every
such input, [`HoldsOn`](../rational-levels/Levels.lean) at the rounded
bound `R c / 2^(p+1)` agrees with the [real claim](../Checker.lean)
at the original `c`.

The list is fixed before seeing the input. [Binary states](../rational-binary/Binary.lean)
have magnitude `m · 2^e` with natural `m < 2^q` and an unrestricted
integer exponent `e` for each state. Both precisions include the leading bit.
The finite test uses ordered pairs of triples drawn from the list.
The real claim uses all real triples. Both quantify over all positive
real step ratios subject to the CFL box. Arithmetic after proposal
rounding is exact. This does not model machine evaluation of the flux.

## Why extra bits can hurt

At `p = 108`, a 109-bit budget permits reusing `binaryLevels 106`.
Replacing it with `binaryLevels 109` rejects the true input `1/3`.
The [real threshold](../rational-gap/Gap.lean) is exactly `1/3`.
Rounding moves the bound up to `1/3 + 1/(3 · 2^109)`, above the
109-bit list's cutoff. The witness needs the larger CFL box at
the rounded input. At the original bound, the same step ratio and
triples cannot satisfy all the box constraints.

* `binaryLevels_iff_forall` proves that for **any** rational bound,
  passing on the canonical list is equivalent to passing on every
  list in budget. The [binary cutoff](../rational-binary/Binary.lean)
  guarantees this without any rounding assumption.
* A correct canonical list witnesses `mixedPrecision_iff`, forcing
  `p ≥ 105`. Hence `NearestProposal.agrees` identifies the selected
  index at the decoded third with the ties-up index. By the
  [cell limit](../rational-cell-limit/CellLimit.lean), passing there
  requires `q ≤ p ∨ p % 2 = 1`.
* Conversely, a canonical pass implies a pass on the correct list
  supplied by the mixed theorem, hence the real claim. For a true
  claim, selector agreement and `binaryLevels_cell_no_false_positives_iff`
  give the canonical pass under the same parity condition.

## Offline replay

From the repository root with the [pinned toolchain](../../../lean/lean-toolchain)
installed, set `LEAN_PACKAGES` to the absolute directory of prebuilt
packages. For local packages run

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-canonical-precision/replay.py
```

The [driver](replay.py) checks both parent modules and expected
transcripts byte for byte. It keeps the [shared prefix](../rational-shared-precision/replay.py)
once (501 reports and 279 evaluations), then the
[mixed extensions](../rational-mixed-precision/replay.py) and
[cell extension](../rational-cell-limit/replay.py) in order (530 and 310
in total). The final 532 distinct reports and 319 distinct evaluations
must match stdout exactly in one `lean -j1 -DwarningAsError=true --stdin`
run with zero exit status and empty stderr.

The proofs rely on the Lean kernel, pinned libraries and the stated
definitions. Both new reports list only `propext`, `Classical.choice`
and `Quot.sound`. Replay also trusts local sources and fixtures,
Python assembly, Lean evaluation and process transport. Nine independent
`Fraction` controls compare cutoff predictions with
[`searchQuadratic`](../rational-quadratic/Quadratic.lean) for
`p = 108, 109, 110` at `q = p, p + 1, 112`. They check the exact third
and compare the two lists at the rounded third and rounded
[height proposal](../rational-probe-height/ProbeHeight.lean).
The controls supply no proof premises.
