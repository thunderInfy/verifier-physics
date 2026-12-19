# Zero CFL radius is dense under finite value constraints

Fix any [admissible](../adaptive/Uniform.lean) `Flux` expression `f`. This means
`f(x,x) = x²/2` and `f(a p,a q) = a² f(p,q)` for all real states and every
`a ≥ 0`. No bound on its CFL radius or sector certificate is needed.

In `NumSpec.Density`, [`close_sample hf S hε`](Samples.lean) gives another
admissible rational-coefficient expression `g` for every finite list `S` of
real pairs and every real `ε > 0`. It satisfies all three conditions at once.

- `g(p,q) = f(p,q)` at every sample, including any outside the unit box.
- `Adaptive.CloseOnUnitBox g f ε` holds. In fact the error is bounded by a
  single rational `t < ε` throughout the strip `|p| ≤ 1`.
- [`Join.Sharp g 0`](../join/Positive.lean) holds. The update is monotone at
  bound zero and has a strict violation for every positive bound and every
  positive step ratio.

## Consequence for adaptive probes

[`matching_run hf run hε`](Queries.lean) takes any terminating run of a
deterministic [policy](../adaptive/Protocol.lean) on `f`, with arbitrary
output type. For each tolerance it gives such a `g` with the same queries
in order, equal answers and the same output. Agreement along the recorded
list suffices by `Adaptive.RunFrom.replay`, since the next decision depends
only on the history. This includes empty lists and repeated queries.

[`no_sound_yes sound hf xs`](Queries.lean) rules out a run returning `true`
on **any** admissible input when `Adaptive.SoundYes` holds. A positive
answer would also certify some positive monotonicity bound on the matching
`g`, contradicting its sharp radius. No termination assumption on other
inputs is needed.

The result concerns finite exact value probes in the unrestricted syntax.
It does not apply to a promise of a fixed cone partition, methods that
inspect expressions, or restrictions on coefficient sizes. The construction
can introduce an interior cut in one of the eight cones and use arbitrarily
large coefficients. It gives no closure result for that grammar. Randomized
policies are outside the statement.

## Construction

Choose a rational height `0 < t < ε`. By induction on [the syntax](../Checker.lean),
[`continuous_right`](Perturbation.lean) gives continuity of `q ↦ f(1,q)`.
Take `δ > 0` so that `|f(1,q) − f(1,0)| < t` for `|q| < δ`. Apply
[`Invisible.small_cut`](../invisible/Finite.lean) to `(1,δ) :: S`. The extra
pair bounds the rational cut by `0 < e ≤ min(δ, 1/2)` without adding a probe.
Every sample lies outside the open wedge `0 < q < e p`.

[`perturb f t e`](Perturbation.lean) uses the rational scale `4t/e` on the
difference between `Invisible.flux e` and `Paper.localFlux`, giving

```text
g(p,q) = f(p,q) + (4t/e) · max(0, min(q, e p − q))² / e.
```

The added term is homogeneous of degree two and vanishes on the diagonal
and at all samples. The [unit-box estimate](../adaptive/Uniform.lean)
bounds the unscaled difference by `e/4` on the strip. At `(1,e/2)` it
equals `e/4`, so the added term there is exactly `t`. It vanishes at
`(1,0)`. The choice of `δ` now gives `g(1,e/2) > g(1,0)`.

For any `c, λ > 0`, put `p = c/λ`. Homogeneity preserves the strict
increase after scaling by `p`. The ordered triples `(0,p,0)` and
`(0,p,p·(e/2))` lie in the CFL box and have identical incoming flux.
The larger outgoing flux strictly decreases the update, as proved in
[`drop`](Samples.lean).

## Offline replay

From the repository root with the pinned toolchain and prebuilt packages, run

```bash
bash research/numspec-semantics/density/check.sh
```

Set `LEAN_PACKAGES` to override `lean/.lake/packages`. The script reads
`lean/lean-toolchain`, concatenates the sources into one module and runs
`lean -j1 -DwarningAsError=true --stdin`. It compares the full diagnostics
and axiom reports against the expected output. Every new theorem is checked
for dependencies on only `propext`, `Classical.choice` and `Quot.sound`.
