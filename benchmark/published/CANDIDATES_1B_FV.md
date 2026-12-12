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

**Copyright.** IN rows quote one sentence or one displayed formula (formulas in plain text). OUT rows are short
paraphrases, marked *(paraphrase)*, never quotes. The books are not committed.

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

Read as page images (Read tool) on 2026-12-12. Printed page p = PDF page p + 13 (printed 110 = PDF 123). OUT rows are
paraphrases (marked *(paraphrase)*); IN rows quote one sentence or one displayed formula, formulas in plain text
(k = time step, h = mesh width, lambda_p = eigenvalue of A).

Conventions read outside the sections (for specs only, no rows): (10.7) centered method U_j^{n+1} = U_j - k/(2h) A (U_j+1 - U_j-1) (p. 99, PDF 112), "useless due to stability problems"; Lax-Friedrichs for u_t + a u_x = 0, U_j^{n+1} = (U_j-1 + U_j+1)/2 - ak/(2h)(U_j+1 - U_j-1), shown 1-norm stable under |ak/h| <= 1 (10.46) (pp. 107-108, PDF 120-121), (10.48) for systems; one-sided (10.49) U_j - (ak/h)(U_j - U_j-1) stable under 0 <= ak/h <= 1 (10.50), (10.51) U_j - (k/h)A(U_j+1 - U_j), stability restriction -1 <= lambda_p k/h <= 0 (10.52) (p. 109, PDF 122), all shown in the 1-norm; (13.24) scalar Godunov flux F(u_l, u_r) = min over u_l <= u <= u_r of f(u) if u_l <= u_r, max over u_r <= u <= u_l if u_l > u_r (p. 145, PDF 158); Exercise 15.2 (p. 169, PDF 182, in 15.6): Lax-Friedrichs (12.15) is l1-contracting "provided the CFL condition |kf'(u)/h| <= 1 is satisfied for all u in the range min_j(U_j, V_j) <= u <= max_j(U_j, V_j)".

#### 10.6 The CFL condition (printed 110-112, PDF 123-125)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 110 (PDF 123) | *(paraphrase)* The 1928 paper of Courant, Friedrichs and Lewy was one of the first on finite differences for PDEs; an English translation exists. | OUT (a) | historical |
| 2 | 110 (PDF 123) | *(paraphrase)* They used finite differences as an analytic tool to prove existence: approximate solutions converge and the limit solves the PDE. | OUT (a) | history; a convergence argument |
| 3 | 110 (PDF 123) | *(paraphrase)* They recognized that a necessary stability condition for any numerical method is that its domain of dependence contain the PDE's, at least in the limit; this is called the CFL condition. | OUT (b) | "any numerical method": the class is not given by conditions a spec can state (a domain of dependence is no spec key); the three-point restatement (10.55) and its instances are rows 9-12 |
| 4 | 110 (PDF 123) | Definitions of the domains of dependence D(x, t) and D_k(x, t) | none | definitions |
| 5 | 110 (PDF 123) | Example 10.3: numerical domain of dependence of a three-point scheme; in the limit k/h = r fixed it fills out (10.53); the CFL condition requires (10.54) | none | set-up and the statement of the condition |
| 6 | 111 (PDF 124) | Figure 10.2 caption (computational triangle; CFL requires characteristics inside it) | none | figure |
| 7 | 111 (PDF 124) | *(paraphrase)* For a three-point scheme applied to a linear system the CFL condition is abs(lambda_p k/h) <= 1 (10.55), which keeps the characteristics inside the triangle. | OUT (a) | statement of a condition, no property of a scheme |
| 8 | 111 (PDF 124) | *(paraphrase)* The CFL condition is only necessary for stability, not sufficient; necessity because changing data in the true but not the numerical domain of dependence changes the true solution only, so the numerical one cannot converge for all data. | OUT (a) | a statement about every method; a convergence argument (the "not sufficient" example is row 11) |
| 9 | 111 (PDF 124) | "For the Lax-Friedrichs method we have already seen that (10.55) is also a sufficient condition for stability, hence it is necessary and sufficient." | IN, run set | LV92-01 |
| 10 | 111 (PDF 124) | "Similarly, the one-sided method (10.51) has domain of dependence D_0(x, t) = {x : x <= x <= x + t/r}, and hence the CFL condition requires precisely the condition (10.52) that we have already shown to be sufficient." | IN, not in run set | LV92-02 |
| 11 | 112 (PDF 125) | "For example, the three-point centered method (10.7) has the usual domain of dependence (10.53) for a three-point method, and hence satisfies the CFL condition if (10.55) holds, but turns out to be unstable for any mesh ratio as is easily shown by von Neumann analysis." | IN, not in run set | LV92-03 (with the leading sentence "There are examples, however, when the CFL condition is not sufficient for stability.", row 12) |
| 12 | 112 (PDF 125) | *(paraphrase)* There are examples where the CFL condition is not sufficient for stability. | OUT (a) | general clause; its example is row 11 |
| 13 | 112 (PDF 125) | Definition of the Courant (CFL) number nu = max_p abs(lambda_p k/h) (10.56) | none | definition |
| 14 | 112 (PDF 125) | "A necessary condition for stability of centered three-point methods is thus that the Courant number be no greater than 1." | IN, not in run set | LV92-04 |

Counts: IN 4, OUT (a) 5, OUT (b) 1.

#### 10.7 Upwind methods (printed 112-113, PDF 125-126)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 112 (PDF 125) | "For the scalar advection equation with a > 0, the one-sided method (10.49) can be applied and is stable provided that (10.50) is satisfied." | IN, run set | LV92-05 |
| 2 | 112 (PDF 125) | *(paraphrase)* It is called the first order upwind method because the stencil points upwind / upstream; the advection picture of a fluid stream. | none | naming |
| 3 | 112 (PDF 125) | *(paraphrase)* (10.51) is the upwind method for a < 0. | none | naming |
| 4 | 112 (PDF 125) | *(paraphrase)* For a system a one-sided method can be used only if all eigenvalues of A have one sign. | OUT (a) | restatement for systems; no specific scheme |
| 5 | 112 (PDF 125) | *(paraphrase)* This is typically not the case in practice. | OUT (a) | remark |
| 6 | 112 (PDF 125) | *(paraphrase)* For the linearized Euler equations the eigenvalues v, v +- c have one sign only when abs(v) > c (supersonic). | OUT (a) | a property of the PDE |
| 7 | 112 (PDF 125) | *(paraphrase)* If abs(v) < c (subsonic) any one-sided method is unstable, sound waves going both ways violate the CFL condition. | OUT (b) | "any one-sided method" on a system the source gives no data for; no specific scheme or system to write |
| 8 | 112 (PDF 125) | *(paraphrase)* For discontinuous solutions upwinding is an important tool even for indefinite systems. | OUT (a) | remark |
| 9 | 112 (PDF 125) | *(paraphrase)* Applying upwinding needs a decomposition into characteristic fields. | OUT (a) | remark |
| 10 | 112-113 (PDF 125-126) | Decoupled scalar problems solved by upwinding by sign of lambda_p; notation (10.57)-(10.58); Lambda+ + Lambda- = Lambda; the system form (10.59), back-transformed (10.60) with (10.61); A+ + A- = A | none | construction and notation |
| 11 | 113 (PDF 126) | *(paraphrase)* If all eigenvalues of A have one sign, (10.60) reduces to a fully one-sided method. | OUT (a) | an identity of two schemes |
| 12 | 113 (PDF 126) | *(paraphrase)* For nonlinear systems analogous splittings can be introduced; many need Riemann solutions; the fundamental one is Godunov's method. | OUT (a) | survey |
| 13 | 113 (PDF 126) | *(paraphrase)* (10.60) is precisely Godunov's method for a linear system (shown later). | OUT (a) | an identity of two schemes |

Counts: IN 1, OUT (a) 8, OUT (b) 1.

#### 12.1 Conservative methods (printed 124-125, PDF 137-138)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 124 (PDF 137) | *(paraphrase)* A simple natural requirement, conservation form, guarantees that the method does not converge to non-solutions. | OUT (a) | a convergence theorem (Lax-Wendroff, Theorem 12.1); not a claim kind in stage 1's scope |
| 2 | 124 (PDF 137) | Conservation form (12.6), numerical flux function, the case p = 0, q = 1 (12.7) | none | definitions |
| 3 | 124 (PDF 137) | *(paraphrase)* The form is natural if U_j approximates the cell average (10.3); the weak solution satisfies the integral form (12.8), giving (12.9). | OUT (a) | motivation; a property of the PDE |
| 4 | 125 (PDF 138) | Comparison with (12.7): F plays the role of an average flux (12.10) | none | interpretation |
| 5 | 125 (PDF 138) | *(paraphrase)* One way to get conservative methods is to discretise the conservative form of the PDE instead of the quasilinear one. | OUT (a) | advice, no specific scheme |
| 6 | 125 (PDF 138) | Upwind generalised to Burgers using (12.1): (12.11) | none | construction |
| 7 | 125 (PDF 138) | "This is of the form (12.7) with F(v, w) = (1/2) v^2. (12.12)" | IN, run set | LV92-06 |
| 8 | 125 (PDF 138) | *(paraphrase)* Again U_j >= 0 is assumed, so upwind is always to the left; for a system with nonnegative eigenvalues the upwind method is (12.7) with F(v, w) = f(v) (12.13). | none | defines the upwind method for such systems |
| 9 | 125 (PDF 138) | *(paraphrase)* In general the Jacobian has eigenvalues of mixed sign and a completely one-sided method is impossible. | OUT (a) | remark |
| 10 | 125 (PDF 138) | *(paraphrase)* For nonlinear problems the upwind direction depends on the data and may vary point to point; even for scalars a switching is needed. | OUT (a) | remark |
| 11 | 125 (PDF 138) | Announcement of generalisations of (12.13); with only nonpositive eigenvalues the flux is F(v, w) = f(w) (12.14) | none | announcement, definition |
| 12 | 125 (PDF 138) | The Lax-Friedrichs method for nonlinear systems (12.15) | none | definition |
| 13 | 125 (PDF 138) | "This method can be written in the conservation form (12.7) by taking F(U_j, U_j+1) = h/(2k) (U_j - U_j+1) + (1/2)(f(U_j) + f(U_j+1)). (12.16)" | IN, not in run set | LV92-07 |

Counts: IN 2, OUT (a) 5, OUT (b) 0.

#### 13.2 Godunov's method (printed 138-140, PDF 151-153)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 138 (PDF 151) | *(paraphrase)* In 1959 Godunov proposed using characteristic information inside a conservative method, solving Riemann problems forward in time. | OUT (a) | historical; the conservation claim is row 9 |
| 2 | 138 (PDF 151) | *(paraphrase)* Riemann solutions are easy to compute, informative, and lead to conservative methods since they are exact, conservative solutions. | OUT (b) | "methods based on Riemann solutions" is no specific scheme and no class given by conditions |
| 3 | 138 (PDF 151) | Construction: piecewise constant u~^n from U^n, solved exactly as initial data | none | definitions |
| 4 | 138-139 (PDF 151-152) | *(paraphrase)* The exact solution over a short time is a sequence of Riemann problems pieced together until waves interact (Figure 13.2). | OUT (a) | a property of the PDE |
| 5 | 139 (PDF 152) | Averaging (13.6); repeat; the integral form simplifies the average; derivation to (13.7) | none | construction, derivation |
| 6 | 140 (PDF 153) | Numerical flux (13.8) | none | definition |
| 7 | 140 (PDF 153) | "This shows that Godunov's method can be written in conservation form." | IN, run set | LV92-08 |
| 8 | 140 (PDF 153) | *(paraphrase)* The integral in (13.8) is trivial because u~ is constant at x_j+1/2 (the Riemann solution is a similarity solution); this value u* depends only on U_j, U_j+1, giving (13.9), (13.10). | OUT (a) | a property of the exact solution; definitions |
| 9 | 140 (PDF 153) | "Note that the flux (13.9) is consistent with f since if U_j = U_j+1 = u then u*(U_j, U_j+1) = u as well." | IN, not in run set | LV92-09 |
| 10 | 140 (PDF 153) | *(paraphrase)* Lipschitz continuity follows from smoothness of f. | OUT (a) | Lipschitz continuity is no claim kind |
| 11 | 140 (PDF 153) | *(paraphrase)* For large t waves from neighbours change u~ at the interface; with wave speeds bounded and neighbours h apart, u~ stays constant there if k is small enough; we require (13.11); the maximum is the Courant number, generalising (10.56). | OUT (a) | the condition under which the construction is exact, no property of the scheme a kind states; (13.11) and the name are none |
| 12 | 140 (PDF 153) | *(paraphrase)* (13.11) still allows interactions inside a cell (Figure 13.3); u~ may then be hard to compute, but only its cell average is needed, easy since u~ is constant on cell boundaries. | OUT (a) | remarks on the construction |

Counts: IN 2, OUT (a) 6, OUT (b) 1.

#### 15.3 Total variation stability (printed 162-165, PDF 175-178)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 162 (PDF 175) | Bounding total variation to get a compact set; the set (15.5) is compact and uniformly bounded TV sequences have convergent subsequences; the 1-norm is then bounded | OUT (a) | facts about function spaces, no scheme |
| 2 | 162 (PDF 175) | TV_T (15.6), the set (15.7), "It can be shown that" (15.7) is compact; (15.8), (15.9) | none / OUT (a) | definitions; compactness is a fact of analysis (counted once with row 1) |
| 3 | 162 (PDF 175) | Definition 15.1 (TV-stable) | none | definition |
| 4 | 162-163 (PDF 175-176) | *(paraphrase)* The support requirement in (15.7) always holds for an explicit method with compactly supported data and k/h fixed, by finite speed of propagation. | OUT (a) | no claim kind (support of the solution) |
| 5 | 163 (PDF 176) | *(paraphrase)* For conservative methods it suffices to bound the one-dimensional total variation uniformly (the following theorem). | OUT (a) | introduces Theorem 15.1 |
| 6 | 163 (PDF 176) | Theorem 15.1 (conservative, Lipschitz flux, TV(U^n) <= R gives TV-stable) | OUT (a) | TV-stability (a uniform bound on TV_T) is no claim kind |
| 7 | 163 (PDF 176) | Lemma 15.1 ((15.10) implies (15.11)) | OUT (a) | no claim kind |
| 8 | 163-164 (PDF 176-177) | Proofs of Theorem 15.1 and Lemma 15.1 | none | proof steps of rows 6, 7 |
| 9 | 164 (PDF 177) | Theorem 15.2 (conservative, Lipschitz, consistent, TV-stable gives convergence) and its proof | OUT (a) | a convergence theorem |

Counts: IN 0, OUT (a) 6, OUT (b) 0.

#### 15.4 Total variation diminishing methods (printed 165, PDF 178)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 165 (PDF 178) | *(paraphrase)* TV-stability of a consistent conservative method gives convergence (just seen). | OUT (a) | convergence theorem |
| 2 | 165 (PDF 178) | *(paraphrase)* An easy way to TV-stability is to require nonincreasing total variation, giving the class of TVD methods. | OUT (a) | TVD implies TV-stable: no claim kind |
| 3 | 165 (PDF 178) | Definition 15.2 (TVD) (15.17) | none | definition |
| 4 | 165 (PDF 178) | *(paraphrase)* With a TVD method TV(U^n) <= TV(U^0) <= TV(u_0) for all n (15.18). | OUT (a) | a statement about every TVD method (an induction) and about cell averages; no class kind states it |
| 5 | 165 (PDF 178) | *(paraphrase)* It can be shown that true solutions of a scalar law are TVD (15.19). | OUT (a) | a property of the PDE |
| 6 | 165 (PDF 178) | *(paraphrase)* Otherwise a TVD method would be impossible; since true solutions are TVD it is reasonable to impose this, giving TV-stable, convergent methods; many successful TVD methods exist; several derived in Chapter 16. | OUT (a) | motivation, convergence, survey (3 sentences, one row) |

Counts: IN 0, OUT (a) 5, OUT (b) 0.

#### 15.5 Monotonicity preserving methods (printed 165-166, PDF 178-179)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 165-166 (PDF 178-179) | Oscillations near discontinuities; definition of monotonicity preserving with an example | none | motivation, definition |
| 2 | 166 (PDF 179) | *(paraphrase)* So oscillations cannot arise near an isolated propagating discontinuity, since Riemann data are monotone. | OUT (a) | consequence of a definition; no claim kind |
| 3 | 166 (PDF 179) | *(paraphrase)* TVD methods have this property. / Theorem 15.3: any TVD method is monotonicity preserving. | OUT (a) | monotonicity preservation is no claim kind (2 sentences, one assertion) |
| 4 | 166 (PDF 179) | Proof of Theorem 15.3 | none | proof |
| 5 | 166 (PDF 179) | *(paraphrase)* An attractive feature of TVD: high-order TVD methods can be derived; "stability" defined by mimicking other properties limits accuracy to first order. | OUT (a) | order of accuracy, no specific scheme |
| 6 | 166 (PDF 179) | *(paraphrase)* We introduce some of these other concepts anyway. | none | announcement |

Counts: IN 0, OUT (a) 3, OUT (b) 0.

#### 15.7 Monotone methods (printed 169-172, PDF 182-185)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 169 (PDF 182) | *(paraphrase)* Entropy solutions are ordered: v_0 >= u_0 implies v >= u. | OUT (a) | a property of the PDE |
| 2 | 169 (PDF 182) | Definition of a monotone method (15.39) | none | definition |
| 3 | 170 (PDF 183) | *(paraphrase)* To prove monotonicity it suffices to check dH/dU_i >= 0 (15.40); increasing any U_i cannot decrease U_j^{n+1}. | OUT (a) | a criterion for every scheme; no claim kind |
| 4 | 170 (PDF 183) | "EXAMPLE 15.7. The Lax-Friedrichs method (12.15) is monotone provided the CFL condition is satisfied since H(U^n; j) = (1/2)(U_j-1 + U_j+1) - k/(2h)(f(U_j+1) - f(U_j-1)) (15.41) satisfies (15.42)." | IN, run set | LV92-10 (the next sentence, "The CFL condition guarantees that 1 +- (k/h) f'(U_i) >= 0 ...", is its proof step, none) |
| 5 | 170 (PDF 183) | *(paraphrase)* Monotone methods are a subset of l1-contracting ones: Theorem 15.5, any monotone method is l1-contracting. | OUT (a) | l1-contraction is no claim kind |
| 6 | 170 (PDF 183) | *(paraphrase)* The theorem is useful since (15.40) is easy to check; it simplifies Exercise 15.2 / Example 15.6; proofs in Keyfitz's appendix and Crandall-Majda. | OUT (a) | remark, bibliography |
| 7 | 170 (PDF 183) | "monotone => l1-contracting => TVD => monotonicity preserving." (with "To summarize the relation between the different types of methods considered above, we have:") | IN, not in run set | LV92-11 |
| 8 | 170 (PDF 183) | *(paraphrase)* The class of monotone methods is greatly restricted, as the next theorem shows. | none | announcement |
| 9 | 170 (PDF 183) | "THEOREM 15.6. A monotone method is at most first order accurate." | IN, not in run set | LV92-12 |
| 10 | 170-171 (PDF 183-184) | Proof sketch of Theorem 15.6 (modified equation (15.43), beta(v) > 0, the error bounds) | none | proof steps of row 9 |
| 11 | 171 (PDF 184) | *(paraphrase)* Total-variation stability is more useful because TVD methods better than first order exist; a prominent theme of high resolution methods. | OUT (a) | order of accuracy, survey |
| 12 | 171 (PDF 184) | *(paraphrase)* The modified equation (15.43) has a dissipative term like first-order methods' and the vanishing viscosity term; it vanishes as k -> 0. | OUT (a) | modified equations are no claim kind |
| 13 | 171 (PDF 184) | *(paraphrase)* This suggests more than stability; with refinement, approximations converge to the vanishing viscosity solution, as the next theorem states. | none | announcement of row 14 |
| 14 | 171 (PDF 184) | "THEOREM 15.7. The numerical solution computed with a consistent monotone method with k/h fixed converges to the entropy solution as k -> 0." | IN, not in run set | LV92-13 |
| 15 | 171 (PDF 184) | *(paraphrase)* The standard proof uses that only the entropy solution is L1-contracting against smooth solutions (15.44), with Theorem 15.5. | none | proof of row 14 |
| 16 | 171-172 (PDF 184-185) | *(paraphrase)* Theorem 15.7 names no bound on k/h, but a method is monotone only for small enough k/h (as in Example 15.7). | OUT (a) | remark about every method; no specific scheme |
| 17 | 172 (PDF 185) | *(paraphrase)* Monotonicity is a form of stability too stringent for practice because of Theorem 15.6; next chapter: higher order TV-stable methods. | OUT (a) | judgement, announcement |

Counts: IN 4, OUT (a) 8, OUT (b) 0.

#### 16.2 Flux-limiter methods, text before 16.2.1 (printed 176-182, PDF 189-195)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 176 (PDF 189) | Hybridising a high order flux F_H and a low order flux F_L; (16.9), (16.10) with limiter Phi | none | definitions |
| 2 | 176 (PDF 189) | *(paraphrase)* Phi should be near 1 where the data are smooth and near 0 near a discontinuity; in practice a wider range of values often works better. | OUT (a) | design heuristic; a report of practice |
| 3 | 176 (PDF 189) | *(paraphrase)* (16.10) can be rewritten as (16.11), which with (16.8) gives the equivalent artificial viscosity. | OUT (a) | an identity of two forms |
| 4 | 176 (PDF 189) | *(paraphrase)* Boris-Book FCT can be viewed as a flux-limiter method; antidiffusive flux. | OUT (a) | classification of a scheme, no property a kind states |
| 5 | 176 (PDF 189) | *(paraphrase)* The FCT strategy adds as much antidiffusive flux as possible without increasing the variation of the solution, a simple, effective algorithm. | OUT (b) | the FCT scheme is not given in the section |
| 6 | 176 (PDF 189) | *(paraphrase)* Hybrid methods of Harten and Zwas, and many more recent ones. | OUT (a) | bibliographic |
| 7 | 177 (PDF 190) | *(paraphrase)* Sweby studied a large class of flux-limiter methods and derived algebraic conditions on the limiter guaranteeing second order accuracy and the TVD property; the discussion follows him. | OUT (a) | attribution and announcement; the TVD conditions are row 22 |
| 8 | 177 (PDF 190) | Linear advection, F_H = Lax-Wendroff, F_L = upwind; a > 0; Lax-Wendroff as upwind plus a correction (16.12); flux (16.13); the split; the limited flux (16.14); theta_j (16.15); phi_j = phi(theta_j) (16.16) | none | construction (the rewriting (16.12)/(16.13) is an identity of two forms) |
| 9 | 177 (PDF 190) | *(paraphrase)* theta_j near 1 means smooth data; far from 1 a kink. | OUT (a) | heuristic |
| 10 | 177 (PDF 190) | *(paraphrase)* This smoothness measure breaks down at extreme points, where the denominator may be near zero even for smooth data. | OUT (a) | remark |
| 11 | 177 (PDF 190) | *(paraphrase)* Second order accuracy at extreme points is impossible with TVD methods (seen later); for now second order away from them, and the next theorem gives conditions. | OUT (a) | order of accuracy; announcement |
| 12 | 177-178 (PDF 190-191) | "THEOREM 16.2. The flux limiter method with flux (16.14) (where phi_j is given by (16.16)) is consistent with the advection equation provided phi(theta) is a bounded function." | IN, not in run set | LV92-14 |
| 13 | 178 (PDF 191) | *(paraphrase)* It is second order accurate on smooth solutions with u_x bounded away from zero if phi(1) = 1 and phi is Lipschitz at 1. | OUT (a) | order of accuracy |
| 14 | 178 (PDF 191) | Exercise 16.1; the method (16.17) from (16.14); the general form (16.18); "the following theorem of Harten" | none | exercise, construction |
| 15 | 178 (PDF 191) | "THEOREM 16.3 (HARTEN). In order for the method (16.18) to be TVD, the following conditions on the coefficients are sufficient: C_j-1 >= 0, D_j >= 0, C_j + D_j <= 1 for all j. (16.19)" | IN, not in run set | LV92-15 |
| 16 | 178 (PDF 191) | Proof of Theorem 16.3; Exercise 16.2 | none | proof |
| 17 | 178 (PDF 191) | The trial choice of C_j-1, D_j from (16.17) | none | construction |
| 18 | 178 (PDF 191) | *(paraphrase)* That choice cannot satisfy (16.19) since D_j < 0 when phi_j is near 1. | OUT (a) | a statement about a choice of coefficients, not about a scheme |
| 19 | 179 (PDF 192) | *(paraphrase)* (16.17) is also obtained with the other choice of C_j-1 and D_j = 0; (16.19) then holds provided 0 <= C_j-1 <= 1 (16.20); C_j-1 rewritten as (16.21). | none | identities of two forms and a derivation step toward row 20 |
| 20 | 179 (PDF 192) | "The condition (16.20) is satisfied provided the CFL condition abs(nu) <= 1 holds along with the bound abs(phi(theta_j)/theta_j - phi(theta_j-1)) <= 2 for all theta_j, theta_j-1. (16.22)" | IN, not in run set | LV92-16 |
| 21 | 179 (PDF 192) | *(paraphrase)* For theta_j <= 0 neighbouring slopes have opposite signs, an extreme point; the variation increases if the extreme value is accentuated, so phi = 0 for theta <= 0 (upwind) is safest; unsatisfying near smooth extrema; the variation generally increases otherwise. | OUT (a) | heuristics and advice; "generally increases" names no scheme (5 sentences, one row) |
| 22 | 179 (PDF 192) | *(paraphrase)* Osher and Chakravarthy prove TVD methods degenerate to first order at extreme points. | OUT (a) | order of accuracy |
| 23 | 179 (PDF 192) | *(paraphrase)* Shu's modification lets the variation grow by O(k) per step; no longer TVD but TV-stable via (16.23), (16.24). | OUT (a) | TV-stability is no claim kind; the scheme is not given |
| 24 | 179 (PDF 192) | Only TVD methods considered, phi(theta) = 0 for theta <= 0 (16.25) | none | assumption |
| 25 | 180 (PDF 193) | "Then (16.22) will be satisfied provided 0 <= phi(theta)/theta <= 2 and 0 <= phi(theta) <= 2 (16.26) for all theta." | IN, not in run set | LV92-17 |
| 26 | 180 (PDF 193) | Figure 16.1 caption; "This region is shown in Figure 16.1." | none | figure |
| 27 | 180 (PDF 193) | *(paraphrase)* For second order phi must pass smoothly through phi(1) = 1. | OUT (a) | order of accuracy |
| 28 | 180 (PDF 193) | *(paraphrase)* Sweby found it best to take phi a convex combination of Lax-Wendroff's (phi = 1) and Beam-Warming's (phi = theta); other choices over-compress, turning a sine wave into a square wave. | OUT (a) | "best" and a report of experiments; the phi of the two schemes are identities of forms |
| 29 | 180 (PDF 193) | "Imposing this additional restriction gives the "second order TVD" region of Sweby which is also shown in Figure 16.1." | IN, not in run set | LV92-18 (the TVD half) |
| 30 | 180 (PDF 193) | *(paraphrase)* Example 16.1: phi on the upper boundary of the second order TVD region, (16.27), is Roe's superbee limiter. | OUT (a) | a name for a formula |
| 31 | 180-181 (PDF 193-194) | van Leer's limiter (16.28); "These limiters are shown in Figure 16.2."; Figure 16.2 caption | none | definition, figure |
| 32 | 181 (PDF 194) | *(paraphrase)* Sweby gives more examples and numerical comparisons; Zalesak more extensive comparisons. | OUT (a) | report of experiments, bibliography |
| 33 | 181 (PDF 194) | *(paraphrase)* Sweby extends the approach to nonlinear scalar laws with a local nu_j (16.29); formulas complicated, not presented; similar to the nonlinear slope-limiter methods below. | OUT (a) | the scheme is not given (one row; would be OUT (b) as well) |
| 34 | 181 (PDF 194) | *(paraphrase)* a > 0 was assumed; for a < 0 a similar method is defined, one-sided the other way; the methods unify into one formula, useful for systems and nonlinear problems. | none | construction, motivation |
| 35 | 181-182 (PDF 194-195) | *(paraphrase)* The scalar upwind flux of the system form (13.15) is (16.30), valid for a of either sign; Lax-Wendroff's flux can be written (16.31); a limiter as in (16.10) gives (16.32); abs(a) = sgn(nu) a; theta_j in the upwind direction (16.33). | OUT (a) | identities of forms and definitions (5 sentences, one row) |

