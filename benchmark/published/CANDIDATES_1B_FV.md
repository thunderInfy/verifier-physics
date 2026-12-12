# Published claims, stage 1b, share FV: every sentence considered

Companion to [ADDENDUM_1B_FV.md](ADDENDUM_1B_FV.md). Stage 1's rule (PREREG.md, section 1, items 2-5) is applied to
every sentence of the sections fixed in ADDENDUM_1B_FV.md, section 2. **IN** sentences are in scope; the 20 marked
"IN, run set" are the claims of [claims_1b_FV.json](claims_1b_FV.json), chosen by the cap rule of
ADDENDUM_1B_FV.md, section 3; the others are marked "IN, not in run set" and have no reading (their proposed
readings were sketched while collecting and are not part of this addendum). **OUT** sentences fail rule (a) (no
claim kind states the property, or it is not a property of a specific scheme or method or of a class given by stated
conditions) or rule (b) (a spec would need something the source does not state). Sentences that assert nothing
(definitions, notation, set-up, announcements, proof steps) are grouped per paragraph and marked **none**. "IN,
merged" restates an IN sentence of the same book and adds no claim.

**Quotes (trimmed at 2026-12-12T21:14:13Z; [CORRECTIONS.md](CORRECTIONS.md)).** The books are for reading and
short citation only; they are not committed. Only the run set is quoted: an "IN, run set" row keeps its one sentence
or one displayed formula (formulas in plain text) with printed and PDF page. An "IN, not in run set" row gives the
claim id, the section, the page and the claim kind it would use (a label added at the trim, not a reading). Every
other row (IN, merged; OUT; none) keeps its number, page, verdict and a reason category, and its Sentence cell reads
"(not quoted)". No other sentence of a book is quoted or paraphrased here. Rows, verdicts, claim ids and counts are
unchanged; the reason categories were assigned at the trim from the reasons written when the rows were collected.
The sha256 of this file in [SHA256SUMS_1B_FV](SHA256SUMS_1B_FV) is that of the untrimmed file (a paraphrase and the
full reason on every row), which we keep privately; the trimmed file's sha256 is in [SHA256SUMS_TRIM](SHA256SUMS_TRIM).

**How it was read.** The session's sandbox refused `pdftotext` and `cp` on the source folder, so every page was read
as a page image through the session's file reader, by six parallel readers of the same session (one per block:
LeVeque 1992; LeVeque 2002; Toro 5-13.6; Toro 13.7-13.9; Hesthaven 4-6; Hesthaven 8-10), each applying the rule to its
block. Toro is an OCR scan; reading the images means every Toro quote was checked by eye against the page image. The
claim ids below are the committed ones (LV92-nn, LV02-nn, TORO-nn, HES-nn, numbered in page order within each book;
TORO-21 to 23 and HES-21 to 56 come from the second block of each book). Each block's own totals at its end were
written before the three cross-block merges (HES-21, HES-22, TORO-21); the table below is counted from the rows.

Counts (table rows; a row may hold two sentences that make one assertion):

| Source | IN | of which in the run set | IN, merged | OUT (a) | OUT (b) | rows marked none |
|---|---|---|---|---|---|---|
| LeVeque 1992 | 18 | 5 | 0 | 65 | 4 | 38 |
| LeVeque 2002 | 28 | 5 | 3 | 169 | 6 | 85 |
| Toro 2009 | 22 | 5 | 7 | 144 | 12 | 116 |
| Hesthaven 2018 | 54 | 5 | 8 | 143 | 15 | 128 |
| Godlewski-Raviart 2021 | 0 | 0 | 0 | 0 | 0 | 0 |
| **Total** | **122** | **20** | 18 | 521 | 37 | 367 |

Page numbers: printed page, then the PDF page of the file we read. Offsets: LeVeque 1992 PDF = printed + 13;
LeVeque 2002 + 22; Toro + 28; Hesthaven + 9 (chapter 4), + 7 (chapter 6), + 4 (chapters 8-10).

## LeVeque 1992

### LeVeque 1992 (R. J. LeVeque, Numerical Methods for Conservation Laws, Lectures in Mathematics ETH Zürich, Birkhäuser, 2nd ed. 1992)

Read as page images (Read tool) on 2026-12-12. Printed page p = PDF page p + 13 (printed 110 = PDF 123). Run-set
rows quote one sentence or one displayed formula, formulas in plain text (k = time step, h = mesh width, lambda_p =
eigenvalue of A).

Conventions read outside the sections (for specs only, no rows; locations only): (10.7) (p. 99, PDF 112); the
Lax-Friedrichs method for u_t + a u_x = 0 and (10.46) (pp. 107-108, PDF 120-121), (10.48); (10.49)-(10.52) (p. 109,
PDF 122); (13.24), the scalar Godunov flux (p. 145, PDF 158); Exercise 15.2 (p. 169, PDF 182, in 15.6).

#### 10.6 The CFL condition (printed 110-112, PDF 123-125)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 110 (PDF 123) | (not quoted) | OUT (a) | bibliographic or historical |
| 2 | 110 (PDF 123) | (not quoted) | OUT (a) | bibliographic or historical |
| 3 | 110 (PDF 123) | (not quoted) | OUT (b) | scheme or method not given |
| 4 | 110 (PDF 123) | (not quoted) | none | definition, notation or set-up |
| 5 | 110 (PDF 123) | (not quoted) | none | definition, notation or set-up |
| 6 | 111 (PDF 124) | (not quoted) | none | figure or table |
| 7 | 111 (PDF 124) | (not quoted) | OUT (a) | motivation, remark or summary |
| 8 | 111 (PDF 124) | (not quoted) | OUT (a) | no specific scheme or method |
| 9 | 111 (PDF 124) | "For the Lax-Friedrichs method we have already seen that (10.55) is also a sufficient condition for stability, hence it is necessary and sufficient." | IN, run set | LV92-01 |
| 10 | 111 (PDF 124) | (not quoted) LV92-02, section 10.6; kind it would use: `von_neumann_stable_under_cfl` | IN, not in run set | LV92-02 |
| 11 | 112 (PDF 125) | (not quoted) LV92-03, section 10.6; kind it would use: `von_neumann_stable_under_cfl` | IN, not in run set | LV92-03 |
| 12 | 112 (PDF 125) | (not quoted) | OUT (a) | no specific scheme or method |
| 13 | 112 (PDF 125) | (not quoted) | none | definition, notation or set-up |
| 14 | 112 (PDF 125) | (not quoted) LV92-04, section 10.6; kind it would use: `von_neumann_stable_under_cfl` | IN, not in run set | LV92-04 |

Counts: IN 4, OUT (a) 5, OUT (b) 1.

#### 10.7 Upwind methods (printed 112-113, PDF 125-126)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 112 (PDF 125) | "For the scalar advection equation with a > 0, the one-sided method (10.49) can be applied and is stable provided that (10.50) is satisfied." | IN, run set | LV92-05 |
| 2 | 112 (PDF 125) | (not quoted) | none | definition, notation or set-up |
| 3 | 112 (PDF 125) | (not quoted) | none | definition, notation or set-up |
| 4 | 112 (PDF 125) | (not quoted) | OUT (a) | motivation, remark or summary |
| 5 | 112 (PDF 125) | (not quoted) | OUT (a) | motivation, remark or summary |
| 6 | 112 (PDF 125) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 7 | 112 (PDF 125) | (not quoted) | OUT (b) | scheme or method not given |
| 8 | 112 (PDF 125) | (not quoted) | OUT (a) | motivation, remark or summary |
| 9 | 112 (PDF 125) | (not quoted) | OUT (a) | motivation, remark or summary |
| 10 | 112-113 (PDF 125-126) | (not quoted) | none | proof or derivation |
| 11 | 113 (PDF 126) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 12 | 113 (PDF 126) | (not quoted) | OUT (a) | bibliographic or historical |
| 13 | 113 (PDF 126) | (not quoted) | OUT (a) | identity, rewriting or a name |

Counts: IN 1, OUT (a) 8, OUT (b) 1.

#### 12.1 Conservative methods (printed 124-125, PDF 137-138)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 124 (PDF 137) | (not quoted) | OUT (a) | convergence |
| 2 | 124 (PDF 137) | (not quoted) | none | definition, notation or set-up |
| 3 | 124 (PDF 137) | (not quoted) | OUT (a) | motivation, remark or summary |
| 4 | 125 (PDF 138) | (not quoted) | none | motivation or remark |
| 5 | 125 (PDF 138) | (not quoted) | OUT (a) | storage, cost or implementation |
| 6 | 125 (PDF 138) | (not quoted) | none | proof or derivation |
| 7 | 125 (PDF 138) | "This is of the form (12.7) with F(v, w) = (1/2) v^2. (12.12)" | IN, run set | LV92-06 |
| 8 | 125 (PDF 138) | (not quoted) | none | definition, notation or set-up |
| 9 | 125 (PDF 138) | (not quoted) | OUT (a) | motivation, remark or summary |
| 10 | 125 (PDF 138) | (not quoted) | OUT (a) | motivation, remark or summary |
| 11 | 125 (PDF 138) | (not quoted) | none | announcement or transition |
| 12 | 125 (PDF 138) | (not quoted) | none | definition, notation or set-up |
| 13 | 125 (PDF 138) | (not quoted) LV92-07, section 12.1; kind it would use: `conservative` | IN, not in run set | LV92-07 |

Counts: IN 2, OUT (a) 5, OUT (b) 0.

#### 13.2 Godunov's method (printed 138-140, PDF 151-153)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 138 (PDF 151) | (not quoted) | OUT (a) | bibliographic or historical |
| 2 | 138 (PDF 151) | (not quoted) | OUT (b) | scheme or method not given |
| 3 | 138 (PDF 151) | (not quoted) | none | definition, notation or set-up |
| 4 | 138-139 (PDF 151-152) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 5 | 139 (PDF 152) | (not quoted) | none | proof or derivation |
| 6 | 140 (PDF 153) | (not quoted) | none | definition, notation or set-up |
| 7 | 140 (PDF 153) | "This shows that Godunov's method can be written in conservation form." | IN, run set | LV92-08 |
| 8 | 140 (PDF 153) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 9 | 140 (PDF 153) | (not quoted) LV92-09, section 13.2; kind it would use: `consistent` | IN, not in run set | LV92-09 |
| 10 | 140 (PDF 153) | (not quoted) | OUT (a) | property no claim kind states |
| 11 | 140 (PDF 153) | (not quoted) | OUT (a) | motivation, remark or summary |
| 12 | 140 (PDF 153) | (not quoted) | OUT (a) | motivation, remark or summary |

Counts: IN 2, OUT (a) 6, OUT (b) 1.

#### 15.3 Total variation stability (printed 162-165, PDF 175-178)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 162 (PDF 175) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 2 | 162 (PDF 175) | (not quoted) | none / OUT (a) | convergence |
| 3 | 162 (PDF 175) | (not quoted) | none | definition, notation or set-up |
| 4 | 162-163 (PDF 175-176) | (not quoted) | OUT (a) | property no claim kind states |
| 5 | 163 (PDF 176) | (not quoted) | OUT (a) | motivation, remark or summary |
| 6 | 163 (PDF 176) | (not quoted) | OUT (a) | property no claim kind states |
| 7 | 163 (PDF 176) | (not quoted) | OUT (a) | property no claim kind states |
| 8 | 163-164 (PDF 176-177) | (not quoted) | none | proof or derivation |
| 9 | 164 (PDF 177) | (not quoted) | OUT (a) | convergence |

Counts: IN 0, OUT (a) 6, OUT (b) 0.

#### 15.4 Total variation diminishing methods (printed 165, PDF 178)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 165 (PDF 178) | (not quoted) | OUT (a) | convergence |
| 2 | 165 (PDF 178) | (not quoted) | OUT (a) | property no claim kind states |
| 3 | 165 (PDF 178) | (not quoted) | none | definition, notation or set-up |
| 4 | 165 (PDF 178) | (not quoted) | OUT (a) | no specific scheme or method |
| 5 | 165 (PDF 178) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 6 | 165 (PDF 178) | (not quoted) | OUT (a) | motivation, remark or summary |

Counts: IN 0, OUT (a) 5, OUT (b) 0.

#### 15.5 Monotonicity preserving methods (printed 165-166, PDF 178-179)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 165-166 (PDF 178-179) | (not quoted) | none | motivation or remark |
| 2 | 166 (PDF 179) | (not quoted) | OUT (a) | motivation, remark or summary |
| 3 | 166 (PDF 179) | (not quoted) | OUT (a) | property no claim kind states |
| 4 | 166 (PDF 179) | (not quoted) | none | proof or derivation |
| 5 | 166 (PDF 179) | (not quoted) | OUT (a) | order of accuracy |
| 6 | 166 (PDF 179) | (not quoted) | none | announcement or transition |

Counts: IN 0, OUT (a) 3, OUT (b) 0.

#### 15.7 Monotone methods (printed 169-172, PDF 182-185)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 169 (PDF 182) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 2 | 169 (PDF 182) | (not quoted) | none | definition, notation or set-up |
| 3 | 170 (PDF 183) | (not quoted) | OUT (a) | property no claim kind states |
| 4 | 170 (PDF 183) | "EXAMPLE 15.7. The Lax-Friedrichs method (12.15) is monotone provided the CFL condition is satisfied since H(U^n; j) = (1/2)(U_j-1 + U_j+1) - k/(2h)(f(U_j+1) - f(U_j-1)) (15.41) satisfies (15.42)." | IN, run set | LV92-10 (the next sentence, "The CFL condition guarantees that 1 +- (k/h) f'(U_i) >= 0 ...", is its proof step, none) |
| 5 | 170 (PDF 183) | (not quoted) | OUT (a) | property no claim kind states |
| 6 | 170 (PDF 183) | (not quoted) | OUT (a) | motivation, remark or summary |
| 7 | 170 (PDF 183) | (not quoted) LV92-11, section 15.7; kind it would use: `tvd_monotone_class` | IN, not in run set | LV92-11 |
| 8 | 170 (PDF 183) | (not quoted) | none | announcement or transition |
| 9 | 170 (PDF 183) | (not quoted) LV92-12, section 15.7; kind it would use: `godunov_order_barrier` | IN, not in run set | LV92-12 |
| 10 | 170-171 (PDF 183-184) | (not quoted) | none | proof or derivation |
| 11 | 171 (PDF 184) | (not quoted) | OUT (a) | order of accuracy |
| 12 | 171 (PDF 184) | (not quoted) | OUT (a) | modified equation or numerical viscosity |
| 13 | 171 (PDF 184) | (not quoted) | none | announcement or transition |
| 14 | 171 (PDF 184) | (not quoted) LV92-13, section 15.7; kind it would use: `selects_entropy_solution` | IN, not in run set | LV92-13 |
| 15 | 171 (PDF 184) | (not quoted) | none | proof or derivation |
| 16 | 171-172 (PDF 184-185) | (not quoted) | OUT (a) | motivation, remark or summary |
| 17 | 172 (PDF 185) | (not quoted) | OUT (a) | motivation, remark or summary |

Counts: IN 4, OUT (a) 8, OUT (b) 0.

