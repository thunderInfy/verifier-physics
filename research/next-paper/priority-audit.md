# What main supports for the next paper

Audit of main on 2026-12-22. We read theorem statements, ran the two recounts and two Roe scripts below, and ran no Lean. "Lean-checked" means that the statement is in the file and the repo records a successful check.

## 1. The five priorities

| Priority | Strongest result on main | Scope | Status | Biggest gap |
|---|---|---|---|---|
| 1. Novelty | Sharp CFL 1/3 for local Rusanov on Burgers: `papers/sclit-2027/rusanov.tex`; SSP comparison: `research/ssp-comparison/RESULTS.md` | One flux. SSP: 48 of 48 pairs on 12 known tableaux. Phocus: one known pilot box, no pair with exact evidence from both tools (`research/phocus-comparison/RESULTS.md`) | 1/3 Lean-checked; comparisons numerical, with exact SSP radii | Key sources unread; no fair Phocus result; no theorem-prover comparison. *Update 2026-12-23: that comparison is now `research/next-paper/PROVER_COMPARISON.md`* |
| 2. New mathematics | Sharp one-step depth-positivity limits for the first-order Roe solver: `research/milestone-sw/ROE_WET.md` | Shallow water, PyClaw's Roe formula, no entropy fix, no sources, periodic, every exact interface fan wet, real arithmetic | Written proof; exact Python checks on samples | As of 22 December 2026: no Lean; found by hand, not derived by the tool. *Update 2026-12-23: the state-CFL limit now has a Lean proof, `research/next-paper/roe-limit-lean/Limit.lean`; the wave-CFL limit is still by hand only* |
| 3. Formal correctness | File bytes to sharp radius, with soundness: `research/numspec-semantics/pipeline/Pipeline.lean` | Two JSON layouts, small expression syntax, Burgers fluxes quadratic on cones | Lean-checked | The production reader and command line do not use it |
| 4. Experiments | 486 SMT cases, 60 s limit: `papers/sclit-2027/evaluation.tex` | Mostly three-point scalar stencils: 428 agree, 1 weaker, 57 inconclusive | Numerical. All 58 since resolved exactly, 9 as malformed inputs, after the fact (`research/sclit-tvd/RESULTS.md`, `research/sclit-entropy-positivity/README.md`) | No unseen-scheme test found; no scaling study |
| 5. Reproducibility | Replay instructions: `papers/sclit-2027/supp-reproduce.tex` | Archived proof replay: 4,862 s and 5 GB (`research/replay-rusanov/README.md`) | Repeated only by the team | No outside run |

**On 1/3.** No prior statement found in two extended web searches, other than our own public paper (arXiv 2612.27144). Toro and Tokareva (arXiv 2412.03522) treat Rusanov monotonicity, but for linear advection only (introduction read, not the whole paper). The bound is elementary, and our paper claims no priority; nor should the next.

### Recount for priority 3

| Data | Command | Verdicts | Exact Python only | Known narrower |
|---|---|---|---|---|
| Paper's pin | `uv run python tools/sign_cover.py table --check --store papers/scheme-claims/lean_measured_b2cafbe.json` | 278 | **51** | **11** |
| Current main | `uv run python tools/sign_cover.py table --check` | 380 | **62** | **13** |

Both match the committed tables, `benchmark/sign_cover/ASSURANCE_PIN.md` and `benchmark/sign_cover/ASSURANCE.md`. They recount stored Lean records, not a fresh Lean run.

Later Lean files cover part of the pinned gap, but the classification does not count them:

- `research/closed-cfl/Closed.lean`: all 11 narrower statements, on closed intervals.
- `research/periodic-linear/Periodic.lean`: 7 of the 51. `research/periodic-error/Error.lean`: 4 more. That leaves 40.

In all three, the step from specification to Lean statement is manual, so the gap is not closed.

### Burgers milestone: from one spec to a convergence report

[END_TO_END.md](../milestone-burgers/END_TO_END.md) records a chain that starts from one spec, `specs/burgers.json`.

