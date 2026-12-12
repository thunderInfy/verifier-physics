# Published claims, stage 1: every sentence considered

Companion to [PREREG.md](PREREG.md). The selection rule (PREREG.md, section 1) is applied to every sentence of the
three chosen sections. **IN** sentences are claims of [claims.json](claims.json), with the claim id. **OUT**
sentences fail rule (a) (no claim kind states the property, or it is not a property of a specific scheme or
method or of a class given by stated conditions) or rule (b) (a spec would need something the source does not
state). Sentences that assert nothing (definitions, notation, set-up, announcements, proof steps of a statement
listed here) are grouped per paragraph and marked **none**; a paraphrase is marked *(paraphrase)*. Quotes are
verbatim up to formula typesetting (we write formulas in plain text).

Counts (table rows; a row may hold two sentences that make one assertion): **22 IN** (13 + 6 + 3) and **49 OUT**
(18 + 18 + 13); the rows marked none are not counted. Two IN entries (MFA-01, MFA-06) quote a leading clause with
the sentence for context; the clause is its own OUT row. Parts of IN sentences that no kind states (the "only if"
of Theorem 4.5, "reduces to the Roe scheme", "Lipschitz continuous", "optimal") are not extra rows; claims.json
lists each under `not_covered`.

## 1. Mishra, Fjordholm, Abgrall, lecture notes, Section 4.4 (printed pp. 48-50)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 48 | "The numerical results (particularly convergence results, Figures 4.12) show that most of the schemes of the previous section converge to the entropy solution of the scalar conservation law (4.1)." | OUT (a) | report of experiments on "most of the schemes", no specific scheme |
| 2 | 48 | "However, the Roe scheme (4.23) may not converge to the entropy solution in some cases." | IN | MFA-03 |
| 3 | 48 | "It is easy to design schemes that lead to incorrect or unstable solutions." | OUT (a) | no specific scheme |
| 4 | 48 | "One example is the scheme with the flux function (4.37)." | none | introduces (4.37) |
| 5 | 48 | "This flux gives the standard central difference scheme for the conservation law (4.1)." | OUT (a) | a name; quoted as context of MFA-01 |
| 6 | 48 | "As shown before, it ends up being unconditionally unstable, even for linear equations." | IN | MFA-01 |
| 7 | 48 | "Another possible flux is the one-sided flux (4.38)." | none | introduces (4.38) |
| 8 | 48 | "If we consider Burgers' equation with initial data (4.17), then the one-sided scheme (4.38) reduces to the Godunov scheme and will provide a good approximation of the solution." | OUT (a) | an identity of two schemes on one data set, and the quality of a computed approximation |
| 9 | 48 | "However, with initial data (4.18), the scheme (4.38) reduces to the Roe scheme and provides an incorrect approximation." | IN | MFA-02 (the "reduces to" part is not a kind; see claims.json) |
| 10 | 48 | "The above examples show that certain fluxes are stable whereas others are unstable." | OUT (a) | summary, no specific scheme |
| 11 | 48 | "Furthermore, some fluxes converge to the correct entropy solutions whereas others converge to wrong solutions." | OUT (a) | summary, no specific scheme |
| 12 | 48 | "The natural question is what the criteria are for the schemes to be stable and to converge to the entropy solutions of the scalar conservation law (4.1)." / "We provide answers in this and the following sections." / "First, we will identify certain features of the schemes presented so far." | none | announcements |
| 13 | 48 | Section 4.4.1, the generic form (4.39), "The update function H depends on 2p + 1 points.", the definition of the stencil | none | definitions |
| 14 | 48 | "All the schemes presented so far have p = 1 and are three-point schemes." | OUT (a) | stencil width is not a claim kind |
| 15 | 48 | "More general (2p + 1)-point schemes will be presented in the sequel." | none | announcement |
| 16 | 48 | Definition 4.4 (Conservative scheme) | none | definition |
| 17 | 48 | "Conservation is a natural requirement from a scheme as the solutions to the continuous problem (4.1) are conservative, in the sense that the integral of the solution is preserved over time." | OUT (a) | motivation; a property of the PDE |
| 18 | 48 | Theorem 4.5 | IN | MFA-04 (the "if" direction only is a kind) |
| 19 | 49 | Proof of Theorem 4.5 | none | proof steps of 18 |
| 20 | 49 | "The definition of conservation needs to be modified when boundaries are included in the discussion." | OUT (a) | remark on definitions |
| 21 | 49 | "Another crucial requirement is consistency." / Definition 4.6 (Consistency) | none | definition |
| 22 | 49 | "It is straightforward to check that all the two-point numerical flux functions presented so far are consistent." | IN | MFA-05 |
| 23 | 49 | "Consistency is a natural requirement to ensure that the scheme approximates the correct conservation law." | OUT (a) | motivation |
| 24 | 49 | "Conservation and consistency are shared by all the schemes discussed until now." | IN | MFA-08 |
| 25 | 49 | "However, these criteria do not ensure either stability or convergence;" | OUT (a) | general clause, no specific scheme; quoted as context of MFA-06 |
| 26 | 49 | "for instance, the central scheme (4.37) is both consistent and conservative, but fails to be stable." | IN | MFA-06 |
| 27 | 49 | "Similarly, the Roe scheme (4.23) is consistent and conservative, but does not converge to the entropy solution in certain numerical experiments." | IN | MFA-07 |
| 28 | 49 | "We need another criterion." | none | |
| 29 | 50 | "Recall from Theorem 3.10 that the conservation law (4.1) is monotonicity preserving, meaning that if U and V are entropy solutions of (4.1) with initial data U0 and V0, respectively, then [...]" | OUT (a) | a property of the PDE |
| 30 | 50 | "It is desirable for numerical schemes to posses this property." / "At the discrete level, it is defined by the following." / Definition 4.7 (monotone) | none | definition |
| 31 | 50 | "If (4.39) can be written in the finite volume form (4.14) with a two-point flux function (so p = 1 in (4.42)), then a sufficient condition for monotonicity is given by" Lemma 4.8 [monotone if and only if (4.44) and (4.45)] | OUT (a) | a criterion for a class of fluxes; no claim kind states monotonicity of a class (the class kinds state TVD and the local maximum principle) |
| 32 | 50 | "The proof of this lemma is left as an exercise to the reader." | none | |
| 33 | 50 | "Assume that the flux function f in (4.1) is a differentiable function. Then the following schemes are monotone:" | (lead-in) | carried into MFA-09 to MFA-12 |
| 34 | 50 | "The Lax-Friedrichs scheme (4.30) has a smooth C^1 numerical flux function." | OUT (a) | smoothness of a flux is not a kind (the monotone part is 36) |
| 35 | 50 | "Explicit computations result in dF/da = (f'(a) + dx/dt)/2, dF/db = (f'(b) - dx/dt)/2." | OUT (a) | an identity for derivatives; no stated-identity form covers it |
| 36 | 50 | "The condition (4.45) then follows from the CFL condition (4.10)." | IN | MFA-09 |
| 37 | 50 | "The Rusanov scheme (4.32) is monotone." / "The proof follows as above." | IN | MFA-10 |
| 38 | 50 | "The Engquist-Osher scheme (4.33) has a smooth numerical flux." | OUT (a) | smoothness |
| 39 | 50 | "A direct calculation shows that dF/da = (f'(a) + \|f'(a)\|)/2, dF/da = (f'(b) - \|f'(b)\|)/2." (the second is printed with da; read as db) | OUT (a) | identity for derivatives |
| 40 | 50 | "Furthermore, the CFL condition (4.45) is a consequence of (4.10)." / "Hence, the Engquist-Osher scheme is monotone." | IN | MFA-11 |
| 41 | 50 | "The Godunov scheme (4.15) has a Lipschitz continuous flux function and is monotone." | IN | MFA-12 (the Lipschitz part: OUT (a), no kind) |
| 42 | 50 | "If e.g. Uj <= Uj+1 then increasing Uj will shrink the interval over which the minimum in (4.15) is taken, while increasing Uj+1 will expand it." | none | proof sketch of 41 |
| 43 | 50 | "On the other hand, it is easy to check that the central flux (4.37), the one-sided flux (4.38) and the Roe flux (4.23) are not monotone." | IN | MFA-13 |
| 44 | 50 | "Thus, monotonicity of the scheme provides a demarcation between robust and potentially non-robust schemes." | OUT (a) | judgement, no kind |

