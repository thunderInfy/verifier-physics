# Where each claim comes from

One row per claim in the draft. "How known" uses the words of Section 2:

- **Lean**: a theorem checked by the Lean kernel. The theorem names are in backticks after the file.
- **by hand**: a written proof that no machine has checked.
- **exact check**: a computation in exact arithmetic, without a Lean proof, that decides one finite question.
- **tested**, **searched**, **measured**: evidence from running code.
- **source**: taken from a published work, as quoted in the note named.
- **argued**: a written argument about code or settings, less formal than a proof.
- **outward-rounded intervals**: a computation whose rounding always widens the interval; no proof covers the code.

Paths are from the root of the repository.

## 1 Introduction

The introduction repeats claims of Sections 3 to 7. The rows below only say where each is supported.

| Claim | How known | File |
|---|---|---|
| Roe without an entropy fix, one step: positive exactly up to about 0.885433 in λ max(\|v\| + √(gh)), for positive depths where each neighbouring pair meets the strict no-vacuum condition | Lean | see Section 6 |
| Roe without an entropy fix, whole run: no CFL limit protects every run | Lean | see Section 6 |
| Two Harten–Hyman fixes, whole run, copied end cells: exact limits 2/3 and about 0.88856 | Lean | see Section 6 |
| One AI session, asked to write a program that finds the one-step limit, did not succeed | recorded run | `research/next-paper/derived-cfl/RUN_REPORT.md` |
| Program finds the largest monotone CFL number from a file | Lean | see Section 3 |
| 270 unseen formulas, none contradicted, no answer for 33 of 50 (set A) and 66 of 200 (set B, one reason) | measured | see Section 7 |
| PyClaw order 2: a formula in the limiter gives the exact limit for the range, and the same limit is exact for the total variation; minmod 7/8, textbook superbee formula 3/4; a second program computes it with a Lean proof for the range, for inputs it accepts and when its certification succeeds | Lean | see Section 5 |
| Over all fluxes with the same speed bound, fix off, the default limiter has √3/2 for the total variation | Lean | see Section 5 |
| PyClaw's default target 0.9, measured with interface speeds | source code | see Section 5 |
| HLL: positive for a whole run up to CFL number 1 | Lean | see Section 6 |

## 2 A claim and its meaning

| Claim | How known | File |
|---|---|---|
| Monotone conservative consistent schemes converge to the entropy solution | source: Crandall and Majda | `research/milestone-burgers/CONVERGENCE_SCOPE.md` |
| Rusanov at λ = 1: (−0.4, 0.4, −0.4) gives 0.08 and (−0.4, 0.5, −0.4) gives 0.05 | exact check | `papers/sclit-2027/paper.tex` |
| Its limit is 1/3 | Lean | see Section 3 |
| Each accepted text stands for one function on the reals | Lean definition | `research/next-paper/spec-to-bound/SpecToBound.lean` |

## 3 Finding a sharp bound automatically

| Claim | How known | File |
|---|---|---|
| A returned number R is sharp: monotone for c ≤ R, fails for c > R, flux consistent | Lean | `research/next-paper/spec-to-bound/SpecToBound.lean` `sound`, `SharpRadius` |
| Answer "inconsistent" means F(u,u) = u²/2 fails for some u | Lean | same file, `sound_inconsistent` |
| The program can prove that the equation is not Burgers' | Lean | same file, `sound_pde` |
| Outflow slope of Rusanov at most 3M, so 1/3 is enough; the triples that break any c > 1/3 | by hand (the number 1/3 itself: Lean, the row above on R) | `research/next-paper/spec-to-bound/GENERAL_THEOREM.md` |
| 17 development formulas: five numbers, one inconsistent, eleven without an answer | measured; the six answers in Lean | `research/next-paper/spec-to-bound/RESULTS.md` |
| The verified search behind the program | Lean | `research/numspec-semantics/pipeline/Pipeline.lean` `sound`, `success_iff`, `certified_iff` |
| The Python command around it, its fallback, and the triples it prints when it finds them | description of the tool | `research/next-paper/spec-to-bound/RESULTS.md` |
| An earlier version of the fallback's checker answered "verified" on 12 of 30 controls; repaired since | measured | `papers/sclit-2027/evaluation.tex` |
| The forms the program reads and refuses; a flux that is read and gets no number | description of the tool, measured | `research/next-paper/spec-to-bound/RESULTS.md`, "The accepted syntax" |
| The test of the eight sectors, and what fails it | description of the tool; no theorem says which fluxes pass | same file, "The maximum of two squares"; `research/next-paper/unseen-fluxes/README.md`, "What the solver does not support" |
| General theorem: monotone when λ(L₁ + L₂) ≤ 1 | source, read as text and not compiled | `research/next-paper/spec-to-bound/GENERAL_THEOREM.md` |
| Its bound cannot be raised from L₁ and L₂ alone: some physical flux and numerical flux leave [0, 1] | source: a Lean theorem of that library, read and not compiled | `research/next-paper/spec-to-bound/GENERAL_THEOREM.md` `threePointStep_cfl_sharp_counterexample` |
| Such a step is not monotone, because constant data do not change | by hand, one line, ours | this row |
| Table 1, middle column: 1/4, 1/2, 1/2 | by hand, with a check on grids | `research/next-paper/spec-to-bound/GENERAL_THEOREM.md` |
| Table 1, right column: 1/3, 1, 1 | Lean | `research/next-paper/spec-to-bound/SpecToBound.lean` `sound` |

