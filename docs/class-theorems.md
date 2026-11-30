# Class theorems and SSP time stepping

A check decides a property of one concrete scheme. A theorem about every scheme with a property needs the
scheme's coefficients as variables, so it is a Lean theorem. The ones here are proven in Lean (no `sorry`,
standard axioms only). Which verdicts use them is stated per theorem; most are not used by any verdict.

## Harten's lemma and TVD (`lean/PhysVerify/Harten.lean`)

Setting: the periodic grid `ZMod N`, any `N ≥ 1`, values in any linearly ordered field,
`TV u = Σ_i |u (i+1) - u i|`, `hartenStep u C D i = u i + C i (u(i+1) - u i) - D(i-1) (u i - u(i-1))`.

| Theorem | Hypotheses | Conclusion |
|---|---|---|
| `harten_tvd` | `∀ j, 0 ≤ C j`, `∀ j, 0 ≤ D j`, `∀ j, C j + D j ≤ 1` | `TV (hartenStep u C D) ≤ TV u` |
| `harten_tvd_of_form` | `∀ u i, H u i = hartenStep u (C u) (D u) i`, and the three bounds on `C u`, `D u` for this `u` | `TV (H u) ≤ TV u` |
| `linear_tvd` | `v i = a u(i-1) + b u i + c u(i+1)`, `a, b, c ≥ 0`, `a + b + c = 1` | `TV v ≤ TV u` |
| `upwind_tvd` | `v i = u i - ν (u i - u(i-1))`, `0 ≤ ν ≤ 1` | `TV v ≤ TV u` |
| `monotone_tvd` | `v i = H(u(i-1), u i, u(i+1))`, `H(a, b, c) = b - λF(b, c) + λF(a, b)` nondecreasing in each argument | `TV v ≤ TV u` |

`monotone_tvd` needs no Lipschitz bound and no separate CFL hypothesis: on a finite grid the difference
quotients are numbers, and monotonicity gives the three bounds. The converse of `linear_tvd` (TVD only if
`a, b, c ≥ 0`) is decided in Python by `linear.py::tvd_linear`, not proven here. All of these are periodic;
the whole-line versions in the literature (finite TV on ℤ) are not formalised.

Use by verdicts: only `harten_tvd_of_form`. When `tvd_harten` holds in Harten's form with general C, D
([limiters.md](limiters.md)), the Lean replay states `TVD H` itself for every lam in the claimed range and
proves it through `Scheme.tvd_of_incremental` with the certificate's C and D.

- Replayed in the suite (`tests/test_lean.py -k harten`): minmod in Sweby form, Harten's Q(x) = x^2 + 1/4
  scheme (`harten_1982_highres:05`), first-order Lax-Friedrichs.
- Superbee is not in that test. For it there is a stored measurement, not a replay in the suite: the Lean store
  for main (`papers/scheme-claims/lean_measured_*.json`, the file `paper_numbers.MAIN_STORE` names; its records
  are those of the run at 991f974, carried since without a re-run) has, under
  `schemes/limiters/advection-superbee.json`, "TVD through Harten's lemma: 2 theorems accepted; cells: 100
  theorems accepted" for `tvd_harten` (the TVD theorem accepted in 110.53 s, standard axioms), and the label of
  `tvd_under_cfl` there is `proven (Lean)`.
- The theorem states TVD only, so it labels `tvd_under_cfl` and `correct_shock_speed` and not
  `local_max_principle_under_cfl`, which keeps the cell label where the sign-cell certificate also holds and
  replays, and is exact Python otherwise.
- `tvd_under_cfl` has no registry meaning theorem: its `tvd_linear` and cell paths do not go through
  `harten_tvd_of_form`.

Class claims (`benchmark/classes/`, `physverify/schemes/harten_class.py`): `tvd_monotone_class` and
`tvd_limiter_class` quantify over every flux, or every limiter, meeting stated bounds; their readings and
meaning theorems are in [claim-kinds.md](claim-kinds.md), and what Lean checks for `tvd_monotone_class` is in
[lean-certificates.md](lean-certificates.md).

## SSP time stepping

`lean/PhysVerify/SSP.lean` quantifies over the time stepper. An explicit Runge-Kutta method in Shu-Osher form
has stages `u 0 = uⁿ`, `u i = Σ_{k<i} (α i k • u k + (Δt β i k) • F (u k))`; it is admissible when `α, β ≥ 0`,
each row of `α` sums to 1 and `β i k = 0` wherever `α i k = 0`. `S` is any convex set of any vector space over
a linearly ordered field, `F` any map. The stored Lean receipt `papers/scheme-claims/lean_measured_991f974.json`
(block `registry`) records `ssp_preserves_meaning` as accepted, with the axioms `Classical.choice`,
`Quot.sound` and `propext`.