Counts: IN 5, OUT (a) 19, OUT (b) 1.

#### Totals (LeVeque 1992)

IN 18 (10.6: 4, 10.7: 1, 12.1: 2, 13.2: 2, 15.3: 0, 15.4: 0, 15.5: 0, 15.7: 4, 16.2: 5); OUT (a) 65, OUT (b) 4.
Rows that group several sentences are counted once.

## LeVeque 2002

### LeVeque 2002, *Finite Volume Methods for Hyperbolic Problems* (Cambridge University Press 2002)

Read as page images (Read tool); PDF page = printed page + 22 (checked at printed 66, 143, 227). Page column:
"printed (PDF n)". IN rows quote one sentence; OUT rows are paraphrases *(paraphrase)*; "none" rows group sentences
that assert nothing. Claim ids LV02-nn are those of in_lv02.json.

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
| 1 | 68 (90) | Stability is treated in Chapter 8; here only the CFL condition *(paraphrase)* | none | announcement |
| 2 | 68 (90) | The CFL condition is a necessary condition for any finite volume or difference method to be stable and convergent *(paraphrase)* | OUT (a) | a necessary condition for every method; no kind states it |
| 3 | 68 (90) | It says the method must let information propagate at the correct speeds *(paraphrase)* | none | definition |
| 4 | 68 (90) | With (4.7), the new value depends on three old values *(paraphrase)* | OUT (a) | stencil width is no kind |
| 5 | 68 (90) | Set-up: advection with u > 0, Fig. 4.2(a), small step, flux from Q_i-1 and Q_i *(paraphrase)* | none | set-up |
| 6 | 68 (90) | For u dt > dx the true flux and new average depend on Q_i-2 *(paraphrase)* | OUT (a) | a property of the exact solution |
| 7 | 68-69 (90-91) | "The method (4.7) would certainly be unstable when applied with such a large time step, no matter how the flux (4.6) was specified, if this numerical flux depended only on Q^n_{i-1} and Q^n_i." | IN, run set | LV02-01 |
| 8 | 69 (91) | Fig. 4.2 caption: for a larger step the flux should depend on values farther away *(paraphrase)* | OUT (a) | the exact solution |
| 9 | 69 (91) | The CFL condition, named after Courant, Friedrichs and Lewy; their 1928 paper; finite differences as an existence tool; they found the condition *(paraphrase, 5 sentences)* | none | history |
| 10 | 69 (91) | CFL Condition box: convergent only if the numerical domain of dependence contains the true one *(paraphrase)* | OUT (a) | a necessary condition for convergence of every method |
| 11 | 69 (91) | The CFL condition is only necessary for stability and convergence *(paraphrase)* | OUT (a) | general, no scheme |
| 12 | 69 (91) | It is not always sufficient *(paraphrase)* | OUT (a) | general; its instance is row 13 |
| 13 | 69 (91) | "In the next section we will see a numerical flux function yielding a method that is unstable even when the CFL condition is satisfied." | IN, not in run set | LV02-02 |
| 14 | 69-70 (91-92) | Numerical domain of dependence defined; Fig. 4.3 and refinement argument *(paraphrase, 6 sentences and caption)* | none | set-up |
| 15 | 70 (92) | For the CFL condition the true domain must lie in that interval *(paraphrase)* | none | definition applied |
| 16 | 70 (92) | For advection the domain of dependence is one point *(paraphrase)* | OUT (a) | PDE |
| 17 | 70 (92) | The CFL condition then requires (4.16), nu <= 1 *(paraphrase)* | OUT (a) | the convergence condition for three-point methods; no kind |
| 18 | 70 (92) | Otherwise a change in the data could change the true but not the numerical solution *(paraphrase)* | OUT (a) | domain-of-dependence fact |
| 19 | 70 (92) | The method then cannot converge for all data *(paraphrase)* | OUT (a) | convergence |
| 20 | 70 (92) | nu is the CFL or Courant number; its meaning; systems, wave speeds, (4.17) *(paraphrase, 4 sentences)* | none | definitions |
| 21 | 70 (92) | For a three-point method again nu <= 1 is necessary *(paraphrase)* | OUT (a) | as row 17 |
| 22 | 70 (92) | A wider stencil gives a more lenient condition *(paraphrase)* | OUT (a) | general |
| 23 | 70 (92) | A centred five-point stencil gives nu <= 2 *(paraphrase)* | OUT (a) | a necessary condition of a class; no kind |
| 24 | 70 (92) | Again only necessary; stability needs more analysis *(paraphrase)* | OUT (a) | general |
| 25 | 70 (92) | In practice the Courant number is somewhat below 1 *(paraphrase)* | OUT (a) | practice |
| 26 | 70 (92) | This allows a fixed dt/dx under refinement *(paraphrase)* | OUT (a) | motivation |
| 27 | 71 (93) | For parabolic equations the CFL condition is more severe for explicit methods *(paraphrase)* | OUT (a) | no specific scheme |
| 28 | 71 (93) | The domain of dependence is the whole line; data everywhere matter *(paraphrase, 2 sentences)* | OUT (a) | PDE |
| 29 | 71 (93) | The numerical domain must be the whole line in the limit *(paraphrase)* | OUT (a) | general |
| 30 | 71 (93) | Explicit methods need dt = O(dx^2), as (4.11) *(paraphrase)* | OUT (a) | a diffusion scheme; no kind for parabolic stability |
| 31 | 71 (93) | Better an implicit method, whose domain is the whole grid *(paraphrase, 2 sentences)* | OUT (a) | general |

4.4: IN 2, OUT (a) 22, OUT (b) 0.

#### 4.6 The Lax-Friedrichs Method (printed 71-72, PDF 93-94)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 71 (93) | The method has the form (4.20) *(paraphrase)* | none | definition |
| 2 | 71 (93) | It resembles the unstable (4.19) with Q_i replaced by an average *(paraphrase)* | OUT (a) | comparison of two forms |
| 3 | 71 (93) | "For a linear hyperbolic equation this method is stable provided ν ≤ 1, where the Courant number ν is defined in (4.17)." | IN, run set | LV02-03 |
| 4 | 71 (93) | It can be put in the form (4.4) with the flux (4.21) *(paraphrase, 2 sentences)* | OUT (a) | identity between two forms |
| 5 | 71 (93) | The flux is the centred flux plus a diffusion-like term *(paraphrase)* | OUT (a) | identity |
| 6 | 71 (93) | It appears to model advection-diffusion with beta = dx^2/(2 dt) *(paraphrase)* | OUT (a) | modified equation |
| 7 | 71-72 (93-94) | "But if we fix Δt/Δx, then we see that this coefficient vanishes as the grid is refined, so in the limit the method is still consistent with the original hyperbolic equation." | IN, not in run set | LV02-04 |
| 8 | 72 (94) | "This additional term can be interpreted as numerical diffusion that damps the instabilities arising in (4.19) and gives a method that can be shown to be stable for Courant number up to 1 (which is also the CFL limit for this three-point method)." | IN, merged | restates LV02-03; adds no claim |
| 9 | 72 (94) | Much more diffusion than needed; badly smeared results unless the grid is fine *(paraphrase)* | OUT (a) | computed results |

4.6: IN 2 (+1 merged), OUT (a) 5, OUT (b) 0.

#### 4.8 Upwind Methods (printed 72-73, PDF 94-95)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 72 (94) | The methods so far are centred, symmetric about the point *(paraphrase)* | OUT (a) | stencil shape, no kind |
| 2 | 72 (94) | Information propagates along characteristics; systems have several waves *(paraphrase, 2 sentences)* | OUT (a) | PDE |
| 3 | 72 (94) | It makes sense to use the solution structure for better fluxes *(paraphrase)* | OUT (a) | motivation |
| 4 | 72 (94) | This gives upwind methods; for scalar advection one-sided; next section *(paraphrase, 3 sentences)* | none | definitions, announcement |
| 5 | 73 (95) | For systems the upwind method uses both sides via characteristic decomposition *(paraphrase)* | OUT (a) | systems, no specific scheme |
| 6 | 73 (95) | Upwind methods for systems start in 4.10 *(paraphrase)* | none | announcement |

4.8: IN 0, OUT (a) 4, OUT (b) 0.

#### 4.9 The Upwind Method for Advection (printed 73-76, PDF 95-98)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 73 (95) | For u > 0 the flux through the left edge is set by Q_i-1 *(paraphrase)* | OUT (a) | exact solution |
| 2 | 73 (95) | This suggests (4.24) and gives the first-order upwind method (4.25) *(paraphrase)* | none | definition |
| 3 | 73 (95) | Rewritten with a one-sided difference; the centred (4.19) for comparison *(paraphrase)* | OUT (a) | identity of forms |
| 4 | 73 (95) | Upwind uses a one-sided approximation of q_x *(paraphrase)* | OUT (a) | description |
| 5 | 73 (95) | Grid-point view: q constant along characteristics, Q^{n+1} near q(x_i - u dt) *(paraphrase, 3 sentences, Fig. 4.4 caption)* | OUT (a) | PDE |
| 6 | 74 (96) | Linear interpolation gives (4.26) *(paraphrase)* | none | derivation |
| 7 | 74 (96) | This is the upwind method, by rearrangement *(paraphrase)* | OUT (a) | identity |
| 8 | 74 (96) | (4.27) is needed for the characteristic to fall between the points *(paraphrase)* | OUT (a) | condition of an interpolation argument |
| 9 | 74 (96) | "In fact, (4.27) must be satisfied in order for the upwind method to be stable, and also follows from the CFL condition." | IN, run set | LV02-05 |
| 10 | 74 (96) | "Note that if (4.27) is satisfied then (4.26) expresses Q^{n+1}_i as a convex combination of Q^n_i and Q^n_{i-1} (i.e., the weights are both nonnegative and sum to 1)." | IN, not in run set | LV02-06 |
| 11 | 74 (96) | This is a key fact in proving stability (8.3.4) *(paraphrase)* | OUT (a) | remark on a proof |
| 12 | 74-75 (96-97) | Finite volume view, Figs. 4.4(b), 4.5, the piecewise constant function advecting *(paraphrase, ~5 sentences and caption)* | none | set-up |
| 13 | 75 (97) | Averaging gives the same convex combination (4.26) *(paraphrase)* | OUT (a) | identity of two derivations |
| 14 | 75 (97) | Wave-propagation view, (4.28) *(paraphrase, 3 sentences)* | none | derivation |
| 15 | 75 (97) | This again results in (4.25) *(paraphrase)* | OUT (a) | identity |
| 16 | 75 (97) | For u < 0: flux (4.29), method (4.30), wave form (4.31) *(paraphrase, 3 sentences)* | none | definitions |
| 17 | 75 (97) | All interpretations carry over to u < 0 *(paraphrase)* | OUT (a) | identity |
| 18 | 75 (97) | "The method (4.31) is stable provided that −1 ≤ ū Δt/Δx ≤ 0. (4.32)" | IN, not in run set | LV02-07 |
| 19 | 75 (97) | (4.24) and (4.29) combine into (4.33), (4.34) *(paraphrase)* | OUT (a) | identity |
| 20 | 76 (98) | Combined wave form (4.35); useful for generalisation *(paraphrase, 2 sentences)* | none | definition, motivation |
| 21 | 76 (98) | Not all hyperbolic equations are in conservation form; examples *(paraphrase)* | OUT (a) | PDE |
| 22 | 76 (98) | Without a flux function (4.7) cannot be applied *(paraphrase)* | OUT (a) | general |
| 23 | 76 (98) | They can still be solved by generalised finite volume methods *(paraphrase)* | OUT (a) | general |
| 24 | 76 (98) | Waves at finite speeds; Riemann solutions are waves at constant speeds *(paraphrase, 2 sentences)* | OUT (a) | PDE |
| 25 | 76 (98) | 4.12 generalises (4.35); first, systems *(paraphrase, 2 sentences)* | none | announcement |

4.9: IN 3, OUT (a) 15, OUT (b) 0.

#### 4.11 The Numerical Flux Function for Godunov's Method (printed 78, PDF 100)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 78 (100) | We develop an easily implemented method from Algorithm 4.1 *(paraphrase)* | none | announcement |
| 2 | 78 (100) | As presented the algorithm seems cumbersome; the exact solution has discontinuities to integrate *(paraphrase, 2 sentences)* | OUT (a) | remark on implementation |
| 3 | 78 (100) | The Godunov flux is easy to determine; recall (4.5) *(paraphrase, 2 sentences)* | none | announcement |
| 4 | 78 (100) | q at the interface varies in time and is unknown *(paraphrase)* | OUT (a) | PDE |
| 5 | 78 (100) | With the piecewise constant q~ the interface value is constant over the step *(paraphrase, 2 sentences)* | OUT (a) | exact Riemann solution |
| 6 | 78 (100) | The Riemann solution is a similarity solution, constant along rays *(paraphrase)* | OUT (a) | PDE |
| 7 | 78 (100) | Denote Q^∨; define F = f(q^∨) (4.37) *(paraphrase)* | none | definition |
| 8 | 78 (100) | This gives a simple implementation for a general system; three bullets *(paraphrase)* | OUT (a) | identity of implementations |
| 9 | 78 (100) | Godunov's method is often presented in this form *(paraphrase)* | none | bibliographic |

4.11: IN 0, OUT (a) 5, OUT (b) 0.

#### 4.12 The Wave-Propagation Form of Godunov's Method (printed 78-82, PDF 100-104)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 78-79 (100-101) | Formulas for Godunov on linear systems analogous to (4.35) *(paraphrase)* | none | announcement |
| 2 | 79 (101) | Useful for systems not in conservation form *(paraphrase)* | OUT (a) | systems |
| 3 | 79 (101) | Fig. 4.7 and caption: three discontinuities in the cell *(paraphrase)* | OUT (a) | exact solution of a linear system |
| 4 | 79-80 (101-102) | Waves (4.38); effect of W^2 on the average; minus sign; adding effects; (4.39) *(paraphrase, ~8 sentences)* | none | derivation |
| 5 | 80 (102) | Which waves are used; general form (4.40), (4.41) *(paraphrase, 3 sentences)* | none | derivation, definitions |
| 6 | 80 (102) | The cell average is affected by right-going waves from x_{i-1/2} and left-going from x_{i+1/2} *(paraphrase)* | OUT (a) | stencil of a system scheme |
| 7 | 80 (102) | This generalises (4.35) *(paraphrase)* | OUT (a) | identity |
| 8 | 80 (102) | Understanding this is crucial; notation (4.42), (4.43), fluctuations *(paraphrase, 5 sentences)* | none | definitions |
| 9 | 80-81 (102-103) | Constant-coefficient case: W = alpha r, Lambda^±, A^±, A+ + A- = A, (4.47), (4.48) *(paraphrase)* | none | definitions, matrix algebra |
| 10 | 81 (103) | In the linear case fluctuations are matrix-vector products *(paraphrase)* | OUT (a) | identity |
| 11 | 81 (103) | Variable-coefficient and nonlinear cases need the general notation; (4.43) still usable *(paraphrase, 2 sentences)* | OUT (a) | systems, announcement |
| 12 | 81-82 (103-104) | Relation to the flux (4.37): (4.49)-(4.51) *(paraphrase)* | none | derivation |
| 13 | 82 (104) | This is exactly the expression (4.41) *(paraphrase)* | OUT (a) | identity of two forms |
| 14 | 82 (104) | General law: fluxes (4.52), (4.53) *(paraphrase)* | none | definitions |

4.12: IN 0, OUT (a) 7, OUT (b) 0.

#### 6.7 Total Variation (printed 109-110, PDF 131-132)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 109 (131) | How much to limit the slope; need a measure of oscillation: total variation *(paraphrase, 4 sentences)* | none | motivation |
| 2 | 109 (131) | Definitions (6.18)-(6.21); finiteness needs constant limits; distributional derivative *(paraphrase)* | none | definitions |
| 3 | 109 (131) | TV of the piecewise constant function equals TV(Q) *(paraphrase)* | OUT (a) | identity about functions |
| 4 | 109 (131) | The true advection solution keeps its total variation *(paraphrase)* | OUT (a) | PDE |
| 5 | 109 (131) | A numerical solution need not *(paraphrase)* | OUT (a) | general |
| 6 | 109 (131) | Oscillations would increase TV *(paraphrase)* | OUT (a) | general |
| 7 | 109 (131) | Definition 6.1 (TVD) | none | definition |
| 8 | 110 (132) | TV may stay constant; TVNI; Harten; renamed TVD *(paraphrase, 4 sentences)* | none | terminology, history |
| 9 | 110 (132) | A TVD method keeps initially monotone data monotone *(paraphrase)* | OUT (a) | property of all TVD methods; no kind for monotonicity preservation |
| 10 | 110 (132) | A discontinuity may smear but not oscillate *(paraphrase)* | OUT (a) | as row 9 |
| 11 | 110 (132) | This property is useful; Definition 6.2 *(paraphrase)* | none | definition |
| 12 | 110 (132) | Any TVD method is monotonicity-preserving (Exercise 6.3) *(paraphrase)* | OUT (a) | no kind |

6.7: IN 0, OUT (a) 7, OUT (b) 0.

#### 6.8 TVD Methods Based on the REA Algorithm (printed 110, PDF 132)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 110 (132) | How to derive a TVD method; the REA approach *(paraphrase, 2 sentences)* | none | motivation |
| 2 | 110 (132) | If the reconstruction satisfies (6.23), the method is TVD *(paraphrase, 2 sentences)* | OUT (a) | the class (REA methods with TV-nonincreasing reconstruction) is not one a class kind takes; its members are rows of 6.12 |
| 3 | 110 (132) | Evolution and averaging cannot increase TV *(paraphrase)* | OUT (a) | explanation (exact evolution and averaging operators) |
| 4 | 110 (132) | Evolve step (6.24) for advection *(paraphrase)* | OUT (a) | PDE |
| 5 | 110 (132) | TV is useful for nonlinear laws, whose solutions have nonincreasing TV *(paraphrase, 2 sentences)* | OUT (a) | PDE |
| 6 | 110 (132) | Averaging gives (6.25) (Exercise 6.4) *(paraphrase)* | OUT (a) | property of the averaging operator |
| 7 | 110 (132) | Combining shows TVD *(paraphrase)* | none | proof step of row 2 |

6.8: IN 0, OUT (a) 5, OUT (b) 0.

#### 6.11 Flux Limiters (printed 114-115, PDF 136-137)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 114 (136) | Lax-Wendroff is the basic second-order method; delta = dQ gives it *(paraphrase)* | OUT (a) | identity |
| 2 | 114 (136) | Other second-order methods have (6.32) with other delta *(paraphrase)* | OUT (a) | identity, order |
| 3 | 114 (136) | Slope limiters reinterpreted as flux limiters *(paraphrase)* | OUT (a) | identity |
| 4 | 114 (136) | (6.34)-(6.36); theta measures smoothness *(paraphrase, 3 sentences)* | none | definitions |
| 5 | 114 (136) | Smooth data: theta near 1 except at extrema; near discontinuities far from 1 *(paraphrase, 2 sentences)* | OUT (a) | properties of data |
| 6 | 114 (136) | phi is the flux-limiter function *(paraphrase)* | none | definition |
| 7 | 114 (136) | phi = 1 gives Lax-Wendroff, phi = 0 upwind *(paraphrase)* | OUT (a) | identity |
| 8 | 114 (136) | One might devise phi near 1 when smooth *(paraphrase)* | none | design |
| 9 | 114 (136) | Other smoothness measures exist; this framework gives simple formulas *(paraphrase, 2 sentences)* | OUT (a) | general |
| 10 | 114 (136) | phi(theta) = theta uses the upwind jump *(paraphrase, 2 sentences)* | none | derivation |
| 11 | 114 (136) | (6.32) with (6.37) reduces to Beam-Warming *(paraphrase)* | OUT (a) | identity |
| 12 | 114 (136) | Fromm's method from (6.38) *(paraphrase)* | OUT (a) | identity |
| 13 | 115 (137) | phi = 2 and phi = 2 theta; ingredients of slope limiters *(paraphrase, 2 sentences)* | OUT (a) | identity |
| 14 | 115 (137) | The lists (6.39a), (6.39b) of limiter functions for the methods *(paraphrase)* | OUT (a) | identities |
| 15 | 115 (137) | van Leer's limiter origin; other limiters; CLAWPACK's mthlim and philim.f *(paraphrase, 4 sentences)* | none | bibliographic, software |
| 16 | 115 (137) | The flux-limiter method (6.32) with (6.34); nu; forms (6.40), (6.41) *(paraphrase, 3 sentences)* | none | definitions |

6.11: IN 0, OUT (a) 10, OUT (b) 0.

#### 6.12 TVD Limiters (printed 115-118, PDF 137-140)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 115 (137) | "For simple limiters such as minmod, it is clear from the derivation as a slope limiter (Section 6.9) that the resulting method is TVD, since it is easy to check that (6.23) is satisfied." | IN, run set | LV02-08 |
| 2 | 115-116 (137-138) | Complicated limiters need an algebraic proof; Harten's theorem is the tool; references *(paraphrase, 3 sentences)* | none | announcement |
| 3 | 116 (138) | Theorem 6.1 (Harten): "Then TV(Q^{n+1}) ≤ TV(Q^n) provided the following conditions are satisfied: C^n_{i-1} ≥ 0 ∀i, D^n_i ≥ 0 ∀i, C^n_i + D^n_i ≤ 1 ∀i. (6.43)" (with its note) | IN, not in run set | LV02-09 |
| 4 | 116 (138) | Proof reference; apply to the flux limiter for u > 0; many rewrites; the obvious C, D *(paraphrase, 4 sentences)* | none | set-up |
| 5 | 116 (138) | The obvious choice cannot prove TVD; D < 0 when phi is near 1 *(paraphrase, 2 sentences)* | OUT (a) | about a proof route and a coefficient sign |
| 6 | 116 (138) | Rewrite with theta; C_{i-1} = ..., D = 0 *(paraphrase, 2 sentences)* | none | proof step |
| 7 | 117 (139) | Conditions hold provided 0 <= C_{i-1} <= 1 *(paraphrase)* | none | proof step |
| 8 | 117 (139) | "This in turn holds provided that the CFL condition 0 ≤ ν ≤ 1 holds, along with the bound \|φ(θ1)/θ1 − φ(θ2)\| ≤ 2 for all values of θ1, θ2. (6.44)" | IN, not in run set | LV02-10 |
| 9 | 117 (139) | For theta <= 0 (extremum) one should take phi = 0 to get a TVD method *(paraphrase)* | OUT (b) | "should" names no class of limiters with phi != 0 at theta <= 0 that fails; a spec would have to pick one |
| 10 | 117 (139) | For theta > 0 we want phi > 0 (slope sign) *(paraphrase)* | OUT (a) | design motivation |
| 11 | 117 (139) | Independence of theta1, theta2 forces (6.45) *(paraphrase)* | OUT (a) | an implication between conditions on phi |
| 12 | 117 (139) | Rewritten as (6.46) *(paraphrase)* | OUT (a) | identity |
| 13 | 117 (139) | "This defines the TVD region in the θ–φ plane: the curve φ(θ) must lie in this region, which is shown as the shaded region in Figure 6.6(a)." | IN, not in run set | LV02-11 |
| 14 | 117 (139) | Fig. 6.6 caption (a): "The shaded regions shows where function values must lie for the method to be TVD." | IN, merged | restates LV02-11 |
| 15 | 117 (139) | Caption (a): the second-order linear methods leave this region *(paraphrase)* | OUT (a) | geometric fact about phi; the TVD part is row 19 |
| 16 | 117 (139) | Caption (b): "The shaded region is the Sweby region of second-order TVD methods." | IN, not in run set | LV02-12 |
| 17 | 117 (139) | Captions (b)-(d): minmod on the lower boundary, superbee on the upper, MC smooth at phi = 1 *(paraphrase, 3 sentences)* | OUT (a) | geometry of limiter functions |
| 18 | 117-118 (139-140) | The figure also shows phi of (6.39a) for LW, BW, Fromm *(paraphrase)* | none | description |
| 19 | 118 (140) | "All of these functions lie outside the shaded region for some values of θ, and indeed these methods are not TVD." | IN, not in run set | LV02-13 |
| 20 | 118 (140) | Graphical analysis first by Sweby *(paraphrase)* | none | bibliographic |
| 21 | 118 (140) | A second-order method needs phi(1) = 1 *(paraphrase)* | OUT (a) | order of accuracy |
| 22 | 118 (140) | Sweby: best a convex combination of LW and BW *(paraphrase)* | OUT (a) | design advice |
| 23 | 118 (140) | Other choices over-compress, sine to square wave as with superbee *(paraphrase)* | OUT (a) | computed results |
| 24 | 118 (140) | This restriction gives Sweby's second-order region, Fig. 6.6(b) *(paraphrase)* | none | definition (its TVD statement is row 16) |
| 25 | 118 (140) | "The high-resolution limiter functions from (6.39b) are all seen to satisfy the constraints (6.46), and these limiters all give TVD methods." | IN, not in run set | LV02-14 |
| 26 | 118 (140) | Graphs; minmod lower, superbee upper boundary *(paraphrase, 2 sentences)* | OUT (a) | geometry |
| 27 | 118 (140) | Non-smoothness at theta = 1 is a switch of one-sided approximation *(paraphrase)* | OUT (a) | description |
| 28 | 118 (140) | Full second order needs phi smooth near 1, as MC; van Leer smoother *(paraphrase, 2 sentences)* | OUT (a) | accuracy |
| 29 | 118 (140) | Symmetry: symmetric data, symmetric reconstruction, requires (6.47) *(paraphrase, 3 sentences)* | OUT (a) | no kind for symmetry |
| 30 | 118 (140) | All (6.39b) limiters satisfy (6.47) *(paraphrase)* | OUT (a) | no kind |

