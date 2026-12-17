# Next paper: which VERIFIED verdicts end in a Lean theorem of the claim itself

Inventory for the next paper's thesis ("every VERIFIED verdict ends in a Lean theorem whose statement is the spec's
claim itself"). Doc only: nothing here changes a level, a store, a test or a paper.

Labels used below. **computed**: printed by the command shown. **read**: from the file and line named. **judged**:
the team's reading, open to review.

## How the counts are made

Every count in this file is **computed by**

    uv run python research/next-paper/grades.py            # both stores, ~90 s on the 4-CPU worker VM
    uv run python research/next-paper/grades.py --units    # the same, plus one row per verdict

`grades.py` (committed next to this file) imports `tools/sign_cover.py` read-only. It levels each stored verdict
with `sign_cover.level` / `lifted` exactly as the ASSURANCE tables do (read: `tools/sign_cover.py:1848-1909`), and
finds the claim theorems on record with `sign_cover.gluing_status`, `harten_status` and `depth_status`, which
regenerate today's statement text and accept a Lean record only if its sha256 matches (read:
`tools/sign_cover.py:1573-1587`, `1698-1712`). It writes nothing and runs no Lean. The grade rules are written in
its `grade()` function so that the counts are reproducible; the rules themselves are **judged**:

- **G1**: a Lean theorem of the claim itself (statement in the spec's own variables, accepted, axioms `propext`,
  `Classical.choice`, `Quot.sound` only).
- **G2**: a Lean theorem plus one step outside Lean (named per row: done by hand, in Python, or cited from the
  literature).
- **G3**: no Lean theorem for this verdict (a generic Lean class theorem whose hypotheses Python checks for this
  spec counts as G3 here: no theorem about this spec is accepted).

The stores: MAIN_STORE = `papers/scheme-claims/lean_measured_key_60c39062c670.json`, PAPER_STORE (the pinned run the
frozen workshop paper prints) = `papers/scheme-claims/lean_measured_b2cafbe.json` (read:
`papers/scheme-claims/paper_numbers.py:29-30`). The PAPER_STORE grades use today's Lean records and today's spec
files (judged: `tests/test_sign_cover.py::test_pinned_runs_per_cell_units_have_the_specs_of_the_pin` checks the
spec files of the per-cell monotonicity units only).

## Headline (computed)

| store | VERIFIED | G1 | G2 | G3 |
|---|---:|---:|---:|---:|
| MAIN_STORE (131 units, 380 verdicts) | 232 | 111 | 63 | 58 |
| PAPER_STORE (107 units, 278 verdicts) | 161 | 90 | 20 | 51 |

On main, 111 of 232 VERIFIED verdicts end in a Lean theorem of the claim (computed); 121 do not: 63 have a Lean
theorem plus one named step outside it, and 58 have no Lean theorem. Ten of the 111 are G1 only through the
claim-theorem records after the store was measured (8 `monotone_under_cfl` by `u*_monotone3`, 2
`local_max_principle_under_cfl` by `t*_local_max_principle`); the store's own level for them is still "whole domain
(new)" or "per cell + cover in Python", and ASSURANCE.md keeps those levels on purpose (read:
`benchmark/sign_cover/ASSURANCE.md:209`, "the pinned run's counts are printed by a paper that is frozen"; see
`frozen-numbers-design.md`).

## The grade table, per claim kind

Counts are **computed** (MAIN / PIN = MAIN_STORE / PAPER_STORE). "Claim thm" names the `<tag>_...` theorem whose
statement is the claim in the spec's variables, where one exists. "Referee": a record that someone other than the
statement writer checked the statement against the spec. Gap size is **judged**: *gen* = generator only (a new
statement writer and planner, no new Lean library), *lib* = needs a new Lean library lemma, *idea* = needs a different
proof idea, *out* = out of reach for now, *read* = a reading decision, not Lean work.

