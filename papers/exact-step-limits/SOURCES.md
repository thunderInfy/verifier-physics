# Where each claim comes from

One row per claim in the draft. "How known" uses the words of Section 2:

- **Lean**: a theorem checked by the Lean kernel. The theorem names are in backticks after the file.
- **by hand**: a written proof that no machine has checked.
- **exact check**: a computation in exact arithmetic that decides one finite question.
- **tested**, **searched**, **measured**: evidence from running code.
- **source**: taken from a published work, as quoted in the note named.
- **argued**: a written argument about code or settings.

Paths are from the root of the repository.

## 1 Introduction

The introduction repeats claims of Sections 3 to 7. The rows below only say where each is supported.

| Claim | How known | File |
|---|---|---|
| Roe, one step: positive exactly up to about 0.885433, for wet data | Lean | see Section 6 |
| Roe, whole run: no CFL limit protects every run | Lean | see Section 6 |
| The automatic method did not find the one-step limit | recorded run | `research/next-paper/derived-cfl/RUN_REPORT.md` |
| Program finds the largest monotone CFL number from a file | Lean | see Section 3 |
| 270 unseen formulas, none contradicted, no answer for 33 of 50 | measured | see Section 7 |
| PyClaw order 2: exact limit 1 − P/8, minmod 7/8, default target 0.9 | Lean for the limit, source code for the default | see Section 5 |
| HLL: positive for a whole run up to CFL number 1 | Lean | see Section 6 |

## 2 A claim and its meaning

| Claim | How known | File |
|---|---|---|
| Monotone conservative consistent schemes converge to the entropy solution | source: Crandall and Majda | `research/milestone-burgers/CONVERGENCE_SCOPE.md` |
| Rusanov at λ = 1: (−0.4, 0.4, −0.4) gives 0.08 and (−0.4, 0.5, −0.4) gives 0.05 | exact check | `papers/sclit-2027/paper.tex` |
| Its limit is 1/3 | Lean | see Section 3 |
| Each accepted text stands for one function on the reals | Lean definition | `research/next-paper/spec-to-bound/SpecToBound.lean` |
| Older checker: four answers; a claim about an empty set is malformed | description of the tool | `papers/sclit-2027/evaluation.tex` |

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
| General theorem: monotone when λ(L₁ + L₂) ≤ 1 | source, read as text and not compiled | `research/next-paper/spec-to-bound/GENERAL_THEOREM.md` |
| Table 1, middle column: 1/4, 1/2, 1/2 | by hand, with a check on grids | same note |
| Table 1, right column: 1/3, 1, 1 | Lean | `research/next-paper/spec-to-bound/SpecToBound.lean` `sound` |
| Reverse question: the largest possible number, and a flux that reaches it, for real t > 0 and real a, b, z ≥ 0 | Lean | `research/numspec-semantics/rigidity/joint/Joint.lean` `Joint.radius_isGreatest` |
| The same at t = 1 with rational values, found by a program | Lean | `research/numspec-semantics/rigidity/inverse/Inverse.lean` `upper_bound`, `synthesize_sound`, `synthesize_complete`, `rejected_iff` |
| With Rusanov's three values the largest number is 1/2 | Lean | `research/numspec-semantics/rigidity/inverse/Inverse.lean` `local_observations`, `synthesized_half` |

## 4 From one spec to a solver run: Burgers

| Claim | How known | File |
|---|---|---|
| Table 2, Lean rows (difference of fluxes, consistency, Lipschitz, monotone up to 1, CFL kept) | Lean | `research/milestone-burgers/Godunov.lean` `godunov_H2_to_H6`; for the flux read from the spec, `research/milestone-burgers/GodunovSpec.lean.in` `spec_godunov_H2_to_H6` |
| Table 2, rows on the run's data, ratio, settings, flux and boundary | exact check | `research/milestone-burgers/END_TO_END.md` |
| Table 2, class of the initial data | argued | `research/milestone-burgers/H10_REDUCTION.md` |
| Convergence, and error of order √Δx | source | `research/milestone-burgers/CONVERGENCE_SCOPE.md` |
| Kuznetsov's proof is for the Lax scheme only | source | same note |
| One setup is covered; three others and PyClaw's defaults are not | exact check and argued | `research/milestone-burgers/END_TO_END.md` |
| Variable steps: L¹ error at most \|a − b\|(√(MtΔx) + Δx), rarefaction | Lean | `research/milestone-burgers/FanRate.lean` `fan_rate`, `fan_rate_between` |
| The same for a shock, and for either jump | Lean | `research/milestone-burgers/ShockRate.lean` `shock_rate`, `shock_rate_between`, `jump_rate` |
| A jump inside a cell adds at most \|a − b\|Δx/2; PyClaw's accepted steps meet the condition; the route applies to the notebook's three runs | argued | `research/milestone-burgers/NOTEBOOK_RUNS_STATEMENT.md` |
| Godunov keeps range and total variation exactly up to λ max\|u\| = 1 | by hand | `research/milestone-order2/FIRST_ORDER_LIMIT.md` |
| Data −1, 2, −1, 0 at λ = 7/4: mean-speed Courant number 7/8, a cell reaches 5/2 | exact check | same note |
| With edge speeds the Courant number of non-constant periodic data is λ max\|u\| | by hand | same note |

