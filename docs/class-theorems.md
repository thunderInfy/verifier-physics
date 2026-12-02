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
  are those of the run at 41167ab, carried since without a re-run) has, under
  `schemes/limiters/advection-superbee.json`, "TVD through Harten's lemma: 2 theorems accepted; cells: 100
  theorems accepted" for `tvd_harten` (the TVD theorem accepted in 127.83 s, standard axioms), and the label of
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

### Harten's lemma from the coefficients: `tvd_incremental_form`, `max_principle_incremental_form`

Added 2026-12-02 (`physverify/schemes/incremental_form.py`). The statement implemented is Harten's lemma as
the standard sources state it (A. Harten, J. Comput. Phys. 49 (1983), Lemma 2.2; LeVeque, *Numerical Methods
for Conservation Laws*, Theorem 16.1, with C and D named the other way round): if a scheme can be written

    v_j = u_j + C_{j+1/2} (u_{j+1} - u_j) - D_{j-1/2} (u_j - u_{j-1})

with C_{j+1/2} >= 0, D_{j+1/2} >= 0 and C_{j+1/2} + D_{j+1/2} <= 1 at every interface, then TV(v) <= TV(u)
on the periodic grid (data of compact support are the periodic case on a grid larger than their support). The
maximum-principle kind is the same form read as a convex combination: C_{j+1/2} >= 0, D_{j-1/2} >= 0 and
C_{j+1/2} + D_{j-1/2} <= 1 at every cell give min(u_{j-1}, u_j, u_{j+1}) <= v_j <= max(u_{j-1}, u_j, u_{j+1}).
The two sums are not the same: TVD bounds the two coefficients of one interface, the maximum principle the two
that act on one cell, which come from two interfaces. So the TVD bounds do not give the maximum principle (C = 1
at one interface and D = 1 at the next meet them and send a unit spike to -1; a test pins this).

A spec gives C and D as polynomials in named quantities (a CFL number, a ratio of slopes, a limiter value), or
the viscosity form Q and nu = lam (f_{j+1} - f_j)/(u_{j+1} - u_j), which is the same scheme with
C = (Q - nu)/2 and D = (Q + nu)/2 (the expansion is exact), and polynomial conditions K on the quantities. The
kind is a class claim: every scheme whose coefficients at each interface are C(x), D(x) for some point x of K
(chosen in any way, also from the data; names listed in `global` take one value everywhere) has the property.
The check decides whether K implies the lemma's bounds at every point (for the maximum principle, at every pair
of points sharing the global names): a Farkas certificate over K and products of up to three of its affine
conditions, replayed as an identity, or Sturm sequences when one quantity is left. Because constant
coefficients C(x), D(x) are a member of the class, a point of K where a bound fails refutes the class claim
exactly: the linear scheme with weights D, 1 - C - D, C (summing to 1, one negative) raises the TV of a step
by the factor |D| + |1 - C - D| + |C| > 1, and for the maximum principle a unit spike under a negative weight
leaves its stencil's range (also the global range [min u, max u], which the witness records). So the check
answers VERIFIED or REFUTED for the class, and UNKNOWN only when it finds neither a certificate nor a violating
point.

Lean: `PhysVerify.Harten.tvd_incremental_form_meaning` is `harten_tvd` (proven earlier) applied to the class;
`harten_max_principle` and `PhysVerify.Harten.max_principle_incremental_form_meaning` are new. These three were
written on 2026-12-02 and not compiled here (no Lean build on that VM); a VERIFIED of these kinds is decided by
the exact Python check and labelled exact, and no per-spec Lean statement is written for it.

What it gives up. A scheme that is TVD but whose coefficients, as the spec writes them, do not meet these
bounds gets no VERIFIED: the lemma is sufficient, not necessary, and the incremental form of a scheme is not
unique (the coefficients at a flat interface are arbitrary). A sentence "the scheme is TVD if and only if C, D
>= 0, C + D <= 1" has a reading here only for its "if" half; "only if" is no kind. A REFUTED refutes the class,
not one nonlinear scheme the class was written to contain: for a limited scheme written as C, D in the ratios,
the refuting member is a constant-coefficient one, which may not be that scheme. Coefficients that depend on the
solution enter only through quantities the spec names and bounds in K (a limiter's phi(r)/r and phi(r) in
[0, 1] for minmod, say); what those bounds lose about the limiter is lost to the verdict, and a coefficient that
is not a polynomial in them (a quotient, a min or max) must be rewritten with new quantities first. Staggered
central schemes (two half-steps, slopes) are not in this form and are not covered.

Layer B. `benchmark/reading_layer_b.py` (hash-pinned) has no row for these kinds yet. The rows they would take,
in its format: `("class", ("incremental_form_scheme", "viscosity_form_scheme"), "tvd", {}, "tvd_incremental_form",
{})` and `("class", ("incremental_form_scheme", "viscosity_form_scheme"), "maximum_principle",
{"property_params.bounds": ("stencil", "global")}, "max_principle_incremental_form", {})`, direction sufficient.
A global bound (inf u <= v_j <= sup u) follows from the local one, and the refuting witnesses break the global
range as well, so both bounds may map to the one kind.

## SSP time stepping

`lean/PhysVerify/SSP.lean` quantifies over the time stepper. An explicit Runge-Kutta method in Shu-Osher form
has stages `u 0 = uⁿ`, `u i = Σ_{k<i} (α i k • u k + (Δt β i k) • F (u k))`; it is admissible when `α, β ≥ 0`,
each row of `α` sums to 1 and `β i k = 0` wherever `α i k = 0`. `S` is any convex set of any vector space over
a linearly ordered field, `F` any map. The stored Lean receipt `papers/scheme-claims/lean_measured_41167ab.json`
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
