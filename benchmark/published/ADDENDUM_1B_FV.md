# Published claims, stage 1b, share FV: textbook addendum (no checker run)

- Scope and run cap written and committed at **2026-12-12T18:35:31Z**, before any sentence of the sections below
  was collected. Only the five books' tables of contents had been read at that point.
- Base: main at `2e2c6cc20073d82f683b207c950349f1f06d0416`. Stage 1 ([PREREG.md](PREREG.md), [claims.json](claims.json),
  [CANDIDATES.md](CANDIDATES.md), `specs/*.json`, [SHA256SUMS](SHA256SUMS)) is not edited by this addendum.
- Share FV of stage 1b: LeVeque 1992, LeVeque 2002 (LeVeque's fvmhp slides only as second citations of duplicates),
  Toro 2009, Godlewski-Raviart 2021, Hesthaven 2018. The other share (SSP, Runge-Kutta and review sources) is written
  by another session under its own suffix.

## 1. Selection rule

Stage 1's rule (PREREG.md, section 1, items 2-5: rule (a) scope, rule (b) formalisable, no filtering on outcome,
claims and readings with roles `alternative`, `conjunct`, `instance`) is applied verbatim to every sentence of the
sections fixed in section 2. Item 1 ("take whole sections of openly accessible sources") names sections, which a whole
book does not have in the sense stage 1 used; section 2 replaces only the choice of sections.

## 2. Scope: which sections (fixed before collecting)