## 5 Second order

| Claim | How known | File |
|---|---|---|
| Range and total variation kept exactly when L ≤ 1 − P/8, four limiters, entropy fix off or on | Lean | `research/milestone-order2/exact-limit-lean/NotAbove.lean` `pyclaw_range_iff`, `pyclaw_tv_iff` |
| The same step with the textbook superbee formula: 3/4 | Lean, for a formula we wrote and not a transcription | same file, `superbee_range_iff`, `superbee_tv_iff`, `superbee_fix_range_iff`, `superbee_fix_tv_iff` |
| Enough for any number of cells | Lean | `research/milestone-order2/exact-limit-lean/Enough.lean` `enough`, `enough_fix` |
| Six cells break it above the limit, with data 1, 1, 1 − ε, B, B, B, B = 1/λ − 1, small ε | Lean | `research/milestone-order2/exact-limit-lean/NotAbove.lean` `not_above` |
| The Python source means the Lean definition | tested, 6312 cells | `research/milestone-order2/exact-limit-lean/RESULTS.md` |
| Continuous integration checks the recorded run and does not run Lean | description | `tests/test_order2_exact_limit_lean.py` |
| A clean-room AI session, blind to our notes and not to the literature, reached the same limits | recorded run; its proof is by hand, read by another language-model session and not machine-checked | `research/milestone-order2/blind/README.md` |
| At 0.9 the excess is at most 1/2880 (minmod) and 1/80 (others) | Lean | `research/milestone-order2/exact-limit-lean/Excess.lean` `excess`, `excess_fix` |
| Minmod reaches 1/2880 | Lean | same file, `excess_attained` |
| MC, the second entry and textbook superbee reach 1/80; van Leer unknown | exact check | `research/milestone-order2/EXACT_LIMIT.md` |
| At 0.9 by PyClaw's own measure, about 1% with minmod on data of one sign | searched | same note |
| Harten, Sweby, LeVeque section 12.8 (Courant numbers below 1/2); no exact threshold found; Jiang, among others, not read | source | same note, table of sources |
| MUSCL-Hancock with Rusanov: 2/θ − 1 | Lean | `research/muscl-hancock/lean/RusanovLimit.lean` `exact_limit` |
| MUSCL-Hancock with Godunov: min(D(t₀), 4 − 2θ), and t₀ exists and is unique | Lean | `research/muscl-hancock/lean/GodunovLimit.lean` `exact_limit`, `exists_t0`, `t0_unique` |
| Value 0.960 at θ = 1.5 | computed from the formula | `research/muscl-hancock/GODUNOV_LIMIT.md` |
| Tong, Yan and Chen: a sufficient condition on the Rusanov curve at (√3 − 1)/2 | source, preview only | `research/muscl-hancock/RUSANOV_LIMIT.md` |

## 6 Roe