- **Generated:** 43 files in `specs/generated/burgers/`, including the scheme rows the checker reads, Lean statements, the solver settings to require and a convergence report. The generator runs no Lean.
- **Lean-checked:** one theorem, `spec_godunov_H2_to_H6` in `research/milestone-burgers/GodunovSpec.lean.in`, about the Godunov flux Lean reads from the spec's bytes. For every box [m, M] and fixed λ = Δt/Δx > 0 with λ·max(\|m\|, \|M\|) ≤ 1, in real arithmetic, it gives consistency (H3), a Lipschitz bound on the box (H4), monotonicity on the box (H5), and, for data in the box, the CFL bound at every later step (H6). It also states conservation (H2), but that holds by the definition of the update: the spec gives only a flux.
- **What that grade rests on:** a recorded Lean run, `research/milestone-burgers/GodunovSpec.check.json`. CI does not rerun Lean. The grade lapses if the spec, the Lean sources, the toolchain or the Mathlib pin change.
- **Checked in exact Python:** for one fixed-step PyClaw setup, its settings, its boundaries and the CFL bound at the initial data.
- **Argued on paper:** that a Lipschitz bound on a box is enough for the cited theorem, and the reduction of the initial data.
- **Limits:** one spec. The convergence theorem is cited, not proved here, and the PyClaw run, which uses floating point, is not proven. The cited theorem's fixed-step route covers only that setup. The published notebook's variable-step runs are not covered by it; a second route in the report covers them by the L1 bound in the next bullet, up to the time each run reaches. The second route also decides a fixed-step run that reaches the final time. It prints the bound and does not judge the quality of a run at N = 200. See [NOTEBOOK_RUNS_STATEMENT.md](../milestone-burgers/NOTEBOOK_RUNS_STATEMENT.md).
- **An L1 bound for the notebook's runs:** for one jump a | b with a ≤ 0 or b ≥ 0, the L1 error on the window is at most \|a − b\|(√(MTΔx) + (3/2)Δx), M = max(\|a\|, \|b\|), at every time up to the one the run reaches (NOTEBOOK_RUNS_STATEMENT.md, Statement N).
  - Proved in Lean, for the scheme over the real numbers, with the jump on a cell face and accepted steps: \|a − b\|√(MtΔx) at the end of a step (`fan_rate`, `shock_rate`, both in `jump_rate`), plus \|a − b\|Δx inside a step (`fan_rate_between`, `shock_rate_between`), and the limit (`fan_limit`, `shock_limit`).
  - Proved in Lean, for PyClaw's step as we transcribed it: the bound with (3/2)Δx for a jump anywhere in its cell, with at least one cell on each side, and that PyClaw's accepted steps (`cfl_max` ≤ 1) meet the condition (`pyclaw_jump_bound`, `research/milestone-burgers/JumpRun.lean`).
  - Read and tested, not proved: that the transcription matches PyClaw's source.
  - Proved in Lean: the explicit fan and shock are entropy solutions of Burgers' equation, in Kruzkov's sense, on the whole line (`jumpSolution_shift_isEntropySolution`, `research/milestone-burgers/EntropySolution.lean`).
  - Cited: that each is the only one (Kruzkov 1970).
  - Not covered: floating-point numbers, and a > 0 > b. The bound is not sharp, and we have not searched for this proof in print.

## 2. Three results that could carry a paper

### First: when does the Roe solver keep water depth positive?

**Statement.** Take the first-order Roe update for the shallow-water equations on a periodic grid, with positive depths and data whose exact Riemann solutions stay wet. One step keeps every depth positive up to a sharp limit: 0.426–0.427 if CFL uses the Roe wave speeds, 0.885–0.886 if it uses \|u\|+√(gh) of the cell states. At state CFL at most 1/2, two steps are safe, but a third can fail: three cells starting at depths (1, 1, 3) reach a negative depth.

**Proved.**

- Limits and sharpness: `research/milestone-sw/ROE_WET.md`. Two steps: `research/milestone-sw/ROE_HALF.md`. One and two cells never fail: `research/milestone-sw/ROE_TWO_CELLS.md`. These are written proofs. *Update 2026-12-23: the one-step state-CFL limit and its sharpness are now also proved in Lean (`research/next-paper/roe-limit-lean/Limit.lean`, recorded run in `RESULTS.md` there). The wave-CFL limit is still by hand only.*
- Third-step failure: rational interval certificate, `research/milestone-sw/roe_later.py`, described in `research/milestone-sw/ROE_LATER.md`. We ran it and `research/milestone-sw/roe_wet.py`; both pass.
- PyClaw's adaptive controller accepts all three steps: `research/milestone-sw/ROE_CONTROLLER.md` (recorded run, not repeated here).
- Lean-checked: HLL keeps depth positive at wave CFL at most 1, and a separate one-step Roe failure (`pyclaw_hll_depth_pos` and `roe_r3_negative_depth` in `lean/PhysVerify/ShallowWaterHLL.lean`).

**Closest prior work.** [ROE_PRIOR_WORK.md](../milestone-sw/ROE_PRIOR_WORK.md) lists the sources read, including all of Pelanti, Bouchut and Mangeney (2011) and the positivity section of Clawpack's online Riemann book.

- *Known:* the formula for the Roe middle depth and when it is negative (Pelanti et al., eq. (48)). Roe can lose positivity; Clawpack's book says so for h=1, u=∓1.5, which is wet data at g=1. Wave CFL at most 1/2 is safe when all Roe middle depths are nonnegative (Pelanti et al., Lemma 4.2).
- *Follows in a few lines:* some positive CFL number is enough on wet data.
- *No earlier statement found:* the two sharp limits on wet data, and the failure at step three on wet data. Pelanti et al. do report safe first steps and then a crash, numerically, on data that form a vacuum.