## 4 From one spec to one solver setup: Burgers

| Claim | How known | File |
|---|---|---|
| Table 2, Lean rows (difference of fluxes, consistency, Lipschitz, monotone up to 1, CFL kept) | Lean | `research/milestone-burgers/Godunov.lean` `godunov_H2_to_H6`; for the flux read from the spec, `research/milestone-burgers/GodunovSpec.lean.in` `spec_godunov_H2_to_H6` |
| Table 2, rows on the run's data, ratio, settings and boundary, at the listed settings; the flux row is a polynomial identity on 13 pieces of the plane | exact check | `research/milestone-burgers/END_TO_END.md` |
| Table 2, class of the initial data: cut to 0 far outside the window; 100 constant cells on each side; the finite speed of the exact solution is standard and not checked | argued | `research/milestone-burgers/H10_REDUCTION.md` |
| Convergence in L¹ of the line, and L¹ error at most C_T √Δx for data of bounded variation; hypotheses of both theorems; what C_T depends on is not stated; that Crandall and Majda's Theorem 1 (printed for two space dimensions) holds in one is our reading | source | `research/milestone-burgers/CONVERGENCE_SCOPE.md` |
| Kuznetsov's proof is for the Lax scheme only | source | same note |
| One setup is covered; three others and PyClaw's defaults are not | exact check and argued | `research/milestone-burgers/END_TO_END.md` |
| Fixed and variable steps, one jump anywhere in its cell: L¹ error at most \|a − b\|(√(MtΔx) + (3/2)Δx), for PyClaw's step as transcribed. Data by the side of the cell centre; error over the cells of the grid; the computed solution is held at the earlier time | Lean | `research/milestone-burgers/JumpRun.lean` `pyclaw_jump_bound`, `JumpData`, `PyAccepted`, `pyCfl` |
| PyClaw's own Courant number at most 1 is enough: from one jump the cells stay sorted | Lean | same file, `cells_of_pyCfl`, `accepted_of_pyAccepted` |
| The transcription matches PyClaw's source | read and tested | `research/milestone-burgers/NOTEBOOK_RUNS_STATEMENT.md` |
| The explicit rarefaction and shock are entropy solutions | Lean | `research/milestone-burgers/EntropySolution.lean` `jumpSolution_shift_isEntropySolution` |
| Each is the only one | source: Kruzkov 1970 | `research/milestone-burgers/NOTEBOOK_RUNS_STATEMENT.md` |
| The route applies to the covered fixed-step setup and to the notebook's three runs | exact check of the step logs | `research/milestone-burgers/END_TO_END.md`; `research/milestone-burgers/NOTEBOOK_RUNS_STATEMENT.md` |
| Godunov keeps range and total variation exactly up to λ max\|u\| = 1; the argument and the six failing cells in the paper | by hand | `research/milestone-order2/FIRST_ORDER_LIMIT.md` |
| Data −1, 2, −1, 0 at λ = 7/4: mean-speed Courant number 7/8, a cell reaches 5/2 | exact check | same note |
| With edge speeds the Courant number of non-constant periodic data is λ max\|u\| | by hand | same note |

## 5 Second order