Section 1: IN 13 (rows 2, 6, 9, 18, 22, 24, 26, 27, 36, 37, 40, 41, 43); OUT 18 (rows 1, 3, 5, 8, 10, 11, 14, 17, 20,
23, 25, 29, 31, 34, 35, 38, 39, 44).

## 2. Gottlieb and Shu 1998, Sections 2 and 3 (journal pp. 75-79)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 75 | "In this section we will show a numerical example, using the standard minmod based MUSCL second order spatial discretization [14]." / "We will compare the results of TVD versus non-TVD second order Runge-Kutta time discretizations." | none | announcements |
| 2 | 75-76 | the set-up: Burgers (2.1), Riemann data (2.2), the conservative difference, u^-, u^+ | none | set-up |
| 3 | 76 | "The monotone flux h is the Godunov flux" | OUT (b) | "monotone flux" (h non-decreasing in u^-, non-increasing in u^+) is not the scheme monotonicity of `monotone_under_cfl`; reading it as that would need a CFL the sentence does not give |
| 4 | 76 | "and the now standard minmod function is given by" | none | definition |
| 5 | 76 | "It is easy to prove, by using Harten's Lemma [4], that the Euler forward time discretization with this second order MUSCL spatial operator is TVD under the CFL condition (1.6): [...] (2.3)" | IN | GS-01 |
| 6 | 76 | "Thus dt = dx/(2 max_j \|u_j^n\|) will be used in all our calculations." | none | set-up |
| 7 | 76 | "The TVD second order Runge-Kutta method we consider is the one given in [12]:" (2.4) | IN | GS-02 |
| 8 | 76 | "the non-TVD method we use is" (2.5) | IN, merged | the property is stated again in 10; one claim, GS-03 |
| 9 | 76 | "It is easy to verify that both methods are second order accurate in time." | OUT (a) | order of a Runge-Kutta method: no claim kind |
| 10 | 76 | "The second one (2.5) is however clearly non-TVD, since it has negative betas in both stages (i.e. it partially simulates backward in time with wrong upwinding)." | IN | GS-03 |
| 11 | 76 | "If the operator L is linear (for example the first order upwind scheme applied to a linear PDE), then both Runge-Kutta methods (actually all the two stage, second order Runge-Kutta methods) yield identical results (the two stage, second order Runge-Kutta method for a linear ODE is unique)." | OUT (a) | identity of methods on linear operators; no kind |
| 12 | 76 | "However, since our L is nonlinear, we may and do observe different results when the two Runge-Kutta methods are used." | OUT (a) | experiment |
| 13 | 76 | "In Figure 1 we show the result of the TVD Runge-Kutta method (2.4) and the non-TVD method (2.5), after the shock moves about 50 grids (400 time steps for the TVD method, 528 time steps for the non-TVD method)." | OUT (a) | experiment (it calls (2.4) TVD again: GS-02) |
| 14 | 76 | "We can clearly see that the non-TVD result is oscillatory (there is an overshoot)." | OUT (a) | describes a computed solution |
| 15 | 76-77 | "Such oscillations are also observed when the non-TVD Runge-Kutta method coupled with a second order TVD MUSCL spatial discretization is applied to a linear PDE (u_t + u_x = 0)." | OUT (a) | experiment |
| 16 | 77 | "Moreover, for some Runge-Kutta methods, if one looks at the intermediate stages, i.e. u^(i) for 1 <= i < m in (1.8), one observes even bigger oscillations." | OUT (a) | experiment, methods unnamed |
| 17 | 77 | "Such oscillations may render difficulties when physical problems are solved, such as the appearance of negative density and pressure for Euler equations of gas dynamics." | OUT (a) | |
| 18 | 77 | "On the other hand, the TVD Runge-Kutta method guarantees that each middle stage solution is also TVD." | IN | GS-04 |
| 19 | 77 | "This simple numerical test convinces us that it is much safer to use a TVD Runge-Kutta method for solving hyperbolic problems." | OUT (a) | judgement |
| 20 | 78 | "In this section we will try to identify the optimal (in the sense of CFL coefficient and the cost incurred by L~ if it appears) TVD Runge-Kutta methods of m-stage, m-th order, for m = 2, 3, 4, written in the form (1.8)." | none | announcement |
| 21 | 78 | "For second order m = 2, we can choose beta_10 and alpha_21 as free parameters." / "The other coefficients are then given as [12]:" (3.1) | OUT (b) | the family of all two-stage second-order methods is cut out by order conditions, nonlinear in alpha, beta; class conditions must be linear |
| 22 | 78 | Proposition 3.1 | IN | GS-05 (the "optimal" part: OUT (b), as 21) |
| 23 | 78 | Proof of Proposition 3.1 | none | proof of the optimality part |
| 24 | 78 | "For the third order case m = 3, the general Runge-Kutta method consists of a two parameter family as well as two special cases of one parameter families [9]." | OUT (b) | order conditions |
| 25 | 78 | "We can similarly prove the following proposition:" Proposition 3.2 | IN | GS-06 (the "optimal" part: OUT (b)) |
| 26 | 78 | "The proof is more technical, and is given in the Appendix." | none | |
| 27 | 78 | "For the fourth order case m = 4, the general Runge-Kutta method again consists of a two parameter family as well as three special cases of one parameter families [9]." | OUT (b) | order conditions |
| 28 | 78 | "Unfortunately, this time we cannot avoid the appearance of negative beta_ik:" | OUT (b) | announces Proposition 3.3 (row 29) |
| 29 | 79 | Proposition 3.3: "The four stage, fourth order Runge-Kutta scheme (1.8) with a nonzero CFL coefficient c in (1.12) must have at least one negative beta_ik." | OUT (b) | the class (all four-stage fourth-order methods) is cut out by nonlinear order conditions; also (1.12) uses L~ (row 31) |
| 30 | 79 | "We thus must settle for finding an efficient solution containing L~, which maximizes c/(4+i), [...]" / "We use a computer program and the help of optimization routines to achieve this goal." | none | method of search |
| 31 | 79 | "The following is the best method we can find:" (3.4) "with a CFL coefficient c = 0.936 in (1.12)." | OUT (b) | c of (1.12) treats each beta < 0 term as a step of the adjoint operator L~; no claim kind has L~ (`ssp_class_preserves` applies one F to every term; `ssp_coefficient` is the radius of absolute monotonicity, 0 for a method with a negative weight); docs/dev-rerun-wrong-fields.md records a wrong field from the same gap. For the record, by hand: alpha_21/beta_21 = (951/1600)/(5000/7873) = 7487223/8000000 = 0.93590..., which rounds to 0.936; the other ratios we computed by hand (alpha_20/\|beta_20\| ~ 0.938, alpha_31/\|beta_31\| ~ 0.938, alpha_32/beta_32 = 0.9375) are larger; not checked with a tool |
| 32 | 79 | "Notice that two L~s must be computed." | none | |
| 33 | 79 | "The effective CFL coefficient, comparing with an ideal case without L~s, is 0.936 x 4/6 = 0.624." | OUT (b) | as 31 |
| 34 | 79 | "Since it is difficult to solve the global optimization problem, we do not claim that (3.4) is the optimal 4 stage, 4th order TVD Runge-Kutta method." | OUT (a) | disclaims a claim |