6.12: IN 7 (+1 merged), OUT (a) 14, OUT (b) 1.

#### 8.3.4 1-Norm Stability of the Upwind Method (printed 147-148, PDF 169-170)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 147 (169) | The 1-norm is often used for conservation laws *(paraphrase)* | OUT (a) | practice |
| 2 | 147 (169) | Upwind (4.25) is stable in the 1-norm under (8.32) *(paraphrase)* | OUT (a) | an l1 stability bound; no kind states it (von Neumann is l2) |
| 3 | 147-148 (169-170) | (8.35), (8.36), triangle inequality, weights positive, sum *(paraphrase)* | none | proof steps |
| 4 | 148 (170) | This proves 1-norm stability *(paraphrase)* | none | conclusion of row 2 |
| 5 | 148 (170) | It works only under (8.32), both weights positive *(paraphrase)* | OUT (a) | about the proof |

8.3.4: IN 0, OUT (a) 3, OUT (b) 0.

#### 8.3.5 Total-Variation Stability for Nonlinear Methods (printed 148-149, PDF 170-171)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 148 (170) | For nonlinear methods (8.23) does not suffice for convergence *(paraphrase)* | OUT (a) | general |
| 2 | 148 (170) | Contractivity (8.21) suffices but is hard *(paraphrase)* | OUT (a) | general |
| 3 | 148 (170) | High-resolution methods are nonlinear even for advection *(paraphrase)* | OUT (a) | nonlinearity is no kind |
| 4 | 148 (170) | TV as a tool; Definition 8.1 (TVB); uniform bound; 12.12 announced *(paraphrase, 4 sentences)* | none | definitions |
| 5 | 148 (170) | TVD implies TVB with R = TV(Q^0) *(paraphrase)* | OUT (a) | TVB is no kind |
| 6 | 148 (170) | TVD therefore suffices for convergence *(paraphrase)* | OUT (a) | convergence |
| 7 | 148 (170) | Chapter 6's TVD methods all converge under the CFL condition, which TVD requires *(paraphrase)* | OUT (a) | convergence theorem |
| 8 | 149 (171) | A weaker condition suffices; (8.38) gives TVB *(paraphrase, 2 sentences)* | OUT (a) | no kind |

8.3.5: IN 0, OUT (a) 7, OUT (b) 0.

#### 9.11 Godunov's Method (printed 179-181, PDF 201-203)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 179 (201) | Godunov and other methods are easy to implement for heterogeneous acoustics *(paraphrase)* | OUT (a) | systems |
| 2 | 179 (201) | Cells carry rho_i, K_i; Riemann problems; two waves, speeds, (9.62) *(paraphrase)* | none | set-up |
| 3 | 180 (202) | Fluctuation form, (9.63) *(paraphrase)* | none | definition |
| 4 | 180 (202) | The equations are not in conservation form, not a flux-difference splitting, yet averages update properly *(paraphrase)* | OUT (a) | system, no kind |
| 5 | 180 (202) | The A^-(Q_i - Q_i-1) interpretation carries over to variable coefficients *(paraphrase, 2 sentences)* | OUT (a) | identity |
| 6 | 180 (202) | A_{i-1/2}, R, alpha, (9.64), Lambda, (9.65) *(paraphrase)* | none | definitions |
| 7 | 180-181 (202-203) | A_{i-1/2} equals the cell matrix if neighbours agree; a special average; near A(x) for smooth coefficients *(paraphrase, 3 sentences)* | OUT (a) | matrix identities |
| 8 | 181 (203) | Implementation uses waves, not A_{i-1/2}; rp1acv.f *(paraphrase, 3 sentences)* | none | implementation |

9.11: IN 0, OUT (a) 4, OUT (b) 0.

#### 10.4.2 TVD Time Stepping (printed 194-195, PDF 216-217)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 194 (216) | Care is needed in choosing the time stepping *(paraphrase)* | OUT (a) | general |
| 2 | 194 (216) | Higher-order methods applied blindly can be disastrous (Lax-Wendroff) *(paraphrase)* | OUT (a) | general |
| 3 | 194 (216) | 10.4.3 announced; time stepping must add no problems *(paraphrase)* | none | announcement |
| 4 | 194 (216) | TVD analysis of decoupled methods looks difficult *(paraphrase)* | OUT (a) | general |
| 5 | 194 (216) | The second step of (10.16) uses fluxes based on Q*; how to limit? *(paraphrase, 2 sentences)* | none | description, question |
| 6 | 194 (216) | Certain ODE methods give TVD methods if forward Euler is TVD *(paraphrase)* | OUT (b) | "certain" methods are not given |
| 7 | 194-195 (216-217) | If forward Euler (10.17) is TVD, a TVD Runge-Kutta method gives a TVD method *(paraphrase)* | OUT (b) | "TVD Runge-Kutta method" is defined by this property, not by stated coefficient conditions |
| 8 | 195 (217) | "The Runge–Kutta method (10.16) is not one of these special methods, but the following two-stage second-order Runge–Kutta method is, and is equally easy to apply:" | IN, run set | LV02-15 |
| 9 | 195 (217) | Two applications of L, two Riemann problems *(paraphrase)* | OUT (a) | cost |
| 10 | 195 (217) | "It is easy to verify that this method is TVD using the property (10.17), since we then have TV(Q*) ≤ TV(Q^n) and TV(Q**) ≤ TV(Q*), and hence TV(Q^{n+1}) ≤ 1/2[TV(Q^n) + TV(Q**)] ≤ 1/2[TV(Q^n) + TV(Q^n)] = TV(Q^n)." | IN, not in run set | LV02-16 |
| 11 | 195 (217) | Shu-Osher and Shu give more such methods and TVD multistep methods *(paraphrase)* | OUT (b) | the methods are not given |
| 12 | 195 (217) | See also; now called SSP *(paraphrase, 2 sentences)* | none | bibliographic, terminology |

10.4.2: IN 2, OUT (a) 4, OUT (b) 3.

#### 12.1 Godunov's Method (printed 227-229, PDF 249-251)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 227 (249) | Recall the Godunov flux F = f(Q^∨) *(paraphrase)* | none | definition |
| 2 | 228 (250) | Fig. 12.1 caption: five Riemann configurations *(paraphrase)* | OUT (a) | PDE |
| 3 | 228 (250) | Q^∨ is constant for t > t_n *(paraphrase)* | OUT (a) | PDE |
| 4 | 228 (250) | Notation *(paraphrase)* | none |  |
| 5 | 228 (250) | Convex f: one shock or rarefaction; nonconvex later *(paraphrase, 3 sentences)* | OUT (a) | PDE |
| 6 | 228 (250) | Five forms; Q^∨ mostly Q_i or Q_i-1 *(paraphrase, 2 sentences)* | OUT (a) | PDE |
| 7 | 228 (250) | Only the transonic rarefaction differs; occurs only if Q_i-1 < q_s < Q_i; value q_s *(paraphrase, 4 sentences)* | OUT (a) | PDE |
| 8 | 228 (250) | Names: stagnation, sonic point, transonic rarefaction; gas dynamics remark *(paraphrase, 3 sentences)* | none | names |
| 9 | 228 (250) | For f'' > 0 the Godunov flux is (12.2) *(paraphrase)* | none | definition |
| 10 | 228 (250) | If f' > 0 at both states Godunov reduces to first-order upwind (12.3) *(paraphrase)* | OUT (a) | identity of two schemes on some data |
| 11 | 229 (251) | Same for f' < 0; only a sign change is complicated *(paraphrase, 2 sentences)* | OUT (a) | identity |
| 12 | 229 (251) | (12.2) is written compactly as (12.4) *(paraphrase)* | OUT (a) | identity of two forms |
| 13 | 229 (251) | (12.4) holds for concave and nonconvex f *(paraphrase)* | OUT (a) | identity (Riemann solution) |
| 14 | 229 (251) | Stationary shock: Q^∨ ambiguous but the flux is well defined *(paraphrase, 3 sentences)* | OUT (a) | PDE, identity |

12.1: IN 0, OUT (a) 10, OUT (b) 0.

#### 12.5 The Lax-Friedrichs and Local Lax-Friedrichs Methods (printed 232-234, PDF 254-256)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 232-233 (254-255) | The LxF flux (12.11) has viscosity a = dx/dt, not vanishing at sonic points *(paraphrase)* | OUT (a) | description of a coefficient |
| 2 | 233 (255) | "As a result, this method always converges to the correct vanishing viscosity solution as the grid is refined; see Section 12.7." | IN, not in run set | LV02-17 |
| 3 | 233 (255) | Fig. 12.3 caption; LxF on the transonic test *(paraphrase, 2 sentences)* | OUT (a) | computed results |
| 4 | 233 (255) | More dissipative than Godunov *(paraphrase)* | OUT (a) | comparison of computed results |
| 5 | 233 (255) | Stair-step pattern, even-odd decoupling explained *(paraphrase, 4 sentences)* | OUT (a) | computed results, stencil |
| 6 | 233 (255) | Staggered-grid view (10.5) *(paraphrase)* | none | cross-reference |
| 7 | 233 (255) | Improvement: local a, (12.12), (12.13) *(paraphrase)* | none | definition |
| 8 | 233 (255) | For convex f, a = max(\|f'(Q_i-1)\|, \|f'(Q_i)\|) *(paraphrase)* | OUT (a) | identity |
| 9 | 233 (255) | Rusanov's method, also called LLF *(paraphrase)* | none | names |
| 10 | 233 (255) | "It can be shown that this is sufficient viscosity to make the method converge to the vanishing-viscosity solution; see Section 12.7." | IN, not in run set | LV02-18 |
| 11 | 234 (256) | Under the CFL condition \|f'\| dt/dx <= 1 *(paraphrase)* | none | restates the CFL condition (used as convention) |
| 12 | 234 (256) | LxF's uniform viscosity is sufficient but over-smears *(paraphrase)* | OUT (a) | comparison |
| 13 | 234 (256) | Fig. 12.3(b) shows LLF *(paraphrase)* | OUT (a) | computed results |
| 14 | 234 (256) | Murman's method (12.14) *(paraphrase)* | none | definition |
| 15 | 234 (256) | "Unlike the LLF scheme, solutions generated with this method may fail to satisfy the entropy condition because a_{i−1/2} vanishes for the case of a stationary expansion shock." | IN, not in run set | LV02-19 |
| 16 | 234 (256) | It is (12.5) with (12.8) in another form (Exercise 12.1) *(paraphrase)* | OUT (a) | identity |
| 17 | 234 (256) | CLAWPACK implementation (12.15) *(paraphrase)* | none | software |

12.5: IN 3, OUT (a) 8, OUT (b) 0.

#### 12.6 The Engquist-Osher Method (printed 234-235, PDF 256-257)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 234 (256) | (12.5) with (12.8) is Godunov with shock solutions even when entropy-violating *(paraphrase)* | OUT (a) | identity of two schemes |
| 2 | 234 (256) | EO always assumes a rarefaction: (12.16); the ± parts *(paraphrase, 3 sentences)* | none | definition |
| 3 | 234-235 (256-257) | The flux in three forms (12.17) *(paraphrase)* | OUT (a) | identity |
| 4 | 235 (257) | Without a sign change, the usual upwind fluxes *(paraphrase)* | OUT (a) | identity |
| 5 | 235 (257) | Sonic rarefaction gives f(q_s) *(paraphrase)* | OUT (a) | identity |
| 6 | 235 (257) | Transonic shock: (12.18), the triple-valued solution *(paraphrase, 3 sentences)* | OUT (a) | identity, explanation |
| 7 | 235 (257) | "This flux is still consistent with the conservation law, however, and by assuming the rarefaction structure, the entropy condition is always satisfied." | IN, not in run set | LV02-20 |
| 8 | 235 (257) | Extension to systems: the Osher scheme *(paraphrase)* | OUT (a) | systems |

12.6: IN 1, OUT (a) 6, OUT (b) 0.

#### 12.7 E-schemes (printed 235, PDF 257)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 235 (257) | Osher's E-scheme definition (12.19) *(paraphrase)* | none | definition |
| 2 | 235 (257) | Godunov with (12.4) is clearly an E-scheme *(paraphrase)* | OUT (a) | no kind states the E-scheme inequality |
| 3 | 235 (257) | Godunov is the limiting case: (12.20) *(paraphrase)* | OUT (a) | equivalence, no kind |
| 4 | 235 (257) | Any E-scheme is TVD for small enough Courant number (Exercise 12.3) *(paraphrase)* | OUT (b) | "sufficiently small" gives no bound, and no class kind takes the E-schemes |
| 5 | 235 (257) | "Osher [349] proves that E-schemes are convergent to the entropy-satisfying weak solution." | IN, not in run set | LV02-21 |
| 6 | 235 (257) | Godunov, LxF, LLF and EO are E-schemes *(paraphrase)* | OUT (a) | no kind |
| 7 | 235 (257) | E-schemes are at most first-order accurate *(paraphrase)* | OUT (a) | order of accuracy |

12.7: IN 1, OUT (a) 4, OUT (b) 1.

#### 12.8 High-Resolution TVD Methods (printed 235-237, PDF 257-259)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 235 (257) | The methods so far are first order, not useful alone *(paraphrase)* | OUT (a) | accuracy |
| 2 | 235-236 (257-258) | Building blocks; Godunov extended: (12.21), (12.22); W~ a limited wave *(paraphrase, 4 sentences)* | none | definitions |
| 3 | 236 (258) | "Note that the method remains conservative with such a modification, which is crucial in solving nonlinear conservation laws (see Section 12.9)." | IN, not in run set | LV02-22 |
| 4 | 236 (258) | "It is also possible to prove that the resulting method will be TVD provided that one of the TVD limiters presented in Section 6.9 is used." | IN, not in run set | LV02-23 |
| 5 | 236 (258) | Important: confidence with shocks; TVD gives stability and convergence (12.12) *(paraphrase, 2 sentences)* | OUT (a) | motivation, convergence |
| 6 | 236 (258) | Valid only for scalar laws; systems less proved *(paraphrase, 2 sentences)* | OUT (a) | general |
| 7 | 236 (258) | Proof under restricted conditions; reference; monotone data, f' > 0 *(paraphrase, 3 sentences)* | none | set-up |
| 8 | 236 (258) | Similar near extrema and sonic points with more care *(paraphrase)* | OUT (a) | no scheme or condition given |
| 9 | 236 (258) | Time-step restriction (12.23) *(paraphrase)* | none | assumption (convention of LV02-23) |
| 10 | 236 (258) | It can be relaxed to CFL 1 with some modification of the method *(paraphrase)* | OUT (b) | the modified method is not given |
| 11 | 236-237 (258-259) | The REA proof: reconstruction, exact evolution, modified law with piecewise linear f^, Fig. 12.4, shocks not reaching the boundary, local advection at speed s, extreme points *(paraphrase, ~14 sentences and caption)* | none | proof of row 4 |
| 12 | 237 (259) | Goodman and LeVeque; Morton *(paraphrase, 2 sentences)* | none | bibliographic |

12.8: IN 2, OUT (a) 4, OUT (b) 1.

#### 12.9 The Importance of Conservation Form (printed 237-239, PDF 259-261)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 237 (259) | Conservative form was derived in 4.1 *(paraphrase)* | none |  |
| 2 | 237 (259) | "Using a method in this form guarantees that the discrete solution will be conservative in the sense that (4.8) will be satisfied." | IN, not in run set | LV02-24 |
| 3 | 237-238 (259-260) | The integral form is fundamental for weak solutions and RH conditions *(paraphrase)* | OUT (a) | PDE |
| 4 | 238 (260) | A conservative method might be more successful *(paraphrase)* | OUT (a) | general |
| 5 | 238 (260) | Conservative methods are essential for weak solutions *(paraphrase)* | OUT (a) | general |
| 6 | 238 (260) | Nonconservative methods can fail, as illustrated *(paraphrase)* | OUT (a) | general; the instance is row 12 |
| 7 | 238 (260) | "With conservative methods, one has the satisfaction of knowing that if the method converges to some limiting function as the grid is refined, then this function is a weak solution." | IN, not in run set | LV02-25 |
| 8 | 238 (260) | Explained and proved in 12.10 (Lax-Wendroff theorem) *(paraphrase)* | none | cross-reference |
| 9 | 238 (260) | 12.11: the limit satisfies the entropy condition if the method satisfies a discrete one *(paraphrase)* | OUT (a) | the class (discrete entropy inequality) is not one a kind takes |
| 10 | 238 (260) | For Burgers with u > 0 Godunov is the conservative upwind (12.24); the quasilinear form gives (12.25) *(paraphrase, 2 sentences)* | OUT (a) | identity of two schemes for u > 0; (12.25) a definition |
| 11 | 238 (260) | Both first order and comparable on smooth solutions *(paraphrase)* | OUT (a) | accuracy, computed results |
| 12 | 238 (260) | "When the solution contains a shock wave, the method (12.25) fails to converge to a weak solution of the conservation law." | IN, not in run set | LV02-26 |
| 13 | 238 (260) | Fig. 12.5: (12.24) slightly smeared about the right location *(paraphrase, 2 sentences)* | OUT (a) | computed results |
| 14 | 238 (260) | "We can easily see that it must be, since the method has the discrete conservation property (4.8)." | IN, not in run set | LV02-27 |
| 15 | 238-239 (260-261) | (12.25)'s results violate (4.8) and converge to a non-weak discontinuous function *(paraphrase, 2 sentences)* | OUT (a) | report of computed results |
| 16 | 238 (260) | Fig. 12.5 caption *(paraphrase)* | none |  |
| 17 | 239 (261) | Equivalent laws (11.34), (11.35): same smooth, different weak solutions *(paraphrase, 3 sentences)* | OUT (a) | PDE |
| 18 | 239 (261) | A method consistent with one is consistent with both; cannot converge to both *(paraphrase, 3 sentences)* | OUT (a) | truncation-sense consistency across two PDEs; no kind |
| 19 | 239 (261) | A nonconservative method from the quasilinear form gives no reason to expect the right solution *(paraphrase)* | OUT (a) | general |
| 20 | 239 (261) | (12.25) rewritten as (12.26) *(paraphrase)* | OUT (a) | identity |
| 21 | 239 (261) | Apart from the last term it is (12.24) *(paraphrase)* | OUT (a) | identity |
| 22 | 239 (261) | The last term approximates (1/2) dt dx (u_x)^2; vanishes for smooth, not for shocks *(paraphrase, 3 sentences)* | OUT (a) | modified-equation reasoning |
| 23 | 239 (261) | "Just as in the derivation of the weak form of the entropy inequality (11.51), this term can give a finite contribution in the limit, leading to a different shock speed." | IN, not in run set | LV02-28 |
| 24 | 239 (261) | The last term as a singular source *(paraphrase)* | OUT (a) | interpretation |
| 25 | 239 (261) | "This leads to a change in the shock speed as discussed in Section 17.12." | IN, merged | restates LV02-28 |
| 26 | 239 (261) | See [203] *(paraphrase)* | none | bibliographic |

12.9: IN 5 (+1 merged), OUT (a) 16, OUT (b) 0.

#### 12.12.4 Total-Variation Stability (printed 249-252, PDF 271-274)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 249 (271) | Bound the total variation for compactness *(paraphrase)* | none | motivation |
| 2 | 249 (271) | (12.48) is compact; bounded-TV sequences have convergent subsequences; 1-norm bounded *(paraphrase, 2 sentences)* | OUT (a) | function spaces |
| 3 | 249 (271) | Bound in x and t: (12.49) *(paraphrase)* | none | definition |
| 4 | 249 (271) | (12.50) is compact in L_{1,T} *(paraphrase)* | OUT (a) | mathematics |
| 5 | 249 (271) | For piecewise constant functions (12.51), (12.52) *(paraphrase, 2 sentences)* | OUT (a) | identity |
| 6 | 249 (271) | Definition 12.2 (TV-stable) | none | definition |
| 7 | 249 (271) | Bounded support holds for explicit methods with compact data and fixed dt/dx (finite speed) *(paraphrase, 2 sentences)* | OUT (a) | no kind |
| 8 | 249-250 (271-272) | For conservative methods a 1D TV bound suffices *(paraphrase)* | OUT (a) | restates Theorem 12.2 |
| 9 | 250 (272) | Theorem 12.2 *(paraphrase)* | OUT (a) | TV-stability is no kind |
| 10 | 250 (272) | Lemma 1 *(paraphrase, with announcement)* | OUT (a) | an L1 bound on time differences; no kind |
| 11 | 250-251 (272-273) | Proofs of Theorem 12.2 and Lemma 1 *(paraphrase)* | none | proofs |
| 12 | 251 (273) | Ready for the convergence theorem *(paraphrase)* | none | announcement |
| 13 | 251 (273) | Theorem 12.3 (convergence) *(paraphrase)* | OUT (a) | convergence theorem |
| 14 | 251 (273) | Proof *(paraphrase)* | none | proof |
| 15 | 251-252 (273-274) | Other convergence proofs; several dimensions; systems: special cases only *(paraphrase, 3 sentences)* | OUT (a) | general |

12.12.4: IN 0, OUT (a) 9, OUT (b) 0.

#### Totals (LeVeque 2002)

IN 28 (4.4: 2; 4.6: 2; 4.9: 3; 6.12: 7; 10.4.2: 2; 12.5: 3; 12.6: 1; 12.7: 1; 12.8: 2; 12.9: 5), plus 4 "IN,
merged" rows that add no claim (4.6 row 8, 6.12 row 14, 12.9 row 25, and the 'Unlike the LLF scheme' clause inside
12.5 row 15, which is part of LV02-19's sentence). OUT (a) 169, OUT (b) 6 (6.12 row 9; 10.4.2 rows 6, 7, 11; 12.7 row
4; 12.8 row 10). Sections with no IN: 4.8, 4.11, 4.12, 6.7, 6.8, 6.11, 8.3.4, 8.3.5, 9.11, 12.1, 12.12.4.

Round-robin order for the run cap (first IN of each section in page order, then the second, ...): LV02-01 (4.4),
LV02-03 (4.6), LV02-05 (4.9), LV02-08 (6.12), LV02-15 (10.4.2) are the first five.

## Toro 2009

### Toro 2009 (E. F. Toro, Riemann Solvers and Numerical Methods for Fluid Dynamics, Springer, 3rd ed. 2009), block toroA

Read as page images (Read tool) from the scanned PDF; every IN quote below was checked by eye against the page image.
PDF page = printed page + 28 throughout the pages read. Provisional claim ids `toroA-NN` (page order). Formulas in plain
text; OUT sentences paraphrased.

#### 5.2.1 The First Order Upwind Scheme (printed 168-172, PDF 196-200)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 168 (PDF 196) | Replace the central difference by a one-sided one; two choices (5.14), (5.15) *(paraphrase)* | none | set-up |
| 2 | 168 (PDF 196) | Only one of the two gives a useful scheme *(paraphrase)* | OUT (a) | which choice is "useful" is no claim kind |
| 3 | 168 (PDF 196) | The right choice depends on the sign of a *(paraphrase)* | OUT (a) | no specific scheme property |
| 4 | 168 (PDF 196) | For a > 0, (5.14) with (5.9) gives (5.16) *(paraphrase)* | none | definition of (5.16) |
| 5 | 168 (PDF 196) | "A von-Neumann stability analysis of (5.16) gives \|\|A\|\|^2 = (1 - c)^2 + 2c(1 - c) cos(theta) + c^2, from which it follows that the scheme is stable if the CFL number c lies between zero and unity; it is conditionally stable with stability condition 0 <= c <= 1. (5.17)" | IN, run set | TORO-01 |
| 6 | 168 (PDF 196) | The CFL number depends on a, dx, dt; a is given, dx chosen, dt is the remaining freedom *(paraphrase, 3 sentences)* | none | set-up |
| 7 | 168 (PDF 196) | The restriction (5.17) on c restricts dt; dt cannot be chosen at will *(paraphrase)* | OUT (a) | restatement of (5.17) as a statement about dt |
| 8 | 168 (PDF 196) | (5.16) is called the first order upwind method, due to Courant, Isaacson and Rees (CIR scheme) *(paraphrase)* | none | name |
| 9 | 168 (PDF 196) | Its key feature is differencing according to the sign of a *(paraphrase)* | OUT (a) | description, no kind |
| 10 | 168 (PDF 196) | Physics and mathematics of the PDE are linked to the discretisation *(paraphrase)* | OUT (a) | motivation |
| 11 | 168 (PDF 196) | Meaning of "upwind"; upwind side is left for a > 0, right for a < 0 *(paraphrase)* | none | definition |
| 12 | 169 (PDF 197) | "This gives the downwind scheme u_i^{n+1} = u_i^n - c(u_{i+1}^n - u_i^n), (5.18) which can easily be checked to be unconditionally unstable." | IN, not in run set | TORO-02 (negated) |
| 13 | 169 (PDF 197) | A useful one-sided scheme must difference according to the sign of a *(paraphrase)* | OUT (a) | general, no specific scheme |
| 14 | 169 (PDF 197) | For negative a the upwind scheme is (5.18) *(paraphrase)* | none | definition |
| 15 | 169 (PDF 197) | Notation a+, a- (5.19), definition of \|a\| *(paraphrase)* | none | notation |
| 16 | 169 (PDF 197) | For any a, a+ >= 0 and a- <= 0; cases a >= 0 and a <= 0 *(paraphrase)* | OUT (a) | property of numbers, not of a scheme |
| 17 | 169 (PDF 197) | Courant numbers c+, c- (5.20); general upwind form (5.21) *(paraphrase)* | none | definitions |
| 18 | 169 (PDF 197) | For a >= 0 (5.21) is (5.16), for a <= 0 it is (5.18) *(paraphrase)* | OUT (a) | identity between two forms of a scheme |
| 19 | 169 (PDF 197) | Splitting the difference generalises to systems *(paraphrase)* | OUT (a) | announcement about systems |
| 20 | 169 (PDF 197) | "Now the stability condition for the upwind scheme (5.21) is 0 <= \|c\| <= 1. (5.22)" | IN, not in run set | TORO-03 |
| 21 | 169 (PDF 197) | Stencil (Fig. 5.3), numerical domain of dependence, generally different from the true one *(paraphrase, 4 sentences)* | OUT (a) | definitions; the comparison of domains is no kind |
| 22 | 169 (PDF 197) | One can relate the scheme and its stability condition to the PDE *(paraphrase)* | none | announcement |
| 23 | 169-170 (PDF 197-198) | The exact solution is constant along characteristics, (5.23) *(paraphrase)* | OUT (a) | property of the PDE |
| 24 | 170 (PDF 198) | Only grid values are available, so u(x_p) cannot be set unless c = 1 *(paraphrase)* | OUT (a) | remark on the derivation |
| 25 | 170 (PDF 198) | Linear interpolation between x_{i-1} and x_i, distance d, interpolant evaluated at x_p *(paraphrase)* | none | derivation |
| 26 | 170 (PDF 198) | This is exactly (5.16), which is thus a linear interpolation scheme *(paraphrase)* | OUT (a) | identity between two forms of a scheme |
| 27 | 170-171 (PDF 198-199) | For stability the grid speed dx/dt must exceed a; the numerical domain of dependence must contain the true one *(paraphrase, 2 sentences)* | OUT (b) | the "only if" direction (unstable for c > 1) would need a CFL range the source does not state; the "if" direction is row 5 |
| 28 | 171 (PDF 199) | "A truncation error analysis reveals that the CIR scheme is first-order accurate in space and time." | IN, not in run set | TORO-04 |
| 29 | 171 (PDF 199) | Modified equation (5.24) with numerical viscosity (5.25) *(paraphrase)* | OUT (a) | no claim kind states a modified equation |
| 30 | 171 (PDF 199) | (5.24) is the equation actually solved, to second order *(paraphrase)* | OUT (a) | modified-equation statement |
| 31 | 171 (PDF 199) | The viscous term causes artificial (numerical) viscosity *(paraphrase)* | OUT (a) | no kind |
| 32 | 171 (PDF 199) | alpha_cir vanishes when dx = 0 or \|c\| = 1; \|c\| = 1 is academic, impossible for non-linear systems *(paraphrase, 3 sentences)* | OUT (a) | property of a formula; practice |
| 33 | 171 (PDF 199) | a = 0 resolves stationary discontinuities perfectly *(paraphrase)* | OUT (a) | quality of computed solutions |
| 34 | 171 (PDF 199) | alpha_cir > 0 smears discontinuities and clips extrema *(paraphrase)* | OUT (a) | behaviour of computed solutions |
| 35 | 171 (PDF 199) | This disadvantage is common to first order methods except the Random Choice Method *(paraphrase)* | OUT (a) | no specific scheme property of a kind |
| 36 | 171 (PDF 199) | (5.21) belongs to the class (5.26); CIR coefficients (5.27) *(paraphrase)* | none | definitions |
| 37 | 171 (PDF 199) | "Under the CFL stability condition (5.22) we see that b_k >= 0, for all k, (5.28) i.e. all coefficients (5.27) are positive or zero." | IN, not in run set | TORO-05 |
| 38 | 172 (PDF 200) | Definition 5.1 (Monotone Schemes), (5.29) | none | definition |
| 39 | 172 (PDF 200) | Monotone schemes form the basis of modern schemes for conservation laws *(paraphrase)* | OUT (a) | motivation |
| 40 | 172 (PDF 200) | "Monotone schemes are, however, at most first-order accurate; high-order extensions are studied in Chaps. 13, 14 and 16." | IN, not in run set | TORO-06 (the second clause is an announcement) |

