# The 104-bit ceiling for compact x/3 midpoint reversals

For `p ≥ 1`, [compactOutput_midpoint_iff](OutputFamily.lean) proves that
a single witness with the following properties exists **iff `p ≤ 104`**.

- Both state triples fit the 32-digit field limits and the step ratio
  fits the 33-digit limits.
- Both exact local Rusanov outputs lie in `[1/4, 1/2)`. The first output
  `A` equals the first triple's center `x` divided by three and lies
  exactly halfway between adjacent grid points at precision `p`.
- For every [decoded proposal](../rational-proposal/Proposal.lean),
  [checkOutput](../rational-output/Output.lean) at `p` bits returns true
  iff the real monotonicity claim fails. At `p + 1` bits it always
  returns false.

Choose [outputFamily](OutputFamily.lean) at `p` before seeing the proposal.
`outputFamily_checkOutput` gives both verdicts for that same witness.
The [compact limits](../rational-compact/Compact.lean) apply to the
absolute numerator and denominator of each reduced fraction. Fitting
these fields alone does not establish acceptance by the depth-limited
prefix checker.

## Why the ceiling is sharp

Suppose `2^(p+2) (x/3) = 2j + 1` for an integer `j`. Multiplying by
three gives `2^(p+2) x = 2(3j + 1) + 1`. Thus
[proposalTie_den](../rational-proposal-ties/ProposalTies.lean) gives
`x.den = 2^(p+2)`. Since `2^106 < 10^32 ≤ 2^107`, the strict denominator
limit forces `p ≤ 104`. The proof of `proposalTie_div_three_bound`
requires no binade assumption on `x`.

The construction below attains every precision from 1 through 104.
The ceiling concerns the exact midpoint condition with `A = x/3`.
It gives no general bound on other witnesses or on a floating-point solver.

## How one more bit hides a strict drop

With `r = 1/(3x)`, the ordered triples are `u = (−x, x, −x)` and
`v = (−x, y, −x)`. By `outputFamily_values` and
`outputFamily_reversal`, their [exact updates](../Checker.lean) satisfy

```text
A = H(u) = x/3
B = H(v) = A − r(y − x)²
1/4 < B < A < 1/2
```

The proposal, states, guards and all intermediate arithmetic stay exact.
Round each final output once to nearest with ties upward. At `p`
significant bits, including the leading bit, the
[grid index](../rational-proposal-rounding/ProposalRounding.lean)
is `floor(2^(p+1) z + 1/2)`.

| Precision | Index of B | Index of A |
| --- | --- | --- |
| `p` | `2k + 1` | `2k + 2` |
| `p + 1` | `4k + 3` | `4k + 3` |

Here `k = floor(2^p / 4)`. By `outputFamily_midpoint`,
`2^(p+2) A = 4k + 3`. At `p` bits the midpoint's lower index `2k + 1`
is odd, so ties to even also select `2k + 2`. On the finer grid A is
exactly representable and B lies just below it. For all 104 members,
`outputFamily_even_reversal` proves the strict comparison at `p` and
equality at `p + 1` using [evenProposalIndex](../rational-proposal-ties/ProposalTies.lean).

## Why the same witness works across proposals

For `p ≥ 4`, set `a = 3(2^p + 3)` and `x = a/2^(p+2)`. The choice
`y = (a·2^(104−p) − 3)/(2^106 − 4)` gives
`y/x − 1 = 36/(a(2^106 − 4))`. The first three precisions use separate
rational pairs. `outputFamily_fields` proves the field limits in all cases.

For every case, `outputFamily_gap` puts `r y` strictly below
`L = (1 + 1/(10^32 − 1))/3`. The kernel checks both CFL boxes at L.
Every decoded proposal above [the sharp threshold](../rational-gap/Gap.lean)
of `1/3` is at least L by [refutation_gap](../rational-refutation/Refutation.lean).
Widening the boxes to that proposal preserves the witness. Conversely,
checker soundness turns any successful check into a refutation. Thus
`outputFamily_check_iff` relates the physical check to failure of the
real claim in both directions.

The [comparison theorems](../rational-output-comparison/OutputComparison.lean)
`checkOutput_iff_boundary` and `proposalIndex_lt_iff_boundary` reduce the
rounded verdict to that physical check and a strict index drop. The drop
holds at `p` and disappears at `p + 1`.

## Offline replay

From the repository root, use the [pinned toolchain](../../../lean/lean-toolchain)
and set `LEAN_PACKAGES` to the absolute directory of prebuilt packages.
For local builds run

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-output-family/replay.py
```

[The driver](replay.py) runs the full [comparison replay](../rational-output-comparison/replay.py)
once and checks its 556 reports and 353 evaluations before appending the
family. The combined inventory requires 569 distinct ordered axiom reports
and 372 distinct evaluations. All 13 family reports list only `propext`,
`Classical.choice` and `Quot.sound`. The driver requires exact stdout,
empty stderr and a successful exit from `lean -j1 -DwarningAsError=true --stdin`.

Lean checks all 104 cases with `decide +kernel`. Independent Python
`Fraction` controls evaluate both interface fluxes and use `round` for
ties to even on both outputs at both precisions. At 1, 2, 3, 4, 53 and
104 bits, the replay compares witnesses, outputs and indices with Lean
and evaluates both verdicts for the decoded true claim at `1/3` and
false claim at `1/2`. It also checks the powers of two bracketing
`10^32`. These controls supply no proof premises.