| Claim | How known | File |
|---|---|---|
| Range and total variation kept exactly when λ max\|u\| ≤ C with C ≤ 1 − P/8, four limiters, entropy fix off or on | Lean | `research/milestone-order2/exact-limit-lean/NotAbove.lean` `pyclaw_range_iff`, `pyclaw_tv_iff` |
| The same for our step with any φ of the class: 0 ≤ φ ≤ 2, φ = 0 for r ≤ 0, φ ≤ P r, 0 < P ≤ 2, φ(r)/r arbitrarily close to P near 0+ | Lean, for our formula and not for any other code | `research/milestone-order2/exact-limit-lean/ClassLimit.lean` `class_not_above`, `class_range_iff`, `class_tv_iff` |
| Koren's limiter is in the class, with P = 2 | Lean | same file, `koren_inClass`, `koren_slopeNearZero` |
| Any φ of the class, no assumption near 0+: the range is kept exactly when C ≤ 1 and C ≤ 1 − (p − 2q)²/(8p(1 − q)) for every r > 0 with p > 2q | Lean, for our formula and not for any other code | `research/milestone-order2/exact-limit-lean/LimitFormula.lean` `stepCondition_iff_formula`, with `ClassLimitFull.lean` `full_range_iff` |
| Total variation: kept for all data under the same condition, at every C; so at each C the range is kept for all data exactly when the total variation is. Nothing is claimed for a single data set | Lean, for our formula and not for any other code | `research/milestone-order2/exact-limit-lean/ClassLimitTV.lean` `full_tv_iff_all`, `full_range_iff_tv`. The earlier `full_tv_iff` in `ClassLimitFull.lean` is true but weaker (C ≤ 7/8). Comments in `ClassLimitFull.lean` and `LimitFormula.lean` still call the rest open. They are out of date and kept, because the limiter tool's records pin those files by hash |
| For one r, with v = 1/2 + q/p: the worst c is v if v < C; if v ≥ C or p ≤ 2q, the condition and the formula hold for C ≤ 1 | by hand in the paper (a sketch), identities checked with sympy; the formula is Lean | this row. The margin m(c) = 1 − C + q(C − c) − pc(1 − c)/2 is convex in c with its least value at v. m(C) = (1 − C)(1 − pC/2) and m(v) = (1 − q)(R − C), R the right side of the formula. (1 − q)(R − v) = (1 − v)(1 − pv/2) ≥ 0, so R ≥ v. If p ≤ 2q, then v ≥ 1 ≥ C (p = 0: the left side is 0) |
| The new middle value in terms of a, b, d; the left correction only makes the bracket smaller; positive cells with λa = C and c = v exist | by hand (a sketch), identity checked with sympy; the step and the six cells are Lean definitions | this row. `lean/PhysVerify/BurgersOrder2.lean` `burgersStep`, `bCorr` with s > 0 at both interfaces; `research/milestone-order2/exact-limit-lean/ClassLimitFull.lean` `failData`. With t = (C − v)/(1 + 2r): λb = C − 2rt and λd = v − t, and λd > 0 since v(2 + 2r) > 1 ≥ C |
| q is the weight of c in the Courant number of the upwind interface | by hand | this row. The cells are a, b, d with c = λ(b + d)/2 and x = λa. With r = (b − a)/(d − b), λ(a + b)/2 = (1 − q)x + qc: put b = a + rj, d = b + j; then c − x = λj(2r + 1)/2 and λ(a + b)/2 − x = λrj/2 = q(c − x) |
| 1 − P/8 follows from the formula, for both properties | by hand from the formula, which is exact for both (`full_range_iff`, `full_tv_iff_all`); both limits are also Lean theorems (`class_range_iff` and `class_tv_iff`, above, for every 0 < P ≤ 2) | this row. (p − 2q)/(1 − q) ≤ p when p ≤ 2, so the fraction is at most (p − 2q)/8 ≤ P/8 |
| φ(r) ≥ r near 0+ gives a limit of at most 7/8, and minmod has 7/8 | Lean | `research/milestone-order2/exact-limit-lean/LimitFormula.lean` `StepCondition.le_of_ge_near_zero`, `minmod_formula` |
| φ(1) = 1: both properties fail above 47/48; min(r², 1), set to 0 for r ≤ 0, has the limit 47/48 for both | Lean | same file, `StepCondition.le_of_one`, `one_fails`, `quad_inClass`, `quad_range_iff`; `ClassLimitTV.lean` `quad_tv_iff` |
| Its L¹ error is the largest of three on every grid, 9.1 times minmod's on 2048 cells | measured, one example | `research/milestone-order2/EXACT_LIMIT.md`, "What the larger limit costs" |
| What the tool reads, returns, refuses and trusts; on the total variation its own proof gives C* if C* ≤ 7/8, and otherwise only "kept up to 7/8, rises above C*" | description of the tool. If C* > 7/8 this is true but weaker than `full_tv_iff_all`, and the exact limit for the total variation rests on that theorem, not on the tool's proof. The tool is frozen, and its report still calls the interval open | `research/milestone-order2/limit-tool/README.md`; `limit_tool.py` `claims` |
| Held-out lists: unseen 10 of 10, seen 18 of 19, and the miss r²/(1 + r) | measured; the limits in Lean | same file, "Held-out list"; `research/milestone-order2/limit-tool/heldout/` |
| Count by function alone: 21 of 22 distinct functions; several share a limit with a case the author ran | recounted after the results, with exact values at many points and all breakpoints | `research/milestone-order2/limit-tool/examples.json`, `refused.json`, `extra.json` and `heldout/` |
| Linear advection: both properties kept up to Courant number 1 | source: Harten, Sweby; Kemm 2011, (16) to (18), and Zhang et al. 2015, (15) to (20), write out the coefficient; the argument in the paper is by hand | this row |
| Any flux f with λ\|f(uᵢ) − f(uⱼ)\| ≤ C\|uᵢ − uⱼ\| between cell values, fix off, any φ of the class: the range is kept for all such f and all data exactly when C + φ(r)/(8r) ≤ 1 for every r > 0 | Lean | `research/milestone-order2/exact-limit-lean/AnyFlux.lean` `data_range_iff`, `DataBound`, `RangeCond` |
| So the limit for the range is 1 − sup φ(r)/r / 8 | by hand from that condition, one line | this row |
| The total variation does not rise for all such f and all data exactly when that holds and C + rφ(1/r)/8 + φ(s)/(8s) − C(1 − C)φ(r) ≤ 1 for all r, s > 0 | Lean | same file, `data_tv_iff`, `TVCond`. The file writes φ(1/r)/(1/r) for rφ(1/r) and 2·bk(C) for C(1 − C) |
| Minmod over all fluxes: range 7/8 | by hand from `data_range_iff`: φ(r)/r ≤ 1, with equality at r = 1. In Lean by name: kept up to 7/8 | same file, `anyflux_minmod_gap` |
| Minmod over all fluxes: total variation √3/2 | Lean, stated as C² ≤ 3/4 | same file, `anyflux_minmod_tv_iff` |
| Why: one jump is the upwind neighbour of both faces next to it; in the worst case λ times the speeds of three jumps of one sign in a row are −1/2, C, 1/2, which for C > 1/2 a convex flux does not allow | by hand, read from the failing data; that a convex flux has ordered speeds there is Lean | `research/milestone-order2/ANY_FLUX.md`; `AnyFlux.lean` `fluxSpeed_up` |
| f convex on the whole line: the same range condition; for the total variation φ(s)/(8s) gets the factor 4C(1 − C) | Lean | `AnyFlux.lean` `data_convex_range_iff`, `data_convex_tv_iff`, `ConvexTVCond` |
| Minmod, convex fluxes: 7/8 for the total variation | Lean. For the range, 7/8 is by hand from `data_convex_range_iff` | same file, `convex_minmod_tv_iff` |
| Limiters with φ(r)/r = φ(1/r): one limit for both properties with convex fluxes; minmod, MC, van Leer and textbook superbee are of this kind | Lean, with the bound asked on the whole line | same file, `convex_symmetric_tv_iff`, `convex_range_iff`, `symmetric_limiters` |
| φ(r) = r on (0, 1], 0 elsewhere: at C = 7/8 the range is kept for every flux and the total variation rises for some convex one | Lean | same file, `cutLimiter`, `convex_limits_differ` |
| min(r², 1) over all fluxes: range 7/8, total variation 0.8451… | by hand from the two conditions; tested in fractions 1/1000 above and below | `research/milestone-order2/ANY_FLUX.md`; `any_flux.py` |
| Burgers' equation is a case: λ\|uⱼ\| ≤ C gives the bound; the conditions are only enough there | Lean | `AnyFlux.lean` `burgers_dataBound`, `burgers_convex`, `burgers_range`, `burgers_tv`, `burgers_minmod` |
| φ(r₀) > 0 at one r₀ < −1, fix off: both properties fail at every C in (0, 1]; entries 7 and 8; the three cells with 3/160 | Lean | `research/milestone-order2/exact-limit-lean/Uncut.lean` `uncut_fails`, `entry7_no_limit`, `entry8_no_limit`, `entry7_three` |
| With the fix on, entry 7 fails at 0.87, on the data given in the paper; its exact limit is open for both properties | exact check in PyClaw's own code; open | `research/milestone-order2/EXACT_LIMIT.md`, "With the entropy fix on" |
| Van Albada's formula, set to 0 for r ≤ 0: 7/8 for both properties | Lean, for our formula and not for any other code | `research/milestone-order2/exact-limit-lean/ClassLimitFull.lean` `vanAlbada_range_iff`, `vanAlbada_tv_iff` |
| As usually printed, van Albada's formula is positive for r < −1 | by hand: r² + r = r(r + 1) > 0 there | `research/milestone-order2/EXACT_LIMIT.md` |
| The correction term, the upwind side of r, and its size p c(1 − c)/2 times the upwind jump b − a | Lean definitions; the size by hand in the paper | `lean/PhysVerify/BurgersOrder2.lean` `bCorr`, `bRatio`; `research/milestone-order2/EXACT_LIMIT.md` |
| The same step with the textbook superbee formula: 3/4 | Lean, for a formula we wrote and not a transcription | `research/milestone-order2/exact-limit-lean/NotAbove.lean` `superbee_range_iff`, `superbee_tv_iff`, `superbee_fix_range_iff`, `superbee_fix_tv_iff` |
| The second entry computes min(1, 2r) in PyClaw 5.15.0 and is named superbee | source code, 5.15.0 | `research/milestone-order2/SUPERBEE.md` |
| PyClaw has since corrected it to the textbook formula | source: PyClaw pull request 796, read on 2026-12-26; we have not transcribed or run the corrected file | same note |
| Enough for any number of cells | Lean | `research/milestone-order2/exact-limit-lean/Enough.lean` `enough`, `enough_fix` |
| Six cells break it above the limit | Lean | `research/milestone-order2/exact-limit-lean/NotAbove.lean` `not_above`; `ClassLimitFull.lean` `full_fails` |
| The Python source means the Lean definition | tested, 6312 cells | `research/milestone-order2/exact-limit-lean/RESULTS.md` |
| The tests compare the files with the recorded run and do not run Lean on this proof; a separate workflow compiles the listed files again when they change (stated in Section 9) | description | `tests/test_order2_exact_limit_lean.py`; `.github/workflows/lean-paper.yml` |
| A monotone step with a consistent flux keeps the range, and the two limits can differ for one flux | by hand; the paper gives no number | this row. Rusanov is monotone only up to 1/3 (Section 3). With cells t, u, w its new value is u + λ(w − u)(a/2 − (u + w)/4) + λ(t − u)(b/2 + (t + u)/4), a = max(\|u\|, \|w\|), b = max(\|t\|, \|u\|). Both factors are ≥ 0 and add up to at most 3 max\|u\|/2, so the range is kept at least up to λ max\|u\| = 2/3 |
| A step at 0.9 by PyClaw's measure has λ max\|u\| ≥ 0.9, since a mean of two values is at most the largest | by hand, one line | this row |
| At 0.9 the excess is at most 1/2880 (minmod) and 1/80 (any limiter of the class, P ≤ 2; not entries 7 and 8 as PyClaw has them) | Lean | `research/milestone-order2/exact-limit-lean/Excess.lean` `excess`, `excess_fix` |
| Minmod reaches 1/2880 | Lean | same file, `excess_attained` |
| MC, the second entry and textbook superbee reach 1/80; van Leer unknown | exact check | `research/milestone-order2/EXACT_LIMIT.md` |
| At 0.9 by PyClaw's own measure, about 1% with minmod on data of one sign | searched | same note |
| Harten, Sweby, LeVeque section 12.8 (Courant numbers below 1/2); no exact step limit over a class of limiters for a nonlinear equation found | source | `research/milestone-order2/EXACT_LIMIT.md`, table of sources |
| LeVeque 1997, Sections 2.4 and 2.5: the step is LeVeque's; it states no range or total-variation limit for the limited step. That our step is the scalar case with one wave is by hand | source: read in full by a language-model reader; the statements used were checked on the page images | same table |
| Jiang 2009, Corollary 2.4: sufficient conditions for "extremum traceable", Courant number at most 2/(2 + Φ) and stricter bounds at an extremum, for a scheme whose ratio compares weighted flux differences | source: read in full by a language-model reader; the statements used were checked on the page images | same table |
| Jameson and Lax 1986, Theorem E; Tadmor 1984, Lemma 2.2 and Corollary 2.3; Osher and Tadmor 1988, Sections 1 to 4 (2/3 is enough, Remarks 4.4 and 4.8 say it can be improved) | source; the corrigendum to the first (Appl. Numer. Math. 3, 1987, p. 289) read: the conditions of Theorems A and C are necessary only in the linear case. It does not mention Theorem E, and we do not use the necessity. That Tadmor's necessity gives only C ≤ 1 for our step is by hand | `research/milestone-order2/ANY_FLUX.md`, "Prior work" |
| Kemm 2011, (16) to (18), and Zhang et al. 2015 (accepted manuscript), (15) to (20) and (62): sufficient conditions for the total variation, linear advection only | source: read in full by a language-model reader; the statements used were checked on the page images | same table |
| MUSCL-Hancock with Rusanov: 2/θ − 1; the slope, the half step and the speed as in the file | Lean | `research/muscl-hancock/lean/RusanovLimit.lean` `exact_limit` |
| MUSCL-Hancock with Godunov: min(D(t₀), 4 − 2θ), and t₀ exists and is unique | Lean | `research/muscl-hancock/lean/GodunovLimit.lean` `exact_limit`, `exists_t0`, `t0_unique` |
| Value 0.960 at θ = 1.5 | computed from the formula | `research/muscl-hancock/GODUNOV_LIMIT.md` |
| Tong, Yan and Chen: a sufficient condition on the Rusanov curve at (√3 − 1)/2 | source, preview only | `research/muscl-hancock/RUSANOV_LIMIT.md` |
| MUSCL with half minmod slopes and the Rusanov flux: 2/3 is the largest limit on λ max\|u\| that keeps the final value of a step in the interval of the data, for Euler and SSP-RK2 (5 or more cells) and SSP-RK3 (7 or more) | Lean | `lean/PhysVerify/BurgersRange.lean` `euler_step_limit`, `rk2_step_limit`, `rk3_step_limit` |
| Failing data at every ν in (2/3, 1), for SSP-RK2 (5 or more cells) and SSP-RK3 (7 or more), as printed in the paper. Not claimed for each single ν ≥ 1 | Lean | same file, `rk2_fails`, `rk3_fails`; for SSP-RK3 also as an "if and only if" at one step with ν < 1, `rk3_range_iff` |
| Overshoot about 1.5e-17 for SSP-RK3 at ν = 2/3 + 1/15000 | by hand, from the formula there | `research/burgers-muscl-range/ABOVE_TWO_THIRDS.md` |
| The constant 2/3 was known; what the cited works give and how far we read them | source | `research/burgers-muscl-range/RESULT.md`, "What is known already"; for Zhang et al. 2015, (62), the table of sources in `research/milestone-order2/EXACT_LIMIT.md` |
| From Euler to SSP-RK2 and SSP-RK3: each stage is a convex combination of Euler steps, so the interval is kept at the same step | standard, cited (Higueras 2005, Proposition 2.1 and Example 3, for norms and convex functionals, assuming the Euler bound for every vector; ours holds for data in the interval, so the step to our scheme is by hand). The result for our scheme is Lean, see above | `research/burgers-muscl-range/RESULT.md`, "SSP-RK3" |
| Higueras 2005, Proposition 2.1 and Example 3; the idea is credited there to Shu and Osher, whom we have not read | source: read in full by a language-model reader; the statements used were checked on the page images | same note, "What is known already" |
| Ferracina and Spijker 2004, Theorems 2.5 and 4.3: for SSP-RK2 and SSP-RK3 no larger step works for all problems whose Euler step does not increase the maximum norm | source: read in full by a language-model reader; the statements used were checked on the page images | same note |
| Horváth 2005, Theorem 8: a similar statement for positivity, over a class of time-dependent linear problems | source: read in full by a language-model reader; the statements used were checked on the page images | same note |

