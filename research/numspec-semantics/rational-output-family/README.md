# One more output bit can hide a strict drop

For each precision `p` from 1 through 104, [OutputFamily.lean](OutputFamily.lean)
gives a compact local Rusanov witness. Fix `p` before seeing the
[decoded proposal](../rational-proposal/Proposal.lean). Keep that witness
unchanged when comparing the two precisions.

With `r = 1/(3x)`, the ordered triples are `u = (−x, x, −x)` and
`v = (−x, y, −x)`. By `outputFamily_values` and
`outputFamily_reversal`, their [exact updates](../Checker.lean) satisfy

```text
A = H(u) = x/3
B = H(v) = A − r(y − x)²
1/4 < B < A < 1/2
```

`outputFamily_reversal` uses [proposalIndex](../rational-proposal-rounding/ProposalRounding.lean)
directly. It rounds only the final outputs to nearest with ties upward.
At `p` significant bits, including the leading bit, the index is
`floor(2^(p+1) z + 1/2)`.

| Precision | Index of B | Index of A |
| --- | --- | --- |
| `p` | `2k + 1` | `2k + 2` |
| `p + 1` | `4k + 3` | `4k + 3` |

Here `k = floor(2^p / 4)`. By `outputFamily_midpoint`,
`2^(p+2) A = 4k + 3`. Thus A lies halfway above an odd index at
`p` bits and exactly on the finer grid. B lies just below A, close
enough to share its finer index. This result leaves open what happens
beyond 104 and makes no claim about a full floating-point solver.

## Why the same witness works across proposals

`outputFamily_fields` proves the [compact limits](../rational-compact/Compact.lean)
on the absolute numerator and denominator of each fraction. Each state
allows 32 decimal digits per field and the step ratio allows 33.
For `p ≥ 4`, set `a = 3(2^p + 3)` and `x = a/2^(p+2)`. The choice
`y = (a·2^(104−p) − 3)/(2^106 − 4)` gives
`y/x − 1 = 36/(a(2^106 − 4))`. The first three precisions use separate
rational pairs.

For every case, `outputFamily_gap` puts `r y` strictly below
`L = (1 + 1/(10^32 − 1))/3`. The kernel checks both CFL boxes at L.
Every decoded proposal above [the sharp threshold](../rational-gap/Gap.lean)
of `1/3` is at least L by [refutation_gap](../rational-refutation/Refutation.lean).
Widening the boxes to that proposal preserves the witness. Conversely,
checker soundness turns any successful check into a refutation. Thus
`outputFamily_check_iff` relates the physical check to failure of the
real claim in both directions.

## Offline replay

From the repository root, use the [pinned toolchain](../../../lean/lean-toolchain)
and set `LEAN_PACKAGES` to the absolute directory of prebuilt packages.
For local builds run

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-output-family/replay.py
```

[The driver](replay.py) extends the [parent replay](../rational-canonical-precision/replay.py)
once. It requires 541 distinct ordered axiom reports and 325 distinct
evaluations, exact stdout, empty stderr and a successful exit from
`lean -j1 -DwarningAsError=true --stdin`. All nine new reports list
only `propext`, `Classical.choice` and `Quot.sound`.

Lean checks all 104 cases with `decide +kernel`. Independent Python
`Fraction` controls evaluate both interface fluxes for every case and
compare the witnesses, outputs and indices with Lean at 1, 2, 3, 4, 53
and 104 bits. These controls supply no proof premises.
