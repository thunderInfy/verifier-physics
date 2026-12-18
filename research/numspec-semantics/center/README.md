# Sharp CFL certificates at a common center magnitude

For the [challenge flux](Challenge.lean), Lean proves that at each fixed
real λ > 0 and c ≥ 0, the three-point update is monotone on the CFL box
exactly when **c ≤ 1/2**. For every larger c it gives an ordered pair in
that box with a strict update drop at the same λ.

## Replay

From the repository root, use the toolchain in [lean-toolchain](../../../lean/lean-toolchain)
and matching prebuilt Mathlib and dependencies. With Lean available through
Elan, run

```sh
uv run --offline --no-cache --no-project python -B research/numspec-semantics/center/replay.py
```

[replay.py](replay.py) uses only the Python standard library. By default it
collects `lean/.lake/packages/*/.lake/build/lib/lean`. To use another matching
build, supply `LEAN_PATH` with absolute entries. It runs
`lean -j1 -DwarningAsError=true --stdin` from `lean/`. Concatenating the
fragments into one module makes the private sector lemmas available.
The driver checks the printed endpoints and requires every axiom report to
list exactly `propext`, `Classical.choice` and `Quot.sound`.

## The two endpoints

Write x₊ = max(x, 0). The example uses
F(p,q) = (p₊² + (−q)₊² + (p − q₊)₊²)/2. Lean verifies F(p,p) = p²/2
and F(p,q) = p² + q²/2 when p > 0 > q. The syntax tree uses L − L
for zero so that the ray evaluator can resolve it as a linear form.

Each pair below gives the computed bounds at center magnitudes 0 and 1.
The reverse side is −F(q,p).

| Center sign | Forward | Reverse | Sum at 0 and 1 |
| --- | --- | --- | --- |
| Positive | (0, 2) | (1, 0) | (1, 2) |
| Negative | (0, 0) | (0, 1) | (0, 1) |

On the positive side the two unit-box bounds are 2x and 1 − x.
Their separate maxima add to 3, while their sum 1 + x never exceeds 2.
`Challenge.separate` checks that `Sectors.lower` accepts 1/3 and rejects 1/2.
`Challenge.accepted` checks the new certificate at 1/2 by kernel reduction.
`Challenge.sharp_half` and `Challenge.step_half` specialize the real theorems.

## Why the lower check works

[Check.lean](Check.lean) computes `NumSpec.Center.endpoints f rev i` for each
orientation and center sign. Each signed triangle has an axis generator and
a diagonal generator. The axis contributes its slope to column `first`,
which is true when the center magnitude dominates. The diagonal contributes
to the unit column in both triangles. Both maxima include zero. A separate
pass requires resolved coefficients, nonnegative slopes and the appropriate
column bound on each generator.

For magnitudes 0 ≤ a ≤ b in one triangle of a box of radius s, the signed
secant difference factors into b − a times a linear form in the generator
weights at m = (a+b)/2. The unused weight belongs to the origin with slope
zero. Bounding all three vertices gives the upper bound

```
(M₀ (s − m) + M₁ m) (b − a).
```

[Glue.lean](Glue.lean) adds these bounds across a split at the magnitude of
the outer state. Since m (b − a) = (b² − a²)/2, the split point cancels.
Both interfaces now share m even when their outer magnitudes differ.
For s = c/λ and 0 < c ≤ R, weighting the two endpoint budgets
(Mₑ + Nₑ) R ≤ 1 by s − m and m shows that the scaled loss is at most
the center gap b − a. Nonnegative slopes control changes to the outer
states. Chaining at zero handles changes of sign.

[Sharp.lean](Sharp.lean) defines `NumSpec.Center.lower f R` and
`NumSpec.Center.certify f d`.
At R = 0 the lower check uses the singleton box. Certification always
requires [Rays.check](../rays/Certificate.lean) on d and uses `d.radius` for
the lower check. `lower_sound`, `step_iff` and `sharp` apply to arbitrary
typed fluxes passing their respective checks.

[Controls.lean](Controls.lean) covers the original local flux at 1/3,
a negative slope at zero and at a positive radius, an unresolved cone,
an inflated radius and mismatched rays. In `Controls.zeroEndpoint`, the rays
pass and only the positive center at magnitude zero exceeds the budget.
These checks use fixed syntax trees and rational witnesses.
Byte binding, automated discovery and optimizer
correctness are outside this proof. The fixed cone partition can fail to
resolve a branch, so there is no general completeness claim.