| claim kind | MAIN | PIN | level (store) | Lean today | claim thm | referee | grade | gap to "claim theorem accepted" | size, why | evidence lives in |
|---|---:|---:|---|---|---|---|---|---|---|---|
| conservative | 38 | 30 | whole statement | `<tag>_conservation_k`: `Conserves D g` on every periodic grid (read: `physverify/schemes/lean_cert.py:142-148`, `lean/PhysVerify/Scheme.lean:47`) | yes (the statement is the claim) | no | G1 | none | - | store `theorems`, statement writer `lean_cert.conservation_statement` |
| consistent | 35 | 26 | whole statement | `<tag>_consistency_k`: F(u,u) = f(u) for all states of the domain (read: `lean_cert.py:151-159`) | yes | no | G1 | none | - | as above |
| consistent | 1 | 2 | exact Python only | none. Both stores: `specs/advection-upwind-update-form.json`, "the flux recovered from an update is not certified yet" (read: `lean_cert.py:191`); PIN also `specs/burgers-godunov-squared-form.json`, whose proof Lean did not accept in the pinned run (computed: its store record reads "not proven: s0_consistency_0"; on main it is accepted) | no | - | G3 | state the recovered F and the identity H = u0 - lam (F(u0,up1) - F(um1,u0)) | gen: polynomial identities, `ring` | `physverify/schemes/checks.py` (consistency) |
| consistent_order_p | 15 | 15 | exact Python only | none (6 linear schemes, 9 variational integrators) | no | - | G3 | a Lean meaning of "LTE = O(dx^p)" for every smooth solution, then the coefficient identities | lib: Taylor expansion of a smooth solution along the stencil (Mathlib has Taylor's theorem; the bridge is new) | `physverify/schemes/checks.py`, `physverify/variational.py` (`judge_order`) |
| converges_order_p | 4 | 4 | exact Python only | none; rests on Lax-Richtmyer, cited (read: `physverify/schemes/claims.py:82,212-215`) | no | - | G3 | Lax-Richtmyer on periodic grids in Lean, plus the order and stability statements | lib (large): discrete Fourier / l2 stability and the error recursion | `physverify/schemes/convergence.py`, `checks.py` |
| correct_shock_speed | 3 | 3 | exact Python only | none; rests on Crandall-Majda or Lax-Wendroff with Helly, cited (read: `claims.py:216-223`) | no | - | G3 | the convergence theorem itself | out: weak solutions and compactness in Lean | `physverify/schemes/shock.py`, `shockspeed.py` |
| del_equations | 2 | 2 | whole statement | certificate `DELVerified` over a deep embedding (`Expr`) of the spec's L_d, with the generic `del_verified_meaning` (read: `physverify/variational.py:272-277`, `lean/PhysVerify/Discrete.lean:240`) | yes, through the meaning theorem (judged) | no; no read-back of the statement against the file (read: `docs/TRUST.md:166`) | G1 | none in Lean; a referee of the `Expr` encoding | - | `physverify/variational.py`, `lean/PhysVerify/Discrete.lean` |
| discrete_momentum_conserved | 5 | 5 | whole statement | `DMomentumVerified` + `dmomentum_meaning` (read: `variational.py:281-285`, `Discrete.lean:322`) | yes, through the meaning theorem (judged) | no | G1 | as above | - | as above |
| entropy_stable_tadmor | 6 | 6 | exact Python only | none | no | - | G3 | state Q = -[v](F - F*) >= 0 over (uL, uR) and replay the check's exact decision | gen: same sign-cell / Farkas planner as monotonicity (judged) | `physverify/schemes/entropy.py` |
| hyperbolic | 3 | 3 | exact Python only | none | no | - | G3 | 2x2 Jacobian has real distinct eigenvalues on the domain | lib (small): discriminant of a 2x2 characteristic polynomial > 0 gives two real eigenvalues | `physverify/schemes/systems.py` |
| limit_is_weak_solution | 1 | 1 | exact Python only | none; Lax-Wendroff theorem cited (read: `claims.py:224-228`) | no | - | G3 | the Lax-Wendroff theorem | out | `checks.py` (conservation, flux_lipschitz) |
| local_max_principle_under_cfl | 2 | 2 | per cell + cover in Python | per-cell facts in the store; `t*_tvd_harten_whole` and the claim `t0_local_max_principle`, `t1_local_max_principle`, accepted, `LocalMaxPrinciple` over the spec's closed range, lam = 0 included (read: `ASSURANCE.md:209-230`) | yes: t0, t1 | earlier statements (lam > 0): yes, `benchmark/sign_cover/referee/harten-statements-review.json` (found the lam = 0 gap, since closed); current statements: referee done, record not yet committed | G1 | none in Lean; the store's level is not lifted, the referee record is not committed | tooling + commit | `benchmark/sign_cover/lean_harten_results.json`, `tools/sign_cover.py` (`harten_obligation`) |
| monotone_under_cfl | 8 | 8 | whole domain (new) | per-cell facts, `u*_monotone` (whole domain) and `u*_monotone3`: `MonotoneOn3 C H` for every lam > 0, C the per-value CFL condition (read: `ASSURANCE.md:134-205`, `Scheme.lean:128`) | yes: u0..u7_monotone3 | no | G1 | none in Lean; no referee of the eight statements | review only | `benchmark/sign_cover/lean_results.json`, `lean_gluing_results.json` |
| positive_depth_under_cfl | 3 | 3 | per cell + cover in Python | `d0`, `d1`, `d2_positive_depth`, accepted: the induction step h^n > 0 and CFL at i-1, i, i+1 give h_i^{n+1} > 0 (read: `ASSURANCE.md:234,249-261`) | the step only | referee done, record not yet committed | G2: one time step only, induction over n not proved | the claim over n on a periodic grid, with the CFL premise at every step (read: `claims.py:118,256-258`) | lib (small): induction lemma from the step theorem | `benchmark/sign_cover/lean_depth_results.json`, `sign_cover.depth_obligation` |
| positive_under_cfl | 5 | 5 | whole statement | `<tag>_positivity_0`: `NonnegComb H` for lam > 0, lo <= a lam <= hi (read: `lean_cert.py:162-174`, `Scheme.lean:135`); range read back by `lean_readback.py` (a parser, not a referee) | narrower: lam > 0 | no | G2: nu = 0 endpoint not stated; at lam = 0, H = u_i (by hand) | drop `0 < lam`, split on lam = 0 as the t*_local_max_principle proofs do | gen | store `theorems`, `lean_cert.positivity_statement` |
| positive_under_cfl | 3 | 3 | whole statement | as above; H divides by lam (Lax-Friedrichs, Harten Q), so undefined at lam = 0 | narrower: lam > 0 | no | G2: nu = 0 endpoint not stated | the claimed range [0, hi] contains a point where the scheme is undefined: read it as (0, hi] | read: a claimkinds reading decision (prereg amendment), then G1 with no new Lean | as above |
| reconstruction_order_p | 43 | - | coefficient identities Lean-checked | per-branch identities on truncated power series (read: `physverify/reconstruction_lean.py:28-47`) | no: "the claim kind keeps no Lean meaning theorem" | no | G2: series model, clearing and truncation argument in Python | a Lean theorem relating the lists to R - T as a function of dx, positivity by form, WENO-Z branch cover | lib (large) | `benchmark/reconstruction/`, `physverify/reconstruction*.py` |
| reconstruction_order_p | 1 | - | exact Python only | not stated: weight denominators past MAX_TERMS (read: `reconstruction_lean.py:45-46,68`) | no | - | G3 | as above, and a smaller statement | lib (large) | as above |
| selects_entropy_solution | 4 | 4 | whole domain (new) | `u*_monotone3` plus the store's conservation and consistency theorems | no | no | G2: Crandall-Majda (1980) cited, not in Lean (read: `claims.py:62,198-204`) | Crandall-Majda in Lean | out: entropy solutions, L1 contraction, compactness | as monotone_under_cfl |
| selects_entropy_solution_semidiscrete | 3 | 3 | exact Python only | none; Tadmor's sufficiency cited (read: `claims.py:59,191-194`) | no | - | G3 | convergence of the semi-discrete scheme | out | `physverify/schemes/entropy.py` |
| ssp_preserves | 5 | - | exact Python only | none for the spec; the generic `PhysVerify.SSP.ssp_preserves_meaning` is proven (read: `lean/PhysVerify/SSP.lean:121`, `claims.py:162-167`) | no | - | G3 | state the instance and prove it through the class theorem with the Python witness, as `monotone_class` does; the `ssp_linear` route needs a stability-polynomial statement | gen (judged; mixed routes) | `physverify/schemes/ssp.py`, `ssp_class.py` |
| stable_for_small_cfl | 3 | 3 | exact Python only | none | no | - | G3 | there is nu0 > 0 with abs g(theta) <= 1 on (0, nu0] | gen + lib (small): abs g squared as a polynomial in cos theta, then the Bernstein / Farkas lemmas of `Scheme.lean:187-215` | `physverify/schemes/linear.py` |
| stated_identity | 7 | 7 | exact Python only | none | no | - | G3 | LHS - RHS = 0 on the stated domain | gen: a rational identity (`field_simp`, `ring`) with the domain's non-zero denominators | `physverify/schemes/identity.py` |
| tvd_limiter_class | 2 | - | exact Python only | none for the spec; generic `Harten.tvd_limiter_class_meaning` is proven (read: `lean/PhysVerify/Harten.lean:444`) | no | - | G3 | the instance, with the Sturm-sequence facts as Lean inequalities on each piece | gen + planner (judged) | `physverify/schemes/harten_class.py`, `limiters.py` |
| tvd_monotone_class | 4 | - | whole statement | `<tag>_monotone_class`: the class claim itself through `Harten.tvd_monotone_class_meaning` (read: `lean_cert.py:394-419`) | yes | no | G1 | none | - | store `theorems` |
| tvd_under_cfl | 4 | 2 | whole statement | `<tag>_tvd_harten`: `TVD H` on every periodic grid for lam > 0, lo <= a lam <= hi, through Harten's lemma in Lean (read: `lean_cert.py:312-334`, `Scheme.lean:81`) | narrower: lam > 0 | no | G2: nu = 0 endpoint not stated; at lam = 0, H = u_i (by hand) | as positive_under_cfl | gen | store `theorems` |
| tvd_under_cfl | 1 | 1 | whole statement | as above; H divides by lam (Harten Q) | narrower: lam > 0 | no | G2: nu = 0 endpoint not stated | as positive_under_cfl | read | as above |
| tvd_under_cfl | - | 2 | per cell + cover in Python | PIN only (superbee, both units): in the pinned run the Harten-form TVD theorem hit the heartbeat cap, so the cells carry the verdict; on main the same specs have it accepted (computed by `grades.py`: main lists them under whole statement) | no | no | G2: cover argument in Python | none on main; the pinned run cannot change | - | PAPER_STORE |
| update_conserves | 10 | 10 | whole statement | `UpdateVerified` + `update_conserves_meaning`: J(z_N) = J(z_0) along every orbit in the domain (read: `variational.py:291-294`, `lean/PhysVerify/Update.lean:80`) | yes, through the meaning theorem (judged) | no | G1 | a referee of the `Expr` encoding | - | `physverify/variational.py`, `physverify/kernel.py` |
| update_conserves_order_p | 7 | 7 | whole statement | `UpdateOrderVerified` + `update_order_meaning`: abs(J(Phi z) - J z) <= M h^(p+1) where abs R <= M (read: `variational.py:298-303`, `lean/PhysVerify/UpdateOrder.lean:212`) | yes, through the meaning theorem (judged) | no | G1 | as above | - | as above |
| von_neumann_stable_under_cfl | 4 | 4 | exact Python only | none | no | - | G3 | abs g(theta) <= 1 for every theta and nu in the range | gen + lib (small), as stable_for_small_cfl | `physverify/schemes/linear.py` |

Totals of the table (computed): MAIN 232 = G1 111 + G2 63 + G3 58; PIN 161 = G1 90 + G2 20 + G3 51. "-" in the PIN
column: the kind has no VERIFIED verdict in PAPER_STORE.

Note (2026-12-17): the `selects_entropy_solution` row is stale. Its Crandall-Majda row (claims table row 10) now also requires `flux_lipschitz`, which has no Lean theorem, so those verdicts carry "exact", not a Lean level; this snapshot (2026-12-13) predates that change and was not recomputed.

Two notes on the grading (judged):

- **G1 through a meaning theorem.** For `del_equations`, `discrete_momentum_conserved`, `update_conserves` and
  `update_conserves_order_p` (24 verdicts on main), the accepted statement is a certificate predicate over a deep
  embedding (`Expr.eval`) of the spec's formulas, and the claim is a generic Lean theorem applied to it. No step is
  outside Lean, so they are G1; but the statement is in the embedding's variables, not literally the spec's, and the
  application is not emitted per spec. If the paper wants the claim stated per spec in named variables, these 24
  move to "G1 after a generator change" (gen, small). A referee of the encoding is the open item.
- **The nu = 0 endpoint.** Every positivity and TVD range in the stores is [0, hi] (computed: `grades.py` finds lo <=
  0 <= hi for all 13 on main), and the statement writers assume lam > 0 (read: `lean_cert.py:173`, `:317`). The
  workshop paper already says so (read: `papers/workshop-exact-checker/main.tex:359-360`). Strictly, that makes
  these 13 G2. For the 9 whose H is defined at lam = 0 the fix is the case split the team already used for
  `t*_local_max_principle`; for the 4 whose H divides by lam, Lean's x/0 = 0 would make a lam = 0 statement mean
  something the spec does not say, so the honest fix is a reading of the range as (0, hi] (the depth claims already
  keep lam > 0 for this reason, read: `ASSURANCE.md:234`).

## Referee records (read)

| Lean theorem | referee record |
|---|---|
| `t0_local_max_principle`, `t1_local_max_principle` (earlier, lam > 0 statements) | yes: `benchmark/sign_cover/referee/harten-statements-review.json` with its manifest; found the lam = 0 gap (read: `benchmark/sign_cover/referee/README.md:16-21`) |
| `t0_local_max_principle`, `t1_local_max_principle` (current, lam = 0 included) | referee done (verdict: match), record not yet committed |
| `d0_positive_depth`, `d1_positive_depth`, `d2_positive_depth` | referee done (verdict: match), record not yet committed |
| `u0_monotone3` .. `u7_monotone3` | no |
| every store theorem (conservation, consistency, positivity, TVD, class, variational, kernel) | no; positivity has a machine read-back of its range (`physverify/schemes/lean_readback.py`), a parser, not a referee; the other statement writers have none (read: `physverify/schemes/lean_cert.py:25-30`, `docs/TRUST.md:166`) |

## Verdict families outside both stores (not counted)

These are checker verdicts that neither store holds, so they are outside the counts above (judged; where they live is
read from `docs/TRUST.md:104` and the tree): Euler-Lagrange derivations of `claims/*.json` and theories
(`physverify/derivation.py`, `obligations.py`; Lean-only verdicts, statement from the claim file, no read-back);
conserved quantities (`claims/conserved/`, receipts); parametric sharp-CFL claims (`parametric/`, Lean record);
the Runge-Kutta, implicit and IMEX box checkers for printed tableaux (`rk_box.py`, `irk_box.py`, `imex_box.py`,
each with an independent Python re-check, no Lean; "not wired into any claim kind", read: `docs/TRUST.md:82`).
If the next paper's denominator should include them, each needs its own count.

## After the running superbee work

Superbee's spec claims only `consistent`, `conservative` and `tvd_under_cfl` (read:
`schemes/limiters/advection-superbee.json:12-16`); it has no VERIFIED `local_max_principle_under_cfl` verdict. On
main its two `tvd_under_cfl` verdicts already rest on the Harten-form TVD theorem (computed: whole statement, G2 by the
nu = 0 endpoint only). So a superbee whole-domain theorem with its `t*_local_max_principle` changes no count on main
(judged); on PAPER_STORE it could replace the cover argument of the two pinned superbee verdicts with a Lean
whole-domain theorem of Harten's conditions, which is still not TVD (Harten's lemma is not part of those theorems,
read: `ASSURANCE.md:209`), and the pinned counts are frozen anyway.