#### 16.2 Flux-limiter methods, text before 16.2.1 (printed 176-182, PDF 189-195)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 176 (PDF 189) | (not quoted) | none | definition, notation or set-up |
| 2 | 176 (PDF 189) | (not quoted) | OUT (a) | storage, cost or implementation |
| 3 | 176 (PDF 189) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 4 | 176 (PDF 189) | (not quoted) | OUT (a) | property no claim kind states |
| 5 | 176 (PDF 189) | (not quoted) | OUT (b) | scheme or method not given |
| 6 | 176 (PDF 189) | (not quoted) | OUT (a) | bibliographic or historical |
| 7 | 177 (PDF 190) | (not quoted) | OUT (a) | bibliographic or historical |
| 8 | 177 (PDF 190) | (not quoted) | none | proof or derivation |
| 9 | 177 (PDF 190) | (not quoted) | OUT (a) | storage, cost or implementation |
| 10 | 177 (PDF 190) | (not quoted) | OUT (a) | motivation, remark or summary |
| 11 | 177 (PDF 190) | (not quoted) | OUT (a) | order of accuracy |
| 12 | 177-178 (PDF 190-191) | (not quoted) LV92-14, section 16.2; kind it would use: `consistent` | IN, not in run set | LV92-14 |
| 13 | 178 (PDF 191) | (not quoted) | OUT (a) | order of accuracy |
| 14 | 178 (PDF 191) | (not quoted) | none | proof or derivation |
| 15 | 178 (PDF 191) | (not quoted) LV92-15, section 16.2; kind it would use: `tvd_incremental_form` | IN, not in run set | LV92-15 |
| 16 | 178 (PDF 191) | (not quoted) | none | proof or derivation |
| 17 | 178 (PDF 191) | (not quoted) | none | proof or derivation |
| 18 | 178 (PDF 191) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 19 | 179 (PDF 192) | (not quoted) | none | proof or derivation |
| 20 | 179 (PDF 192) | (not quoted) LV92-16, section 16.2; kind it would use: `tvd_limiter_class` | IN, not in run set | LV92-16 |
| 21 | 179 (PDF 192) | (not quoted) | OUT (a) | storage, cost or implementation |
| 22 | 179 (PDF 192) | (not quoted) | OUT (a) | order of accuracy |
| 23 | 179 (PDF 192) | (not quoted) | OUT (a) | property no claim kind states |
| 24 | 179 (PDF 192) | (not quoted) | none | definition, notation or set-up |
| 25 | 180 (PDF 193) | (not quoted) LV92-17, section 16.2; kind it would use: `tvd_limiter_class` | IN, not in run set | LV92-17 |
| 26 | 180 (PDF 193) | (not quoted) | none | figure or table |
| 27 | 180 (PDF 193) | (not quoted) | OUT (a) | order of accuracy |
| 28 | 180 (PDF 193) | (not quoted) | OUT (a) | report of computations |
| 29 | 180 (PDF 193) | (not quoted) LV92-18, section 16.2; kind it would use: `tvd_limiter_class` | IN, not in run set | LV92-18 |
| 30 | 180 (PDF 193) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 31 | 180-181 (PDF 193-194) | (not quoted) | none | definition, notation or set-up |
| 32 | 181 (PDF 194) | (not quoted) | OUT (a) | report of computations |
| 33 | 181 (PDF 194) | (not quoted) | OUT (a) | no claim kind |
| 34 | 181 (PDF 194) | (not quoted) | none | proof or derivation |
| 35 | 181-182 (PDF 194-195) | (not quoted) | OUT (a) | identity, rewriting or a name |

Counts: IN 5, OUT (a) 19, OUT (b) 1.

#### Totals (LeVeque 1992)

IN 18 (10.6: 4, 10.7: 1, 12.1: 2, 13.2: 2, 15.3: 0, 15.4: 0, 15.5: 0, 15.7: 4, 16.2: 5); OUT (a) 65, OUT (b) 4.
Rows that group several sentences are counted once.

## LeVeque 2002

### LeVeque 2002, *Finite Volume Methods for Hyperbolic Problems* (Cambridge University Press 2002)

Read as page images (Read tool); PDF page = printed page + 22 (checked at printed 66, 143, 227). Page column:
"printed (PDF n)". Run-set rows quote one sentence; "none" rows group sentences that assert nothing. Claim ids
LV02-nn are those of in_lv02.json.