Einfeldt, Munz, Roe and Sjögreen (1991) and Bouchut's 2004 book are still unread. The 1991 paper could change this, so first place is provisional.

*Update 2026-12-23:* we have now read the 1991 paper in full and Bouchut's book in part (the rest only by keyword search). We found no CFL number for positive depth with the unmodified Roe scheme in either. The closest is a partial case that we derived from Bouchut's Prop. 2.11, which the book does not state: with S the largest \|u\|+√(gh) of the cell states, λS ≤ 1/2 keeps depth positive when both Roe middle depths are positive. It does not cover all wet data. Two papers by Murillo et al. (both 2009; this note first dated one of them 2008) are still unread and, of the works we saw cited, are the likeliest to hold such a condition, so first place stays provisional. See [ROE_PRIOR_ART.md](derived-cfl/ROE_PRIOR_ART.md). *Update 2026-12-24:* Murillo and Navas-Montilla (2016) give a time-step restriction for positive depth with Roe's solver, (214), that depends on the data. They state no CFL number for it, but its infimum over wet data (our calculation) is our one-step constant 0.885433. See section 7 of the same file. A 2010 paper by Murillo and García-Navarro joins the unread list. *Later update 2026-12-24:* that 2010 paper is now read (section 8 of the same file). None of our limits is in it: it restricts the step by the data at one subcritical face when the Roe middle depth is negative, and states no one CFL number for all wet data. Three papers by Murillo et al. are still unread, two of 2009 and one of 2007 (doi 10.1002/fld.1417), so first place stays provisional. *Update 2026-12-25:* those three are read (sections 9–11 of the same file). None states one of our limits. The J. Comput. Phys. paper of 2009 has a data-dependent whole-cell step, (49), whose infimum over wet data (our calculation) is again 0.885433. The wording of (97)–(98) in the 2007 paper allows two readings; the literal one lists a second condition, and we claim no conflict. *Later update 2026-12-25:* the group's 2006 paper (Int. J. Numer. Meth. Fluids 52, 1059–1092) is read too (section 12 of the same file). None of our limits is stated in it. Its (73) is the same rule as (49) and the earliest source we found for the whole-cell step. We found no earlier statement of our limits in the sources we read; some works they cite are unread, so the verdict stays provisional.

**Strongest objection.** "Everyone knows Roe is not positivity preserving. You sharpen a constant for a method nobody should use near dry states, and your verifier did not find it." The answer is the sharp limits and a delayed loss that a published controller accepts.

### Second: a sharp Courant bound computed from the flux, and its inverse

**Statement.** For a class of piecewise-quadratic Burgers fluxes, a verified program reads the flux and returns the exact largest CFL number for which the update is monotone, for every positive time-step ratio. Conversely, given three values of a flux, there is a formula for the largest monotone CFL number any consistent flux with those values can have, and one flux attains it. For the values Rusanov takes, the optimum is 1/2 against Rusanov's 1/3.

**Proved.** Lean-checked: `sound` and `success_iff` in `research/numspec-semantics/pipeline/Pipeline.lean`; the 1/3 instance against a separately written target in `research/numspec-semantics/pipeline/Regression.lean` and `research/next-paper/independent-target/full/target.lean`; the inverse theorem in `research/numspec-semantics/inverse-target/Bridge.lean`.

**Closest prior work cited.** Phocus, which bounds Courant numbers in nonlinear solvers (`papers/sclit-2027/discussion.tex`). The draft in `papers/workshop-numspec-inverse/` has only two references.

**Strongest objection.** "This is one scalar equation and one property. The 1/3 is a short calculation already in your own paper, and the verified reader is not the tool you evaluate."

### Third: sharp viscosity constants for power entropies

**Statement.** For Burgers and each even entropy power p, there is an explicit sharp constant for the Rusanov-type viscosity that gives the two-state entropy inequality: 1/3 for p=2, 1/5 for p=4, about 0.245 for p=6, then rising to 1. No constant below 1 works for all even powers.

**Proved.** Written proof in `research/entropy-viscosity/proof.md`; exact Python for p=2, 4, 6 in `research/entropy-viscosity/replay.py` (not run here). No Lean.

**Closest prior work cited.** None in its notes. Tadmor and Zhong (2006) treat Burgers power entropies and must be read first.

**Strongest objection.** "A calculus exercise about one interface; no consequence for a real scheme."