The brief names the topics: conservative, monotone, TVD and E-schemes and Harten's lemma; upwind, Lax-Friedrichs,
Godunov, Engquist-Osher and Rusanov fluxes and their CFL conditions; flux limiters (Sweby's region);
entropy-conservative and entropy-stable fluxes; SSP Runge-Kutta coefficients. Each topic is a property some claim
kind of `physverify/claimkinds.py` states (`conservative`, `conservation_class`; `monotone_under_cfl`;
`tvd_under_cfl`, `tvd_incremental_form`, `tvd_monotone_class`; `local_max_principle_*`; `tvd_limiter_class`;
`entropy_stable_tadmor`, `stated_identity`; `ssp_coefficient`, `ssp_class_preserves`, `ssp_preserves`), or a scheme
those kinds take as input. That is the only justification of the topic list.

**Rule.** A section of a book is in scope when

1. it is in a chapter on numerical methods, and
2. its own title, at the finest level the book's table of contents prints, names one of: conservative / conservation
   form; monotone / monotonicity; total variation / TVD; E-scheme; Harten; CFL; upwind; Lax-Friedrichs (local
   Lax-Friedrichs included); Godunov; Engquist-Osher / Osher; Rusanov; flux limiter / TVD limiters; entropy
   stability / entropy-conservative / entropy-stable; SSP / strong stability preserving; and
3. neither its own title nor the title of any heading enclosing it (its chapter, its section) names: systems, the
   Euler or gas dynamics equations, isothermal or shallow water equations, multidimensional problems, numerical
   results or "in action", software or implementation, boundary conditions. The reason is the claim kinds: every
   kind that takes a numerical flux or an update is stated for a scalar one-dimensional law, except `hyperbolic`
   and `positive_depth_under_cfl`, which no listed topic is about.

A section's text means its text up to the next heading at the same or a higher level; sub-headings the table of
contents does not print belong to the section, and the text of a section before its first printed sub-section is
treated as a section of its own. For three sections of LeVeque 2002 whose titles are broader than one topic (8.3
Stability Theory, 10.4 Semidiscrete Methods plus Time Stepping, 12.12 Nonlinear Stability), only the sub-headings
inside them whose own title meets items 2 and 3 are in scope; we named these three because their titles could cover
a listed topic at sub-heading level, without reading them.

Applied to the tables of contents (printed page ranges from the contents pages; the readers record the PDF pages):

| Source | Sections in scope |
|---|---|
| LeVeque 1992 (2nd ed.) | 10.6 The CFL condition; 10.7 Upwind methods; 12.1 Conservative methods; 13.2 Godunov's method; 15.3 Total variation stability; 15.4 Total variation diminishing methods; 15.5 Monotonicity preserving methods; 15.7 Monotone methods; 16.2 Flux-limiter methods (its text before 16.2.1) |
| LeVeque 2002 | 4.4 The CFL Condition; 4.6 The Lax-Friedrichs Method; 4.8 Upwind Methods; 4.9 The Upwind Method for Advection; 4.11 The Numerical Flux Function for Godunov's Method; 4.12 The Wave-Propagation Form of Godunov's Method; 6.7 Total Variation; 6.8 TVD Methods Based on the REA Algorithm; 6.11 Flux Limiters; 6.12 TVD Limiters; 9.11 Godunov's Method; 12.1 Godunov's Method; 12.5 The Lax-Friedrichs and Local Lax-Friedrichs Methods; 12.6 The Engquist-Osher Method; 12.7 E-schemes; 12.8 High-Resolution TVD Methods; 12.9 The Importance of Conservation Form; qualifying sub-headings of 8.3, 10.4, 12.12 |
| Toro 2009 (3rd ed.) | 5.2.1 The First Order Upwind Scheme; 5.3.2 Godunov's First-Order Upwind Method; 5.3.3 Godunov's Method for Burgers's Equation; 5.3.4 Conservative Form of Difference Schemes; 7.3.1 Review of the Lax-Friedrichs Scheme; 10.2.1 The Godunov Flux; 11.1.1 The Exact Riemann Problem and the Godunov Flux; 13.5.1 Monotone Schemes; 13.5.3 Monotone Schemes and Godunov's Theorem; 13.6 Total Variation Diminishing (TVD) Methods (its text before 13.6.1); 13.6.1 The Total Variation; 13.6.2 TVD and Monotonicity Preserving Schemes; 13.7.1 TVD Version of the WAF Method; 13.7.2 The General Flux-Limiter Approach; 13.7.3 TVD Upwind Flux Limiter Schemes; 13.7.4 TVD Centred Flux Limiter Schemes; 13.8.1 TVD Conditions; 13.9.1 TVD Schemes in the Presence of Source Terms; 13.9.2 TVD Schemes in the Presence of Diffusion Terms |
| Godlewski-Raviart 2021 (2nd ed.) | none |
| Hesthaven 2018 | 4.1 Conservation and conservation form; 4.2 Monotonicity and entropy conditions; 6.1 Godunov's method; 6.2.2 Engquist-Osher fluxes; 8.2.1 Total variation stability; 8.2.2 Entropy stability; 9.1.1 Explicit strong stability preserving (SSP) Runge-Kutta schemes; 9.1.2 Implicit SSP Runge-Kutta schemes; 10.1.2 TVD stable high-order schemes |

Excluded by item 3 although their own titles name a topic, so that a reader can see the edge of the rule: LeVeque
1992 16.2.1 (Linear systems) and 18.3 TVD Methods (chapter 18, Multidimensional Problems); LeVeque 2002 4.10
Godunov's Method for Linear Systems, 15.1 Godunov's Method and 15.2 Convergence of Godunov's Method (chapter 15,
Finite Volume Methods for Nonlinear Systems); Toro 5.4.2 Godunov's Method (in 5.4, Upwind Schemes for Linear
Systems), 6.2 The Godunov Scheme (chapter 6, The Method of Godunov for Non-linear Systems), 12.1.2 and 12.1.4 (in
12.1, Osher's Scheme for a General System), all of chapter 14 (High-Order and TVD Schemes for Non-Linear Systems:
14.2, 14.3.4, 14.4.3, 14.5); Godlewski-Raviart 2021 IV.2 Godunov's Method and IV.3.4 Osher's Scheme (chapter IV,
Finite Volume Schemes for One-Dimensional Systems).