Section 2: IN 6 (rows 5, 7, 10 with 8 merged, 18, 22, 25); OUT 18 (rows 3, 9, 11, 12, 13, 14, 15, 16, 17, 19, 21, 24,
27, 28, 29, 31, 33, 34).

## 3. Tadmor 1984, Section 2 (journal pp. 370-372)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 370 | "We consider difference schemes (2.1a) which admit a conservative form (2.1b), and are serving as consistent approximations to the scalar conservation law (2.2)." and the notation that follows (v_v(t), k, dx, lambda = k/dx, p, h Lipschitz and consistent) | none | set-up |
| 2 | 370 | "We begin by putting the scheme (2.1) in an increment form: [...] (2.3a), (2.3b)" | none | definitions |
| 3 | 370 | "adding and subtracting f_v to the RHS of (2.1b) and making use of (2.3), (2.1a) reads (2.4)" | OUT (a) | identity of two forms, for every scheme; no kind |
| 4 | 370 | "Next, we denote (2.5)" Q | none | definition |
| 5 | 370 | "Noting the identity [...], the incremental coefficients C+- equal (2.6)" | OUT (a) | identity |
| 6 | 371 | "Inserting this into (2.4), our scheme then assumes the form (2.7), which reveals the role Q plays as the numerical viscosity coefficient." | OUT (a) | identity for every scheme (the `viscosity_form` stated identity is for one given flux) |
| 7 | 371 | "We will therefore use Q as a measurement of the amount of viscosity present in such a scheme." | none | |
| 8 | 371 | "Remark. In the case of 3-point schemes, p = 1, this measure of viscosity is rather general in the sense that such schemes are completely determined by their coefficient of numerical viscosity, e.g., [10]." | OUT (a) | characterisation of a class; no kind |
| 9 | 371 | "We do not claim such generality for (2p + 1)-point schemes p > 1: this definition of numerical viscosity is in fact 3-point oriented, as we shall see in a more precise form later on." | OUT (a) | disclaimer |
| 10 | 371 | "Let TV[v(t)] [...] denote the total variation of the computed solution at time t; we then have the following" | none | definition |
| 11 | 371 | Lemma 2.1 | IN | T84-01 |
| 12 | 371 | Proof of Lemma 2.1 ("The inequalities (2.8), expressed in terms of the incremental coefficients in (2.6), are translated into (2.9)." / "A straightforward calculation, based on the incremental form (2.4) and the inequalities (2.9), shows the nonincrease in total variation, TV[v(t + k)] <= TV[v(t)], see [5].") | none | proof of 11 |
| 13 | 371 | "Lemma 2.1 implies, in particular, the convergence of the scheme (2.1), provided its numerical viscosity coefficient meets the requirement (2.8): one can select a boundedly a.e. converging subsequence, v_v(t; dx'), such that its limit [...] satisfies (2.2) in the weak sense, e.g., [1], [3], [9]." | OUT (a) | a compactness/convergence statement for a class; no kind |
| 14 | 371 | "Weak solutions of (2.2) however, are not necessarily unique." | OUT (a) | the PDE |
| 15 | 371 | "The lower bound on the LHS of (2.8) requiring that much of viscosity for convergence to a limit weak solution, does not guarantee this weak solution to be the physically relevant one:" | OUT (a) | general clause, no specific scheme; quoted with 16 for context |
| 16 | 371 | "it is well known, for example, that the 3-point Courant-Isaacson-Rees scheme where Q_{v+1/2} = lambda \|Delta f/Delta v\|, may admit limit weak solutions violating the physically relevant entropy condition, e.g., [5], [12];" | IN | T84-02 |
| 17 | 371 | "thus, a greater amount of viscosity is required for the entropy condition to hold." | OUT (a) | general |
| 18 | 371 | "In the next section we discuss Godunov's scheme which turns out to play a central role in determining that additional required amount." | none | announcement |
| 19 | 371-372 | "We note in passing, the fundamentally different role played by the upper bound on the numerical viscosity, appearing on the RHS of (2.8)." / "It is related to the hyperbolic nature of the approximated equation (2.2), as it amounts to the CFL-like condition, see (2.5), (2.10), which usually results in placing a limitation on the mesh ratio, lambda, being used (recall that h(...) may depend on lambda as well)." | OUT (a) | 2 sentences: an equivalence of two conditions for every scheme; no kind |
| 20 | 372 | "A stricter CFL condition of this type was introduced in [9]." | OUT (a) | bibliographic |
| 21 | 372 | "In particular, the numerical flux of a difference scheme satisfying (2.10) admits the consistency relation (2.11)." | OUT (b) | (2.11) is a relation with two equal middle arguments for every scheme satisfying (2.10); `consistent` is per scheme and sets all arguments equal |
| 22 | 372 | "Such essentially 3-point schemes include, beside the standard 3-point schemes, several of the recently constructed second-order accurate converging schemes, e.g., [5], [8]." | OUT (b) | the schemes are not given |
| 23 | 372 | "Finally, we would like to point out that by halving the CFL number, one obtains a maximum principle; that is," Lemma 2.2 | IN | T84-03 |
| 24 | 372 | Proof of Lemma 2.2 | none | proof of 23 |

