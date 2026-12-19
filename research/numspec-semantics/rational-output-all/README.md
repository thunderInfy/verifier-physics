# 106 fixed compact witnesses cover every positive output precision

Choose [`outputList106`](OutputAll.lean) once, before the precision or
proposal is known. For every integer `p ≥ 1` and every
[decoded proposal](../rational-proposal/Proposal.lean) with value `c`,
at least one list member passes [`checkOutput`](../rational-output/Output.lean)
exactly when the real local Rusanov monotonicity claim fails.

In `NumSpec.Edge`, `outputList106_iff` gives this equivalence directly,
without a precision cap. Together with `outputList106_length` and
`outputList106_cover (N : ℕ)`, it gives an upper bound of 106 for every
[finite cover](../rational-output-minimum/OutputMinimum.lean) as well.
We make no optimality claim.

## How the last two witnesses work

The first 104 positions use [`outputFamily p`](../rational-output-family/OutputFamily.lean)
for `1 ≤ p ≤ 104`. Append `outputTail 1` and `outputTail 2`. For each
`t ∈ {1, 2}` take

```text
M = 10^32 − 1       y = M − t       x = y − 1
d = 9x + 1          r = 3/d
u = (−x, x, −x)     v = (−x, y, −x)
```

The triples are ordered and [compact](../rational-compact/Compact.lean).
All reduced state numerator magnitudes and denominators are below `10^32`.
The positive step ratio has both fields below `10^33`. The largest scaled
magnitude is `ry`, with `3ry = 1 + 8/d < 1 + 1/M` because `d > 8M`.
Every false decoded claim has [`c > 1/3`](../rational-gap/Gap.lean)
and reduced denominator at most `M`. The integer difference between three
times the numerator and the denominator is at least one. Thus
[`3c ≥ 1 + 1/M`](../rational-refutation/Refutation.lean), so both box
guards hold. Soundness rules out hits for true claims.

For a center `z ∈ {x, y}`, both [interface fluxes](../Checker.lean) use
speed `z`. The right flux is `(z² + x²)/4 + z(z + x)/2`, and the left
flux is `(z² + x²)/4 − z(z + x)/2`. Subtracting gives the update
`z − rz(z + x)`. Substituting the centers gives

```text
A = H(u) = x(3x + 1)/d
B = H(v) = (x(3x + 1) − 2)/d
A − B = 2/d
```

On the [uniform grid](../rational-proposal-rounding/ProposalRounding.lean)
the index is `Iₚ(z) = floor(2^(p+1) z + 1/2)`. A hit requires
`Iₚ(B) < Iₚ(A)` in addition to the guards. Direct evaluation gives the
following index differences `Iₚ(A) − Iₚ(B)`.

| Witness | p = 105 | p = 106 | p = 107 | p = 108 |
| --- | ---: | ---: | ---: | ---: |
| `outputTail 1` | 0 | 1 | 0 | 2 |
| `outputTail 2` | 1 | 0 | 1 | 1 |

For either witness, `2^109 (A − B) = 2^110/d > 1`. For every `p ≥ 108`
the scaled drop is therefore greater than one. Adding the same half-unit
offset preserves this separation, so the floors differ by at least one.
This proves coverage for the entire remaining range.

## Scope

All guards, proposals, states, fluxes and intermediate calculations are
exact. Only the two completed outputs are rounded, with ties upward.
The large centers are deliberate. Their outputs are near `10^32/3`, far
outside the [earlier binade](../rational-output-105/Output105.lean)
`[1/4, 1/2)`. The grid spacing stays fixed at `2^(−p−1)` across magnitudes.
The result does not cover a binade restriction, floating point with
magnitude-dependent spacing or finite exponent range, other tie rules,
or rounding during the update.

## Offline replay

From the repository root use the installed [pinned Lean toolchain](../../../lean/lean-toolchain)
and set `LEAN_PACKAGES` to the absolute location of the prebuilt packages.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-output-all/replay.py
```

The [driver](replay.py) keeps the [minimum replay](../rational-output-minimum/replay.py)
once as the exact module and transcript prefix, with 601 axiom reports
and 404 evaluations. Its own `REPORTS` and `CASES` add 12 reports and 27
evaluations. Inventory checks reject duplicates and require totals of 613
and 431. All new declarations, including the private floor lemma, are
checked for `propext`, `Classical.choice` and `Quot.sound` only. The driver
requires successful `lean -j1 -DwarningAsError=true --stdin`, exact stdout
and empty stderr.

Python `Fraction` controls evaluate both interface fluxes for each triple
and compare exact outputs and indices with Lean at 105, 106, 107, 108
and 264 bits. Decoded tests compare both individual verdicts and the list
disjunction at `1/3`, `M/(3(M − 1))` and `1/2`. These checks supply no
proof premises.
