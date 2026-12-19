# Infinite cumulative sums for the Burgers update

[Cumulative.lean](Cumulative.lean) works in `NumSpec.Primitive.Cumulative`.
Fix λ > 0 and a Burgers flux F satisfying [`Consistent` and `MonoAt F λ`](../Primitive.lean).
Take any summable u on ℤ with λ |u j| ≤ 1 everywhere. Write S for the
conservative update, P u k for the sum over j ≤ k and Q u k for the sum
over j ≥ k. Both sums use Mathlib's `tsum`.

The following conditions are equivalent at this fixed step ratio.

* [`Converse.FluxConditions`](../converse/Converse.lean) holds. On the box
  [−1/λ, 1/λ]², F(a,b) = 0 for a ≤ 0 ≤ b and λ F(t,−t) ≤ t for t ≥ 0.
* For every such u, P (S u) and P u have exactly the same lower bounds
  (`flux_iff_prefix`, also equivalent to `Cost` by `cost_iff_prefix`).
* For every such u and natural n, v = Sⁿ u and its interface row are
  summable, λ |v j| ≤ 1 everywhere, total mass is unchanged and
  P v = Tⁿ (P u). For every real r both equivalences below hold
  (`flux_iff_evolution`, with fields `Evolution.lower` and `Evolution.upper`).

```text
(∀ j, r ≤ P v j) ↔ (∀ j, r ≤ P u j)
(∀ j, Q v j ≤ r) ↔ (∀ j, Q u j ≤ r)
```

## Proof

Subtracting adjacent prefixes leaves one term (`D_P`). The suffix is
total mass minus the preceding prefix (`Q_eq`). For a summable interface
row g j = F(u j, u (j+1)), shifting the index cancels the flux difference
in the total sum and leaves g k in the prefix through k. This proves
`summable_S`, `mass_S` and `P_S` without truncation or extra tail assumptions.
Under `Cost`, |λ g j| ≤ |u j| + |u (j+1)| gives `summable_g`. The parent
primitive bounds and admissibility then give `iterate`.

Conversely, take u = D A with finite support. Consistency gives F(0,0) = 0,
so g has finite support too. Integer induction gives P u = A + c for a
constant c, and T carries the same shift through the update. Testing r + c
therefore transfers one-step prefix preservation to A at r.
`Converse.cost_iff_finite` applies. Its peak heights range over the entire
real interval [0, 1/λ], an infinite family.

## Scope and replay

Ignat, Pozo & Zuazua, [*Large-time asymptotics, vanishing viscosity and
numerics for 1-D scalar conservation laws*](https://arxiv.org/pdf/1306.4831v3),
Theorem 2.1, pp. 7–9, use (2.13a,b) for the discrete invariants (2.14).
The bound equivalences express invariance of the left infimum and right
supremum even without attainment. For example, nonnegative summable data
with positive mass arbitrarily far left have strictly positive prefixes
with infimum zero. We make no priority, continuum or asymptotic claims.

From the repository root with the pinned toolchain and prebuilt packages, run

```bash
bash research/numspec-semantics/primitive/cumulative/check.sh
```

[The offline replay](check.sh) honors a nonempty `LEAN_PATH` and otherwise
uses libraries under `lean/.lake/packages`. It concatenates the checker,
primitive, converse and cumulative proofs for one
`lean -j1 -DwarningAsError=true --stdin` run and checks every public theorem's
axiom report against exactly `propext`, `Classical.choice` and `Quot.sound`.