Section 3: IN 3 (rows 11, 16, 23); OUT 13 (rows 3, 5, 6, 8, 9, 13, 14, 15, 17, 19, 20, 21, 22).

OUT by rule: (a) 39 rows, (b) 10 rows (Section 2 rows 3, 21, 24, 27, 28, 29, 31, 33; Section 3 rows 21, 22). "IN"
rows: 22, plus "IN, merged" (Section 2 row 8), which adds no claim.

## Read but not selected (outside the three sections)

Before the sections were fixed we read, in the same notes, Chapter 2 (pp. 13-19), the rest of Chapter 4 (pp.
37-58) and Chapter 5 (pp. 59-76), all of Tadmor 1984 and all of Gottlieb-Shu 1998. Sentences there that rule (a)
and (b) would likely admit, listed so that a reviewer can see what the section choice left out (no readings or
predictions were written for them):

- Notes: Lemma 2.3 (p. 14, central scheme energy growth), Lemma 2.4 and 2.5 (pp. 16, 18, upwind L2, L1, L-infinity
  stability under |a| dt/dx <= 1), the upwind recast (2.17) (p. 15), the 1.3 dx / 0.9 dx experiment sentences (p.
  16); p. 51 "The Godunov, Engquist-Osher, Lax-Friedrichs and Rusanov schemes (under a CFL condition like (4.10)) are
  examples of three-point monotone schemes." (a restatement of MFA-09 to MFA-12); Lemma 4.9 (p. 51), Lemma 4.12 (i)
  (p. 53), Lemma 4.13 (p. 53); p. 62 (Godunov formally first order), Exercise 5.3 (p. 63, Lax-Wendroff second
  order), p. 63 (Lax-Wendroff not monotonous), p. 66 (Lax-Wendroff and Beam-Warming not TVD), p. 66-67 (the
  evolution step TVD with exact or Lax-Friedrichs Riemann solvers), p. 72 (nonlinear limiters needed for TVD
  second order), (5.34) (p. 73, Sweby's region), Exercise 5.9 (p. 73), (5.45) (p. 75), p. 76 ((5.46) not TVD,
  Lemma 5.10, "The second-order high resolution schemes are TVD").
- Tadmor 1984: p. 375 (Lax-Friedrichs Q = 1, the most viscosity allowed by (2.8)), p. 376 (the modified scheme
  (4.4) has Q = 1/2), p. 377 (an E scheme is total variation and maximum norm nonincreasing), p. 379 ("E schemes,
  like monotone ones, are at most first-order accurate").
- Gottlieb-Shu 1998: Lemma 1.1 and 1.2 (pp. 74-75).