## 6 Roe

| Claim | How known | File |
|---|---|---|
| One step: positive for all wet data exactly when the cubic is ≤ 0; the outline of the proof | by hand, then Lean | `research/milestone-sw/ROE_WET.md`; `research/next-paper/roe-limit-lean/Limit.lean` `lowerBound_iff_cubic`, `failingCase_iff_cubic`, `result` |
| One session, one program: 0.8325 and 0.885706; the targets 0.8 and gap 0.01, both missed; its checker accepts false certificates | recorded run | `research/next-paper/derived-cfl/RUN_REPORT.md` |
| Both numbers proved afterwards | Lean | `research/next-paper/roe-lean/Lower.lean` `lower`, `result` |
| Einfeldt et al., Bouchut p. 24, Gallice pp. 695 and 700 | source | `research/next-paper/derived-cfl/ROE_PRIOR_ART.md` |
| Pelanti et al., eq. (48) and Lemma 4.2 | source | `research/milestone-sw/ROE_PRIOR_WORK.md` |
| Murillo et al. 2006, (73): local time step for a whole cell, its depth over the total rate at which its faces drain it; used to redistribute the fluxes at a larger step, not to limit the step | source, published version (read, whole text); exact check of its value on one cell | `research/next-paper/derived-cfl/ROE_PRIOR_ART.md` section 12; `research/next-paper/derived-cfl/roe_murillo2006_check.py`, `tests/test_roe_murillo2006.py` `test_step_73_is_smaller_there` |
| Murillo, García-Navarro and Burguete 2009 (J. Comput. Phys.), (49): the same rule, used the same way | source, published version; we read the printed extra Δt as a misprint, and (73) does not have it | same file, sections 11 and 12 |
| Used as a limit for Roe's scheme without an entropy fix, the rule keeps the depth of the cell from turning negative in one step | by hand, one line | same sections |
| The infimum of the rule over wet data is the constant c_* | by hand, from the one-step theorem; exact check of a face close to the least value | same file, section 11; `research/next-paper/derived-cfl/roe_murillo2009_check.py`, `tests/test_roe_murillo2009.py` |
| Murillo and Navas-Montilla 2016, (214) and (224): step restriction at one supercritical face; no formula at a subcritical one | source; the equation numbers are those of the author copy, and the journal version is unseen | `research/next-paper/derived-cfl/ROE_PRIOR_ART.md` section 7 |
| The infimum of (214) over wet data is the same constant | by hand | same section |
| Murillo and García-Navarro 2010, (76), (77) and (83): step restriction at one subcritical face | source, published version | same file, section 8 |
| None of the four papers states one CFL number for all wet data | source | same file, sections 7, 8, 11 and 12 |
| The 2007 paper gives the Courant condition in Roe speeds, (101) | source, published version | same file, section 9 |
| It allows Δt/Δx = 4/7 for depths 1, 1, 1 and velocities −1, 5/2, −1 with g = 1, both pairs wet, and the middle depth becomes −1/2 | exact check | `research/next-paper/derived-cfl/roe_murillo2009_check.py`; `tests/test_roe_murillo2009.py` `test_courant_condition_101_allows_a_negative_depth` |
| Murillo, García-Navarro, Brufau and Burguete 2006 (volume 50), (7), (18), (19), (43), (59), (71): Courant conditions for Roe's scheme and its extension to larger steps; no statement on positive depth found. Read, not cited in the paper | source, published version (read, whole text) | same file, section 13 |
| No earlier statement of the constant as a CFL number found | source, with the limits stated there | `research/next-paper/derived-cfl/ROE_PRIOR_ART.md` sections 6 to 13 |
| A few lines from (48) give the limit 1/5 | by hand | `research/milestone-sw/ROE_PRIOR_WORK.md`; `research/milestone-sw/ROE_WET.md`, "Audit of the 1/5 bound" |
| Run, statements 1 and 2 (two cells); in 2 the run continues as long as the first depth is positive | Lean | `research/next-paper/roe-run-lean/Run.lean` `run_ends`, `no_cfl_limit_for_a_run` |
| Run, statement 3 (longer rows) | Lean | `research/next-paper/roe-run-lean/LongRun.lean` `long_run_ends`, `no_cfl_limit_on_a_row` |
| Table 3 | outward-rounded intervals, not Lean | `research/milestone-sw/ROE_RUN.md` |
| PyClaw's step rule: zero or negative before time 2.7 | by hand, under the stated assumption | same note, step 9 |
| Pelanti et al. report a crash at CFL number 0.1 | source | `research/milestone-sw/ROE_PRIOR_WORK.md` |
| Clawpack's Fortran entropy fix changes nothing at this start | measured, one compiler | `research/milestone-sw/ROE_EFIX.md` |
| The two Harten–Hyman fixes as described; both keep this start positive to time 40 | source for the formulas; measured | same note |
| First fix: exact whole-run limit 2/3, for g > 0, any number of cells and copied end cells; periodic grids are not covered | Lean | `research/next-paper/hh1-run-lean/Hh1Run.lean` `hh1_run_positive`; `research/next-paper/hh1-run-lean/Limit.lean` `hh1_limit` |
| The outline of the proof for the two fixes | by hand, from the note; the results are Lean, next rows | `research/milestone-sw/ROE_EFIX_BOUND.md` |
| Second fix: exact whole-run limit 1/κ, about 0.88856, under the same conditions; κ is the largest value of K(t)/8 on [0, 1] | Lean | `research/next-paper/hh2-run-lean/Hh2Run.lean` `hh2_scheme_run_positive`; `research/next-paper/hh2-run-lean/Hh2Limit.lean` `hh2_limit`; `research/next-paper/hh2-run-lean/Kappa.lean` `one_div_kappa2`, `kappa2_attained` |
| That theorem is about the flux defined by cases; the single formula in the file divides 0 by 0 at some faces | description | `research/next-paper/hh2-run-lean/RESULTS.md` |
| Second fix never gets past a finite time from two cells with copied ends, equal depth h and velocities −V and V, V > √(gh) | Lean | `research/next-paper/hh2-run-lean/Hh2Stall.lean` `hh2_run_stalls`, `hh2_stalls_at_every_cfl` |
| HLL keeps every depth positive for a run up to CFL number 1 | Lean | `research/next-paper/hll-run-lean/HllRun.lean` `hll_run_positive` |
| This includes the start of the failing Roe run | Lean | same file, `hll_run_from_the_roe_start`, `hll_run_from_rowStart` |
| Results of this kind are classical (LeVeque p. 329) | source | `research/milestone-sw/SCOPE.md` |
| A binary64 HLL step returns zero depth and is accepted; its data | measured | `research/milestone-sw/HLL_FLOAT.md` |
| Our HLL formulas match PyClaw's solver | tested | `research/next-paper/hll-run-lean/RESULTS.md` |

