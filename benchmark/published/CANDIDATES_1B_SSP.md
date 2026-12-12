# Published claims, stage 1b, SSP share: every sentence considered

Companion to [ADDENDUM_1B_SSP.md](ADDENDUM_1B_SSP.md). Stage 1's selection rule (PREREG.md, section 1) is applied,
unchanged, to every sentence of the sections chosen in ADDENDUM_1B_SSP.md section 1. **IN** sentences are claims of
[claims_1b_SSP.json](claims_1b_SSP.json), with the claim id; **IN, duplicate** sentences assert a property of a
method that an earlier IN sentence (the book's, where both say the same thing) already asserts, and are listed under
that claim's `duplicates`. **OUT** sentences fail rule (a) or rule (b). Rows marked **none** assert nothing
(definitions, notation, announcements, proof steps of a listed statement) and are paraphrased.

**Quotes.** These sources are not openly licensed, so this file does not reproduce them: an IN row keeps its one
sentence (or one table row), verbatim up to formula typesetting; an OUT or none row keeps only the first eight words of
the sentence, then `[...]`, or our paraphrase. Page and row number locate every sentence. Printed page first, PDF page
in brackets.

**Who classified.** Four reading sessions (language models) read the page images and classified every sentence under
a written brief that quotes the rule and lists the checker's time-stepping kinds; the session that wrote this addendum
mapped IN rows to claims, merged duplicates, and changed three verdicts (the rows "yields C(alpha,beta) = 0" for one
Shu-Osher form, Chapter 2 row 38, Chapter 3 rows 5 and 13: IN to OUT (a), with the reason in the row). No other
verdict of the readers was changed. No specialist reviewed the classification.

Counts (rows; none rows not counted): **64 IN rows** (22 claims and 42 duplicate rows), **268 OUT (a)**, **66 OUT
(b)**. Per source in ADDENDUM_1B_SSP.md section 8.

## 1. Chosen sections, sentence by sentence

### GKS11 Chapter 2, Strong Stability Preserving Explicit Runge-Kutta Methods (printed pp. 9-24, PDF 22-37)

| # | Printed p. (PDF p.) | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 9 (22) | *(paraphrase)* 2.1 Overview: the chapter describes the context of SSP methods, explicit SSP RK methods as convex combinations of forward Euler steps, the Shu-Osher form, [...] | none | announcement |
| 2 | 9-10 (22-23) | *(paraphrase)* 2.2 Motivation: SSP methods arose for hyperbolic PDEs with discontinuous solutions; method of lines for u_t + f(u)_x = 0 (2.1): a spatial discretization [...] | none | set-up |
| 3 | 10 (23) | *(paraphrase)* The critical questions: which combinations of spatial and time discretizations are stable and convergent, what analysis is appropriate, what if the solution [...] | none | questions |
| 4 | 10 (23) | *(paraphrase)* "Let us look at a simple example: the linear one-way wave equation." Example 2.1: u_t + u_x = 0 (2.3) with u(x,0) = g(x) and a periodic boundary condition. | none | set-up |
| 5 | 10 (23) | "For this equation, the exact solution is simply [...]" | OUT (a) | statement about the PDE |
| 6 | 10 (23) | *(paraphrase)* Discretize u_x by the first order backward difference u_x = (u_j - u_{j-1})/Dx (2.4); with forward Euler: u_j^{n+1} = u_j^n - (Dt/Dx)(u_j^n - u_{j-1}^n) (2.5). | none | definition of the scheme |
| 7 | 10 (23) | "A standard von Neumann L^2 stability analysis of this method shows that it is stable for Dt/Dx <= 1." | IN | claim GKS-01 |
| 8 | 10 (23) | "This is a linear problem, and if the [...]" | OUT (a) | convergence theorem |
| 9 | 10 (23) | "This analysis makes sense in this case because [...]" | OUT (a) | motivation |
| 10 | 10 (23) | "But what if the PDE is nonlinear?" | none | question |
| 11 | 10 (23) | "In that case, if a numerical method is [...]" | OUT (a) | convergence theorem; no specific scheme |
| 12 | 10 (23) | "But if the PDE is nonlinear and the [...]" | OUT (a) | convergence / motivation |
| 13 | 10 (23) | "Furthermore, L^2 stability does not tell the whole [...]" | OUT (a) | motivation, no specific scheme |
| 14 | 10-11 (23-24) | "For hyperbolic partial differential equations with discontinuous solutions, [...]" | OUT (a) | motivation |
| 15 | 11 (24) | "For these equations, we need something more powerful: [...]" | OUT (a) | motivation |
| 16 | 11 (24) | "However, the problem is that unlike linear stability, [...]" | OUT (a) | motivation |
| 17 | 11 (24) | "For this reason, a tremendous amount of effort [...]" | OUT (a) | motivation; no specific scheme named |
| 18 | 11 (24) | "However, for actual computation, higher order time discretizations [...]" | OUT (a) | motivation; no specific method |
| 19 | 11 (24) | "So our challenge is to find higher order [...]" | OUT (a) | motivation |
| 20 | 11 (24) | *(paraphrase)* Summary of the SSP idea; assumption (2.6): there is Dt_FE with ||u + Dt F(u)|| <= ||u|| for 0 <= Dt <= Dt_FE, for all u; definition: the method is SSP with [...] | none | definitions |
| 21 | 12 (25) | "Explicit SSP Runge-Kutta methods were first introduced by [...]" | OUT (a) | history / purpose; methods not given; the formal content is Theorem 2.1 (row 27) |
| 22 | 12 (25) | "It is for this reason that SSP methods [...]" | none | terminology |
| 23 | 12 (25) | "The key observation in the development of SSP [...]" | OUT (b) | "certain" methods: the class is not given by stated conditions here (the precise version is Theorem 2.1, row 27) |
| 24 | 12 (25) | *(paraphrase)* An explicit RK method in Butcher form (2.9); it can also be written in the form (2.10), "where consistency requires that sum_{j=0}^{i-1} alpha_ij = 1." | none | definitions |
| 25 | 12 (25) | "This form (often called the Shu-Osher form) is [...]" | OUT (a) | identity between two forms (rewriting), not a preservation claim |
| 26 | 12 (25) | "This observation motivates the following theorem:" | none | announcement |
| 27 | 12-13 (25-26) | Theorem 2.1 ([92] Section 2): "If the forward Euler method applied to (2.2) is strongly stable under the time step restriction Dt <= Dt_FE, i.e. (2.6) holds, and if alpha_ij, beta_ij >= 0, then the solution obtained by the Runge-Kutta method (2.10) satisfies the strong stability bound ||u^{n+1}|| <= ||u^n|| under the time step restriction Dt <= C(alpha,beta) Dt_FE, (2.11) where C(alpha,beta) = min_{i,j} alpha_ij/beta_ij, and the ratio is understood as infinite if beta_ij = 0." | IN | claim GKS-02 |
| 28 | 13 (26) | *(paraphrase)* Proof of Theorem 2.1: each stage is a convex combination of forward Euler steps; convexity of ||.|| gives ||u^(i)|| <= ||u^n|| when (beta_ij/alpha_ij) Dt <= [...] | none | proof |
| 29 | 13 (26) | "Remark 2.1. We note that the proof breaks [...]" | none | remark about the proof |
| 30 | 13 (26) | "However, if the alpha_ij coefficients are non-negative and [...]" | OUT (a) | downwind operators |
| 31 | 13-14 (26-27) | "Given the ODEs u_t = F(u) and u_t [...]" | OUT (a) | downwind operators (index "i,k" under min as printed, presumably i,j) |
| 32 | 14 (27) | *(paraphrase)* The proof follows as above, with negative beta_ij steps being downwinded Euler steps; downwinded methods come in Chapter 10; "Until that chapter, we [...] | none | proof / announcement / convention |
| 33 | 14 (27) | "It is interesting that the stable time step [...]" | OUT (a) | structural remark, no kind |
| 34 | 14 (27) | *(paraphrase)* C has been called a "CFL coefficient" in the literature; the book avoids this, since the CFL condition relates time step and grid size while C relates the [...] | none | terminology |
| 35 | 14 (27) | *(paraphrase)* Theorem 2.1 gives a sufficient restriction but does not say whether it is necessary, nor how to find SSP methods or the one with the largest C. | none | comment on the theorem |
| 36 | 14 (27) | "This is further complicated by the fact that [...]" | OUT (a) | about representations in general, no specific method or kind |
| 37 | 14 (27) | *(paraphrase)* Example 2.2: "Consider the two-stage second order Runge-Kutta method, based on the trapezoidal rule:" u^(0) = u^n (2.13a); u^(1) = u^(0) + Dt F(u^(0)) [...] | none | definition of the method |
| 38 | 14 (27) | "Note that this is in the Shu-Osher form [...]" | OUT (a) | the value 0 of C(alpha, beta) for one Shu-Osher form: no kind states the ratio of a form, and the method-level reading (C >= 0) asserts nothing (the reader marked it IN; our decision, the same for all three such rows) |
| 39 | 14 (27) | "However, using the equation for u^(1), we can [...]" | none | announcement of rows 40-41 |
| 40 | 14 (27) | "For instance, u^{n+1} = 3/4 u^(0) + 1/4 Dt F(u^(0)) + 1/4 u^(1) + 1/2 Dt F(u^(1)) (2.14) yields C(alpha,beta) = 1/2." | IN | claim GKS-03 |
| 41 | 14 (27) | "This is still not optimal; rewriting (2.13c) as u^{n+1} = 1/2 u^(0) + 1/2 u^(1) + 1/2 Dt F(u^(1)) (2.15) yields C(alpha,beta) = 1." | IN | claim GKS-04 |
| 42 | 14 (27) | "In fact, this is the optimal value of C(alpha,beta) for this method." | IN | claim GKS-05 |
| 43 | 15 (28) | *(paraphrase)* Much research seeks methods with the largest SSP coefficient; the search grew more sophisticated, aided by the link to the radius of absolute monotonicity; [...] | none | history |
| 44 | 15 (28) | "They were later proven optimal among all Runge-Kutta [...]" | OUT (b) | optimality over a class defined by order (non-linear); no C value stated |
| 45 | 15 (28) | "In the following sections we present some optimal [...]" | none | announcement |
| 46 | 15 (28) | "In this section, we look at the class [...]" | OUT (b) | class defined by order conditions (not linear in alpha, beta); bound over the class not expressible |
| 47 | 15 (28) | Theorem 2.2 ([26]): "If we require beta_ij >= [...] | OUT (b) | "optimal" over order class; the theorem states no C value (C = 1 of SSPRK(2,2) is stated on p. 19, row 58) |
| 48 | 15 (28) | "We will refer to this method as SSPRK(2,2)." | none | naming |
| 49 | 15-16 (28-29) | *(paraphrase)* Proof of Theorem 2.2: general two-stage second order Shu-Osher form, order conditions (2.17) with free beta_10, alpha_21; C > 1 leads to beta_20 < 0, a [...] | none | proof |
| 50 | 16 (29) | "While this method is optimal among all second [...]" | OUT (b) | optimality / existence over classes defined by order; no method printed here |
| 51 | 16 (29) | "These can be found in Chapters 4 and [...]" | none | pointer |
| 52 | 16 (29) | "In this section, we look at the class [...]" | OUT (b) | class defined by order conditions |
| 53 | 16 (29) | Theorem 2.3: "If we require beta_ij >= 0, [...] | OUT (b) | "optimal" over order class; no C value in the theorem (C = 1 of SSPRK(3,3) on p. 19, row 58) |
| 54 | 16 (29) | "We refer to this method as SSPRK(3,3)." | none | naming |
| 55 | 16-18 (29-31) | *(paraphrase)* Proof of Theorem 2.3: Butcher-like form (2.18), relations (2.19); third order conditions give a two-parameter family and special cases [83]; non-negative [...] | none | proof steps of row 53 |
| 56 | 19 (32) | "SSPRK(3,3) is widely known as the Shu-Osher method, [...]" | none | naming / usage |
| 57 | 19 (32) | "Although this method is only third order accurate, [...]" | OUT (a) | order of accuracy, storage, popularity |
| 58 | 19 (32) | "Although both the SSPRK(2,2) and SSPRK(3,3) methods have SSP coefficient C = 1, which permits a time step of the same size as forward Euler would permit, it is clear that the computational cost is double and triple (respectively) that of the forward Euler." | IN | claim GKS-06 |
| 59 | 19 (32) | *(paraphrase)* Definition: effective SSP coefficient C_eff = C/m, m = number of function evaluations per step (typically the number of stages). | none | definition |
| 60 | 19 (32) | "In the case of SSPRK(2,2) and SSPRK(3,3) the effective SSP coefficient is C_eff = 1/2 and C_eff = 1/3, respectively." | IN, duplicate | dup GKS-06 |
| 61 | 19 (32) | "While in this case the increase in the [...]" | none | commentary |
| 62 | 19 (32) | "For a given order of accuracy, if we [...]" | OUT (b) | class defined by order |
| 63 | 19 (32) | "More importantly, optimal SSPRK methods with more stages [...]" | OUT (b) | "optimal", "typically", class by order |
| 64 | 19 (32) | "For instance, the optimal five-stage, third order method SSPRK(5,3) [(2.20)] has C_eff ~ 0.53, larger than that of SSPRK(3,3)." | IN | claim GKS-07 |
| 65 | 20 (33) | "Although optimal two-stage second order and three-stage third [...]" | OUT (b) | class defined by order (negated existence) |
| 66 | 20 (33) | "In [62, 26] it was proved that all [...]" | OUT (b) | class defined by order (same content as Theorem 2.4) |
| 67 | 20 (33) | *(paraphrase)* The four-stage fourth order method written with coefficients c_ij (2.21) and their relation to alpha_ij, beta_ij (2.22). | none | set-up |
| 68 | 20 (33) | "This relationship makes it clear that if all [...]" | OUT (a) | positivity of Butcher coefficients; not a kind (identity between forms) |
| 69 | 20 (33) | "Once again, we solve the order conditions up [...]" | OUT (a) | order conditions |
| 70 | 20-21 (33-34) | "General Case. If two parameters alpha2 and alpha3 [...]" | OUT (a) | solution of the order conditions |
| 71 | 21 (34) | "Special Case I. If alpha2 = alpha3 the [...]" | OUT (a) | order conditions |
| 72 | 21 (34) | "Special Case II. If alpha2 = 1, the [...]" | OUT (a) | order conditions |
| 73 | 21 (34) | "Special Case III. If alpha3 = 0 the [...]" | OUT (a) | order conditions |
| 74 | 21 (34) | Theorem 2.4: "If we require beta_ij >= 0, [...] | OUT (b) | class defined by order conditions (non-linear), negated; not expressible as ssp_class_preserves(_exists) |
| 75 | 21-22 (34-35) | *(paraphrase)* Proof of Theorem 2.4: General Case, five sub-cases each forcing a negative c_ij; "If 6 alpha2 alpha3 - 4(alpha2 + alpha3) + 3 = 0, or if alpha2 = 0 or if [...] | none | proof steps of row 74 |
| 76 | 22 (35) | "But beta21 = 1/2, so in the case where all beta_ij's are non-negative, the SSP coefficient (2.11) is equal to zero." | IN | claim GKS-08 |
| 77 | 23 (36) | *(paraphrase)* Special Case II: c31 >= 0 forces w4 < 0, then c43 = w4 < 0; Special Case III: c20 = -c21, one must be negative; neither allows all non-negative beta_ij. | none | proof steps of row 74 |
| 78 | 23 (36) | "As we noted above, the SSP property can [...]" | OUT (a) | downwind operators |
| 79 | 23 (36) | "Such methods will be addressed in Chapter 10." | none | pointer |
| 80 | 23 (36) | "The good news is that one can still [...]" | OUT (b) | existence in a class defined by order (non-linear) |
| 81 | 23 (36) | "Spiteri and Ruuth [98, 97] developed fourth order [...]" | OUT (b) | methods not printed; class by order |
| 82 | 23 (36) | "The most popular fourth order method is the [...]" | none | history |
| 83 | 23 (36) | *(paraphrase)* SSPRK(5,4) displayed (Shu-Osher coefficients, transcribed in build_1b_ssp.py). | none | definition |
| 84 | 23 (36) | "This method has SSP coefficient C = 1.508, and effective SSP coefficient C_eff = 0.302, which means that this method is higher order and only slightly less efficient than the popular SSPRK(3,3)." | IN | claim GKS-09 |
| 85 | 23 (36) | "This method was numerically found to be optimal." | OUT (b) | "optimal" over an order class |
| 86 | 23 (36) | "If we are willing to add more stages, we can obtain a method (developed in [55]) with twice as large a value of C_eff." | IN | claim GKS-10 |
| 87 | 23 (36) | "This method also has rational coefficients and a [...]" | OUT (a) | storage |
| 88 | 24 (37) | *(paraphrase)* SSPRK(10,4) displayed (transcribed in build_1b_ssp.py). | none | definition |
| 89 | 24 (37) | "This method has SSP coefficient C = 6, and effective SSP coefficient C_eff = 3/5." | IN | claim GKS-11 |
| 90 | 24 (37) | "It is optimal among all fourth order, ten-stage [...]" | OUT (b) | "optimal" over an order class |
| 91 | 24 (37) | "As we see from the effective SSP coefficient, the cost of additional stages is more than offset by the larger SSP coefficient." | IN | claim GKS-12 |
| 92 | 24 (37) | *(paraphrase)* Chapter 6 gives a low-storage implementation of this method and presents low-storage methods of orders two and three optimal in C. | none | announcement |
| 93 | 24 (37) | "Adding stages allows us to find methods with [...]" | OUT (b) | classes defined by order |
| 94 | 24 (37) | "Unfortunately, adding stages can only take us so [...]" | none | transition |
| 95 | 24 (37) | "It will not allow us to obtain higher [...]" | OUT (a) | order barrier |
| 96 | 24 (37) | "We will see in Chapter 5 that explicit [...]" | OUT (a) | order barrier ("order at most 4") |

Counts: IN 13 (rows, duplicates included), OUT (a) 30, OUT (b) 17.

### GKS11 Chapter 3, The SSP Coefficient for Runge-Kutta Methods (printed pp. 25-42, PDF 38-55)

| # | Printed p. (PDF p.) | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 25 (38) | "In Chapter 2 we referred to the SSP [...]" | none | framing |
| 2 | 25 (38) | "But as we showed in Example 2.2, by [...]" | OUT (a) | representation dependence; no kind (the method claims of Example 2.2 are IN in Ch. 2) |
| 3 | 25 (38) | "In the following example we show that it [...]" | OUT (a) | about the set of representation values, no kind |
| 4 | 25 (38) | *(paraphrase)* Example 3.1: recall the trapezoidal method of Example 2.2: u^(1) = u^n + Dt F(u^n) (3.1a); u^{n+1} = u^n + 1/2 Dt F(u^n) + 1/2 Dt F(u^(1)) (3.1b). | none | definition |
| 5 | 25 (38) | "In this form, we obtain C(alpha,beta) = 0 [...]" | OUT (a) | the value 0 of C(alpha, beta) for one Shu-Osher form: no kind states the ratio of a form, and the method-level reading (C >= 0) asserts nothing (the reader marked it IN; our decision, the same for all three such rows) |
| 6 | 25 (38) | "However, using equation (3.1a), we can rewrite (3.1b) to obtain a positive value of C(alpha,beta)." | IN, duplicate | dup GKS-04 |
| 7 | 25 (38) | "For instance, (3.1b) can be written in the form (2.14) u^{n+1} = 3/4 u^n + 1/4 Dt F(u^n) + 1/4 u^(1) + 1/2 Dt F(u^(1)), (3.2) which yields C(alpha,beta) = 1/2." | IN, duplicate | dup GKS-03 |
| 8 | 25 (38) | "This is still not optimal; (3.1b) is also equivalent to (2.15) u^{n+1} = 1/2 u^n + 1/2 u^(1) + 1/2 Dt F(u^(1)), (3.3) which yields C(alpha,beta) = 1." | IN, duplicate | dup GKS-04 |
| 9 | 25 (38) | "It turns out that this is the largest possible value of C(alpha,beta) for this method." | IN, duplicate | dup GKS-05 |
| 10 | 25-26 (38-39) | "In fact, it is possible to obtain any value of C(alpha,beta) <= 1 by multiplying (3.1a) by any constant 0 <= alpha^ <= 1/2 and adding zero in the form alpha^ u^(1) - alpha^ (u^n + Dt F(u^n)) to (3.1b) to obtain u^{n+1} = (1 - alpha^)(u^n + (1 - 2 alpha^)/(2 - 2 alpha^) Dt F(u^n)) + alpha^ (u^(1) + 1/(2 alpha^) Dt F(u^(1))) (3.4) which has C(alpha,beta) = 2 alpha^." | IN, duplicate | dup GKS-04 |
| 11 | 26 (39) | *(paraphrase)* Some methods can be written with fewer stages than the original representation; "Such methods are said to be reducible." | none | definition |
| 12 | 26 (39) | *(paraphrase)* Example 3.2: "Consider the method" u^(1) = u^n - Dt F(u^n) (3.5a); u^{n+1} = 2 u^n - u^(1) (3.5b). | none | definition |
| 13 | 26 (39) | "For this method, we obtain C(alpha,beta) = 0, [...]" | OUT (a) | the value 0 of C(alpha, beta) for one Shu-Osher form: no kind states the ratio of a form, and the method-level reading (C >= 0) asserts nothing (the reader marked it IN; our decision, the same for all three such rows) |
| 14 | 26 (39) | "However, this method is reducible: (3.5b) can be rewritten as u^{n+1} = u^n + Dt F(u^n), which is just the forward Euler method, with C(alpha,beta) = 1." | IN | claim GKS-13 |
| 15 | 26 (39) | "Note that the stage u^(1) need not be [...]" | none | comment |
| 16 | 26 (39) | *(paraphrase)* C(alpha,beta) is called the apparent SSP coefficient; the SSP coefficient of a method is C = max over representations of C(alpha,beta) (3.6); the chapter [...] | none | definitions / announcements |
| 17 | 26 (39) | "In Section 3.5, we demonstrate by a constructive [...]" | OUT (b) | necessity over all methods (same content as Theorem 3.3, row 73) |
| 18 | 27 (40) | *(paraphrase)* 3.1: explicit vs implicit methods; the modified Shu-Osher form u^(i) = v_i u^n + sum_{j=1}^m (alpha_ij u^(j) + Dt beta_ij F(u^(j))), 1 <= i <= m+1, u^{n+1} [...] | none | definitions |
| 19 | 27 (40) | "Since consistency requires that v_i + sum_{j=1}^m alpha_ij [...]" | OUT (a) | identity between forms (rewriting), covers implicit methods; the preservation claim is Theorem 3.1 |
| 20 | 27 (40) | *(paraphrase)* "This suggests a way to generalize Theorem 2.1 to implicit methods." Certain defective methods must be excluded: definition of zero-well-defined (unique [...] | none | announcement / definition |
| 21 | 28 (41) | *(paraphrase)* Example 3.3: a two-stage method in modified Shu-Osher form u^(1) = u^(2) + f(u^(1)), u^(2) = u^(1) + f(u^(1)), u^{n+1} = u^(2); with f(u) = 0 both stage [...] | none | example set-up |
| 22 | 28 (41) | "Hence this method is not zero-well-defined." | OUT (a) | implicit method; zero-well-definedness is not a kind |
| 23 | 28 (41) | "Clearly, methods that are not zero-well-defined are of [...]" | OUT (a) | not a kind |
| 24 | 28 (41) | Theorem 3.1: "Suppose that F satisfies the forward Euler condition (2.6), and let u^n denote the solution at step n given by applying a zero-well-defined Runge-Kutta method (3.7) to the initial value problem (2.2). Then the solution satisfies the strong stability bound ||u^{n+1}|| <= ||u^n|| if the time step satisfies 0 <= Dt <= C(alpha,beta) Dt_FE (3.11) where now C(alpha,beta) = min_{i,j} alpha_ij/beta_ij if all alpha_ij, beta_ij, v_i are non-negative, 0 otherwise. As before, we consider the ratio alpha_ij/beta_ij to be infinite if beta_ij = 0." | IN, duplicate | dup GKS-02 |
| 25 | 28-29 (41-42) | *(paraphrase)* Proof of Theorem 3.1: norm bound (3.12), the largest-norm stage q, the case 1 - sum_j alpha_qj = 0 handled via zero-well-definedness. | none | proof |
| 26 | 29-30 (42-43) | *(paraphrase)* 3.1.1 Vector notation: matrices alpha, beta ((m+1) x (m+1), last column zero), vectors y, f, Kronecker products, compact form y = v~ u^n + alpha~ y + Dt [...] | none | notation |
| 27 | 30 (43) | *(paraphrase)* Example 3.4: the trapezoidal method as u^(1) = u^n, u^(2) = u^(1) + Dt F(u^(1)), u^{n+1} = 3/4 u^(1) + 1/4 Dt F(u^(1)) + 1/4 u^(2) + 1/2 Dt F(u^(2)) (3.14), [...] | none | representation, no claim |
| 28 | 30 (43) | *(paraphrase)* 3.2: to discuss the maximum over representations one needs a unique way to refer to a method; the Shu-Osher and modified Shu-Osher forms "are very [...] | none | set-up |
| 29 | 31 (44) | *(paraphrase)* 3.2.1: take alpha = 0, so v = e; derivation (3.16)-(3.19): beta_0 = (I - alpha)^{-1} beta; (3.16) is the Butcher form (3.20) with beta_0 = [[A, 0], [b^T, [...] | none | derivation / identity |
| 30 | 31 (44) | "The Butcher form of a given method is [...]" | OUT (a) | uniqueness of a representation, not a kind |
| 31 | 31 (44) | "What if I - alpha is singular?" | none | question |
| 32 | 31 (44) | "It turns out that this holds only for [...]" | OUT (a) | not a kind |
| 33 | 31-32 (44-45) | Lemma 3.1: "Let alpha, beta be the coefficients [...] | OUT (a) | equivalence of representation properties, not a kind |
| 34 | 32 (45) | *(paraphrase)* Proof of Lemma 3.1. | none | proof |
| 35 | 32 (45) | *(paraphrase)* 3.2.2: a Butcher form can represent one method in several ways (permuting stages; fewer equivalent stages = reducible); only DJ-reducibility is considered; [...] | none | definitions |
| 36 | 33 (46) | *(paraphrase)* Example 3.5: "Consider a method with" v = (1,0,0)^T, alpha = beta = [[0,0,0],[1/2,1/2,0],[1,0,0]] (3.22). | none | definition |
| 37 | 33 (46) | "Since alpha_32 = beta_32 = 0, the second [...]" | OUT (a) | identity between two forms (reducibility) |
| 38 | 33 (46) | "Clearly, restricting our discussion to irreducible methods is [...]" | none | convention |
| 39 | 33 (46) | "The Shu-Osher and modified Shu-Osher forms are useful [...]" | none | repeated set-up |
| 40 | 33 (46) | "The Butcher form is unique for irreducible methods, [...]" | OUT (a) | uniqueness of representation; not a kind |
| 41 | 33 (46) | *(paraphrase)* This section presents a form unique for irreducible methods that makes the true SSP coefficient (3.6) apparent; it is related to the radius of absolute [...] | none | announcement |
| 42 | 33-34 (46-47) | *(paraphrase)* Derivation: a modified Shu-Osher form with alpha_ij/beta_ij = r for all beta_ij != 0, alpha_r = r beta_r; if I + r beta_0 is invertible, beta_r = beta_0 (I [...] | none | derivation |
| 43 | 34 (47) | *(paraphrase)* Definition: the canonical Shu-Osher form y = v_r u^{n-1} + alpha_r (y + (Dt/r) f) (3.25). | none | definition |
| 44 | 34 (47) | "Note also that the Butcher form (3.16), with [...]" | OUT (a) | identity between forms |
| 45 | 34 (47) | *(paraphrase)* Program 3.1 (MATLAB, Butcher form to canonical Shu-Osher form) and its description. | none | code |
| 46 | 34 (47) | "Since C(alpha_r, beta_r) = r as long as [...]" | OUT (a) | general characterisation of C over all RK methods (incl. implicit); not a claim about one method or a linearly defined class |
| 47 | 34 (47) | "Hence the SSP coefficient of the method with [...]" | OUT (a) | same: characterisation of C (the checker's own definition), not a kind |
| 48 | 34 (47) | "In fact, the following theorem tells us that [...]" | OUT (a) | announcement of Theorem 3.2 (characterisation) |
| 49 | 34 (47) | "In other words, a Runge-Kutta method with SSP [...]" | OUT (a) | characterisation / identity between forms |
| 50 | 35 (48) | Theorem 3.2: "Consider a Runge-Kutta method with Butcher [...] | OUT (a) | characterisation of C for every RK method (identity between (3.6) and (3.27)); this is how the checker defines C, not a property of a specific method or linear class |
| 51 | 35 (48) | *(paraphrase)* The theorem gives C in terms of an unambiguous representation; the proof uses two lemmas, which also give a way to compute C; (3.27) was introduced in [62], [...] | none | commentary / history |
| 52 | 35 (48) | "In addition to its theoretical usefulness, the canonical [...]" | OUT (a) | implementation, not a kind |
| 53 | 35 (48) | "For many optimal SSP methods, this form results [...]" | OUT (a) | storage |
| 54 | 35 (48) | *(paraphrase)* "This will be examined in detail in Chapter 6." "We now present two technical lemmas needed for the proof of Theorem 3.2." | none | announcements |
| 55 | 35 (48) | Lemma 3.2: "Let alpha, beta be Shu-Osher arrays [...] | OUT (a) | invertibility lemma, not a kind |
| 56 | 35-36 (48-49) | *(paraphrase)* Proof of Lemma 3.2. | none | proof |
| 57 | 36 (49) | Lemma 3.3: "Let alpha, beta be Shu-Osher arrays [...] | OUT (a) | characterisation lemma, not a kind |
| 58 | 36-37 (49-50) | *(paraphrase)* Proof of Lemma 3.3 (series for S(z), T(z)); "Theorem 3.2 follows easily from Lemmas 3.2 and 3.3", with the two-line argument. | none | proof |
| 59 | 37 (50) | "We can formulate the radius of absolute monotonicity [...]" | none | announcement |
| 60 | 37 (50) | "Recalling that by (3.9) v = (I - [...]" | OUT (a) | equivalent characterisation of C |
| 61 | 37 (50) | "Lemmas 3.2 and 3.3 imply that we can [...]" | OUT (a) | characterisation |
| 62 | 37 (50) | *(paraphrase)* "Thus, given any method, we can compute its SSP coefficient by bisection." For each r, construct the canonical form and check whether alpha_C, v_C are [...] | none | algorithm |
| 63 | 37 (50) | "If they are, then C >= r. If [...]" | OUT (a) | characterisation (bisection criterion), no specific method |
| 64 | 37 (50) | *(paraphrase)* The bisection algorithm is Program 3.2; the following example shows how the conditions fail if r exceeds C. | none | announcement |
| 65 | 37 (50) | *(paraphrase)* Example 3.6: "Consider again the explicit trapezoidal rule method, from Example 2.2. The method has" beta_0 = [[0,0,0],[1,0,0],[1/2,1/2,0]] (3.33). | none | definition |
| 66 | 37-38 (50-51) | "Taking r = 1/2, we find v_{1/2} = (1, 1/2, 5/8)^T, alpha_{1/2} = [[0,0,0],[1/2,0,0],[1/8,1/4,0]], (3.34) which is the form (2.14), with C(alpha,beta) = 1/2." | IN, duplicate | dup GKS-03 |
| 67 | 38 (51) | "Taking r = 1 gives v_1 = (1, 0, 1/2)^T, alpha_1 = [[0,0,0],[1,0,0],[0,1/2,0]] (3.35) which corresponds to the form (2.15), with C(alpha,beta) = 1." | IN, duplicate | dup GKS-04 |
| 68 | 38 (51) | "On the other hand, if we take r > 1, we find that alpha_31 < 0, so that C(alpha,beta) = 0." | IN, duplicate | dup GKS-05 |
| 69 | 38 (51) | *(paraphrase)* Program 3.2 (MATLAB bisection for the radius of absolute monotonicity, rmax = 1000, eps = 1e-12) and its description. | none | code |
| 70 | 39-40 (52-53) | *(paraphrase)* 3.4: past searches for optimal explicit SSP RK methods [62, 26, 27, 97, 98, 87], mostly in Shu-Osher form (linear inequality constraints, many variables); [...] | none | optimisation formulation; no property of a specific method |
| 71 | 40 (53) | "In this section we discuss the necessity of [...]" | none | announcement |
| 72 | 40 (53) | "We show that for any Runge-Kutta method it [...]" | OUT (b) | necessity over all methods (same as Theorem 3.3) |
| 73 | 40 (53) | Theorem 3.3: "Given any irreducible method with SSP [...] | OUT (b) | negated preservation for the class "irreducible methods with SSP coefficient C": not a linear condition on alpha, beta, so not an ssp_class_* spec; it is a statement about all methods (the sharpness built into the definition of C) |
| 74 | 40-41 (53-54) | *(paraphrase)* Proof of Theorem 3.3 (construction (3.37)-(3.41) with alpha^ = sgn(alpha), v^ = sgn(v); "Thus monotonicity is violated by one of the stages of the method."; [...] | none | proof |
| 75 | 41 (54) | "Consider the classical four-stage, fourth order Runge-Kutta method, which has A = [[0],[1/2, 0],[0, 1/2, 0],[0, 0, 1, 0]], b = (1/6, 1/3, 1/3, 1/6)^T, and C(beta_0) = 0." | IN, duplicate | dup GKS-08 |
| 76 | 41 (54) | *(paraphrase)* "Taking r = 1, we find" v_1 = (1, 1/2, 3/4, 1/4, 3/8)^T, alpha_1 = [[0],[1/2, 0],[-1/4, 1/2, 0],[1/4, -1/2, 1, 0],[1/24, 1/4, 1/6, 1/6, 0]]. | none | computation |
| 77 | 42 (55) | "So we can construct an initial value problem for which the forward Euler condition is satisfied but max-norm monotonicity is violated by using (3.38), with v^ = (1,1,1,1,1)^T, alpha^ = [[0],[1, 0],[-1, 1, 0],[1, -1, 1, 0],[1, 1, 1, 1, 0]]." | IN, duplicate | dup GKS-08 |
| 78 | 42 (55) | *(paraphrase)* Computing the stages gives (y_3)_3 = 3/4 v^_3 - 1/4 alpha^_31 + 1/2 alpha^_32 = 3/2, so alpha^ is replaced by [...] | none | computation completing row 77 |

Counts: IN 12 (rows, duplicates included), OUT (a) 25, OUT (b) 3.

### GKS11 Chapter 5, Bounds and Barriers for SSP Runge-Kutta Methods (printed pp. 63-76, PDF 76-89)

| # | Printed p. (PDF p.) | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 63 (76) | *(paraphrase)* Chapter intro: collects bounds on the SSP coefficient and order barriers; two questions: (1) highest order of an explicit or implicit RK method with [...] | none | announcement |
| 2 | 63 (76) | "Some of these results are very restrictive; for [...]" | OUT (a) | Order barriers are not a kind (brief, NOT-a-kind list); implicit part also out. The contrapositive form (explicit order >= 5 => C = 0) would be a class given by order conditions, nonlinear, so OUT (b) as well. |
| 3 | 63 (76) | "Furthermore, the allowable step size (or equivalently, the [...]" | OUT (b) | No method, class or number; "relatively small" cannot be written without invention. |
| 4 | 63 (76) | *(paraphrase)* Recalls that the SSP property guarantees monotonicity in arbitrary convex functionals for arbitrary starting values and equations, given forward Euler [...] | none | restatement of the definition |
| 5 | 63 (76) | "This is a very strong requirement, and imposes [...]" | OUT (b) | "other properties" unnamed; nothing formalisable. |
| 6 | 63 (76) | *(paraphrase)* Recalls that Theorem 2.1 required alpha_ij, beta_ij >= 0 in the Shu-Osher form (2.10). | none | recall of a hypothesis |
| 7 | 63 (76) | "We will show that the coefficients in the Butcher form must satisfy a similar requirement, A >= 0 and b > 0, to have a non-zero SSP coefficient." | IN, duplicate | dup GKS-14 (A >= 0 part; the b > 0 part needs irreducibility, not covered) |
| 8 | 63-64 (76-77) | "Unfortunately, this requirement leads to order barriers for [...]" | OUT (a) | order barrier |
| 9 | 64 (77) | *(paraphrase)* This section discusses stage order and the barriers. | none | announcement |
| 10 | 64 (77) | "It is important to recall that these barriers [...]" | OUT (a) | order barriers; linear SSP is not a kind |
| 11 | 64 (77) | *(paraphrase)* 5.1.1: stage order is the key ingredient; Definition 5.1 (5.1a), (5.1b); each stage approximates u(t_n + c_i h); stage truncation error tau_i via Taylor [...] | none | definitions and derivation |
| 12 | 64 (77) | "For arbitrarily stiff problems, Runge-Kutta methods cannot in [...]" | OUT (a) | convergence / order |
| 13 | 64 (77) | "Instead, the rate of convergence for such problems [...]" | OUT (a) | convergence rate, stage order |
| 14 | 65 (78) | *(paraphrase)* 5.1.2 intro: return to order barriers; a sequence of observations on stage order and positivity of coefficients of explicit SSP RK methods. | none | announcement |
| 15 | 65 (78) | "Observation 5.1. Explicit Runge-Kutta methods have stage order [...]" | OUT (a) | stage order is not a kind |
| 16 | 65 (78) | *(paraphrase)* Proof: the second stage of an explicit RK method is a forward Euler step, so has order at most one. | none | proof |
| 17 | 65 (78) | "Observation 5.2. [62] Any Runge-Kutta method with positive SSP coefficient, C > 0, has non-negative coefficients and weights: A >= 0, b >= 0." | IN | claim GKS-14 |
| 18 | 65 (78) | "If the method is irreducible, then the weights [...]" | OUT (b) | Needs "irreducible" (DJ-irreducible): a condition on the zero pattern ("no partition with ..."), not a set of linear (in)equalities in alpha, beta; a spec would have to invent a pattern. |
| 19 | 65 (78) | *(paraphrase)* Proof of Observation 5.2 via Theorem 3.2: beta_0 (I + r beta_0)^{-1} >= 0, r = 0 gives A, b >= 0; series (5.3) and the partition S_1, S_2 give [...] | none | proof |
| 20 | 66 (79) | "Observation 5.3. [62] For any Runge-Kutta method with [...]" | OUT (a) | order / stage order |
| 21 | 66 (79) | *(paraphrase)* Proved in [62] from order conditions, or by Albrecht's theory; combining the three observations gives an order barrier. | none | proof note, announcement |
| 22 | 66 (79) | "Observation 5.4. Any irreducible explicit Runge-Kutta method with [...]" | OUT (a) | Order barrier "order at most p": NOT a kind by the brief. Restated as "every irreducible explicit method of order >= 5 has C = 0" it is a class given by order conditions (nonlinear in alpha, beta and in Butcher A, b) plus irreducibility, so it is also OUT (b). Primary verdict (a). |
| 23 | 66 (79) | *(paraphrase)* Proof: irreducible + C > 0 gives b > 0, hence p~ >= floor((p-1)/2); with p~ <= 1, p <= 4. | none | proof |
| 24 | 66 (79) | "The process of deriving an order barrier for [...]" | none | announcement |
| 25 | 66 (79) | "However, when dealing with explicit methods, the stage [...]" | OUT (a) | stage order |
| 26 | 66 (79) | "Observation 5.5. [62] Any irreducible Runge-Kutta method with [...]" | OUT (a) | stage order, implicit |
| 27 | 66 (79) | "Furthermore, if the method has p~ = 2, [...]" | OUT (a) | stage order, implicit |
| 28 | 66-67 (79-80) | *(paraphrase)* Proof of Observation 5.5: (5.4a), (5.4b), (5.5) force c_1 = 0; for p~ > 2, (5.6), (5.7) give a contradiction. | none | proof |
| 29 | 67 (80) | "Combining these observations gives the following order barrier:" | none | announcement |
| 30 | 67 (80) | "Observation 5.6 (Order barrier for implicit SSP RK [...]" | OUT (a) | implicit, order barrier |
| 31 | 67 (80) | *(paraphrase)* Proof from three observations: (1) irreducible methods with C > 0 have A >= 0, b > 0 (printed "(Observation 5.1)"; it is Observation 5.2, a cross-reference [...] | none | proof; item (1) restates rows 17-18 |
| 32 | 67 (80) | *(paraphrase)* 5.1.4 intro: order barriers for diagonally implicit, singly implicit, singly diagonally implicit methods. | none | announcement |
| 33 | 68 (81) | *(paraphrase)* Definitions of DIRK (A lower triangular), SIRK (single eigenvalue of multiplicity m), SDIRK (both). | none | definitions |
| 34 | 68 (81) | "The significance of these special cases emerges when [...]" | none | set-up |
| 35 | 68 (81) | "This typically requires the solution of a system [...]" | OUT (a) | implicit, cost |
| 36 | 68 (81) | "When the system results from the semi-discretization of [...]" | OUT (a) | cost |
| 37 | 68 (81) | "Using a transformation involving the Jordan form of [...]" | OUT (a) | cost |
| 38 | 68 (81) | "This is especially efficient for singly implicit (SIRK) [...]" | OUT (a) | cost, implicit |
| 39 | 68 (81) | "On the other hand, diagonally implicit (DIRK) methods, [...]" | OUT (a) | cost, implicit |
| 40 | 68 (81) | "Singly diagonally implicit (SDIRK) methods, which are both [...]" | OUT (a) | cost, implicit |
| 41 | 68 (81) | *(paraphrase)* Figure 5.1 shows the class relations; reference [17] for implementation; announces a general order result for DIRK/SIRK not tied to SSP. | none | references, announcement |
| 42 | 68 (81) | "Observation 5.7. The order of an m-stage SIRK [...]" | OUT (a) | order, implicit |
| 43 | 68-69 (81-82) | *(paraphrase)* Proof via the stability function (rational, numerator degree m, real poles; Theorem 3.5.11 of [17]). | none | proof |
| 44 | 69 (82) | "Now we investigate order barriers for singly implicit [...]" | none | announcement |
| 45 | 69 (82) | "For singly diagonally implicit methods, the first stage [...]" | OUT (a) | implicit, order |
| 46 | 69 (82) | "From the discussion in the sections above it [...]" | OUT (a) | implicit, order barrier |
| 47 | 69 (82) | "Observation 5.8 (Order barrier for SDIRK methods). Any [...]" | OUT (a) | implicit, order barrier |
| 48 | 69 (82) | "Furthermore, the SSP coefficient of any SIRK method [...]" | OUT (a) | implicit (also vague) |
| 49 | 69 (82) | "Observation 5.9 (Order barrier for SIRK methods). For [...]" | OUT (a) | implicit; threshold factor |
| 50 | 69 (82) | *(paraphrase)* 5.2: the largest strong-stability step is proportional to R (linear autonomous problem (4.1)) or C (nonlinear problem (2.2)). | none | restates definitions |
| 51 | 69 (82) | "Hence it is advantageous to use a method [...]" | OUT (a) | motivation |
| 52 | 69 (82) | "We saw above that the SSP coefficient C [...]" | OUT (a) | implicit; threshold factor |
| 53 | 69 (82) | *(paraphrase)* This section asks for the largest possible effective SSP coefficient of explicit and implicit RK methods. | none | announcement |
| 54 | 69 (82) | "For explicit methods, we will show that C_eff <= 1 even in the special case of SSP methods for linear problems." | IN, duplicate | dup GKS-15 |
| 55 | 69 (82) | "For implicit methods, we ask if it is [...]" | none | announcement |
| 56 | 70 (83) | *(paraphrase)* Fig. 5.1 caption: diagram of classes IRK, DIRK, SIRK, SDIRK, ERK. | none | figure |
| 57 | 70 (83) | "It turns out that all implicit methods of [...]" | OUT (a) | implicit |
| 58 | 70 (83) | *(paraphrase)* The question becomes the optimal C for given stages and order; bound it via optimal threshold factors for linear problems; focus on R_eff. | none | set-up |
| 59 | 70 (83) | "The time step restriction dt <= C guarantees [...]" | OUT (a) | relation to the threshold factor (linear SSP), not a kind |
| 60 | 70 (83) | "Also, given a class of methods with m [...]" | OUT (a) | threshold factor; optimum over an order class |
| 61 | 70 (83) | "For explicit Runge-Kutta methods of order p <= [...]" | OUT (a) | threshold factor, order conditions |
| 62 | 71 (84) | "Remark 5.1. This reasoning can be generalized to [...]" | none | announcement |
| 63 | 71 (84) | "In fact, it can be shown a priori [...]" | OUT (a) | multistep |
| 64 | 71 (84) | "Furthermore, for explicit m-stage Runge-Kutta methods of order [...]" | OUT (a) | threshold factor (and class by order) |
| 65 | 71 (84) | "In addition, it turns out that C = [...]" | OUT (a) | threshold factor; unnamed classes |
| 66 | 71 (84) | "This is convenient because it is usually easier [...]" | OUT (a) | methodology |
| 67 | 71 (84) | "If one can find the optimal threshold factor [...]" | OUT (a) | threshold factor, optimality |
| 68 | 71 (84) | "This reasoning can be used, for instance, to [...]" | OUT (b) | Only "optimal" asserted (no C value); optimality over an order class is a nonlinear optimisation, not expressible. |
| 69 | 71 (84) | "We denote the optimal radius of absolute monotonicity [...]" | OUT (a) | threshold factor |
| 70 | 71 (84) | "Our first observation, already stated in Chapter 4, [...]" | OUT (a) | threshold factor |
| 71 | 71 (84) | "Observation 5.10. [61] The threshold factor of an [...]" | OUT (a) | threshold factor |
| 72 | 71-72 (84-85) | *(paraphrase)* Proof via (5.9a), (5.9b) with gamma_j >= 0, giving r <= m - p + 1. | none | proof |
| 73 | 72 (85) | "For some classes of methods we have equality: [...]" | OUT (a) | threshold factor |
| 74 | 72 (85) | "In addition, the bound C^ERK_{m,p} <= R^ERK_{m,p} is [...]" | OUT (a) | States C = R (threshold factor) for optimal methods of order classes; no C number printed here. The implied C values (SSPRK(2,2) = 1, SSPRK(3,3) = 1, SSPRK(10,4) = 6) are stated in Ch. 2 and in Ch. 6 (GKS-06, GKS-17, GKS-18, GKS-11). |
| 75 | 72 (85) | *(paraphrase)* Remark 5.2: methods giving recurrence (5.10) with psi_i polynomials of degree <= m (5.11); a wide class including all explicit RK methods up to m stages and [...] | none | set-up |
| 76 | 72 (85) | "We will show that an m stages method [...]" | OUT (a) | threshold factor |
| 77 | 72-73 (85-86) | *(paraphrase)* Proof: first-order conditions (5.12a) sum_i a_{i0} = 1, (5.12b); absolute monotonicity gives (5.13), (5.14), (5.15a,b); inequality chain gives R <= m. | none | proof (of row 76); states the convention "order p >= 1" used in row 78 |
| 78 | 73 (86) | "Since the SSP coefficient C is no larger than the threshold factor R, this implies that the SSP coefficient of any explicit Runge-Kutta or multistep methods, (or even any multistep multi-stage method) is at most equal to its number of stages." | IN | claim GKS-15 |
| 79 | 74 (87) | "In classical numerical analysis, stability restrictions on the [...]" | OUT (a) | implicit, general |
| 80 | 74 (87) | "For instance, A-stable Runge-Kutta methods are strongly stable [...]" | OUT (a) | linear stability of implicit methods, inner-product norm |
| 81 | 74 (87) | "It is natural to hope that the same [...]" | none | motivation, no assertion |
| 82 | 74 (87) | "Indeed, it is easy to show that the [...]" | OUT (a) | implicit |
| 83 | 74 (87) | *(paraphrase)* Proof: rearrange implicit Euler as a convex combination with any alpha > 0; "this method is SSP for dt/alpha <= dt_FE". | none | proof |
| 84 | 74 (87) | "Since alpha can take on any positive value, [...]" | OUT (a) | implicit (duplicate of row 82) |
| 85 | 74 (87) | "However, for higher order methods, unconditional strong stability [...]" | OUT (b) | Class "higher order" is given by order conditions (order 2: b^T c = 1/2, bilinear in Butcher A, b), not linear. For explicit methods the stronger C <= s is IN (row 78). |
| 86 | 74 (87) | "The result below follows from Theorem 1.3 in [...]" | none | reference |
| 87 | 74 (87) | "Theorem 5.1. If psi(z) - exp(z) = O(z^3) [...]" | OUT (a) | threshold factor of a stability function |
| 88 | 74 (87) | "Since C <= R, then any Runge-Kutta method [...]" | OUT (b) | Class defined by order p > 1 (nonlinear order conditions); implicit part OUT (a). Explicit sub-case is implied by row 78 but this sentence's class is the order-2 class. |
| 89 | 75 (88) | "Remark 5.3. In fact, this result holds for [...]" | OUT (a) | general linear / multistep multistage methods; explicit-RK sub-case would again be an order-defined class |
| 90 | 75 (88) | *(paraphrase)* The question becomes the optimal C for given stages and order. | none | announcement |
| 91 | 75 (88) | "While we do not have a theoretical answer [...]" | OUT (a) | implicit |
| 92 | 75 (88) | "This restriction would imply that implicit SSP Runge-Kutta [...]" | OUT (a) | implicit, cost |

Counts: IN 4 (rows, duplicates included), OUT (a) 49, OUT (b) 6.

### GKS11 Chapter 6, Low Storage Optimal Explicit SSP Runge-Kutta Methods (printed pp. 77-90, PDF 90-103)

| # | Printed p. (PDF p.) | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 77 (90) | "In Chapter 2 we presented a few optimal [...]" | none | back-reference |
| 2 | 77 (90) | "The two-stage, second order, three-stage, third order, and [...]" | OUT (b) | Only optimality asserted (no C value); optimum over an order class is not expressible. |
| 3 | 77 (90) | "Subsequent to development of these schemes, it was [...]" | OUT (b) | Existence over order-defined classes with unspecified stage counts; no method named. |
| 4 | 77 (90) | *(paraphrase)* References [97, 72, 84, 55] pursued this; the chapter reviews these methods. | none | history, announcement |
| 5 | 77 (90) | "The optimal SSP Runge-Kutta methods turn out to [...]" | OUT (a) | storage |
| 6 | 77 (90) | *(paraphrase)* Section 6.1 discusses low-storage RK methods and sparse Shu-Osher forms [59]; the second part returns to SSP methods. | none | announcement |
| 7 | 77 (90) | "In Section 6.2, we review the optimal explicit [...]" | OUT (a) | form structure, storage |
| 8 | 77 (90) | *(paraphrase)* Section 6.3 covers embedded SSP pairs; references [55], [59] for details. | none | announcement, references |
| 9 | 78 (91) | *(paraphrase)* The search for large-step SSP methods is about computational cost; memory per step is another kind of efficiency. | none | motivation |
| 10 | 78 (91) | "A naive implementation of an m-stage Runge-Kutta method [...]" | OUT (a) | storage |
| 11 | 78 (91) | *(paraphrase)* Early computers had little memory. | none | history |
| 12 | 78 (91) | "This constraint led Gill to devise a four-stage [...]" | OUT (a) | storage, order |
| 13 | 78 (91) | "The method relied on a particular algebraic relation [...]" | OUT (a) | storage |
| 14 | 78 (91) | "This is the basic idea underlying all low-storage [...]" | OUT (a) | storage |
| 15 | 78 (91) | "On modern computers, storage space for programs is [...]" | OUT (a) | storage |
| 16 | 78 (91) | "This is typically the case in method-of-lines discretizations [...]" | OUT (a) | storage |
| 17 | 78 (91) | "Here we look for ways of implementing high [...]" | none | announcement |
| 18 | 78 (91) | "It is fortunate that optimal SSP methods turn [...]" | OUT (a) | storage |
| 19 | 78 (91) | "In fact, we will see in the next [...]" | OUT (a) | identity between forms, storage |
| 20 | 78-79 (91-92) | *(paraphrase)* Definitions: N = system size; M registers = MN + o(N) memory; registers S1, S2; assumed assignments S1 := F(S2), S1 := c1 S1 + c2 S2; notation a := b. | none | definitions |
| 21 | 79 (92) | "Using only these two types of assignments, it [...]" | OUT (a) | storage |
| 22 | 79 (92) | "Three low-storage Runge-Kutta algorithms have been proposed that [...]" | OUT (a) | storage |
| 23 | 79 (92) | "Each requires some additional type of assignment, and [...]" | OUT (a) | storage, form structure |
| 24 | 79 (92) | *(paraphrase)* Announces the three algorithms; 6.1.1 Algorithm 6.1 (Williamson 2N) with A_2 = 0; relations B_i = a_{i+1,i} (i < m), B_m = b_m, A_i = (b_{i-1} - [...] | none | algorithm, coefficient definitions |
| 25 | 79 (92) | "Williamson methods require only 2 memory registers, if [...]" | OUT (a) | storage |
| 26 | 80 (93) | *(paraphrase)* Assumption 6.1 (Williamson): S2 := S2 + F(S1) with 2N + o(N) memory. | none | assumption |
| 27 | 80 (93) | "Note that an m-stage method of this form [...]" | OUT (a) | parameter count, not a kind |
| 28 | 80 (93) | "By straightforward algebraic manipulation, Williamson methods can be [...]" | OUT (a) | identity between two forms |
| 29 | 80 (93) | *(paraphrase)* Convention: coefficients with negative indices are zero, so alpha is bidiagonal and beta diagonal. | none | convention |
| 30 | 80 (93) | "Thus it turns out that Williamson methods possess [...]" | OUT (a) | form structure |
| 31 | 80 (93) | *(paraphrase)* 6.1.2: algorithm of van der Houwen [105] and Wray [52]; Algorithm 6.2 (2R), a_{10} = b_0 = 0. | none | algorithm |
| 32 | 80 (93) | "As in the case of Williamson methods, an [...]" | OUT (a) | parameter count |
| 33 | 80 (93) | "In order to implement these methods with just [...]" | OUT (a) | storage |
| 34 | 80 (93) | *(paraphrase)* Assumption 6.2 (van der Houwen): S1 := F(S1) with N + o(N) memory. | none | assumption |
| 35 | 81 (94) | *(paraphrase)* [52] swaps the two registers each stage; the book follows [10] (no swapping); van der Houwen type methods also in [103]. | none | references, implementation description |
| 36 | 81 (94) | "The low-storage methods of [45] can be viewed [...]" | OUT (a) | class relation, storage |
| 37 | 81 (94) | "Once again, the Shu-Osher form of these methods [...]" | OUT (a) | form structure |
| 38 | 81 (94) | "Observe that van der Houwen methods can be [...]" | OUT (a) | identity between forms |
| 39 | 81 (94) | *(paraphrase)* 6.1.3: ask whether other sparse alpha, beta allow two registers; both bidiagonal, form (6.3). | none | set-up |
| 40 | 81 (94) | "It turns out that this is possible, under [...]" | OUT (a) | storage |
| 41 | 81 (94) | *(paraphrase)* Assumption 6.3 (Ketcheson): S1 := S1 + F(S1) (6.4) with N + o(N) memory. | none | assumption |
| 42 | 81 (94) | "Examining the Shu-Osher form (6.3), it is clear [...]" | OUT (a) | storage, cost |
| 43 | 81 (94) | "With a little care, however, this doubling of [...]" | OUT (a) | cost |
| 44 | 81-82 (94-95) | *(paraphrase)* Algorithm 6.3 (Ketcheson 2S); delta_m set to zero (compensated by gamma_{m+1,1}, gamma_{m+1,2}). | none | algorithm |
| 45 | 82 (95) | "Consistency requires that delta_1 = 1, gamma_22 = [...]" | OUT (a) | consistency (order >= 1) of an RK algorithm = RK order, excluded; the `consistent` kind is a spatial-scheme kind; parameter count |
| 46 | 82 (95) | *(paraphrase)* "We refer to these methods as 2S methods"; next section presents SSP methods of this type of order 2, 3, 4. | none | naming, announcement |
| 47 | 82 (95) | *(paraphrase)* Step rejection needs u^n retained during the step. | none | set-up |
| 48 | 82 (95) | "For 2R/2N/2S methods, this will require an additional [...]" | OUT (a) | storage |
| 49 | 82 (95) | "On the other hand, in [55, 59], methods [...]" | OUT (a) | storage |
| 50 | 82 (95) | *(paraphrase)* Called 2S* methods; Shu-Osher form y_i = alpha_{i,1} u^n + alpha_{i,i-1} y_{i-1} + beta_{i,i-1} dt F(y_{i-1}). | none | definition |
| 51 | 82 (95) | "the low-storage implementation of such methods (Algorithm 6.4), [...]" | OUT (a) | storage |
| 52 | 82 (95) | "It is equivalent to the 2S algorithm above, [...]" | OUT (a) | identity between forms |
| 53 | 83 (96) | *(paraphrase)* Algorithm 6.4 (2S*); 6.2 intro: methods optimal in the sense of largest C for given order and stages. | none | algorithm, definition |
| 54 | 83 (96) | "We will see that the optimal SSP methods, [...]" | OUT (a) | form structure |
| 55 | 83 (96) | "Using the assumption (6.4), they can be implemented [...]" | OUT (a) | storage |
| 56 | 83 (96) | "This material appeared originally in [55]." | none | reference |
| 57 | 83 (96) | "We showed in Chapter 5 that any explicit Runge-Kutta method must have effective SSP coefficient C_eff <= 1." | IN, duplicate | dup GKS-15 |
| 58 | 83 (96) | "Furthermore, any method that uses only a single [...]" | OUT (a) | storage, order |
| 59 | 83 (96) | "Thus an ideal explicit low-storage SSP method of [...]" | OUT (a) | desideratum, storage; no method |
| 60 | 83 (96) | "Since explicit SSP Runge-Kutta methods have order at [...]" | OUT (a) | order barrier (duplicate of Ch. 5 row 22) |
| 61 | 83 (96) | "Remarkably, we will see that this ideal can [...]" | OUT (b) | Existence over order classes with "C_eff as close as possible to unity" (a limit); the precise C values are IN at rows 73 and 87. |
| 62 | 83 (96) | "In Table 6.1 we present a comparison between [...]" | none | announcement |
| 63 | 83 (96) | "Optimal second order methods with C_eff arbitrarily close [...]" | OUT (b) | "arbitrarily close to 1" is a limit over the family; a spec would need an invented epsilon / m. The exact family claim C = m - 1 is IN at row 73. "Optimal" not covered. |
| 64 | 83 (96) | *(paraphrase)* These methods were discussed in Chapter 4; here their 2S* implementation. | none | back-reference |
| 65 | 84 (97) | *(paraphrase)* Table 6.1 caption: "Properties of popular and of optimal explicit SSP Runge-Kutta methods." Asterisk = previous step kept without extra register. Columns: [...] | none | table caption |
| 66 | 84 (97) | Table 6.1 row: "SSPRK(2,2) 0.500 2S*" | IN, duplicate | dup GKS-06 |
| 67 | 84 (97) | Table 6.1 row: "SSPRK(3,3) 0.333 2S*" | IN, duplicate | dup GKS-06 |
| 68 | 84 (97) | Table 6.1 row: "SSPRK(5,4) 0.377 3S" | IN | claim GKS-16 |
| 69 | 84 (97) | Table 6.1 row: "SSPRK(m,2) 1 - 1/m 2S*" | IN, duplicate | dup GKS-17 |
| 70 | 84 (97) | Table 6.1 row: "SSPRK(4,3) 0.500 2S*" | IN, duplicate | dup GKS-18 |
| 71 | 84 (97) | Table 6.1 row: "SSPRK(n^2,3) 1 - 1/n 2S" | IN, duplicate | dup GKS-20 |
| 72 | 84 (97) | Table 6.1 row: "SSPRK(10,4) 0.600 2S" | IN, duplicate | dup GKS-11 |
| 73 | 84 (97) | "Low-storage SSPRK(m,2): The m-stage method in this family has SSP coefficient m - 1, hence C_eff = (m-1)/m." | IN | claim GKS-17 |
| 74 | 84 (97) | *(paraphrase)* Non-zero entries of the low-storage form (formulas, see GKS-17); abscissas c_i = (i-1)/(m-1) (6.5); Program 6.1 with registers q1, q2. | none | coefficients, program |
| 75 | 84 (97) | "Note that, as 2S* methods, these methods do [...]" | OUT (a) | storage |
| 76 | 84 (97) | "Because the storage costs do not increase with [...]" | OUT (a) | storage and a usage judgement; the "C_eff increases with m" part follows from row 73 and adds no separate C claim |
| 77 | 84 (97) | "For large values of m, members of this [...]" | OUT (b) | "approximately" and "large m" unspecified; no exact C relation can be written without invention |
| 78 | 85 (98) | "The three- and four-stage third order SSP Runge-Kutta [...]" | OUT (a) | storage |
| 79 | 85 (98) | "In each case, it is necessary to store [...]" | OUT (a) | storage |
| 80 | 85 (98) | "The three-stage third order method has C = 1 and C_eff = 1/3." | IN, duplicate | dup GKS-06 |
| 81 | 85 (98) | *(paraphrase)* Program 6.2 (Low-storage SSPRK(3,3)). | none | program (transcribed in build_1b_ssp.py) |
| 82 | 85 (98) | "The three-stage fourth order method has C = 2 and C_eff = 1/2." | IN | claim GKS-18 |
| 83 | 85 (98) | *(paraphrase)* Program 6.3 (Low-storage SSPRK(4,3)). | none | program (transcribed in build_1b_ssp.py) |
| 84 | 85 (98) | "Since the four-stage method is 50% more efficient and requires the same amount of memory, it seems always preferable to the three-stage method." | IN | claim GKS-19 |
| 85 | 85 (98) | "Larger effective SSP coefficients can again be attained [...]" | OUT (b) | existence over unspecified stage counts in an order class |
| 86 | 85 (98) | "A family of methods with C_eff approaching the [...]" | OUT (b) | limit statement; exact C is row 87 |
| 87 | 85-86 (98-99) | "Let n > 2 be an integer and let m = n^2. The m-stage method given by alpha_{i,i-1} = { (n-1)/(2n-1) if i = n(n+1)/2; 1 otherwise }, alpha_{n(n+1)/2, (n-1)(n-2)/2} = n/(2n-1), beta_{i,i-1} = alpha_{i,i-1}/(n^2 - n), has an SSP coefficient C = R_{m,1,3} = n^2 - n, and an effective C_eff = 1 - 1/n." | IN | claim GKS-20 |
| 88 | 86 (99) | *(paraphrase)* Abscissas c_i = (i-1)/(n^2-n) for 1 <= i <= n(n+1)/2; c_i = (i-n-1)/(n^2-n) for n(n+1)/2 < i <= n^2. | none | coefficients |
| 89 | 86 (99) | "These methods are optimal in the sense that [...]" | OUT (b) | optimality over the order-3 class (nonlinear) |
| 90 | 86 (99) | "The optimality follows from (5.8) and the fact [...]" | OUT (a) | threshold factor |
| 91 | 86 (99) | "Like the second order family (6.5) above, this [...]" | OUT (b) | limit statement (exact values IN at rows 73, 87); storage part OUT (a) |
| 92 | 86 (99) | "Also, like the family (6.5), and unlike most [...]" | OUT (a) | coefficient type, not a kind |
| 93 | 86 (99) | "Note that the four-stage 2S* method discussed above [...]" | OUT (a) | identity between methods. Relevant to GKS-20: the four-stage method is n = 2, which "Let n > 2" excludes (source inconsistency; see GKS-20). |
| 94 | 86 (99) | "However, the other methods in this family cannot [...]" | OUT (a) | storage |
| 95 | 86 (99) | *(paraphrase)* A 2S implementation: Program 6.4; example n = 3, m = 9 with its coefficients (see GKS-20). | none | program, instance |
| 96 | 87 (100) | "As seen in Chapter 5, no explicit fourth [...]" | OUT (b) | Negated class statement, but the class (4 stages, order 4) is given by order conditions, nonlinear in alpha, beta and in Butcher A, b. |
| 97 | 87 (100) | "The five-stage fourth order method given in Chapter [...]" | OUT (a) | storage |
| 98 | 87 (100) | "A 2S fourth order SSP method was given [...]" | none | reference (order/storage only) |
| 99 | 87 (100) | "It is a ten-stage fourth order method implementable [...]" | OUT (b) | comparison with an unenumerated set ("any previously known"); order, storage OUT (a) |
| 100 | 87 (100) | "Additionally, it is the only fourth order SSP method to be analytically proved optimal, because it achieves the optimal bound on ten-stage, fourth order SSP methods for linear problems: C = R_{10,4} = 6." | IN, duplicate | dup GKS-11 |
| 101 | 87 (100) | "Finally, the method has simple rational coefficients." | OUT (a) | coefficient type |
| 102 | 87 (100) | *(paraphrase)* Non-zero coefficients (see build_1b_ssp.py), abscissas (6.6), Program 6.5. | none | coefficients, program |
| 103 | 88 (101) | "Embedded Runge-Kutta pairs provide an estimate of the [...]" | OUT (a) | error estimation, cost |
| 104 | 88 (101) | "This fact makes them useful for automatic error [...]" | OUT (a) | error control |
| 105 | 88 (101) | "When using an SSP method to enforce an [...]" | OUT (a) | desideratum / motivation; asserts nothing about a method |
| 106 | 88 (101) | "Macdonald [72] showed that it is possible to [...]" | OUT (b) | no methods given in the source |
| 107 | 88 (101) | "It turns out that it is also possible [...]" | OUT (b) | Asserts that embeddings exist (structural); no C stated for the pairs. A reading "embedded method SSP under the same step, C(embedded) >= C(main)" would import row 105's desideratum; I judged that invention. Unsure; coefficients given below in case this is flipped. |
| 108 | 88 (101) | "Below we give two examples of embedded pairs." | none | announcement |
| 109 | 88 (101) | "Example 6.1. The optimal three-stage second order method [...]" | OUT (a) | embedding = identity between forms; "optimal" not covered; no C stated ("optmal" sic) |
| 110 | 88 (101) | "Here u_2^{n+1}, u_3^{n+1} are the second and third [...]" | OUT (a) | order |
| 111 | 88 (101) | "Note that no extra function evaluations are required [...]" | OUT (a) | cost |
| 112 | 88-89 (101-102) | "Example 6.2. The seven-stage second order method (SSPRK(7,2)) [...]" | OUT (a) | embedding; no C stated. The printed embedded formula has a misprint (our note in the reader file, not committed). |
| 113 | 89 (102) | "Here u_2^{n+1}, u_3^{n+1} are the second and third [...]" | OUT (a) | order |
| 114 | 89 (102) | "Note that, in this case, one extra function [...]" | OUT (a) | cost |

Counts: IN 14 (rows, duplicates included), OUT (a) 54, OUT (b) 13.

### GKS09 Section 1.3, The Shu-Osher formulation (pp. 11-14)

| # | Printed p. (PDF p.) | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 11 (11) | *(paraphrase)* Explicit SSP methods were first introduced by Shu and Osher; an explicit RK method is written in the form (1.15): u^(0) = u^n, u^(i) = sum_{k=0}^{i-1} [...] | none | set-up, definition of the Shu-Osher form |
| 2 | 12 (12) | "The form (1.15), referred to as the Shu-Osher [...]" | OUT (a) | remark comparing two forms; no property of a method |
| 3 | 12 (12) | *(paraphrase)* The SSP property for explicit multistep methods can be analyzed based on the traditional form (1.16). | none | set-up (multistep form) |
| 4 | 12 (12) | "Consistency requires that sum_{k=0}^{i-1} alpha_{i,k} = 1 for [...]" | OUT (a) | a definitional requirement (ODE-method consistency), no specific method; the checker's `consistent` kind is for spatial schemes. Used as a convention in GKS-02. |
| 5 | 12 (12) | "If all the coefficients are non-negative, the forms [...]" | OUT (a) | identity between two forms (the rewriting behind Theorem 1.1) |
| 6 | 12 (12) | *(paraphrase)* This observation motivates the following theorem. | none | announcement |
| 7 | 12 (12) | "Theorem 1.1. ([78] Section 2). If the forward Euler method applied to (1.2) is strongly stable under the timestep restriction dt <= dt_FE, i.e. (1.3) holds, and if alpha_{i,k}, beta_{i,k} >= 0 (alpha_i, beta_i >= 0 for the multistep method), then the solution obtained by the Runge-Kutta method (1.15) (or the multistep method (1.16)) satisfies the strong stability bound (1.6) (or (1.4)) under the timestep restriction dt <= c(alpha,beta) dt_FE, (1.17) where c(alpha,beta) = min_{i,k} alpha_{i,k}/beta_{i,k} (or c(alpha,beta) = min_i alpha_i/beta_i for the multistep method)." | IN, duplicate | dup GKS-02 (and its reading R2: the hypothesis list without the row sums) |
| 8 | 12 (12) | *(paraphrase)* Proof: each stage of (1.15) is rewritten as a convex combination of forward Euler steps; the triangle inequality and sum alpha_{i,k} = 1 "by consistency" [...] | none | proof steps of row 7 |
| 9 | 13 (13) | *(paraphrase)* Theorem 1.1 gives sufficient conditions but makes no claims about necessity; this will be addressed in the next section. | none | meta remark / announcement |
| 10 | 13 (13) | "It is interesting that the stable timestep is [...]" | OUT (a) | structural remark about the theory, no property of a given method |
| 11 | 13 (13) | *(paraphrase)* In the literature c has been called a CFL coefficient; but the CFL condition relates time step and grid size, whereas the SSP coefficient is the ratio of [...] | none | terminology / definition |
| 12 | 13 (13) | "For multistep methods, the form (1.16) is unique." | OUT (a) | multistep; representation fact |
| 13 | 13 (13) | "For Runge-Kutta methods, a given method can be [...]" | OUT (a) | representation fact (non-uniqueness of forms), no in-scope property |
| 14 | 13 (13) | "In Theorem 1.1, the coefficient c(alpha,beta) depends on [...]" | OUT (a) | remark on the theorem's quantity, no property of a given method |
| 15 | 13 (13) | *(paraphrase)* Hence the Butcher form (1.20) is introduced: u^(i) = u^n + dt sum_j a_ij L(u^(j)), u^{n+1} = u^n + dt sum_j b_j L(u^(j)). | none | set-up |
| 16 | 13 (13) | "Every irreducible Runge-Kutta method has a unique Butcher [...]" | OUT (a) | representation fact, not a checker kind |
| 17 | 13 (13) | *(paraphrase)* Notation (A, b); the Butcher form allows implicit methods; the modified Shu-Osher form (1.21) (lambda, mu) is defined [22, 34]. SSP coefficient c(A,b) (or [...] | none | definitions (including the definition of C used by every IN row) and an announcement |
| 18 | 13 (13) | "There is a simple relation between the modified [...]" | OUT (a) | identity between two forms |
| 19 | 13-14 (13-14) | *(paraphrase)* Definitions of the block matrices L = (L0; L1), M = (M0; M1) from lambda and mu. | none | notation |
| 20 | 14 (14) | "The relation between the Shu-Osher representation and the [...]" | OUT (a) | identity between two forms of a scheme |

Counts: IN 1 (rows, duplicates included), OUT (a) 10, OUT (b) 0.

### GKS09 Section 2, Bounds on the SSP coefficient, introduction (p. 18)

| # | Printed p. (PDF p.) | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 18 (18) | "For a given ODE it may be possible [...]" | OUT (a) | general remark/motivation, no specific method or class |
| 2 | 18 (18) | "However, the SSP property guarantees that any nonlinear [...]" | OUT (a) | restates the definition of the SSP property; no method or stated class |
| 3 | 18 (18) | "Clearly, the SSP property is a very strong [...]" | OUT (a) | motivation |
| 4 | 18 (18) | *(paraphrase)* Known results in contractivity theory lead to restrictions on the obtainable SSP coefficient and order barriers on SSP methods with positive SSP coefficient. | none | announcement of the section |

Counts: IN 0 (rows, duplicates included), OUT (a) 3, OUT (b) 0.

### GKS09 Section 2.1, Runge-Kutta Methods (pp. 18-19)

| # | Printed p. (PDF p.) | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 18 (18) | *(paraphrase)* Many results were collected in [47] and are briefly reviewed; notation: C^IRK_{m,p} (C^ERK_{m,p}) = optimal radius of absolute monotonicity over implicit [...] | none | notation / definitions |
| 2 | 19 (19) | "Since absolute monotonicity of a method implies absolute [...]" | OUT (a) | bound by R_{m,p}, a linear threshold factor (no kind); also over a class defined by order |
| 3 | 19 (19) | "This bound is useful because values and properties [...]" | OUT (a) | remark |
| 4 | 19 (19) | "Furthermore, equality in (2.35) is attained in many [...]" | OUT (a) | threshold factor / optimality remark, no specific method |
| 5 | 19 (19) | "By considering conditions (1.32) with r = 0, [...]" | OUT (b) | universal statement over all RK methods (implicit too) in Butcher form; no kind states "C = 0" for a class (class kinds state preservation only), and the class "some a_ij < 0" is not given by Shu-Osher linear conditions |
| 6 | 19 (19) | "This provides a useful lower bound on the [...]" | OUT (a) | remark |
| 7 | 19 (19) | "The requirement of non-negativity of A and strict [...]" | OUT (a) | stage order (no kind) |
| 8 | 19 (19) | "The stage order p~ is a lower bound [...]" | OUT (a) | stage order / convergence |
| 9 | 19 (19) | "Low stage order may lead to order reduction, [...]" | OUT (a) | convergence |
| 10 | 19 (19) | "Any Runge–Kutta method with non-negative coefficients A >= [...]" | OUT (a) | stage order |
| 11 | 19 (19) | "Furthermore, if it has p~ = 2, then [...]" | OUT (a) | stage order |
| 12 | 19 (19) | "There is also a relationship between the classical [...]" | OUT (a) | order / stage order |
| 13 | 19 (19) | "These results apply to all Runge–Kutta methods; however, [...]" | OUT (a) | stage order |
| 14 | 19 (19) | "Combining the foregoing results, it follows that any [...]" | OUT (a) | order barrier phrased as "order at most p" (named NOT a kind in the brief) |
| 15 | 19 (19) | "Hence implicit methods allow for higher stage order, [...]" | OUT (a) | order; implicit |
| 16 | 19 (19) | "However, implicit Runge–Kutta methods that are unconditionally SSP [...]" | OUT (a) | implicit RK; order barrier |
| 17 | 19 (19) | "This result is in contrast with linear stability [...]" | OUT (a) | implicit; linear stability / B-stability of ODE methods |

Counts: IN 0 (rows, duplicates included), OUT (a) 15, OUT (b) 1.

### GKS09 Section 3, Optimal SSP Runge-Kutta Methods, introduction (p. 22)

| # | Printed p. (PDF p.) | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 22 (22) | *(paraphrase)* The section reviews the best available explicit and implicit SSP RK methods; besides the effective SSP coefficient it attends to low-storage explicit [...] | none | announcement |
| 2 | 22 (22) | "In both cases, we will see that the [...]" | OUT (a) | storage / implementation properties, "often"; no kind |
| 3 | 22 (22) | *(paraphrase)* Focus on methods with positive coefficients, as more widely used; for negative coefficients see [21, 30, 26, 28, 35, 75, 72, 78, 76, 80]. | none | scope statement / references |

Counts: IN 0 (rows, duplicates included), OUT (a) 1, OUT (b) 0.

### GKS09 Section 3.1, Optimal explicit SSP Runge-Kutta methods (pp. 22-23)

| # | Printed p. (PDF p.) | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 22 (22) | *(paraphrase)* In this section, we present the best known explicit SSP RK methods. | none | announcement |
| 2 | 22 (22) | "From the results above (Section 2.1) we know [...]" | OUT (a) | order barrier "order at most p" |
| 3 | 22 (22) | *(paraphrase)* Low-storage implementations will be discussed; SSPRK (m,p) denotes the optimal m-stage, p-th order method. | none | announcement / notation |
| 4 | 22 (22) | "The two-stage second-order and three-stage third-order optimal explicit [...]" | OUT (a) | bibliographic attribution |
| 5 | 22 (22) | "These are optimal among all Runge-Kutta methods with [...]" | OUT (b) | optimality over a class defined by order conditions (nonlinear); not expressible |
| 6 | 22 (22) | *(paraphrase)* "They are:" SSPRK (2,2) (3.1) and SSPRK (3,3) (3.2). | none | method definitions (transcribed in build_1b_ssp.py) |
| 7 | 22 (22) | "Although both these methods have SSP coefficient c = 1, which permits a timestep of the same size as forward Euler would permit, it is clear that the computational cost is double and triple (respectively) that of the forward Euler." | IN, duplicate | dup GKS-06 |
| 8 | 22 (22) | *(paraphrase)* Definition: effective SSP coefficient c_eff = c/m, m the number of stages. | none | definition |
| 9 | 22 (22) | "In the case of SSPRK (2,2) and SSPRK (3,3) the effective SSP coefficient is c_eff = 1/2 and c_eff = 1/3, respectively." | IN, duplicate | dup GKS-06 |
| 10 | 22-23 (22-23) | "For a given order of accuracy, optimal SSPRK [...]" | OUT (b) | class defined by order, "typically"; not expressible |
| 11 | 23 (23) | "For instance, the optimal five-stage, third order method [display (3.3)] has c_eff = 0.53, larger than that of SSPRK (3,3)." | IN, duplicate | dup GKS-07 |
| 12 | 23 (23) | "There exists no explicit four-stage fourth-order Runge Kutta [...]" | OUT (b) | negated statement over a class defined by order conditions (nonlinear); not expressible (first clause; the sentence continues after the semicolon, row 13) |
| 13 | 23 (23) | "The numerically optimal five stage method was found [...]" | OUT (a) | bibliographic attribution / optimality |
| 14 | 23 (23) | *(paraphrase)* Display "SSPRK (5,4):" with its stages. | none | method definition (transcribed in build_1b_ssp.py) |
| 15 | 23 (23) | "This method has SSP coefficient c = 1.508, and effective SSP coefficient c_eff = 0.302 which means that this method is higher order and only slightly less efficient than the popular SSPRK (3,3)." | IN, duplicate | dup GKS-09 |

Counts: IN 4 (rows, duplicates included), OUT (a) 3, OUT (b) 3.

### GKS09 Section 3.1, Tables 3.3 and 3.4 (p. 27)

| # | Printed p. (PDF p.) | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 16 | 27 (27) | *(paraphrase)* Table 3.3 caption, first sentence: effective SSP coefficients c_eff of best known explicit SSP methods, and scaled threshold factors rho of optimal methods [...] | none | caption label |
| 17 | 27 (27) | Table 3.3, c_eff column p = 2, m = 2..11: 0.5, 0.67, 0.75, 0.8, 0.83, 0.86, 0.88, 0.89, 0.9, 0.91 (all bold). | IN, duplicate | dup GKS-17 |
| 18 | 27 (27) | Table 3.3, c_eff column p = 3, entries m = 3 (0.33), m = 4 (0.5), m = 5 (0.53), m = 9 (0.67) (all bold). | IN, duplicate | dup GKS-06, GKS-18, GKS-07, GKS-20 |
| 19 | 27 (27) | Table 3.3, c_eff column p = 3, entries [...] | OUT (b) | methods not printed in the source; a spec would need invented coefficients |
| 20 | 27 (27) | Table 3.3, c_eff column p = 4, entries m = 5 (0.30) and m = 10 (0.60, bold). | IN, duplicate | dup GKS-09, GKS-11 |
| 21 | 27 (27) | Table 3.3, c_eff column p = 4, entries [...] | OUT (b) | methods not printed |
| 22 | 27 (27) | Table 3.3, columns rho_{m,p} = R_{m,p}/m (p = [...] | OUT (a) | scaled linear threshold factors (no kind) |
| 23 | 27 (27) | "A dash indicates that SSP methods of this [...]" | OUT (b) | non-existence over classes defined by order conditions; not expressible |
| 24 | 27 (27) | "Bold entries indicate methods that have c_eff = [...]" | OUT (a) | relation to the linear threshold factor (no kind) |
| 25 | 27 (27) | *(paraphrase)* Table 3.4 caption: properties of some optimal SSP RK methods; an asterisk indicates the previous timestep can be retained without increasing the number of [...] | none | caption / notation |
| 26 | 27 (27) | Table 3.4, c_eff entries: SSPRK (2,2) 0.500; SSPRK (3,3) 0.333; SSPRK (m,2) 1 - 1/m; SSPRK (n^2,3) 1 - 1/n; SSPRK (10,4) 0.600. | IN, duplicate | dup GKS-06, GKS-17, GKS-20, GKS-11 |
| 27 | 27 (27) | Table 3.4, c_eff entry: SSPRK (5,4) 0.377. | IN, duplicate | dup GKS-16 |
| 28 | 27 (27) | Table 3.4, Storage column (2N*, 2N*, 3N, 2N*, [...] | OUT (a) | storage register counts (no kind) |

Counts: IN 5 (rows, duplicates included), OUT (a) 3, OUT (b) 3.

### GKS09 Section 3.1.1, Low-storage considerations (pp. 23-26)

| # | Printed p. (PDF p.) | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 23 (23) | "Storage is an important consideration for large scale [...]" | OUT (a) | motivation |
| 2 | 23 (23) | "A naive implementation of an m-stage Runge-Kutta method [...]" | OUT (a) | storage (no kind) |
| 3 | 23 (23) | "However, if certain algebraic relations between the coefficients [...]" | OUT (a) | storage |
| 4 | 23 (23) | "Three such types of relations have been exploited [...]" | OUT (a) | bibliographic |
| 5 | 23 (23) | "The resulting types of low-storage methods make different [...]" | OUT (a) | storage |
| 6 | 23-24 (23-24) | *(paraphrase)* Two registers q1, q2 of size N; Williamson-type methods assume assignments q1 := q1 + F(q2) without much extra storage. | none | set-up / definition |
| 7 | 24 (24) | "As noted in [44], this requires that the [...]" | OUT (a) | storage/implementation |
| 8 | 24 (24) | "This is natural, for instance, if F corresponds [...]" | OUT (a) | implementation remark |
| 9 | 24 (24) | *(paraphrase)* These are called MN methods (M = number of registers); van der Houwen-type methods [44] assume q1 := F(q1) with one register. | none | definitions |
| 10 | 24 (24) | "This is apparently reasonable for compressible Navier-Stokes calculations [...]" | OUT (a) | implementation remark |
| 11 | 24 (24) | *(paraphrase)* Following [44] these are called MR methods. | none | terminology |
| 12 | 24 (24) | "Some SSP low storage implementations of these two [...]" | OUT (a) | bibliographic |
| 13 | 24 (24) | "In [72], Ruuth presented ten low storage methods, [...]" | OUT (a) | bibliographic; order/storage |
| 14 | 24 (24) | "Some of these methods are guaranteed optimal, others [...]" | OUT (b) | optimality; methods not printed |
| 15 | 24 (24) | *(paraphrase)* In [45] low-storage implementations assume a forward Euler step q1 := q1 + F(q1) with one register. | none | definition of the assumption |
| 16 | 24 (24) | "This assumption is quite strong, but valid for [...]" | OUT (a) | implementation remark |
| 17 | 24 (24) | *(paraphrase)* These are called MS methods; a method needing M registers is an MN (MR, MS) method. | none | terminology |
| 18 | 24 (24) | "Sometimes it is necessary to retain the value [...]" | OUT (a) | implementation remark |
| 19 | 24 (24) | "While most low-storage methods will require an additional [...]" | OUT (a) | storage |
| 20 | 24 (24) | *(paraphrase)* Such methods are denoted MN* (MR*, MS*). Run-in heads "Second order methods", "SSPRK (m,2)", display (3.4a)-(3.4c) with abscissas c_i = (i-1)/(m-1). | none | notation; method definition (transcribed in build_1b_ssp.py) |
| 21 | 24 (24) | "The first method in this family (m = [...]" | OUT (a) | bibliographic |
| 22 | 24 (24) | "The full family was found in [51] and [...]" | OUT (a) | bibliographic |
| 23 | 25 (25) | "These methods are SSP with c = m - 1, so they have c_eff = (m-1)/m." | IN, duplicate | dup GKS-17 |
| 24 | 25 (25) | "They can be implemented using only three memory [...]" | OUT (a) | storage |
| 25 | 25 (25) | "These methods can be implemented in 3N* or [...]" | OUT (a) | storage |
| 26 | 25 (25) | "In [45], a 2S* implementation was given." | OUT (a) | bibliographic / storage |
| 27 | 25 (25) | "Optimal three- and four-stage third-order SSP Runge-Kutta methods, [...]" | OUT (a) | storage; bibliographic |
| 28 | 25 (25) | "The four-stage method is 50% more efficient and requires the same amount of memory as the three-stage method." | IN, duplicate | dup GKS-19 |
| 29 | 25 (25) | "Further savings in storage costs can be obtained [...]" | OUT (a) | storage |
| 30 | 25 (25) | *(paraphrase)* These methods are denoted without an asterisk, e.g. 2N or 3N. | none | notation |
| 31 | 25 (25) | "Of course, the previous timestep can be retained [...]" | OUT (a) | storage |
| 32 | 25 (25) | "Third-order methods of this type were studied in [...]" | OUT (b) | methods' coefficients not printed in the source |
| 33 | 25 (25) | "These are more efficient than the optimal 2N [...]" | OUT (b) | methods not printed |
| 34 | 25 (25) | *(paraphrase)* In [45] a family of third-order 2S SSP RK methods with m = n^2 stages (n > 1) was discovered: (3.5a)-(3.5b). | none | introduces the display (its SSP content is stated in row 35; transcribed in build_1b_ssp.py) |
| 35 | 25 (25) | "These methods are optimal in terms of SSP timestep restriction, with SSP coefficient c = n^2 - n." | IN, duplicate | dup GKS-20 |
| 36 | 25 (25) | "The effective SSP coefficient for this method c_eff = 1 - 1/n = 1 - 1/sqrt(m), can be made as close to one as desired by taking more stages, without raising the storage cost." | IN, duplicate | dup GKS-20 |
| 37 | 25 (25) | "Furthermore, the coefficients are simple rational numbers." | OUT (a) | not a property any kind states |
| 38 | 25 (25) | "Note that the four-stage 2S* method mentioned above [...]" | OUT (a) | identity between two presentations of a method |
| 39 | 25 (25) | "A low-storage implementation of (3.5) is given in [...]" | OUT (a) | bibliographic / storage |
| 40 | 25 (25) | *(paraphrase)* Run-in head "Fourth order methods:"; "The optimal five-stage, fourth order method was given above." | none | heading / pointer |
| 41 | 25 (25) | "By further increasing the number of stages allowed, [...]" | OUT (b) | existence over a class defined by order; no specific printed method |
| 42 | 25 (25) | "Spiteri and Ruuth [82, 81] and Macdonald [61] [...]" | OUT (a) | bibliographic |
| 43 | 25 (25) | "The most efficient (eight-stage) method has c_eff = [...]" | OUT (b) | method not printed |
| 44 | 25 (25) | "In [45] a ten-stage fourth order 2S Runge-Kutta [...]" | OUT (b) | comparison with an open, unprinted set of methods |
| 45 | 25-26 (25-26) | "Additionally, this is the only fourth order SSP method to be analytically proved optimal, because it achieves the optimal bound on ten-stage, fourth order SSP methods for linear problems: c = 6." | IN, duplicate | dup GKS-11 |
| 46 | 26 (26) | "Furthermore, the method has simple rational coefficients." | OUT (a) | not a property any kind states |
| 47 | 26 (26) | *(paraphrase)* The nonzero coefficients (3.6a)-(3.6c); the abscissas c = 1/6 (0,1,2,3,4,2,3,4,5,6)^T; "A 2S implementation of the ten-stage method is:" followed by code. | none | method definition / implementation (transcribed in build_1b_ssp.py) |
| 48 | 26 (26) | "In [45] fourth-order 3S methods with more than [...]" | OUT (b) | methods not printed |
| 49 | 26 (26) | *(paraphrase)* Table 3.4 contains a comparison of the explicit methods described in this section. | none | pointer (table classified under 3.1 floats) |
| 50 | 26 (26) | "For Runge-Kutta methods with many stages, it is [...]" | OUT (a) | motivation; roundoff |
| 51 | 26 (26) | *(paraphrase)* The associated stability property is referred to as internal stability. | none | terminology |
| 52 | 26 (26) | "In [45], it was shown that all the [...]" | OUT (a) | internal stability (no kind) |

Counts: IN 5 (rows, duplicates included), OUT (a) 28, OUT (b) 7.

### GST01 Section 2, Explicit SSP Methods (journal pp. 90-93, PDF 2-5)

| # | Printed p. (PDF p.) | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 90 (2) | *(paraphrase)* Explicit SSP methods were developed in [20] and [19] (called TVD time discretizations there) to solve d/dt u = L(u) (2.1) from a method-of-lines [...] | none | history, set-up |
| 2 | 90-91 (2-3) | *(paraphrase)* It is assumed that the spatial discretization -L(u) with forward Euler u^{n+1} = u^n + dt L(u^n) (2.3) is TVD, TV(u^{n+1}) <= TV(u^n) (2.5), under the CFL [...] | none | assumption and definitions |
| 3 | 91 (3) | *(paraphrase)* The objective of high-order SSP RK or multistep time discretization is to keep (2.5) with higher order in time, perhaps under dt <= c dt_FE (2.6) with a CFL [...] | none | motivation; defines c |
| 4 | 91 (3) | "In [6] we gave numerical evidence to show [...]" | OUT (a) | report of a computed experiment (oscillations); no method printed |
| 5 | 91 (3) | *(paraphrase)* The example is reproduced: Burgers equation u_t + (1/2 u^2)_x = 0 (2.7) with Riemann data u(x,0) = 1 if x <= 0, -0.5 if x > 0 (2.8). | none | set-up of experiment; statement about the PDE |
| 6 | 91 (3) | "The spatial discretization is obtained by a second [...]" | OUT (b) | tvd_under_cfl is a kind, but the MUSCL scheme (limiter, flux) is not given and the CFL bound is "suitable", not stated; a spec would invent both |
| 7 | 91 (3) | *(paraphrase)* Figure 2.1 shows the result with an SSP second-order RK method (left) and a non-SSP second-order RK method (right); caption: "Second-order TVD MUSCL spatial [...] | none | announcement / caption; neither RK method printed |
| 8 | 91 (3) | "We can clearly see that the non-SSP result [...]" | OUT (a) | report of a computed experiment (oscillation) |
| 9 | 92 (4) | "This simple numerical example illustrates that it is [...]" | OUT (a) | motivation drawn from an experiment |
| 10 | 92 (4) | "After all, they do not increase the computational [...]" | OUT (a) | cost / motivation; no property of a specific method or stated class |
| 11 | 92 (4) | "As we have already mentioned above, the high-order [...]" | OUT (b) | generic remark on scope (RK and multistep together); no class conditions or step bound in the sentence; its formal content is Lemma 2.1 (GKS-02) |
| 12 | 92 (4) | "Our arguments below rely on convexity, hence these [...]" | OUT (b) | same as #11 |
| 13 | 92 (4) | "Consequently, SSP methods have a wide range of [...]" | OUT (b) | same as #11 |
| 14 | 92 (4) | *(paraphrase, footnote 1)* Strong stability means no temporal [...] | none | definition |
| 15 | 92 (4) | *(paraphrase)* For linear examples see [7] (weighted L^2 SSP discretizations of spectral schemes). | none | reference |
| 16 | 92 (4) | "For nonlinear scalar conservation laws in several space [...]" | OUT (a) | about "high-resolution schemes" in several dimensions in general, no specific scheme or class given by stated conditions |
| 17 | 92 (4) | *(paraphrase)* Applications of L^infinity SSP discretizations for DG and central schemes are in [3] and [9]. | none | reference |
| 18 | 92 (4) | "Finally, we note that since our arguments below [...]" | OUT (b) | generic remark (RK and multistep); "such" methods not given by stated conditions and no step bound in the sentence; formal content = Lemma 2.1 (GKS-02). Borderline, see notes |
| 19 | 92 (4) | *(paraphrase)* See [17] and [15] for the cell entropy stability property of high-order schemes. | none | reference |
| 20 | 92 (4) | *(paraphrase)* The forward Euler assumption can be relaxed to \|\|u^n + dt L(u^n)\|\| <= (1 + O(dt))\|\|u^n\|\|. | none | remark on the assumption |
| 21 | 92 (4) | "This general stability property will also be preserved [...]" | OUT (a) | bounded growth (1 + O(dt)) is not a convex property kept with no growth; no kind states it |
| 22 | 92 (4) | "The total variation bounded (TVB) methods discussed in [...]" | OUT (a) | TVB is not a kind; schemes not given |
| 23 | 92 (4) | "However, if the forward Euler operator is not [...]" | OUT (a) | remark on the method of analysis, no property of a scheme |
| 24 | 92 (4) | *(paraphrase)* In [20] a general m-stage RK method for (2.1) is written as u^(0) = u^n, u^(i) = sum_{k=0}^{i-1} (alpha_{i,k} u^(k) + dt beta_{i,k} L(u^(k))), alpha_{i,k} [...] | none | definition (Shu-Osher form) |
| 25 | 92 (4) | *(paraphrase)* If all beta_{i,k} >= 0, then since by consistency sum_{k=0}^{i-1} alpha_{i,k} = 1, the stages are convex combinations of forward Euler steps with dt [...] | none | proof step of Lemma 2.1 (#26); states the consistency convention sum alpha = 1 |
| 26 | 92 (4) | "Lemma 2.1 (see [20]). If the forward Euler method (2.3) is strongly stable under the CFL restriction (2.4), \|\|u^n + dt L(u^n)\|\| <= \|\|u^n\|\|, then the Runge-Kutta method (2.9) with beta_{i,k} >= 0 is SSP, \|\|u^{n+1}\|\| <= \|\|u^n\|\|, provided the following CFL restriction (2.6) is fulfilled: dt <= c dt_FE, c = min_{i,k} alpha_{i,k}/beta_{i,k}. (2.10)" | IN, duplicate | dup GKS-02 |
| 27 | 93 (5) | "If some of the beta_{i,k}'s are negative, we [...]" | OUT (a) | downwind operators are not a kind |
| 28 | 93 (5) | *(paraphrase)* L~ must approximate the same spatial derivative(s) as L and be strongly stable for Euler backward in time, u^{n+1} = u^n - dt L~(u^n) (2.11). | none | definition |
| 29 | 93 (5) | "This can be achieved for hyperbolic conservation laws [...]" | OUT (a) | downwind operator |
| 30 | 93 (5) | "Numerically, the only difference is the change of [...]" | OUT (a) | downwind operator |
| 31 | 93 (5) | "Clearly, L~ can be computed with the same [...]" | OUT (a) | cost; downwind |
| 32 | 93 (5) | *(paraphrase)* "We then have the following lemma." | none | announcement |
| 33 | 93 (5) | "Lemma 2.2 (see [20]). If the forward Euler [...]" | OUT (a) | downwind operators are not a kind |
| 34 | 93 (5) | "Notice that if, for the same k, both [...]" | OUT (a) | cost / storage |
| 35 | 93 (5) | *(paraphrase)* "For this reason, we would like to avoid negative beta_{i,k} as much as possible." | none | motivation |
| 36 | 93 (5) | "However, as shown in [6] it is not [...]" | OUT (b) | vague form of Proposition 4.2 (class defined by order conditions, not linear); not expressible |
| 37 | 93 (5) | *(paraphrase)* SSP multistep methods u^{n+1} = sum_{i=1}^m (alpha_i u^{n+1-i} + dt beta_i L(u^{n+1-i})), alpha_i >= 0 (2.14) were studied in [19]. | none | definition |
| 38 | 93 (5) | "Since sum alpha_i = 1, it follows that [...]" | OUT (a) | multistep |
| 39 | 93 (5) | "Lemma 2.3 (see [19]). If the forward Euler [...]" | OUT (a) | multistep (and downwind) |

Counts: IN 1 (rows, duplicates included), OUT (a) 16, OUT (b) 6.

### GST01 Section 4, Nonlinear SSP Runge-Kutta Methods (journal pp. 100-103, PDF 12-15)

| # | Printed p. (PDF p.) | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 100 (12) | *(paraphrase)* Section 3 derived SSP RK methods for linear spatial discretizations; SSP methods are often needed for nonlinear spatial discretizations, so most research [...] | none | recap, motivation |
| 2 | 100 (12) | "In [20], schemes up to third order were [...]" | OUT (b) | the schemes of [20] are not printed or identified here; as written it is an existence statement over classes defined by order (not linear). If one identifies them with (4.1)/(4.2) it duplicates GKS-06 (Prop. 4.1 is attributed to [6], not [20]) |
| 3 | 100 (12) | "In [6] it was shown that all four-stage, [...]" | OUT (b) | class defined by order conditions (not linear); same content as Prop. 4.2 (#7); the "seems optimal" method is (4.3), which uses L~ (OUT (a)) |
| 4 | 100 (12) | *(paraphrase)* Storage is paramount for large-scale 3D computing; the results of [6] on SSP low-storage RK methods are reviewed. (2 sentences) | none | motivation, announcement |
| 5 | 100 (12) | *(paraphrase)* Section 4.1 reviews the optimal (in CFL coefficient and the cost of L~) SSP RK methods of m stages and order m, m = 2, 3, 4, in the form (2.9). | none | announcement |
| 6a | 100 (12) | "Proposition 4.1 (see [6]). If we require beta_{i,k} >= 0, then an optimal second-order SSP Runge-Kutta method (2.9) is given by u^(1) = u^n + dt L(u^n), u^{n+1} = 1/2 u^n + 1/2 u^(1) + 1/2 dt L(u^(1)), (4.1) with a CFL coefficient c = 1 in (2.10)." | IN, duplicate | dup GKS-06 (reading gst-22) |
| 6b | 100 (12) | "An optimal third-order SSP Runge-Kutta method (2.9) is given by u^(1) = u^n + dt L(u^n), u^(2) = 3/4 u^n + 1/4 u^(1) + 1/4 dt L(u^(1)), u^{n+1} = 1/3 u^n + 2/3 u^(2) + 2/3 dt L(u^(2)), (4.2) with a CFL coefficient c = 1 in (2.10)." | IN, duplicate | dup GKS-06 (reading gst-33) |
| 7 | 101 (13) | "In the fourth-order case we proved in [6] [...]" | OUT (b) | class defined by order (announces Prop. 4.2) |
| 8 | 101 (13) | "Proposition 4.2 (see [6]). The four-stage, fourth-order SSP [...]" | OUT (b) | negated statement over the class "4 stages, order 4": order conditions are not linear in alpha, beta, so ssp_class_preserves(_exists) cannot express it; no single printed method |
| 9 | 101 (13) | *(paraphrase)* So one looks for an efficient fourth-order scheme with L~ maximizing c/(4+i) (c the CFL coefficient (2.13), i the number of L~'s), i.e. reaching time T with [...] | none | set-up of a search |
| 10 | 101 (13) | "The best method we could find in [6] [...]" | OUT (a) | c in (2.13) is the downwind CFL coefficient; the method uses L~; downwind operators are not a kind |
| 11 | 101 (13) | "Notice that two L~'s must be computed." | OUT (a) | cost; downwind |
| 12 | 101 (13) | "The effective CFL coefficient, compared with an ideal [...]" | OUT (a) | efficiency of a downwind method |
| 13 | 101 (13) | "Since it is difficult to solve the global [...]" | OUT (a) | optimality; downwind method |
| 14 | 101 (13) | *(paraphrase)* "Storage is usually an important consideration for large scale scientific computing in three space dimensions." | none | motivation |
| 15 | 101 (13) | "Therefore, low-storage Runge-Kutta methods [23], [1], which only [...]" | OUT (a) | storage |
| 16 | 101 (13) | *(paraphrase)* The results of [6] on SSP low-storage RK methods are reviewed; the general low-storage scheme is u^(0) = u^n, du^(0) = 0, du^(i) = A_i du^(i-1) + dt [...] | none | announcement, definition |
| 17 | 101 (13) | "Only u and du must be stored, resulting [...]" | OUT (a) | storage |
| 18 | 101-102 (13-14) | "Following Carpenter and Kennedy [1], the best SSP third-order method found by numerical search in [6] is given by the system [z1..z6, B2, B3, A2, A3 as transcribed in build_1b_ssp.py] with c = 0.924574, resulting in a CFL coefficient c = 0.32 in (2.6)." | IN | claim GST-01 |
| 19 | 102 (14) | "This is of course less optimal than (4.2) in terms of CFL coefficient, but the low-storage form is useful for large-scale calculations." | IN | claim GST-02 |
| 20 | 102 (14) | *(paraphrase)* "Carpenter and Kennedy [1] have also given classes of five-stage, fourth-order low-storage Runge-Kutta methods." | none | reference |
| 21 | 102 (14) | "We have been unable to find SSP methods [...]" | OUT (a) | report of an unsuccessful computer search, not a claimed property; the class is defined by order anyway |
| 22 | 102 (14) | "A low-storage method with negative beta_{i,k} cannot be [...]" | OUT (a) | storage and downwind argument; not about C of a printed method |
| 23 | 102 (14) | *(paraphrase)* Hybrid multistep RK methods combine RK and multistep properties; the two-step, two-stage method (4.5)-(4.6) is explored. | none | definition |
| 24 | 102 (14) | "Clearly, this method is SSP under the CFL [...]" | OUT (a) | two-step method |
| 25 | 102 (14) | "We could also consider the case allowing negative [...]" | OUT (a) | two-step; downwind |
| 26 | 102 (14) | "For third-order accuracy, we have a three-parameter family [...]" | OUT (a) | order conditions of a two-step method |
| 27 | 103 (15) | "The best method we were able to find [...]" | OUT (a) | two-step method |
| 28 | 103 (15) | "Clearly, this is not as good as the [...]" | OUT (a) | comparison with a two-step method; the embedded "(4.2) with CFL coefficient c = 1" duplicates GKS-06 |
| 29 | 103 (15) | "We hoped that a fourth-order scheme with a [...]" | OUT (a) | two-step method |
| 30 | 103 (15) | "Proposition 4.3. There are no fourth-order schemes (4.5) [...]" | OUT (a) | two-step method (and order-defined class) |
| 31 | 103 (15) | *(paraphrase)* Proof of Prop. 4.3: the fourth-order schemes form a two-parameter family in c, alpha30 with alpha31 = (-7 - alpha30 + 10c - 2 alpha30 c)/(c^2(3 + 8c + [...] | none | proof steps of #30 |

Counts: IN 4 (rows, duplicates included), OUT (a) 15, OUT (b) 4.

### KGM11 Section 1, Strong Stability Preserving Methods (pp. 1-4)

| # | Printed p. (PDF p.) | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 1 (1) | *(paraphrase)* SSP methods were introduced by Shu and Osher [40] for TVD spatial discretizations of U_t + f(U)_x = 0; discretizing in space gives u_t = F(u) (1.1), u_j ≈ [...] | none | history, set-up |
| 2 | 1 (1) | *(paraphrase)* The spatial discretization is designed so that forward Euler does not increase certain convex functionals, \|\|u^n + dt F(u^n)\|\| <= \|\|u^n\|\| (1.2) for [...] | none | assumption, motivation |
| 3 | 1 (1) | "This guarantee is obtained by observing that if [...]" | OUT (b) | generic principle for any time discretization (RK and multistep); no class conditions and no step bound stated; the explicit-RK form is #11 (GKS-02) |
| 4 | 1-2 (1-2) | *(paraphrase)* Assumption (1.3): \|\|u + dt F(u)\|\| <= \|\|u\|\| for 0 <= dt <= dt_FE; a k-step method computes u^{n+1} from u^{n-k+1},...,u^n; definition of SSP (1.4) [...] | none | definitions |
| 5 | 2 (2) | *(paraphrase)* "For example, consider explicit multistep methods [39]:" (1.6) u^{n+1} = sum_{i=1}^k (alpha_i u^{n+1-i} + dt beta_i F(u^{n+1-i})). | none | definition |
| 6 | 2 (2) | "Since sum_{i=1}^k alpha_i = 1 for any consistent [...]" | OUT (a) | multistep |
| 7 | 2 (2) | "If the forward Euler method applied to (1.1) [...]" | OUT (a) | multistep |
| 8 | 2 (2) | *(paraphrase)* For a one-step method (1.4) reduces to \|\|u^{n+1}\|\| <= \|\|u^n\|\|; an s-stage explicit RK method is written as u^(0) = u^n, u^(i) = sum_{j=0}^{i-1} [...] | none | definitions |
| 9 | 2 (2) | *(paraphrase)* If all coefficients are non-negative, each stage can be rearranged into convex combinations of forward Euler steps: \|\|u^(i)\|\| <= sum_j alpha_ij [...] | none | proof step of #11 |
| 10 | 3 (3) | *(paraphrase)* Since each Euler term is bounded by \|\|u^(j)\|\| when (beta_ij/alpha_ij) dt <= dt_FE and sum_j alpha_ij = 1 by consistency, \|\|u^{n+1}\|\| <= \|\|u^n\|\| [...] | none | proof step of #11 (same conclusion, stated as part of the derivation) |
| 11 | 3 (3) | "Thus, if the forward Euler method applied to (1.1) is strongly stable under the timestep restriction dt <= dt_FE, i.e. (1.3) holds, and if alpha_ij, beta_ij >= 0 then the solution obtained by the Runge-Kutta method (1.7) satisfies the strong stability bound (1.2) under the timestep restriction dt <= min_{i,j} alpha_ij/beta_ij dt_FE." | IN, duplicate | dup GKS-02 |
| 12 | 3 (3) | *(paraphrase)* "As above, if any of the beta's are equal to zero, the corresponding ratios are considered infinite." | none | convention (used in GKS-02) |
| 13 | 3 (3) | "This approach can easily be generalized to implicit [...]" | OUT (a) | implicit RK, multistep |
| 14 | 3 (3) | "Thus it provides sufficient conditions for strong stability [...]" | OUT (b) | generic summary over explicit/implicit RK and multistep; no class conditions or bound in the sentence; explicit-RK part duplicates GKS-02 |
| 15 | 3 (3) | "In fact, it can be shown from the [...]" | OUT (b) | necessity over all methods (explicit, implicit, multistep) is a statement about every method, not a linearly defined class or one printed method; no kind states "only if" (it is the convention C = best min alpha/beta that the checker already assumes) |
| 16 | 3 (3) | *(paraphrase)* "Research in the field of SSP methods focuses on finding high-order time discretizations with the largest allowable time-step." | none | motivation |
| 17 | 3 (3) | "Unfortunately, explicit SSP Runge-Kutta methods with positive coefficients [...]" | OUT (a) | order barrier phrased "order at most 4" (not a kind, per brief); second clause multistep |
| 18 | 3 (3) | "For instance, to obtain a fifth-order explicit linear [...]" | OUT (a) | multistep |
| 19 | 3 (3) | "In practice, the large storage requirements of these [...]" | OUT (a) | storage, multistep |
| 20 | 3 (3) | "Multistep methods with larger SSP coefficients and fewer [...]" | OUT (a) | multistep |
| 21 | 3 (3) | *(paraphrase)* For lack of practical explicit SSP methods of very high order, high-order spatial discretizations are often paired with lower-order time discretizations [...] | none | motivation |
| 22 | 3 (3) | "This may lead to loss of accuracy, particularly [...]" | OUT (a) | accuracy |
| 23 | 3 (3) | "In an extreme case [13], WENO schemes of [...]" | OUT (a) | computed experiment; convergence order |
| 24 | 3 (3) | *(paraphrase)* Practical higher-order SSP methods are needed; methods with multiple steps and multiple stages have been considered. (2 sentences) | none | motivation |
| 25 | 3 (3) | "These methods are a subclass of explicit general [...]" | OUT (a) | multistep multistage (general linear) methods |
| 26 | 3 (3) | *(paraphrase)* Gottlieb et al. considered two-step, two-stage methods [14]; Spijker [41] another class. (2 sentences) | none | references |
| 27 | 3 (3) | "Huang [21] considered hybrid methods with many steps, [...]" | OUT (a) | multistep hybrid |
| 28 | 3 (3) | "Constantinescu and Sandu [8] considered two- and three-step [...]" | OUT (a) | multistep RK; stage order |
| 29 | 3 (3) | *(paraphrase)* "In this work we consider a class of two-step multi-stage Runge-Kutta methods, which are a generalization of both linear multistep methods and Runge-Kutta [...] | none | announcement |
| 30 | 3-4 (3-4) | "We have found that deriving the order conditions [...]" | OUT (a) | two-step methods |
| 31 | 4 (4) | "We also report optimal lower-order methods; our results [...]" | OUT (a) | two-step methods |
| 32 | 4 (4) | "The major result of this paper is the [...]" | OUT (a) | two-step methods |
| 33 | 4 (4) | *(paraphrase)* "In Section 2, we discuss some classes of two-step Runge-Kutta (TSRK) methods and prove that all SSP TSRK methods belong to one of two simple subclasses." | none | announcement of a TSRK result |
| 34 | 4 (4) | "In Section 3, we derive order conditions and [...]" | OUT (a) | two-step; order barrier |
| 35 | 4 (4) | *(paraphrase)* Section 4: optimization problem, efficient implementation, optimal methods up to eighth order, compared with RK, multistep and hybrid methods [21] and [8]; [...] | none | outline |

Counts: IN 1 (rows, duplicates included), OUT (a) 16, OUT (b) 3.


## 2. Sources with no chosen section

- **HNW87** (Hairer, Norsett, Wanner, *Solving Ordinary Differential Equations I*, 1st ed. 1987). Only the table of
  contents was read (printed pp. vii-xiii, PDF pp. 11-17; printed page = PDF page - 18, checked at printed pp. 1, 130,
  172). Chapter II (Runge-Kutta and extrapolation methods, II.1 p. 130 to II.15 p. 286) has no section on strong
  stability, monotonicity, positivity, TVD, contractivity, the Shu-Osher form, absolute monotonicity or SSP
  coefficients; nor does any other chapter. The headings with "stability" are about ODE solutions (I.13, p. 81),
  delay equations (II.15, p. 291), multistep methods (III.3 p. 326, III.5 p. 352, III.10 p. 424) and general linear
  methods (III.8, p. 391). Its Runge-Kutta material is order conditions and orders of accuracy, out of scope by rule
  (a) ("orders of accuracy of Runge-Kutta methods"). No sentence is a candidate. The subject index and the text were
  not read.
- **AM225** (Rycroft, course notes on Runge-Kutta order conditions, 6 pp.). All six pages read. Every section
  (preliminary definitions; Taylor series of the true and numerical solutions; a third-order example; the tree
  correspondence; the main results, Theorems 1-3) derives or states order conditions, out of scope by rule (a). No
  sentence is a candidate. The one sentence about methods, "For p >= 5, it is no longer possible to find s-stage
  methods with s = p, and it becomes necessary to consider s > p." (p. 6), is an order barrier: OUT (a).

## 3. Read but not selected (outside the chosen sections)

The readers saw more than the chosen sections, so the section choice was fixed (2026-12-12T18:44:38Z, from tables of
contents and first pages only) before the content, but the readers' later passes were not blind to the rest:

- GKS09: all 47 pages were read for the heading list. Outside the chosen sections, sentences rules (a) and (b) would
  likely admit (no readings written): p. 7, Section 1.2, "It can be shown this method has SSP coefficient c = 0."
  about the printed Butcher array (1.13); p. 35, Section 4.2, SSPRK(2,2) "has a SSP coefficient c = 1" (a duplicate
  of GKS-06); p. 37, Section 5, the second order deferred correction method "identical to" SSPRK(2,2) (an identity of
  two methods, OUT (a)). Section 1.4.2 (contractivity of multistage methods for nonlinear problems) was not chosen
  because its heading names neither explicit SSP Runge-Kutta methods nor the SSP coefficient; this is the heading call
  the reader was least sure of.
- GST01: the headings of Sections 1, 3, 5, 6, 7 were read; the reader did not classify their sentences.
- KGM11: PDF pages 1-22 were opened for the heading list; outside Section 1 everything is about two-step Runge-Kutta
  methods (no kind).
- GKS11: the readers opened printed pp. 15-16 and 23-24 (inside the chosen chapters) to copy coefficients for
  Table 6.1's methods. Chapters 1, 4, 7-11 were not read beyond the table of contents.