Sub-headings of the three broad sections (rule items 2-3): 8.3 has 8.3.1 Contractive Operators (no), 8.3.2
Lax-Richtmyer Stability for Linear Methods (no), 8.3.3 2-Norm Stability and von Neumann Analysis (no), 8.3.4 1-Norm
Stability of the Upwind Method (yes, "upwind"), 8.3.5 Total-Variation Stability for Nonlinear Methods (yes, "total
variation"). 10.4 has 10.4.1 Evolution Equations for the Cell Averages (no), 10.4.2 TVD Time Stepping (yes), 10.4.3
Reconstruction by Primitive Functions (no), 10.4.4 ENO Methods (no). 12.12 has 12.12.1 Convergence Notions (no),
12.12.2 Compactness (no), 12.12.3 Function Spaces (no), 12.12.4 Total-Variation Stability (yes). The text of 8.3,
10.4 and 12.12 before their first sub-heading is not in scope.

#### 4.4 The CFL Condition (printed 68-71, PDF 90-93)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 68 (90) | (not quoted) | none | announcement or transition |
| 2 | 68 (90) | (not quoted) | OUT (a) | property no claim kind states |
| 3 | 68 (90) | (not quoted) | none | definition, notation or set-up |
| 4 | 68 (90) | (not quoted) | OUT (a) | property no claim kind states |
| 5 | 68 (90) | (not quoted) | none | definition, notation or set-up |
| 6 | 68 (90) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 7 | 68-69 (90-91) | "The method (4.7) would certainly be unstable when applied with such a large time step, no matter how the flux (4.6) was specified, if this numerical flux depended only on Q^n_{i-1} and Q^n_i." | IN, run set | LV02-01 |
| 8 | 69 (91) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 9 | 69 (91) | (not quoted) | none | bibliographic or historical |
| 10 | 69 (91) | (not quoted) | OUT (a) | property no claim kind states |
| 11 | 69 (91) | (not quoted) | OUT (a) | no specific scheme or method |
| 12 | 69 (91) | (not quoted) | OUT (a) | no specific scheme or method |
| 13 | 69 (91) | (not quoted) LV02-02, section 4.4; kind it would use: `von_neumann_stable_under_cfl` | IN, not in run set | LV02-02 |
| 14 | 69-70 (91-92) | (not quoted) | none | definition, notation or set-up |
| 15 | 70 (92) | (not quoted) | none | definition, notation or set-up |
| 16 | 70 (92) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 17 | 70 (92) | (not quoted) | OUT (a) | convergence |
| 18 | 70 (92) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 19 | 70 (92) | (not quoted) | OUT (a) | convergence |
| 20 | 70 (92) | (not quoted) | none | definition, notation or set-up |
| 21 | 70 (92) | (not quoted) | OUT (a) | same reason as row 17 |
| 22 | 70 (92) | (not quoted) | OUT (a) | no specific scheme or method |
| 23 | 70 (92) | (not quoted) | OUT (a) | property no claim kind states |
| 24 | 70 (92) | (not quoted) | OUT (a) | no specific scheme or method |
| 25 | 70 (92) | (not quoted) | OUT (a) | storage, cost or implementation |
| 26 | 70 (92) | (not quoted) | OUT (a) | motivation, remark or summary |
| 27 | 71 (93) | (not quoted) | OUT (a) | no specific scheme or method |
| 28 | 71 (93) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 29 | 71 (93) | (not quoted) | OUT (a) | no specific scheme or method |
| 30 | 71 (93) | (not quoted) | OUT (a) | property no claim kind states |
| 31 | 71 (93) | (not quoted) | OUT (a) | no specific scheme or method |

4.4: IN 2, OUT (a) 22, OUT (b) 0.

#### 4.6 The Lax-Friedrichs Method (printed 71-72, PDF 93-94)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 71 (93) | (not quoted) | none | definition, notation or set-up |
| 2 | 71 (93) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 3 | 71 (93) | "For a linear hyperbolic equation this method is stable provided ν ≤ 1, where the Courant number ν is defined in (4.17)." | IN, run set | LV02-03 |
| 4 | 71 (93) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 5 | 71 (93) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 6 | 71 (93) | (not quoted) | OUT (a) | modified equation or numerical viscosity |
| 7 | 71-72 (93-94) | (not quoted) LV02-04, section 4.6; kind it would use: `consistent` | IN, not in run set | LV02-04 |
| 8 | 72 (94) | (not quoted) | IN, merged | merged into LV02-03 |
| 9 | 72 (94) | (not quoted) | OUT (a) | report of computations |

4.6: IN 2 (+1 merged), OUT (a) 5, OUT (b) 0.

#### 4.8 Upwind Methods (printed 72-73, PDF 94-95)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 72 (94) | (not quoted) | OUT (a) | property no claim kind states |
| 2 | 72 (94) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 3 | 72 (94) | (not quoted) | OUT (a) | motivation, remark or summary |
| 4 | 72 (94) | (not quoted) | none | definition, notation or set-up |
| 5 | 73 (95) | (not quoted) | OUT (a) | systems or several dimensions |
| 6 | 73 (95) | (not quoted) | none | announcement or transition |

4.8: IN 0, OUT (a) 4, OUT (b) 0.

#### 4.9 The Upwind Method for Advection (printed 73-76, PDF 95-98)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 73 (95) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 2 | 73 (95) | (not quoted) | none | definition, notation or set-up |
| 3 | 73 (95) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 4 | 73 (95) | (not quoted) | OUT (a) | motivation, remark or summary |
| 5 | 73 (95) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 6 | 74 (96) | (not quoted) | none | proof or derivation |
| 7 | 74 (96) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 8 | 74 (96) | (not quoted) | OUT (a) | property no claim kind states |
| 9 | 74 (96) | "In fact, (4.27) must be satisfied in order for the upwind method to be stable, and also follows from the CFL condition." | IN, run set | LV02-05 |
| 10 | 74 (96) | (not quoted) LV02-06, section 4.9; kind it would use: `local_max_principle_under_cfl` | IN, not in run set | LV02-06 |
| 11 | 74 (96) | (not quoted) | OUT (a) | motivation, remark or summary |
| 12 | 74-75 (96-97) | (not quoted) | none | definition, notation or set-up |
| 13 | 75 (97) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 14 | 75 (97) | (not quoted) | none | proof or derivation |
| 15 | 75 (97) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 16 | 75 (97) | (not quoted) | none | definition, notation or set-up |
| 17 | 75 (97) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 18 | 75 (97) | (not quoted) LV02-07, section 4.9; kind it would use: `von_neumann_stable_under_cfl` | IN, not in run set | LV02-07 |
| 19 | 75 (97) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 20 | 76 (98) | (not quoted) | none | definition, notation or set-up |
| 21 | 76 (98) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 22 | 76 (98) | (not quoted) | OUT (a) | no specific scheme or method |
| 23 | 76 (98) | (not quoted) | OUT (a) | no specific scheme or method |
| 24 | 76 (98) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 25 | 76 (98) | (not quoted) | none | announcement or transition |

4.9: IN 3, OUT (a) 15, OUT (b) 0.

#### 4.11 The Numerical Flux Function for Godunov's Method (printed 78, PDF 100)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 78 (100) | (not quoted) | none | announcement or transition |
| 2 | 78 (100) | (not quoted) | OUT (a) | motivation, remark or summary |
| 3 | 78 (100) | (not quoted) | none | announcement or transition |
| 4 | 78 (100) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 5 | 78 (100) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 6 | 78 (100) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 7 | 78 (100) | (not quoted) | none | definition, notation or set-up |
| 8 | 78 (100) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 9 | 78 (100) | (not quoted) | none | bibliographic or historical |

4.11: IN 0, OUT (a) 5, OUT (b) 0.

#### 4.12 The Wave-Propagation Form of Godunov's Method (printed 78-82, PDF 100-104)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 78-79 (100-101) | (not quoted) | none | announcement or transition |
| 2 | 79 (101) | (not quoted) | OUT (a) | systems or several dimensions |
| 3 | 79 (101) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 4 | 79-80 (101-102) | (not quoted) | none | proof or derivation |
| 5 | 80 (102) | (not quoted) | none | proof or derivation |
| 6 | 80 (102) | (not quoted) | OUT (a) | property no claim kind states |
| 7 | 80 (102) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 8 | 80 (102) | (not quoted) | none | definition, notation or set-up |
| 9 | 80-81 (102-103) | (not quoted) | none | definition, notation or set-up |
| 10 | 81 (103) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 11 | 81 (103) | (not quoted) | OUT (a) | systems or several dimensions |
| 12 | 81-82 (103-104) | (not quoted) | none | proof or derivation |
| 13 | 82 (104) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 14 | 82 (104) | (not quoted) | none | definition, notation or set-up |

4.12: IN 0, OUT (a) 7, OUT (b) 0.

#### 6.7 Total Variation (printed 109-110, PDF 131-132)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 109 (131) | (not quoted) | none | motivation or remark |
| 2 | 109 (131) | (not quoted) | none | definition, notation or set-up |
| 3 | 109 (131) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 4 | 109 (131) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 5 | 109 (131) | (not quoted) | OUT (a) | no specific scheme or method |
| 6 | 109 (131) | (not quoted) | OUT (a) | no specific scheme or method |
| 7 | 109 (131) | (not quoted) | none | definition, notation or set-up |
| 8 | 110 (132) | (not quoted) | none | definition, notation or set-up |
| 9 | 110 (132) | (not quoted) | OUT (a) | no specific scheme or method |
| 10 | 110 (132) | (not quoted) | OUT (a) | same reason as row 9 |
| 11 | 110 (132) | (not quoted) | none | definition, notation or set-up |
| 12 | 110 (132) | (not quoted) | OUT (a) | property no claim kind states |

6.7: IN 0, OUT (a) 7, OUT (b) 0.

#### 6.8 TVD Methods Based on the REA Algorithm (printed 110, PDF 132)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 110 (132) | (not quoted) | none | motivation or remark |
| 2 | 110 (132) | (not quoted) | OUT (a) | no claim kind |
| 3 | 110 (132) | (not quoted) | OUT (a) | motivation, remark or summary |
| 4 | 110 (132) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 5 | 110 (132) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 6 | 110 (132) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 7 | 110 (132) | (not quoted) | none | proof or derivation |

6.8: IN 0, OUT (a) 5, OUT (b) 0.

#### 6.11 Flux Limiters (printed 114-115, PDF 136-137)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 114 (136) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 2 | 114 (136) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 3 | 114 (136) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 4 | 114 (136) | (not quoted) | none | definition, notation or set-up |
| 5 | 114 (136) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 6 | 114 (136) | (not quoted) | none | definition, notation or set-up |
| 7 | 114 (136) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 8 | 114 (136) | (not quoted) | none | motivation or remark |
| 9 | 114 (136) | (not quoted) | OUT (a) | no specific scheme or method |
| 10 | 114 (136) | (not quoted) | none | proof or derivation |
| 11 | 114 (136) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 12 | 114 (136) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 13 | 115 (137) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 14 | 115 (137) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 15 | 115 (137) | (not quoted) | none | bibliographic or historical |
| 16 | 115 (137) | (not quoted) | none | definition, notation or set-up |

6.11: IN 0, OUT (a) 10, OUT (b) 0.

#### 6.12 TVD Limiters (printed 115-118, PDF 137-140)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 115 (137) | "For simple limiters such as minmod, it is clear from the derivation as a slope limiter (Section 6.9) that the resulting method is TVD, since it is easy to check that (6.23) is satisfied." | IN, run set | LV02-08 |
| 2 | 115-116 (137-138) | (not quoted) | none | announcement or transition |
| 3 | 116 (138) | (not quoted) LV02-09, section 6.12; kind it would use: `tvd_incremental_form` | IN, not in run set | LV02-09 |
| 4 | 116 (138) | (not quoted) | none | definition, notation or set-up |
| 5 | 116 (138) | (not quoted) | OUT (a) | motivation, remark or summary |
| 6 | 116 (138) | (not quoted) | none | proof or derivation |
| 7 | 117 (139) | (not quoted) | none | proof or derivation |
| 8 | 117 (139) | (not quoted) LV02-10, section 6.12; kind it would use: `tvd_limiter_class` | IN, not in run set | LV02-10 |
| 9 | 117 (139) | (not quoted) | OUT (b) | bound or condition not stated |
| 10 | 117 (139) | (not quoted) | OUT (a) | storage, cost or implementation |
| 11 | 117 (139) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 12 | 117 (139) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 13 | 117 (139) | (not quoted) LV02-11, section 6.12; kind it would use: `tvd_limiter_class` | IN, not in run set | LV02-11 |
| 14 | 117 (139) | (not quoted) | IN, merged | merged into LV02-11 |
| 15 | 117 (139) | (not quoted) | OUT (a) | property no claim kind states |
| 16 | 117 (139) | (not quoted) LV02-12, section 6.12; kind it would use: `tvd_limiter_class` | IN, not in run set | LV02-12 |
| 17 | 117 (139) | (not quoted) | OUT (a) | property no claim kind states |
| 18 | 117-118 (139-140) | (not quoted) | none | motivation or remark |
| 19 | 118 (140) | (not quoted) LV02-13, section 6.12; kind it would use: `tvd_under_cfl` | IN, not in run set | LV02-13 |
| 20 | 118 (140) | (not quoted) | none | bibliographic or historical |
| 21 | 118 (140) | (not quoted) | OUT (a) | order of accuracy |
| 22 | 118 (140) | (not quoted) | OUT (a) | storage, cost or implementation |
| 23 | 118 (140) | (not quoted) | OUT (a) | report of computations |
| 24 | 118 (140) | (not quoted) | none | definition, notation or set-up |
| 25 | 118 (140) | (not quoted) LV02-14, section 6.12; kind it would use: `tvd_limiter_class` | IN, not in run set | LV02-14 |
| 26 | 118 (140) | (not quoted) | OUT (a) | property no claim kind states |
| 27 | 118 (140) | (not quoted) | OUT (a) | motivation, remark or summary |
| 28 | 118 (140) | (not quoted) | OUT (a) | order of accuracy |
| 29 | 118 (140) | (not quoted) | OUT (a) | property no claim kind states |
| 30 | 118 (140) | (not quoted) | OUT (a) | property no claim kind states |

6.12: IN 7 (+1 merged), OUT (a) 14, OUT (b) 1.

#### 8.3.4 1-Norm Stability of the Upwind Method (printed 147-148, PDF 169-170)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 147 (169) | (not quoted) | OUT (a) | storage, cost or implementation |
| 2 | 147 (169) | (not quoted) | OUT (a) | property no claim kind states |
| 3 | 147-148 (169-170) | (not quoted) | none | proof or derivation |
| 4 | 148 (170) | (not quoted) | none | proof or derivation |
| 5 | 148 (170) | (not quoted) | OUT (a) | motivation, remark or summary |

8.3.4: IN 0, OUT (a) 3, OUT (b) 0.

#### 8.3.5 Total-Variation Stability for Nonlinear Methods (printed 148-149, PDF 170-171)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 148 (170) | (not quoted) | OUT (a) | no specific scheme or method |
| 2 | 148 (170) | (not quoted) | OUT (a) | no specific scheme or method |
| 3 | 148 (170) | (not quoted) | OUT (a) | property no claim kind states |
| 4 | 148 (170) | (not quoted) | none | definition, notation or set-up |
| 5 | 148 (170) | (not quoted) | OUT (a) | property no claim kind states |
| 6 | 148 (170) | (not quoted) | OUT (a) | convergence |
| 7 | 148 (170) | (not quoted) | OUT (a) | convergence |
| 8 | 149 (171) | (not quoted) | OUT (a) | property no claim kind states |

8.3.5: IN 0, OUT (a) 7, OUT (b) 0.

#### 9.11 Godunov's Method (printed 179-181, PDF 201-203)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 179 (201) | (not quoted) | OUT (a) | systems or several dimensions |
| 2 | 179 (201) | (not quoted) | none | definition, notation or set-up |
| 3 | 180 (202) | (not quoted) | none | definition, notation or set-up |
| 4 | 180 (202) | (not quoted) | OUT (a) | systems or several dimensions |
| 5 | 180 (202) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 6 | 180 (202) | (not quoted) | none | definition, notation or set-up |
| 7 | 180-181 (202-203) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 8 | 181 (203) | (not quoted) | none | program or algorithm |

9.11: IN 0, OUT (a) 4, OUT (b) 0.

#### 10.4.2 TVD Time Stepping (printed 194-195, PDF 216-217)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 194 (216) | (not quoted) | OUT (a) | no specific scheme or method |
| 2 | 194 (216) | (not quoted) | OUT (a) | no specific scheme or method |
| 3 | 194 (216) | (not quoted) | none | announcement or transition |
| 4 | 194 (216) | (not quoted) | OUT (a) | no specific scheme or method |
| 5 | 194 (216) | (not quoted) | none | motivation or remark |
| 6 | 194 (216) | (not quoted) | OUT (b) | scheme or method not given |
| 7 | 194-195 (216-217) | (not quoted) | OUT (b) | scheme or method not given |
| 8 | 195 (217) | "The Runge–Kutta method (10.16) is not one of these special methods, but the following two-stage second-order Runge–Kutta method is, and is equally easy to apply:" | IN, run set | LV02-15 |
| 9 | 195 (217) | (not quoted) | OUT (a) | storage, cost or implementation |
| 10 | 195 (217) | (not quoted) LV02-16, section 10.4.2; kind it would use: `ssp_preserves` | IN, not in run set | LV02-16 |
| 11 | 195 (217) | (not quoted) | OUT (b) | scheme or method not given |
| 12 | 195 (217) | (not quoted) | none | bibliographic or historical |

10.4.2: IN 2, OUT (a) 4, OUT (b) 3.

#### 12.1 Godunov's Method (printed 227-229, PDF 249-251)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 227 (249) | (not quoted) | none | definition, notation or set-up |
| 2 | 228 (250) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 3 | 228 (250) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 4 | 228 (250) | (not quoted) | none | no assertion |
| 5 | 228 (250) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 6 | 228 (250) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 7 | 228 (250) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 8 | 228 (250) | (not quoted) | none | definition, notation or set-up |
| 9 | 228 (250) | (not quoted) | none | definition, notation or set-up |
| 10 | 228 (250) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 11 | 229 (251) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 12 | 229 (251) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 13 | 229 (251) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 14 | 229 (251) | (not quoted) | OUT (a) | property of the PDE or its exact solution |

12.1: IN 0, OUT (a) 10, OUT (b) 0.

#### 12.5 The Lax-Friedrichs and Local Lax-Friedrichs Methods (printed 232-234, PDF 254-256)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 232-233 (254-255) | (not quoted) | OUT (a) | motivation, remark or summary |
| 2 | 233 (255) | (not quoted) LV02-17, section 12.5; kind it would use: `selects_entropy_solution` | IN, not in run set | LV02-17 |
| 3 | 233 (255) | (not quoted) | OUT (a) | report of computations |
| 4 | 233 (255) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 5 | 233 (255) | (not quoted) | OUT (a) | report of computations |
| 6 | 233 (255) | (not quoted) | none | bibliographic or historical |
| 7 | 233 (255) | (not quoted) | none | definition, notation or set-up |
| 8 | 233 (255) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 9 | 233 (255) | (not quoted) | none | definition, notation or set-up |
| 10 | 233 (255) | (not quoted) LV02-18, section 12.5; kind it would use: `selects_entropy_solution` | IN, not in run set | LV02-18 |
| 11 | 234 (256) | (not quoted) | none | definition, notation or set-up |
| 12 | 234 (256) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 13 | 234 (256) | (not quoted) | OUT (a) | report of computations |
| 14 | 234 (256) | (not quoted) | none | definition, notation or set-up |
| 15 | 234 (256) | (not quoted) LV02-19, section 12.5; kind it would use: `selects_entropy_solution` | IN, not in run set | LV02-19 |
| 16 | 234 (256) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 17 | 234 (256) | (not quoted) | none | bibliographic or historical |

12.5: IN 3, OUT (a) 8, OUT (b) 0.

#### 12.6 The Engquist-Osher Method (printed 234-235, PDF 256-257)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 234 (256) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 2 | 234 (256) | (not quoted) | none | definition, notation or set-up |
| 3 | 234-235 (256-257) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 4 | 235 (257) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 5 | 235 (257) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 6 | 235 (257) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 7 | 235 (257) | (not quoted) LV02-20, section 12.6; kind it would use: `consistent, selects_entropy_solution` | IN, not in run set | LV02-20 |
| 8 | 235 (257) | (not quoted) | OUT (a) | systems or several dimensions |

12.6: IN 1, OUT (a) 6, OUT (b) 0.

#### 12.7 E-schemes (printed 235, PDF 257)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 235 (257) | (not quoted) | none | definition, notation or set-up |
| 2 | 235 (257) | (not quoted) | OUT (a) | property no claim kind states |
| 3 | 235 (257) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 4 | 235 (257) | (not quoted) | OUT (b) | bound or condition not stated |
| 5 | 235 (257) | (not quoted) LV02-21, section 12.7; kind it would use: `selects_entropy_solution` | IN, not in run set | LV02-21 |
| 6 | 235 (257) | (not quoted) | OUT (a) | property no claim kind states |
| 7 | 235 (257) | (not quoted) | OUT (a) | order of accuracy |

12.7: IN 1, OUT (a) 4, OUT (b) 1.

#### 12.8 High-Resolution TVD Methods (printed 235-237, PDF 257-259)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 235 (257) | (not quoted) | OUT (a) | order of accuracy |
| 2 | 235-236 (257-258) | (not quoted) | none | definition, notation or set-up |
| 3 | 236 (258) | (not quoted) LV02-22, section 12.8; kind it would use: `conservative` | IN, not in run set | LV02-22 |
| 4 | 236 (258) | (not quoted) LV02-23, section 12.8; kind it would use: `tvd_limiter_class` | IN, not in run set | LV02-23 |
| 5 | 236 (258) | (not quoted) | OUT (a) | motivation, remark or summary |
| 6 | 236 (258) | (not quoted) | OUT (a) | no specific scheme or method |
| 7 | 236 (258) | (not quoted) | none | definition, notation or set-up |
| 8 | 236 (258) | (not quoted) | OUT (a) | no specific scheme or method |
| 9 | 236 (258) | (not quoted) | none | definition, notation or set-up |
| 10 | 236 (258) | (not quoted) | OUT (b) | scheme or method not given |
| 11 | 236-237 (258-259) | (not quoted) | none | proof or derivation |
| 12 | 237 (259) | (not quoted) | none | bibliographic or historical |

12.8: IN 2, OUT (a) 4, OUT (b) 1.

#### 12.9 The Importance of Conservation Form (printed 237-239, PDF 259-261)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 237 (259) | (not quoted) | none | proof or derivation |
| 2 | 237 (259) | (not quoted) LV02-24, section 12.9; kind it would use: `conservation_class` | IN, not in run set | LV02-24 |
| 3 | 237-238 (259-260) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 4 | 238 (260) | (not quoted) | OUT (a) | no specific scheme or method |
| 5 | 238 (260) | (not quoted) | OUT (a) | no specific scheme or method |
| 6 | 238 (260) | (not quoted) | OUT (a) | no specific scheme or method |
| 7 | 238 (260) | (not quoted) LV02-25, section 12.9; kind it would use: `limit_is_weak_solution` | IN, not in run set | LV02-25 |
| 8 | 238 (260) | (not quoted) | none | bibliographic or historical |
| 9 | 238 (260) | (not quoted) | OUT (a) | property no claim kind states |
| 10 | 238 (260) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 11 | 238 (260) | (not quoted) | OUT (a) | order of accuracy |
| 12 | 238 (260) | (not quoted) LV02-26, section 12.9; kind it would use: `limit_is_weak_solution` | IN, not in run set | LV02-26 |
| 13 | 238 (260) | (not quoted) | OUT (a) | report of computations |
| 14 | 238 (260) | (not quoted) LV02-27, section 12.9; kind it would use: `conservative` | IN, not in run set | LV02-27 |
| 15 | 238-239 (260-261) | (not quoted) | OUT (a) | report of computations |
| 16 | 238 (260) | (not quoted) | none | figure or table |
| 17 | 239 (261) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 18 | 239 (261) | (not quoted) | OUT (a) | order of accuracy |
| 19 | 239 (261) | (not quoted) | OUT (a) | no specific scheme or method |
| 20 | 239 (261) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 21 | 239 (261) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 22 | 239 (261) | (not quoted) | OUT (a) | modified equation or numerical viscosity |
| 23 | 239 (261) | (not quoted) LV02-28, section 12.9; kind it would use: `correct_shock_speed` | IN, not in run set | LV02-28 |
| 24 | 239 (261) | (not quoted) | OUT (a) | motivation, remark or summary |
| 25 | 239 (261) | (not quoted) | IN, merged | merged into LV02-28 |
| 26 | 239 (261) | (not quoted) | none | bibliographic or historical |

12.9: IN 5 (+1 merged), OUT (a) 16, OUT (b) 0.

#### 12.12.4 Total-Variation Stability (printed 249-252, PDF 271-274)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 249 (271) | (not quoted) | none | motivation or remark |
| 2 | 249 (271) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 3 | 249 (271) | (not quoted) | none | definition, notation or set-up |
| 4 | 249 (271) | (not quoted) | OUT (a) | motivation, remark or summary |
| 5 | 249 (271) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 6 | 249 (271) | (not quoted) | none | definition, notation or set-up |
| 7 | 249 (271) | (not quoted) | OUT (a) | property no claim kind states |
| 8 | 249-250 (271-272) | (not quoted) | OUT (a) | motivation, remark or summary |
| 9 | 250 (272) | (not quoted) | OUT (a) | property no claim kind states |
| 10 | 250 (272) | (not quoted) | OUT (a) | property no claim kind states |
| 11 | 250-251 (272-273) | (not quoted) | none | proof or derivation |
| 12 | 251 (273) | (not quoted) | none | announcement or transition |
| 13 | 251 (273) | (not quoted) | OUT (a) | convergence |
| 14 | 251 (273) | (not quoted) | none | proof or derivation |
| 15 | 251-252 (273-274) | (not quoted) | OUT (a) | no specific scheme or method |

12.12.4: IN 0, OUT (a) 9, OUT (b) 0.

#### Totals (LeVeque 2002)

IN 28 (4.4: 2; 4.6: 2; 4.9: 3; 6.12: 7; 10.4.2: 2; 12.5: 3; 12.6: 1; 12.7: 1; 12.8: 2; 12.9: 5), plus 4 "IN,
merged" rows that add no claim (4.6 row 8, 6.12 row 14, 12.9 row 25, and a clause inside
12.5 row 15, which is part of LV02-19's sentence). OUT (a) 169, OUT (b) 6 (6.12 row 9; 10.4.2 rows 6, 7, 11; 12.7 row
4; 12.8 row 10). Sections with no IN: 4.8, 4.11, 4.12, 6.7, 6.8, 6.11, 8.3.4, 8.3.5, 9.11, 12.1, 12.12.4.