| Theorem | Hypotheses | Conclusion |
|---|---|---|
| `ssp_stage_mem` | `S` convex, `v + t • F v ∈ S` for `v ∈ S`, `0 ≤ t ≤ τ`; admissible arrays; `0 ≤ Δt`, `Δt β i k ≤ α i k τ` | every stage `u i ∈ S` |
| `ssp_preserves_meaning` | the same with `c β i k ≤ α i k`, `0 ≤ τ`, `0 ≤ Δt ≤ c τ` | every stage `u i ∈ S` |
| `ssp_convexOn_le` | `φ` convex, `φ (v + t • F v) ≤ φ v` for `0 ≤ t ≤ τ` | `φ (u i) ≤ φ (u 0)` |
| `ssp_nonneg`, `ssp_bounds`, `ssp_tvd` | forward Euler keeps `v ≥ 0`, `v ∈ [lo, hi]^ι`, or does not increase `Harten.TV` | the same for every stage |
| `ssprk33_tvd` | SSPRK(3,3) (`c = 1`), forward Euler TVD up to `τ`, `0 ≤ Δt ≤ τ` | `TV (u 3) ≤ TV (u 0)` |

**The SSP coefficient** (`physverify/schemes/ssp.py`, exact). The coefficient C of a method is the radius of
absolute monotonicity of its Butcher tableau, found by exact root isolation (square-free decomposition, Sturm
bisection); for a Shu-Osher form the check reports that form's ratio `min α/β`. A rational C is reported
exactly, otherwise as a rational enclosure of width below 2⁻⁶⁴. Both ends are certified: at r = C an
admissible Shu-Osher form of the same method with ratio r is constructed, so the Lean lemma applies; above, an
explicit right-hand side `F` makes the new step negative. That witness is abstract: it shows no larger bound
holds for the whole class and says nothing about a particular scheme.

| Method | C |
|---|---|
| forward Euler, SSPRK(2,2), SSPRK(3,3) | 1 (exact) |
| SSPRK(5,4), the printed 15-digit Shu-Osher coefficients | in an exact enclosure of width < 2⁻⁶⁴ around 1.50818004918983 |
| classical RK4 | 0: `P₂₀(r) = -r²/4` |
| two-stage, second order, `A₂₁ = -20`, `b = (41/40, -1/40)` | 0: `P₁₀(r) = -20 r` |

As printed, the last row of SSPRK(5,4)'s `α` sums to 1 + 10⁻¹⁵, so we lower its last entry by 10⁻¹⁵. The
rationals then satisfy the fourth-order conditions to 10⁻¹⁴, not exactly.

**The claim `ssp_preserves`** (`claims.ssp`: `method`, `property` one of `positivity`, `tvd`, `max_principle`,
and `cfl`) needs a numerical flux free of `lam`, so that the update is a forward-Euler step. It is about the
new step `u^{n+1}`, for every state and every ν in `[0, cfl]`. Three checks bear on it:

- `ssp` (sufficient): C as above, then the forward-Euler certificate on `[0, cfl / C]`. If C = 0 it is
  `NOT_APPLICABLE`. This is the class theorem; it shows every stage and the new step have the property.
- `ssp_linear` (equivalent, linear constant-coefficient schemes): the step is `R(ν D)`, R the stability
  polynomial, and every shift coefficient `R_k(ν) ≥ 0` on `[0, cfl]` is decided exactly. It decides the new
  step only; intermediate stages are not constrained.
- `ssp_violation` (necessary): an exact search over periodic rational states for a new step that breaks the
  property. Intermediate stages are not looked at.

Results on `schemes/ssp/`: SSPRK(3,3) with upwind keeps positivity up to ν = 1; MUSCL with minmod slopes keeps
TVD and the maximum principle up to ν = 1/2; SSPRK(5,4) with MUSCL is TVD up to ν = 3/4 (all through the class
theorem). Upwind with SSPRK(3,3) at ν = 3/2 is `REFUTED`. RK4 has C = 0, yet upwind with RK4 is `VERIFIED` by
`ssp_linear`. That verdict is about the new step, not the stages: with upwind and RK4 at ν = 1 on three
periodic cells, from u = (0, 0, 1) the third stage is (3/4, −1/4, 1/2), with a negative cell, and the new step
is (3/8, 1/4, 3/8), with none. With MUSCL-minmod (nonlinear), RK4 and the negative-coefficient method stay
`UNKNOWN`. For each of the two, `ssp_violation` tried 730 (state, ν) pairs (73 periodic rational states from
the candidate list, all distinct, 10 values of ν ≤ 1/2) and found no TVD violation in one step, so the
verifier has no concrete scheme-level witness for a non-SSP method.

The verdicts are exact Python. The Lean theorem is the class statement behind the `ssp` check, not the claim
itself; no Lean theorem covers the `ssp_linear` route; the instances (C, the forward-Euler certificate) are
not replayed in Lean.

`ssp_class_preserves` and `ssp_coefficient` (`physverify/schemes/ssp_class.py`) are claims about a family of
methods and about the number C; their readings are in [claim-kinds.md](claim-kinds.md).
