# One fixed witness from precision 105

[DenominatorWitness.lean](DenominatorWitness.lean) proves two results in
`NumSpec.Edge` for the local Rusanov flux.

* `heightProposal_isLeast_false` identifies the least [decoded proposal](../rational-proposal/Proposal.lean)
  whose real monotonicity claim fails.
* `denominatorWitness_checkOutput_iff` proves that for every natural
  `p ≥ 105` and every decoded value `c`, [checkOutput](../rational-output/Output.lean)
  on the same witness returns true exactly when the claim at `c` fails.

Both state triples are [compact](../rational-compact/Compact.lean).
The reduced step denominator exceeds `10^33`. The result concerns the
mathematical output checker and makes no optimality or list length claim.

## Least false decoded value

Write `M = 10^32 − 1`. A false claim has `c > 1/3` by the
[local threshold](../rational-gap/Gap.lean). Write the decoded fraction
as `a/d` with `1 ≤ d ≤ M`. We need `d ≤ (3a − d)(M − 1)`.

If `d ≤ M − 1`, the positive integer `3a − d` is at least one.
If `d = M`, it is divisible by three and hence at least three.
In either case `M d ≤ 3a(M − 1)`. Thus `heightProposal_le_of_false`
gives `heightProposal = M/(3(M − 1)) ≤ c`. Applying
[heightProposal_missed](../rational-probe-height/ProbeHeight.lean) to
the empty list supplies a decoding and failure at equality.

## Why the exact bound matters

Set `x = 97435897435897435897435897435896`, `y = x + 1` and `r = 13/D` with

```text
D = 39x + 1 = 38(M − 1) + 21 = 3799999999999999999999999999999945.
```

The triples `u = (−x,x,−x)` and `v = (−x,y,−x)` are ordered.
The largest scaled magnitude is `r y`. Since `38(M − 1) < D < 38M`,

```text
1 + 1/M < 3 r y = 1 + 38/D < 1 + 1/(M − 1).
```

So the second center strictly violates the box at the
[coarse bound](../rational-refutation/Refutation.lean) `(1 + 1/M)/3`.
Both triples fit at `heightProposal`, hence at every false decoded value.

## Output separation

For either center `z`, the two [interface fluxes](../Checker.lean)
give the update `z − r z(z + x)`. The exact outputs `A = H(u)` and
`B = H(v)` satisfy `A − B = r(3x + 1) − 1 = 12/D`.

All guards and arithmetic are exact until the completed outputs are
rounded on a [uniform absolute grid](../rational-proposal-rounding/ProposalRounding.lean).
The index is `floor(2^(p+1) z + 1/2)`, with ties upward.
At 105 and 106, `decide +kernel` checks the two strict index comparisons
directly. For every `p ≥ 107`, the scaled difference is at least
`2^108 (A − B) > 1`. Adding a half to each scaled output and taking
floors therefore preserves strict separation. Together with the guards
this proves detection. The converse follows from `checkOutput_sound`.

## Offline replay

From the repository root, use the [pinned Lean toolchain](../../../lean/lean-toolchain)
and set `LEAN_PACKAGES` to the absolute directory of prebuilt dependencies.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-denominator-witness/replay.py
```

The [driver](replay.py) keeps the [minimum replay](../rational-output-minimum/replay.py)
once as the exact module and transcript prefix with 601 reports, 404
evaluations and 62,173 transcript bytes. It checks the inventories for
duplicates and adds nine axiom reports and seven evaluations, giving
610 reports and 411 evaluations. Every new declaration is checked for
the standard axioms `propext`, `Classical.choice` and `Quot.sound`.
The verifier requires `lean -j1 -DwarningAsError=true --stdin` to succeed
with exact stdout and empty stderr.

Python `Fraction` controls reconstruct the reduced step, scaled centers,
four flux evaluations, updates and rounded comparisons. Lean checks
the field and guard values, fluxes and updates, then samples decoded
`1/3`, `heightProposal`, `(M/3 + 1)/M` and `1/2` at 104, 105, 106,
107 and 256. At 104 the indices coincide. The samples supply no proof
premises.
