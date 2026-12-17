# Parametric claims

A parametric claim is about every member of a family of specs, which no single spec states. There is one so far:

| File | Claim | Check | Verdict | Guarantee |
|---|---|---|---|---|
| `burgers-rusanov-monotone-sharp.json` | no CFL bound c > 1/3 keeps Rusanov's Burgers update monotone | `monotonicity_sharp` | VERIFIED | proven (Lean) |

Run: `uv run python -m physverify.parametric parametric/burgers-rusanov-monotone-sharp.json [--lean]`. The record,
`burgers-rusanov-monotone-sharp.record.json`, is written by `tools/parametric_record.py`. It holds the row, the
two theorems (statement and proof text) and Lean's answer for each.

## What is proven

Lean accepted this theorem (lean-build, Lean v4.30.0-rc1, Mathlib f369f66e, 2026-12-11; axioms `propext`,
`Classical.choice`, `Quot.sound`; about 90 s). `H` is the spec's update, serialized node for node from
`specs/generated/burgers/rusanov.json`, with `√(x^2)` as the spec writes `|x|`:

```
theorem s0_monotonicity_sharp : ∀ c : ℝ, ((1 : ℝ) / 3) < c →
  ¬ (∀ lam : ℝ, 0 < lam → PhysVerify.Scheme.MonotoneOn3
       (fun x : ℝ => 0 ≤ c + ((-1 : ℝ) * lam * x) ∧ 0 ≤ c + (lam * x))
       (fun um1 u0 up1 : ℝ => H))
```

`MonotoneOn3 C H` (lean/PhysVerify/Scheme.lean) says: for all a ≤ a', b ≤ b', c ≤ c' with all six values in
C, H a b c ≤ H a' b' c'. So the theorem says: for every real c > 1/3, the claim `monotone_under_cfl` with bound c
(the statement a `monotonicity` refutation at a literal c gets) is false. There is no upper end: it holds for every
c > 1/3, for c ≥ 1 too. The side theorem `s0_monotonicity_sharp_sqrt` says every square-root argument of H is
≥ 0 (Lean's `√x = 0` for x < 0 plays no part).

The proof uses one family, written in closed form, for every c at once. No finite cover is needed:

- lam = 1, before = (−a, a, −a), after = (−a, c, −a), with a = (3c + 1)/6.
- For c > 1/3: 0 < a < c, so both states lie in the box |u| ≤ c, and before ≤ after.
- On the sign cell u0 ≥ |u±1|, H = u0(1 + (um1 + up1)/2) − u0² − (up1² − um1²)/4. So
  H(after) − H(before) = (c − a)(1 − c − 2a) = −(c − 1/3)² < 0.

## What the Python check does, and what is only tested

`physverify/parametric.py:monotonicity_sharp` decides the same facts exactly, before Lean runs. With c = 1/3 + t, it shows the
following for every t > 0: lam > 0, the order, the six box conditions and H(after) − H(before) = −t² < 0. Each is
shown as a polynomial in t whose coefficients all have one sign. Its VERIFIED is exact Python. Lean's theorem is
the independent check of that, and it is the reason for the label "proven (Lean)".

`tests/test_monotone_sharp.py` evaluates the family at 11 exact rationals c, from 1/3 + 10⁻¹² to 1000. At each one
it checks the box, the order and the decrease −(c − 1/3)², in the spec's H and in a Rusanov written independently
of the spec. These are tests at those values only, and they add nothing to the theorem. The same file checks the
following:
- At c = 1/3 the family's two states coincide, so the family gives no violation there.
- The theorem's hypothesis is the strict 1/3 < c.
- Claimed from 1/4, the same family is UNKNOWN.

The other half of "1/3 is the sharp bound" is that c = 1/3 itself keeps H monotone. That is the `monotonicity`
row of `specs/generated/burgers/rusanov.json` (VERIFIED with a Farkas certificate on each sign cell; in Lean per cell,
with the cover in exact Python). This file does not restate it.

## What remains ours

- The family itself (from the partial 1 − 3c at w_i = c, w_{i±1} = −c) is our derivation. It is untrusted input,
  and it is checked twice, by the exact Python check and by Lean.
- The reading of "monotone under the CFL bound c" as `MonotoneOn3` with the box lam·|f'(u)| ≤ c is the checker's
  reading of `monotone_under_cfl` (docs/claim-kinds.md). It is the same reading as the one the checker uses
  for the single bounds.
- `monotonicity_sharp` is not a claim kind of `physverify/claimkinds.py`. That registry is pinned by the reading
  policy's preregistration. The row has a verdict and a guarantee, but `claims.judge` gives no named-claim verdict
  for it, and `schemes.check` never runs it.
- The code is in `physverify/parametric.py`, not in `physverify/schemes/`. It reuses the schemes serializers
  (`lean_cert.real`, `poly_lean`) and the region (`checks._monotone_cfl_atoms`). This keeps the Lean key of the
  measured store unchanged, because that store measures the theorems of the spec reports, and this row is in none
  of them.