5.2.1: IN 6 (rows 5, 12, 20, 28, 37, 40); OUT (a) 21; OUT (b) 1 (row 27).

#### 5.3.2 Godunov's First-Order Upwind Method (printed 177-180, PDF 205-208)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 177 (PDF 205) | Godunov is credited with the first conservative extension of CIR to non-linear systems *(paraphrase)* | OUT (a) | history |
| 2 | 177 (PDF 205) | For f = au Godunov's scheme reduces to CIR *(paraphrase)* | OUT (a) | identity between two schemes |
| 3 | 177 (PDF 205) | "Godunov's first-order upwind method is a conservative method of the form (5.42), where the intercell numerical fluxes f_{i+1/2} are computed by using solutions of local Riemann problems." | IN, run set | TORO-07 (see `unsure`: partly a description of the method) |
| 4 | 177 (PDF 205) | Piecewise constant data; the local Riemann problem RP(u_i, u_{i+1}) *(paraphrase)* | none | set-up |
| 5 | 177 (PDF 205) | The local Riemann problem may be solved analytically *(paraphrase)* | OUT (a) | property of the PDE |
| 6 | 177 (PDF 205) | What is needed is a way to get the global solution at n + 1 *(paraphrase)* | none | announcement |
| 7 | 177-178 (PDF 205-206) | First version: average the two local Riemann solutions over cell i; (5.48), (5.49), Fig. 5.6, (5.50) *(paraphrase)* | none | definition |
| 8 | 178 (PDF 206) | Integration between A and D; each solution has its own local frame *(paraphrase)* | none | derivation |
| 9 | 178 (PDF 206) | To evaluate the integral, impose c = a dt/dx <= 1/2 (5.51) *(paraphrase)* | none | condition of the derivation |
| 10 | 179 (PDF 207) | Lengths l_AB, l_BC and the two integrals *(paraphrase)* | none | proof steps |
| 11 | 179 (PDF 207) | (5.50) becomes (5.52), identical to CIR (5.16) for a > 0 *(paraphrase)* | OUT (a) | identity between two forms of a scheme |
| 12 | 179 (PDF 207) | "The conservative character of the Godunov method is self evident: the updated solution is obtained by integral averaging, a conservative process, of local exact solutions of the conservation law." | IN, not in run set | TORO-08 |
| 13 | 179 (PDF 207) | Exercise 5.5 (the approach gives CIR for negative a); Solution 5.6 *(paraphrase)* | OUT (a) | identity between two schemes |
| 14 | 179 (PDF 207) | The second version leads to (5.42), is easier in practice and avoids the restrictive (5.51) *(paraphrase)* | OUT (a) | comparison of two derivations; no CFL range is stated for the second version |
| 15 | 179-180 (PDF 207-208) | (5.53)-(5.58): integral form, intercell fluxes as time averages; (5.59) Godunov flux *(paraphrase)* | none | derivation and definition |
| 16 | 180 (PDF 208) | This defines the second version for a general scalar law *(paraphrase)* | none |  |
| 17 | 180 (PDF 208) | For f = au, a > 0, the fluxes (5.60) reproduce CIR *(paraphrase)* | OUT (a) | identity |
| 18 | 180 (PDF 208) | The second version is the one mostly used in practice *(paraphrase)* | OUT (a) | practice |
| 19 | 180 (PDF 208) | Exercise 5.7 (second version gives CIR for a < 0); Solution 5.8 *(paraphrase)* | OUT (a) | identity |

5.3.2: IN 2 (rows 3, 12); OUT (a) 9; OUT (b) 0.

#### 5.3.3 Godunov's Method for Burgers's Equation (printed 181-184, PDF 209-212)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 181 (PDF 209) | Apply Godunov's method (second version, (5.59)) to Burgers (5.61) *(paraphrase)* | none | set-up |
| 2 | 181 (PDF 209) | The Riemann solution is a shock if u_i > u_{i+1}, else a rarefaction; (5.62) *(paraphrase)* | OUT (a) | property of the PDE |
| 3 | 181 (PDF 209) | The flux needs u_{i+1/2}(0); identify the wave patterns *(paraphrase)* | none |  |
| 4 | 181 (PDF 209) | For Burgers there are five possibilities (Fig. 5.7) *(paraphrase)* | OUT (a) | property of the PDE |
| 5 | 181-182 (PDF 209-210) | Names of the cases: shock, supersonic left/right, transonic (sonic) rarefaction, sonic point *(paraphrase)* | none | definitions |
| 6 | 182 (PDF 210) | (5.63): the Godunov state for Burgers *(paraphrase)* | none | definition (convention, see in_toroA.json) |
| 7 | 182 (PDF 210) | Godunov's method can also use approximate Riemann solutions *(paraphrase)* | OUT (a) | no kind |
| 8 | 182 (PDF 210) | Reference to van Leer; two issues remain (boundaries, time step) *(paraphrase)* | none |  |
| 9 | 182 (PDF 210) | Boundary Conditions: interior cells, boundary fluxes, fictitious cells *(paraphrase, 5 sentences)* | none | set-up |
| 10 | 182 (PDF 210) | Fictitious states depend on the physics *(paraphrase)* | OUT (a) | no kind |
| 11 | 182 (PDF 210) | Transmissive conditions (5.64) *(paraphrase)* | none | definition |
| 12 | 182-183 (PDF 210-211) | These conditions cause no disturbance at the boundaries; waves pass through *(paraphrase)* | OUT (a) | boundary behaviour, no kind |
| 13 | 183 (PDF 211) | Name "transparent"/"transmissive" *(paraphrase)* | none |  |
| 14 | 183 (PDF 211) | The choice of dt is related to the scheme's stability condition *(paraphrase)* | OUT (a) | general |
| 15 | 183 (PDF 211) | For Godunov's method (CIR here) dt depends on the restriction on c *(paraphrase)* | OUT (a) | refers to (5.22) without a new statement |
| 16 | 183 (PDF 211) | Non-linear problems have many wave speeds and Courant numbers *(paraphrase)* | OUT (a) | no kind |
| 17 | 183 (PDF 211) | Second version assumes a constant interface value: fastest wave travels at most one cell *(paraphrase)* | none | assumption of the derivation |
| 18 | 183 (PDF 211) | Maximum Courant number C_cfl = dt S_max/dx (5.65), 0 < C_cfl <= 1; names; dt from (5.66) *(paraphrase)* | none | definitions (convention) |
| 19 | 183 (PDF 211) | Estimating S_max is crucial *(paraphrase)* | OUT (a) |  |
| 20 | 183 (PDF 211) | Bad choices can make the scheme crash *(paraphrase)* | OUT (a) | no specific property |
| 21 | 183-184 (PDF 211-212) | Burgers speeds; interface speed (5.67); S_max (5.68) *(paraphrase)* | none | definitions |
| 22 | 184 (PDF 212) | dt from (5.66) *(paraphrase)* | none |  |
| 23 | 184 (PDF 212) | With a linearised condition \|c\| <= 1 one usually takes C_cfl = 0.9 *(paraphrase)* | OUT (a) | practice |
| 24 | 184 (PDF 212) | FORTRAN listing in Sect. 5.6 *(paraphrase)* | none |  |

5.3.3: IN 0; OUT (a) 11; OUT (b) 0.

#### 5.3.4 Conservative Form of Difference Schemes (printed 184-187, PDF 212-215)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 184 (PDF 212) | Conventional schemes can often be put in conservation form *(paraphrase)* | OUT (a) | no specific scheme |
| 2 | 184 (PDF 212) | It is a matter of finding an intercell flux *(paraphrase)* | none |  |
| 3 | 184 (PDF 212) | Lax-Friedrichs for linear advection is (5.69) *(paraphrase)* | none | recalls a definition |
| 4 | 184 (PDF 212) | (5.42) with the flux (5.70) reproduces Lax-Friedrichs *(paraphrase)* | OUT (a) | identity between two forms of a scheme |
| 5 | 184 (PDF 212) | "Therefore, at least for the linear advection equation, one can recast the Lax-Friedrichs scheme in conservative form." | IN, run set | TORO-09 |
| 6 | 184 (PDF 212) | Lax-Friedrichs as an integral average (5.71), (5.72) *(paraphrase)* | OUT (a) | identity |
| 7 | 184 (PDF 212) | Exercise 5.9 (exact integration of (5.71) gives (5.69)); Solution 5.10 *(paraphrase)* | OUT (a) | identity |
| 8 | 185 (PDF 213) | Remark 5.11: the Lax-Friedrichs value is a weighted average of a Riemann solution at dt/2 *(paraphrase)* | OUT (a) | identity |
| 9 | 185 (PDF 213) | Lax-Friedrichs is upwind biased: the upwind weight is larger *(paraphrase)* | OUT (a) | "upwind biased" is no kind |
| 10 | 185 (PDF 213) | Extension of (5.71) to systems (5.73), (5.74) *(paraphrase)* | none | definition |
| 11 | 185 (PDF 213) | With an exact Riemann solver one could implement it *(paraphrase)* | OUT (a) |  |
| 12 | 185 (PDF 213) | The author implemented it; results indistinguishable from the conventional scheme *(paraphrase)* | OUT (a) | report of experiments |
| 13 | 185 (PDF 213) | (5.74) has no advantage, costs more, of no practical use *(paraphrase)* | OUT (a) |  |
| 14 | 185 (PDF 213) | A stochastic evaluation gives a random choice method *(paraphrase)* | OUT (a) |  |
| 15 | 185 (PDF 213) | Integral form (5.75) and its evaluation *(paraphrase)* | none | derivation |
| 16 | 185 (PDF 213) | Algebra gives the conservative Lax-Friedrichs scheme for systems (5.76), (5.77) *(paraphrase)* | OUT (a) | identity between two forms (systems) |
| 17 | 186 (PDF 214) | (5.77) is the conventional flux for systems; no Riemann problem needed; compare (5.55) *(paraphrase, 3 sentences)* | OUT (a) |  |
| 18 | 186 (PDF 214) | "The Lax-Wendroff scheme (5.34) as applied to the linear advection equation may also be written in conservation form (5.42)." | IN, not in run set | TORO-10 |
| 19 | 186 (PDF 214) | The intercell flux is f = (1 + c)/2 (a u_i) + (1 - c)/2 (a u_{i+1}) *(paraphrase)* | OUT (a) | the flux formula of row 18 (identity of two forms) |
| 20 | 186 (PDF 214) | A weighted average of the left and right fluxes *(paraphrase)* | OUT (a) |  |
| 21 | 186 (PDF 214) | For linear advection it also equals f(u^{n+1/2}) with a mean state *(paraphrase)* | OUT (a) | identity |
| 22 | 186 (PDF 214) | Non-linear generalisation (5.78); systems version, called WAF, studied later *(paraphrase)* | none | definitions |
| 23 | 186 (PDF 214) | Integral-form version (5.79), the two-step Richtmyer scheme; no Riemann problem needed *(paraphrase)* | OUT (a) | name and remark |
| 24 | 187 (PDF 215) | Remark 5.12: both schemes have two formulations; Riemann-based and conventional; both used in practice *(paraphrase, 6 sentences)* | OUT (a) |  |
| 25 | 187 (PDF 215) | "Verify that the Fromm scheme (5.37) as applied to the linear advection equation in (5.7), for positive a, can be written in conservation form (5.42) with numerical flux f^FR_{i+1/2} = -(1/4)(1 - c) f_{i-1} + f_i + (1/4)(1 - c) f_{i+1}, where c is the Courant number." | IN, not in run set | TORO-11 |
| 26 | 187 (PDF 215) | Solution 5.14 (left to the reader) | none |  |
| 27 | 187 (PDF 215) | Exercise 5.15: the Warming-Beam flux for a > 0 is (1/2)(c - 1) f_{i-1} + (1/2)(3 - c) f_i *(paraphrase)* | OUT (a) | identity between two forms; conservation is presupposed, not stated |
| 28 | 187 (PDF 215) | Solution 5.16 | none |  |
| 29 | 187 (PDF 215) | Remark 5.17: the Warming-Beam flux follows from (5.78) for 1 <= c <= 2; extension by Toro and Billett *(paraphrase)* | OUT (a) | identity |
| 30 | 187 (PDF 215) | Exercise 5.18 (Warming-Beam flux for a < 0, -2 <= c <= -1); Solution 5.19 *(paraphrase)* | OUT (a) | identity |

5.3.4: IN 3 (rows 5, 18, 25); OUT (a) 20; OUT (b) 0.

#### 7.3.1 Review of the Lax-Friedrichs Scheme (printed 244-245, PDF 272-273)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 244 (PDF 272) | Lax-Friedrichs for linear advection, (7.10), (7.11) *(paraphrase)* | none | recalls a definition |
| 2 | 244-245 (PDF 272-273) | It equals the integral average (7.12) of RP(u_{i-1}, u_{i+1}) (7.13) *(paraphrase)* | OUT (a) | identity |
| 3 | 245 (PDF 273) | See Fig. 7.6 | none |  |
| 4 | 245 (PDF 273) | The value is a weighted average of a Riemann solution at dt/2 *(paraphrase)* | OUT (a) | identity |
| 5 | 245 (PDF 273) | Two peculiarities: u_i is not used, averaging time is dt/2 *(paraphrase)* | OUT (a) | description, no kind |

7.3.1: IN 0; OUT (a) 3; OUT (b) 0.

#### 10.2.1 The Godunov Flux (printed 317-318, PDF 345-346)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 317 (PDF 345) | Godunov flux (10.3) for the Riemann problem (10.4) *(paraphrase)* | none | definition |
| 2 | 317-318 (PDF 345-346) | Fig. 10.1 and (10.5), (10.6): Euler Riemann structure, variables *(paraphrase)* | none | set-up |
| 3 | 318 (PDF 346) | x/t = 0 is the t-axis *(paraphrase)* | none |  |
| 4 | 318 (PDF 346) | Caption: five wave families for the split 3D Euler equations *(paraphrase)* | OUT (a) | property of the PDE |
| 5 | 318 (PDF 346) | Chapter 9 approximations; aim: approximate the flux directly (HLL) *(paraphrase)* | none | announcement |

10.2.1: IN 0; OUT (a) 1; OUT (b) 0.

#### 11.1.1 The Exact Riemann Problem and the Godunov Flux (printed 346-347, PDF 374-375)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 346 (PDF 374) | IBVP (11.1), conservative formula (11.2); assume a solution exists *(paraphrase)* | none | set-up |
| 2 | 346-347 (PDF 374-375) | Godunov flux (11.3), Riemann problem (11.4), Fig. 11.1, (11.5) *(paraphrase)* | none | definitions |
| 3 | 347 (PDF 375) | The star region holds the unknowns; x/t = 0 gives the Godunov flux *(paraphrase)* | OUT (a) | property of the Riemann problem |
| 4 | 347 (PDF 375) | (11.6); recap of Chapters 4, 6, 9; aim of the chapter *(paraphrase)* | none |  |

11.1.1: IN 0; OUT (a) 1; OUT (b) 0.

#### 13.5.1 Monotone Schemes (printed 440-443, PDF 468-471)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 440 (PDF 468) | Monotone schemes are a useful class; Definition 13.35, (13.63), (13.64) *(paraphrase)* | none | definition |
| 2 | 441 (PDF 469) | The definition is equivalent to order preservation (13.65) *(paraphrase)* | OUT (a) | equivalence of two definitions for every scheme; no kind |
| 3 | 441 (PDF 469) | (13.65) is the discrete version of a property of exact solutions *(paraphrase)* | OUT (a) | property of the PDE |
| 4 | 441 (PDF 469) | Monotone schemes mimic a basic property of exact solutions *(paraphrase)* | OUT (a) | motivation |
| 5 | 441 (PDF 469) | Next, a useful property *(paraphrase)* | none |  |
| 6 | 441 (PDF 469) | "Given the data set {u_i^n}, if the solution set {u_i^{n+1}} is obtained with a monotone method (13.63) then max_i{u_i^{n+1}} <= max_i{u_i^n}; min_i{u_i^{n+1}} >= min_i{u_i^n}. (13.66)" (Theorem 13.36) | IN, run set | TORO-12 |
| 7 | 441 (PDF 469) | Proof of Theorem 13.36 | none | proof |
| 8 | 441 (PDF 469) | Consequence (13.67): max and min bounded over all time levels *(paraphrase)* | OUT (a) | the all-steps form for a class; no class kind with induction |
| 9 | 441 (PDF 469) | No new extrema, so no spurious oscillations *(paraphrase)* | OUT (a) | oscillations are no kind |
| 10 | 441 (PDF 469) | In computed monotone solutions minima rise and maxima fall: clipping, a disadvantage; Figs. 5.10, 5.11 *(paraphrase, 3 sentences)* | OUT (a) | report of experiments |
| 11 | 441 (PDF 469) | Consequence (13.68): each new value lies between min and max of the data *(paraphrase)* | IN, merged | restates row 6 (TORO-12); no extra claim |
| 12 | 441 (PDF 469) | Why (13.68) follows; what it says *(paraphrase)* | none | proof step |
| 13 | 441 (PDF 469) | The next result is for all three-point schemes *(paraphrase)* | none |  |
| 14 | 442 (PDF 470) | Theorem 13.37: a monotone three-point conservative scheme has a flux non-decreasing in its first and non-increasing in its second argument (13.70) *(paraphrase)* | OUT (a) | the conclusion (monotone flux) is no claim kind |
| 15 | 442 (PDF 470) | Proof of Theorem 13.37 | none |  |
| 16 | 442 (PDF 470) | Example 13.38: the Lax-Friedrichs flux for a general law *(paraphrase)* | none | definition (convention) |
| 17 | 442 (PDF 470) | Applying (13.70) shows monotonicity provided -1 <= dt lambda_max(u)/dx <= 1 *(paraphrase)* | IN, merged | the condition of row 18 (TORO-13) |
| 18 | 442 (PDF 470) | "That is, provided the CFL stability condition is enforced properly, the Lax Friedrichs method is monotone, when applied to non-linear scalar conservation laws (13.10)." | IN, not in run set | TORO-13 |
| 19 | 442-443 (PDF 470-471) | Exercise 13.39 (derive conditions for the FORCE flux to be monotone for Burgers); Solution 13.40 *(paraphrase)* | OUT (b) | the conditions are not stated |
| 20 | 443 (PDF 471) | Next, a result for linear schemes *(paraphrase)* | none |  |
| 21 | 443 (PDF 471) | Theorem 13.41: a linear scheme (13.71) is monotone iff all b_k >= 0 *(paraphrase)* | OUT (a) | equivalence of two properties for every linear scheme; no kind |
| 22 | 443 (PDF 471) | Proof of Theorem 13.41 | none |  |
| 23 | 443 (PDF 471) | "Note that the first-order upwind scheme (see Table 13.1) is always monotone, whereas the Lax-Wendroff method is not monotone." | IN, not in run set | TORO-14 |
| 24 | 443 (PDF 471) | "As a matter of fact, none of the second-order accurate schemes, whose coefficients b_k are listed in Table 13.1, is monotone." | IN, not in run set | TORO-15 (negated) |
| 25 | 443 (PDF 471) | "Show that the Godunov first-order centred method [217], see Table 13.1, is non-monotone for the range of Courant numbers 0 <= \|c\| <= 1/2 and is monotone for the range 1/2 <= \|c\| <= (1/2) sqrt(2)." (Exercise 13.43; Solution 13.44 left to the reader) | IN, not in run set | TORO-16 |

13.5.1: IN 5 (rows 6, 18, 23, 24, 25; rows 11 and 17 merged, not counted); OUT (a) 8; OUT (b) 1 (row 19).

#### 13.5.3 Monotone Schemes and Godunov's Theorem (printed 447-448, PDF 475-476)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 447 (PDF 475) | Empirically, linear second-order schemes beat first-order ones on smooth problems *(paraphrase)* | OUT (a) | report of experiments |
| 2 | 447 (PDF 475) | Near high gradients they produce spurious oscillations *(paraphrase)* | OUT (a) | experiments |
| 3 | 447 (PDF 475) | Monotone methods avoid those oscillations *(paraphrase)* | OUT (a) | experiments; no kind |
| 4 | 447 (PDF 475) | Their disadvantage is limited accuracy *(paraphrase)* | OUT (a) | experiments |
| 5 | 447 (PDF 475) | Godunov's theorem shows accuracy and monotonicity conflict for linear schemes *(paraphrase)* | IN, merged | restates row 7 (TORO-17) |
| 6 | 447 (PDF 475) | The result applies to (13.1) and linear schemes (13.5) *(paraphrase)* | none |  |
| 7 | 447 (PDF 475) | "There are no monotone, linear schemes (13.5) for (13.1) of second or higher order of accuracy." (Theorem 13.51) | IN, run set | TORO-17 |
| 8 | 447-448 (PDF 475-476) | Proof: s_q, (13.80)-(13.83); equality only if all b_k = 0 or c = -k_0 (integer Courant numbers); proved for 0 <= \|c\| <= 1 *(paraphrase)* | none | proof |
| 9 | 448 (PDF 476) | Integer Courant numbers above 1 are only of theoretical interest *(paraphrase)* | OUT (a) | practice |
| 10 | 448 (PDF 476) | Remark 13.52: monotone schemes are at most first-order accurate *(paraphrase)* | IN, merged | restates row 7 |
| 11 | 448 (PDF 476) | First-order methods are too inaccurate; look for other classes; the key is the fixed coefficients *(paraphrase, 4 sentences)* | OUT (a) |  |

13.5.3: IN 1 (row 7); OUT (a) 6; OUT (b) 0.

#### 13.6 Total Variation Diminishing (TVD) Methods, text before 13.6.1 (printed 451-452, PDF 479-480)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 451 (PDF 479) | The real issue is convergence *(paraphrase)* | OUT (a) |  |
| 2 | 451-452 (PDF 479-480) | Convergence proofs for non-linear systems rely on non-linear stability and compactness *(paraphrase)* | OUT (a) |  |
| 3 | 452 (PDF 480) | Bounded total variation gives compact sets *(paraphrase)* | OUT (a) | analysis |
| 4 | 452 (PDF 480) | Definition of TV stable methods *(paraphrase)* | none |  |
| 5 | 452 (PDF 480) | TV stable methods converge *(paraphrase)* | OUT (a) | convergence theorem |
| 6 | 452 (PDF 480) | TVD (TVNI) methods are a subclass; references; we study TVD methods *(paraphrase)* | none | definition |

13.6 (before 13.6.1): IN 0; OUT (a) 4; OUT (b) 0.

#### 13.6.1 The Total Variation (printed 452-453, PDF 480-481)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 452 (PDF 480) | Definition (13.91); reference *(paraphrase)* | none |  |
| 2 | 452 (PDF 480) | For smooth u, (13.91) equals (13.92) *(paraphrase)* | OUT (a) | analysis |
| 3 | 452 (PDF 480) | (13.92) holds for discontinuous u in the distribution sense *(paraphrase)* | OUT (a) | analysis |
| 4 | 452 (PDF 480) | TV at fixed time; mesh-function TV (13.93) *(paraphrase)* | none | definitions |
| 5 | 452 (PDF 480) | Finite TV needs u = 0 or constant at infinity *(paraphrase)* | OUT (a) |  |
| 6 | 452 (PDF 480) | Consider Fig. 13.10 again *(paraphrase)* | none |  |
| 7 | 452 (PDF 480) | The Lax-Wendroff result has more TV than the exact one; oscillatory solutions have large TV *(paraphrase, 2 sentences)* | OUT (a) | report of an experiment |
| 8 | 452 (PDF 480) | Of the solutions shown, Lax-Friedrichs has the smallest TV *(paraphrase)* | OUT (a) | experiment |
| 9 | 452 (PDF 480) | "It is easy to see that as time evolves the total variation of the Lax-Friedrichs solution will decrease; the total variation of the exact solution of the linear advection equation (13.1) will remain constant." | IN, not in run set | TORO-18 (the second clause is about the PDE, not covered) |
| 10 | 452-453 (PDF 480-481) | Properties (i), (ii) of exact solutions; hence (13.94); references *(paraphrase)* | OUT (a) | property of the PDE |
| 11 | 453 (PDF 481) | This is the property schemes should mimic *(paraphrase)* | OUT (a) | motivation |