## 7 Evaluation

| Claim | How known | File |
|---|---|---|
| Freeze, three sets, failure rules and ten predictions before any input | record made before the run | `benchmark/prereg/20261223T171921Z-burgers-unseen-fluxes.md` |
| Table 4, set A; times; distinct functions; reasons for no answer | measured; each number in Lean | `research/next-paper/unseen-fluxes/set-a/README.md` |
| Two formulas count as the same function when they agree at 55 pairs of states | tested, not proved | same file |
| 6 of the 7 answered functions were among the 42 formulas run before (17 and 25 others) | tested at 55 pairs of states | same file; `research/next-paper/spec-to-bound/runs.json` |
| The 33 without an answer: 16 `if`, 14 with `lam` (one also `cfl`), 1 parameter, 1 square root, 1 division by the states; 17 of 18 plain formulas answered | recounted from the strings | `research/next-paper/unseen-fluxes/set-a/A.json` |
| Table 4, sets B and I | measured; each number in Lean | `research/next-paper/unseen-fluxes/run-1/README.md` |
| All 66 of set B without an answer are of the generator's kind F and have one reason | measured | `research/next-paper/unseen-fluxes/run-1/README.md`; the kinds: `research/next-paper/unseen-fluxes/README.md` |
| Three of ten predictions failed | measured | `research/next-paper/unseen-fluxes/README.md` |
| All 131 positive limits: monotone at R by exact check, failing pair 1% above | exact check and searched pairs | `research/next-paper/draft/unseen-fluxes-section.md` |
| The 20 answers R = 0: failure at 1/100 by exact check, the value 0 by Lean alone | exact check, Lean | same note |
| Judge caught all changed limits on 31 trial formulas; errors in R below 1% not tried; a wrong definition cannot be caught | tested; the limits as stated there | `research/next-paper/unseen-fluxes/README.md` |
| One more list of about 10 fluxes from a colleague is promised and has not been run | record made before the run; status | `benchmark/prereg/20261223T171921Z-burgers-unseen-fluxes.md`; `research/next-paper/draft/unseen-fluxes-section.md` |