Round-robin order for the run cap (first IN of each section in page order, then the second, ...): LV02-01 (4.4),
LV02-03 (4.6), LV02-05 (4.9), LV02-08 (6.12), LV02-15 (10.4.2) are the first five.

## Toro 2009

### Toro 2009 (E. F. Toro, Riemann Solvers and Numerical Methods for Fluid Dynamics, Springer, 3rd ed. 2009), block toroA

Read as page images (Read tool) from the scanned PDF; every quote below was checked by eye against the page image.
PDF page = printed page + 28 throughout the pages read. Provisional claim ids `toroA-NN` (page order). Formulas in plain
text.

#### 5.2.1 The First Order Upwind Scheme (printed 168-172, PDF 196-200)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 168 (PDF 196) | (not quoted) | none | definition, notation or set-up |
| 2 | 168 (PDF 196) | (not quoted) | OUT (a) | motivation, remark or summary |
| 3 | 168 (PDF 196) | (not quoted) | OUT (a) | no specific scheme or method |
| 4 | 168 (PDF 196) | (not quoted) | none | definition, notation or set-up |
| 5 | 168 (PDF 196) | "A von-Neumann stability analysis of (5.16) gives \|\|A\|\|^2 = (1 - c)^2 + 2c(1 - c) cos(theta) + c^2, from which it follows that the scheme is stable if the CFL number c lies between zero and unity; it is conditionally stable with stability condition 0 <= c <= 1. (5.17)" | IN, run set | TORO-01 |
| 6 | 168 (PDF 196) | (not quoted) | none | definition, notation or set-up |
| 7 | 168 (PDF 196) | (not quoted) | OUT (a) | motivation, remark or summary |
| 8 | 168 (PDF 196) | (not quoted) | none | definition, notation or set-up |
| 9 | 168 (PDF 196) | (not quoted) | OUT (a) | motivation, remark or summary |
| 10 | 168 (PDF 196) | (not quoted) | OUT (a) | motivation, remark or summary |
| 11 | 168 (PDF 196) | (not quoted) | none | definition, notation or set-up |
| 12 | 169 (PDF 197) | (not quoted) TORO-02, section 5.2.1; kind it would use: `von_neumann_stable_under_cfl` | IN, not in run set | TORO-02 |
| 13 | 169 (PDF 197) | (not quoted) | OUT (a) | no specific scheme or method |
| 14 | 169 (PDF 197) | (not quoted) | none | definition, notation or set-up |
| 15 | 169 (PDF 197) | (not quoted) | none | definition, notation or set-up |
| 16 | 169 (PDF 197) | (not quoted) | OUT (a) | motivation, remark or summary |
| 17 | 169 (PDF 197) | (not quoted) | none | definition, notation or set-up |
| 18 | 169 (PDF 197) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 19 | 169 (PDF 197) | (not quoted) | OUT (a) | motivation, remark or summary |
| 20 | 169 (PDF 197) | (not quoted) TORO-03, section 5.2.1; kind it would use: `von_neumann_stable_under_cfl` | IN, not in run set | TORO-03 |
| 21 | 169 (PDF 197) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 22 | 169 (PDF 197) | (not quoted) | none | announcement or transition |
| 23 | 169-170 (PDF 197-198) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 24 | 170 (PDF 198) | (not quoted) | OUT (a) | motivation, remark or summary |
| 25 | 170 (PDF 198) | (not quoted) | none | proof or derivation |
| 26 | 170 (PDF 198) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 27 | 170-171 (PDF 198-199) | (not quoted) | OUT (b) | bound or condition not stated |
| 28 | 171 (PDF 199) | (not quoted) TORO-04, section 5.2.1; kind it would use: `consistent_order_p` | IN, not in run set | TORO-04 |
| 29 | 171 (PDF 199) | (not quoted) | OUT (a) | property no claim kind states |
| 30 | 171 (PDF 199) | (not quoted) | OUT (a) | modified equation or numerical viscosity |
| 31 | 171 (PDF 199) | (not quoted) | OUT (a) | property no claim kind states |
| 32 | 171 (PDF 199) | (not quoted) | OUT (a) | storage, cost or implementation |
| 33 | 171 (PDF 199) | (not quoted) | OUT (a) | report of computations |
| 34 | 171 (PDF 199) | (not quoted) | OUT (a) | report of computations |
| 35 | 171 (PDF 199) | (not quoted) | OUT (a) | no specific scheme or method |
| 36 | 171 (PDF 199) | (not quoted) | none | definition, notation or set-up |
| 37 | 171 (PDF 199) | (not quoted) TORO-05, section 5.2.1; kind it would use: `monotone_under_cfl` | IN, not in run set | TORO-05 |
| 38 | 172 (PDF 200) | (not quoted) | none | definition, notation or set-up |
| 39 | 172 (PDF 200) | (not quoted) | OUT (a) | motivation, remark or summary |
| 40 | 172 (PDF 200) | (not quoted) TORO-06, section 5.2.1; kind it would use: `godunov_order_barrier` | IN, not in run set | TORO-06 |

5.2.1: IN 6 (rows 5, 12, 20, 28, 37, 40); OUT (a) 21; OUT (b) 1 (row 27).

#### 5.3.2 Godunov's First-Order Upwind Method (printed 177-180, PDF 205-208)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 177 (PDF 205) | (not quoted) | OUT (a) | bibliographic or historical |
| 2 | 177 (PDF 205) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 3 | 177 (PDF 205) | "Godunov's first-order upwind method is a conservative method of the form (5.42), where the intercell numerical fluxes f_{i+1/2} are computed by using solutions of local Riemann problems." | IN, run set | TORO-07 (see `unsure`: partly a description of the method) |
| 4 | 177 (PDF 205) | (not quoted) | none | definition, notation or set-up |
| 5 | 177 (PDF 205) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 6 | 177 (PDF 205) | (not quoted) | none | announcement or transition |
| 7 | 177-178 (PDF 205-206) | (not quoted) | none | definition, notation or set-up |
| 8 | 178 (PDF 206) | (not quoted) | none | proof or derivation |
| 9 | 178 (PDF 206) | (not quoted) | none | definition, notation or set-up |
| 10 | 179 (PDF 207) | (not quoted) | none | proof or derivation |
| 11 | 179 (PDF 207) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 12 | 179 (PDF 207) | (not quoted) TORO-08, section 5.3.2; kind it would use: `conservative` | IN, not in run set | TORO-08 |
| 13 | 179 (PDF 207) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 14 | 179 (PDF 207) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 15 | 179-180 (PDF 207-208) | (not quoted) | none | proof or derivation |
| 16 | 180 (PDF 208) | (not quoted) | none | definition, notation or set-up |
| 17 | 180 (PDF 208) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 18 | 180 (PDF 208) | (not quoted) | OUT (a) | storage, cost or implementation |
| 19 | 180 (PDF 208) | (not quoted) | OUT (a) | identity, rewriting or a name |

5.3.2: IN 2 (rows 3, 12); OUT (a) 9; OUT (b) 0.

#### 5.3.3 Godunov's Method for Burgers's Equation (printed 181-184, PDF 209-212)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 181 (PDF 209) | (not quoted) | none | definition, notation or set-up |
| 2 | 181 (PDF 209) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 3 | 181 (PDF 209) | (not quoted) | none | no assertion |
| 4 | 181 (PDF 209) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 5 | 181-182 (PDF 209-210) | (not quoted) | none | definition, notation or set-up |
| 6 | 182 (PDF 210) | (not quoted) | none | definition, notation or set-up |
| 7 | 182 (PDF 210) | (not quoted) | OUT (a) | property no claim kind states |
| 8 | 182 (PDF 210) | (not quoted) | none | no assertion |
| 9 | 182 (PDF 210) | (not quoted) | none | definition, notation or set-up |
| 10 | 182 (PDF 210) | (not quoted) | OUT (a) | property no claim kind states |
| 11 | 182 (PDF 210) | (not quoted) | none | definition, notation or set-up |
| 12 | 182-183 (PDF 210-211) | (not quoted) | OUT (a) | property no claim kind states |
| 13 | 183 (PDF 211) | (not quoted) | none | no assertion |
| 14 | 183 (PDF 211) | (not quoted) | OUT (a) | no specific scheme or method |
| 15 | 183 (PDF 211) | (not quoted) | OUT (a) | motivation, remark or summary |
| 16 | 183 (PDF 211) | (not quoted) | OUT (a) | property no claim kind states |
| 17 | 183 (PDF 211) | (not quoted) | none | definition, notation or set-up |
| 18 | 183 (PDF 211) | (not quoted) | none | definition, notation or set-up |
| 19 | 183 (PDF 211) | (not quoted) | OUT (a) | no claim kind |
| 20 | 183 (PDF 211) | (not quoted) | OUT (a) | no specific scheme or method |
| 21 | 183-184 (PDF 211-212) | (not quoted) | none | definition, notation or set-up |
| 22 | 184 (PDF 212) | (not quoted) | none | no assertion |
| 23 | 184 (PDF 212) | (not quoted) | OUT (a) | storage, cost or implementation |
| 24 | 184 (PDF 212) | (not quoted) | none | no assertion |

5.3.3: IN 0; OUT (a) 11; OUT (b) 0.

#### 5.3.4 Conservative Form of Difference Schemes (printed 184-187, PDF 212-215)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 184 (PDF 212) | (not quoted) | OUT (a) | no specific scheme or method |
| 2 | 184 (PDF 212) | (not quoted) | none | no assertion |
| 3 | 184 (PDF 212) | (not quoted) | none | definition, notation or set-up |
| 4 | 184 (PDF 212) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 5 | 184 (PDF 212) | "Therefore, at least for the linear advection equation, one can recast the Lax-Friedrichs scheme in conservative form." | IN, run set | TORO-09 |
| 6 | 184 (PDF 212) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 7 | 184 (PDF 212) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 8 | 185 (PDF 213) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 9 | 185 (PDF 213) | (not quoted) | OUT (a) | property no claim kind states |
| 10 | 185 (PDF 213) | (not quoted) | none | definition, notation or set-up |
| 11 | 185 (PDF 213) | (not quoted) | OUT (a) | no claim kind |
| 12 | 185 (PDF 213) | (not quoted) | OUT (a) | report of computations |
| 13 | 185 (PDF 213) | (not quoted) | OUT (a) | no claim kind |
| 14 | 185 (PDF 213) | (not quoted) | OUT (a) | no claim kind |
| 15 | 185 (PDF 213) | (not quoted) | none | proof or derivation |
| 16 | 185 (PDF 213) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 17 | 186 (PDF 214) | (not quoted) | OUT (a) | no claim kind |
| 18 | 186 (PDF 214) | (not quoted) TORO-10, section 5.3.4; kind it would use: `conservative` | IN, not in run set | TORO-10 |
| 19 | 186 (PDF 214) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 20 | 186 (PDF 214) | (not quoted) | OUT (a) | no claim kind |
| 21 | 186 (PDF 214) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 22 | 186 (PDF 214) | (not quoted) | none | definition, notation or set-up |
| 23 | 186 (PDF 214) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 24 | 187 (PDF 215) | (not quoted) | OUT (a) | no claim kind |
| 25 | 187 (PDF 215) | (not quoted) TORO-11, section 5.3.4; kind it would use: `conservative` | IN, not in run set | TORO-11 |
| 26 | 187 (PDF 215) | (not quoted) | none | no assertion |
| 27 | 187 (PDF 215) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 28 | 187 (PDF 215) | (not quoted) | none | no assertion |
| 29 | 187 (PDF 215) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 30 | 187 (PDF 215) | (not quoted) | OUT (a) | identity, rewriting or a name |

5.3.4: IN 3 (rows 5, 18, 25); OUT (a) 20; OUT (b) 0.

#### 7.3.1 Review of the Lax-Friedrichs Scheme (printed 244-245, PDF 272-273)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 244 (PDF 272) | (not quoted) | none | definition, notation or set-up |
| 2 | 244-245 (PDF 272-273) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 3 | 245 (PDF 273) | (not quoted) | none | figure or table |
| 4 | 245 (PDF 273) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 5 | 245 (PDF 273) | (not quoted) | OUT (a) | motivation, remark or summary |

7.3.1: IN 0; OUT (a) 3; OUT (b) 0.

#### 10.2.1 The Godunov Flux (printed 317-318, PDF 345-346)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 317 (PDF 345) | (not quoted) | none | definition, notation or set-up |
| 2 | 317-318 (PDF 345-346) | (not quoted) | none | definition, notation or set-up |
| 3 | 318 (PDF 346) | (not quoted) | none | no assertion |
| 4 | 318 (PDF 346) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 5 | 318 (PDF 346) | (not quoted) | none | announcement or transition |

10.2.1: IN 0; OUT (a) 1; OUT (b) 0.

#### 11.1.1 The Exact Riemann Problem and the Godunov Flux (printed 346-347, PDF 374-375)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 346 (PDF 374) | (not quoted) | none | definition, notation or set-up |
| 2 | 346-347 (PDF 374-375) | (not quoted) | none | definition, notation or set-up |
| 3 | 347 (PDF 375) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 4 | 347 (PDF 375) | (not quoted) | none | no assertion |

11.1.1: IN 0; OUT (a) 1; OUT (b) 0.

