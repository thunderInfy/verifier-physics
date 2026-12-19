# Largest normalized order violation for the Burgers family

Let Hλ be the update for [`Grid.flux W`](../order-grid/Grid.lean). For any
real 2 < W < 5/2 and λ > 0, take all coordinatewise ordered triples u ≤ v
with λ|x| ≤ 1/2 for every coordinate of both triples. Then

    max 2λ (Hλ(u) − Hλ(v)) = (W − 2)² / 4.

[`order_max_drop`](Tolerance.lean) proves both the bound and attainment.
For W = 17/8 the maximum is **1/256**. At λ = 1/2, keep both neighbors
at −1 and raise the center from 7/8 to 1.

Normalization matters because the maximum in update units is
(W − 2)²/(8λ). For fixed W in this interval it grows without bound as
λ tends to zero and the state boxes expand. No fixed absolute tolerance
covers all ratios.

## Proof and testing consequence

* `order_scale` and `unit_box` multiply states by 2λ and reduce the problem
  to λ = 1/2. By `Grid.outer`, raising the neighbors can only reduce the
  drop. For centers 0 ≤ x ≤ y ≤ 1, put b = y − x and δ = W − 2.
  `Grid.nonneg_step` bounds the drop by b(2δ − b)/4 = (δ² − (b − δ)²)/4.
  Reflection handles nonpositive centers. Across zero, both steps through
  zero are nondecreasing by the gap-one estimate. [`order_drop`](../finite-order/Finite.lean)
  attains the bound with normalized centers 1 − δ and 1.
* `order_tolerance_iff` transfers this maximum to any `OrderFile W t d`.
  At each λ > 0 all normalized drops are ≤ τ exactly when (W − 2)²/4 ≤ τ.
* `finite_order_tolerance` takes any finite S ⊆ [−1,1] and ε > 0. It calls
  `finite_order` once with 1 and 1 − h added, where h = min(1, ε).
  The endpoint comparison at λ = 1/2 forces W − 2 ≤ h/2 by `Grid.necessary`.
  Thus the maximum is strictly below ε. The same file passes every exact
  comparison with both normalized centers in S at every λ > 0, and every
  ordered pair in the box meets the strict normalized tolerance. Its 1/2
  proposal remains refuted, with a strict decrease at every positive ratio.

These results concern exact real comparisons with levels fixed in advance.
They make no claim about floating-point rounding, adaptive tests or general
verification algorithms.

## Offline replay

From the repository root with the pinned Lean toolchain and prebuilt
libraries in `lean/.lake/packages` or absolute directories in `LEAN_PATH`, run

```sh
uv run --offline --no-project --no-python-downloads python3 -B research/numspec-semantics/order-tolerance/replay.py
```

The [driver](replay.py) appends the fragment to the finite-order module
and runs `lean -j1 -DwarningAsError=true --stdin`. It checks 261 inherited
axiom reports, nine exact evaluations and three new reports in order.
Only `propext`, `Classical.choice` and `Quot.sound` are allowed.