## 8 Related work

| Claim | How known | File |
|---|---|---|
| Boldo, Tekriwal, Immler; the Lean libraries, with `KineticFlux.lean` and the per-paper repository for shallow water; the separate tool; what we did not find | source, with the limits stated there | `research/next-paper/PROVER_COMPARISON.md` |
| Computer algebra and quantifier elimination for stability | source | `papers/scheme-claims/main.tex` |
| Phocus bounds the Courant number and total variation | source | `papers/sclit-2027/discussion.tex` |
| Pilot with Phocus on one Burgers example, no ranking | measured | `research/phocus-comparison/README.md`, `research/phocus-comparison/RESULTS.md` |

## 9 What is not shown

This section repeats limits stated in the files above. What the workflow compiles and does not check is in
`.github/workflows/lean-paper.yml`, with the list in `papers/exact-step-limits/lean_files.json`. The recorded runs are in
`research/milestone-order2/exact-limit-lean/RESULTS.md` and `research/next-paper/roe-limit-lean/RESULTS.md`, the limits of the limiter
tool in `research/milestone-order2/limit-tool/README.md`.

## 10 Where the proofs are

Each row of Table 5 names a file and its theorems at the commit given there. The sha256 of the limiter tool is in `research/milestone-order2/limit-tool/heldout/list_a_results.json` and `list_b_results.json`. The Lean version is in `lean/lean-toolchain`.