So after it, on main, still without a claim theorem: the same 121 verdicts (63 G2 + 58 G3, computed above).

## Cheapest next lifts, in order (judged; counts are the computed ones)

1. **nu = 0 endpoint, generator only** (9 verdicts: 5 positivity, 4 TVD; G2 to G1): state the range as the spec
   writes it and split on lam = 0 in the proof, as for `t*_local_max_principle`. Seconds of Lean per theorem.
2. **nu = 0 endpoint, reading decision** (4: 3 positivity, 1 TVD; G2 to G1): read the claimed range as (0, hi] where
   H divides by lam; a dated claimkinds amendment first (the claimkinds file is pinned by the frozen scorer). No Lean.
3. **stated_identity** (7; G3 to G1): a rational identity on the stated domain; `field_simp` and `ring`.
4. **consistent from a recovered flux** (1; G3 to G1): two polynomial identities.
5. **positive_depth_under_cfl induction** (3; G2 to G1): one generic Lean lemma (step positivity at every stencil and
   the CFL premise at every step give positivity for all n on a periodic grid), then a claim theorem per unit.
6. **Linear stability and hyperbolicity** (von_neumann 4, stable_for_small_cfl 3, hyperbolic 3; G3 to G1): small
   library lemmas (abs g squared as a polynomial in cos theta; 2x2 eigenvalues), then the existing Bernstein / Farkas
   planners.
7. **entropy_stable_tadmor** (6) and the class instances (ssp_preserves 5, tvd_limiter_class 2) (G3 to G1): new
   statement writers on existing planners and class theorems.

If 1-4 land, main has 111 + 9 + 4 + 7 + 1 = 132 G1 of 232; with 5-7, 158 (arithmetic on the computed counts;
feasibility judged). What stays: consistent_order_p 15 and converges_order_p 4 (lib, large), reconstruction_order_p 44
(lib, large), and the convergence theorems cited from the literature, out of reach for now (selects_entropy_solution
4, selects_entropy_solution_semidiscrete 3, correct_shock_speed 3, limit_is_weak_solution 1): 74 verdicts.