| Claim | How known | File |
|---|---|---|
| One step: positive for all wet data exactly when the cubic is ≤ 0 | by hand, then Lean | `research/milestone-sw/ROE_WET.md`; `research/next-paper/roe-limit-lean/Limit.lean` `lowerBound_iff_cubic`, `failingCase_iff_cubic`, `result` |
| Blind test: 0.8325 and 0.885706, both targets missed, its checker unsound | recorded run | `research/next-paper/derived-cfl/RUN_REPORT.md` |
| Both numbers proved afterwards | Lean | `research/next-paper/roe-lean/Lower.lean` `lower`, `result` |
| Einfeldt et al., Bouchut p. 24, Gallice pp. 695 and 700 | source | `research/next-paper/derived-cfl/ROE_PRIOR_ART.md` |
| Pelanti et al., eq. (48) and Lemma 4.2; no earlier statement of the exact limit found; two papers not read | source | `research/milestone-sw/ROE_PRIOR_WORK.md` |
| A few lines from (48) give the limit 1/5 | by hand | same note |
| Run, statements 1 and 2 (two cells) | Lean | `research/next-paper/roe-run-lean/Run.lean` `run_ends`, `no_cfl_limit_for_a_run` |
| Run, statement 3 (longer rows) | Lean | `research/next-paper/roe-run-lean/LongRun.lean` `long_run_ends`, `no_cfl_limit_on_a_row` |
| Table 3 | outward-rounded intervals, not Lean | `research/milestone-sw/ROE_RUN.md` |
| PyClaw's step rule: zero or negative before time 2.7 | by hand, under the stated assumption | same note |
| Pelanti et al. report a crash at CFL number 0.1 | source | `research/milestone-sw/ROE_PRIOR_WORK.md` |
| Clawpack's Fortran entropy fix changes nothing at this start | measured, one compiler | `research/milestone-sw/ROE_EFIX.md` |
| Both Harten–Hyman fixes keep this start positive to time 40 | measured | same note |
| First fix: exact whole-run limit 2/3 | Lean | `research/next-paper/hh1-run-lean/Hh1Run.lean` `hh1_run_positive`; `research/next-paper/hh1-run-lean/Limit.lean` `hh1_limit` |
| Second fix: exact whole-run limit about 0.88856 | Lean | `research/next-paper/hh2-run-lean/Hh2Run.lean` `hh2_scheme_run_positive`; `research/next-paper/hh2-run-lean/Hh2Limit.lean` `hh2_limit`; `research/next-paper/hh2-run-lean/Kappa.lean` `one_div_kappa2`, `kappa2_attained` |
| That theorem is about the flux defined by cases; the single formula in the file divides 0 by 0 at some faces | description | `research/next-paper/hh2-run-lean/RESULTS.md` |
| Second fix never gets past a finite time from two cells of equal depth h with velocities −V and V, V > √(gh) | Lean | `research/next-paper/hh2-run-lean/Hh2Stall.lean` `hh2_run_stalls`, `hh2_stalls_at_every_cfl` |
| HLL keeps every depth positive for a run up to CFL number 1 | Lean | `research/next-paper/hll-run-lean/HllRun.lean` `hll_run_positive` |
| This includes the start of the failing Roe run | Lean | same file, `hll_run_from_the_roe_start`, `hll_run_from_rowStart` |
| Results of this kind are classical (LeVeque p. 329) | source | `research/milestone-sw/SCOPE.md` |
| A binary64 HLL step returns zero depth and is accepted | measured | `research/milestone-sw/HLL_FLOAT.md` |
| Our HLL formulas match PyClaw's solver | tested | `research/next-paper/hll-run-lean/RESULTS.md` |

## 7 Evaluation

| Claim | How known | File |
|---|---|---|
| Freeze, three sets, failure rules and ten predictions before any input | record made before the run | `benchmark/prereg/20261223T171921Z-burgers-unseen-fluxes.md` |
| Table 4, set A; times; distinct functions; reasons for no answer | measured; each number in Lean | `research/next-paper/unseen-fluxes/set-a/README.md` |
| Two formulas count as the same function when they agree at 55 pairs of states | tested, not proved | same file |
| Table 4, sets B and I | measured; each number in Lean | `research/next-paper/unseen-fluxes/run-1/README.md` |
| Three of ten predictions failed | measured | `research/next-paper/unseen-fluxes/README.md` |
| All 131 positive limits: monotone at R by exact check, failing pair 1% above | exact check and searched pairs | `research/next-paper/draft/unseen-fluxes-section.md` |
| The 20 answers R = 0: failure at 1/100 by exact check, the value 0 by Lean alone | exact check, Lean | same note |
| Judge caught all changed limits on 31 trial formulas; errors in R below 1% not tried; a wrong definition cannot be caught | tested; the limits as stated there | `research/next-paper/unseen-fluxes/README.md` |
| One more list of about 10 fluxes from a colleague is promised and has not been run | record made before the run; status | `benchmark/prereg/20261223T171921Z-burgers-unseen-fluxes.md`; `research/next-paper/draft/unseen-fluxes-section.md` |

## 8 Related work

| Claim | How known | File |
|---|---|---|
| Boldo, Tekriwal, Immler; the Lean libraries; the separate tool; what we did not find | source, with the limits stated there | `research/next-paper/PROVER_COMPARISON.md` |
| Computer algebra and quantifier elimination for stability | source | `papers/scheme-claims/main.tex` |
| Phocus bounds the Courant number and total variation | source | `papers/sclit-2027/discussion.tex` |
| Pilot with Phocus on one Burgers example, no ranking | measured | `research/phocus-comparison/README.md`, `research/phocus-comparison/RESULTS.md` |

## 9 What is not shown

This section repeats limits stated in the files above. The replay limits are in `research/milestone-order2/exact-limit-lean/RESULTS.md`
and `research/next-paper/roe-limit-lean/RESULTS.md`.

## Appendix: the older Python checker

| Claim | How known | File |
|---|---|---|
| 486 claims against Z3 and cvc5; 428, 1 and 57; the 30 controls | measured | `papers/sclit-2027/evaluation.tex` |
| Sections of 14 sources, 64 claims, 63 readings selected; 56, 3 and 4; the lecture notes' "like" | measured; the intended interpretation recorded before the run and matched to a reading afterwards | same file |
| Rusanov example included on purpose; 102 eligible textbook entries left out under a cap set in advance | description | same file |
