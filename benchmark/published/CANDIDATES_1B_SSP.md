# Published claims, stage 1b, SSP share: every sentence considered

Companion to [ADDENDUM_1B_SSP.md](ADDENDUM_1B_SSP.md). Stage 1's selection rule (PREREG.md, section 1) is applied,
unchanged, to every sentence of the sections chosen in ADDENDUM_1B_SSP.md section 1. **IN** sentences are claims of
[claims_1b_SSP.json](claims_1b_SSP.json), with the claim id; **IN, duplicate** sentences assert a property of a
method that an earlier IN sentence (the book's, where both say the same thing) already asserts, and are listed under
that claim's `duplicates`. **OUT** sentences fail rule (a) or rule (b). Rows marked **none** assert nothing
(definitions, notation, announcements, proof steps of a listed statement).

**Quotes (trimmed at 2026-12-12T21:14:13Z; [CORRECTIONS.md](CORRECTIONS.md)).** These sources are not openly
licensed; they are for reading and short citation only and are not committed. Only the run set is quoted: an IN row
(a claim of claims_1b_SSP.json) keeps its one sentence (or one table row), verbatim up to formula typesetting, with
its page. Every other row (IN, duplicate; OUT; none) keeps its number, page, verdict and a reason category (for a
duplicate, the claim it duplicates), and its Sentence cell reads "(not quoted)". No other sentence is quoted or
paraphrased. Page and row number locate every sentence; printed page first, PDF page in brackets. Rows, verdicts,
claim ids and counts are unchanged; the reason categories were assigned at the trim from the reasons written when the
rows were collected. The sha256 of this file in [SHA256SUMS_1B_SSP](SHA256SUMS_1B_SSP) is that of the untrimmed file
(the first eight words or a paraphrase, and the full reason, on every row), which we keep privately; the trimmed
file's sha256 is in [SHA256SUMS_TRIM](SHA256SUMS_TRIM).

**Who classified.** Four reading sessions (language models) read the page images and classified every sentence under
a written brief that quotes the rule and lists the checker's time-stepping kinds; the session that wrote this addendum
mapped IN rows to claims, merged duplicates, and changed three verdicts (the rows giving the value 0 of C(alpha,beta)
for one Shu-Osher form, Chapter 2 row 38, Chapter 3 rows 5 and 13: IN to OUT (a)). No other
verdict of the readers was changed. No specialist reviewed the classification.

Counts (rows; none rows not counted): **64 IN rows** (22 claims and 42 duplicate rows), **268 OUT (a)**, **66 OUT
(b)**. Per source in ADDENDUM_1B_SSP.md section 8.

## 1. Chosen sections, sentence by sentence

### GKS11 Chapter 2, Strong Stability Preserving Explicit Runge-Kutta Methods (printed pp. 9-24, PDF 22-37)

| # | Printed p. (PDF p.) | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 9 (22) | (not quoted) | none | announcement or transition |
| 2 | 9-10 (22-23) | (not quoted) | none | definition, notation or set-up |
| 3 | 10 (23) | (not quoted) | none | motivation or remark |
| 4 | 10 (23) | (not quoted) | none | definition, notation or set-up |
| 5 | 10 (23) | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 6 | 10 (23) | (not quoted) | none | definition, notation or set-up |
| 7 | 10 (23) | "A standard von Neumann L^2 stability analysis of this method shows that it is stable for Dt/Dx <= 1." | IN | claim GKS-01 |
| 8 | 10 (23) | (not quoted) | OUT (a) | convergence |
| 9 | 10 (23) | (not quoted) | OUT (a) | motivation, remark or summary |
| 10 | 10 (23) | (not quoted) | none | motivation or remark |
| 11 | 10 (23) | (not quoted) | OUT (a) | convergence |
| 12 | 10 (23) | (not quoted) | OUT (a) | convergence |
| 13 | 10 (23) | (not quoted) | OUT (a) | motivation, remark or summary |
| 14 | 10-11 (23-24) | (not quoted) | OUT (a) | motivation, remark or summary |
| 15 | 11 (24) | (not quoted) | OUT (a) | motivation, remark or summary |
| 16 | 11 (24) | (not quoted) | OUT (a) | motivation, remark or summary |
| 17 | 11 (24) | (not quoted) | OUT (a) | motivation, remark or summary |
| 18 | 11 (24) | (not quoted) | OUT (a) | motivation, remark or summary |
| 19 | 11 (24) | (not quoted) | OUT (a) | motivation, remark or summary |
| 20 | 11 (24) | (not quoted) | none | definition, notation or set-up |
| 21 | 12 (25) | (not quoted) | OUT (a) | bibliographic or historical |
| 22 | 12 (25) | (not quoted) | none | definition, notation or set-up |
| 23 | 12 (25) | (not quoted) | OUT (b) | scheme or method not given |
| 24 | 12 (25) | (not quoted) | none | definition, notation or set-up |
| 25 | 12 (25) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 26 | 12 (25) | (not quoted) | none | announcement or transition |
| 27 | 12-13 (25-26) | Theorem 2.1 ([92] Section 2): "If the forward Euler method applied to (2.2) is strongly stable under the time step restriction Dt <= Dt_FE, i.e. (2.6) holds, and if alpha_ij, beta_ij >= 0, then the solution obtained by the Runge-Kutta method (2.10) satisfies the strong stability bound ||u^{n+1}|| <= ||u^n|| under the time step restriction Dt <= C(alpha,beta) Dt_FE, (2.11) where C(alpha,beta) = min_{i,j} alpha_ij/beta_ij, and the ratio is understood as infinite if beta_ij = 0." | IN | claim GKS-02 |
| 28 | 13 (26) | (not quoted) | none | proof or derivation |
| 29 | 13 (26) | (not quoted) | none | motivation or remark |
| 30 | 13 (26) | (not quoted) | OUT (a) | downwind operators |
| 31 | 13-14 (26-27) | (not quoted) | OUT (a) | downwind operators |
| 32 | 14 (27) | (not quoted) | none | proof or derivation |
| 33 | 14 (27) | (not quoted) | OUT (a) | motivation, remark or summary |
| 34 | 14 (27) | (not quoted) | none | definition, notation or set-up |
| 35 | 14 (27) | (not quoted) | none | motivation or remark |
| 36 | 14 (27) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 37 | 14 (27) | (not quoted) | none | definition, notation or set-up |
| 38 | 14 (27) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 39 | 14 (27) | (not quoted) | none | announcement or transition |
| 40 | 14 (27) | "For instance, u^{n+1} = 3/4 u^(0) + 1/4 Dt F(u^(0)) + 1/4 u^(1) + 1/2 Dt F(u^(1)) (2.14) yields C(alpha,beta) = 1/2." | IN | claim GKS-03 |
| 41 | 14 (27) | "This is still not optimal; rewriting (2.13c) as u^{n+1} = 1/2 u^(0) + 1/2 u^(1) + 1/2 Dt F(u^(1)) (2.15) yields C(alpha,beta) = 1." | IN | claim GKS-04 |
| 42 | 14 (27) | "In fact, this is the optimal value of C(alpha,beta) for this method." | IN | claim GKS-05 |
| 43 | 15 (28) | (not quoted) | none | bibliographic or historical |
| 44 | 15 (28) | (not quoted) | OUT (b) | class defined by order conditions |
| 45 | 15 (28) | (not quoted) | none | announcement or transition |
| 46 | 15 (28) | (not quoted) | OUT (b) | class defined by order conditions |
| 47 | 15 (28) | (not quoted) | OUT (b) | class defined by order conditions |
| 48 | 15 (28) | (not quoted) | none | definition, notation or set-up |
| 49 | 15-16 (28-29) | (not quoted) | none | proof or derivation |
| 50 | 16 (29) | (not quoted) | OUT (b) | class defined by order conditions |
| 51 | 16 (29) | (not quoted) | none | bibliographic or historical |
| 52 | 16 (29) | (not quoted) | OUT (b) | class defined by order conditions |
| 53 | 16 (29) | (not quoted) | OUT (b) | class defined by order conditions |
| 54 | 16 (29) | (not quoted) | none | definition, notation or set-up |
| 55 | 16-18 (29-31) | (not quoted) | none | proof or derivation |
| 56 | 19 (32) | (not quoted) | none | definition, notation or set-up |
| 57 | 19 (32) | (not quoted) | OUT (a) | order of accuracy |
| 58 | 19 (32) | "Although both the SSPRK(2,2) and SSPRK(3,3) methods have SSP coefficient C = 1, which permits a time step of the same size as forward Euler would permit, it is clear that the computational cost is double and triple (respectively) that of the forward Euler." | IN | claim GKS-06 |
| 59 | 19 (32) | (not quoted) | none | definition, notation or set-up |
| 60 | 19 (32) | (not quoted) | IN, duplicate | dup GKS-06 |
| 61 | 19 (32) | (not quoted) | none | motivation or remark |
| 62 | 19 (32) | (not quoted) | OUT (b) | class defined by order conditions |
| 63 | 19 (32) | (not quoted) | OUT (b) | class defined by order conditions |
| 64 | 19 (32) | "For instance, the optimal five-stage, third order method SSPRK(5,3) [(2.20)] has C_eff ~ 0.53, larger than that of SSPRK(3,3)." | IN | claim GKS-07 |
| 65 | 20 (33) | (not quoted) | OUT (b) | class defined by order conditions |
| 66 | 20 (33) | (not quoted) | OUT (b) | class defined by order conditions |
| 67 | 20 (33) | (not quoted) | none | definition, notation or set-up |
| 68 | 20 (33) | (not quoted) | OUT (a) | property no claim kind states |
| 69 | 20 (33) | (not quoted) | OUT (a) | order of accuracy |
| 70 | 20-21 (33-34) | (not quoted) | OUT (a) | order of accuracy |
| 71 | 21 (34) | (not quoted) | OUT (a) | order of accuracy |
| 72 | 21 (34) | (not quoted) | OUT (a) | order of accuracy |
| 73 | 21 (34) | (not quoted) | OUT (a) | order of accuracy |
| 74 | 21 (34) | (not quoted) | OUT (b) | class defined by order conditions |
| 75 | 21-22 (34-35) | (not quoted) | none | proof or derivation |
| 76 | 22 (35) | "But beta21 = 1/2, so in the case where all beta_ij's are non-negative, the SSP coefficient (2.11) is equal to zero." | IN | claim GKS-08 |
| 77 | 23 (36) | (not quoted) | none | proof or derivation |
| 78 | 23 (36) | (not quoted) | OUT (a) | downwind operators |
| 79 | 23 (36) | (not quoted) | none | bibliographic or historical |
| 80 | 23 (36) | (not quoted) | OUT (b) | class defined by order conditions |
| 81 | 23 (36) | (not quoted) | OUT (b) | class defined by order conditions |
| 82 | 23 (36) | (not quoted) | none | bibliographic or historical |
| 83 | 23 (36) | (not quoted) | none | definition, notation or set-up |
| 84 | 23 (36) | "This method has SSP coefficient C = 1.508, and effective SSP coefficient C_eff = 0.302, which means that this method is higher order and only slightly less efficient than the popular SSPRK(3,3)." | IN | claim GKS-09 |
| 85 | 23 (36) | (not quoted) | OUT (b) | class defined by order conditions |
| 86 | 23 (36) | "If we are willing to add more stages, we can obtain a method (developed in [55]) with twice as large a value of C_eff." | IN | claim GKS-10 |
| 87 | 23 (36) | (not quoted) | OUT (a) | storage, cost or implementation |
| 88 | 24 (37) | (not quoted) | none | definition, notation or set-up |
| 89 | 24 (37) | "This method has SSP coefficient C = 6, and effective SSP coefficient C_eff = 3/5." | IN | claim GKS-11 |
| 90 | 24 (37) | (not quoted) | OUT (b) | class defined by order conditions |
| 91 | 24 (37) | "As we see from the effective SSP coefficient, the cost of additional stages is more than offset by the larger SSP coefficient." | IN | claim GKS-12 |
| 92 | 24 (37) | (not quoted) | none | announcement or transition |
| 93 | 24 (37) | (not quoted) | OUT (b) | class defined by order conditions |
| 94 | 24 (37) | (not quoted) | none | announcement or transition |
| 95 | 24 (37) | (not quoted) | OUT (a) | order of accuracy |
| 96 | 24 (37) | (not quoted) | OUT (a) | order of accuracy |

Counts: IN 13 (rows, duplicates included), OUT (a) 30, OUT (b) 17.

### GKS11 Chapter 3, The SSP Coefficient for Runge-Kutta Methods (printed pp. 25-42, PDF 38-55)

| # | Printed p. (PDF p.) | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 25 (38) | (not quoted) | none | definition, notation or set-up |
| 2 | 25 (38) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 3 | 25 (38) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 4 | 25 (38) | (not quoted) | none | definition, notation or set-up |
| 5 | 25 (38) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 6 | 25 (38) | (not quoted) | IN, duplicate | dup GKS-04 |
| 7 | 25 (38) | (not quoted) | IN, duplicate | dup GKS-03 |
| 8 | 25 (38) | (not quoted) | IN, duplicate | dup GKS-04 |
| 9 | 25 (38) | (not quoted) | IN, duplicate | dup GKS-05 |
| 10 | 25-26 (38-39) | (not quoted) | IN, duplicate | dup GKS-04 |
| 11 | 26 (39) | (not quoted) | none | definition, notation or set-up |
| 12 | 26 (39) | (not quoted) | none | definition, notation or set-up |
| 13 | 26 (39) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 14 | 26 (39) | "However, this method is reducible: (3.5b) can be rewritten as u^{n+1} = u^n + Dt F(u^n), which is just the forward Euler method, with C(alpha,beta) = 1." | IN | claim GKS-13 |
| 15 | 26 (39) | (not quoted) | none | motivation or remark |
| 16 | 26 (39) | (not quoted) | none | definition, notation or set-up |
| 17 | 26 (39) | (not quoted) | OUT (b) | class or form no claim kind takes |
| 18 | 27 (40) | (not quoted) | none | definition, notation or set-up |
| 19 | 27 (40) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 20 | 27 (40) | (not quoted) | none | announcement or transition |
| 21 | 28 (41) | (not quoted) | none | motivation or remark |
| 22 | 28 (41) | (not quoted) | OUT (a) | implicit or multistep methods |
| 23 | 28 (41) | (not quoted) | OUT (a) | property no claim kind states |
| 24 | 28 (41) | (not quoted) | IN, duplicate | dup GKS-02 |
| 25 | 28-29 (41-42) | (not quoted) | none | proof or derivation |
| 26 | 29-30 (42-43) | (not quoted) | none | definition, notation or set-up |
| 27 | 30 (43) | (not quoted) | none | definition, notation or set-up |
| 28 | 30 (43) | (not quoted) | none | definition, notation or set-up |
| 29 | 31 (44) | (not quoted) | none | proof or derivation |
| 30 | 31 (44) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 31 | 31 (44) | (not quoted) | none | motivation or remark |
| 32 | 31 (44) | (not quoted) | OUT (a) | property no claim kind states |
| 33 | 31-32 (44-45) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 34 | 32 (45) | (not quoted) | none | proof or derivation |
| 35 | 32 (45) | (not quoted) | none | definition, notation or set-up |
| 36 | 33 (46) | (not quoted) | none | definition, notation or set-up |
| 37 | 33 (46) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 38 | 33 (46) | (not quoted) | none | definition, notation or set-up |
| 39 | 33 (46) | (not quoted) | none | definition, notation or set-up |
| 40 | 33 (46) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 41 | 33 (46) | (not quoted) | none | announcement or transition |
| 42 | 33-34 (46-47) | (not quoted) | none | proof or derivation |
| 43 | 34 (47) | (not quoted) | none | definition, notation or set-up |
| 44 | 34 (47) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 45 | 34 (47) | (not quoted) | none | program or algorithm |
| 46 | 34 (47) | (not quoted) | OUT (a) | no specific scheme or method |
| 47 | 34 (47) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 48 | 34 (47) | (not quoted) | OUT (a) | motivation, remark or summary |
| 49 | 34 (47) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 50 | 35 (48) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 51 | 35 (48) | (not quoted) | none | motivation or remark |
| 52 | 35 (48) | (not quoted) | OUT (a) | storage, cost or implementation |
| 53 | 35 (48) | (not quoted) | OUT (a) | storage, cost or implementation |
| 54 | 35 (48) | (not quoted) | none | announcement or transition |
| 55 | 35 (48) | (not quoted) | OUT (a) | property no claim kind states |
| 56 | 35-36 (48-49) | (not quoted) | none | proof or derivation |
| 57 | 36 (49) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 58 | 36-37 (49-50) | (not quoted) | none | proof or derivation |
| 59 | 37 (50) | (not quoted) | none | announcement or transition |
| 60 | 37 (50) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 61 | 37 (50) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 62 | 37 (50) | (not quoted) | none | program or algorithm |
| 63 | 37 (50) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 64 | 37 (50) | (not quoted) | none | announcement or transition |
| 65 | 37 (50) | (not quoted) | none | definition, notation or set-up |
| 66 | 37-38 (50-51) | (not quoted) | IN, duplicate | dup GKS-03 |
| 67 | 38 (51) | (not quoted) | IN, duplicate | dup GKS-04 |
| 68 | 38 (51) | (not quoted) | IN, duplicate | dup GKS-05 |
| 69 | 38 (51) | (not quoted) | none | program or algorithm |
| 70 | 39-40 (52-53) | (not quoted) | none | proof or derivation |
| 71 | 40 (53) | (not quoted) | none | announcement or transition |
| 72 | 40 (53) | (not quoted) | OUT (b) | class or form no claim kind takes |
| 73 | 40 (53) | (not quoted) | OUT (b) | class or form no claim kind takes |
| 74 | 40-41 (53-54) | (not quoted) | none | proof or derivation |
| 75 | 41 (54) | (not quoted) | IN, duplicate | dup GKS-08 |
| 76 | 41 (54) | (not quoted) | none | proof or derivation |
| 77 | 42 (55) | (not quoted) | IN, duplicate | dup GKS-08 |
| 78 | 42 (55) | (not quoted) | none | proof or derivation |

Counts: IN 12 (rows, duplicates included), OUT (a) 25, OUT (b) 3.

### GKS11 Chapter 5, Bounds and Barriers for SSP Runge-Kutta Methods (printed pp. 63-76, PDF 76-89)

| # | Printed p. (PDF p.) | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 63 (76) | (not quoted) | none | announcement or transition |
| 2 | 63 (76) | (not quoted) | OUT (a) | property no claim kind states |
| 3 | 63 (76) | (not quoted) | OUT (b) | bound or condition not stated |
| 4 | 63 (76) | (not quoted) | none | definition, notation or set-up |
| 5 | 63 (76) | (not quoted) | OUT (b) | scheme or method not given |
| 6 | 63 (76) | (not quoted) | none | definition, notation or set-up |
| 7 | 63 (76) | (not quoted) | IN, duplicate | dup GKS-14 |
| 8 | 63-64 (76-77) | (not quoted) | OUT (a) | order of accuracy |
| 9 | 64 (77) | (not quoted) | none | announcement or transition |
| 10 | 64 (77) | (not quoted) | OUT (a) | order of accuracy |
| 11 | 64 (77) | (not quoted) | none | definition, notation or set-up |
| 12 | 64 (77) | (not quoted) | OUT (a) | convergence |
| 13 | 64 (77) | (not quoted) | OUT (a) | convergence |
| 14 | 65 (78) | (not quoted) | none | announcement or transition |
| 15 | 65 (78) | (not quoted) | OUT (a) | order of accuracy |
| 16 | 65 (78) | (not quoted) | none | proof or derivation |
| 17 | 65 (78) | "Observation 5.2. [62] Any Runge-Kutta method with positive SSP coefficient, C > 0, has non-negative coefficients and weights: A >= 0, b >= 0." | IN | claim GKS-14 |
| 18 | 65 (78) | (not quoted) | OUT (b) | bound or condition not stated |
| 19 | 65 (78) | (not quoted) | none | proof or derivation |
| 20 | 66 (79) | (not quoted) | OUT (a) | order of accuracy |
| 21 | 66 (79) | (not quoted) | none | proof or derivation |
| 22 | 66 (79) | (not quoted) | OUT (a) | order of accuracy |
| 23 | 66 (79) | (not quoted) | none | proof or derivation |
| 24 | 66 (79) | (not quoted) | none | announcement or transition |
| 25 | 66 (79) | (not quoted) | OUT (a) | order of accuracy |
| 26 | 66 (79) | (not quoted) | OUT (a) | order of accuracy |
| 27 | 66 (79) | (not quoted) | OUT (a) | order of accuracy |
| 28 | 66-67 (79-80) | (not quoted) | none | proof or derivation |
| 29 | 67 (80) | (not quoted) | none | announcement or transition |
| 30 | 67 (80) | (not quoted) | OUT (a) | implicit or multistep methods |
| 31 | 67 (80) | (not quoted) | none | proof or derivation |
| 32 | 67 (80) | (not quoted) | none | announcement or transition |
| 33 | 68 (81) | (not quoted) | none | definition, notation or set-up |
| 34 | 68 (81) | (not quoted) | none | definition, notation or set-up |
| 35 | 68 (81) | (not quoted) | OUT (a) | implicit or multistep methods |
| 36 | 68 (81) | (not quoted) | OUT (a) | storage, cost or implementation |
| 37 | 68 (81) | (not quoted) | OUT (a) | storage, cost or implementation |
| 38 | 68 (81) | (not quoted) | OUT (a) | storage, cost or implementation |
| 39 | 68 (81) | (not quoted) | OUT (a) | storage, cost or implementation |
| 40 | 68 (81) | (not quoted) | OUT (a) | storage, cost or implementation |
| 41 | 68 (81) | (not quoted) | none | bibliographic or historical |
| 42 | 68 (81) | (not quoted) | OUT (a) | order of accuracy |
| 43 | 68-69 (81-82) | (not quoted) | none | proof or derivation |
| 44 | 69 (82) | (not quoted) | none | announcement or transition |
| 45 | 69 (82) | (not quoted) | OUT (a) | implicit or multistep methods |
| 46 | 69 (82) | (not quoted) | OUT (a) | implicit or multistep methods |
| 47 | 69 (82) | (not quoted) | OUT (a) | implicit or multistep methods |
| 48 | 69 (82) | (not quoted) | OUT (a) | implicit or multistep methods |
| 49 | 69 (82) | (not quoted) | OUT (a) | implicit or multistep methods |
| 50 | 69 (82) | (not quoted) | none | definition, notation or set-up |
| 51 | 69 (82) | (not quoted) | OUT (a) | motivation, remark or summary |
| 52 | 69 (82) | (not quoted) | OUT (a) | implicit or multistep methods |
| 53 | 69 (82) | (not quoted) | none | announcement or transition |
| 54 | 69 (82) | (not quoted) | IN, duplicate | dup GKS-15 |
| 55 | 69 (82) | (not quoted) | none | announcement or transition |
| 56 | 70 (83) | (not quoted) | none | figure or table |
| 57 | 70 (83) | (not quoted) | OUT (a) | implicit or multistep methods |
| 58 | 70 (83) | (not quoted) | none | definition, notation or set-up |
| 59 | 70 (83) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 60 | 70 (83) | (not quoted) | OUT (a) | threshold factor (linear SSP) |
| 61 | 70 (83) | (not quoted) | OUT (a) | threshold factor (linear SSP) |
| 62 | 71 (84) | (not quoted) | none | announcement or transition |
| 63 | 71 (84) | (not quoted) | OUT (a) | implicit or multistep methods |
| 64 | 71 (84) | (not quoted) | OUT (a) | threshold factor (linear SSP) |
| 65 | 71 (84) | (not quoted) | OUT (a) | threshold factor (linear SSP) |
| 66 | 71 (84) | (not quoted) | OUT (a) | bibliographic or historical |
| 67 | 71 (84) | (not quoted) | OUT (a) | threshold factor (linear SSP) |
| 68 | 71 (84) | (not quoted) | OUT (b) | class defined by order conditions |
| 69 | 71 (84) | (not quoted) | OUT (a) | threshold factor (linear SSP) |
| 70 | 71 (84) | (not quoted) | OUT (a) | threshold factor (linear SSP) |
| 71 | 71 (84) | (not quoted) | OUT (a) | threshold factor (linear SSP) |
| 72 | 71-72 (84-85) | (not quoted) | none | proof or derivation |
| 73 | 72 (85) | (not quoted) | OUT (a) | threshold factor (linear SSP) |
| 74 | 72 (85) | (not quoted) | OUT (a) | threshold factor (linear SSP) |
| 75 | 72 (85) | (not quoted) | none | definition, notation or set-up |
| 76 | 72 (85) | (not quoted) | OUT (a) | threshold factor (linear SSP) |
| 77 | 72-73 (85-86) | (not quoted) | none | proof or derivation |
| 78 | 73 (86) | "Since the SSP coefficient C is no larger than the threshold factor R, this implies that the SSP coefficient of any explicit Runge-Kutta or multistep methods, (or even any multistep multi-stage method) is at most equal to its number of stages." | IN | claim GKS-15 |
| 79 | 74 (87) | (not quoted) | OUT (a) | implicit or multistep methods |
| 80 | 74 (87) | (not quoted) | OUT (a) | property no claim kind states |
| 81 | 74 (87) | (not quoted) | none | motivation or remark |
| 82 | 74 (87) | (not quoted) | OUT (a) | implicit or multistep methods |
| 83 | 74 (87) | (not quoted) | none | proof or derivation |
| 84 | 74 (87) | (not quoted) | OUT (a) | implicit or multistep methods |
| 85 | 74 (87) | (not quoted) | OUT (b) | class defined by order conditions |
| 86 | 74 (87) | (not quoted) | none | bibliographic or historical |
| 87 | 74 (87) | (not quoted) | OUT (a) | threshold factor (linear SSP) |
| 88 | 74 (87) | (not quoted) | OUT (b) | class defined by order conditions |
| 89 | 75 (88) | (not quoted) | OUT (a) | implicit or multistep methods |
| 90 | 75 (88) | (not quoted) | none | announcement or transition |
| 91 | 75 (88) | (not quoted) | OUT (a) | implicit or multistep methods |
| 92 | 75 (88) | (not quoted) | OUT (a) | implicit or multistep methods |

Counts: IN 4 (rows, duplicates included), OUT (a) 49, OUT (b) 6.

### GKS11 Chapter 6, Low Storage Optimal Explicit SSP Runge-Kutta Methods (printed pp. 77-90, PDF 90-103)

| # | Printed p. (PDF p.) | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 77 (90) | (not quoted) | none | bibliographic or historical |
| 2 | 77 (90) | (not quoted) | OUT (b) | class defined by order conditions |
| 3 | 77 (90) | (not quoted) | OUT (b) | class defined by order conditions |
| 4 | 77 (90) | (not quoted) | none | bibliographic or historical |
| 5 | 77 (90) | (not quoted) | OUT (a) | storage, cost or implementation |
| 6 | 77 (90) | (not quoted) | none | announcement or transition |
| 7 | 77 (90) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 8 | 77 (90) | (not quoted) | none | announcement or transition |
| 9 | 78 (91) | (not quoted) | none | motivation or remark |
| 10 | 78 (91) | (not quoted) | OUT (a) | storage, cost or implementation |
| 11 | 78 (91) | (not quoted) | none | bibliographic or historical |
| 12 | 78 (91) | (not quoted) | OUT (a) | storage, cost or implementation |
| 13 | 78 (91) | (not quoted) | OUT (a) | storage, cost or implementation |
| 14 | 78 (91) | (not quoted) | OUT (a) | storage, cost or implementation |
| 15 | 78 (91) | (not quoted) | OUT (a) | storage, cost or implementation |
| 16 | 78 (91) | (not quoted) | OUT (a) | storage, cost or implementation |
| 17 | 78 (91) | (not quoted) | none | announcement or transition |
| 18 | 78 (91) | (not quoted) | OUT (a) | storage, cost or implementation |
| 19 | 78 (91) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 20 | 78-79 (91-92) | (not quoted) | none | definition, notation or set-up |
| 21 | 79 (92) | (not quoted) | OUT (a) | storage, cost or implementation |
| 22 | 79 (92) | (not quoted) | OUT (a) | storage, cost or implementation |
| 23 | 79 (92) | (not quoted) | OUT (a) | storage, cost or implementation |
| 24 | 79 (92) | (not quoted) | none | program or algorithm |
| 25 | 79 (92) | (not quoted) | OUT (a) | storage, cost or implementation |
| 26 | 80 (93) | (not quoted) | none | definition, notation or set-up |
| 27 | 80 (93) | (not quoted) | OUT (a) | storage, cost or implementation |
| 28 | 80 (93) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 29 | 80 (93) | (not quoted) | none | definition, notation or set-up |
| 30 | 80 (93) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 31 | 80 (93) | (not quoted) | none | program or algorithm |
| 32 | 80 (93) | (not quoted) | OUT (a) | storage, cost or implementation |
| 33 | 80 (93) | (not quoted) | OUT (a) | storage, cost or implementation |
| 34 | 80 (93) | (not quoted) | none | definition, notation or set-up |
| 35 | 81 (94) | (not quoted) | none | bibliographic or historical |
| 36 | 81 (94) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 37 | 81 (94) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 38 | 81 (94) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 39 | 81 (94) | (not quoted) | none | definition, notation or set-up |
| 40 | 81 (94) | (not quoted) | OUT (a) | storage, cost or implementation |
| 41 | 81 (94) | (not quoted) | none | definition, notation or set-up |
| 42 | 81 (94) | (not quoted) | OUT (a) | storage, cost or implementation |
| 43 | 81 (94) | (not quoted) | OUT (a) | storage, cost or implementation |
| 44 | 81-82 (94-95) | (not quoted) | none | program or algorithm |
| 45 | 82 (95) | (not quoted) | OUT (a) | order of accuracy |
| 46 | 82 (95) | (not quoted) | none | definition, notation or set-up |
| 47 | 82 (95) | (not quoted) | none | definition, notation or set-up |
| 48 | 82 (95) | (not quoted) | OUT (a) | storage, cost or implementation |
| 49 | 82 (95) | (not quoted) | OUT (a) | storage, cost or implementation |
| 50 | 82 (95) | (not quoted) | none | definition, notation or set-up |
| 51 | 82 (95) | (not quoted) | OUT (a) | storage, cost or implementation |
| 52 | 82 (95) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 53 | 83 (96) | (not quoted) | none | program or algorithm |
| 54 | 83 (96) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 55 | 83 (96) | (not quoted) | OUT (a) | storage, cost or implementation |
| 56 | 83 (96) | (not quoted) | none | bibliographic or historical |
| 57 | 83 (96) | (not quoted) | IN, duplicate | dup GKS-15 |
| 58 | 83 (96) | (not quoted) | OUT (a) | storage, cost or implementation |
| 59 | 83 (96) | (not quoted) | OUT (a) | motivation, remark or summary |
| 60 | 83 (96) | (not quoted) | OUT (a) | order of accuracy |
| 61 | 83 (96) | (not quoted) | OUT (b) | class defined by order conditions |
| 62 | 83 (96) | (not quoted) | none | announcement or transition |
| 63 | 83 (96) | (not quoted) | OUT (b) | bound or condition not stated |
| 64 | 83 (96) | (not quoted) | none | bibliographic or historical |
| 65 | 84 (97) | (not quoted) | none | figure or table |
| 66 | 84 (97) | (not quoted) | IN, duplicate | dup GKS-06 |
| 67 | 84 (97) | (not quoted) | IN, duplicate | dup GKS-06 |
| 68 | 84 (97) | Table 6.1 row: "SSPRK(5,4) 0.377 3S" | IN | claim GKS-16 |
| 69 | 84 (97) | (not quoted) | IN, duplicate | dup GKS-17 |
| 70 | 84 (97) | (not quoted) | IN, duplicate | dup GKS-18 |
| 71 | 84 (97) | (not quoted) | IN, duplicate | dup GKS-20 |
| 72 | 84 (97) | (not quoted) | IN, duplicate | dup GKS-11 |
| 73 | 84 (97) | "Low-storage SSPRK(m,2): The m-stage method in this family has SSP coefficient m - 1, hence C_eff = (m-1)/m." | IN | claim GKS-17 |
| 74 | 84 (97) | (not quoted) | none | program or algorithm |
| 75 | 84 (97) | (not quoted) | OUT (a) | storage, cost or implementation |
| 76 | 84 (97) | (not quoted) | OUT (a) | storage, cost or implementation |
| 77 | 84 (97) | (not quoted) | OUT (b) | bound or condition not stated |
| 78 | 85 (98) | (not quoted) | OUT (a) | storage, cost or implementation |
| 79 | 85 (98) | (not quoted) | OUT (a) | storage, cost or implementation |
| 80 | 85 (98) | (not quoted) | IN, duplicate | dup GKS-06 |
| 81 | 85 (98) | (not quoted) | none | program or algorithm |
| 82 | 85 (98) | "The three-stage fourth order method has C = 2 and C_eff = 1/2." | IN | claim GKS-18 |
| 83 | 85 (98) | (not quoted) | none | program or algorithm |
| 84 | 85 (98) | "Since the four-stage method is 50% more efficient and requires the same amount of memory, it seems always preferable to the three-stage method." | IN | claim GKS-19 |
| 85 | 85 (98) | (not quoted) | OUT (b) | class defined by order conditions |
| 86 | 85 (98) | (not quoted) | OUT (b) | bound or condition not stated |
| 87 | 85-86 (98-99) | "Let n > 2 be an integer and let m = n^2. The m-stage method given by alpha_{i,i-1} = { (n-1)/(2n-1) if i = n(n+1)/2; 1 otherwise }, alpha_{n(n+1)/2, (n-1)(n-2)/2} = n/(2n-1), beta_{i,i-1} = alpha_{i,i-1}/(n^2 - n), has an SSP coefficient C = R_{m,1,3} = n^2 - n, and an effective C_eff = 1 - 1/n." | IN | claim GKS-20 |
| 88 | 86 (99) | (not quoted) | none | program or algorithm |
| 89 | 86 (99) | (not quoted) | OUT (b) | class defined by order conditions |
| 90 | 86 (99) | (not quoted) | OUT (a) | threshold factor (linear SSP) |
| 91 | 86 (99) | (not quoted) | OUT (b) | bound or condition not stated |
| 92 | 86 (99) | (not quoted) | OUT (a) | storage, cost or implementation |
| 93 | 86 (99) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 94 | 86 (99) | (not quoted) | OUT (a) | storage, cost or implementation |
| 95 | 86 (99) | (not quoted) | none | program or algorithm |
| 96 | 87 (100) | (not quoted) | OUT (b) | class defined by order conditions |
| 97 | 87 (100) | (not quoted) | OUT (a) | storage, cost or implementation |
| 98 | 87 (100) | (not quoted) | none | bibliographic or historical |
| 99 | 87 (100) | (not quoted) | OUT (b) | scheme or method not given |
| 100 | 87 (100) | (not quoted) | IN, duplicate | dup GKS-11 |
| 101 | 87 (100) | (not quoted) | OUT (a) | storage, cost or implementation |
| 102 | 87 (100) | (not quoted) | none | program or algorithm |
| 103 | 88 (101) | (not quoted) | OUT (a) | storage, cost or implementation |
| 104 | 88 (101) | (not quoted) | OUT (a) | storage, cost or implementation |
| 105 | 88 (101) | (not quoted) | OUT (a) | motivation, remark or summary |
| 106 | 88 (101) | (not quoted) | OUT (b) | scheme or method not given |
| 107 | 88 (101) | (not quoted) | OUT (b) | bound or condition not stated |
| 108 | 88 (101) | (not quoted) | none | announcement or transition |
| 109 | 88 (101) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 110 | 88 (101) | (not quoted) | OUT (a) | order of accuracy |
| 111 | 88 (101) | (not quoted) | OUT (a) | storage, cost or implementation |
| 112 | 88-89 (101-102) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 113 | 89 (102) | (not quoted) | OUT (a) | order of accuracy |
| 114 | 89 (102) | (not quoted) | OUT (a) | storage, cost or implementation |

Counts: IN 14 (rows, duplicates included), OUT (a) 54, OUT (b) 13.

### GKS09 Section 1.3, The Shu-Osher formulation (pp. 11-14)

| # | Printed p. (PDF p.) | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 11 (11) | (not quoted) | none | definition, notation or set-up |
| 2 | 12 (12) | (not quoted) | OUT (a) | motivation, remark or summary |
| 3 | 12 (12) | (not quoted) | none | definition, notation or set-up |
| 4 | 12 (12) | (not quoted) | OUT (a) | no specific scheme or method |
| 5 | 12 (12) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 6 | 12 (12) | (not quoted) | none | announcement or transition |
| 7 | 12 (12) | (not quoted) | IN, duplicate | dup GKS-02 |
| 8 | 12 (12) | (not quoted) | none | proof or derivation |
| 9 | 13 (13) | (not quoted) | none | announcement or transition |
| 10 | 13 (13) | (not quoted) | OUT (a) | motivation, remark or summary |
| 11 | 13 (13) | (not quoted) | none | definition, notation or set-up |
| 12 | 13 (13) | (not quoted) | OUT (a) | implicit or multistep methods |
| 13 | 13 (13) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 14 | 13 (13) | (not quoted) | OUT (a) | motivation, remark or summary |
| 15 | 13 (13) | (not quoted) | none | definition, notation or set-up |
| 16 | 13 (13) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 17 | 13 (13) | (not quoted) | none | definition, notation or set-up |
| 18 | 13 (13) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 19 | 13-14 (13-14) | (not quoted) | none | definition, notation or set-up |
| 20 | 14 (14) | (not quoted) | OUT (a) | identity, rewriting or a name |

Counts: IN 1 (rows, duplicates included), OUT (a) 10, OUT (b) 0.

### GKS09 Section 2, Bounds on the SSP coefficient, introduction (p. 18)

| # | Printed p. (PDF p.) | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 18 (18) | (not quoted) | OUT (a) | no specific scheme or method |
| 2 | 18 (18) | (not quoted) | OUT (a) | motivation, remark or summary |
| 3 | 18 (18) | (not quoted) | OUT (a) | motivation, remark or summary |
| 4 | 18 (18) | (not quoted) | none | announcement or transition |

Counts: IN 0 (rows, duplicates included), OUT (a) 3, OUT (b) 0.

### GKS09 Section 2.1, Runge-Kutta Methods (pp. 18-19)

| # | Printed p. (PDF p.) | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 18 (18) | (not quoted) | none | definition, notation or set-up |
| 2 | 19 (19) | (not quoted) | OUT (a) | threshold factor (linear SSP) |
| 3 | 19 (19) | (not quoted) | OUT (a) | motivation, remark or summary |
| 4 | 19 (19) | (not quoted) | OUT (a) | threshold factor (linear SSP) |
| 5 | 19 (19) | (not quoted) | OUT (b) | scheme or method not given |
| 6 | 19 (19) | (not quoted) | OUT (a) | motivation, remark or summary |
| 7 | 19 (19) | (not quoted) | OUT (a) | order of accuracy |
| 8 | 19 (19) | (not quoted) | OUT (a) | order of accuracy |
| 9 | 19 (19) | (not quoted) | OUT (a) | convergence |
| 10 | 19 (19) | (not quoted) | OUT (a) | order of accuracy |
| 11 | 19 (19) | (not quoted) | OUT (a) | order of accuracy |
| 12 | 19 (19) | (not quoted) | OUT (a) | order of accuracy |
| 13 | 19 (19) | (not quoted) | OUT (a) | order of accuracy |
| 14 | 19 (19) | (not quoted) | OUT (a) | order of accuracy |
| 15 | 19 (19) | (not quoted) | OUT (a) | order of accuracy |
| 16 | 19 (19) | (not quoted) | OUT (a) | implicit or multistep methods |
| 17 | 19 (19) | (not quoted) | OUT (a) | implicit or multistep methods |

Counts: IN 0 (rows, duplicates included), OUT (a) 15, OUT (b) 1.

### GKS09 Section 3, Optimal SSP Runge-Kutta Methods, introduction (p. 22)

| # | Printed p. (PDF p.) | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 22 (22) | (not quoted) | none | announcement or transition |
| 2 | 22 (22) | (not quoted) | OUT (a) | storage, cost or implementation |
| 3 | 22 (22) | (not quoted) | none | announcement or transition |

Counts: IN 0 (rows, duplicates included), OUT (a) 1, OUT (b) 0.

### GKS09 Section 3.1, Optimal explicit SSP Runge-Kutta methods (pp. 22-23)

| # | Printed p. (PDF p.) | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 22 (22) | (not quoted) | none | announcement or transition |
| 2 | 22 (22) | (not quoted) | OUT (a) | order of accuracy |
| 3 | 22 (22) | (not quoted) | none | announcement or transition |
| 4 | 22 (22) | (not quoted) | OUT (a) | bibliographic or historical |
| 5 | 22 (22) | (not quoted) | OUT (b) | class defined by order conditions |
| 6 | 22 (22) | (not quoted) | none | definition, notation or set-up |
| 7 | 22 (22) | (not quoted) | IN, duplicate | dup GKS-06 |
| 8 | 22 (22) | (not quoted) | none | definition, notation or set-up |
| 9 | 22 (22) | (not quoted) | IN, duplicate | dup GKS-06 |
| 10 | 22-23 (22-23) | (not quoted) | OUT (b) | class defined by order conditions |
| 11 | 23 (23) | (not quoted) | IN, duplicate | dup GKS-07 |
| 12 | 23 (23) | (not quoted) | OUT (b) | class defined by order conditions |
| 13 | 23 (23) | (not quoted) | OUT (a) | bibliographic or historical |
| 14 | 23 (23) | (not quoted) | none | definition, notation or set-up |
| 15 | 23 (23) | (not quoted) | IN, duplicate | dup GKS-09 |

Counts: IN 4 (rows, duplicates included), OUT (a) 3, OUT (b) 3.

### GKS09 Section 3.1, Tables 3.3 and 3.4 (p. 27)

| # | Printed p. (PDF p.) | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 16 | 27 (27) | (not quoted) | none | figure or table |
| 17 | 27 (27) | (not quoted) | IN, duplicate | dup GKS-17 |
| 18 | 27 (27) | (not quoted) | IN, duplicate | dup GKS-06, GKS-18, GKS-07, GKS-20 |
| 19 | 27 (27) | (not quoted) | OUT (b) | scheme or method not given |
| 20 | 27 (27) | (not quoted) | IN, duplicate | dup GKS-09, GKS-11 |
| 21 | 27 (27) | (not quoted) | OUT (b) | scheme or method not given |
| 22 | 27 (27) | (not quoted) | OUT (a) | threshold factor (linear SSP) |
| 23 | 27 (27) | (not quoted) | OUT (b) | class defined by order conditions |
| 24 | 27 (27) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 25 | 27 (27) | (not quoted) | none | figure or table |
| 26 | 27 (27) | (not quoted) | IN, duplicate | dup GKS-06, GKS-17, GKS-20, GKS-11 |
| 27 | 27 (27) | (not quoted) | IN, duplicate | dup GKS-16 |
| 28 | 27 (27) | (not quoted) | OUT (a) | storage, cost or implementation |

Counts: IN 5 (rows, duplicates included), OUT (a) 3, OUT (b) 3.

### GKS09 Section 3.1.1, Low-storage considerations (pp. 23-26)

| # | Printed p. (PDF p.) | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 23 (23) | (not quoted) | OUT (a) | motivation, remark or summary |
| 2 | 23 (23) | (not quoted) | OUT (a) | storage, cost or implementation |
| 3 | 23 (23) | (not quoted) | OUT (a) | storage, cost or implementation |
| 4 | 23 (23) | (not quoted) | OUT (a) | bibliographic or historical |
| 5 | 23 (23) | (not quoted) | OUT (a) | storage, cost or implementation |
| 6 | 23-24 (23-24) | (not quoted) | none | definition, notation or set-up |
| 7 | 24 (24) | (not quoted) | OUT (a) | storage, cost or implementation |
| 8 | 24 (24) | (not quoted) | OUT (a) | storage, cost or implementation |
| 9 | 24 (24) | (not quoted) | none | definition, notation or set-up |
| 10 | 24 (24) | (not quoted) | OUT (a) | storage, cost or implementation |
| 11 | 24 (24) | (not quoted) | none | definition, notation or set-up |
| 12 | 24 (24) | (not quoted) | OUT (a) | bibliographic or historical |
| 13 | 24 (24) | (not quoted) | OUT (a) | bibliographic or historical |
| 14 | 24 (24) | (not quoted) | OUT (b) | class defined by order conditions |
| 15 | 24 (24) | (not quoted) | none | definition, notation or set-up |
| 16 | 24 (24) | (not quoted) | OUT (a) | storage, cost or implementation |
| 17 | 24 (24) | (not quoted) | none | definition, notation or set-up |
| 18 | 24 (24) | (not quoted) | OUT (a) | storage, cost or implementation |
| 19 | 24 (24) | (not quoted) | OUT (a) | storage, cost or implementation |
| 20 | 24 (24) | (not quoted) | none | definition, notation or set-up |
| 21 | 24 (24) | (not quoted) | OUT (a) | bibliographic or historical |
| 22 | 24 (24) | (not quoted) | OUT (a) | bibliographic or historical |
| 23 | 25 (25) | (not quoted) | IN, duplicate | dup GKS-17 |
| 24 | 25 (25) | (not quoted) | OUT (a) | storage, cost or implementation |
| 25 | 25 (25) | (not quoted) | OUT (a) | storage, cost or implementation |
| 26 | 25 (25) | (not quoted) | OUT (a) | bibliographic or historical |
| 27 | 25 (25) | (not quoted) | OUT (a) | storage, cost or implementation |
| 28 | 25 (25) | (not quoted) | IN, duplicate | dup GKS-19 |
| 29 | 25 (25) | (not quoted) | OUT (a) | storage, cost or implementation |
| 30 | 25 (25) | (not quoted) | none | definition, notation or set-up |
| 31 | 25 (25) | (not quoted) | OUT (a) | storage, cost or implementation |
| 32 | 25 (25) | (not quoted) | OUT (b) | scheme or method not given |
| 33 | 25 (25) | (not quoted) | OUT (b) | scheme or method not given |
| 34 | 25 (25) | (not quoted) | none | definition, notation or set-up |
| 35 | 25 (25) | (not quoted) | IN, duplicate | dup GKS-20 |
| 36 | 25 (25) | (not quoted) | IN, duplicate | dup GKS-20 |
| 37 | 25 (25) | (not quoted) | OUT (a) | property no claim kind states |
| 38 | 25 (25) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 39 | 25 (25) | (not quoted) | OUT (a) | bibliographic or historical |
| 40 | 25 (25) | (not quoted) | none | bibliographic or historical |
| 41 | 25 (25) | (not quoted) | OUT (b) | class defined by order conditions |
| 42 | 25 (25) | (not quoted) | OUT (a) | bibliographic or historical |
| 43 | 25 (25) | (not quoted) | OUT (b) | scheme or method not given |
| 44 | 25 (25) | (not quoted) | OUT (b) | scheme or method not given |
| 45 | 25-26 (25-26) | (not quoted) | IN, duplicate | dup GKS-11 |
| 46 | 26 (26) | (not quoted) | OUT (a) | property no claim kind states |
| 47 | 26 (26) | (not quoted) | none | definition, notation or set-up |
| 48 | 26 (26) | (not quoted) | OUT (b) | scheme or method not given |
| 49 | 26 (26) | (not quoted) | none | bibliographic or historical |
| 50 | 26 (26) | (not quoted) | OUT (a) | motivation, remark or summary |
| 51 | 26 (26) | (not quoted) | none | definition, notation or set-up |
| 52 | 26 (26) | (not quoted) | OUT (a) | property no claim kind states |

Counts: IN 5 (rows, duplicates included), OUT (a) 28, OUT (b) 7.

### GST01 Section 2, Explicit SSP Methods (journal pp. 90-93, PDF 2-5)

| # | Printed p. (PDF p.) | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 90 (2) | (not quoted) | none | bibliographic or historical |
| 2 | 90-91 (2-3) | (not quoted) | none | definition, notation or set-up |
| 3 | 91 (3) | (not quoted) | none | motivation or remark |
| 4 | 91 (3) | (not quoted) | OUT (a) | report of computations |
| 5 | 91 (3) | (not quoted) | none | definition, notation or set-up |
| 6 | 91 (3) | (not quoted) | OUT (b) | scheme or method not given |
| 7 | 91 (3) | (not quoted) | none | announcement or transition |
| 8 | 91 (3) | (not quoted) | OUT (a) | report of computations |
| 9 | 92 (4) | (not quoted) | OUT (a) | motivation, remark or summary |
| 10 | 92 (4) | (not quoted) | OUT (a) | storage, cost or implementation |
| 11 | 92 (4) | (not quoted) | OUT (b) | bound or condition not stated |
| 12 | 92 (4) | (not quoted) | OUT (b) | same reason as row 11 |
| 13 | 92 (4) | (not quoted) | OUT (b) | same reason as row 11 |
| 14 | 92 (4) | (not quoted) | none | definition, notation or set-up |
| 15 | 92 (4) | (not quoted) | none | bibliographic or historical |
| 16 | 92 (4) | (not quoted) | OUT (a) | systems or several dimensions |
| 17 | 92 (4) | (not quoted) | none | bibliographic or historical |
| 18 | 92 (4) | (not quoted) | OUT (b) | scheme or method not given |
| 19 | 92 (4) | (not quoted) | none | bibliographic or historical |
| 20 | 92 (4) | (not quoted) | none | motivation or remark |
| 21 | 92 (4) | (not quoted) | OUT (a) | property no claim kind states |
| 22 | 92 (4) | (not quoted) | OUT (a) | property no claim kind states |
| 23 | 92 (4) | (not quoted) | OUT (a) | motivation, remark or summary |
| 24 | 92 (4) | (not quoted) | none | definition, notation or set-up |
| 25 | 92 (4) | (not quoted) | none | proof or derivation |
| 26 | 92 (4) | (not quoted) | IN, duplicate | dup GKS-02 |
| 27 | 93 (5) | (not quoted) | OUT (a) | downwind operators |
| 28 | 93 (5) | (not quoted) | none | definition, notation or set-up |
| 29 | 93 (5) | (not quoted) | OUT (a) | downwind operators |
| 30 | 93 (5) | (not quoted) | OUT (a) | downwind operators |
| 31 | 93 (5) | (not quoted) | OUT (a) | storage, cost or implementation |
| 32 | 93 (5) | (not quoted) | none | announcement or transition |
| 33 | 93 (5) | (not quoted) | OUT (a) | downwind operators |
| 34 | 93 (5) | (not quoted) | OUT (a) | storage, cost or implementation |
| 35 | 93 (5) | (not quoted) | none | motivation or remark |
| 36 | 93 (5) | (not quoted) | OUT (b) | class defined by order conditions |
| 37 | 93 (5) | (not quoted) | none | definition, notation or set-up |
| 38 | 93 (5) | (not quoted) | OUT (a) | implicit or multistep methods |
| 39 | 93 (5) | (not quoted) | OUT (a) | implicit or multistep methods |

Counts: IN 1 (rows, duplicates included), OUT (a) 16, OUT (b) 6.

### GST01 Section 4, Nonlinear SSP Runge-Kutta Methods (journal pp. 100-103, PDF 12-15)

| # | Printed p. (PDF p.) | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 100 (12) | (not quoted) | none | announcement or transition |
| 2 | 100 (12) | (not quoted) | OUT (b) | class defined by order conditions |
| 3 | 100 (12) | (not quoted) | OUT (b) | class defined by order conditions |
| 4 | 100 (12) | (not quoted) | none | motivation or remark |
| 5 | 100 (12) | (not quoted) | none | announcement or transition |
| 6a | 100 (12) | (not quoted) | IN, duplicate | dup GKS-06 |
| 6b | 100 (12) | (not quoted) | IN, duplicate | dup GKS-06 |
| 7 | 101 (13) | (not quoted) | OUT (b) | class defined by order conditions |
| 8 | 101 (13) | (not quoted) | OUT (b) | class defined by order conditions |
| 9 | 101 (13) | (not quoted) | none | definition, notation or set-up |
| 10 | 101 (13) | (not quoted) | OUT (a) | downwind operators |
| 11 | 101 (13) | (not quoted) | OUT (a) | storage, cost or implementation |
| 12 | 101 (13) | (not quoted) | OUT (a) | storage, cost or implementation |
| 13 | 101 (13) | (not quoted) | OUT (a) | class defined by order conditions |
| 14 | 101 (13) | (not quoted) | none | motivation or remark |
| 15 | 101 (13) | (not quoted) | OUT (a) | storage, cost or implementation |
| 16 | 101 (13) | (not quoted) | none | announcement or transition |
| 17 | 101 (13) | (not quoted) | OUT (a) | storage, cost or implementation |
| 18 | 101-102 (13-14) | "Following Carpenter and Kennedy [1], the best SSP third-order method found by numerical search in [6] is given by the system [z1..z6, B2, B3, A2, A3 as transcribed in build_1b_ssp.py] with c = 0.924574, resulting in a CFL coefficient c = 0.32 in (2.6)." | IN | claim GST-01 |
| 19 | 102 (14) | "This is of course less optimal than (4.2) in terms of CFL coefficient, but the low-storage form is useful for large-scale calculations." | IN | claim GST-02 |
| 20 | 102 (14) | (not quoted) | none | bibliographic or historical |
| 21 | 102 (14) | (not quoted) | OUT (a) | report of computations |
| 22 | 102 (14) | (not quoted) | OUT (a) | storage, cost or implementation |
| 23 | 102 (14) | (not quoted) | none | definition, notation or set-up |
| 24 | 102 (14) | (not quoted) | OUT (a) | implicit or multistep methods |
| 25 | 102 (14) | (not quoted) | OUT (a) | implicit or multistep methods |
| 26 | 102 (14) | (not quoted) | OUT (a) | order of accuracy |
| 27 | 103 (15) | (not quoted) | OUT (a) | implicit or multistep methods |
| 28 | 103 (15) | (not quoted) | OUT (a) | identity, rewriting or a name |
| 29 | 103 (15) | (not quoted) | OUT (a) | implicit or multistep methods |
| 30 | 103 (15) | (not quoted) | OUT (a) | implicit or multistep methods |
| 31 | 103 (15) | (not quoted) | none | proof or derivation |

Counts: IN 4 (rows, duplicates included), OUT (a) 15, OUT (b) 4.

### KGM11 Section 1, Strong Stability Preserving Methods (pp. 1-4)

| # | Printed p. (PDF p.) | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 1 (1) | (not quoted) | none | bibliographic or historical |
| 2 | 1 (1) | (not quoted) | none | definition, notation or set-up |
| 3 | 1 (1) | (not quoted) | OUT (b) | bound or condition not stated |
| 4 | 1-2 (1-2) | (not quoted) | none | definition, notation or set-up |
| 5 | 2 (2) | (not quoted) | none | definition, notation or set-up |
| 6 | 2 (2) | (not quoted) | OUT (a) | implicit or multistep methods |
| 7 | 2 (2) | (not quoted) | OUT (a) | implicit or multistep methods |
| 8 | 2 (2) | (not quoted) | none | definition, notation or set-up |
| 9 | 2 (2) | (not quoted) | none | proof or derivation |
| 10 | 3 (3) | (not quoted) | none | proof or derivation |
| 11 | 3 (3) | (not quoted) | IN, duplicate | dup GKS-02 |
| 12 | 3 (3) | (not quoted) | none | definition, notation or set-up |
| 13 | 3 (3) | (not quoted) | OUT (a) | implicit or multistep methods |
| 14 | 3 (3) | (not quoted) | OUT (b) | class or form no claim kind takes |
| 15 | 3 (3) | (not quoted) | OUT (b) | class or form no claim kind takes |
| 16 | 3 (3) | (not quoted) | none | motivation or remark |
| 17 | 3 (3) | (not quoted) | OUT (a) | order of accuracy |
| 18 | 3 (3) | (not quoted) | OUT (a) | implicit or multistep methods |
| 19 | 3 (3) | (not quoted) | OUT (a) | storage, cost or implementation |
| 20 | 3 (3) | (not quoted) | OUT (a) | implicit or multistep methods |
| 21 | 3 (3) | (not quoted) | none | motivation or remark |
| 22 | 3 (3) | (not quoted) | OUT (a) | order of accuracy |
| 23 | 3 (3) | (not quoted) | OUT (a) | report of computations |
| 24 | 3 (3) | (not quoted) | none | motivation or remark |
| 25 | 3 (3) | (not quoted) | OUT (a) | implicit or multistep methods |
| 26 | 3 (3) | (not quoted) | none | bibliographic or historical |
| 27 | 3 (3) | (not quoted) | OUT (a) | implicit or multistep methods |
| 28 | 3 (3) | (not quoted) | OUT (a) | implicit or multistep methods |
| 29 | 3 (3) | (not quoted) | none | announcement or transition |
| 30 | 3-4 (3-4) | (not quoted) | OUT (a) | implicit or multistep methods |
| 31 | 4 (4) | (not quoted) | OUT (a) | implicit or multistep methods |
| 32 | 4 (4) | (not quoted) | OUT (a) | implicit or multistep methods |
| 33 | 4 (4) | (not quoted) | none | announcement or transition |
| 34 | 4 (4) | (not quoted) | OUT (a) | implicit or multistep methods |
| 35 | 4 (4) | (not quoted) | none | announcement or transition |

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
  sentence is a candidate. The one sentence about methods (p. 6) is an order barrier: OUT (a).

## 3. Read but not selected (outside the chosen sections)

The readers saw more than the chosen sections, so the section choice was fixed (2026-12-12T18:44:38Z, from tables of
contents and first pages only) before the content, but the readers' later passes were not blind to the rest:

- GKS09: all 47 pages were read for the heading list. Outside the chosen sections, sentences rules (a) and (b) would
  likely admit (no readings written; locations only): p. 7, Section 1.2, one sentence on the Butcher array (1.13);
  p. 35, Section 4.2, one sentence (a duplicate of GKS-06); p. 37, Section 5, one sentence (an identity of two
  methods, OUT (a)). Section 1.4.2 (contractivity of multistage methods for nonlinear problems) was not chosen
  because its heading names neither explicit SSP Runge-Kutta methods nor the SSP coefficient; this is the heading call
  the reader was least sure of.
- GST01: the headings of Sections 1, 3, 5, 6, 7 were read; the reader did not classify their sentences.
- KGM11: PDF pages 1-22 were opened for the heading list; outside Section 1 everything is about two-step Runge-Kutta
  methods (no kind).
- GKS11: the readers opened printed pp. 15-16 and 23-24 (inside the chosen chapters) to copy coefficients for
  Table 6.1's methods. Chapters 1, 4, 7-11 were not read beyond the table of contents.