#### 13.5.1 Monotone Schemes (printed 440-443, PDF 468-471)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 440 (PDF 468) | (not quoted) | none | definition, notation or set-up |
| 2 | 441 (PDF 469) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 3 | 441 (PDF 469) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 4 | 441 (PDF 469) | (not quoted) | OUT (a) | motivation, remark or summary |
| 5 | 441 (PDF 469) | (not quoted) | none | no assertion |
| 6 | 441 (PDF 469) | "Given the data set {u_i^n}, if the solution set {u_i^{n+1}} is obtained with a monotone method (13.63) then max_i{u_i^{n+1}} <= max_i{u_i^n}; min_i{u_i^{n+1}} >= min_i{u_i^n}. (13.66)" (Theorem 13.36) | IN, run set | TORO-12 |
| 7 | 441 (PDF 469) | (not quoted) | none | proof or derivation |
| 8 | 441 (PDF 469) | (not quoted) | OUT (a) | no specific scheme or method |
| 9 | 441 (PDF 469) | (not quoted) | OUT (a) | modified equation or numerical viscosity |
| 10 | 441 (PDF 469) | (not quoted) | OUT (a) | report of computations |
| 11 | 441 (PDF 469) | (not quoted) | IN, merged | merged into TORO-12 |
| 12 | 441 (PDF 469) | (not quoted) | none | proof or derivation |
| 13 | 441 (PDF 469) | (not quoted) | none | no assertion |
| 14 | 442 (PDF 470) | (not quoted) | OUT (a) | property no claim kind states |
| 15 | 442 (PDF 470) | (not quoted) | none | proof or derivation |
| 16 | 442 (PDF 470) | (not quoted) | none | definition, notation or set-up |
| 17 | 442 (PDF 470) | (not quoted) | IN, merged | merged into TORO-13 |
| 18 | 442 (PDF 470) | (not quoted) TORO-13, section 13.5.1; kind it would use: `monotone_under_cfl` | IN, not in run set | TORO-13 |
| 19 | 442-443 (PDF 470-471) | (not quoted) | OUT (b) | bound or condition not stated |
| 20 | 443 (PDF 471) | (not quoted) | none | no assertion |
| 21 | 443 (PDF 471) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 22 | 443 (PDF 471) | (not quoted) | none | proof or derivation |
| 23 | 443 (PDF 471) | (not quoted) TORO-14, section 13.5.1; kind it would use: `monotone_under_cfl` | IN, not in run set | TORO-14 |
| 24 | 443 (PDF 471) | (not quoted) TORO-15, section 13.5.1; kind it would use: `monotone_under_cfl` | IN, not in run set | TORO-15 |
| 25 | 443 (PDF 471) | (not quoted) TORO-16, section 13.5.1; kind it would use: `monotone_under_cfl` | IN, not in run set | TORO-16 |

13.5.1: IN 5 (rows 6, 18, 23, 24, 25; rows 11 and 17 merged, not counted); OUT (a) 8; OUT (b) 1 (row 19).

#### 13.5.3 Monotone Schemes and Godunov's Theorem (printed 447-448, PDF 475-476)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 447 (PDF 475) | (not quoted) | OUT (a) | report of computations |
| 2 | 447 (PDF 475) | (not quoted) | OUT (a) | report of computations |
| 3 | 447 (PDF 475) | (not quoted) | OUT (a) | report of computations |
| 4 | 447 (PDF 475) | (not quoted) | OUT (a) | report of computations |
| 5 | 447 (PDF 475) | (not quoted) | IN, merged | merged into TORO-17 |
| 6 | 447 (PDF 475) | (not quoted) | none | no assertion |
| 7 | 447 (PDF 475) | "There are no monotone, linear schemes (13.5) for (13.1) of second or higher order of accuracy." (Theorem 13.51) | IN, run set | TORO-17 |
| 8 | 447-448 (PDF 475-476) | (not quoted) | none | proof or derivation |
| 9 | 448 (PDF 476) | (not quoted) | OUT (a) | storage, cost or implementation |
| 10 | 448 (PDF 476) | (not quoted) | IN, merged | merged into row 7 |
| 11 | 448 (PDF 476) | (not quoted) | OUT (a) | no claim kind |

13.5.3: IN 1 (row 7); OUT (a) 6; OUT (b) 0.

#### 13.6 Total Variation Diminishing (TVD) Methods, text before 13.6.1 (printed 451-452, PDF 479-480)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 451 (PDF 479) | (not quoted) | OUT (a) | no claim kind |
| 2 | 451-452 (PDF 479-480) | (not quoted) | OUT (a) | no claim kind |
| 3 | 452 (PDF 480) | (not quoted) | OUT (a) | motivation, remark or summary |
| 4 | 452 (PDF 480) | (not quoted) | none | definition, notation or set-up |
| 5 | 452 (PDF 480) | (not quoted) | OUT (a) | convergence |
| 6 | 452 (PDF 480) | (not quoted) | none | definition, notation or set-up |

13.6 (before 13.6.1): IN 0; OUT (a) 4; OUT (b) 0.

#### 13.6.1 The Total Variation (printed 452-453, PDF 480-481)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 452 (PDF 480) | (not quoted) | none | definition, notation or set-up |
| 2 | 452 (PDF 480) | (not quoted) | OUT (a) | motivation, remark or summary |
| 3 | 452 (PDF 480) | (not quoted) | OUT (a) | motivation, remark or summary |
| 4 | 452 (PDF 480) | (not quoted) | none | definition, notation or set-up |
| 5 | 452 (PDF 480) | (not quoted) | OUT (a) | no claim kind |
| 6 | 452 (PDF 480) | (not quoted) | none | figure or table |
| 7 | 452 (PDF 480) | (not quoted) | OUT (a) | report of computations |
| 8 | 452 (PDF 480) | (not quoted) | OUT (a) | report of computations |
| 9 | 452 (PDF 480) | (not quoted) TORO-18, section 13.6.1; kind it would use: `tvd_under_cfl` | IN, not in run set | TORO-18 |
| 10 | 452-453 (PDF 480-481) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 11 | 453 (PDF 481) | (not quoted) | OUT (a) | motivation, remark or summary |

13.6.1: IN 1 (row 9); OUT (a) 7; OUT (b) 0.

#### 13.6.2 TVD and Monotonicity Preserving Schemes (printed 453-456, PDF 481-484)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 453 (PDF 481) | (not quoted) | none | definition, notation or set-up |
| 2 | 453 (PDF 481) | (not quoted) | OUT (a) | motivation, remark or summary |
| 3 | 453 (PDF 481) | (not quoted) | none | definition, notation or set-up |
| 4 | 453 (PDF 481) | (not quoted) | none | announcement or transition |
| 5 | 453 (PDF 481) | (not quoted) TORO-19, section 13.6.2; kind it would use: `tvd_monotone_class` | IN, not in run set | TORO-19 |
| 6 | 454 (PDF 482) | (not quoted) | none | proof or derivation |
| 7 | 454 (PDF 482) | (not quoted) | none | announcement or transition |
| 8 | 454 (PDF 482) | (not quoted) | OUT (a) | property no claim kind states |
| 9 | 454 (PDF 482) | (not quoted) | none | proof or derivation |
| 10 | 454 (PDF 482) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 11 | 454 (PDF 482) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 12 | 454 (PDF 482) | (not quoted) | OUT (a) | no claim kind |
| 13 | 455 (PDF 483) | (not quoted) | none | definition, notation or set-up |
| 14 | 455 (PDF 483) | (not quoted) TORO-20, section 13.6.2; kind it would use: `tvd_incremental_form` | IN, not in run set | TORO-20 |
| 15 | 455-456 (PDF 483-484) | (not quoted) | none | proof or derivation |
| 16 | 456 (PDF 484) | (not quoted) | OUT (a) | motivation, remark or summary |
| 17 | 456 (PDF 484) | (not quoted) | OUT (a) | no claim kind |
| 18 | 456 (PDF 484) | (not quoted) | OUT (a) | no specific scheme or method |

13.6.2: IN 2 (rows 5, 14); OUT (a) 8; OUT (b) 0.

#### Block totals

IN 20 (5.2.1: 6, 5.3.2: 2, 5.3.3: 0, 5.3.4: 3, 7.3.1: 0, 10.2.1: 0, 11.1.1: 0, 13.5.1: 5, 13.5.3: 1, 13.6 intro: 0,
13.6.1: 1, 13.6.2: 2); OUT (a) 99; OUT (b) 2 (5.2.1 row 27, 13.5.1 row 19). Merged IN rows (not counted): 13.5.1 rows 11,
17; 13.5.3 rows 5, 10.

### Toro 2009 (3rd ed.), sections 13.7.1-13.7.4, 13.8.1, 13.9.1, 13.9.2 (block toroB)

Source: E. F. Toro, *Riemann Solvers and Numerical Methods for Fluid Dynamics*, Springer, 3rd ed. 2009. PDF page =
printed page + 28 (printed 452 = PDF 480, checked on several pages). The scan's OCR text layer was not used: every
page was read as a page image (Read tool), and every quote below was checked by eye against the image. The text of
13.7 before 13.7.1 (p. 456) and of 13.8 before 13.8.1 (p. 480) is not in scope (the scope lists only the
sub-sections); it was read for context only.

Conventions read outside the sections (for readings only; locations only): (13.11); (13.73)-(13.74) (pp. 443-444,
PDF 471-472); Definition 13.53, Proposition 13.55, (13.84)-(13.85) (pp. 449-450, PDF 477-478); Definitions
13.59-13.60, Theorems 13.61 and 13.65 (pp. 453-456, PDF 481-484); (13.130)-(13.138), (13.157) and (13.166) (pp.
469-473, PDF 497-501).

#### 13.7.1 TVD Version of the WAF Method (printed pp. 456-464, PDF 484-492)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 456 (PDF 484) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 2 | 456 (PDF 484) | (not quoted) | none | motivation or remark |
| 3 | 457 (PDF 485) | (not quoted) | none | definition, notation or set-up |
| 4 | 457 (PDF 485) | (not quoted) | IN, merged | TORO-21, merged into TORO-02 |
| 5 | 457 (PDF 485) | (not quoted) | none | definition, notation or set-up |
| 6 | 457 (PDF 485) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 7 | 457-458 (PDF 485-486) | (not quoted) | none | proof or derivation |
| 8 | 458 (PDF 486) | (not quoted) | none | definition, notation or set-up |
| 9 | 458-459 (PDF 486-487) | (not quoted) | none | definition, notation or set-up |
| 10 | 460 (PDF 488) | (not quoted) | OUT (a) | motivation, remark or summary |
| 11 | 460 (PDF 488) | (not quoted) | OUT (a) | modified equation or numerical viscosity |
| 12 | 460 (PDF 488) | (not quoted) | OUT (a) | property no claim kind states |
| 13 | 460 (PDF 488) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 14 | 460 (PDF 488) | (not quoted) | OUT (b) | class or form no claim kind takes |
| 15 | 460 (PDF 488) | (not quoted) | OUT (a) | order of accuracy |
| 16 | 460-461 (PDF 488-489) | (not quoted) | none | definition, notation or set-up |
| 17 | 461 (PDF 489) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 18 | 461 (PDF 489) | (not quoted) | none | figure or table |
| 19 | 461 (PDF 489) | (not quoted) | OUT (a) | order of accuracy |
| 20 | 462 (PDF 490) | (not quoted) | none | definition, notation or set-up |
| 21 | 462 (PDF 490) | (not quoted) | OUT (a) | report of computations |
| 22 | 463 (PDF 491) | (not quoted) | OUT (a) | report of computations |
| 23 | 463 (PDF 491) | (not quoted) | OUT (a) | report of computations |
| 24 | 463 (PDF 491) | (not quoted) | OUT (a) | report of computations |
| 25 | 463 (PDF 491) | (not quoted) | none | no assertion |
| 26 | 463 (PDF 491) | (not quoted) | OUT (a) | report of computations |
| 27 | 463 (PDF 491) | (not quoted) | OUT (a) | report of computations |
| 28 | 463 (PDF 491) | (not quoted) | none | figure or table |
| 29 | 463 (PDF 491) | (not quoted) | OUT (a) | report of computations |
| 30 | 463 (PDF 491) | (not quoted) | OUT (a) | motivation, remark or summary |
| 31 | 463 (PDF 491) | (not quoted) | OUT (a) | report of computations |
| 32 | 463 (PDF 491) | (not quoted) | OUT (a) | modified equation or numerical viscosity |
| 33 | 463-464 (PDF 491-492) | (not quoted) | OUT (a) | report of computations |
| 34 | 464 (PDF 492) | (not quoted) | none | bibliographic or historical |
| 35 | 465-468 (PDF 493-496) | (not quoted) | none | figure or table |

13.7.1: **IN 1 (row 4), OUT (a) 20 (rows 1, 6, 10, 11, 12, 13, 15, 17, 19, 21, 22, 23, 24, 26, 27, 29, 30, 31, 32, 33), OUT (b) 1 (row 14).**

#### 13.7.2 The General Flux-Limiter Approach (printed pp. 464, 469, PDF 492, 497)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 464 (PDF 492) | (not quoted) | OUT (a) | bibliographic or historical |
| 2 | 464 (PDF 492) | (not quoted) | none | definition, notation or set-up |
| 3 | 464 (PDF 492) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 4 | 464 (PDF 492) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 5 | 464, 469 (PDF 492, 497) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 6 | 469 (PDF 497) | (not quoted) | none | proof or derivation |
| 7 | 469 (PDF 497) | (not quoted) | none | announcement or transition |

13.7.2: **IN 0, OUT (a) 4, OUT (b) 0.**

#### 13.7.3 TVD Upwind Flux Limiter Schemes (printed pp. 469-474, PDF 497-502)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 469 (PDF 497) | (not quoted) | none | definition, notation or set-up |
| 2 | 469 (PDF 497) | (not quoted) | none | proof or derivation |
| 3 | 469-470 (PDF 497-498) | (not quoted) | none | proof or derivation |
| 4 | 470-471 (PDF 498-499) | (not quoted) | none | proof or derivation |
| 5 | 471 (PDF 499) | (not quoted) | OUT (b) | class or form no claim kind takes |
| 6 | 471 (PDF 499) | (not quoted) | none | definition, notation or set-up |
| 7 | 471 (PDF 499) | (not quoted) | OUT (a) | property no claim kind states |
| 8 | 471 (PDF 499) | (not quoted) | OUT (a) | property no claim kind states |
| 9 | 472 (PDF 500) | (not quoted) | none | figure or table |
| 10 | 472 (PDF 500) | (not quoted) TORO-22, section 13.7.3; kind it would use: `tvd_limiter_class` | IN, not in run set | TORO-22 |
| 11 | 472 (PDF 500) | (not quoted) | IN, merged | merged into TORO-22 |
| 12 | 472-473 (PDF 500-501) | (not quoted) | none | definition, notation or set-up |
| 13 | 473 (PDF 501) | (not quoted) TORO-23, section 13.7.3; kind it would use: `tvd_limiter_class` | IN, not in run set | TORO-23 |
| 14 | 473 (PDF 501) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 15 | 474 (PDF 502) | (not quoted) | IN, merged | merged into TORO-23 |

13.7.3: **IN 2 (rows 10, 13; rows 11, 15 merged, no extra claim), OUT (a) 3 (rows 7, 8, 14), OUT (b) 1 (row 5).**

