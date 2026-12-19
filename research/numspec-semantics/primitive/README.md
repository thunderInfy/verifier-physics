# Lower bounds of a discrete Burgers primitive

[Primitive.lean](Primitive.lean) works in `NumSpec.Primitive` with an arbitrary
real two-state flux `F`, a fixed ratio λ > 0 and any `P : ℤ → ℝ`. Write
`D P j = P j − P (j−1)` and `T P j = P j − λ F(D P j, D P (j+1))`.
Admissibility means λ |D P j| ≤ 1 everywhere.

* `D_T` identifies the new differences with the conservative update
  `b − λ (F(b,d) − F(a,b))`. Assume Burgers consistency `F(x,x) = x²/2`
  and `MonoAt F λ` (componentwise monotonicity on `inBox λ 1`).
  Comparing with constant rows at ±1/λ proves `admissible_step` and
  `admissible_iterate`.
* `Cost F λ` requires `0 ≤ λ F(u,v) ≤ max(max(u,−v),0)` for admissible
  slopes. By `cost_iff_local` this is equivalent to
  `min(x,y,z) ≤ y − λ F(y−x,z−y) ≤ y` whenever both slopes are admissible.
  Thus every old lower bound survives and the pointwise decrease prevents
  new ones (`step_bounds`, `lower_step`).
* With both sets of hypotheses and admissible initial data, `lower_iterate`
  gives `(∀ j, r ≤ Tⁿ P j) ↔ (∀ j, r ≤ P j)` for every real r and natural n.
  `upper_iterate` preserves all upper bounds of `j ↦ C − P (j−1)` for any
  fixed C. No mass or attained extremum is required. If a site attains the
  initial minimum, its value stays fixed (`minimum_fixed`).

## Why the ratio matters

For Lax–Friedrichs, `LF λ p q = (p²+q²)/4 − (q−p)/(2λ)`.
`LF_consistent` and `LF_monoAt` give consistency and `MonoAt (LF λ) λ`
for each λ > 0. The update difference factors into two nonnegative terms
on the box. At λ = 1, take P zero at 0 and one elsewhere.
`dip_admissible` and `LF_dip` check the slopes and the full updated row.
It equals 1/2 at 0, 1/4 at ±1 and 1 elsewhere. Hence 1/4 becomes a new
lower bound (`LF_lower_changed`) and `Cost (LF 1) 1` fails (`LF_not_cost`).
The flux varies with λ. We do not address the implication from
monotonicity of **one fixed flux** at every positive ratio to `Cost`.

## Relation to the literature

Ignat, Pozo & Zuazua, [*Large-time asymptotics, vanishing viscosity and
numerics for 1-D scalar conservation laws*](https://arxiv.org/pdf/1306.4831v3),
Theorem 2.1, pp. 7–9, use discrete primitives to prove invariance of the
minimum left cumulative sum and maximum right cumulative sum. Conditions
(2.13a,b) require `g(η,ξ) = 0` for η ≤ 0 ≤ ξ in the box and
`ξ − λ g(ξ,−ξ) ≥ 0` for 0 ≤ ξ ≤ 1/λ. See also (2.14) and
(2.7) for Lax–Friedrichs. In the example `LF 1 (−1) 1 = −1/2`, so the
zero-flux condition fails. Here we assume the full box inequality `Cost`
directly and work with bounds of arbitrary primitives. The proof covers
neither infinite series nor large-time asymptotics.

## Offline replay

From the repository root with the pinned toolchain and prebuilt packages, run

```bash
bash research/numspec-semantics/primitive/check.sh
```

The script honors a nonempty `LEAN_PATH`, defaulting to the package libraries
under `lean/.lake/packages`. It prepends Mathlib imports to
[Checker.lean](../Checker.lean) and the fragment, runs
`lean -j1 -DwarningAsError=true --stdin` once and checks every public theorem's
axiom report against `propext`, `Classical.choice` and `Quot.sound`.
