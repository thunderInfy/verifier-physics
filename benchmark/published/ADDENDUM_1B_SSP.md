# Published claims, stage 1b, SSP share: addendum to the preregistration

- Written 2026-12-12 (UTC). Scope and run-selection rule fixed at **2026-12-12T18:44:38Z**, after reading only tables
  of contents, abstracts and first pages, before any sentence was collected (section 1). Readings and predictions
  fixed at **2026-12-12T19:08:11Z** (`FROZEN_UTC` in build_1b_ssp.py); the files were committed later the same day.
  **No `physverify` check, of any kind, has been run on any spec here** (section 10 lists what was run).
- Base: `2e2c6cc20073d82f683b207c950349f1f06d0416` (stage 1 on main; checker code untouched). Stage-1 files
  (PREREG.md, claims.json, CANDIDATES.md, build.py, SHA256SUMS, specs/*.json) are not edited; their pinned sums
  still hold.
- The other share of stage 1b (the other books) is a separate addendum with its own suffix; nothing here overlaps it.
- Files: [claims_1b_SSP.json](claims_1b_SSP.json) (22 claims, 50 readings; the schema of claims.json plus `stage:
  "1b"`, `run` and `duplicates` per claim), [CANDIDATES_1B_SSP.md](CANDIDATES_1B_SSP.md) (every sentence of the chosen
  sections, in or out, with the reason), [specs/1b_ssp/](specs/1b_ssp/) (43 new specs; 4 stage-1 specs reused
  unchanged), [build_1b_ssp.py](build_1b_ssp.py) (writes claims_1b_SSP.json and specs/1b_ssp/ from one data block;
  `--check`, `--table`), [SHA256SUMS_1B_SSP](SHA256SUMS_1B_SSP).
- Who: one automated session of the team (a language model) wrote the readings; four reading sessions classified the
  sentences from page images (CANDIDATES_1B_SSP.md says how). No specialist read the readings. The team reviews
  them before stage 2.

## 1. Scope (fixed before collecting)

**Rule.** Stage 1's rule, unchanged: rules (a) and (b), no filtering on outcome, one in-scope sentence = one claim,
readings with roles `alternative`, `conjunct`, `instance` (PREREG.md section 1).

**Scoping.** The rule takes whole sections. For books and long papers we chose the sections whose subject is a
property some kind of the checker states, and only those, as the brief allows. The time-stepping kinds
(`ssp_coefficient`, `ssp_class_preserves`, `ssp_class_preserves_exists`, `ssp_preserves`, `ssp_preserves_all_n`) are
all about **explicit one-step Runge-Kutta methods** in Butcher or Shu-Osher form and nonlinear (convex-combination)
strong stability. So we chose the sections on explicit SSP Runge-Kutta methods, their Shu-Osher form, their SSP
coefficient, bounds on it, and specific optimal or low-storage explicit SSP methods. We did not choose, each because
no kind states its subject: linear constant-coefficient SSP (the threshold factor of a stability polynomial is no
kind, and `ssp_preserves` needs a specific spatial scheme, which those sections do not give); implicit Runge-Kutta
methods (every kind is explicit only); linear multistep, multistep multi-stage and two-step Runge-Kutta methods;
downwinding (no kind models the downwind operator); deferred correction; numerical experiments; applications; order
conditions and orders of accuracy (excluded by rule (a) by name).

| Source | Chosen | Not chosen (why) |
|---|---|---|
| GKS11 book | Ch. 2 (pp. 9-24), Ch. 3 (pp. 25-42), Ch. 5 (pp. 63-76), Ch. 6 (pp. 77-90) | Ch. 1 overview/history; Ch. 4 linear; Ch. 7 implicit; Ch. 8 multistep; Ch. 9 multistep multi-stage; Ch. 10 downwinding; Ch. 11 applications |
| GKS09 review | 1.3, 2 (intro), 2.1, 3 (intro), 3.1 with Tables 3.3-3.4, 3.1.1 | 1.1-1.2 introduction and examples; 1.3.1 downwinding; 1.4-1.4.2 contractivity (headings name neither explicit SSP RK nor the SSP coefficient); 2.1.1 implicit; 2.2 multistep; 2.3 general linear; 3.1.2 linear; 3.2 implicit; 4 multistep; 5 deferred correction; 6 |
| GST01 SIAM Rev. | Sections 2 and 4 | 1; 3 linear; 5 multistep; 6 implicit; 7 |
| KGM11 arXiv | Section 1 | 2-6 and the appendix: two-step methods |
| HNW87, 1st ed. 1987 | none (table of contents read): no section on SSP coefficients, Shu-Osher form or absolute monotonicity | its Runge-Kutta material is order conditions (rule (a)) |
| AM225 notes | none (all 6 pages read): order conditions only | rule (a) |

The GKS09 sections were fixed by the rule above after a heading-only pass of the whole review; that pass saw the rest
of the text (CANDIDATES_1B_SSP.md section 3 lists the sentences outside the sections that the rule would likely
admit).

## 2. Run selection (fixed before collecting)

If more than 25 claims were IN, all would still go into CANDIDATES and claims_1b_SSP.json with readings, and the run
set would be: per source unit (GKS11 Ch. 2, Ch. 3, Ch. 5, Ch. 6, GKS09, GST01, KGM11, in that order) the first 3 IN
claims in page order, then the remaining slots up to 25 round-robin over the units in that order. A duplicate (the
same property of the same method in two sources, or twice in one source) is one claim with several citations, the
book's citation primary, counted in the primary unit. **Result: 22 claims, so all 22 are in the run set** (`run:
true` for every claim; `run_set()` in build_1b_ssp.py implements the rule).

## 3. Sources

| Id | Source | Copy | Page numbers |
|---|---|---|---|
| GKS11 | S. Gottlieb, D. Ketcheson, C.-W. Shu, *Strong Stability Preserving Runge-Kutta and Multistep Time Discretizations*, World Scientific, 2011 | team's local PDF, page images | printed = PDF - 13 |
| GKS09 | S. Gottlieb, D. I. Ketcheson, C.-W. Shu, *High order strong stability preserving time discretizations*, J. Sci. Comput. 38 (2009) 251-289; preprint of April 17, 2008 | team's local PDF (47 pp.), page images | preprint pages = PDF pages |
| GST01 | S. Gottlieb, C.-W. Shu, E. Tadmor, *Strong stability-preserving high-order time discretization methods*, SIAM Review 43 (2001) 89-112 | team's local PDF, page images | journal = PDF + 88 |
| KGM11 | D. I. Ketcheson, S. Gottlieb, C. B. Macdonald, *Strong stability preserving two-step Runge-Kutta methods*, arXiv:1106.3626v1 | team's local PDF, page images | printed = PDF |
| HNW87 | E. Hairer, S. P. Norsett, G. Wanner, *Solving Ordinary Differential Equations I: Nonstiff Problems*, Springer, 1st ed. 1987 | team's local OCR scan, table of contents only | printed = PDF - 18 |
| AM225 | C. H. Rycroft, *AM225: General structure of Runge-Kutta order conditions*, course notes, 6 pp. | team's local PDF, page images | printed = PDF |

The copies are not committed (copyright). Their sha256 is **not recorded**: this session could open the folder only
through a page-image reader (no shell access to it), so it could not hash the files. A reviewer with shell access
should add the hashes in a dated note. The sources are for reading and short citation only. Only the run set is
quoted: one sentence or one table row per claim, verbatim up to formula typesetting (plain text), with its page. The
other rows of CANDIDATES_1B_SSP.md give page, verdict and a reason category, with no quote and no paraphrase (trimmed
at 2026-12-12T21:14:13Z; [CORRECTIONS.md](CORRECTIONS.md)).

## 4. Conventions every reading uses

- **Prediction**, **source agrees if**, **mismatch**: as stage 1 (PREREG.md sections 3 and 4.3). `predicted_agreement`
  is null where the prediction is UNKNOWN or MALFORMED (counted "undecided").
- **C.** `ssp_coefficient` is the method's SSP coefficient, the best min alpha/beta over all its Shu-Osher forms (the
  book's "SSP coefficient of a method", p. 33), which is the checker's radius of absolute monotonicity of the tableau
  entered. Where a sentence gives the ratio of **one printed form** ("(2.14) yields C(alpha,beta) = 1/2"), one reading
  is the one-member class of that form with c = that value (`ssp_class_preserves`, stage 1's reading of "c = 1 in
  (1.9)") and one is the method-level bound C >= value. A form whose ratio is 0 asserts nothing about the method and
  no kind states the ratio of a form: those three sentences are OUT (a) (CANDIDATES_1B_SSP.md).
- **Printed decimals** (C = 1.508, C_eff ~ 0.53, 0.377, c = 0.32) are read as rounded to the last printed digit: half a
  unit on each side, written as two conjunct specs (the kind takes one relation per spec). "C = 1.508" read as exact
  equality is not a reading: the value is irrational.
- **C_eff = C/m** (GKS11 p. 19) with the stated number of stages m turns every C_eff statement into a statement about
  C. A comparison of two methods' C_eff needs a multiple of the other method's C, which the kind does not take; we use
  the other method's C **as the same source states it** (C(SSPRK(3,3)) = 1; C(SSPRK(5,4)) = 1.508), and say so in the
  reading's choices. A weak reading compares the two C directly where that is what is left without the factor.
- **Classes in Butcher form** (Observation 5.2, C <= s): written as 2-stage Shu-Osher forms with alpha_10 = alpha_20
  = 1, alpha_21 = 0, whose betas are a_21, b_1, b_2. Each explicit tableau is such a form, and the conditions ("a_21 =
  -1", "b_1 + b_2 = 1") are linear there; in general Shu-Osher coordinates the first order condition is not linear.
  A sentence saying no method of a class has a property is read twice: `ssp_class_preserves_exists` negated (faithful;
  the kind is VERIFIED by a member it finds and never REFUTED, so we predict UNKNOWN) and `ssp_class_preserves` negated
  (weaker: "not every member keeps it"; a REFUTED confirms only that).
- **Instances.** Families (SSPRK(m,2), SSPRK(n^2,3)) and theorems over all s, c are read on fixed members; a
  VERIFIED instance does not verify the family (stage 1's rule).
- **Transcriptions.** Where the printed formula is not what the source means, both are readings: the formula as
  printed, and the probable intent, with the evidence (section 7). The SSPRK(5,4) of GKS11 p. 23 is entered with
  its last alpha lowered by 1e-15 so that its last row sums to 1 (as printed it sums to 1 + 1e-15; physverify's named
  `ssprk54` makes the same change); one reading keeps it as printed.
- **Reused stage-1 specs**: `specs/gs98-rk32-coefficient.json`, `gs98-rk33-coefficient.json`, `gs98-rk32-class.json`,
  `gs98-rk33-class.json` (Gottlieb-Shu 1998 (2.4) = SSPRK(2,2) and (3.3) = SSPRK(3,3): the same coefficients and the
  same claims as GKS11 p. 19, GKS11 (2.15) and GST01 Proposition 4.1).
- **New specs that carry a pde and a scheme**: only the two of GKS-01 (upwind advection). They raise the count of
  `benchmark/differential/fix1/PARTIAL_DOMAIN.md` from 147 to 149 scanned specs; neither writes a denominator, so
  neither is checked or listed (section 10).

## 5. Claims, readings, predictions

The 22 claims (quotes, assumptions, duplicates, every choice of every reading, the one-line reason for each
prediction) are in claims_1b_SSP.json; the short form:

| Claim | Source, page | Sentence (short) | Kinds |
|---|---|---|---|
| GKS-01 | GKS11 p. 10 (PDF 23) | forward Euler + backward difference on u_t + u_x = 0 "is stable for Dt/Dx <= 1" | von Neumann |
| GKS-02 | GKS11 pp. 12-13 (PDF 25-26) | Theorem 2.1: alpha, beta >= 0 give strong stability under Dt <= C(alpha,beta) Dt_FE | SSP class |
| GKS-03 | GKS11 p. 14 (PDF 27) | the form (2.14) of the two-stage trapezoidal method "yields C(alpha,beta) = 1/2" | SSP class; SSP coefficient |
| GKS-04 | GKS11 p. 14 (PDF 27) | "still not optimal"; (2.15) "yields C(alpha,beta) = 1" | SSP coefficient; SSP class |
| GKS-05 | GKS11 p. 14 (PDF 27) | "this is the optimal value of C(alpha,beta) for this method" | SSP coefficient |
| GKS-06 | GKS11 p. 19 (PDF 32) | SSPRK(2,2) and SSPRK(3,3) "have SSP coefficient C = 1" | SSP coefficient; SSP class |
| GKS-07 | GKS11 p. 19 (PDF 32) | SSPRK(5,3) (2.20) "has C_eff ~ 0.53, larger than that of SSPRK(3,3)" | SSP coefficient |
| GKS-08 | GKS11 p. 22 (PDF 35) | the classical fourth order method: "the SSP coefficient (2.11) is equal to zero" | SSP coefficient |
| GKS-09 | GKS11 p. 23 (PDF 36) | SSPRK(5,4) "has SSP coefficient C = 1.508", "only slightly less efficient than" SSPRK(3,3) | SSP coefficient |
| GKS-10 | GKS11 p. 23 (PDF 36) | SSPRK(10,4) has "twice as large a value of C_eff" | SSP coefficient |
| GKS-11 | GKS11 p. 24 (PDF 37) | SSPRK(10,4) "has SSP coefficient C = 6" | SSP coefficient |
| GKS-12 | GKS11 p. 24 (PDF 37) | "the cost of additional stages is more than offset by the larger SSP coefficient" | SSP coefficient |
| GKS-13 | GKS11 p. 26 (PDF 39) | the reducible method (3.5) is forward Euler, "with C(alpha,beta) = 1" | SSP coefficient |
| GKS-14 | GKS11 p. 65 (PDF 78) | Observation 5.2: C > 0 implies A >= 0, b >= 0 | SSP class (exists, all), negated |
| GKS-15 | GKS11 p. 73 (PDF 86) | the SSP coefficient of any explicit Runge-Kutta method "is at most equal to its number of stages" | SSP class (exists, all), negated |
| GKS-16 | GKS11 p. 84 (PDF 97) | Table 6.1: SSPRK(5,4), C_eff 0.377 | SSP coefficient |
| GKS-17 | GKS11 p. 84 (PDF 97) | low-storage SSPRK(m,2) "has SSP coefficient m - 1" | SSP coefficient (instances m = 3, 10) |
| GKS-18 | GKS11 p. 85 (PDF 98) | "The three-stage fourth order method has C = 2" (a misprint for SSPRK(4,3), Program 6.3) | SSP coefficient |
| GKS-19 | GKS11 p. 85 (PDF 98) | "the four-stage method is 50% more efficient" than the three-stage one | SSP coefficient |
| GKS-20 | GKS11 pp. 85-86 (PDF 98-99) | low-storage SSPRK(n^2,3) has "C = R_{m,1,3} = n^2 - n" | SSP coefficient (instances n = 3, 4) |
| GST-01 | GST01 pp. 101-102 (PDF 13-14) | the 3-stage low-storage method, "resulting in a CFL coefficient c = 0.32" | SSP coefficient |
| GST-02 | GST01 p. 102 (PDF 14) | it is "less optimal than (4.2) in terms of CFL coefficient" | SSP coefficient |

All 50 readings (generated by `uv run python benchmark/published/build_1b_ssp.py --table`):

| Reading | Source, page | Role | Kind | Spec | Predicted | Source agrees if | Predicted agreement |
|---|---|---|---|---|---|---|---|
| GKS-01.R1 | GKS11 p. 10 (PDF 23) | alternative | `von_neumann_stable_under_cfl` | `1b_ssp/gks11-upwind-fe-linear-1.json` | VERIFIED | VERIFIED | yes |
| GKS-01.R2 | GKS11 p. 10 (PDF 23) | alternative | `von_neumann_stable_under_cfl` | `1b_ssp/gks11-upwind-fe-linear-11_10.json` | REFUTED | REFUTED | yes |
| GKS-02.R1 | GKS11 p. 12-13 (PDF 25-26) | instance | `ssp_class_preserves` | `1b_ssp/gks11-thm21-class-s3-c1.json` | VERIFIED | VERIFIED | yes |
| GKS-02.R2 | GKS11 p. 12-13 (PDF 25-26) | alternative | `ssp_class_preserves` | `1b_ssp/gks09-thm11-class-s3-c1-no-rowsum.json` | REFUTED | VERIFIED | **no** |
| GKS-03.R1 | GKS11 p. 14 (PDF 27) | alternative | `ssp_class_preserves` | `1b_ssp/gks11-heun-214-class-c1_2.json` | VERIFIED | VERIFIED | yes |
| GKS-03.R2 | GKS11 p. 14 (PDF 27) | alternative | `ssp_coefficient` | `1b_ssp/gks11-heun-214-coefficient-ge-1_2.json` | VERIFIED | VERIFIED | yes |
| GKS-04.c1 | GKS11 p. 14 (PDF 27) | conjunct | `ssp_coefficient` | `1b_ssp/gks11-heun-213-coefficient-gt-1_2.json` | VERIFIED | VERIFIED | yes |
| GKS-04.c2 | GKS11 p. 14 (PDF 27) | conjunct | `ssp_class_preserves` | `gs98-rk32-class.json` | VERIFIED | VERIFIED | yes |
| GKS-05.R1 | GKS11 p. 14 (PDF 27) | alternative | `ssp_coefficient` | `1b_ssp/gks11-heun-213-coefficient-eq-1.json` | VERIFIED | VERIFIED | yes |
| GKS-06.ssprk22 | GKS11 p. 19 (PDF 32) | conjunct | `ssp_coefficient` | `gs98-rk32-coefficient.json` | VERIFIED | VERIFIED | yes |
| GKS-06.ssprk33 | GKS11 p. 19 (PDF 32) | conjunct | `ssp_coefficient` | `gs98-rk33-coefficient.json` | VERIFIED | VERIFIED | yes |
| GKS-06.gst-22 | GKS11 p. 19 (PDF 32) | alternative | `ssp_class_preserves` | `gs98-rk32-class.json` | VERIFIED | VERIFIED | yes |
| GKS-06.gst-33 | GKS11 p. 19 (PDF 32) | alternative | `ssp_class_preserves` | `gs98-rk33-class.json` | VERIFIED | VERIFIED | yes |
| GKS-07.T2.lo | GKS11 p. 19 (PDF 32) | conjunct | `ssp_coefficient` | `1b_ssp/gks11-ssprk53-t2-ge-2_625.json` | VERIFIED | VERIFIED | yes |
| GKS-07.T2.hi | GKS11 p. 19 (PDF 32) | conjunct | `ssp_coefficient` | `1b_ssp/gks11-ssprk53-t2-lt-2_675.json` | VERIFIED | VERIFIED | yes |
| GKS-07.T2.cmp | GKS11 p. 19 (PDF 32) | conjunct | `ssp_coefficient` | `1b_ssp/gks11-ssprk53-t2-gt-5_3.json` | VERIFIED | VERIFIED | yes |
| GKS-07.T1.lo | GKS11 p. 19 (PDF 32) | conjunct | `ssp_coefficient` | `1b_ssp/gks11-ssprk53-t1-ge-2_625.json` | REFUTED | VERIFIED | **no** |
| GKS-07.T1.hi | GKS11 p. 19 (PDF 32) | conjunct | `ssp_coefficient` | `1b_ssp/gks11-ssprk53-t1-lt-2_675.json` | VERIFIED | VERIFIED | yes |
| GKS-07.T1.cmp | GKS11 p. 19 (PDF 32) | conjunct | `ssp_coefficient` | `1b_ssp/gks11-ssprk53-t1-gt-5_3.json` | REFUTED | VERIFIED | **no** |
| GKS-08.R1 | GKS11 p. 22 (PDF 35) | alternative | `ssp_coefficient` | `1b_ssp/gks11-rk4-eq-0.json` | VERIFIED | VERIFIED | yes |
| GKS-09.printed | GKS11 p. 23 (PDF 36) | alternative | `ssp_coefficient` | `1b_ssp/gks11-ssprk54-printed-ge-1_5075.json` | MALFORMED | VERIFIED | undecided |
| GKS-09.lo | GKS11 p. 23 (PDF 36) | conjunct | `ssp_coefficient` | `1b_ssp/gks11-ssprk54-ge-1_5075.json` | VERIFIED | VERIFIED | yes |
| GKS-09.hi | GKS11 p. 23 (PDF 36) | conjunct | `ssp_coefficient` | `1b_ssp/gks11-ssprk54-lt-1_5085.json` | VERIFIED | VERIFIED | yes |
| GKS-09.cmp | GKS11 p. 23 (PDF 36) | conjunct | `ssp_coefficient` | `1b_ssp/gks11-ssprk54-lt-5_3.json` | VERIFIED | VERIFIED | yes |
| GKS-10.R1 | GKS11 p. 23 (PDF 36) | alternative | `ssp_coefficient` | `1b_ssp/gks11-ssprk104-ge-6_032.json` | REFUTED | VERIFIED | **no** |
| GKS-10.R2 | GKS11 p. 23 (PDF 36) | alternative | `ssp_coefficient` | `1b_ssp/gks11-ssprk104-gt-3_016.json` | VERIFIED | VERIFIED | yes |
| GKS-11.R1 | GKS11 p. 24 (PDF 37) | alternative | `ssp_coefficient` | `1b_ssp/gks11-ssprk104-eq-6.json` | VERIFIED | VERIFIED | yes |
| GKS-12.R1 | GKS11 p. 24 (PDF 37) | alternative | `ssp_coefficient` | `1b_ssp/gks11-ssprk104-gt-3_016.json` | VERIFIED | VERIFIED | yes |
| GKS-12.R2 | GKS11 p. 24 (PDF 37) | alternative | `ssp_coefficient` | `1b_ssp/gks11-ssprk104-gt-10_3.json` | VERIFIED | VERIFIED | yes |
| GKS-13.R1 | GKS11 p. 26 (PDF 39) | alternative | `ssp_coefficient` | `1b_ssp/gks11-ex32-eq-1.json` | REFUTED | VERIFIED | **no** |
| GKS-13.R2 | GKS11 p. 26 (PDF 39) | alternative | `ssp_coefficient` | `1b_ssp/gks11-forward-euler-eq-1.json` | VERIFIED | VERIFIED | yes |
| GKS-14.A-exists | GKS11 p. 65 (PDF 78) | instance | `ssp_class_preserves_exists` | `1b_ssp/gks11-obs52-a21-neg-exists.json` | UNKNOWN | REFUTED | undecided |
| GKS-14.A-all | GKS11 p. 65 (PDF 78) | instance | `ssp_class_preserves` | `1b_ssp/gks11-obs52-a21-neg-all.json` | REFUTED | REFUTED | yes |
| GKS-14.b-exists | GKS11 p. 65 (PDF 78) | instance | `ssp_class_preserves_exists` | `1b_ssp/gks11-obs52-b2-neg-exists.json` | UNKNOWN | REFUTED | undecided |
| GKS-14.b-all | GKS11 p. 65 (PDF 78) | instance | `ssp_class_preserves` | `1b_ssp/gks11-obs52-b2-neg-all.json` | REFUTED | REFUTED | yes |
| GKS-15.exists | GKS11 p. 73 (PDF 86) | instance | `ssp_class_preserves_exists` | `1b_ssp/gks11-c-le-s-s2-exists.json` | UNKNOWN | REFUTED | undecided |
| GKS-15.all | GKS11 p. 73 (PDF 86) | instance | `ssp_class_preserves` | `1b_ssp/gks11-c-le-s-s2-all.json` | REFUTED | REFUTED | yes |
| GKS-16.lo | GKS11 p. 84 (PDF 97) | conjunct | `ssp_coefficient` | `1b_ssp/gks11-ssprk54-ge-1_8825.json` | REFUTED | VERIFIED | **no** |
| GKS-16.hi | GKS11 p. 84 (PDF 97) | conjunct | `ssp_coefficient` | `1b_ssp/gks11-ssprk54-lt-1_8875.json` | VERIFIED | VERIFIED | yes |
| GKS-17.m3 | GKS11 p. 84 (PDF 97) | instance | `ssp_coefficient` | `1b_ssp/gks11-ssprk-m2-m3-eq-2.json` | VERIFIED | VERIFIED | yes |
| GKS-17.m10 | GKS11 p. 84 (PDF 97) | instance | `ssp_coefficient` | `1b_ssp/gks11-ssprk-m2-m10-eq-9.json` | VERIFIED | VERIFIED | yes |
| GKS-18.R1 | GKS11 p. 85 (PDF 98) | alternative | `ssp_coefficient` | `1b_ssp/gks11-ssprk43-eq-2.json` | VERIFIED | VERIFIED | yes |
| GKS-19.R1 | GKS11 p. 85 (PDF 98) | alternative | `ssp_coefficient` | `1b_ssp/gks11-ssprk43-eq-2.json` | VERIFIED | VERIFIED | yes |
| GKS-19.R2 | GKS11 p. 85 (PDF 98) | alternative | `ssp_coefficient` | `1b_ssp/gks11-ssprk43-gt-ssprk33.json` | VERIFIED | VERIFIED | yes |
| GKS-20.n3 | GKS11 p. 85-86 (PDF 98-99) | instance | `ssp_coefficient` | `1b_ssp/gks11-ssprk-n2-3-n3-eq-6.json` | VERIFIED | VERIFIED | yes |
| GKS-20.n4 | GKS11 p. 85-86 (PDF 98-99) | instance | `ssp_coefficient` | `1b_ssp/gks11-ssprk-n2-3-n4-eq-12.json` | VERIFIED | VERIFIED | yes |
| GST-01.lo | GST01 p. 101-102 (PDF 13-14) | conjunct | `ssp_coefficient` | `1b_ssp/gst01-low-storage-ge-0_315.json` | VERIFIED | VERIFIED | yes |
| GST-01.hi | GST01 p. 101-102 (PDF 13-14) | conjunct | `ssp_coefficient` | `1b_ssp/gst01-low-storage-lt-0_325.json` | VERIFIED | VERIFIED | yes |
| GST-01.ge | GST01 p. 101-102 (PDF 13-14) | alternative | `ssp_coefficient` | `1b_ssp/gst01-low-storage-ge-0_32.json` | VERIFIED | VERIFIED | yes |
| GST-02.R1 | GST01 p. 102 (PDF 14) | alternative | `ssp_coefficient` | `1b_ssp/gst01-low-storage-lt-rk33.json` | VERIFIED | VERIFIED | yes |

Predicted totals over 50 readings: VERIFIED 36, REFUTED 10, UNKNOWN 3, MALFORMED 1. Predicted agreement with the
source: 40 yes, 6 no (GKS-02.R2, GKS-07.T1.lo, GKS-07.T1.cmp, GKS-10.R1, GKS-13.R1, GKS-16.lo), 4 undecided
(GKS-09.printed, GKS-14.A-exists, GKS-14.b-exists, GKS-15.exists). Over claims, by the intended reading: 17 predicted
to agree; GKS-16 predicted to disagree (the table is wrong); GKS-13 predicted to disagree (a convention); GKS-10 has no
intended reading that the kinds state exactly; GKS-14 and GKS-15 rest on the exists readings, predicted undecided, with
their -all readings predicted to agree.

## 6. The predicted disagreements, and how we would read them

- **GKS-16.lo (the source is wrong, we predict).** Table 6.1 lists C_eff = 0.377 for SSPRK(5,4); p. 23 of the same
  book says C = 1.508 and C_eff = 0.302, and 1.508/4 = 0.377: the table seems to divide by 4 stages instead of 5. We
  checked the entry on the page images of GKS11 p. 84 and GKS09 p. 27 (Table 3.4): both print 0.377; GKS09's Table
  3.3 prints 0.30 for the same method. A REFUTED of lo, with the checker's C near 1.508, would be reported as an error
  of the table.
- **GKS-13.R1 (a convention).** The book defines the SSP coefficient for irreducible methods (p. 33) and gives the
  reducible method (3.5) the C of forward Euler, 1. The checker takes the radius of absolute monotonicity of the
  tableau entered, A = [[0, 0], [-1, 0]], b = (1, 0), which is 0, and the kind's meaning is about every stage, and the
  first stage u^n - Dt F(u^n) is a backward step. A REFUTED here is a difference of conventions on reducible
  methods, not an error of either side; R2 (forward Euler itself) is predicted VERIFIED.
- **GKS-07.T1 (the formula as printed).** Both GKS11 (2.20) and GKS09 (3.3) print the last term of SSPRK(5,3) as
  0.29786487010104 Dt F(u^(1)); with F(u^(4)) instead (T2) the printed decimals satisfy the third order conditions to
  3e-10, as printed (T1) only the first order condition. The intended reading is T2, predicted VERIFIED; T1 is a
  different method whose C we expect below 2.625 and below 5/3 (low confidence: we did not compute it).
- **GKS-10.R1 (the literal word).** "twice as large a value of C_eff": 6/10 against 2 x 0.302 = 0.604. The literal
  "at least twice" fails by the book's own numbers; the sentence means "about twice", and no tolerance is stated, so
  no reading states the intended claim exactly. R2 (only "larger") is predicted VERIFIED.
- **GKS-02.R2 (a hypothesis list).** GKS09 Theorem 1.1 lists alpha, beta >= 0 as its hypotheses and states the row
  sums ("consistency requires") in the sentence before it. Without the row sums the class is not SSP (a form whose row
  does not sum to 1 moves u = 1 under F = 0). The intended reading R1 includes them.

### 6.1 Risks of UNKNOWN that are not predictions

MALFORMED for GKS-09.printed is our reading of the checker's input rule (Shu-Osher rows must sum to exactly 1); the
checker might call it UNKNOWN or ill-posed; either way it is undecided. The `-exists` readings cannot be refuted by
the kind (UNKNOWN predicted). The class checks rest on exact linear programming and a counterexample search; a member
the LP returns with v(c), P(c) >= 0 would give UNKNOWN (we see none in GKS-14.all, GKS-15.all, GKS-02.R2). The GST01
tableau has 30-digit decimal entries, so its C is an enclosure; a comparison it does not settle is UNKNOWN (unlikely
at the margins 0.315, 0.32, 0.325 unless C sits on one of them).

## 7. Page-image and transcription checks (by this session, on the page images)

- **SSPRK(5,3) last term**: GKS11 p. 19 (PDF 32) and GKS09 p. 23 both print "0.29786487010104 Dt F(u^(1))". (One
  reader had read it as u^(4); the images say u^(1).) Order conditions computed for both transcriptions (Fraction
  arithmetic, no physverify): T2 third order to 3.2e-10, T1 first order only.
- **SSPRK(5,4) "+"**: the u^(4) line prints no "+" before 0.544974750228521 (GKS09 p. 23 checked on the image; GKS11
  p. 23 by its reader); read as "+". With the last alpha lowered by 1e-15 the decimals satisfy the order conditions up
  to 4.9e-16 (through third order; fourth order not checked).
- **0.377**: GKS11 p. 84 Table 6.1 and GKS09 p. 27 Table 3.4, both 0.377 (checked on the images).
- **GST01 A_2**: printed "6c2" (and "z1" without subscript in B_2, B_3), checked on the images of pp. 101-102. Read
  as 6c^2 and z_1: with these the tableau satisfies the first three order conditions to 1e-45; with 6c*2 = 12c it is
  not even consistent (sum b - 1 = -66). Script: build_1b_ssp.py `gst_low_storage` (the tableau), our order check in
  /tmp (not committed).
- The specs take the coefficient lists, not the programs, except GKS-18/19, which take Program 6.3 (consistent with
  the SSPRK(n^2,3) formula at n = 2: build_1b_ssp.py asserts it). Three observations on text outside the run set (on
  programs and an example no reading uses) were recorded before any checker run; they are kept privately (sha256
  `24590c178d969baa5b59e6d3781671e325972ea7fd1ae49b074c895d9a60203b`) for a later, separately preregistered stage ([CORRECTIONS.md](CORRECTIONS.md)).
- No OCR source of this share was quoted (HNW87 contributed only its table of contents).

## 8. Counts per source

Rows of CANDIDATES_1B_SSP.md (none rows not counted; IN rows include duplicates):

| Source | Sections | IN rows | claims (primary) | OUT (a) | OUT (b) |
|---|---|---|---|---|---|
| GKS11 | Ch. 2 | 13 | 12 | 30 | 17 |
| GKS11 | Ch. 3 | 12 | 1 | 25 | 3 |
| GKS11 | Ch. 5 | 4 | 2 | 49 | 6 |
| GKS11 | Ch. 6 | 14 | 5 | 54 | 13 |
| GKS09 | 1.3, 2, 2.1, 3, 3.1, 3.1.1 | 15 | 0 | 63 | 14 |
| GST01 | 2, 4 | 5 | 2 | 31 | 10 |
| KGM11 | 1 | 1 | 0 | 16 | 3 |
| HNW87 | none chosen | 0 | 0 | - | - |
| AM225 | none chosen | 0 | 0 | - | - |
| **Total** | | **64** | **22** | **268** | **66** |

Duplicates merged (42 IN rows): every GKS09 IN row (15) duplicates a GKS11 claim; GST01 Lemma 2.1 and KGM11 p. 3 are
GKS-02; GST01 Proposition 4.1 is GKS-06 (with its two class readings); within GKS11, Chapter 3's Examples 3.1, 3.6,
3.7 and Theorem 3.1 repeat Chapter 2 (GKS-02 to GKS-05, GKS-08), and Chapters 5 and 6 repeat C <= s and Chapter 2's
values in Table 6.1 and in text. Each claim lists its duplicates in claims_1b_SSP.json.

## 9. Stage 2: the exact command

From the repository root, at the commit stage 2 starts from (record it):

```
(cd benchmark/published && sha256sum -c SHA256SUMS_1B_SSP)
uv run python benchmark/published/build_1b_ssp.py --check
uv run python -m physverify.schemes $(ls benchmark/published/specs/1b_ssp/*.json | LC_ALL=C sort) benchmark/published/specs/gs98-rk32-coefficient.json benchmark/published/specs/gs98-rk33-coefficient.json benchmark/published/specs/gs98-rk32-class.json benchmark/published/specs/gs98-rk33-class.json --json > /tmp/published-stage2-1b-ssp.jsonl; echo "exit $?"
```

The first two lines must pass; otherwise stop. (Since the trim of 2026-12-12T21:14:13Z the first line reports
CANDIDATES_1B_SSP.md and ADDENDUM_1B_SSP.md as changed, by design: their pins are those of the untrimmed files, kept
privately. The check that replaces the first line is in [CORRECTIONS.md](CORRECTIONS.md).) (The paths in the SHA256SUMS files are relative to
`benchmark/published/`; stage 1's command `sha256sum -c benchmark/published/SHA256SUMS`, run from the root, fails to
open its files for that reason, though the sums themselves hold: `sha256sum -c SHA256SUMS` inside the directory passes
at this commit. Stage 2 should run it from inside the directory.) The third runs the checker on every spec the readings use, in one
call, without `--lean`. Exit code 1 is expected (10 REFUTED predicted). The four stage-1 specs also run in stage 1's
own command; their verdicts here must be the same. Stage 2 commits the output under `benchmark/published/run/` with the
checker commit and maps each reading of claims_1b_SSP.json to the verdict of its kind in its spec's report.
Reporting: stage 1's rule (PREREG.md section 6), with claims_1b_SSP.json and CANDIDATES_1B_SSP.md in place of the
stage-1 files, and the GKS11, GKS09, GST01, KGM11 counts reported separately.

## 10. What was run in stage 1b

- `uv run python benchmark/published/build_1b_ssp.py` (writes the files; its `check_methods` asserts row sums and
  that Program 6.3 is the n = 2 member of the SSPRK(n^2,3) formula), `--check` (prints `ok`), `--table`.
- A parse-only check (`/tmp/w1306/parse_check.py`, not committed): `json.loads` of the 47 specs the readings use,
  every named claim looked up in `physverify.claimkinds.KINDS`, `physverify.expr.parse` on the 4 flux strings, and
  `fractions.Fraction` on every coefficient and value string (1460). It evaluates no claim and runs no check.
- Two arithmetic scripts in /tmp (not committed, no physverify import): the order conditions of the SSPRK(5,3),
  SSPRK(5,4) and GST01 transcriptions (section 7).
- `uv run python benchmark/differential/fix1/partial_domain.py` to regenerate its two files after the two new specs
  with a pde (count 147 -> 149). On our specs it calls only `schemes.reached` (which denominators a spec writes:
  none); it runs the checker only on the earlier specs that write a state-variable denominator, as it does in the test
  suite.
- The fast test suite (`uv run pytest -q tests/ --ignore=tests/test_lean.py`).
- No `python -m physverify.schemes`, no `check()` on any spec here, no Lean.

## 11. Sentences we were unsure how to read

- GKS-10 ("twice as large"): approximate, no tolerance; neither reading is the intended one exactly.
- GKS-13 (Example 3.2): the book's convention (C of the reduced method) against the tableau-level C.
- GKS-18: "three-stage fourth order" read as the four-stage third order method of Program 6.3 (the context says so);
  the literal phrase names no method.
- GKS-20: "Let n > 2" against "the four-stage method ... is the first member" (n = 2); n = 2 is GKS-18.
- GST-01: whether "c = 0.32" is a rounded C or the ratio of one form (a lower bound); both are readings.
- GKS-14, GKS-15: written in Butcher coordinates; and Observation 5.2's announcement on p. 63 says b > 0, which holds
  only for irreducible methods (not a linear condition): that part is not covered.
- The three rows giving C(alpha,beta) = 0 for one Shu-Osher form (OUT (a), our change of the readers' IN), and GKS09 Section 1.4.2 (not
  chosen by its heading).
- Representation sentences (GKS-03, GKS-04): read both at the level of the printed form (one-member class) and of
  the method.