#### 13.7.4 TVD Centred Flux Limiter Schemes (printed pp. 474-480, PDF 502-508)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 474 (PDF 502) | (not quoted) | none | definition, notation or set-up |
| 2 | 474 (PDF 502) | (not quoted) | none | announcement or transition |
| 3 | 474 (PDF 502) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 4 | 474 (PDF 502) | (not quoted) | none | definition, notation or set-up |
| 5 | 475 (PDF 503) | (not quoted) | OUT (b) | bound or condition not stated |
| 6 | 475 (PDF 503) | (not quoted) | none | proof or derivation |
| 7 | 475-476 (PDF 503-504) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 8 | 476 (PDF 504) | (not quoted) | none | announcement or transition |
| 9 | 476 (PDF 504) | (not quoted) | OUT (b) | class defined by order conditions |
| 10 | 476 (PDF 504) | (not quoted) | none | figure or table |
| 11 | 477 (PDF 505) | (not quoted) | none | definition, notation or set-up |
| 12 | 477 (PDF 505) | (not quoted) | none | proof or derivation |
| 13 | 477 (PDF 505) | (not quoted) | OUT (a) | property no claim kind states |
| 14 | 478 (PDF 506) | (not quoted) | none | no assertion |
| 15 | 478 (PDF 506) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 16 | 478 (PDF 506) | (not quoted) | OUT (a) | property no claim kind states |
| 17 | 478 (PDF 506) | (not quoted) | none | proof or derivation |
| 18 | 478 (PDF 506) | (not quoted) | OUT (a) | property no claim kind states |
| 19 | 478-479 (PDF 506-507) | (not quoted) | OUT (b) | class or form no claim kind takes |
| 20 | 479 (PDF 507) | (not quoted) | none | figure or table |
| 21 | 479 (PDF 507) | (not quoted) | OUT (a) | property no claim kind states |
| 22 | 479 (PDF 507) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 23 | 479 (PDF 507) | (not quoted) | OUT (a) | property no claim kind states |
| 24 | 479-480 (PDF 507-508) | (not quoted) | none | motivation or remark |
| 25 | 480 (PDF 508) | (not quoted) | OUT (a) | identity, rewriting or a name |

13.7.4: **IN 0, OUT (a) 10 (rows 3, 7, 13, 15, 16, 18, 21, 22, 23, 25), OUT (b) 3 (rows 5, 9, 19).**

#### 13.8.1 TVD Conditions (printed pp. 480-481, PDF 508-509)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 480 (PDF 508) | (not quoted) | OUT (a) | property no claim kind states |
| 2 | 480 (PDF 508) | (not quoted) | none | announcement or transition |
| 3 | 481 (PDF 509) | (not quoted) | OUT (b) | class or form no claim kind takes |
| 4 | 481 (PDF 509) | (not quoted) | OUT (b) | same reason as row 3 |
| 5 | 481 (PDF 509) | (not quoted) | none | proof or derivation |

13.8.1: **IN 0, OUT (a) 1, OUT (b) 2.**

#### 13.9.1 TVD Schemes in the Presence of Source Terms (printed p. 486, PDF 514)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 486 (PDF 514) | (not quoted) | none | definition, notation or set-up |
| 2 | 486 (PDF 514) | (not quoted) | OUT (a) | no specific scheme or method |
| 3 | 486 (PDF 514) | (not quoted) | none | bibliographic or historical |
| 4 | 486 (PDF 514) | (not quoted) | OUT (a) | motivation, remark or summary |
| 5 | 486 (PDF 514) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 6 | 486 (PDF 514) | (not quoted) | none | bibliographic or historical |

13.9.1: **IN 0, OUT (a) 3, OUT (b) 0.**

#### 13.9.2 TVD Schemes in the Presence of Diffusion Terms (printed pp. 486-487, PDF 514-515)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 486-487 (PDF 514-515) | (not quoted) | none | definition, notation or set-up |
| 2 | 487 (PDF 515) | (not quoted) | OUT (a) | report of computations |
| 3 | 487 (PDF 515) | (not quoted) | OUT (a) | modified equation or numerical viscosity |
| 4 | 487 (PDF 515) | (not quoted) | OUT (a) | property no claim kind states |
| 5 | 487 (PDF 515) | (not quoted) | none | no assertion |
| 6 | 487 (PDF 515) | (not quoted) | OUT (a) | no specific scheme or method |
| 7 | 487 (PDF 515) | (not quoted) | OUT (b) | scheme or method not given |
| 8 | 487 (PDF 515) | (not quoted) | OUT (b) | same reason as row 7 |
| 9 | 487 (PDF 515) | (not quoted) | OUT (b) | scheme or method not given |
| 10 | 487 (PDF 515) | (not quoted) | none | bibliographic or historical |

13.9.2: **IN 0, OUT (a) 4 (rows 2, 3, 4, 6), OUT (b) 3 (rows 7, 8, 9).**

#### Totals, block toroB

IN 3 (13.7.1: 1; 13.7.3: 2), plus 2 "IN, merged" captions (no extra claim). OUT (a) 45 (20 + 4 + 3 + 10 + 1 + 3 + 4),
OUT (b) 10 (1 + 0 + 1 + 3 + 2 + 0 + 3). Rows marked none are not counted.

IN in page order (for the run-set rule, section order): 13.7.1 row 4 (TORO-21, p. 457); 13.7.3 row 10 (TORO-22,
p. 472); 13.7.3 row 13 (TORO-23, p. 473).

Two observations on rows outside the run set (13.7.4 row 5, 13.8.1 row 4) were recorded here while collecting; like
those of ADDENDUM_1B_FV.md section 5.5 they are kept privately (CORRECTIONS.md).

## Hesthaven 2018

### Hesthaven 2018, *Numerical Methods for Conservation Laws: From Analysis to Algorithms* (SIAM), sections 4.1, 4.2, 6.1, 6.2.2

Read as page images (Read tool). Printed -> PDF page: chapter 4 PDF = printed + 9 (p. 71 = PDF 80); chapter 5 PDF = printed + 8
(p. 102 = PDF 110, conventions only); chapter 6 PDF = printed + 7 (p. 123 = PDF 130). Conventions read outside the sections:
Ex. 4.1 (pp. 69-70, PDF 78-79), Ex. 5.9 and Theorem 5.10 (pp. 102-103, PDF 110-111). Burgers' equation in this book is
u_t + (u^2)_x = 0, i.e. f(u) = u^2 (Ex. 4.4, p. 74; Ex. 4.6, p. 79).

#### 4.1 Conservation and conservation form (printed pp. 71-74, PDF 80-83)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 71 (PDF 80) | (not quoted) | none | definition, notation or set-up |
| 2 | 71 (PDF 80) | (not quoted) | none | announcement or transition |
| 3 | 71 (PDF 80) | (not quoted) | OUT (a) | motivation, remark or summary |
| 4 | 71 (PDF 80) | (not quoted) | none | definition, notation or set-up |
| 5 | 71 (PDF 80) | (not quoted) | none | definition, notation or set-up |
| 6 | 71 (PDF 80) | (not quoted) | OUT (a) | no specific scheme or method |
| 7 | 71 (PDF 80) | (not quoted) | none | announcement or transition |
| 8 | 71 (PDF 80) | Theorem 4.2: "A scheme in conservation form with a consistent flux is conservative at the discrete level." | IN, run set | HES-01 |
| 9 | 71-72 (PDF 80-81) | (not quoted) | none | proof or derivation |
| 10 | 72 (PDF 81) | (not quoted) HES-02, section 4.1; kind it would use: `correct_shock_speed` | IN, not in run set | HES-02 |
| 11 | 72 (PDF 81) | (not quoted) | none | announcement or transition |
| 12 | 72 (PDF 81) | (not quoted) HES-03, section 4.1; kind it would use: `limit_is_weak_solution` | IN, not in run set | HES-03 |
| 13 | 72-74 (PDF 81-83) | (not quoted) | none | proof or derivation |
| 14 | 74 (PDF 83) | (not quoted) | OUT (b) | bound or condition not stated |

Section 4.1: IN 3 (rows 8, 10, 12); OUT (a) 2 (rows 3, 6); OUT (b) 1 (row 14).

#### 4.2 Monotonicity and entropy conditions (printed pp. 74-86, PDF 83-95)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 74 (PDF 83) | (not quoted) | none | announcement or transition |
| 2 | 74 (PDF 83) | (not quoted) | none | definition, notation or set-up |
| 3 | 74 (PDF 83) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 4 | 74 (PDF 83) | (not quoted) | none | definition, notation or set-up |
| 5 | 74 (PDF 83) | (not quoted) | none | definition, notation or set-up |
| 6 | 74 (PDF 83) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 7 | 74 (PDF 83) | (not quoted) | none | definition, notation or set-up |
| 8 | 74 (PDF 83) | "For now it suffices to note that both fluxes are consistent and, for small jumps, they appear very similar." | IN, run set | HES-04 ("very similar" not a kind) |
| 9 | 75 (PDF 84) | (not quoted) | OUT (a) | report of computations |
| 10 | 75 (PDF 84) | (not quoted) | none | figure or table |
| 11 | 75 (PDF 84) | (not quoted) HES-05, section 4.2; kind it would use: `correct_shock_speed` | IN, not in run set | HES-05 |
| 12 | 75 (PDF 84) | (not quoted) | OUT (a) | report of computations |
| 13 | 75 (PDF 84) | (not quoted) | OUT (a) | report of computations |
| 14 | 75 (PDF 84) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 15 | 75 (PDF 84) | (not quoted) | none | definition, notation or set-up |
| 16 | 75 (PDF 84) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 17 | 75 (PDF 84) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 18 | 75 (PDF 84) | (not quoted) | none | definition, notation or set-up |
| 19 | 75 (PDF 84) | (not quoted) | OUT (a) | motivation, remark or summary |
| 20 | 75 (PDF 84) | (not quoted) | OUT (a) | report of computations |
| 21 | 75 (PDF 84) | (not quoted) HES-06, section 4.2; kind it would use: `selects_entropy_solution` | IN, not in run set | HES-06 |
| 22 | 75-76 (PDF 84-85) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 23 | 76 (PDF 85) | (not quoted) | OUT (a) | property no claim kind states |
| 24 | 76 (PDF 85) | (not quoted) | none | definition, notation or set-up |
| 25 | 76 (PDF 85) | (not quoted) | OUT (a) | report of computations |
| 26 | 76 (PDF 85) | (not quoted) | OUT (a) | report of computations |
| 27 | 76 (PDF 85) | (not quoted) | OUT (a) | no specific scheme or method |
| 28 | 76 (PDF 85) | (not quoted) | OUT (a) | property no claim kind states |
| 29 | 76 (PDF 85) | (not quoted) | OUT (a) | no specific scheme or method |
| 30 | 76 (PDF 85) | (not quoted) | none | definition, notation or set-up |
| 31 | 77 (PDF 86) | (not quoted) | none | proof or derivation |
| 32 | 77 (PDF 86) | (not quoted) | OUT (a) | property no claim kind states |
| 33 | 77 (PDF 86) | (not quoted) | OUT (a) | no specific scheme or method |
| 34 | 77 (PDF 86) | (not quoted) | none | announcement or transition |
| 35 | 77 (PDF 86) | (not quoted) HES-07, section 4.2; kind it would use: `tvd_monotone_class, local_max_principle_monotone_class` | IN, not in run set | HES-07 |
| 36 | 77-78 (PDF 86-87) | (not quoted) | none | proof or derivation |
| 37 | 78 (PDF 87) | (not quoted) | OUT (a) | motivation, remark or summary |
| 38 | 78 (PDF 87) | (not quoted) | none | definition, notation or set-up |
| 39 | 79 (PDF 88) | (not quoted) | IN, merged | merged into HES-04 |
| 40 | 79 (PDF 88) | (not quoted) HES-08, section 4.2; kind it would use: `monotone_under_cfl` | IN, not in run set | HES-08 |
| 41 | 79 (PDF 88) | (not quoted) | none | no assertion |
| 42 | 79 (PDF 88) | (not quoted) | IN, merged | merged into HES-04 |
| 43 | 79 (PDF 88) | (not quoted) | none | proof or derivation |
| 44 | 79 (PDF 88) | (not quoted) HES-09, section 4.2; kind it would use: `monotone_under_cfl` | IN, not in run set | HES-09 |
| 45 | 79 (PDF 88) | (not quoted) | OUT (a) | report of computations |
| 46 | 79 (PDF 88) | (not quoted) | none | proof or derivation |
| 47 | 79 (PDF 88) | (not quoted) HES-10, section 4.2; kind it would use: `monotone_under_cfl` | IN, not in run set | HES-10 |
| 48 | 79 (PDF 88) | (not quoted) | none | announcement or transition |
| 49 | 79 (PDF 88) | (not quoted) HES-11, section 4.2; kind it would use: `selects_entropy_solution` | IN, not in run set | HES-11 |
| 50 | 80 (PDF 89) | (not quoted) | none | proof or derivation |
| 51 | 80 (PDF 89) | (not quoted) | OUT (a) | motivation, remark or summary |
| 52 | 80-81 (PDF 89-90) | (not quoted) | none | definition, notation or set-up |
| 53 | 81 (PDF 90) | (not quoted) | OUT (a) | property no claim kind states |
| 54 | 81 (PDF 90) | (not quoted) | none | proof or derivation |
| 55 | 81 (PDF 90) | (not quoted) | IN, merged | merged into HES-07 |
| 56 | 81 (PDF 90) | (not quoted) | OUT (a) | property no claim kind states |
| 57 | 81 (PDF 90) | (not quoted) | none | definition, notation or set-up |
| 58 | 81 (PDF 90) | (not quoted) | OUT (a) | motivation, remark or summary |
| 59 | 81 (PDF 90) | (not quoted) | none | definition, notation or set-up |
| 60 | 81 (PDF 90) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 61 | 81 (PDF 90) | (not quoted) | none | no assertion |
| 62 | 81-82 (PDF 90-91) | (not quoted) HES-12, section 4.2; kind it would use: `monotone_under_cfl` | IN, not in run set | HES-12 |
| 63 | 82 (PDF 91) | (not quoted) | OUT (a) | motivation, remark or summary |
| 64 | 82 (PDF 91) | (not quoted) HES-13, section 4.2; kind it would use: `monotone_under_cfl` | IN, not in run set | HES-13 |
| 65 | 82 (PDF 91) | (not quoted) | none | announcement or transition |
| 66 | 82 (PDF 91) | (not quoted) | OUT (a) | property no claim kind states |
| 67 | 82 (PDF 91) | (not quoted) | none | proof or derivation |
| 68 | 82 (PDF 91) | (not quoted) | none | announcement or transition |
| 69 | 82 (PDF 91) | (not quoted) HES-14, section 4.2; kind it would use: `godunov_order_barrier` | IN, not in run set | HES-14 |
| 70 | 83-84 (PDF 92-93) | (not quoted) | none | proof or derivation |
| 71 | 84 (PDF 93) | (not quoted) | OUT (a) | motivation, remark or summary |
| 72 | 84 (PDF 93) | (not quoted) | none | announcement or transition |
| 73 | 84 (PDF 93) | (not quoted) HES-15, section 4.2; kind it would use: `godunov_order_barrier` | IN, not in run set | HES-15 |
| 74 | 84-86 (PDF 93-95) | (not quoted) | none | proof or derivation |
| 75 | 86 (PDF 95) | (not quoted) | OUT (a) | motivation, remark or summary |
| 76 | 86 (PDF 95) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 77 | 86 (PDF 95) | (not quoted) | OUT (a) | motivation, remark or summary |

