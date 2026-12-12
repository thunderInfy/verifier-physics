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
