# Sharp 214-bit verdict agreement for the local Rusanov flux

Fix a positive integer precision `p` and a rational bound `1/4 ≤ c ≤ 1/3`.
For [`Paper.localFlux`](../Checker.lean), the rounded and exact refutation
checks agree on every compact dyadic witness **if and only if `214 ≤ p`**.
The same threshold holds when only the states must be compact dyadics
and the step can be any rational. This is a statement at each precision,
including the two endpoints of the interval.

[VerdictSharp.lean](VerdictSharp.lean) proves four results in `NumSpec.Edge`.

| Theorem | Scope and conclusion |
| --- | --- |
| `compactDyadic_rounded_mono_214` | For `p ≥ 214`, ordered compact dyadic triples in the `1/3` box at a positive rational step give ordered rounded updates. |
| `compactDyadic_true_verdict_214` | For `p ≥ 214` and every `c ≤ 1/3`, the two state conditions alone imply verdict equality and both verdicts are false. |
| `compactDyadic_verdict_iff` | For `p ≥ 1` and `1/4 ≤ c ≤ 1/3`, universal verdict equality on `CompactDyadicWitness` is equivalent to `214 ≤ p`. |
| `compactDyadic_states_verdict_iff` | The same equivalence holds with only `CompactDyadicStates w.u` and `CompactDyadicStates w.v`. |

Each [compact dyadic state](../rational-dyadic-exact/DyadicExact.lean)
has a power-of-two reduced denominator. The denominator and absolute
reduced numerator are both strictly below `10^32`. A compact dyadic
witness also imposes the corresponding condition with `10^33` on the
step. For step `r` the box test checks `r |x| ≤ c` for every coordinate.
A true verdict means the check found a strict update decrease with
positive step, both boxes satisfied and componentwise ordered inputs.

## Proof

Write `G(x,y)` for the rounded flux and
[`J(a,b,c)`](../rational-center-bounds/CenterBounds.lean) for
`RN(r RN(G(b,c) − G(a,b)))`, suppressing the precision. Here `a,c`
denote the two neighbors. Increase the center from `s` to `t` with
`s < t`. Put `B = max(|s|, |t|)` and `M = max(B, |a|, |c|)`.

1. For `0 ≤ s+t`, use [far](../rational-center-far/CenterFar.lean)
   when `B ≤ M/2`, including equality, and
   [near](../rational-center-near/CenterNear.lean) when `M/2 < B`.
   Both give `J(a,t,c) − J(a,s,c) ≤ t−s` under `r M ≤ 1/3`.
2. For `s+t < 0`, compare `−t < −s` between neighbors `−c,−a`.
   Negation preserves compact dyadic fields, and both maxima stay fixed.
   In [`verdictFluxPre`](../rational-verdict-errors/VerdictErrors.lean)
   the two squares exchange places, the maximum is unchanged and the
   jump is identical. Thus `G(−y,−x) = G(x,y)`. The two fluxes exchange
   places, so [odd symmetry](../rational-operation-law/OperationLaw.lean)
   at the difference and product gives `J(−c,−b,−a) = −J(a,b,c)`.
   Reversing the centers restores the original correction increase.
3. Rearrange the bound to order `s − J(a,s,c)` and `t − J(a,t,c)`.
   [Monotonicity of RN](../rational-round-bounds/RoundBounds.lean)
   orders the final subtractions. Equal centers give equality for this
   step. For mixed triples, first change the center of `u` to that of
   `v`. The two boxes supply all four bounds needed for `r M ≤ 1/3`.
   Then [`compactDyadic_flux_order`](../rational-outer-order/OuterOrder.lean)
   orders the two faces in opposite directions. The rounded difference
   and correction can only decrease as the neighbors increase.
4. For any bound at most `1/3`, an exact hit contradicts `sound` and
   `local_holds_iff`. A rounded hit supplies every guard. Widen its
   boxes to `1/3` and rounded order contradicts the strict drop.
   This also covers arbitrary invalid steps or failed guards.
5. [`compactDyadic_quarter_lower`](../rational-outer-pointwise/OuterPointwise.lean)
   supplies necessity by restriction to compact witnesses. At each
   precision from 1 through 213 an equal-center witness already gives
   different verdicts at `1/4` and retains them as the bound increases.
   The state-only upper result gives sufficiency for both domains.