Godlewski-Raviart 2021 is a book on systems: every numerical chapter (IV, V, VI, VII) has "systems", "boundary" or
"multidimensional" in its title (VII, Source Terms, has no section whose title names a topic), so the rule gives it no
section. We did not widen the rule for it, and no sentence of it is collected; it counts as read for scope only.

## 3. Cap on the run (fixed before collecting)

Every sentence of the sections above goes into [CANDIDATES_1B_FV.md](CANDIDATES_1B_FV.md), IN or OUT, with the
reason. If more than 25 sentences are IN, all stay in CANDIDATES_1B_FV.md, and the claims that get readings,
predictions and specs (the run set, `claims_1b_FV.json`) are chosen per source by this rule: list the source's
in-scope sections in page order; take the first IN sentence of each section, in section order; then the second IN
sentence of each section; and so on, until the source has 5 claims or its IN sentences are used up. A source with
fewer than 5 IN sentences gives its slack to no other source. So the run set has at most 25 claims. IN sentences
outside the run set are marked "IN, not in run set" in CANDIDATES_1B_FV.md, with no reading.

## 4. Copyright

The books are not committed. Quotes are one sentence or one displayed formula, with book, edition, printed page, PDF
page and equation or theorem number. OUT sentences in CANDIDATES_1B_FV.md are paraphrased (marked *(paraphrase)*),
not quoted.

## 5. What collecting gave

Written after collecting, at **2026-12-12T18:59:39Z** (`FROZEN_UTC` in build_1b_fv.py), when the readings and
predictions below were fixed. No `physverify` check of any kind has been run on any spec of this addendum.

### 5.1 How the books were read

The session's sandbox refused `pdftotext` and `cp` on the source folder, so every page was read as a page image
through the session's file reader. Six readers of this session worked in parallel, one per block (LeVeque 1992;
LeVeque 2002; Toro 5 to 13.6; Toro 13.7 to 13.9; Hesthaven 4 and 6; Hesthaven 8 to 10). Each applied the rule to every
sentence of its block and wrote its rows; this session assembled them, chose the run set by section 3 and wrote the
readings. Toro and Hesthaven's second blocks were read by different readers from their first blocks. Every Toro quote
was read from the scanned page image itself, so each was checked by eye against the image (no OCR text was used);
the same holds for every other book. Hairer-Norsett-Wanner and the SSP sources are the other share's.

### 5.2 Counts, merges, run set

| Source | Sections | IN | Run set | IN, merged | OUT (a) | OUT (b) |
|---|---|---|---|---|---|---|
| LeVeque 1992 | 9 | 18 | 5 | 0 | 65 | 4 |
| LeVeque 2002 | 17 + 4 sub-headings | 28 | 5 | 3 | 169 | 6 |
| Toro 2009 | 19 | 22 | 5 | 7 | 144 | 12 |
| Hesthaven 2018 | 9 | 54 | 5 | 8 | 143 | 15 |
| Godlewski-Raviart 2021 | 0 | 0 | 0 | 0 | 0 | 0 |
| **Total** | | **122** | **20** | 18 | 521 | 37 |

LeVeque 2002: of the sub-headings of 8.3, 10.4 and 12.12, four qualify (8.3.4 1-Norm Stability of the Upwind Method,
8.3.5 Total-Variation Stability for Nonlinear Methods, 10.4.2 TVD Time Stepping, 12.12.4 Total-Variation Stability);
the others do not name a topic.