Section 4.2: IN 12 (rows 8, 11, 21, 35, 40, 44, 47, 49, 62, 64, 69, 73), plus 3 "IN, merged" rows (39, 42, 55) that add no
claim; OUT (a) 32 (rows 3, 6, 9, 12, 13, 14, 16, 17, 19, 20, 22, 23, 25, 26, 27, 28, 29, 32, 33, 37, 45, 51, 53, 56, 58, 60,
63, 66, 71, 75, 76, 77); OUT (b) 0.

#### 6.1 Godunov's method (printed pp. 123-128, PDF 130-135)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 123 (PDF 130) | (not quoted) | none | definition, notation or set-up |
| 2 | 124 (PDF 131) | (not quoted) | none | figure or table |
| 3 | 124 (PDF 131) | (not quoted) | OUT (b) | scheme or method not given |
| 4 | 124 (PDF 131) | (not quoted) | OUT (a) | property no claim kind states |
| 5 | 124 (PDF 131) | (not quoted) | none | definition, notation or set-up |
| 6 | 124 (PDF 131) | (not quoted) | none | no assertion |
| 7 | 124 (PDF 131) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 8 | 124 (PDF 131) | (not quoted) | none | no assertion |
| 9 | 124 (PDF 131) | (not quoted) | OUT (a) | motivation, remark or summary |
| 10 | 124-125 (PDF 131-132) | (not quoted) | none | definition, notation or set-up |
| 11 | 125 (PDF 132) | (not quoted) | none | definition, notation or set-up |
| 12 | 125 (PDF 132) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 13 | 125 (PDF 132) | (not quoted) | none | no assertion |
| 14 | 125 (PDF 132) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 15 | 125 (PDF 132) | "As we discussed in Ex. 5.9, the simple scheme in (6.2) does not guarantee that the correct entropy solution is computed in the presence of a sonic point." | IN, run set | HES-16 |
| 16 | 125 (PDF 132) | (not quoted) | none | definition, notation or set-up |
| 17 | 125 (PDF 132) | (not quoted) | none | definition, notation or set-up |
| 18 | 125-126 (PDF 132-133) | (not quoted) | none | proof or derivation |
| 19 | 126 (PDF 133) | (not quoted) HES-17, section 6.1; kind it would use: `selects_entropy_solution` | IN, not in run set | HES-17 |
| 20 | 126 (PDF 133) | (not quoted) | none | proof or derivation |
| 21 | 126 (PDF 133) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 22 | 126 (PDF 133) | (not quoted) HES-18, section 6.1; kind it would use: `monotone_under_cfl` | IN, not in run set | HES-18 |
| 23 | 126 (PDF 133) | (not quoted) | OUT (a) | property no claim kind states |
| 24 | 126 (PDF 133) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 25 | 126-127 (PDF 133-134) | (not quoted) | none | proof or derivation |
| 26 | 127 (PDF 134) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 27 | 127 (PDF 134) | (not quoted) | none | proof or derivation |
| 28 | 127 (PDF 134) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 29 | 127 (PDF 134) | (not quoted) | none | definition, notation or set-up |
| 30 | 127 (PDF 134) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 31 | 127 (PDF 134) | (not quoted) | none | proof or derivation |
| 32 | 127-128 (PDF 134-135) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 33 | 128 (PDF 135) | (not quoted) | OUT (a) | no specific scheme or method |
| 34 | 128 (PDF 135) | (not quoted) | OUT (a) | convergence |

Section 6.1: IN 3 (rows 15, 19, 22); OUT (a) 14 (rows 4, 7, 9, 12, 14, 21, 23, 24, 26, 28, 30, 32, 33, 34); OUT (b) 1 (row 3).

#### 6.2.2 Engquist-Osher fluxes (printed pp. 134-135, PDF 141-142)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 134 (PDF 141) | (not quoted) | none | definition, notation or set-up |
| 2 | 134 (PDF 141) | (not quoted) | none | definition, notation or set-up |
| 3 | 134 (PDF 141) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 4 | 134 (PDF 141) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 5 | 134 (PDF 141) | "It is easy to show that this flux is monotone." | IN, run set | HES-19 |
| 6 | 134 (PDF 141) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 7 | 134-135 (PDF 141-142) | (not quoted) | none | proof or derivation |
| 8 | 135 (PDF 142) | (not quoted) HES-20, section 6.2.2; kind it would use: `consistent, selects_entropy_solution` | IN, not in run set | HES-20 |
| 9 | 135 (PDF 142) | (not quoted) | OUT (a) | systems or several dimensions |
| 10 | 135 (PDF 142) | (not quoted) | OUT (a) | systems or several dimensions |
| 11 | 135 (PDF 142) | (not quoted) | OUT (a) | systems or several dimensions |
| 12 | 135 (PDF 142) | (not quoted) | OUT (a) | systems or several dimensions |
| 13 | 135 (PDF 142) | (not quoted) | OUT (a) | bibliographic or historical |

Section 6.2.2: IN 2 (rows 5, 8); OUT (a) 8 (rows 3, 4, 6, 9, 10, 11, 12, 13); OUT (b) 0.

#### Totals (block hesA)

IN 20 (4.1: 3, 4.2: 12, 6.1: 3, 6.2.2: 2), plus 3 "IN, merged" rows; OUT (a) 56; OUT (b) 2.

#### Transcription choices for the specs (none of them is an IN sentence)

- Chapter 6 CFL convention: abs(a) k/h <= 1 (c = 1), from p. 124 (PDF 131).
- Godunov flux, sonic case (p. 126, PDF 133): for f = u^2 the sonic value is 0.
- Engquist-Osher flux (HES-19): transcribed from (6.9) (p. 134, PDF 141) as F = f+(u_l) + f-(u_r).

Three notes on how these pages are printed were recorded here while collecting; they are kept privately with the
observations of ADDENDUM_1B_FV.md section 5.5 (CORRECTIONS.md).

### Hesthaven 2018 (J. S. Hesthaven, Numerical Methods for Conservation Laws: From Analysis to Algorithms, SIAM 2018), block hesB

Read as page images (Read tool) on 2026-12-12. PDF page = printed page + 4 for the body (printed 174 = PDF 178;
contents page vii = PDF 6). Run-set rows are verbatim up to formula typesetting (plain text).
Notation of the book used below: Delta+ U_j = U_j+1 - U_j, Delta- U_j = U_j - U_j-1, lambda = k/h, a ^ b = min(a, b),
a^+ = max(a, 0) (both from the proof of Theorem 4.5, p. 78). "Burgers' equation" in chapters 8 and 10 is
u_t + (u^2)_x = 0 (f = u^2, p. 184, 191; except p. 245, which says f(u) = u^2/2).

#### 8.2.1 Total variation stability (printed pp. 174-184, PDF 178-188)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 174 (PDF 178) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 2 | 174 (PDF 178) | (not quoted) | none | definition, notation or set-up |
| 3 | 174 (PDF 178) | (not quoted) | OUT (a) | property no claim kind states |
| 4 | 174-175 (PDF 178-179) | (not quoted) | none | proof or derivation |
| 5 | 175 (PDF 179) | (not quoted) | OUT (a) | convergence |
| 6 | 175 (PDF 179) | (not quoted) | OUT (a) | convergence |
| 7 | 175 (PDF 179) | (not quoted) | IN, merged | HES-21, merged into HES-07 |
| 8 | 175 (PDF 179) | (not quoted) | OUT (a) | property no claim kind states |
| 9 | 175 (PDF 179) | (not quoted) | OUT (a) | property no claim kind states |
| 10 | 175 (PDF 179) | (not quoted) | IN, merged | HES-22, merged into HES-14 |
| 11 | 175 (PDF 179) | (not quoted) | OUT (a) | no specific scheme or method |
| 12 | 175 (PDF 179) | (not quoted) | none | announcement or transition |
| 13 | 175 (PDF 179) | Theorem 8.4 (incremental form U_j^{n+1} = U_j - C_{j-1/2} Delta- U_j + D_{j+1/2} Delta+ U_j; C_{j+1/2} >= 0, D_{j+1/2} >= 0, C_{j+1/2} + D_{j+1/2} <= 1 gives TVD) | IN, run set | HES-23 |
| 14 | 175-176 (PDF 179-180) | (not quoted) | none | proof or derivation |
| 15 | 176 (PDF 180) | (not quoted) | OUT (a) | no specific scheme or method |
| 16 | 176 (PDF 180) | (not quoted) | none | definition, notation or set-up |
| 17 | 176 (PDF 180) | (not quoted) | OUT (b) | bound or condition not stated |
| 18 | 176 (PDF 180) | (not quoted) | none | definition, notation or set-up |
| 19 | 177 (PDF 181) | (not quoted) | none | definition, notation or set-up |
| 20 | 177 (PDF 181) | (not quoted) | OUT (a) | property no claim kind states |
| 21 | 177 (PDF 181) | (not quoted) | OUT (a) | no specific scheme or method |
| 22 | 177 (PDF 181) | (not quoted) | none | definition, notation or set-up |
| 23 | 177 (PDF 181) | (not quoted) HES-24, section 8.2.1; kind it would use: `entropy_stable_tadmor` | IN, not in run set | HES-24 |
| 24 | 177-178 (PDF 181-182) | (not quoted) | IN, merged | merged into HES-24 |
| 25 | 178 (PDF 182) | (not quoted) | OUT (a) | property no claim kind states |
| 26 | 178 (PDF 182) | (not quoted) | none | proof or derivation |
| 27 | 178 (PDF 182) | (not quoted) | OUT (a) | no specific scheme or method |
| 28 | 178 (PDF 182) | (not quoted) | OUT (a) | order of accuracy |
| 29 | 178 (PDF 182) | (not quoted) | none | definition, notation or set-up |
| 30 | 178 (PDF 182) | (not quoted) HES-25, section 8.2.1; kind it would use: `monotone_under_cfl` | IN, not in run set | HES-25 |
| 31 | 178 (PDF 182) | (not quoted) HES-26, section 8.2.1; kind it would use: `monotone_under_cfl` | IN, not in run set | HES-26 |
| 32 | 178 (PDF 182) | (not quoted) | OUT (a) | modified equation or numerical viscosity |
| 33 | 178 (PDF 182) | (not quoted) | none | proof or derivation |
| 34 | 178 (PDF 182) | (not quoted) | OUT (a) | order of accuracy |
| 35 | 178 (PDF 182) | (not quoted) | OUT (a) | order of accuracy |
| 36 | 178 (PDF 182) | (not quoted) HES-27, section 8.2.1; kind it would use: `tvd_incremental_form` | IN, not in run set | HES-27 |
| 37 | 178 (PDF 182) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 38 | 179 (PDF 183) | (not quoted) | none | definition, notation or set-up |
| 39 | 179 (PDF 183) | (not quoted) HES-28, section 8.2.1; kind it would use: `tvd_limiter_class` | IN, not in run set | HES-28 |
| 40 | 179 (PDF 183) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 41 | 179 (PDF 183) | (not quoted) HES-29, section 8.2.1; kind it would use: `tvd_limiter_class` | IN, not in run set | HES-29 |
| 42 | 179 (PDF 183) | (not quoted) | none | definition, notation or set-up |
| 43 | 179 (PDF 183) | (not quoted) | none | announcement or transition |
| 44 | 180 (PDF 184) | (not quoted) | OUT (a) | order of accuracy |
| 45 | 180 (PDF 184) | (not quoted) | none | proof or derivation |
| 46 | 180 (PDF 184) | (not quoted) | OUT (a) | order of accuracy |
| 47 | 180 (PDF 184) | (not quoted) | none | announcement or transition |
| 48 | 180 (PDF 184) | (not quoted) | OUT (a) | order of accuracy |
| 49 | 180-181 (PDF 184-185) | (not quoted) | none | proof or derivation |
| 50 | 181 (PDF 185) | (not quoted) | OUT (a) | order of accuracy |
| 51 | 181 (PDF 185) | (not quoted) | OUT (a) | no specific scheme or method |
| 52 | 181 (PDF 185) | (not quoted) | OUT (a) | order of accuracy |
| 53 | 181 (PDF 185) | (not quoted) | none | bibliographic or historical |
| 54 | 181 (PDF 185) | (not quoted) | OUT (a) | order of accuracy |
| 55 | 181 (PDF 185) | (not quoted) | OUT (a) | report of computations |
| 56 | 181 (PDF 185) | (not quoted) | OUT (a) | property no claim kind states |
| 57 | 181 (PDF 185) | (not quoted) | OUT (a) | order of accuracy |
| 58 | 181 (PDF 185) | (not quoted) | OUT (a) | convergence |
| 59 | 181-182 (PDF 185-186) | (not quoted) | none | definition, notation or set-up |
| 60 | 182 (PDF 186) | (not quoted) | OUT (a) | order of accuracy |
| 61 | 182 (PDF 186) | (not quoted) | none | proof or derivation |
| 62 | 183 (PDF 187) | (not quoted) | OUT (a) | property no claim kind states |
| 63 | 183 (PDF 187) | (not quoted) | OUT (a) | order of accuracy |
| 64 | 183 (PDF 187) | (not quoted) | OUT (a) | no specific scheme or method |
| 65 | 183 (PDF 187) | (not quoted) | none | definition, notation or set-up |
| 66 | 183 (PDF 187) | (not quoted) | OUT (a) | motivation, remark or summary |
| 67 | 183 (PDF 187) | (not quoted) HES-30, section 8.2.1; kind it would use: `tvd_incremental_form` | IN, not in run set | HES-30 |
| 68 | 183 (PDF 187) | (not quoted) | none | definition, notation or set-up |
| 69 | 184 (PDF 188) | (not quoted) HES-31, section 8.2.1; kind it would use: `tvd_under_cfl` | IN, not in run set | HES-31 |
| 70 | 184 (PDF 188) | (not quoted) | none | definition, notation or set-up |
| 71 | 184 (PDF 188) | (not quoted) HES-32, section 8.2.1; kind it would use: `selects_entropy_solution` | IN, not in run set | HES-32 |
| 72 | 184 (PDF 188) | (not quoted) HES-33, section 8.2.1; kind it would use: `entropy_stable_tadmor` | IN, not in run set | HES-33 |
| 73 | 184 (PDF 188) | (not quoted) | none | proof or derivation |
| 74 | 184 (PDF 188) | (not quoted) HES-34, section 8.2.1; kind it would use: `selects_entropy_solution` | IN, not in run set | HES-34 |
| 75 | 184 (PDF 188) | (not quoted) HES-35, section 8.2.1; kind it would use: `tvd_under_cfl` | IN, not in run set | HES-35 |

8.2.1 counts: IN 15 (rows 7, 10, 13, 23, 30, 31, 36, 39, 41, 67, 69, 71, 72, 74, 75), plus 1 IN, merged (row 24, adds no
claim); OUT (a) 34; OUT (b) 1 (row 17).