13.6.1: IN 1 (row 9); OUT (a) 7; OUT (b) 0.

#### 13.6.2 TVD and Monotonicity Preserving Schemes (printed 453-456, PDF 481-484)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 453 (PDF 481) | Scheme (13.95); Definition 13.59 (TVD) *(paraphrase)* | none | definitions |
| 2 | 453 (PDF 481) | Consequence (13.97): TV(u^n) <= ... <= TV(u^0) *(paraphrase)* | OUT (a) | follows from the definition for every TVD scheme; no class kind |
| 3 | 453 (PDF 481) | Definition 13.60 (monotonicity preserving) | none |  |
| 4 | 453 (PDF 481) | An important result follows; proof omitted *(paraphrase)* | none |  |
| 5 | 453 (PDF 481) | "In general, the set S_mon of monotone schemes is contained in the set S_tvd of TVD schemes and this in turn is contained in the set S_mpr of monotonicity preserving schemes, that is S_mon ⊆ S_tvd ⊆ S_mpr. (13.98)" (Theorem 13.61) | IN, not in run set | TORO-19 |
| 6 | 454 (PDF 482) | Proof: see Harten | none |  |
| 7 | 454 (PDF 482) | For linear schemes, monotone equals monotonicity preserving, as the next theorem states *(paraphrase)* | none | announcement of row 8 |
| 8 | 454 (PDF 482) | Theorem 13.62: a linear scheme is monotonicity preserving iff all b_k >= 0 *(paraphrase)* | OUT (a) | monotonicity preservation is no kind; an equivalence for every linear scheme |
| 9 | 454 (PDF 482) | Proof of Theorem 13.62, (13.99), (13.100) | none |  |
| 10 | 454 (PDF 482) | Remark 13.63: a linear scheme is monotone iff b_k >= 0 *(paraphrase)* | OUT (a) | equivalence for every linear scheme |
| 11 | 454 (PDF 482) | So for linear schemes monotone = monotonicity preserving = TVD *(paraphrase)* | OUT (a) | equivalence for every linear scheme; no kind |
| 12 | 454 (PDF 482) | Remark 13.64: TVD is the most useful class, allows convergence proofs and construction of schemes *(paraphrase, 3 sentences)* | OUT (a) |  |
| 13 | 455 (PDF 483) | Harten's class (13.101), data-dependent coefficients *(paraphrase)* | none | definition |
| 14 | 455 (PDF 483) | "For any scheme of the form (13.101) to solve (13.10), a sufficient condition for the scheme to be TVD is that the coefficients satisfy C_{i+1/2} >= 0; D_{i+1/2} >= 0, 0 <= C_{i+1/2} + D_{i+1/2} <= 1. (13.102)" (Theorem 13.65, Harten) | IN, not in run set | TORO-20 |
| 15 | 455-456 (PDF 483-484) | Proof of Theorem 13.65, (13.103), (13.104) | none |  |
| 16 | 456 (PDF 484) | Remark 13.66: the conditions used in the proof are equivalent, after shifting, to (13.102) *(paraphrase)* | OUT (a) | remark on the proof |
| 17 | 456 (PDF 484) | Remark 13.67: coefficients may be data dependent; so the theorem covers non-linear schemes, circumvents Godunov's theorem, helps construct high-resolution schemes *(paraphrase, 4 sentences)* | OUT (a) |  |
| 18 | 456 (PDF 484) | Remark 13.68: TVB schemes allow a controlled TV increase; references *(paraphrase)* | OUT (a) | no specific scheme |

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

Conventions read outside the sections (for readings only): (13.11) conservative scheme; (13.73)-(13.74) the
alpha-family of WAF-type fluxes (p. 443-444, PDF 471-472); Definition 13.53 and Proposition 13.55, data
compatibility (13.84)-(13.85) (pp. 449-450, PDF 477-478); Definitions 13.59-13.60, Theorem 13.61 (S_mon in S_tvd in
S_mpr), Theorem 13.65 (Harten, (13.101)-(13.102)) (pp. 453-456, PDF 481-484). WAF limiter phi and flux limiter psi
are related by phi = 1 - (1 - |c|) psi ((13.166), p. 473); with low-order Godunov upwind and high-order Lax-Wendroff,
Toro's psi-scheme (13.130)-(13.138), a > 0, is exactly the checker's Sweby form G_j = nu u_j + nu(1 - nu)/2
phi(r_j)(u_j+1 - u_j), r_j = (u_j - u_j-1)/(u_j+1 - u_j) ((13.157), a > 0).

#### 13.7.1 TVD Version of the WAF Method (printed pp. 456-464, PDF 484-492)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 456 (PDF 484) | *(paraphrase)* Recalls the motivating example of 13.5.2: flux (13.73) has a free parameter alpha; fixed values reproduce familiar schemes | OUT (a) | identity of schemes (a family reproducing named schemes) |
| 2 | 456 (PDF 484) | *(paraphrase)* One may make alpha a data-dependent function constrained by a TVD requirement to get non-linear oscillation-free second-order schemes; this is the approach followed here for the basic WAF scheme | none | motivation, announcement |
| 3 | 457 (PDF 485) | *(paraphrase)* introduces phi and rewrites the WAF flux as (13.105); "Compare with (13.73)." | none | definition |
| 4 | 457 (PDF 485) | "Three particular choices of φ are φ = \|c\| (which leads to the Lax–Wendroff method), φ = s ≡ sign(a) = sign(c) (which produces the Godunov first order upwind method) and φ = −s (which gives the downwind method, unconditionally unstable)." | IN, merged | TORO-21: its kind-covered part (phi = -s gives the downwind method, unconditionally unstable) restates TORO-02 ((5.18)) of the same book; adds no claim (merged after reading; ADDENDUM_1B_FV.md, 5.2) |
| 5 | 457 (PDF 485) | *(paraphrase)* the purpose is to find ranges for phi giving a TVD WAF scheme; based on the extreme cases phi is restricted to -1 <= phi <= 1 (13.106); other bounds possible; intercell fluxes (13.107); for each interface a value phi_i+1/2 is sought | none | set-up |
| 6 | 457 (PDF 485) | *(paraphrase)* instead of Harten's theorem the slightly stronger data compatibility condition (13.85) is imposed | OUT (a) | a comparison of two conditions; data compatibility is not a claim kind |
| 7 | 457-458 (PDF 485-486) | *(paraphrase)* a > 0 assumed; substitution gives (13.108) with r (13.109); applying (13.85) gives (13.110); for a < 0 the same with \|c\| and r of (13.111); hence (13.112) with r of (13.113) | none | derivation steps |
| 8 | 458 (PDF 486) | *(paraphrase)* r is the ratio of upwind to local change; Fig. 13.12; r is a flow parameter; phi = phi(r, \|c\|) (13.114); the argument \|c\| is sometimes omitted | none | definitions |
| 9 | 458-459 (PDF 486-487) | *(paraphrase)* two inequalities (13.115), (13.116) with lower bound L in [-1, \|c\|] chosen; L sets how much downwinding is allowed (L = -1 full, L = 0 none); adding them gives (13.112); the left and right inequalities split into cases (13.117)-(13.120) | none | set-up and derivation |
| 10 | 460 (PDF 488) | *(paraphrase)* Fig. 13.13 shows the TVD regions satisfying (13.115)-(13.116); there is a region for r < 0 and one for r > 0; L determines the left region, which for one value of L coalesces to the line phi = 1 (Godunov upwind) | OUT (a) | description of a region in the (r, phi) plane, not a property of a scheme |
| 11 | 460 (PDF 488) | *(paraphrase)* any fixed phi gives a scheme with a numerical viscosity alpha_phi (Sect. 5.2) | OUT (a) | numerical viscosity: no claim kind |
| 12 | 460 (PDF 488) | *(paraphrase)* for \|c\| <= phi <= 1 the numerical viscosity is positive (spreading of discontinuities, clipping of extrema); for L <= phi <= \|c\| it is negative (steepening) | OUT (a) | 2 sentences: sign of numerical viscosity and qualitative behaviour; no kind |
| 13 | 460 (PDF 488) | *(paraphrase)* phi = \|c\| adds no numerical viscosity and is the Lax-Wendroff method | OUT (a) | identity of two schemes |
| 14 | 460 (PDF 488) | *(paraphrase)* a limiter phi(r, \|c\|) can be built anywhere in the TVD region and any choice gives an oscillation-free scheme (13.11) with flux (13.105), the only restriction being phi(1, \|c\|) = \|c\| (13.121) | OUT (b) | a class claim, but the region's bounds depend on \|c\| and on the free L; `tvd_limiter_class` takes bounds in r only, for every nu in [0, nu_max]; "oscillation-free" is the data-compatibility property, not TVD |
| 15 | 460 (PDF 488) | *(paraphrase)* (13.121) ensures second-order accuracy for r near 1 | OUT (a) | accuracy |
| 16 | 460-461 (PDF 488-489) | *(paraphrase)* scope for imagination; five WAF limiters (13.122)-(13.126) are given | none | definitions |
| 17 | 461 (PDF 489) | *(paraphrase)* each WAF limiter corresponds to a known flux limiter (ULTRABEE, SUPERBEE, VANLEER, VANALBADA, MINBEE, Sect. 13.7.2); analogous names are given; the list of correspondences with references | OUT (a) | 3 sentences: correspondences (identities) between two forms; no kind |
| 18 | 461 (PDF 489) | *(paraphrase)* Fig. 13.14 illustrates SUPERA | none | figure pointer |
| 19 | 461 (PDF 489) | *(paraphrase)* phi_ua does not satisfy the second-order requirement (13.121) | OUT (a) | an accuracy requirement; no kind |
| 20 | 462 (PDF 490) | *(paraphrase)* Numerical Experiments: test problems, a = 1, C_cfl = 0.8, output times, initial data (13.127), meshes, which schemes are shown in Figs. 13.15-13.18 | none | set-up |
| 21 | 462 (PDF 490) | *(paraphrase)* for smooth data over a short time Lax-Wendroff (WAF without TVD) is excellent and the TVD versions offer no improvement | OUT (a) | report of computed results |
| 22 | 463 (PDF 491) | *(paraphrase)* Godunov upwind smooths extrema through its numerical viscosity | OUT (a) | report of computed results |
| 23 | 463 (PDF 491) | *(paraphrase)* of the TVD results ULTRAA is worst; it misses the second-order point, adds negative viscosity, steepens and squares; it is unsuitable for smooth solutions | OUT (a) | 3 sentences: experiment report and accuracy remark |
| 24 | 463 (PDF 491) | *(paraphrase)* the other TVD results are very satisfactory; SUPERA tends to square near extrema, a known feature; VANLEER and MINA are similar | OUT (a) | 4 sentences: experiment report |
| 25 | 463 (PDF 491) | *(paraphrase)* "Compare the results ..." pointer | none |  |
| 26 | 463 (PDF 491) | *(paraphrase)* at t = 10 Lax-Wendroff shows dispersive lag, unacceptable for long times; Godunov's viscosity grows with the number of steps; SUPERA, VANLEER, MINA acceptable, ULTRAA unacceptable; SUPERA squares, VANLEER and MINA show viscosity near extrema | OUT (a) | 7 sentences: experiment report |
| 27 | 463 (PDF 491) | *(paraphrase)* main conclusion: SUPERA and VANLEER best, also for non-linear systems (Chap. 14) | OUT (a) | experiment report |
| 28 | 463 (PDF 491) | *(paraphrase)* Fig. 13.17 has two discontinuities and a short output time | none |  |
| 29 | 463 (PDF 491) | *(paraphrase)* the linear schemes give the worse results: Lax-Wendroff resolves fronts sharply with spurious oscillations; Godunov upwind avoids oscillations but smears fronts | OUT (a) | 3 sentences: report of computed results (no kind is claimed for a computed picture) |
| 30 | 463 (PDF 491) | *(paraphrase)* the limitations of these linear methods motivate TVD methods, which have the best features of both | OUT (a) | 2 sentences: motivation, no specific scheme |
| 31 | 463 (PDF 491) | *(paraphrase)* in Fig. 13.17 ULTRAA is best; even/odd step pattern of its discontinuities; the other limiters satisfactory | OUT (a) | 4 sentences: experiment report |
| 32 | 463 (PDF 491) | *(paraphrase)* the larger the limiter within the TVD region, the more numerical viscosity; MINA has the most, explaining its smearing | OUT (a) | numerical viscosity; experiment |
| 33 | 463-464 (PDF 491-492) | *(paraphrase)* Fig. 13.18 (1250 steps) exposes the limits of Lax-Wendroff and Godunov; all TVD results superior, ULTRAA best then SUPERA, VANLEER, MINA; practical solutions mix smooth parts and discontinuities; SUPERA and VANLEER best | OUT (a) | 4 sentences: experiment report |
| 34 | 464 (PDF 492) | *(paraphrase)* extension to systems in Chap. 14 | none | pointer |
| 35 | 465-468 (PDF 493-496) | captions of Figs. 13.15-13.18 *(paraphrase)*: numerical vs exact solutions for Tests 1 and 2 at t = 1, 10 for the six schemes | none | captions of experiments |

13.7.1: **IN 1 (row 4), OUT (a) 20 (rows 1, 6, 10, 11, 12, 13, 15, 17, 19, 21, 22, 23, 24, 26, 27, 29, 30, 31, 32, 33), OUT (b) 1 (row 14).**

#### 13.7.2 The General Flux-Limiter Approach (printed pp. 464, 469, PDF 492, 497)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 464 (PDF 492) | *(paraphrase)* the flux limiter approach is a well established way to build high-order TVD schemes [refs] | OUT (a) | history; no specific scheme |
| 2 | 464 (PDF 492) | *(paraphrase)* it needs a high-order flux (accuracy >= 2) and a low-order flux of a monotone first-order scheme; model law (13.128), scheme (13.129), TVD flux (13.130) with a limiter phi to be found; general two-point forms (13.131) | none | set-up, definitions |
| 3 | 464 (PDF 492) | *(paraphrase)* choice (13.132) gives the Godunov upwind flux | OUT (a) | identity of two forms of a flux |
| 4 | 464 (PDF 492) | *(paraphrase)* choice (13.133) gives the FORCE flux and (13.134) the Lax-Friedrichs flux (see (13.17), Table 13.2) | OUT (a) | identities of two forms |
| 5 | 464, 469 (PDF 492, 497) | *(paraphrase)* a two-point high-order flux must be the Lax-Wendroff flux, (13.135) | OUT (a) | uniqueness under an accuracy requirement; no kind |
| 6 | 469 (PDF 497) | *(paraphrase)* so beta_0, beta_1 are fixed and alpha_0, alpha_1 general; substitution gives (13.136) and the scheme (13.137) | none | derivation |
| 7 | 469 (PDF 497) | *(paraphrase)* next section specialises | none | announcement |

13.7.2: **IN 0, OUT (a) 4, OUT (b) 0.**

#### 13.7.3 TVD Upwind Flux Limiter Schemes (printed pp. 469-474, PDF 497-502)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 469 (PDF 497) | *(paraphrase)* low-order flux Godunov upwind, high-order Lax-Wendroff; the derivation relies on upwind directions; limiters now written psi(r) | none | set-up |
| 2 | 469 (PDF 497) | *(paraphrase)* a > 0: coefficients (13.138); rewritten as (13.139); Harten's condition (13.102) gives (13.140) | none | derivation steps toward (13.152)-(13.157) |
| 3 | 469-470 (PDF 497-498) | *(paraphrase)* a global constraint psi_B <= psi <= psi_T (13.141) is imposed, rewritten (13.142); two inequalities (13.143) reproduce (13.140); their analysis gives psi_L (13.144)-(13.145) and psi_R (13.146)-(13.147); with these one can draw the TVD region for a > 0 | none | derivation |
| 4 | 470-471 (PDF 498-499) | *(paraphrase)* a < 0: scheme (13.148), Harten's condition (13.149), constraint (13.150), conditions (13.151), identical to (13.143) with \|c\| | none | derivation |
| 5 | 471 (PDF 499) | *(paraphrase)* hence (13.141)-(13.147) hold for both signs with \|c\|; the limiter at a general interface satisfies (13.152)-(13.156), r as (13.157) | OUT (b) | the region's bounds psi_L, psi_R depend on \|c\| and on free psi_B, psi_T; `tvd_limiter_class` bounds are functions of r only, for every nu in [0, nu_max] |
| 6 | 471 (PDF 499) | *(paraphrase)* psi_B and psi_T determine psi_L, psi_R and the region; Fig. 13.19 shows it for (13.158); as for WAF, the bounds depend on which boundary schemes one wants | none | set-up |
| 7 | 471 (PDF 499) | *(paraphrase)* the choice (13.159) psi_B = 0, psi_T = 2/(1 - \|c\|) allows every scheme between Godunov upwind and downwind | OUT (a) | "allows" a set of schemes: a statement about a region, no kind |
| 8 | 471 (PDF 499) | *(paraphrase)* then the region for r < 0 is the single line psi = 0 (Godunov upwind for negative r) | OUT (a) | geometry of a region |
| 9 | 472 (PDF 500) | caption of Fig. 13.19 *(paraphrase)*: general TVD region for flux limiter schemes based on Godunov upwind and Lax-Wendroff | none | caption |
| 10 | 472 (PDF 500) | "The Sweby TVD region [470] is reproduced if we take ψ_T = 2 ≤ 2/(1 − \|c\|), ∀c; ψ_B = 0 (13.160) and replace 2/\|c\| by 2 in ψ_R." | IN, not in run set | TORO-22 |
| 11 | 472 (PDF 500) | caption of Fig. 13.20: "Sweby's TVD Region, a special case of that shown in Fig. 13.19. Here the bottom and top boundaries are 0 and 2 respectively, so that the TVD region and limiters are independent of CFL number" | IN, merged | restates TORO-22 (no extra claim) |
| 12 | 472-473 (PDF 500-501) | *(paraphrase)* "See Fig. 13.20." Five flux limiters are given: ULTRABEE (13.161), SUPERBEE (13.162), VANLEER (13.163), VANALBADA (13.164), MINBEE or MINMOD (13.165) | none | definitions |
| 13 | 473 (PDF 501) | "Fig. 13.21 illustrates four of these flux limiters constructed from Sweby's TVD region, namely: ULTRABEE, SUPERBEE, VANLEER and MINBEE." | IN, not in run set | TORO-23 |
| 14 | 473 (PDF 501) | *(paraphrase)* these are related to the WAF limiters (13.122)-(13.126); there is a direct correspondence phi = 1 - (1 - \|c\|) psi (13.166), so each conventional limiter has a WAF counterpart and vice versa | OUT (a) | 3 sentences: identities between two forms |
| 15 | 474 (PDF 502) | caption of Fig. 13.21: "Four flux limiter functions constructed from TVD region of Fig. 13.20: ULTRABEE, SUPERBEE, VANLEER and MINBEE." (then "Compare with WAF limiter of Fig. 13.14") | IN, merged | restates TORO-23 |

13.7.3: **IN 2 (rows 10, 13; rows 11, 15 merged, no extra claim), OUT (a) 3 (rows 7, 8, 14), OUT (b) 1 (row 5).**

#### 13.7.4 TVD Centred Flux Limiter Schemes (printed pp. 474-480, PDF 502-508)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 474 (PDF 502) | *(paraphrase)* follows 13.7.2 with a centred low-order flux (general alpha_0, alpha_1) and Lax-Wendroff high-order flux | none | set-up |
| 2 | 474 (PDF 502) | *(paraphrase)* TVD conditions for centred schemes are presented first | none | announcement |
| 3 | 474 (PDF 502) | *(paraphrase)* they generalise the data compatibility conditions of 13.5.5 and the necessary conditions of Harten's theorem | OUT (a) | relation between conditions; no kind |
| 4 | 474 (PDF 502) | *(paraphrase)* scheme written as (13.167), C and D data-dependent; r_i (13.168); R_i^(s) (13.169); a result with sufficient conditions follows [538] | none | definitions, announcement |
| 5 | 475 (PDF 503) | *(paraphrase)* Theorem 13.69: (13.167) for (13.128) is TVD if -eps_R/r_i <= R_i^(s) <= eps_L for r_i > 0 (13.170) and 0 <= R_i^(s) <= 1 - eps_0 - eps_0/r_i for r_i < 0 (13.171), with 0 <= eps_L, eps_0, eps_R <= 1 (13.172) | OUT (b) | the conditions bound a per-cell ratio R_i^(s) = C - D/r_i by functions of the data ratio r_i; `tvd_incremental_form` takes per-interface C, D meeting conditions on interface quantities, with no data ratio; writing r_i in would be our invention. see the note under the totals |
| 6 | 475 (PDF 503) | *(paraphrase)* proof (monotone data, extrema) | none | proof |
| 7 | 475-476 (PDF 503-504) | *(paraphrase)* Remark 13.70: (13.170) is more relaxed than data compatibility (13.175), which suits Godunov-based limiters; for centred base schemes (13.175) gives over-restrictive regions that may exclude the monotone base scheme; (13.171) is stricter but concerns extrema, so (13.170)-(13.171) are overall more relaxed | OUT (a) | 3 sentences: comparisons of conditions; data compatibility is no kind |
| 8 | 476 (PDF 504) | *(paraphrase)* a result on the TVD region is proved next | none | announcement |
| 9 | 476 (PDF 504) | *(paraphrase)* Theorem 13.71: to ensure a TVD scheme, centred flux limiters must lie in the region (13.176)-(13.182), parameters in Table 13.3 (FORCE, Lax-Friedrichs, Godunov) | OUT (b) | the kind `tvd_limiter_class` is the Sweby form over the upwind base only (no centred low-order flux), and the bounds depend on \|c\| |
| 10 | 476 (PDF 504) | *(paraphrase)* phi_B, phi_T are global bounds; Table 13.3 caption; proof in [538] | none |  |
| 11 | 477 (PDF 505) | *(paraphrase)* remarks: the region is bounded by six lines; Fig. 13.22; phi_B = 0 and constant phi_T, phi_L chosen (13.183)-(13.184); Table 13.3 lists the quantities | none | set-up |
| 12 | 477 (PDF 505) | *(paraphrase)* Remark 13.72: the proof finds convenient eps values (13.185) | none |  |
| 13 | 477 (PDF 505) | *(paraphrase)* with the data compatibility conditions (eps_0 = eps_R = 0) the region would exclude limiters with phi <= phi_g > 0 (except \|c\| = 1), even phi = 0, the monotone base scheme; for upwind methods the downwind coefficient is zero and phi_g = 0 | OUT (a) | 3 sentences: geometry of regions |
| 14 | 478 (PDF 506) | *(paraphrase)* the task is to build limiters for (13.130) | none |  |
| 15 | 478 (PDF 506) | *(paraphrase)* Theorem 13.73: the centred TVD flux (13.186) reduces to the Godunov upwind flux (13.187) when phi = phi_g (13.188), and upwind and centred limiters are related by (13.189); proof left as exercise | OUT (a) | identity between two forms of a scheme |
| 16 | 478 (PDF 506) | *(paraphrase)* Remark 13.74: phi_g is the Godunov point; conditions (13.175) admit no limiter below phi_g, so FORCE and Lax-Friedrichs are not in that TVD region | OUT (a) | 2 sentences: membership of schemes in a region of conditions, not a property a kind states |
| 17 | 478 (PDF 506) | *(paraphrase)* Remark 13.75: Godunov upwind can be generalised to non-linear scalar laws by (13.186) with phi = phi_g; this depends on the low-order flux and on a local or global Courant number (13.190) | none | a construction |
| 18 | 478 (PDF 506) | *(paraphrase)* this extension needs no local Riemann problem, unlike Godunov upwind | OUT (a) | no kind |
| 19 | 478-479 (PDF 506-507) | *(paraphrase)* S_L, phi_g, S_R^+-, define the region and depend on \|c\|; using c_min, c_max (13.191) the most restrictive region is built (13.192); phi_L^+ = 0, phi_L^- = phi_g; for (13.128) c_min = 0, c_max = 1, giving the Courant-number independent region of Fig. 13.23 | OUT (b) | implicitly: every centred flux limiter scheme with 0 <= phi <= min(2r, 1) is TVD for all \|c\| <= 1; the kind has no centred base scheme |
| 20 | 479 (PDF 507) | caption of Fig. 13.23 *(paraphrase)*: TVD region for centred flux limiter schemes, independent of Courant number | none | caption of row 19 |
| 21 | 479 (PDF 507) | *(paraphrase)* so the only possible limiters are of MINBEE type, the main example (13.193) | OUT (a) | a statement about which functions fit a region |
| 22 | 479 (PDF 507) | *(paraphrase)* phi_mb is the upwind limiter MINBEE (13.165) | OUT (a) | identity |
| 23 | 479 (PDF 507) | *(paraphrase)* adequate for most applications but over-diffusive; larger phi adds less numerical viscosity | OUT (a) | 2 sentences: no kind |
| 24 | 479-480 (PDF 507-508) | *(paraphrase)* it is desirable to keep part of the region above phi = 1; centred limiters built by (13.194)-(13.195); from ULTRABEE, SUPERBEE, VANLEER, VANALBADA one gets (13.196)-(13.199) | none | motivation, definitions |
| 25 | 480 (PDF 508) | *(paraphrase)* the centred limiters (13.196)-(13.199) are only analogous to the upwind ones, not equivalent | OUT (a) | a non-identity; no kind |

13.7.4: **IN 0, OUT (a) 10 (rows 3, 7, 13, 15, 16, 18, 21, 22, 23, 25), OUT (b) 3 (rows 5, 9, 19).**

#### 13.8.1 TVD Conditions (printed pp. 480-481, PDF 508-509)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 480 (PDF 508) | *(paraphrase)* restricting the boundary extrapolated values u^L, u^R as in (13.200) does not lead to useful results for second-order explicit TVD methods | OUT (a) | "useful results": no kind, no specific scheme |
| 2 | 480 (PDF 508) | *(paraphrase)* instead the evolved values (13.30)/(13.33) are restricted, and a result is proved | none | announcement |
| 3 | 481 (PDF 509) | *(paraphrase)* Theorem 13.76: if the evolved boundary extrapolated values satisfy (13.201), any monotone scheme (13.202) applied to them gives the five-point bound (13.203) | OUT (b) | a class of MUSCL schemes (any reconstruction and evolution meeting (13.201), any monotone three-point b_k); the class kinds (`max_principle_incremental_form`, `local_max_principle_monotone_class`) are three-point and have no reconstruction step |
| 4 | 481 (PDF 509) | *(paraphrase)* "Hence the corresponding MUSCL scheme is TVD." | OUT (b) | as row 3: the MUSCL scheme is not specified beyond (13.201) |
| 5 | 481 (PDF 509) | *(paraphrase)* proof via (13.204)-(13.206) | none | proof |