The order of the first two is a judgement: the first concerns published code, the second is better verified. If the unread 1991 paper or Bouchut's book contains the limits, they swap. *Update 2026-12-23:* the 1991 paper does not contain them, and we did not find them in Bouchut's book (read in part), so the order stands. The same condition now applies to the unread Murillo papers of 2009 and 2010: if either contains the limits, they swap. *Update 2026-12-24:* the 2010 paper does not contain them, so the order stands. The condition now applies to the three unread Murillo papers, two of 2009 and one of 2007: if any of them contains the limits, they swap. *Update 2026-12-25:* none of the three contains them, so the order stands. *Later update 2026-12-25:* the 2006 paper by the same group does not contain them either. The condition now applies to the works still unread, listed at the ends of sections 8–12 of [ROE_PRIOR_ART.md](derived-cfl/ROE_PRIOR_ART.md).

## 3. What to leave out

- **Finite precision: leave it out.** Its cleanest theorem says that all compact dyadic local updates are exact at p bits if and only if p ≥ 538 (`compactDyadic_update_iff` in `research/numspec-semantics/rational-dyadic-sharp/DyadicSharp.lean`). But `research/numspec-semantics/README.md` says the model covers neither hardware nor the command line. Thresholds of 405–430 bits tell binary64 users nothing.
- Four-value inverse theorems (`research/numspec-semantics/fourth-value/Slack.lean`): appendix at most.
- Periodic error rates (`research/periodic-error/ADJUSTED.md`): textbook schemes, sine data.
- Minimal TVD test periods (`research/tvd-periods/README.md`): a separate note.
- Phocus or NodePy as a ranking: the evidence supports neither.
- `research/numspec-sharp/README.md`: exact Python only; claims no novelty.
- Raw counts.

## 4. What to do next

1. **Read the 1991 paper, then put the two one-step Roe limits in Lean.** *Update 2026-12-23:* the 1991 paper is read and summarized in [ROE_PRIOR_ART.md](derived-cfl/ROE_PRIOR_ART.md); it does not state the limits. The papers to read next are two by Murillo et al. (2009) and one by Murillo and García-Navarro (2010), listed at the end of section 6 there. *Update 2026-12-24:* the 2010 paper is read (section 8 there) and does not state the limits. The papers to read next are the two of 2009 and one of 2007 by Murillo et al. (Int. J. Numer. Meth. Fluids 54(5), 543–590, doi 10.1002/fld.1417). *Update 2026-12-25:* all three are read (sections 9–11 there) and do not state the limits. *Later update 2026-12-25:* the group's 2006 paper (same journal 52, 1059–1092) is read (section 12 there) and does not state the limits. The paper to read next is the source it gives for the stability of its step (57): Murillo, García-Navarro, Brufau and Burguete, same journal 50(1), 63–102, doi 10.1002/fld.1036.
   - *Finish line:* the 1991 paper read and summarized (Pelanti et al. is done); Lean proofs of both one-step limits and their sharpness, stated on a definition matched to pinned PyClaw source.
   - *Update 2026-12-23:* the state-CFL half is in Lean (`research/next-paper/roe-limit-lean/Limit.lean`), about the formulas in its problem file, not PyClaw's code. The wave-CFL half is still by hand only.
   - *Falsified by:* a wet state failing at or below a limit, or a prior statement of the result. Read first; this could end the project.
2. **Have the tool derive a sharp positivity limit for a published solver.**
   - *Finish line:* from a specification alone, the production command returns the sharp HLL or Roe limit, a proof and a failing state above it, checked against a target written separately.
   - *Falsified by:* the search needing the hand-found worst-case family as input. No sharp HLL limit above 1 was seen on main.
3. **Connect the production reader to the verified semantics, then test on unseen schemes.**
   - *On main:* `physverify.spec` already generates Lean statements from the Burgers spec. It runs no Lean and does not use the verified reader. The Godunov theorem in section 1 is about the spec's bytes, but it was written by hand for that one row and has its own reader, `research/milestone-burgers/SpecReader.lean`.
   - *Finish line:* generated Lean statements, checked by the kernel, replace manual ones and the 62 and 13 fall on recount; then a frozen tool runs on schemes chosen by someone outside the team, who also repeats the replay, reporting coverage, time and memory.
   - *Falsified by:* a generated statement that differs from its specification, or most unseen schemes ending in UNKNOWN.

## 5. Mismatches

- The 51 and 11 describe the paper's pin; current main has 62 and 13.
- The paper's Lean shows failure above 1/3 only at time-step ratio 1 and scales by hand. Main now proves it for every positive ratio.
- **Fixed:** `research/milestone-sw/SCOPE.md` said no Lean citation exists for HLL. The row is now marked superseded and gives the scope from `docs/systems.md`.
- **Left as is:** `research/ssp-comparison/README.md` says only setup and smoke calls ran. It is the frozen document from before the measurements, and `offline.py` checks its hash, so an edit breaks the replay. `research/ssp-comparison/RESULTS.md` reports the full run.
- **Fixed:** the workshop draft now says that "piecewise quadratic" in the inverse theorem allows any finite partition.
