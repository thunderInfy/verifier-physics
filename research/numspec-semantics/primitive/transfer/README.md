# When can a Burgers primitive gain a minimizing site?

[Transfer.lean](Transfer.lean) works in `NumSpec.Primitive.Transfer`.
Fix **one** real flux F satisfying `Rigidity.Consistent F` and
`Rigidity.UnderCFL F 1`. Its conservative update is monotone on the
closed CFL box for **every** λ > 0. Then choose any λ > 0 and keep it
fixed through the iteration. The [Lax–Friedrichs](../README.md) and
[peak](../peak/README.md) controls each choose a flux depending on λ.
Monotonicity at that matching ratio alone allows either control to
change the lower bounds.

## From flux bounds to primitive bounds

Write R = 1/λ, X = max(p,0), Y = max(−q,0) and M = max(X,Y).
On |p|, |q| ≤ R we have M ≤ R. By [Shock.bounds](../../shock/Shock.lean),

```text
0 ≤ M²/2 ≤ F(p,q) ≤ (X² + Y²)/2 ≤ M².
```

Thus 0 ≤ λF(p,q) ≤ λM² ≤ M, exactly `Primitive.Cost F λ` (`cost`).
The results `consistent` and `monoAt` follow directly from the definitions.

Ignat, Pozo & Zuazua, [*Large-time asymptotics, vanishing viscosity and
numerics for 1-D scalar conservation laws*](https://arxiv.org/pdf/1306.4831v3),
Theorem 2.1, pp. 7–9, use two flux conditions. Both follow here.

* (2.13a) For −R ≤ u ≤ 0 ≤ v ≤ R, M = 0 gives F(u,v) = 0 (`flux_zero`).
* (2.13b) For 0 ≤ ξ ≤ R, taking (p,q) = (ξ,−ξ) gives
  ξ − λF(ξ,−ξ) ≥ 0 (`shock_nonneg`).

Let P be any primitive on ℤ with λ|D P j| ≤ 1 at each j.
Applying [Primitive](../Primitive.lean), `lower_iterate` preserves exactly
all real lower bounds of P, and `upper_iterate` preserves exactly all upper
bounds of j ↦ C − P(j−1) for every C. Each initial minimizing site retains
its value (`minimum_fixed`). These statements require no sums or limits.

## Equality at any step

For any real lower bound r of P, `eq_lower_iff` gives

```text
T P j = r  ↔  P j = r  or
              [P(j−1) = P(j+1) = r, P j = r + R, F(R,−R) = R²].
```

For a new contact put d = P j − r, p = D P j and q = D P (j+1).
The neighboring values are at least r, so p, −q ≤ d. Therefore

```text
0 < d = λF(p,q) ≤ λ(X² + Y²)/2 ≤ λM² ≤ M ≤ d.
```

Equality forces λM = 1 and X = Y = M > 0, hence p = R and q = −R.
Both neighbors equal r and the flux reaches R². Conversely this peak
drops by λR² = R, and any old contact stays fixed. `eq_lower_succ_iff`
applies the same test between steps n and n+1. In `endpoint_peak`, the
flux `Shock.liftFlux (Envelope.U 1)` sends a single peak of height R on
zeros to the zero row.

For strict initial CFL, `strict_step` compares each three-slope row with
constant rows at its own minimum and maximum. Both lie strictly inside
the box and are fixed by the conservative update. Thus `strict_iterate`
needs no uniform margin. Either strict slopes or F(R,−R) < R² excludes
a new contact at every step (`eq_lower_iterate_iff`). Applying this to
the value at any later minimizer gives equality of the minimizing sets
(`minimizers_of_strict`, `minimizers_of_flux_lt`), including empty sets.
The second result allows closed-box initial slopes.

## Offline replay

From the repository root with prebuilt packages, run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/primitive/transfer/replay.py
```

[The driver](replay.py) honors `LEAN_PATH` and otherwise uses the package
libraries under `lean/.lake/packages`. It extends the Shock replay with
Primitive and Transfer, runs the pinned `lean -j1 -DwarningAsError=true --stdin`
once and checks all 83 reports exactly against `propext`, `Classical.choice`
and `Quot.sound`.