13.8.1: **IN 0, OUT (a) 1, OUT (b) 2.**

#### 13.9.1 TVD Schemes in the Presence of Source Terms (printed p. 486, PDF 514)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 486 (PDF 514) | *(paraphrase)* Sweby considered TVD schemes for u_t + a u_x = s(u) (13.232); s is a source term; a more basic problem is any method for (13.232); splitting methods in Chap. 15 | none | set-up, pointers |
| 2 | 486 (PDF 514) | *(paraphrase)* the splitting approach carries over to non-linear inhomogeneous systems | OUT (a) | no specific scheme, no kind |
| 3 | 486 (PDF 514) | *(paraphrase)* when a change of variables gives a homogeneous problem, TVD methods apply directly; see [471], [576] | none |  |
| 4 | 486 (PDF 514) | *(paraphrase)* the TVD concept itself is inappropriate for general (13.232) | OUT (a) | a remark on a concept |
| 5 | 486 (PDF 514) | *(paraphrase)* the source may increase the exact solution's total variation, so demanding TVD of a scheme would be absurd | OUT (a) | a property of the PDE |
| 6 | 486 (PDF 514) | *(paraphrase)* for general problems use splitting (Chap. 15) | none | pointer |

13.9.1: **IN 0, OUT (a) 3, OUT (b) 0.**

#### 13.9.2 TVD Schemes in the Presence of Diffusion Terms (printed pp. 486-487, PDF 514-515)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 486-487 (PDF 514-515) | *(paraphrase)* convection-diffusion (13.233), alpha_phy constant; a simple way is splitting (Chap. 15), a TVD method for the convection part and another method for the parabolic part | none | set-up |
| 2 | 487 (PDF 515) | *(paraphrase)* such methods are found quite successful for the Navier-Stokes equations | OUT (a) | report of practice |
| 3 | 487 (PDF 515) | *(paraphrase)* a TVD method applied to u_t + a u_x = 0 effectively solves u_t + a u_x = alpha_num u_xx (13.234); alpha_num is a numerical viscosity (Sect. 5.2) | OUT (a) | modified equation; no kind |
| 4 | 487 (PDF 515) | *(paraphrase)* alpha_num depends on the limiter and its purpose is to avoid spurious oscillations | OUT (a) | no kind |
| 5 | 487 (PDF 515) | *(paraphrase)* question: is physical viscosity alone sufficient for oscillation-free solutions? | none |  |
| 6 | 487 (PDF 515) | *(paraphrase)* the answer is no, in general | OUT (a) | no specific scheme |
| 7 | 487 (PDF 515) | *(paraphrase)* [507] found that for certain TVD schemes no artificial viscosity is needed only if R_cell <= 2/(1 - \|c\|) (13.235) (R_cell = \|c\|/d, d = alpha_phy dt/dx^2), the physical viscosity then sufficing | OUT (b) | "certain TVD discretisation schemes" are not given; no convection-diffusion kind |
| 8 | 487 (PDF 515) | *(paraphrase)* otherwise numerical viscosity is also needed | OUT (b) | as row 7 |
| 9 | 487 (PDF 515) | *(paraphrase)* viscous flux limiters in [507] add the minimum extra numerical viscosity; they use the physical viscosity fully and switch off when (13.235) holds | OUT (b) | 2 sentences: the limiters are not given here |
| 10 | 487 (PDF 515) | *(paraphrase)* see [507]; next section numerical results | none | pointers |

13.9.2: **IN 0, OUT (a) 4 (rows 2, 3, 4, 6), OUT (b) 3 (rows 7, 8, 9).**

#### Totals, block toroB

IN 3 (13.7.1: 1; 13.7.3: 2), plus 2 "IN, merged" captions (no extra claim). OUT (a) 45 (20 + 4 + 3 + 10 + 1 + 3 + 4),
OUT (b) 10 (1 + 0 + 1 + 3 + 2 + 0 + 3). Rows marked none are not counted.

IN in page order (for the run-set rule, section order): 13.7.1 row 4 (TORO-21, p. 457); 13.7.3 row 10 (TORO-22,
p. 472); 13.7.3 row 13 (TORO-23, p. 473).

Note on 13.7.4 row 5 (Theorem 13.69), recorded as a doubt, not a reading: for monotone data, (13.170) with
eps_L = eps_R = 1 only places u_i^{n+1} between u_i+1 and u_i-1; with C, D free data-dependent coefficients, data
3, 2, 1, 0 can go to new values 1 at i = 1 and 2 at i = 2, which reverses the order and raises the total variation.
The theorem may rely on the coefficient structure of (13.137) (C at i+1 and D at i share phi_i+1/2), which the
statement does not say. Out by rule (b) either way. Likewise 13.8.1 row 4 infers TVD from a five-point bound
(13.203), which by itself does not imply TVD.

## Hesthaven 2018

### Hesthaven 2018, *Numerical Methods for Conservation Laws: From Analysis to Algorithms* (SIAM), sections 4.1, 4.2, 6.1, 6.2.2

Read as page images (Read tool). Printed -> PDF page: chapter 4 PDF = printed + 9 (p. 71 = PDF 80); chapter 5 PDF = printed + 8
(p. 102 = PDF 110, conventions only); chapter 6 PDF = printed + 7 (p. 123 = PDF 130). Conventions read outside the sections:
Ex. 4.1 (pp. 69-70, PDF 78-79), Ex. 5.9 and Theorem 5.10 (pp. 102-103, PDF 110-111). Burgers' equation in this book is
u_t + (u^2)_x = 0, i.e. f(u) = u^2 (Ex. 4.4, p. 74; shock speed 3 for 2 | 1; Ex. 4.6, p. 79, "the Burgers' flux, f(u) = u^2").

#### 4.1 Conservation and conservation form (printed pp. 71-74, PDF 80-83)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 71 (PDF 80) | Definition of conservation form (4.1), the numerical flux F_{j+1/2}, its shift-operator form, the stencil *(paraphrase)* | none | definitions |
| 2 | 71 (PDF 80) | U_j^n may also stand for other quantities than point values, explored later *(paraphrase)* | none | announcement |
| 3 | 71 (PDF 80) | The numerical flux should be related to the PDE flux f *(paraphrase)* | OUT (a) | motivation |
| 4 | 71 (PDF 80) | Definition of a consistent numerical flux, F(u, ..., u) = f(u); Lipschitz continuity assumed in general *(paraphrase)* | none | definition, assumption |
| 5 | 71 (PDF 80) | The discussion is often restricted to p + q = 1 (neighbouring cells only) *(paraphrase)* | none | set-up |
| 6 | 71 (PDF 80) | Whether p or q equals one is a problem-dependent issue *(paraphrase)* | OUT (a) | no specific scheme, no kind |
| 7 | 71 (PDF 80) | Key results show the importance of conservation form, the first being discrete conservation *(paraphrase)* | none | announcement |
| 8 | 71 (PDF 80) | Theorem 4.2: "A scheme in conservation form with a consistent flux is conservative at the discrete level." | IN, run set | HES-01 |
| 9 | 71-72 (PDF 80-81) | Proof of Theorem 4.2 (telescoping sum; periodic case; case u constant outside [0, L] gives (4.2)) | none | proof of 8 |
| 10 | 72 (PDF 81) | "An immediate consequence of this result is that if a scheme in conservation form is used, a discontinuity cannot propagate at the wrong speed as this would violate the Rankine-Hugoniot condition and, thus, conservation." | IN, not in run set | HES-02 (every scheme in conservation form: instance reading) |
| 11 | 72 (PDF 81) | One can go further and recover the Lax-Wendroff theorem *(paraphrase)* | none | announcement |
| 12 | 72 (PDF 81) | Theorem 4.3 (Lax-Wendroff): conservation form, consistent and Lipschitz flux, convergence to a TV-bounded L1 limit gives a weak solution | IN, not in run set | HES-03 (instance reading) |
| 13 | 72-74 (PDF 81-83) | Proof of Theorem 4.3 | none | proof of 12 |
| 14 | 74 (PDF 83) | The result shows that under very reasonable conditions the conservation-form solution is a weak solution, so problems like Fig. 4.1 are absent *(paraphrase)* | OUT (b) | restates 12 with the conditions left unstated ("very reasonable conditions") |

Section 4.1: IN 3 (rows 8, 10, 12); OUT (a) 2 (rows 3, 6); OUT (b) 1 (row 14).

