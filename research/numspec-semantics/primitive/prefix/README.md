# One corner decides infinite prefix and suffix invariance

Fix a flux `F` satisfying `Rigidity.Consistent F` and `Rigidity.UnderCFL F c`
with `c > 0`. For any `λ > 0`, set `R = c/λ`. Take summable real rows on ℤ
with `λ |u j| ≤ c` everywhere. The update `S F λ` and the inclusive prefix
`P` and suffix `Q` sums are those of [Cumulative](../cumulative/Cumulative.lean).

In `NumSpec.Primitive.Prefix`, `corner_iff_invariant` and `corner_iff_prefix`
prove the following three conditions equivalent.

* `F (−R) R = 0`.
* For every such row, one step preserves the set of real lower bounds of `P u`.
* For every such row and every natural n, after n steps both the lower
  bounds of `P u` and the upper bounds of `Q u` are unchanged.

For `Corner.TwoHomogeneous F`, `homogeneous_iff_invariant` uses `F (−1) 1 = 0`.

For either corner outcome, `abs_decrement` bounds `|λ F(p,q)|` by
`max(|p|,|q|)` on the box. Thus `summable_g` gives summable interface fluxes.
For `v = (S F λ)ⁿ u`, `iterate` bundles summability of v and its fluxes,
the same box bound, conserved mass and `P v = (T F λ)ⁿ (P u)`.
`lower_persists` shows that every old prefix lower bound survives.

If the corner is nonzero, `valley_data` and `valley_witness` give a zero-mass
row with values `−R, −R, R, R` at `−1, 0, 1, 2` and zero elsewhere.
Its prefix is `Converse.valley (λ/c) − 2R`. One step gains the lower bound
`b = min(−λ F(−R,R), R/2) − 2R` for the prefix and the upper bound `−b`
for the suffix. Neither bound held initially.

## Offline replay

From the repository root run `bash research/numspec-semantics/primitive/prefix/check.sh`.
It uses the pinned Lean toolchain and prebuilt libraries from `LEAN_PATH`
or `lean/.lake/packages`. One serial run checks the proofs and compares
all public theorem reports by name against exactly `propext`,
`Classical.choice` and `Quot.sound`.
