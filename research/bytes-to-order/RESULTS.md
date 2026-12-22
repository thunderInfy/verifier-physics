# PASS: from the 572 bytes of the Lax-Wendroff spec to "consistent of order 2" in Lean, inside the limits

One spec, `schemes/advection-lax-wendroff.json`, one claim: the order of consistency. Nothing here is about stability
or convergence. Run here once, on 2026-12-22 (Lean 4.30.0-rc1, Mathlib f369f66e); CI does not rerun Lean. CI only
compares the byte list with the disk (`tests/test_bytes_to_order.py`). Raw records: `runs.json`. No novelty is claimed.

## The statements, as compiled

```lean
def Order (s : Spec) (p : ℕ) : Prop :=
  ∀ (v : ℝ → ℝ) (M : ℝ), ContDiff ℝ (p+1) v → (∀ x, |iteratedDeriv (p+1) v x| ≤ M) → ∀ lam : ℝ, lam ≠ 0 →
    ∃ C, ∀ h x, 0 < h → |v (x - s.a*lam*h) - s.step lam (v (x-h)) (v x) (v (x+h))| ≤ C * h^(p+1)

theorem bytes_to_order : ∃ s, readSpec bytes = some s ∧ s.a ≠ 0 ∧ (∀ u, s.f u = s.a * u) ∧ Order s s.order
theorem bytes_not_order_three : ∃ s, readSpec bytes = some s ∧ ¬ Order s 3
```

- `Order` is the memo's formula, unchanged. The first theorem has one conjunct more than the brief, `∀ u, s.f u = s.a * u`:
  we prove that the PDE flux is `a*u` rather than have the reader refuse others. `Order` alone would not notice.
- `s.step` is `u - lam (F(u,r) - F(l,u))`, with `F` read from the bytes. The order, 2, is read from the bytes too.
- `lam = 0` is excluded in the statement. The Lax-Wendroff proof does not need that: `moments` holds at every `lam`.
- Order 3 fails by `v = x^3` at `x = 0`: for `nu = a lam` the error is `(nu - nu^3) h^3`, and 3/8 h^3 at a = 1, lam = 1/2.
- Both theorems depend on `propext`, `Classical.choice`, `Quot.sound` only. No `native_decide`, `sorry` or new axiom.

## Cost (`/usr/bin/time -v`; the limits are 10 s and 4 GB above the imports-only file)

| file | wall, 3 runs (s) | peak, 3 runs (GB) |
|---|---|---|
| `import ThreePoint` only | 3.78, 3.89, 4.04 | 3.175, 3.175, 3.175 |
| `LaxWendroff.lean` | 5.15, 5.30, 5.16 | 3.309, 3.305, 3.306 |

About 1.3 s and 0.13 GB above imports. **Inside** this: reading the bytes, the PDE flux, linearity, the moments, both
theorems. **Outside**, compiled once as modules, one run each: `SpecReader` 31.3 s, `OneSpec` (reader, statement, small
controls) 20.2 s, `ThreePoint` (Taylor and the moment lemma, any p) 7.5 s; peak at most 3.25 GB. An earlier passing
measurement on a busier machine or colder cache gave 8.91, 5.63, 5.10 s against 5.69, 5.75, 3.91 s. The reader was not
made cheaper. Only its controls were (they join bytes, not strings), which took `OneSpec` from 104 s to 20 s.

## Changed specs: same template, same proof

| change | result | fails at | what Lean could not close |
|---|---|---|---|
| 1. second term `/2` to `/3` | refused | order step, moment 2 | `lam^2 * (2/3) = lam^2` |
| 2. claimed order 2 to 3 | refused | order step, moment 3 | `-lam = -lam^3` |
| 3. PDE flux `2*a*u` | refused | PDE flux, neither reading nor order | `2 * u = u` |
| 4. sign of the second term | refused | order step, moment 2 | `-lam^2 = lam^2` |
| 5. extra key `update` | refused | reading | `readSpec bytes = some spec` |
| 6. `consistent_order_p` not named | refused | reading | `readSpec bytes = some spec` |
| control: a = 3/2 | passes | | same three axioms |

For 5 and 6 Lean's own message is only "Error pretty printing: maximum recursion depth". So a second file has the kernel
prove, on the same bytes, `(readJson bytes).isSome ∧ readSpec bytes = none`: valid JSON, refused by `readSpec`.
`OneSpec.lean` also has small specs that differ in just one such point. In every mutant `bytes_to_order` rests on `sorryAx`.

## What is trusted, not read, not proved

- Trusted: Lean's kernel and the three axioms; the definitions of `readSpec` (with `SpecReader.lean`, unchanged behind
  one import line), `Expr.meaning`, `Spec.step` and `Order`; the comparison of the bytes with the disk, in Python.
  The script's own reading of the spec is not trusted: the kernel compares it with `readSpec bytes`.
- Read past without a check: `name`; `test` (all of it); the values of the other five `named_claims`; `claims.order.combined`
  and `claims.von_neumann_cfl`, and any other key in `claims`. Unknown keys elsewhere are refused.
- `step` is our definition of the update for a declared flux, after `docs/spec-format.md`; no running code is covered.
- `C` may depend on `v`, `M` and `lam`; it is not uniform as `lam` varies. The arithmetic is exact, not floating point.

## Judgement (not tested): would the template carry to the other linear three-point specs?

- Probably yes for those with a `numerical_flux` in `+ - * ^` and division by a numeral (upwind, centred), perhaps after
  small changes to the `simp` lines. `broken-advection-fake-second-order` should fail at moment 2, like mutant 1.
- Blocked now: Lax-Friedrichs, because the reader divides only by a numeral and refuses `/(2*lam)`; specs given by an
  `update`; specs without `consistent_order`. The first needs a new expression form and a use of `lam ≠ 0`.
- `bytes_not_order_three` is fixed to order 3 at `lam = 1/2`; other specs need the order after their own.
- Wider stencils, several steps per update and nonlinear fluxes need another lemma, not another template.