#### 4.2 Monotonicity and entropy conditions (printed pp. 74-86, PDF 83-95)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 74 (PDF 83) | Does conservation form suffice for the entropy solution? An example shows more is needed *(paraphrase)* | none | announcement |
| 2 | 74 (PDF 83) | Example 4.4: Burgers u_t + (u^2)_x = 0 on [-1, 1], data 2 for x < 0, 1 for x >= 0 *(paraphrase)* | none | set-up |
| 3 | 74 (PDF 83) | The entropy solution is u0(x - 3t) by Rankine-Hugoniot *(paraphrase)* | OUT (a) | a property of the PDE |
| 4 | 74 (PDF 83) | The problem is solved by a scheme in conservation form with point values; the flux is left open *(paraphrase)* | none | set-up |
| 5 | 74 (PDF 83) | First flux option: F_LF(u, v) = (f(u) + f(v))/2 - alpha (v - u)/2 with alpha = max_u abs(f'(u)) *(paraphrase)* | none | definition |
| 6 | 74 (PDF 83) | This is known as the Lax-Friedrichs or Rusanov flux *(paraphrase)* | OUT (a) | a name |
| 7 | 74 (PDF 83) | Alternative: the Lax-Wendroff flux F_LW, derived in Section 5.2 *(paraphrase)* | none | definition, announcement |
| 8 | 74 (PDF 83) | "For now it suffices to note that both fluxes are consistent and, for small jumps, they appear very similar." | IN, run set | HES-04 ("very similar" not a kind) |
| 9 | 75 (PDF 84) | Fig. 4.2 caption: Burgers at T = 0.2 with Lax-Friedrichs and Lax-Wendroff fluxes *(paraphrase)* | OUT (a) | report of an experiment |
| 10 | 75 (PDF 84) | Fig. 4.2 shows the results of the two schemes *(paraphrase)* | none |  |
| 11 | 75 (PDF 84) | "As both schemes are expressed in conservation form, the shock propagates at the correct speed." | IN, not in run set | HES-05 |
| 12 | 75 (PDF 84) | Lax-Friedrichs smears the shock, Lax-Wendroff captures its steepness better *(paraphrase)* | OUT (a) | report of an experiment |
| 13 | 75 (PDF 84) | This comes at the cost of strong oscillations upstream of the shock *(paraphrase)* | OUT (a) | report of an experiment |
| 14 | 75 (PDF 84) | The entropy solution's total variation decays (2.11), so the oscillations are a numerical artifact *(paraphrase)* | OUT (a) | a property of the PDE; experiment |
| 15 | 75 (PDF 84) | New initial condition: -1 for x < 0, 1 for x >= 0 *(paraphrase)* | none | set-up |
| 16 | 75 (PDF 84) | Infinitely many weak solutions exist; the rarefaction is the entropy solution *(paraphrase)* | OUT (a) | a property of the PDE |
| 17 | 75 (PDF 84) | Rankine-Hugoniot gives speed zero for the jump at x = 0 *(paraphrase)* | OUT (a) | a property of the PDE |
| 18 | 75 (PDF 84) | The flux (4.4), the Roe flux, with s the shock speed of (u, v) *(paraphrase)* | none | definition |
| 19 | 75 (PDF 84) | Interpretation: upstream flux when s > 0, downstream when s < 0; an upwind approach for a nonlinear scheme (3 sentences) *(paraphrase)* | OUT (a) | interpretation, a name |
| 20 | 75 (PDF 84) | Fig. 4.3 shows the computed stationary discontinuity obtained with (4.4) *(paraphrase)* | OUT (a) | report of an experiment |
| 21 | 75 (PDF 84) | "However, since the correct entropy solution is a rarefaction wave, we have computed an incorrect weak solution." | IN, not in run set | HES-06 (as stage 1 MFA-02) |
| 22 | 75-76 (PDF 84-85) | The flux with this data keeps u_j^0 = u_j^1, maintaining the initial condition *(paraphrase)* | OUT (a) | a steady state on one data set; no kind (it is the mechanism of 21) |
| 23 | 76 (PDF 85) | One should be able to break this by changing the data or the flux *(paraphrase)* | OUT (a) | no claim kind |
| 24 | 76 (PDF 85) | Modified data -1, 0, 1 (value 0 at x = 0, the average) *(paraphrase)* | none | set-up |
| 25 | 76 (PDF 85) | As Fig. 4.3 shows, this breaks the initial shock and the correct rarefaction emerges *(paraphrase)* | OUT (a) | report of an experiment on one data set |
| 26 | 76 (PDF 85) | Fig. 4.3 caption *(paraphrase)* | OUT (a) | report of an experiment |
| 27 | 76 (PDF 85) | The example shows the care needed: natural choices may give wrong solutions *(paraphrase)* | OUT (a) | no specific scheme |
| 28 | 76 (PDF 85) | Changing the data is not a practical solution in complex cases *(paraphrase)* | OUT (a) | no claim kind |
| 29 | 76 (PDF 85) | Some properties of the numerical flux are key to recovering the entropy solution *(paraphrase)* | OUT (a) | no specific scheme |
| 30 | 76 (PDF 85) | The general conservation-form scheme G, lambda = k/h; definition of a monotone scheme G(up, ..., up); restriction to p = 0, q = 1 *(paraphrase)* | none | definitions |
| 31 | 77 (PDF 86) | The three partial derivatives of G *(paraphrase)* | none | computation |
| 32 | 77 (PDF 86) | A necessary condition for G monotone: F increasing in the first, decreasing in the second argument *(paraphrase)* | OUT (a) | a necessary condition of monotonicity for every scheme; no kind states it |
| 33 | 77 (PDF 86) | By the same token lambda must be small enough *(paraphrase)* | OUT (a) | no bound, no specific scheme |
| 34 | 77 (PDF 86) | Requiring monotonicity has significant implications, as the next theorem details *(paraphrase)* | none | announcement |
| 35 | 77 (PDF 86) | Theorem 4.5: a monotone scheme (1) preserves order, (2) satisfies a local maximum principle, (3) is L1-contractive, (4) is TVD | IN, not in run set | HES-07 (items 2 and 4 are kinds) |
| 36 | 77-78 (PDF 86-87) | Proof of Theorem 4.5 | none | proof of 35 |
| 37 | 78 (PDF 87) | The importance of monotone schemes is now clear; monotonicity ensures stability, no oscillations, mimics the PDE (2 sentences) *(paraphrase)* | OUT (a) | summary of 35; "stability" and "mimics" name no kind |
| 38 | 78 (PDF 87) | Example 4.6 begins with the Lax-Friedrichs flux *(paraphrase)* | none |  |
| 39 | 79 (PDF 88) | "Consistency of the flux is immediate." | IN, merged | the Lax-Friedrichs conjunct of HES-04; no extra claim |
| 40 | 79 (PDF 88) | "To establish monotonicity, it suffices to show that F_LF(up, down), i.e., [...] where monotonicity follows if we define alpha = max_u abs(f'(u))." | IN, not in run set | HES-08 |
| 41 | 79 (PDF 88) | The Lax-Wendroff flux again *(paraphrase)* | none |  |
| 42 | 79 (PDF 88) | "Consistency of the flux is again immediate." | IN, merged | the Lax-Wendroff conjunct of HES-04; no extra claim |
| 43 | 79 (PDF 88) | Restriction to f(u) = u^2; F_LW and its u-derivative *(paraphrase)* | none | computation |
| 44 | 79 (PDF 88) | "For a general value of v, positivity cannot be guaranteed, implying that the Lax-Wendroff flux is not monotone." | IN, not in run set | HES-09 |
| 45 | 79 (PDF 88) | Consistent with Fig. 4.2: oscillations violating the local maximum principle of Theorem 4.5 *(paraphrase)* | OUT (a) | report of an experiment |
| 46 | 79 (PDF 88) | The Roe flux (4.4) again; its u-derivative, for f = u^2 *(paraphrase)* | none | computation |
| 47 | 79 (PDF 88) | "It is easy to see that with a solution u < 0 < v positivity cannot be guaranteed." | IN, not in run set | HES-10 (Roe flux not monotone) |
| 48 | 79 (PDF 88) | The connection of monotonicity to the entropy solution is established next *(paraphrase)* | none | announcement |
| 49 | 79 (PDF 88) | Theorem 4.7: "The solution obtained by a monotone scheme satisfies all entropy conditions." | IN, not in run set | HES-11 (instance reading) |
| 50 | 80 (PDF 89) | Proof of Theorem 4.7 (Kruzkov pairs, cell entropy condition) | none | proof of 49 |
| 51 | 80 (PDF 89) | An encouraging result confirming the importance of monotone schemes *(paraphrase)* | OUT (a) | summary |
| 52 | 80-81 (PDF 89-90) | Back to the Lax-Wendroff oscillations; definition of a monotonicity-preserving scheme *(paraphrase)* | none | definition |
| 53 | 81 (PDF 90) | Theorem 4.8: a TVD scheme is monotonicity preserving *(paraphrase)* | OUT (a) | monotonicity preservation is no claim kind |
| 54 | 81 (PDF 90) | Proof of Theorem 4.8 | none |  |
| 55 | 81 (PDF 90) | Summary chain: monotone => L1-contractive => TVD => monotonicity preserving *(paraphrase)* | IN, merged | "monotone => TVD" is HES-07 item 4; the other links name no kind; no extra claim |
| 56 | 81 (PDF 90) | No substantial adverse impact of monotonicity so far *(paraphrase)* | OUT (a) | no claim kind |
| 57 | 81 (PDF 90) | Linear wave equation u_t + u_x = 0; general linear scheme (4.6) *(paraphrase)* | none | set-up |
| 58 | 81 (PDF 90) | For the linear problem all schemes discussed so far can be written in this form *(paraphrase)* | OUT (a) | a statement of form |
| 59 | 81 (PDF 90) | Definition of a linear scheme, c_l(lambda) independent of U *(paraphrase)* | none | definition |
| 60 | 81 (PDF 90) | For a linear scheme, monotone means every c_l(lambda) >= 0 *(paraphrase)* | OUT (a) | an equivalence of two conditions for every linear scheme; no kind |
| 61 | 81 (PDF 90) | Check previous schemes *(paraphrase)* | none |  |
| 62 | 81-82 (PDF 90-91) | Example 4.9, linear Lax-Friedrichs: "Provided abs(lambda) <= 1, then c_l >= 0 as required." | IN, not in run set | HES-12 (the sentence before it calls the scheme "the monotone Lax-Friedrichs scheme": one assertion) |
| 63 | 82 (PDF 91) | abs(lambda) <= 1 will turn out to be a natural condition *(paraphrase)* | OUT (a) | announcement |
| 64 | 82 (PDF 91) | Linear Lax-Wendroff: "A rewriting yields [...], and we quickly realize that it is not possible to choose lambda such that c_l >= 0." | IN, not in run set | HES-13 |
| 65 | 82 (PDF 91) | "We have the following property for linear schemes." | none | announcement |
| 66 | 82 (PDF 91) | Theorem 4.10: a linear monotonicity-preserving scheme is monotone *(paraphrase)* | OUT (a) | monotonicity preservation is no claim kind |
| 67 | 82 (PDF 91) | Proof of Theorem 4.10 | none |  |
| 68 | 82 (PDF 91) | The first restriction from monotonicity is Godunov's result *(paraphrase)* | none | announcement |
| 69 | 82 (PDF 91) | Theorem 4.11: "A linear monotone scheme is, at most, first order accurate." | IN, not in run set | HES-14 |
| 70 | 83-84 (PDF 92-93) | Proof of Theorem 4.11 | none |  |
| 71 | 84 (PDF 93) | A disappointing result: monotonicity is at odds with accuracy, at least for linear problems *(paraphrase)* | OUT (a) | commentary on 69 |
| 72 | 84 (PDF 93) | The result carries over to the general case *(paraphrase)* | none | announces 73 |
| 73 | 84 (PDF 93) | Theorem 4.12: "A monotone scheme is, at most, first order accurate." | IN, not in run set | HES-15 (instance reading) |
| 74 | 84-86 (PDF 93-95) | Proof of Theorem 4.12 (modified equation) | none |  |
| 75 | 86 (PDF 95) | Monotone schemes are attractive but severely restrict accuracy *(paraphrase)* | OUT (a) | summary |
| 76 | 86 (PDF 95) | Monotonicity is the strongest of the constraints *(paraphrase)* | OUT (a) | a comparison of conditions; no kind |
| 77 | 86 (PDF 95) | TVD schemes will lift some accuracy constraints later *(paraphrase)* | OUT (a) | announcement, no specific scheme |

Section 4.2: IN 12 (rows 8, 11, 21, 35, 40, 44, 47, 49, 62, 64, 69, 73), plus 3 "IN, merged" rows (39, 42, 55) that add no
claim; OUT (a) 32 (rows 3, 6, 9, 12, 13, 14, 16, 17, 19, 20, 22, 23, 25, 26, 27, 28, 29, 32, 33, 37, 45, 51, 53, 56, 58, 60,
63, 66, 71, 75, 76, 77); OUT (b) 0.

#### 6.1 Godunov's method (printed pp. 123-128, PDF 130-135)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 123 (PDF 130) | Grid, conservation law, space-time cell, integral form, cell average, flux (6.1) *(paraphrase)* | none | set-up |
| 2 | 124 (PDF 131) | Fig. 6.1 caption; the scheme is known as a finite volume method *(paraphrase)* | none |  |
| 3 | 124 (PDF 131) | The scheme is in conservation form by construction, hence correct shock speeds *(paraphrase)* | OUT (b) | the flux is the exact time average (6.1) with the reconstruction not yet given: no spec can be written for "correct shock speeds" here |
| 4 | 124 (PDF 131) | The unknown is the cell average, not a point value *(paraphrase)* | OUT (a) | no claim kind |
| 5 | 124 (PDF 131) | F must be evaluated; reconstruction p(x) with the conservation requirement; simplest example the average; more in Part III *(paraphrase)* | none | set-up, announcement |
| 6 | 124 (PDF 131) | u* evolves by solving the Riemann problem (Section 3.2) *(paraphrase)* | none |  |
| 7 | 124 (PDF 131) | u* stays constant at the interface over a step if k is small enough *(paraphrase)* | OUT (a) | a property of the exact solution |
| 8 | 124 (PDF 131) | Also illustrated in Ex. 3.4 *(paraphrase)* | none |  |
| 9 | 124 (PDF 131) | The fastest wave must not reach the next interface: h >= abs(a) k, the CFL condition (printed "k/(abs(a) h) <= 1", read as abs(a) k/h <= 1) *(paraphrase)* | OUT (a) | the condition under which u* stays constant; no kind states that; used below as the CFL convention of the chapter |
| 10 | 124-125 (PDF 131-132) | u* is the intermediate state of the Riemann problem between u_l, u_r, the one-sided reconstruction limits *(paraphrase)* | none | definitions |
| 11 | 125 (PDF 132) | For Burgers an intuitive scheme is (6.2): u* = u_l if s >= 0, u_r if s < 0 *(paraphrase)* | none | definition |
| 12 | 125 (PDF 132) | It is closely related to the Roe flux of Ex. 4.4 *(paraphrase)* | OUT (a) | an identity of schemes |
| 13 | 125 (PDF 132) | The scheme written out *(paraphrase)* | none |  |
| 14 | 125 (PDF 132) | With neighbour-only reconstruction the finite difference Roe scheme and the finite volume method are identical *(paraphrase)* | OUT (a) | an identity of two forms |
| 15 | 125 (PDF 132) | "As we discussed in Ex. 5.9, the simple scheme in (6.2) does not guarantee that the correct entropy solution is computed in the presence of a sonic point." | IN, run set | HES-16 |
| 16 | 125 (PDF 132) | Godunov's method solves the local Riemann problem exactly; first of the finite volume family *(paraphrase)* | none | definition |
| 17 | 125 (PDF 132) | Example 6.1: Godunov's method, u* from the exact entropy Riemann solution *(paraphrase)* | none | definition |
| 18 | 125-126 (PDF 132-133) | The exact solution satisfies a cell entropy inequality for a convex pair; Jensen gives the discrete cell entropy condition *(paraphrase)* | none | proof steps of 19 |
| 19 | 126 (PDF 133) | "This guarantees that the scheme recovers the entropy solution." | IN, not in run set | HES-17 |
| 20 | 126 (PDF 133) | The Godunov flux written by cases (following [4]) *(paraphrase)* | none | formula |
| 21 | 126 (PDF 133) | In the scalar case it is the Roe flux with the sonic fix of Ex. 5.9 *(paraphrase)* | OUT (a) | an identity of schemes |
| 22 | 126 (PDF 133) | "Inspection reveals that F(up, down), confirming that the Godunov flux is monotone." | IN, not in run set | HES-18 |
| 23 | 126 (PDF 133) | The exact Riemann solution is a bottleneck for complex problems *(paraphrase)* | OUT (a) | no claim kind |
| 24 | 126 (PDF 133) | For linear problems the Riemann problem is solvable (Section 3.2) *(paraphrase)* | OUT (a) | a property of the PDE |
| 25 | 126-127 (PDF 133-134) | Linear system (3.5), strictly hyperbolic; flux A u*; the exact scheme with A+, A- *(paraphrase)* | none | derivation for linear systems |
| 26 | 127 (PDF 134) | This is upwinding on the waves *(paraphrase)* | OUT (a) | an identity; linear systems |
| 27 | 127 (PDF 134) | Adding the two expressions gives (A u_j + A u_j+1)/2 - abs(A)(u_j+1 - u_j)/2 *(paraphrase)* | none | formula |
| 28 | 127 (PDF 134) | This is recognised as the Lax-Friedrichs flux *(paraphrase)* | OUT (a) | a name (with abs(A) = S^-1 abs(Lambda) S it is the upwind flux of the linear system, not the Lax-Friedrichs flux of Ex. 4.4 with one scalar alpha; no kind either way) |
| 29 | 127 (PDF 134) | Example 6.2: one-dimensional Maxwell equations (6.3) *(paraphrase)* | none | set-up |
| 30 | 127 (PDF 134) | The eigenvalues are plus/minus (eps mu)^-1/2, two light waves *(paraphrase)* | OUT (a) | a property of the PDE |
| 31 | 127 (PDF 134) | Rankine-Hugoniot relations, intermediate state H*, E*, impedance Z *(paraphrase)* | none | derivation |
| 32 | 127-128 (PDF 134-135) | For a continuous medium this is the Lax-Friedrichs flux with the speed of light *(paraphrase)* | OUT (a) | an identity; a system |
| 33 | 128 (PDF 135) | The accuracy and stability results of Section 5.2 and Theorem 5.10 carry over *(paraphrase)* | OUT (a) | no specific scheme |
| 34 | 128 (PDF 135) | Only first order can be assumed; O(sqrt h) for discontinuous problems *(paraphrase)* | OUT (a) | convergence rates, no specific scheme |

Section 6.1: IN 3 (rows 15, 19, 22); OUT (a) 14 (rows 4, 7, 9, 12, 14, 21, 23, 24, 26, 28, 30, 32, 33, 34); OUT (b) 1 (row 3).

#### 6.2.2 Engquist-Osher fluxes (printed pp. 134-135, PDF 141-142)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 134 (PDF 141) | General system, Riemann problem with states u_l, u_r; the extension of (6.2) with A+, A- *(paraphrase)* | none | set-up, definition |
| 2 | 134 (PDF 141) | The Engquist-Osher assumption f = f+ + f-, grad f+- = A+-; the integral identity; (6.8) and (6.9) *(paraphrase)* | none | definitions |
| 3 | 134 (PDF 141) | Scalar case: if f' has one sign on [u_l, u_r], one integral of (6.8) vanishes and (6.2) is recovered *(paraphrase)* | OUT (a) | an identity of two fluxes |
| 4 | 134 (PDF 141) | If f'(u_l) < 0 < f'(u_r), the flux is f(u_s), as in the entropy-fixed scheme of Ex. 5.9 *(paraphrase)* | OUT (a) | an identity of formulas |
| 5 | 134 (PDF 141) | "It is easy to show that this flux is monotone." | IN, run set | HES-19 |
| 6 | 134 (PDF 141) | If f'(u_l) > 0 > f'(u_r) the flux differs from Ex. 5.9 *(paraphrase)* | OUT (a) | a comparison of two fluxes |
| 7 | 134-135 (PDF 141-142) | Then f* = f(u_l) + f(u_r) - f(u_s) *(paraphrase)* | none | formula |
| 8 | 135 (PDF 142) | "However, the flux remains consistent and does not lead to entropy violating solutions." | IN, not in run set | HES-20 |
| 9 | 135 (PDF 142) | The system extension is (6.8)-(6.9) but needs extra steps *(paraphrase)* | OUT (a) | systems |
| 10 | 135 (PDF 142) | As for Roe, a linearization u(xi) = u_l + (u_r - u_l) xi is used *(paraphrase)* | OUT (a) | systems; no claim kind |
| 11 | 135 (PDF 142) | A simple approach treats each of the m waves as a scalar problem *(paraphrase)* | OUT (a) | systems |
| 12 | 135 (PDF 142) | This introduces an ordering problem [16] *(paraphrase)* | OUT (a) | systems |
| 13 | 135 (PDF 142) | More elaborate schemes, for Euler too, in [1, 16] *(paraphrase)* | OUT (a) | bibliographic |

Section 6.2.2: IN 2 (rows 5, 8); OUT (a) 8 (rows 3, 4, 6, 9, 10, 11, 12, 13); OUT (b) 0.

#### Totals (block hesA)

IN 20 (4.1: 3, 4.2: 12, 6.1: 3, 6.2.2: 2), plus 3 "IN, merged" rows; OUT (a) 56; OUT (b) 2.

#### Notes on the printed text (none of them is an IN sentence)

- p. 124 (PDF 131): the CFL condition is printed "k/(abs(a) h) <= 1"; from "h >= abs(a) k" just before it, it is
  abs(a) k/h <= 1. We use abs(a) k/h <= 1 as the chapter's CFL convention (c = 1).
- p. 126 (PDF 133): the last case of the Godunov flux reads "f(f^-1(0))" at the resolution we read; the sonic value is
  f((f')^-1(0)). For f = u^2 both are 0, so our Burgers spec is not affected.
- p. 134 (PDF 141): the printed extension of (6.2), f* = A+(u_r) + A-(u_l), and the two forms of (6.8), f(u_l) - int A+ =
  f(u_r) + int A-, have A+ and A- in the places opposite to the usual upwind form (f(u_l) + int A- = f(u_r) - int A+);
  as printed the two sides of (6.8) are equal only if f(u_l) = f(u_r). (6.9), their average, is the usual
  Engquist-Osher flux and is what we transcribe: F = f+(u_l) + f-(u_r). Read from the page image at Read-tool
  resolution; worth one more look at a sharper rendering.

### Hesthaven 2018 (J. S. Hesthaven, Numerical Methods for Conservation Laws: From Analysis to Algorithms, SIAM 2018), block hesB

Read as page images (Read tool) on 2026-12-12. PDF page = printed page + 4 for the body (printed 174 = PDF 178;
contents page vii = PDF 6). OUT rows are paraphrased; IN rows are verbatim up to formula typesetting (plain text).
Notation of the book used below: Delta+ U_j = U_j+1 - U_j, Delta- U_j = U_j - U_j-1, lambda = k/h, a ^ b = min(a, b),
a^+ = max(a, 0) (both from the proof of Theorem 4.5, p. 78). "Burgers' equation" in chapters 8 and 10 is
u_t + (u^2)_x = 0 (f = u^2, p. 184, 191; except p. 245, which says f(u) = u^2/2).

#### 8.2.1 Total variation stability (printed pp. 174-184, PDF 178-188)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 174 (PDF 178) | For a convex flux, Oleinik's entropy condition makes the entropy solution total variation diminishing (with the definition of TV) *(paraphrase)* | OUT (a) | a property of the PDE |
| 2 | 174 (PDF 178) | Definitions of TV_T(u), of TV_T(U) for the discrete solution, of the discrete total variation, and of "TV-stable" (TV_T(U) <= R) *(paraphrase)* | none | definitions |
| 3 | 174 (PDF 178) | Theorem 8.3: a conservative scheme with a Lipschitz numerical flux and uniformly bounded total variation is TV-stable *(paraphrase)* | OUT (a) | TV-stability in the space-time sense TV_T is not a kind; a statement about every conservative scheme |
| 4 | 174-175 (PDF 178-179) | Proof of Theorem 8.3 | none | proof of 3 |
| 5 | 175 (PDF 179) | A TV bound implies TV-stability, which with consistency suffices for convergence *(paraphrase)* | OUT (a) | convergence theorem |
| 6 | 175 (PDF 179) | Since the scheme is conservative, the limit is a weak solution *(paraphrase)* | OUT (a) | Lax-Wendroff-type theorem for every conservative scheme, no specific scheme; convergence theorems are out |
| 7 | 175 (PDF 179) | "Theorem 4.5 states that a monotone scheme is also total variation diminishing (TVD)." | IN, merged | HES-21: restates HES-07 (Theorem 4.5, item 4: monotone => TVD) of the same book; adds no claim (merged after reading; ADDENDUM_1B_FV.md, 5.2) |
| 8 | 175 (PDF 179) | Theorem 4.8 shows a TVD scheme is monotonicity preserving, so no artificial oscillations *(paraphrase)* | OUT (a) | monotonicity preservation is not a kind |
| 9 | 175 (PDF 179) | The same holds under the weaker condition of bounded total variation *(paraphrase)* | OUT (a) | TVB is not a kind |
| 10 | 175 (PDF 179) | "On the other hand, we recall that for linear schemes, monotonicity-preserving schemes are also monotone, which limits the accuracy to first order." | IN, merged | HES-22: its only kind-covered part (linear monotone => first order) restates HES-14 (Theorem 4.11) of the same book; 'linear monotonicity-preserving => monotone' is no kind; adds no claim (merged after reading; ADDENDUM_1B_FV.md, 5.2) |
| 11 | 175 (PDF 179) | High-order methods must therefore be nonlinear (solution-dependent) *(paraphrase)* | OUT (a) | general design conclusion, no specific scheme |
| 12 | 175 (PDF 179) | We now seek TVD schemes; a seminal result is in [14] *(paraphrase)* | none | announcement |
| 13 | 175 (PDF 179) | Theorem 8.4 (incremental form U_j^{n+1} = U_j - C_{j-1/2} Delta- U_j + D_{j+1/2} Delta+ U_j; C_{j+1/2} >= 0, D_{j+1/2} >= 0, C_{j+1/2} + D_{j+1/2} <= 1 gives TVD) | IN, run set | HES-23 |
| 14 | 175-176 (PDF 179-180) | Proof of Theorem 8.4 | none | proof of 13 |
| 15 | 176 (PDF 180) | The result indicates a path to higher-order stable schemes, but a complicated one; an example follows *(paraphrase)* | OUT (a) | no specific scheme |
| 16 | 176 (PDF 180) | Example 8.5 set-up: general three-point conservative scheme, rewritten in the form of Theorem 8.4 with C_{j+1/2}, D_{j+1/2} as quotients of f - F *(paraphrase)* | none | set-up, identities |
| 17 | 176 (PDF 180) | The scheme is TVD if k is small enough and the flux satisfies the E-flux sign condition Delta+ U_j (f(u) - F_{j+1/2}) >= 0 for u between U_j and U_j+1 *(paraphrase)* | OUT (b) | "k sufficiently small" leaves the CFL bound unstated; the E-flux class is not a class any kind takes |
| 18 | 176 (PDF 180) | Such a flux is called an E-flux, introduced in [22] *(paraphrase)* | none | definition, bibliographic |
| 19 | 177 (PDF 181) | A monotone flux has F(up, down); consistency requires F(u, u) = f(u); Taylor expansion shows C_{j+1/2} >= 0, likewise D *(paraphrase)* | none | definitions and proof steps of 20 |
| 20 | 177 (PDF 181) | Hence a monotone flux is an E-flux *(paraphrase)* | OUT (a) | "is an E-flux" is no kind's property |
| 21 | 177 (PDF 181) | This does not rule out TVD high-order schemes based on an E-flux *(paraphrase)* | OUT (a) | no specific scheme |
| 22 | 177 (PDF 181) | Semi-discrete scheme (8.10), entropy pair, numerical entropy flux Psi, derivation of the cell entropy condition (8.11) *(paraphrase)* | none | set-up and derivation |
| 23 | 177 (PDF 181) | "For a convex entropy, one easily concludes that the E-flux guarantees entropy dissipation and, thus, convergence to a unique solution." | IN, not in run set | HES-24 |
| 24 | 177-178 (PDF 181-182) | The result establishes an E-flux scheme as both TVD-stable and having a cell entropy condition *(paraphrase)* | IN, merged | the entropy half is HES-24 (adds no claim); the TVD half is OUT (b) as row 17 (no time step bound stated) |
| 25 | 178 (PDF 182) | So a foundation as strong as for monotone schemes is recovered *(paraphrase)* | OUT (a) | no property of a specific scheme |
| 26 | 178 (PDF 182) | Letting U_j+1 -> U_j shows C >= 0 needs F(., down) and D >= 0 needs F(up, .) *(paraphrase)* | none | argument for 27 |
| 27 | 178 (PDF 182) | So an E-flux is F(up, down), i.e., a monotone flux *(paraphrase)* | OUT (a) | "every E-flux is a monotone flux" is a statement about the E-flux class, which no kind takes; see note in in_hesB.json (we think it is false in general) |
| 28 | 178 (PDF 182) | Consequently a method with an E-flux is at most first order accurate *(paraphrase)* | OUT (a) | order of accuracy |
| 29 | 178 (PDF 182) | Example 8.6 set-up: linear wave equation u_t + a u_x = 0, periodic; scheme (8.12) with constants alpha_{j+-1/2} *(paraphrase)* | none | set-up |
| 30 | 178 (PDF 182) | "Returning to Ex. 5.6, we observe that if alpha_{i+1/2} = alpha_{i-1/2} = lambda^{-1} we recover the monotone Lax-Friedrichs scheme." | IN, not in run set | HES-25 |
| 31 | 178 (PDF 182) | "On the other hand, taking alpha_{i+1/2} = alpha_{i-1/2} = lambda results in the nonmonotone Lax-Wendroff scheme." | IN, not in run set | HES-26 |
| 32 | 178 (PDF 182) | Since lambda <= 1 the former scheme is more dissipative than the latter *(paraphrase)* | OUT (a) | dissipation comparison, no kind |
| 33 | 178 (PDF 182) | Rewrite (8.12) as (8.13) in the form of Theorem 8.4 with C_{j-1/2} = lambda/2 (1 + alpha), D_{j+1/2} = -lambda/2 (1 - alpha) *(paraphrase)* | none | identity |
| 34 | 178 (PDF 182) | For constant alpha the local truncation error is -(a/2h)(alpha - lambda) u_xx + O(h^2) *(paraphrase)* | OUT (a) | accuracy |
| 35 | 178 (PDF 182) | Hence higher than first order needs alpha = lambda <= 1 *(paraphrase)* | OUT (a) | accuracy |
| 36 | 178 (PDF 182) | "On the other hand, the result of Theorem 8.4 shows that the scheme can be TVD only if alpha >= 1 to ensure that D_{j+1/2} >= 0." | IN, not in run set | HES-27 |
| 37 | 178 (PDF 182) | The only solution is alpha = 1, U_j^{n+1} = U_j - lambda Delta- U_j, which is the first order upwind scheme *(paraphrase)* | OUT (a) | identity of two schemes and a naming |
| 38 | 179 (PDF 183) | Following [28], define phi_{j+1/2} = 1 - alpha_{j+1/2}, giving (8.14); with r_j = Delta- U_j / Delta+ U_j the scheme is U_j - C_{j-1/2} Delta- U_j *(paraphrase)* | none | definitions, identity |
| 39 | 179 (PDF 183) | "Following Theorem 8.4, the scheme is TVD provided 0 <= lambda [1 + 1/2 (phi_{j+1/2}/r_j - phi_{j-1/2})] <= 1" | IN, not in run set | HES-28 |
| 40 | 179 (PDF 183) | Equivalently, -2 <= phi_{j+1/2}/r_j - phi_{j-1/2} <= 2(1 - lambda)/lambda *(paraphrase)* | OUT (a) | identity between two forms of a condition |
| 41 | 179 (PDF 183) | "If we restrict our attention to the case of lambda <= 1/2, this inequality further simplifies to 0 <= phi_{j+1/2} <= 2(1 ^ r_j^+)," / "When these conditions hold, the scheme is TVD, as illustrated in Fig. 8.3." | IN, not in run set | HES-29 (two sentences, one assertion) |
| 42 | 179 (PDF 183) | "where we have borrowed the notation from Theorem 4.5." | none | notation |
| 43 | 179 (PDF 183) | To understand accuracy, consider the approximation of the spatial derivative in (8.14) *(paraphrase)*; Fig. 8.3 caption (TVD region; second order if phi(1) = 1 and phi smooth) | none | announcement; caption repeats 41 and 46 |
| 44 | 180 (PDF 184) | Semi-discrete truncation error with phi; second order requires (8.15) *(paraphrase)* | OUT (a) | accuracy |
| 45 | 180 (PDF 184) | Expansions of r_j and of phi(r_j) as h -> 0 *(paraphrase)* | none | derivation |
| 46 | 180 (PDF 184) | Sufficient conditions for second order: phi(1) = 1 and phi smooth *(paraphrase)* | OUT (a) | accuracy |
| 47 | 180 (PDF 184) | There are limits to what can be achieved [23] *(paraphrase)* | none | announcement |
| 48 | 180 (PDF 184) | Theorem 8.7: a TVD-stable scheme is at most first order at non-sonic local extrema *(paraphrase)* | OUT (a) | order of accuracy of a class; no kind |
| 49 | 180-181 (PDF 184-185) | Proof of Theorem 8.7 | none | proof of 48 |
| 50 | 181 (PDF 185) | This limits local accuracy of TVD schemes to first order, second order in a global norm [13] *(paraphrase)* | OUT (a) | accuracy |
| 51 | 181 (PDF 185) | Beyond one dimension the situation is worse *(paraphrase)* | OUT (a) | no specific scheme |
| 52 | 181 (PDF 185) | Theorem 8.8: a TVD scheme for a two-dimensional law is at most first order *(paraphrase)* | OUT (a) | accuracy, two dimensions |
| 53 | 181 (PDF 185) | Proved in [10] *(paraphrase)* | none | bibliographic |
| 54 | 181 (PDF 185) | This is disappointing: high-order TVD restricted to 1D, error O(h^{1+1/p}) in the h,p norm *(paraphrase)* | OUT (a) | accuracy |
| 55 | 181 (PDF 185) | Still, 1D TVD schemes applied in several dimensions often give excellent results *(paraphrase)* | OUT (a) | report of computations |
| 56 | 181 (PDF 185) | Relaxing TVD to TVB: definition with \|\|U^{n+1}\|\|_TV <= (1 + alpha k)\|\|U^n\|\|_TV; the total variation stays bounded by e^{alpha t} \|\|U^0\|\|_TV *(paraphrase)* | OUT (a) | TVB is not a kind |
| 57 | 181 (PDF 185) | As shown in [24], this keeps accuracy at smooth extrema *(paraphrase)* | OUT (a) | accuracy |
| 58 | 181 (PDF 185) | TV boundedness suffices for convergence; Theorem 8.9 (a TVB consistent scheme has a subsequence converging to a weak solution) *(paraphrase)* | OUT (a) | convergence theorem |
| 59 | 181-182 (PDF 185-186) | Set-up: three-point TVD scheme (8.16), modified flux F~ = F + c_{j+1/2}, scheme (8.17), its TVD-form coefficients, Taylor expansion of F~ - f *(paraphrase)* | none | set-up, derivation |
| 60 | 182 (PDF 186) | If C_1 > 0 no correction is needed; at extrema c_{j+1/2} can restore accuracy; c = C h^2 suffices to control the local loss of accuracy *(paraphrase)* | OUT (a) | accuracy |
| 61 | 182 (PDF 186) | Unclear if the modification is TVB; bound on \|\|U~^{n+1}\|\| by subtracting the two schemes *(paraphrase)* | none | derivation |
| 62 | 183 (PDF 187) | If max abs(c) is proportional to h^2, TVB-stability follows from TVD-stability of the original scheme *(paraphrase)* | OUT (a) | TVB is not a kind |
| 63 | 183 (PDF 187) | So an O(h^2) modification is necessary and sufficient to beat the first-order loss at extrema; this is surprisingly easy *(paraphrase)* | OUT (a) | accuracy |
| 64 | 183 (PDF 187) | Convergence to a weak solution guaranteed by TVD/TVB does not guarantee the entropy solution; example inspired by [17] *(paraphrase)* | OUT (a) | general, no specific scheme (the example follows in 70) |
| 65 | 183 (PDF 187) | Example 8.10 set-up: viscosity form F = (f(u) + f(v))/2 - h/(2k)(v - u) Q(u, v), Q defined by the tautology, definitions of alpha_{j+1/2}, q_{j+1/2}, C, D *(paraphrase)* | none | definitions, identities |
| 66 | 183 (PDF 187) | This shows the role of Q is to add dissipation *(paraphrase)* | OUT (a) | interpretation |
| 67 | 183 (PDF 187) | "If we now assume that abs(alpha_{j+1/2}) <= q_{i+1/2} <= 1, (8.18) it is straightforward to see that the scheme satisfies Theorem 8.4 and, thus, is TVD." | IN, not in run set | HES-30 |
| 68 | 183 (PDF 187) | Redefine Q*(u, v) = (k/h)(f(u) - f(v))/(u - v) (8.19) *(paraphrase)* | none | definition |
| 69 | 184 (PDF 188) | "In this case, alpha_{i+1/2} = q_{i+1/2} and, if we choose k sufficiently small, (8.18) guarantees TVD-stability." | IN, not in run set | HES-31 |
| 70 | 184 (PDF 188) | Burgers' equation u_t + (u^2)_x = 0 with u0 = -1 for x < 0, 1 for x >= 0, numerical flux with Q* *(paraphrase)* | none | set-up |
| 71 | 184 (PDF 188) | "it is easily seen that F_{j+1/2}^n - F_{j-1/2}^n = 0. Hence, the scheme returns an entropy violating solution, confirming that TVD schemes are not guaranteed to compute the entropy solution." | IN, not in run set | HES-32 (two sentences, one assertion) |
| 72 | 184 (PDF 188) | "The problem here is that the dissipation in Q*, defined in (8.19), is not sufficient to establish a cell entropy inequality." | IN, not in run set | HES-33 |
| 73 | 184 (PDF 188) | Returning to the Lax-Friedrichs scheme, Q(u, v) = (k/h) max_u abs(f'(u)) *(paraphrase)* | none | identity |
| 74 | 184 (PDF 188) | "Since this is a monotone scheme, we know that it computes the entropy solution." | IN, not in run set | HES-34 |
| 75 | 184 (PDF 188) | "It satisfies (8.18) provided (k/h) max_u abs(f'(u)) <= 1, which we recognize as the CFL condition." / "As expected, the scheme is TVD." | IN, not in run set | HES-35 (two sentences, one assertion) |

8.2.1 counts: IN 15 (rows 7, 10, 13, 23, 30, 31, 36, 39, 41, 67, 69, 71, 72, 74, 75), plus 1 IN, merged (row 24, adds no
claim); OUT (a) 34; OUT (b) 1 (row 17).

#### 8.2.2 Entropy stability (printed pp. 184-198, PDF 188-202)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 184 (PDF 188) | As Ex. 8.10 shows, TV stability is necessary but not sufficient for computing the entropy solution; we must find schemes with a cell entropy condition (displayed) *(paraphrase)* | OUT (a) | general, no specific scheme |
| 2 | 184 (PDF 188) | Definition of eta, Psi; schemes with a cell entropy condition are called entropy stable *(paraphrase)* | none | definitions |
| 3 | 184-185 (PDF 188-189) | Example 8.11 set-up: linear wave equation (8.20), formulation (8.21) [21], entropy pair (u^2, a u^2), entropy production (8.22) *(paraphrase)* | none | set-up, identities |
| 4 | 185 (PDF 189) | Upwind (U_{j+1/2} = U_j): Delta S = -lambda(1 - lambda)(Delta- U_j)^2 *(paraphrase)* | none | identity |
| 5 | 185 (PDF 189) | This is negative provided only the CFL condition holds *(paraphrase)* | OUT (b) | a fully discrete cell entropy inequality (entropy u^2) for the upwind scheme; no kind states the fully discrete inequality (`entropy_stable_tadmor` is semi-discrete) |
| 6 | 185 (PDF 189) | Hence enforcing the cell entropy condition ensures stability *(paraphrase)* | OUT (a) | general |
| 7 | 185 (PDF 189) | With R_j, Delta S rewritten; for a > 0 and 0 <= lambda <= 1 this requires -1 <= R_j <= (1 - lambda)/(1 + lambda) <= 1 *(paraphrase)* | OUT (b) | fully discrete entropy condition of a general reconstruction scheme; no kind |
| 8 | 185 (PDF 189) | For lambda = 1 only the upwind scheme is admissible *(paraphrase)* | OUT (b) | as 7 |
| 9 | 185 (PDF 189) | Scheme with U_{j+1/2} = U_j + phi_{j+1/2} Delta+ U_j; the condition on phi_{j+1/2}/((1 - phi_{j-1/2}) r_j) *(paraphrase)* | none | set-up, derivation |
| 10 | 186 (PDF 190) | Fig. 8.4 caption (region where the linear scheme satisfies the entropy condition) | none | caption |
| 11 | 186 (PDF 190) | "Recall that the requirement for the scheme to be TVD is 0 <= phi_{j+1/2} <= 2(1 ^ r_j^+)," | IN, not in run set | HES-36 |
| 12 | 186 (PDF 190) | and that second order accuracy requires phi(1) = 1 *(paraphrase)* | OUT (a) | accuracy |
| 13 | 186 (PDF 190) | Conditions (8.23) for a cell entropy condition, re-expressed as 0 <= phi_{j+1/2} <= (1 - lambda)(1 ^ r_j^+) *(paraphrase)* | OUT (b) | fully discrete entropy condition of a four-point limited scheme; no kind (`entropy_stable_tadmor` takes a two-point flux, semi-discrete) |
| 14 | 186 (PDF 190) | The entropy condition is stronger than the TVD one (Fig. 8.5) *(paraphrase)* | OUT (a) | comparison of two regions, no kind |
| 15 | 186 (PDF 190) | The entropy condition generally does not allow phi(1) = 1, precluding higher-order accuracy *(paraphrase)* | OUT (a) | accuracy |
| 16 | 186 (PDF 190) | We should seek schemes that are TVD-stable and compute the entropy solution *(paraphrase)* | OUT (a) | general |
| 17 | 186 (PDF 190) | As in Ex. 8.10, this requires sufficient dissipation *(paraphrase)* | OUT (a) | general |
| 18 | 186 (PDF 190) | Such schemes, from a local cell entropy condition, are termed entropy stable and developed in [29, 30] *(paraphrase)* | none | naming, bibliographic |
| 19 | 186-187 (PDF 190-191) | Semi-discrete setting: three-point scheme, entropy pair, semi-discrete cell entropy condition (8.24), consistent numerical entropy flux; Fig. 8.5 caption *(paraphrase)* | none | set-up, caption |
| 20 | 187 (PDF 191) | If (8.24) holds in each cell, the entropy condition holds globally *(paraphrase)* | OUT (a) | general |
| 21 | 187 (PDF 191) | We focus on scalar laws where eta = u^2/2 is suitable; following [30], entropy conservative means (8.25), which gives equality in (8.24); the correspondence with eta' f' = psi' is clear *(paraphrase)* | none | definitions |
| 22 | 187-188 (PDF 191-192) | Rewriting (8.25) as a sum of four terms *(paraphrase)* | none | derivation |
| 23 | 188 (PDF 192) | "which defines the numerical entropy flux Psi_{j+1/2} = 1/2 (U_j + U_{j+1}) F_{j+1/2} - 1/2 Delta+ U_j F_{j+1/2}." | IN, not in run set | HES-37 |
| 24 | 188 (PDF 192) | Summing and reordering gives Delta+ U_j F_{j+1/2} = Delta+ zeta_j; F* defined as the average of f over [U_j, U_j+1]; the potential zeta = u f - psi *(paraphrase)* | none | derivation, definitions |
| 25 | 188 (PDF 192) | "This allows us to recover the entropy conservative flux Psi_{j+1/2} = 1/2 (U_j + U_{j+1}) F*_{j+1/2} - 1/2 (zeta_{j+1} + zeta_j)." | IN, not in run set | HES-38 |
| 26 | 188 (PDF 192) | F* rewritten in viscosity form, F* = (f(U_j+1) + f(U_j))/2 - Q*_{j+1/2} Delta+ U_j / 2 with Q* = integral of (2 xi - 1) f'(...) *(paraphrase)* | OUT (a) | identity between two forms of one flux (derivation) |
| 27 | 188 (PDF 192) | This is the viscosity form of Ex. 8.10, Q* controls the dissipation, and its careful definition is essential for the entropy solution; the next theorem gives a guideline [29] *(paraphrase)* | none | interpretation, announcement |
| 28 | 188 (PDF 192) | "Theorem 8.12. There exists a conservative scheme for which Q_{j+1/2} >= Q*_{j+1/2} is entropy stable." | IN, not in run set | HES-39 |
| 29 | 189 (PDF 193) | Proof of Theorem 8.12 | none | proof of 28 |
| 30 | 189 (PDF 193) | F* = (f(U_j) + f(U_j+1))/2 + O(Delta+ U_j), so the EC scheme is second order in smooth regions *(paraphrase)* | OUT (a) | accuracy |
| 31 | 190 (PDF 194) | Example 8.13: Q* rewritten in (8.26) *(paraphrase)* | none | identities |
| 32 | 190 (PDF 194) | Crude bound Q* <= max abs(f'), the dissipation of the local Lax-Friedrichs flux *(paraphrase)* | OUT (a) | a bound on Q*, no property of a scheme stated |
| 33 | 190 (PDF 194) | Sharper bound Q* <= (1/6) max abs(f'') abs(Delta+ U) *(paraphrase)* | OUT (a) | as 32 |
| 34 | 190 (PDF 194) | Bound by (1/Delta+ U) integral of abs(f'), the dissipation of the Engquist-Osher flux (6.9) *(paraphrase)* | OUT (a) | as 32 |
| 35 | 190 (PDF 194) | General viscous term; the maximum dissipation over increasing solutions is the Godunov flux's *(paraphrase)* | OUT (a) | as 32 |
| 36 | 190 (PDF 194) | "This confirms the entropy stability of Godunov's method, as discussed in Ex. 6.1." | IN, not in run set | HES-40 |
| 37 | 190-191 (PDF 194-195) | For a convex flux, Q* < 0 when Delta+ U < 0 (shock); for a rarefaction dissipation is needed; direct estimate Q* = (1/4)[f'(U_j+1) - f'(U_j)] *(paraphrase)* | OUT (a) | statements about Q*, derivation |
| 38 | 191 (PDF 195) | "Hence, sufficient dissipation is Q*_{j+1/2} = 1/4 [f'(U_{j+1}) - f'(U_j)]^+, which is closely related to that of the Lax-Wendroff flux discussed in section 5.2." | IN, not in run set | HES-41 (the "closely related" part is not covered) |
| 39 | 191 (PDF 195) | The analysis carries over to the fully discrete case [21] *(paraphrase)* | OUT (a) | general |
| 40 | 191 (PDF 195) | Theorem 8.14: the fully discrete forward Euler scheme is entropy stable if the semi-discrete one is *(paraphrase)* | OUT (a) | fully discrete entropy stability of every scheme; no kind (see note: no time-step condition is stated) |
| 41 | 191 (PDF 195) | Proof of Theorem 8.14 | none | proof of 40 |
| 42 | 191-192 (PDF 195-196) | Example 8.15 set-up: Burgers u_t + (u^2)_x = 0, entropy pair (u^2, 4/3 u^3), F_{j+1/2} = f(U_{j+1/2}), U_{j+1/2} = U_j + phi_{j+1/2}/2 Delta+ U_j *(paraphrase)* | none | set-up |
| 43 | 192 (PDF 196) | 0 <= phi <= 2 is required for TVD *(paraphrase)* | OUT (a) | a necessary condition ("required"); "TVD only if" is not a kind |
| 44 | 192 (PDF 196) | Hence U_{j+1/2} lies between U_j and U_j+1 *(paraphrase)* | OUT (a) | consequence of 43, not a scheme property |
| 45 | 192-193 (PDF 196-197) | Entropy production split, case choices (upwind for U_j, U_j+1 > 0, downwind for both < 0, sign of U_j + U_j+1 for shocks, sonic point) and the proof that Delta S^- <= 0 *(paraphrase)* | none | derivation |
| 46 | 193 (PDF 197) | "Hence, we have derived an entropy stable scheme [21] through the definition of phi_{j+1/2} as phi_{j+1/2} = { 1 - sign(U_j), U_j U_{j+1} > 0; 1 - sign(U_j + U_{j+1}), U_j >= 0 >= U_{j+1}; -2 U_j / Delta+ U_j, U_j < 0 < U_{j+1} }." | IN, not in run set | HES-42 |
| 47 | 193 (PDF 197) | Being upwind, it is only first order *(paraphrase)* | OUT (a) | accuracy |
| 48 | 193-194 (PDF 197-198) | Computation on [0, 1] with u(x, 0) = 0.5 - sin(2 pi x); Fig. 8.6 shows phi switching between extremes, first order *(paraphrase)* | OUT (a) | report of a computation |
| 49 | 193-194 (PDF 197-198) | Second-order version: entropy production for Burgers, assumptions on abs(U_{j+1/2} - U_j), total entropy production, the conditions phi <= abs(r_j), phi >= 2 - abs(r_j)^{-1}, and the limiter min(1, abs(r_j)) / max(1, 2 - abs(r_j)^{-1}) for entropy stability *(paraphrase)* | OUT (b) | entropy stability of a four-point limited flux; `entropy_stable_tadmor` takes a two-point flux; the derivation's assumption abs(U_{j+1/2} - U_j) <= 4/3 abs(U_j) is not a scheme |
| 50 | 194 (PDF 198) | When U_j and U_j+1 differ in sign the scheme reverts to first order *(paraphrase)* | OUT (a) | accuracy |
| 51 | 194-195 (PDF 198-199) | Fig. 8.7: regions with phi = 1 (local second order) but oscillations in phi at extrema and sonic points *(paraphrase)* | OUT (a) | report of a computation |
| 52 | 195-196 (PDF 199-200) | Can EC schemes of arbitrary spatial order be derived? Semi-discrete form, 2p-point flux, consistency F(u, ..., u) = f(u), order 2p definition, F*, general flux with coefficients alpha_i^p [19] *(paraphrase)* | none | set-up, definitions |
| 53 | 196 (PDF 200) | Theorem 8.16 (conditions 2 sum i alpha_i^p = 1, sum i^{2s-1} alpha_i^p = 0; the flux is consistent and of order O(h^{2p}); with Psi_{j+1/2} = sum alpha_i^p (Psi*(U_j, U_{j+i}) + ...), Psi*(U_j, U_{j+i}) = U_j F*(U_j, U_{j+i}), the scheme is entropy conservative) | IN, not in run set | HES-43 |
| 54 | 196-197 (PDF 200-201) | Proof of Theorem 8.16 | none | proof of 53 |
| 55 | 197 (PDF 201) | No fundamental limit to high-order EC schemes; more is needed for shocks *(paraphrase)* | OUT (a) | general |
| 56 | 197 (PDF 201) | Example 8.17: Burgers' equation with F_{j+1/2} = (1/3)(U_{j+1}^3 - U_j^3)/Delta+ U_j [31] *(paraphrase)* | none | set-up |
| 57 | 197 (PDF 201) | "If we assume that the solution is smooth, a Taylor expansion yields (F_{j+1/2} - F_{j-1/2})/h = (u^2)_x + h^2/6 (u^2)_xxx, indicating consistency and second order accuracy." | IN, not in run set | HES-44 (consistency; the order is not covered) |
| 58 | 197 (PDF 201) | Entropy flux Psi_{j+1/2} = U_j F_{j+1/2} = U_j/3 (U_{j+1}^2 + U_j U_{j+1} + U_j^2); with periodic BC the sum of its differences is 0 *(paraphrase)* | none | definition; the sum is a telescoping identity |
| 59 | 197 (PDF 201) | "Hence, the scheme is entropy conservative." | IN, not in run set | HES-45 |
| 60 | 198 (PDF 202) | Computation with u(x, 0) = 0.5 + sin(2 pi x): strong oscillations once the shock forms (Fig. 8.8), a consequence of entropy conservation *(paraphrase)* | OUT (a) | report of a computation |
| 61 | 198 (PDF 202) | Adding an eps k (U_j+1 - 2U_j + U_j-1)/h^2 term (vanishing viscosity) improves the result but smears the shock (Fig. 8.9) *(paraphrase)* | OUT (a) | report of a computation |

8.2.2 counts: IN 10 (rows 11, 23, 25, 28, 36, 38, 46, 53, 57, 59); OUT (a) 26; OUT (b) 5 (rows 5, 7, 8, 13, 49).

#### 9.1.1 Explicit strong stability preserving (SSP) Runge-Kutta schemes (printed pp. 223-227, PDF 227-231)

Conventions read outside the section (9.1, p. 223, PDF 227): Butcher form (9.4); Shu-Osher form (9.5), printed as
U^(0) = U^n, U^(i) = sum_{j=1}^{s} (alpha_ij U^(j) + k beta_ij L(U^(j))), i = 1 ... s + 1, U^{n+1} = U^(s+1). As printed
the inner sum runs over j = 1..s and includes U^(i) itself; we read it as the usual explicit form (j from 0 to i - 1).

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 223 (PDF 227) | For explicit schemes, the central result is as follows [11] *(paraphrase)* | none | announcement |
| 2 | 224 (PDF 228) | "Theorem 9.3. Assume that the Euler scheme is TVD-stable when solving (9.3) with time step k_FE. Provided alpha_ij, beta_ij are all semipositive, then the solution obtained with (9.5) with k <= C k_FE is TVD-stable. Here C >= 0 is a scheme-specific constant." | IN, not in run set | HES-46 |
| 3 | 224 (PDF 228) | Proof of Theorem 9.3 (consistency (9.6): row sums of alpha are 1) | none | proof of 2; (9.6) is a convention used by HES-46 |
| 4 | 224 (PDF 228) | So with semipositive alpha, beta (a convex combination of forward Euler steps) stability follows from forward Euler's *(paraphrase)* | IN, merged | restates Theorem 9.3 (HES-46); adds no claim |
| 5 | 224 (PDF 228) | Such schemes are called SSP; reviews [6, 4] *(paraphrase)* | none | naming |
| 6 | 224 (PDF 228) | k beta/alpha <= k_FE gives k <= C(alpha, beta) k_FE; maximize the SSP coefficient C(alpha, beta) = min_ij alpha_ij/beta_ij; complications illustrated by an example [4] *(paraphrase)* | none | definition, announcement |
| 7 | 225 (PDF 229) | Example 9.4 set-up: the standard second-order explicit two-stage scheme U^(1) = U^n + k L(U^n), U^{n+1} = U^n + k/2 (L(U^n) + L(U^(1))), scalar problem; its Shu-Osher form with alpha_22 = 0, beta_22 = 1/2 *(paraphrase)* | none | set-up, identity |
| 8 | 225 (PDF 229) | Since C(alpha_22, beta_22) = 0, stability does not follow from forward Euler *(paraphrase)* | OUT (a) | a statement about which form the argument applies to (the next rows give the same or a re-written method other values), not a property of the method; no kind |
| 9 | 225 (PDF 229) | "If we use the expression for U^(1) we recover a different scheme, U^{n+1} = (3/4 U^n + k/2 L(U^n)) + (1/4 U^(1) + k/2 L(U^(1))), with C(alpha, beta) = C(alpha_22, beta_22) = 1/2." / "In this case, stability follows from stability of the Euler scheme but at the cost of twice the number of time steps." | IN, not in run set | HES-47 (two sentences, one assertion) |
| 10 | 225 (PDF 229) | "This can be improved further by rewriting the scheme as U^{n+1} = 1/2 U^n + (1/2 U^(1) + k/2 L(U^(1))), (9.7) in which case C(alpha, beta) = C(alpha_22, beta_22) = 1." | IN, not in run set | HES-48 |
| 11 | 225 (PDF 229) | General two-stage scheme, consistency alpha_11 = 1, alpha_21 + alpha_22 = 1, second-order conditions, and the argument that C > 1 forces beta_21 < 0 *(paraphrase)* | none | derivation of 12 |
| 12 | 225 (PDF 229) | Hence the SSP coefficient of a 2-stage scheme cannot exceed one and (9.7) is the optimal second-order 2-stage SSP scheme *(paraphrase)* | OUT (b) | optimality over all second-order two-stage methods: the order conditions are nonlinear in alpha, beta and the class kinds take linear conditions only (as stage 1's GS-05 'optimal') |
| 13 | 225 (PDF 229) | Naming SSPERK(s, p); (9.7) is SSPERK(2,2) *(paraphrase)* | none | naming |
| 14 | 225-226 (PDF 229-230) | "To recover schemes of higher order, we may pursue the optimization outlined in the example above. An optimal third order 3-stage SSP Runge-Kutta scheme - SSPERK(3,3) - is given as [(9.8)]" / "The proof of optimality of SSPERK(3,3) with C(alpha, beta) = 1 is given in [4], using the approach outlined in Ex. 9.4, i.e., by deriving the order conditions and optimizing the SSP coefficients under these constraints." | IN, not in run set | HES-49 (the (9.8) sentence and the C = 1 sentence, one assertion; optimality and third order not covered) |
| 15 | 226 (PDF 230) | [4] shows the procedure cannot be continued: no fourth-order 4-stage SSPERK method with semipositive beta *(paraphrase)* | OUT (b) | non-existence over all fourth-order four-stage methods: nonlinear order conditions, as row 12 |
| 16 | 226 (PDF 230) | Effective SSP coefficient C_eff = (1/s) max_{alpha, beta} C(alpha, beta) to account for the number of stages *(paraphrase)* | none | definition |
| 17 | 226 (PDF 230) | "Note that for SSPERK(2,2) we recover C_eff = 1/2 and C_eff = 1/3 for SSPERK(3,3)." | IN, not in run set | HES-50 |
| 18 | 226 (PDF 230) | More stages can improve C_eff dramatically *(paraphrase)* | OUT (a) | general |
| 19 | 226 (PDF 230) | An interesting example is the optimal SSPERK(10,4) [4]: (ten displayed stages) *(paraphrase)* | none | introduces the method of row 20 |
| 20 | 226-227 (PDF 230-231) | "This scheme is optimal among all explicit fourth order 10-stage schemes and has an effective SSP coefficient of C_eff = 3/5, i.e, it is about twice as efficient as SSPERK(3,3) while being fourth order accurate." | IN, not in run set | HES-51 (C_eff = 3/5; optimal, fourth order and "about twice" not covered) |
| 21 | 227 (PDF 231) | The 10-stage scheme can be implemented with two extra variables (low storage); other low-storage methods in [4] *(paraphrase)* | OUT (a) | storage, no kind |
| 22 | 227 (PDF 231) | For a general explicit scheme the optimal SSP coefficient cannot exceed the number of stages [4], i.e., C_eff <= 1 *(paraphrase)* | OUT (b) | a bound over all consistent explicit s-stage methods: consistency is not a linear condition on the Shu-Osher coefficients, and without it the class kinds' classes contain trivial members (beta = 0) of any c |

9.1.1 counts: IN 6 (rows 2, 9, 10, 14, 17, 20), plus 1 IN, merged (row 4); OUT (a) 3 (rows 8, 18, 21); OUT (b) 3 (rows 12, 15, 22).

#### 9.1.2 Implicit SSP Runge-Kutta schemes (printed pp. 227-228, PDF 231-232)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 227 (PDF 231) | Backward Euler rewritten with gamma > 0 [4] as a combination of U^n and a forward Euler step of size k/gamma; TV estimate *(paraphrase)* | none | derivation |
| 2 | 227 (PDF 231) | So \|\|U^{n+1}\|\|_TV <= \|\|U^n\|\|_TV for any gamma, backward Euler is SSP for k <= gamma k_FE, and since gamma is arbitrary for arbitrarily large k *(paraphrase)* | OUT (a) | SSP of an implicit method; every SSP kind is for explicit Runge-Kutta methods |
| 3 | 227 (PDF 231) | The result does not extend beyond first order [12] *(paraphrase)* | OUT (a) | implicit methods; order |
| 4 | 227 (PDF 231) | Theorem 9.5: an implicit multistage scheme of order p > 1 has bounded SSP coefficient *(paraphrase)* | OUT (a) | implicit methods |
| 5 | 227 (PDF 231) | No rigorous bound on implicit C_eff is known; searches [4] suggest C_eff <= 2 *(paraphrase)* | OUT (a) | implicit methods; report of searches |
| 6 | 227 (PDF 231) | So implicit SSP methods are inefficient compared with explicit ones *(paraphrase)* | OUT (a) | general |
| 7 | 227 (PDF 231) | Implicit SSP methods can still be derived in the form (9.5); the optimal second-order SSPIRK(s,2) coefficients are given *(paraphrase)* | none | introduces a method |
| 8 | 227 (PDF 231) | C_eff = 2 for SSPIRK(s,2) *(paraphrase)* | OUT (a) | implicit method; no kind (`ssp_coefficient` takes explicit methods) |
| 9 | 227 (PDF 231) | The optimal scheme is diagonally implicit *(paraphrase)* | OUT (a) | structure, no kind |
| 10 | 228 (PDF 232) | SSPIRK(s,3) coefficients (gamma_1 ... gamma_4) *(paraphrase)* | none | introduces a method |
| 11 | 228 (PDF 232) | Its SSP coefficient is C = s - 1 + sqrt(s^2 - 1) < 2s, confirming C_eff < 2 *(paraphrase)* | OUT (a) | implicit method |
| 12 | 228 (PDF 232) | Higher-order implicit SSP methods up to sixth order are in [4] *(paraphrase)* | none | bibliographic |
| 13 | 228 (PDF 232) | They are generally diagonally implicit and, since C_eff < 2, useful only in special situations *(paraphrase)* | OUT (a) | general |

9.1.2 counts: IN 0; OUT (a) 9; OUT (b) 0.

#### 10.1.2 TVD stable high-order schemes (printed pp. 240-247, PDF 244-251)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 240 (PDF 244) | FCT lacks a stability theory; return to 8.2.1 and consider flux limiters phi_{j+1/2} = phi(r_j), r_j = Delta- U_j / Delta+ U_j *(paraphrase)* | none | set-up |
| 2 | 240 (PDF 244) | phi(1) = 1 is required for second order *(paraphrase)* | OUT (a) | accuracy |
| 3 | 240 (PDF 244) | TVD schemes need the TVD region (Fig. 8.5) for a choice of the two fluxes; an example inspired by [39] *(paraphrase)* | none | announcement |
| 4 | 240 (PDF 244) | Example 10.1 set-up: u_t + u_x = 0, periodic; low-order flux called "the Lax-Friedrichs flux", printed as F^{n,L}_{j+1/2} = U^n_j; high-order Lax-Wendroff flux (1 + lambda)/2 U_j + (1 - lambda)/2 U_j+1; modified flux U_j + phi_{j+1/2} (1 - lambda)/2 Delta+ U_j; the goal is a TVD scheme *(paraphrase)* | none | set-up (note: the printed low-order flux U_j is the upwind flux for a = 1, not Lax-Friedrichs; see in_hesB.json notes) |
| 5 | 241 (PDF 245) | The added term is antidiffusion since 0 <= lambda <= 1; the limiter controls the compression to reach second order without oscillations *(paraphrase)* | OUT (a) | interpretation, accuracy |
| 6 | 241 (PDF 245) | Rewrite with Delta+ U_j = Delta- U_j / r_j; the form of Theorem 8.4 with C_{j-1/2} (10.4), D_{j+1/2} = 0 *(paraphrase)* | none | identities |
| 7 | 241 (PDF 245) | "Thus, TVD-stability is ensured by the requirement 0 <= lambda/2 [2 + (1 - lambda)(phi_{j+1/2}/r_j - phi_{j-1/2})] <= 1." | IN, not in run set | HES-52 |
| 8 | 241 (PDF 245) | "This condition can be met provided (0 <= lambda <= 1 to ensure stability) 0 <= phi(r) <= 2, 0 <= phi(r) <= 2r, (10.5) assuming that phi(r) = 0, r <= 0." | IN, not in run set | HES-53 |
| 9 | 241 (PDF 245) | With phi = 0 the scheme reduces to first order; r <= 0 at smooth extrema agrees with Theorem 8.7 *(paraphrase)* | OUT (a) | accuracy |
| 10 | 241 (PDF 245) | In the notation of Theorem 4.5, 0 <= phi(r) <= 2(1 ^ r^+) (10.6), the TVD domain of admissible phi (Fig. 10.1) *(paraphrase)* | IN, merged | the same region as (10.5), HES-53; adds no claim |
| 11 | 241 (PDF 245) | Beam-Warming flux and scheme, to show how the TVD region depends on the scheme *(paraphrase)* | none | set-up |
| 12 | 241 (PDF 245) | Beam-Warming upwinds more than Lax-Wendroff; phi(r) = r in (10.4) gives Beam-Warming *(paraphrase)* | OUT (a) | identity of two schemes, comparison |
| 13 | 242 (PDF 246) | Fig. 10.1 caption; the flux-limited form; for schemes on (U_{j-2}, ..., U_j) the antidiffusion should be a convex combination of Lax-Wendroff and Beam-Warming [39]; matching gives phi(r) = 1 - theta(r) + r theta(r) and the constraints r <= phi <= 1 (r <= 1), 1 <= phi <= r (r >= 1) *(paraphrase)* | none | caption, design choice and its consequence (constraints on phi, no property claimed) |
| 14 | 242 (PDF 246) | "Combining these with the previous conditions yields the TVD-region illustrated in Fig. 10.1." | IN, not in run set | HES-54 |
| 15 | 242 (PDF 246) | As expected, phi(1) = 1 is a natural member of the TVD region *(paraphrase)* | OUT (a) | membership of one point, accuracy motivation; no scheme property |
| 16 | 242 (PDF 246) | Within the region the limiter design is flexible; many limiters proposed (Fig. 10.2) *(paraphrase)* | OUT (a) | general |
| 17 | 242 (PDF 246) | Chakravarthy-Osher limiter phi(r) = max[0, min(r, beta)], 1 <= beta <= 2 [32] *(paraphrase)* | none | definition |
| 18 | 242 (PDF 246) | beta = 1 (minmod) is the most dissipative of the limiters discussed *(paraphrase)* | OUT (a) | dissipation comparison |
| 19 | 242 (PDF 246) | "This property is easily realized from Fig. 10.2, from which it is clear that the minmod limiter traces the lower bound of the TVD-region and, thus, does not enable any compression." | IN, not in run set | HES-55 (read as: the minmod limiter lies in the TVD region; see unsure) |
| 20 | 242-243 (PDF 246-247) | The limiter max[0, min(2r, (2 + r)/3, 2)] proposed in [21] has third order for smooth solutions and is the Koren limiter *(paraphrase)* | OUT (a) | definition and accuracy |
| 21 | 243 (PDF 247) | Fig. 10.2 caption; the Sweby limiter max[0, min(beta r, 1), min(r, beta)], 1 <= beta <= 2 [39] *(paraphrase)* | none | caption, definition |
| 22 | 243 (PDF 247) | "The special case beta = 2, known as the Superbee limiter [34], traces the outer boundary of the TVD-domain and, thus, enables maximum compression." | IN, not in run set | HES-56 |
| 23 | 243 (PDF 247) | Smoother limiters: OSPRE [51] and van Leer [44]; more in [52, 40] *(paraphrase)* | none | definitions, bibliographic |
| 24 | 243 (PDF 247) | Limiters are generally symmetric, phi(1/r) = phi(r)/r; not required but preferred [4] *(paraphrase)* | OUT (a) | symmetry is no kind |
| 25 | 244 (PDF 248) | Extension to nonlinear scalar problems and systems is straightforward; 10.1.4 returns to it *(paraphrase)* | OUT (a) | general |
| 26 | 244 (PDF 248) | TVD-stability does not suffice for a cell entropy condition and the entropy solution; example adapted from [30, 31] *(paraphrase)* | OUT (a) | general |
| 27 | 244 (PDF 248) | Example 10.2: semi-discrete scheme with an E-flux, TVD form with C_{j-1/2}, D_{j+1/2} >= 0, which establishes TVD-stability *(paraphrase)* | OUT (b) | semi-discrete: no time stepping or CFL is stated, and the E-flux class is not a class any kind takes |
| 28 | 244 (PDF 248) | Consistency gives C Delta- U = 0 when Delta- U = 0 *(paraphrase)* | none | remark |
| 29 | 244 (PDF 248) | As in Ex. 8.5 such a scheme is at best first order *(paraphrase)* | OUT (a) | accuracy |
| 30 | 244 (PDF 248) | Modified scheme (10.7), equal to the central difference (f(U_j+1) - f(U_j-1))/2h, second order in the smooth case; its TVD form with C~, D~, r^-, r^+ *(paraphrase)* | OUT (a) | accuracy; the rest identities |
| 31 | 245 (PDF 249) | It is not possible to control r^-, r^+ to ensure TVD-stability *(paraphrase)* | OUT (a) | a remark on a design, not a property claim |
| 32 | 245 (PDF 249) | Limited scheme (10.8) and its TVD-form coefficients *(paraphrase)* | none | definition |
| 33 | 245 (PDF 249) | By (10.5) the scheme (10.8) is TVD *(paraphrase)* | OUT (b) | semi-discrete scheme with a general E-flux: no time stepping or CFL stated; class not a kind's class |
| 34 | 245-246 (PDF 249-250) | Cell entropy condition for (10.8): numerical flux H, integration by parts, Burgers f = u^2/2 with eta = u^2/2, the resulting integral *(paraphrase)* | none | derivation |
| 35 | 246 (PDF 250) | Since the scheme is TVD, C and D are positive *(paraphrase)* | none | proof step |
| 36 | 246 (PDF 250) | For U_j >= U_j+1 (entropy-satisfying shock) phi(r) <= 1 suffices for a cell entropy condition *(paraphrase)* | OUT (b) | entropy stability of a four-point limited flux; `entropy_stable_tadmor` takes a two-point flux |
| 37 | 246 (PDF 250) | For U_j+1 >= U_j more dissipation is needed, with phi below one, which rules out second order *(paraphrase)* | OUT (a) | accuracy |
| 38 | 246 (PDF 250) | A second-order TVD scheme with a cell entropy condition needs modifications; modified flux differences with coefficients a^+-_{j+1/2} restricted so the parentheses lie in [0, 2], modified indicators and flux H, and the condition on a^+- *(paraphrase)* | none | derivation |
| 39 | 247 (PDF 251) | The choice of a^+- depends on f and F; for Burgers and a Lax-Friedrichs flux a^+- >= 1/6 suffices for the cell entropy condition; other fluxes give other values [31] *(paraphrase)* | OUT (b) | entropy stability of a limited four-point flux whose a^+- are only bounded, not given; no two-point flux |

10.1.2 counts: IN 5 (rows 7, 8, 14, 19, 22), plus 1 IN, merged (row 10); OUT (a) 15; OUT (b) 4 (rows 27, 33, 36, 39).

#### Block totals (hesB)

IN 36 (8.2.1: 15; 8.2.2: 10; 9.1.1: 6; 9.1.2: 0; 10.1.2: 5), plus 3 "IN, merged" rows that add no claim. OUT (a) 87
(34 + 26 + 3 + 9 + 15), OUT (b) 13 (1 + 5 + 3 + 0 + 4). Rows marked none are not counted.