## Scope and controls

The equivalences exclude zero precision and make no sharpness claim
outside the stated interval. They concern the verdicts. Exact and
rounded update values can differ. The
[operation model](../rational-operation-rounding/OperationRounding.lean)
uses binary nearest rounding with ties to even and unbounded exponents.
It reads rational states and the step directly, rounds the specified
operations, and evaluates guards exactly. It does not model finite
exponent limits, exceptional values, fused operations or input conversion.
The results give no guarantee about hardware or file acceptance.

[replay.py](replay.py) computes independent Python `Fraction` values with
the [exact update](../rational-output-family/replay.py) and the
[operation trace](../rational-operation-rounding/replay.py). For each
input, intermediate triple and output it checks reflection and supplies
Lean with the exact update, both rounded fluxes, their rounded difference,
the correction and the rounded update. Lean also checks the inputs,
orientation, maxima, split, guards and verdicts at `1/5`, `1/4` and `1/3`.

The 49 evaluations include `outerPoint 213` at 213 and 214 bits. At
214, 215 and 239 bits they exercise both orientations around `B = M/2`
with offsets `0` and `±2⁻¹⁰⁴`, large states, tiny gaps, a zero center
sum, mixed triples, equal centers and identical triples. Steps include
`1/(10^45+3)`, which lies outside the compact dyadic step domain.
Separate controls cover zero and negative steps, failed ordering and
each box failing alone. These evaluations supply no proof premises.

## Pinned offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory
of prebuilt packages for the [pinned toolchain](../../../lean/lean-toolchain).
For a local package tree run

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-verdict-sharp/replay.py
```

The driver runs [bounds](../rational-center-bounds/replay.py) once with a
scoped cache for [outer](../rational-outer-order/replay.py). It reuses
outer for the [pointwise](../rational-outer-pointwise/replay.py) stage
and bounds for [near](../rational-center-near/replay.py) and
[far](../rational-center-far/replay.py).
[`checked_stage`](../rational-shared-precision/replay.py) compares each
sibling's full source and expected output against its common prefix plus
its own stage. Only those suffixes are appended, in that order.
`stage()` adds the local declarations, `REPORTS` and `CASES`.
`replay()` returns one module and its expected stdout.
[Inventory checks](../rational-outcomes/replay.py) reject duplicate
commands and count both kinds of check.

| Part | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Bounds | 894 | 917 | 1,326,786 | 97,063 |
| Pointwise suffix | 9 | 20 | 30,072 | 989 |
| Near suffix | 5 | 30 | 108,034 | 674 |
| Far suffix | 7 | 36 | 99,687 | 918 |
| Joint prefix | 915 | 1,003 | 1,564,579 | 99,644 |
| Verdict suffix | 7 | 49 | 116,646 | 995 |
| Full replay | 922 | 1,052 | 1,681,225 | 100,639 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Joint prefix | `9c416ed19d8fc1d96ea93ffbdb657aefee968e98387a20ffee0ef662894f3879` | `4855cb7eaea38393f98c731a72d6a2d47d23c63cc11a5ce172669e849be6c5c1` |
| Verdict suffix | `6084d3c7c8ff760553edd45d63e32c87e92ab3f3d3acff9a18297d2bc4354bb5` | `890e1c8f316c49332354bc25096ac770592c0b9039e14f23dfa5c50d4d53f21d` |
| Full replay | `6901b3ee36408be62040dfdbc5b67de66a1d544561058b3575e5ac2669e22239` | `f5e7fe2412f916190de925e0e8712394f3b2e3db45a697a7403efca62cbaa878` |

The inherited [verifier](../rational-diagnosis/replay.py) calls
`lean -j1 -DwarningAsError=true --stdin` via `verify(*replay(), timeout=1800)`.
It requires exit zero, byte-exact stdout and empty stderr.
All seven new declarations must report precisely `propext`,
`Classical.choice` and `Quot.sound`. The proofs rely on the Lean kernel
and pinned libraries. The replay checks also rely on Python, local file
contents and subprocess transport.