**Merges after reading (disclosed).** Within a block, each reader marked a sentence that restates an earlier IN
sentence of the same book as "IN, merged", as stage 1 did. Splitting a book between two readers left three such
restatements across blocks, which we merged after reading by the same rule: HES-21 ("Theorem 4.5 states that a
monotone scheme is also total variation diminishing", p. 175) restates HES-07 (Theorem 4.5); HES-22 (p. 175) restates,
in its only kind-covered part, HES-14 (Theorem 4.11); TORO-21 (p. 457, phi = -s gives "the downwind method,
unconditionally unstable") restates TORO-02 ((5.18), p. 169). One of the three moved a run-set slot: HES-21 was the
first IN sentence of Hesthaven 8.2.1; after the merge the slot went to HES-23 (Theorem 8.4, Harten's conditions, the
next IN sentence of 8.2.1). Both were proposed with the same prediction (VERIFIED). No other change to the scope, the
cap or a reader's IN/OUT verdict was made after reading; the readers' borderline IN calls that we kept are listed in
5.4.

**Run set by section 3.** Each source reached 5 claims in the first round (the first IN sentence of each section, in
page order), so every run-set claim is the first IN sentence of its section:

- LeVeque 1992: 10.6 LV92-01, 10.7 LV92-05, 12.1 LV92-06, 13.2 LV92-08, 15.7 LV92-10 (15.3 to 15.5 have no IN
  sentence; 16.2 was not reached).
- LeVeque 2002: 4.4 LV02-01, 4.6 LV02-03, 4.9 LV02-05, 6.12 LV02-08, 10.4.2 LV02-15 (12.5 onwards not reached).
- Toro 2009: 5.2.1 TORO-01, 5.3.2 TORO-07, 5.3.4 TORO-09, 13.5.1 TORO-12, 13.5.3 TORO-17 (13.6.1 onwards not
  reached).
- Hesthaven 2018: 4.1 HES-01, 4.2 HES-04, 6.1 HES-16, 6.2.2 HES-19, 8.2.1 HES-23 (8.2.2 onwards not reached).

The rule fills each source from its earliest sections, so the run set leans to first-order schemes, CFL conditions
and conservation; flux limiters enter through LV02-08 only, SSP through LV02-15 only, and no entropy-stable flux
enters. That is the price of a rule fixed before collecting; the 102 IN sentences outside the run set stay in
CANDIDATES_1B_FV.md for a later stage.

**Duplicates.** LeVeque's slides (fvmhp01-25.pdf) were used only as second citations of run-set claims. The deck has
over 1000 pages, so it was read in part (PDF 1-4, 101-250, 301-359, 515-534, 541-595, plus single pages to locate
lectures). Four slides restate a run-set claim and are recorded as `also_cited` on that claim: LV92-05 (PDF p. 215),
LV92-06 (p. 161, again p. 505), LV92-08 (p. 168), LV02-03 (p. 231). Related slides that we did not count as
restatements: for LV02-01 (pp. 218, 222, the CFL condition for a two-point stencil, without "no matter how the flux
was specified"), for LV02-08 (pp. 333, 337, minmod on the lower edge of Sweby's region, TVD not said of minmod), for
LV92-01 (p. 231 gives only the sufficient half). No slide on Runge-Kutta time stepping was found (LV02-15; the
chapter-10 lecture may sit in an unread range). Pages 251-299 were not read.

### 5.3 Claims, readings, predictions

The 20 claims (quote, assumptions, every choice of every reading, the reason for each prediction) are in
claims_1b_FV.json; the short form:

| Claim | Source, printed p. (PDF p.) | Sentence (short) | Kinds |
|---|---|---|---|
| LV92-01 | LeVeque 1992, p. 111 (124), 10.6 | Lax-Friedrichs: (10.55) "is also a sufficient condition for stability, hence it is necessary and sufficient" | von Neumann (sufficient; necessary, negated) |
| LV92-05 | LeVeque 1992, p. 112 (125), 10.7 | upwind (10.49) "is stable provided that (10.50) is satisfied" | von Neumann |
| LV92-06 | LeVeque 1992, p. 125 (138), (12.12) | upwind for Burgers "is of the form (12.7) with F(v, w) = (1/2) v^2" | conservative |
| LV92-08 | LeVeque 1992, p. 140 (153), 13.2 | "Godunov's method can be written in conservation form" | conservative |
| LV92-10 | LeVeque 1992, p. 170 (183), Example 15.7 | Lax-Friedrichs (12.15) "is monotone provided the CFL condition is satisfied" | monotone |
| LV02-01 | LeVeque 2002, pp. 68-69 (90-91), 4.4 | a two-point flux method "would certainly be unstable" for nu > 1, "no matter how the flux (4.6) was specified" | von Neumann (negated) |
| LV02-03 | LeVeque 2002, p. 71 (93), 4.6 | Lax-Friedrichs "is stable provided nu <= 1" | von Neumann |
| LV02-05 | LeVeque 2002, p. 74 (96), 4.9 | "(4.27) must be satisfied in order for the upwind method to be stable" | von Neumann (negated) |
| LV02-08 | LeVeque 2002, p. 115 (137), 6.12 | "For simple limiters such as minmod, ... the resulting method is TVD" | TVD; limiter class |
| LV02-15 | LeVeque 2002, p. 195 (217), 10.4.2 | midpoint RK (10.16) "is not one of these special methods", (10.18) is | SSP coefficient = 0; > 0 |
| TORO-01 | Toro 2009, p. 168 (196), (5.17) | upwind (5.16) "is stable if the CFL number c lies between zero and unity" | von Neumann |
| TORO-07 | Toro 2009, p. 177 (205), 5.3.2 | "Godunov's first-order upwind method is a conservative method of the form (5.42)" | conservative |
| TORO-09 | Toro 2009, p. 184 (212), 5.3.4 | "one can recast the Lax-Friedrichs scheme in conservative form" (linear advection) | conservative |
| TORO-12 | Toro 2009, p. 441 (469), Theorem 13.36 | a monotone method satisfies max u^{n+1} <= max u^n, min u^{n+1} >= min u^n (13.66) | local max principle, class |
| TORO-17 | Toro 2009, p. 447 (475), Theorem 13.51 | "There are no monotone, linear schemes (13.5) for (13.1) of second or higher order of accuracy." | order barrier |
| HES-01 | Hesthaven 2018, p. 71 (80), Theorem 4.2 | "A scheme in conservation form with a consistent flux is conservative at the discrete level." | conservation class |
| HES-04 | Hesthaven 2018, p. 74 (83), Example 4.4 | Lax-Friedrichs and Lax-Wendroff fluxes: "both fluxes are consistent" | consistent (2) |
| HES-16 | Hesthaven 2018, p. 125 (132), 6.1 | (6.2) "does not guarantee that the correct entropy solution is computed in the presence of a sonic point" | entropy selection (negated) |
| HES-19 | Hesthaven 2018, p. 134 (141), 6.2.2 | the scalar Engquist-Osher flux: "It is easy to show that this flux is monotone." | monotone |
| HES-23 | Hesthaven 2018, p. 175 (179), Theorem 8.4 | Harten: C, D >= 0, C + D <= 1 give TVD | TVD incremental form |

All 27 readings (generated by `uv run python benchmark/published/build_1b_fv.py --table`):

| Reading | Source, page (PDF) | Role | Kind | Spec | Predicted | Source agrees if | Predicted agreement |
|---|---|---|---|---|---|---|---|
| LV92-01.c1 | LV92 p. 111 (124) | conjunct | `von_neumann_stable_under_cfl` | `1b_fv/lax-friedrichs-linear.json` | VERIFIED | VERIFIED | yes |
| LV92-01.c2 | LV92 p. 111 (124) | conjunct | `von_neumann_stable_under_cfl` | `1b_fv/lax-friedrichs-linear-vn-1-2.json` | REFUTED | REFUTED | yes |
| LV92-05.R1 | LV92 p. 112 (125) | alternative | `von_neumann_stable_under_cfl` | `1b_fv/upwind-linear.json` | VERIFIED | VERIFIED | yes |
| LV92-06.R1 | LV92 p. 125 (138) | alternative | `conservative` | `mfa-one-sided-burgers-cc.json` | VERIFIED | VERIFIED | yes |
| LV92-08.R1 | LV92 p. 140 (153) | instance | `conservative` | `mfa-godunov-burgers-cc.json` | VERIFIED | VERIFIED | yes |
| LV92-10.R1 | LV92 p. 170 (183) | instance | `monotone_under_cfl` | `mfa-lax-friedrichs-burgers-monotone-1.json` | VERIFIED | VERIFIED | yes |
| LV02-01.R1 | LV02 p. 68-69 (90-91) | instance | `von_neumann_stable_under_cfl` | `1b_fv/upwind-linear-vn-1-2.json` | REFUTED | REFUTED | yes |
| LV02-01.R2 | LV02 p. 68-69 (90-91) | instance | `von_neumann_stable_under_cfl` | `1b_fv/lax-friedrichs-linear-vn-1-2.json` | REFUTED | REFUTED | yes |
| LV02-03.R1 | LV02 p. 71 (93) | instance | `von_neumann_stable_under_cfl` | `1b_fv/lax-friedrichs-linear.json` | VERIFIED | VERIFIED | yes |
| LV02-05.c1 | LV02 p. 74 (96) | conjunct | `von_neumann_stable_under_cfl` | `1b_fv/upwind-linear-vn-1-2.json` | REFUTED | REFUTED | yes |
| LV02-05.c2 | LV02 p. 74 (96) | conjunct | `von_neumann_stable_under_cfl` | `1b_fv/upwind-wrong-sign-linear.json` | REFUTED | REFUTED | yes |
| LV02-08.R1 | LV02 p. 115 (137) | alternative | `tvd_under_cfl` | `1b_fv/lv02-minmod-limiter-linear-tvd.json` | VERIFIED | VERIFIED | yes |
| LV02-08.R2 | LV02 p. 115 (137) | alternative | `tvd_limiter_class` | `1b_fv/lv02-minmod-limiter-class.json` | VERIFIED | VERIFIED | yes |
| LV02-15.c1 | LV02 p. 195 (217) | conjunct | `ssp_coefficient` | `1b_fv/lv02-rk-midpoint-coefficient.json` | VERIFIED | VERIFIED | yes |
| LV02-15.c2 | LV02 p. 195 (217) | conjunct | `ssp_coefficient` | `gs98-rk24-coefficient-positive.json` | VERIFIED | VERIFIED | yes |
| TORO-01.R1 | TORO09 p. 168 (196) | alternative | `von_neumann_stable_under_cfl` | `1b_fv/upwind-linear.json` | VERIFIED | VERIFIED | yes |
| TORO-07.R1 | TORO09 p. 177 (205) | instance | `conservative` | `1b_fv/upwind-linear.json` | VERIFIED | VERIFIED | yes |
| TORO-07.R2 | TORO09 p. 177 (205) | instance | `conservative` | `mfa-godunov-burgers-cc.json` | VERIFIED | VERIFIED | yes |
| TORO-09.R1 | TORO09 p. 184 (212) | alternative | `conservative` | `1b_fv/toro-lax-friedrichs-update-linear.json` | VERIFIED | VERIFIED | yes |
| TORO-12.R1 | TORO09 p. 441 (469) | instance | `local_max_principle_monotone_class` | `1b_fv/toro-monotone-flux-class-max-principle.json` | VERIFIED | VERIFIED | yes |
| TORO-17.R1 | TORO09 p. 447 (475) | alternative | `godunov_order_barrier` | `1b_fv/toro-godunov-order-barrier.json` | VERIFIED | VERIFIED | yes |
| HES-01.R1 | HES18 p. 71 (80) | alternative | `conservation_class` | `mfa-conservation-class.json` | VERIFIED | VERIFIED | yes |
| HES-04.c1 | HES18 p. 74 (83) | conjunct | `consistent` | `1b_fv/hes-lax-friedrichs-u2.json` | VERIFIED | VERIFIED | yes |
| HES-04.c2 | HES18 p. 74 (83) | conjunct | `consistent` | `1b_fv/hes-lax-wendroff-u2.json` | VERIFIED | VERIFIED | yes |
| HES-16.R1 | HES18 p. 125 (132) | alternative | `selects_entropy_solution` | `1b_fv/hes-roe-u2-entropy.json` | REFUTED | REFUTED | yes |
| HES-19.R1 | HES18 p. 134 (141) | instance | `monotone_under_cfl` | `1b_fv/hes-engquist-osher-u2-monotone-1.json` | VERIFIED | VERIFIED | yes |
| HES-23.R1 | HES18 p. 175 (179) | alternative | `tvd_incremental_form` | `1b_fv/hes-harten-incremental-form.json` | VERIFIED | VERIFIED | yes |

Predicted totals over 27 readings: VERIFIED 21, REFUTED 6, UNKNOWN 0. Predicted agreement with the source: 27 yes.
No disagreement is predicted. Specs: 16 new under `specs/1b_fv/`, 5 stage-1 specs reused unchanged
(`mfa-one-sided-burgers-cc`, `mfa-godunov-burgers-cc`, `mfa-lax-friedrichs-burgers-monotone-1`,
`mfa-conservation-class`, `gs98-rk24-coefficient-positive`).

### 5.4 Choices a reader should check

- **Stability norm.** LeVeque proves stability in the 1-norm; every stability reading uses von Neumann (l2) stability
  on f = a u, a = 1, the only stability kind. For the schemes here both norms give the same range.
- **"Necessary" read negated on a sub-range.** LV92-01.c2, LV02-01 and LV02-05 read "unstable outside the range" as
  the kind on a range just outside it ([1, 2]; [-1, 0] with a = -1), polarity negated. A REFUTED shows one unstable nu
  in that range, not instability at every nu outside.
- **LV02-01 is false as written** for an inconsistent flux (F = 0 gives Q^{n+1} = Q^n, stable). We read it on two
  consistent two-point fluxes the book defines (upwind, Lax-Friedrichs) and did not choose F = 0. A reading on F = 0
  would be a predicted disagreement.
- **Identities read as conservation.** LV92-06 ("is of the form (12.7)"), LV92-08, TORO-07 and TORO-09 assert that a
  scheme is in conservation form. Stage 1 put "identities between two forms of a scheme" out of scope; we read these
  four as the property `conservative`, because being in flux form is exactly what that kind states. A stricter reading
  of stage 1's exclusion would put them OUT and pull later sentences into the run set.
- **Order barrier.** TORO-17 is read through `godunov_order_barrier`, a class kind (stage 1's rule lists the class
  kinds); the kind leaves out integer Courant numbers, which the theorem as printed does not, though its proof does.
- **Instances of universal sentences.** LV92-08, LV92-10, TORO-07, TORO-12, HES-19 fix one member (Burgers f = u^2/2,
  Hesthaven's f = u^2, a three-point monotone-flux class); a VERIFIED does not verify the sentence.
- **Hesthaven's Burgers is f = u^2**, so none of stage 1's Burgers specs is reused for it.
- **Hesthaven misprints** read off the page images (none in a run-set quote): p. 124 prints the CFL condition as
  k/(|a| h) <= 1; p. 126 prints f(f^-1(0)) for the sonic value; (6.8) on p. 134 has A+ and A- swapped, so HES-19's
  flux is transcribed from (6.9). The p. 134 image is small; a sharper rendering would settle it.
- **LV02-15.c1** writes "not one of these special methods" as the positive claim C = 0 (as stage 1's GS-03), so
  agreement is VERIFIED.

### 5.5 Observations while collecting (not predictions; sentences outside the run set)

These were noticed by the readers on IN or OUT sentences that have no reading here; they are listed so that a later
stage can test them, not as results:

- Hesthaven HES-36 (p. 186, Example 8.11): the TVD condition 0 <= phi <= 2(1 ∧ r^+) is recalled for a limiter that
  multiplies Delta^+ U, while 8.2.1 derived it for one that multiplies Delta^+ U / 2; read as sufficient, a reader
  found a candidate witness (U = 0, 2, 3, 5/2). HES-37 (p. 188): the printed numerical entropy flux equals
  U_j F_{j+1/2} and appears to fail the entropy balance. HES-43 (Theorem 8.16, pp. 196-197): with p = 1 the printed
  condition 2 alpha_1 = 1 gives F = F*/2, not consistent. HES-47 (Example 9.4): the printed second form has weights
  summing to 5/4.
- Toro Theorem 13.61 (TORO-19, p. 453) states no conservation hypothesis; without one, H = 2 u_i is monotone and
  doubles the total variation. Toro Theorem 13.69 (13.7.4, p. 475, OUT (b)) may fail as stated for epsilon = 1 with C, D free.
- LeVeque 1992 p. 180 (LV92-18) and LeVeque 2002 Fig. 6.6 (LV02-12): whether "the second order TVD region" asserts TVD
  or names a region is open.

## 6. Stage 2: the exact command

From the repository root, at the commit stage 2 starts from (record it):

```
sha256sum -c benchmark/published/SHA256SUMS_1B_FV
uv run python benchmark/published/build_1b_fv.py --check
uv run python -m physverify.schemes $(python3 -c "import json; print(' '.join(sorted({'benchmark/published/' + r['spec'] for c in json.load(open('benchmark/published/claims_1b_FV.json'))['claims'] for r in c['readings']})))") --json > /tmp/published-stage2-1b-fv.jsonl; echo "exit $?"
```

The first two lines must pass; otherwise stop. The third runs the checker once on the 21 spec files the readings
use (16 new, 5 of stage 1), without `--lean`. Exit 1 is expected (6 readings predicted REFUTED). Stage 2 commits the
output under `benchmark/published/run/` with the checker commit and maps each reading to the verdict of its kind in
its spec's report. The stage-1 specs it reuses are run here again; their stage-1 verdicts are scored for stage 1,
these for stage 1b.

## 7. Reporting rule

Stage 1's (PREREG.md, section 6), unchanged: every claim and reading reported with its verdict, UNKNOWN and MALFORMED
included; every OUT and every "IN, not in run set" row of CANDIDATES_1B_FV.md counted; no spec, reading, prediction or
source verdict edited after the run (a post-hoc reading is new, labelled, and not scored); counts over readings and
over claims, per source, conjuncts not pooled with alternatives. A mismatch is classified as in PREREG.md 4.3.

## 8. What was run

- `uv run python benchmark/published/build_1b_fv.py` (writes claims_1b_FV.json and 16 specs) and `--check` (`ok`).
- A parse-only check (`/tmp/w1305/parse_check.py`, not committed): `json.loads` of the 21 spec files the readings use,
  `physverify.expr.parse` on every `pde.flux`, `scheme.numerical_flux` and `scheme.update` string (28 strings), a lookup
  of every named claim in `physverify.claimkinds.KINDS` and of each kind's non-optional `schemes` param key in the
  spec. It evaluates no claim and runs no check. All passed.
- `benchmark/differential/fix1/partial_domain.py` (the partial-domain list counts every tracked spec with a `pde` and
  a `scheme`; regenerated: 147 -> 158, the 11 new specs with both blocks, the other 5 being class specs). None of the
  new specs writes a denominator in a state variable, so the script checks none of them; nothing else in its output
  moved.
- No `python -m physverify.schemes`, no `check()`, no Lean, on any spec of this addendum.

## 9. sha256

SHA256SUMS_1B_FV lists build_1b_fv.py, claims_1b_FV.json, CANDIDATES_1B_FV.md and the 16 new specs, with paths from
the repository root, so `sha256sum -c benchmark/published/SHA256SUMS_1B_FV` passes from there. This file is not in
the list. Stage 1's SHA256SUMS is unchanged and all 37 of its sums match; note that its paths are relative to
`benchmark/published/`, so the first line of PREREG.md's section 5 command, run from the repository root as written,
cannot find its files: it passes when run inside `benchmark/published/` (`sha256sum -c SHA256SUMS`). We did not edit
the pinned stage-1 files to fix this.