#### 8.2.2 Entropy stability (printed pp. 184-198, PDF 188-202)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 184 (PDF 188) | (not quoted) | OUT (a) | no specific scheme or method |
| 2 | 184 (PDF 188) | (not quoted) | none | definition, notation or set-up |
| 3 | 184-185 (PDF 188-189) | (not quoted) | none | definition, notation or set-up |
| 4 | 185 (PDF 189) | (not quoted) | none | proof or derivation |
| 5 | 185 (PDF 189) | (not quoted) | OUT (b) | class or form no claim kind takes |
| 6 | 185 (PDF 189) | (not quoted) | OUT (a) | no specific scheme or method |
| 7 | 185 (PDF 189) | (not quoted) | OUT (b) | class or form no claim kind takes |
| 8 | 185 (PDF 189) | (not quoted) | OUT (b) | same reason as row 7 |
| 9 | 185 (PDF 189) | (not quoted) | none | definition, notation or set-up |
| 10 | 186 (PDF 190) | (not quoted) | none | figure or table |
| 11 | 186 (PDF 190) | (not quoted) HES-36, section 8.2.2; kind it would use: `tvd_limiter_class` | IN, not in run set | HES-36 |
| 12 | 186 (PDF 190) | (not quoted) | OUT (a) | order of accuracy |
| 13 | 186 (PDF 190) | (not quoted) | OUT (b) | class or form no claim kind takes |
| 14 | 186 (PDF 190) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 15 | 186 (PDF 190) | (not quoted) | OUT (a) | order of accuracy |
| 16 | 186 (PDF 190) | (not quoted) | OUT (a) | no specific scheme or method |
| 17 | 186 (PDF 190) | (not quoted) | OUT (a) | no specific scheme or method |
| 18 | 186 (PDF 190) | (not quoted) | none | definition, notation or set-up |
| 19 | 186-187 (PDF 190-191) | (not quoted) | none | definition, notation or set-up |
| 20 | 187 (PDF 191) | (not quoted) | OUT (a) | no specific scheme or method |
| 21 | 187 (PDF 191) | (not quoted) | none | definition, notation or set-up |
| 22 | 187-188 (PDF 191-192) | (not quoted) | none | proof or derivation |
| 23 | 188 (PDF 192) | (not quoted) HES-37, section 8.2.2; kind it would use: `stated_identity` | IN, not in run set | HES-37 |
| 24 | 188 (PDF 192) | (not quoted) | none | proof or derivation |
| 25 | 188 (PDF 192) | (not quoted) HES-38, section 8.2.2; kind it would use: `entropy_stable_tadmor` | IN, not in run set | HES-38 |
| 26 | 188 (PDF 192) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 27 | 188 (PDF 192) | (not quoted) | none | motivation or remark |
| 28 | 188 (PDF 192) | (not quoted) HES-39, section 8.2.2; kind it would use: `entropy_stable_tadmor` | IN, not in run set | HES-39 |
| 29 | 189 (PDF 193) | (not quoted) | none | proof or derivation |
| 30 | 189 (PDF 193) | (not quoted) | OUT (a) | order of accuracy |
| 31 | 190 (PDF 194) | (not quoted) | none | proof or derivation |
| 32 | 190 (PDF 194) | (not quoted) | OUT (a) | property no claim kind states |
| 33 | 190 (PDF 194) | (not quoted) | OUT (a) | same reason as row 32 |
| 34 | 190 (PDF 194) | (not quoted) | OUT (a) | same reason as row 32 |
| 35 | 190 (PDF 194) | (not quoted) | OUT (a) | same reason as row 32 |
| 36 | 190 (PDF 194) | (not quoted) HES-40, section 8.2.2; kind it would use: `entropy_stable_tadmor` | IN, not in run set | HES-40 |
| 37 | 190-191 (PDF 194-195) | (not quoted) | OUT (a) | property no claim kind states |
| 38 | 191 (PDF 195) | (not quoted) HES-41, section 8.2.2; kind it would use: `entropy_stable_tadmor` | IN, not in run set | HES-41 |
| 39 | 191 (PDF 195) | (not quoted) | OUT (a) | no specific scheme or method |
| 40 | 191 (PDF 195) | (not quoted) | OUT (a) | property no claim kind states |
| 41 | 191 (PDF 195) | (not quoted) | none | proof or derivation |
| 42 | 191-192 (PDF 195-196) | (not quoted) | none | definition, notation or set-up |
| 43 | 192 (PDF 196) | (not quoted) | OUT (a) | property no claim kind states |
| 44 | 192 (PDF 196) | (not quoted) | OUT (a) | motivation, remark or summary |
| 45 | 192-193 (PDF 196-197) | (not quoted) | none | proof or derivation |
| 46 | 193 (PDF 197) | (not quoted) HES-42, section 8.2.2; kind it would use: `entropy_stable_tadmor` | IN, not in run set | HES-42 |
| 47 | 193 (PDF 197) | (not quoted) | OUT (a) | order of accuracy |
| 48 | 193-194 (PDF 197-198) | (not quoted) | OUT (a) | report of computations |
| 49 | 193-194 (PDF 197-198) | (not quoted) | OUT (b) | class or form no claim kind takes |
| 50 | 194 (PDF 198) | (not quoted) | OUT (a) | order of accuracy |
| 51 | 194-195 (PDF 198-199) | (not quoted) | OUT (a) | report of computations |
| 52 | 195-196 (PDF 199-200) | (not quoted) | none | definition, notation or set-up |
| 53 | 196 (PDF 200) | (not quoted) HES-43, section 8.2.2; kind it would use: `entropy_stable_tadmor` | IN, not in run set | HES-43 |
| 54 | 196-197 (PDF 200-201) | (not quoted) | none | proof or derivation |
| 55 | 197 (PDF 201) | (not quoted) | OUT (a) | no specific scheme or method |
| 56 | 197 (PDF 201) | (not quoted) | none | definition, notation or set-up |
| 57 | 197 (PDF 201) | (not quoted) HES-44, section 8.2.2; kind it would use: `consistent_order_p` | IN, not in run set | HES-44 |
| 58 | 197 (PDF 201) | (not quoted) | none | definition, notation or set-up |
| 59 | 197 (PDF 201) | (not quoted) HES-45, section 8.2.2; kind it would use: `entropy_stable_tadmor` | IN, not in run set | HES-45 |
| 60 | 198 (PDF 202) | (not quoted) | OUT (a) | report of computations |
| 61 | 198 (PDF 202) | (not quoted) | OUT (a) | report of computations |

8.2.2 counts: IN 10 (rows 11, 23, 25, 28, 36, 38, 46, 53, 57, 59); OUT (a) 26; OUT (b) 5 (rows 5, 7, 8, 13, 49).

#### 9.1.1 Explicit strong stability preserving (SSP) Runge-Kutta schemes (printed pp. 223-227, PDF 227-231)

Conventions read outside the section (9.1, p. 223, PDF 227): Butcher form (9.4); Shu-Osher form (9.5), read as the
usual explicit form (j from 0 to i - 1). A note on how (9.5) is printed is kept privately (CORRECTIONS.md).

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 223 (PDF 227) | (not quoted) | none | announcement or transition |
| 2 | 224 (PDF 228) | (not quoted) HES-46, section 9.1.1; kind it would use: `ssp_class_preserves` | IN, not in run set | HES-46 |
| 3 | 224 (PDF 228) | (not quoted) | none | proof or derivation |
| 4 | 224 (PDF 228) | (not quoted) | IN, merged | merged into HES-46 |
| 5 | 224 (PDF 228) | (not quoted) | none | definition, notation or set-up |
| 6 | 224 (PDF 228) | (not quoted) | none | definition, notation or set-up |
| 7 | 225 (PDF 229) | (not quoted) | none | definition, notation or set-up |
| 8 | 225 (PDF 229) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 9 | 225 (PDF 229) | (not quoted) HES-47, section 9.1.1; kind it would use: `ssp_coefficient` | IN, not in run set | HES-47 |
| 10 | 225 (PDF 229) | (not quoted) HES-48, section 9.1.1; kind it would use: `ssp_coefficient` | IN, not in run set | HES-48 |
| 11 | 225 (PDF 229) | (not quoted) | none | proof or derivation |
| 12 | 225 (PDF 229) | (not quoted) | OUT (b) | class defined by order conditions |
| 13 | 225 (PDF 229) | (not quoted) | none | definition, notation or set-up |
| 14 | 225-226 (PDF 229-230) | (not quoted) HES-49, section 9.1.1; kind it would use: `ssp_coefficient` | IN, not in run set | HES-49 |
| 15 | 226 (PDF 230) | (not quoted) | OUT (b) | class defined by order conditions |
| 16 | 226 (PDF 230) | (not quoted) | none | definition, notation or set-up |
| 17 | 226 (PDF 230) | (not quoted) HES-50, section 9.1.1; kind it would use: `ssp_coefficient` | IN, not in run set | HES-50 |
| 18 | 226 (PDF 230) | (not quoted) | OUT (a) | no specific scheme or method |
| 19 | 226 (PDF 230) | (not quoted) | none | definition, notation or set-up |
| 20 | 226-227 (PDF 230-231) | (not quoted) HES-51, section 9.1.1; kind it would use: `ssp_coefficient` | IN, not in run set | HES-51 |
| 21 | 227 (PDF 231) | (not quoted) | OUT (a) | storage, cost or implementation |
| 22 | 227 (PDF 231) | (not quoted) | OUT (b) | class or form no claim kind takes |

9.1.1 counts: IN 6 (rows 2, 9, 10, 14, 17, 20), plus 1 IN, merged (row 4); OUT (a) 3 (rows 8, 18, 21); OUT (b) 3 (rows 12, 15, 22).

#### 9.1.2 Implicit SSP Runge-Kutta schemes (printed pp. 227-228, PDF 231-232)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 227 (PDF 231) | (not quoted) | none | proof or derivation |
| 2 | 227 (PDF 231) | (not quoted) | OUT (a) | implicit or multistep methods |
| 3 | 227 (PDF 231) | (not quoted) | OUT (a) | implicit or multistep methods |
| 4 | 227 (PDF 231) | (not quoted) | OUT (a) | implicit or multistep methods |
| 5 | 227 (PDF 231) | (not quoted) | OUT (a) | implicit or multistep methods |
| 6 | 227 (PDF 231) | (not quoted) | OUT (a) | no specific scheme or method |
| 7 | 227 (PDF 231) | (not quoted) | none | definition, notation or set-up |
| 8 | 227 (PDF 231) | (not quoted) | OUT (a) | implicit or multistep methods |
| 9 | 227 (PDF 231) | (not quoted) | OUT (a) | motivation, remark or summary |
| 10 | 228 (PDF 232) | (not quoted) | none | definition, notation or set-up |
| 11 | 228 (PDF 232) | (not quoted) | OUT (a) | implicit or multistep methods |
| 12 | 228 (PDF 232) | (not quoted) | none | bibliographic or historical |
| 13 | 228 (PDF 232) | (not quoted) | OUT (a) | no specific scheme or method |

9.1.2 counts: IN 0; OUT (a) 9; OUT (b) 0.

#### 10.1.2 TVD stable high-order schemes (printed pp. 240-247, PDF 244-251)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 240 (PDF 244) | (not quoted) | none | definition, notation or set-up |
| 2 | 240 (PDF 244) | (not quoted) | OUT (a) | order of accuracy |
| 3 | 240 (PDF 244) | (not quoted) | none | announcement or transition |
| 4 | 240 (PDF 244) | (not quoted) | none | definition, notation or set-up |
| 5 | 241 (PDF 245) | (not quoted) | OUT (a) | motivation, remark or summary |
| 6 | 241 (PDF 245) | (not quoted) | none | proof or derivation |
| 7 | 241 (PDF 245) | (not quoted) HES-52, section 10.1.2; kind it would use: `tvd_limiter_class` | IN, not in run set | HES-52 |
| 8 | 241 (PDF 245) | (not quoted) HES-53, section 10.1.2; kind it would use: `tvd_limiter_class` | IN, not in run set | HES-53 |
| 9 | 241 (PDF 245) | (not quoted) | OUT (a) | order of accuracy |
| 10 | 241 (PDF 245) | (not quoted) | IN, merged | merged into HES-53 |
| 11 | 241 (PDF 245) | (not quoted) | none | definition, notation or set-up |
| 12 | 241 (PDF 245) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 13 | 242 (PDF 246) | (not quoted) | none | figure or table |
| 14 | 242 (PDF 246) | (not quoted) HES-54, section 10.1.2; kind it would use: `tvd_limiter_class` | IN, not in run set | HES-54 |
| 15 | 242 (PDF 246) | (not quoted) | OUT (a) | order of accuracy |
| 16 | 242 (PDF 246) | (not quoted) | OUT (a) | no specific scheme or method |
| 17 | 242 (PDF 246) | (not quoted) | none | definition, notation or set-up |
| 18 | 242 (PDF 246) | (not quoted) | OUT (a) | modified equation or numerical viscosity |
| 19 | 242 (PDF 246) | (not quoted) HES-55, section 10.1.2; kind it would use: `tvd_limiter_class` | IN, not in run set | HES-55 |
| 20 | 242-243 (PDF 246-247) | (not quoted) | OUT (a) | order of accuracy |
| 21 | 243 (PDF 247) | (not quoted) | none | figure or table |
| 22 | 243 (PDF 247) | (not quoted) HES-56, section 10.1.2; kind it would use: `tvd_limiter_class` | IN, not in run set | HES-56 |
| 23 | 243 (PDF 247) | (not quoted) | none | definition, notation or set-up |
| 24 | 243 (PDF 247) | (not quoted) | OUT (a) | property no claim kind states |
| 25 | 244 (PDF 248) | (not quoted) | OUT (a) | no specific scheme or method |
| 26 | 244 (PDF 248) | (not quoted) | OUT (a) | no specific scheme or method |
| 27 | 244 (PDF 248) | (not quoted) | OUT (b) | class or form no claim kind takes |
| 28 | 244 (PDF 248) | (not quoted) | none | motivation or remark |
| 29 | 244 (PDF 248) | (not quoted) | OUT (a) | order of accuracy |
| 30 | 244 (PDF 248) | (not quoted) | OUT (a) | order of accuracy |
| 31 | 245 (PDF 249) | (not quoted) | OUT (a) | motivation, remark or summary |
| 32 | 245 (PDF 249) | (not quoted) | none | definition, notation or set-up |
| 33 | 245 (PDF 249) | (not quoted) | OUT (b) | class or form no claim kind takes |
| 34 | 245-246 (PDF 249-250) | (not quoted) | none | proof or derivation |
| 35 | 246 (PDF 250) | (not quoted) | none | proof or derivation |
| 36 | 246 (PDF 250) | (not quoted) | OUT (b) | class or form no claim kind takes |
| 37 | 246 (PDF 250) | (not quoted) | OUT (a) | order of accuracy |
| 38 | 246 (PDF 250) | (not quoted) | none | proof or derivation |
| 39 | 247 (PDF 251) | (not quoted) | OUT (b) | scheme or method not given |

10.1.2 counts: IN 5 (rows 7, 8, 14, 19, 22), plus 1 IN, merged (row 10); OUT (a) 15; OUT (b) 4 (rows 27, 33, 36, 39).

#### Block totals (hesB)

IN 36 (8.2.1: 15; 8.2.2: 10; 9.1.1: 6; 9.1.2: 0; 10.1.2: 5), plus 3 "IN, merged" rows that add no claim. OUT (a) 87
(34 + 26 + 3 + 9 + 15), OUT (b) 13 (1 + 5 + 3 + 0 + 4). Rows marked none are not counted.
