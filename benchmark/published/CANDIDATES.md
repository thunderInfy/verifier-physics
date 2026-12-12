# Published claims, stage 1: every sentence considered

Companion to [PREREG.md](PREREG.md). The selection rule (PREREG.md, section 1) is applied to every sentence of the
three chosen sections. **IN** sentences are claims of [claims.json](claims.json), with the claim id. **OUT**
sentences fail rule (a) (no claim kind states the property, or it is not a property of a specific scheme or
method or of a class given by stated conditions) or rule (b) (a spec would need something the source does not
state). Sentences that assert nothing (definitions, notation, set-up, announcements, proof steps of a statement
listed here) are grouped per paragraph and marked **none**.

**Quotes (trimmed at 2026-12-12T21:14:13Z; [CORRECTIONS.md](CORRECTIONS.md)).** Only the run set is quoted: an IN
row (a claim of claims.json) keeps its one sentence, verbatim up to formula typesetting (formulas in plain text),
with its page. Every other row keeps its number, page, verdict and a reason category; its Sentence cell reads
"(not quoted)", and no other sentence is quoted or paraphrased. Rows, verdicts, claim ids and counts are unchanged.
The reason categories were assigned at the trim from the reasons written when the rows were collected. The sha256
of CANDIDATES.md in [SHA256SUMS](SHA256SUMS) is that of the untrimmed file (with a quote or paraphrase and the full
reason on every row), which we keep privately; the trimmed file's sha256 is in [SHA256SUMS_TRIM](SHA256SUMS_TRIM).

Counts (table rows; a row may hold two sentences that make one assertion): **22 IN** (13 + 6 + 3) and **49 OUT**
(18 + 18 + 13); the rows marked none are not counted. Two IN entries (MFA-01, MFA-06) were collected with a leading
clause for context; the clause is its own OUT row. Parts of IN sentences that no kind states (the "only if"
of Theorem 4.5, "reduces to the Roe scheme", "Lipschitz continuous", "optimal") are not extra rows; claims.json
lists each under `not_covered`.

## 1. Mishra, Fjordholm, Abgrall, lecture notes, Section 4.4 (printed pp. 48-50)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 48 | (not quoted) | OUT (a) | report of computations |
| 2 | 48 | "However, the Roe scheme (4.23) may not converge to the entropy solution in some cases." | IN | MFA-03 |
| 3 | 48 | (not quoted) | OUT (a) | no specific scheme or method |
| 4 | 48 | (not quoted) | none | definition, notation or set-up |
| 5 | 48 | (not quoted) | OUT (a) | identity, rewriting or a name |
| 6 | 48 | "As shown before, it ends up being unconditionally unstable, even for linear equations." | IN | MFA-01 |
| 7 | 48 | (not quoted) | none | definition, notation or set-up |
| 8 | 48 | (not quoted) | OUT (a) | identity, rewriting or a name |
| 9 | 48 | "However, with initial data (4.18), the scheme (4.38) reduces to the Roe scheme and provides an incorrect approximation." | IN | MFA-02 (the "reduces to" part is not a kind; see claims.json) |
| 10 | 48 | (not quoted) | OUT (a) | motivation, remark or summary |
| 11 | 48 | (not quoted) | OUT (a) | motivation, remark or summary |
| 12 | 48 | (not quoted) | none | announcement or transition |
| 13 | 48 | (not quoted) | none | definition, notation or set-up |
| 14 | 48 | (not quoted) | OUT (a) | property no claim kind states |
| 15 | 48 | (not quoted) | none | announcement or transition |
| 16 | 48 | (not quoted) | none | definition, notation or set-up |
| 17 | 48 | (not quoted) | OUT (a) | motivation, remark or summary |
| 18 | 48 | Theorem 4.5 | IN | MFA-04 (the "if" direction only is a kind) |
| 19 | 49 | (not quoted) | none | proof or derivation |
| 20 | 49 | (not quoted) | OUT (a) | motivation, remark or summary |
| 21 | 49 | (not quoted) | none | definition, notation or set-up |
| 22 | 49 | "It is straightforward to check that all the two-point numerical flux functions presented so far are consistent." | IN | MFA-05 |
| 23 | 49 | (not quoted) | OUT (a) | motivation, remark or summary |
| 24 | 49 | "Conservation and consistency are shared by all the schemes discussed until now." | IN | MFA-08 |
| 25 | 49 | (not quoted) | OUT (a) | no specific scheme or method |
| 26 | 49 | "for instance, the central scheme (4.37) is both consistent and conservative, but fails to be stable." | IN | MFA-06 |
| 27 | 49 | "Similarly, the Roe scheme (4.23) is consistent and conservative, but does not converge to the entropy solution in certain numerical experiments." | IN | MFA-07 |
| 28 | 49 | (not quoted) | none | no assertion |
| 29 | 50 | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 30 | 50 | (not quoted) | none | definition, notation or set-up |
| 31 | 50 | (not quoted) | OUT (a) | property no claim kind states |
| 32 | 50 | (not quoted) | none | proof or derivation |
| 33 | 50 | (not quoted) | (lead-in) | lead-in of MFA-09 to MFA-12 |
| 34 | 50 | (not quoted) | OUT (a) | property no claim kind states |
| 35 | 50 | (not quoted) | OUT (a) | identity, rewriting or a name |
| 36 | 50 | "The condition (4.45) then follows from the CFL condition (4.10)." | IN | MFA-09 |
| 37 | 50 | "The Rusanov scheme (4.32) is monotone." / "The proof follows as above." | IN | MFA-10 |
| 38 | 50 | (not quoted) | OUT (a) | property no claim kind states |
| 39 | 50 | (not quoted) | OUT (a) | identity, rewriting or a name |
| 40 | 50 | "Furthermore, the CFL condition (4.45) is a consequence of (4.10)." / "Hence, the Engquist-Osher scheme is monotone." | IN | MFA-11 |
| 41 | 50 | "The Godunov scheme (4.15) has a Lipschitz continuous flux function and is monotone." | IN | MFA-12 (the Lipschitz part: OUT (a), no kind) |
| 42 | 50 | (not quoted) | none | proof or derivation |
| 43 | 50 | "On the other hand, it is easy to check that the central flux (4.37), the one-sided flux (4.38) and the Roe flux (4.23) are not monotone." | IN | MFA-13 |
| 44 | 50 | (not quoted) | OUT (a) | motivation, remark or summary |

Section 1: IN 13 (rows 2, 6, 9, 18, 22, 24, 26, 27, 36, 37, 40, 41, 43); OUT 18 (rows 1, 3, 5, 8, 10, 11, 14, 17, 20,
23, 25, 29, 31, 34, 35, 38, 39, 44).

## 2. Gottlieb and Shu 1998, Sections 2 and 3 (journal pp. 75-79)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 75 | (not quoted) | none | announcement or transition |
| 2 | 75-76 | (not quoted) | none | definition, notation or set-up |
| 3 | 76 | (not quoted) | OUT (b) | class or form no claim kind takes |
| 4 | 76 | (not quoted) | none | definition, notation or set-up |
| 5 | 76 | "It is easy to prove, by using Harten's Lemma [4], that the Euler forward time discretization with this second order MUSCL spatial operator is TVD under the CFL condition (1.6): [...] (2.3)" | IN | GS-01 |
| 6 | 76 | (not quoted) | none | definition, notation or set-up |
| 7 | 76 | "The TVD second order Runge-Kutta method we consider is the one given in [12]:" (2.4) | IN | GS-02 |
| 8 | 76 | (not quoted) | IN, merged | merged into GS-03 |
| 9 | 76 | (not quoted) | OUT (a) | order of accuracy |
| 10 | 76 | "The second one (2.5) is however clearly non-TVD, since it has negative betas in both stages (i.e. it partially simulates backward in time with wrong upwinding)." | IN | GS-03 |
| 11 | 76 | (not quoted) | OUT (a) | identity, rewriting or a name |
| 12 | 76 | (not quoted) | OUT (a) | report of computations |
| 13 | 76 | (not quoted) | OUT (a) | report of computations |
| 14 | 76 | (not quoted) | OUT (a) | report of computations |
| 15 | 76-77 | (not quoted) | OUT (a) | report of computations |
| 16 | 77 | (not quoted) | OUT (a) | report of computations |
| 17 | 77 | (not quoted) | OUT (a) | no claim kind |
| 18 | 77 | "On the other hand, the TVD Runge-Kutta method guarantees that each middle stage solution is also TVD." | IN | GS-04 |
| 19 | 77 | (not quoted) | OUT (a) | motivation, remark or summary |
| 20 | 78 | (not quoted) | none | announcement or transition |
| 21 | 78 | (not quoted) | OUT (b) | class defined by order conditions |
| 22 | 78 | Proposition 3.1 | IN | GS-05 (the "optimal" part: OUT (b), as 21) |
| 23 | 78 | (not quoted) | none | proof or derivation |
| 24 | 78 | (not quoted) | OUT (b) | class defined by order conditions |
| 25 | 78 | "We can similarly prove the following proposition:" Proposition 3.2 | IN | GS-06 (the "optimal" part: OUT (b)) |
| 26 | 78 | (not quoted) | none | proof or derivation |
| 27 | 78 | (not quoted) | OUT (b) | class defined by order conditions |
| 28 | 78 | (not quoted) | OUT (b) | announcement of row 29 |
| 29 | 79 | (not quoted) | OUT (b) | class defined by order conditions |
| 30 | 79 | (not quoted) | none | program or algorithm |
| 31 | 79 | (not quoted) | OUT (b) | class or form no claim kind takes |
| 32 | 79 | (not quoted) | none | no assertion |
| 33 | 79 | (not quoted) | OUT (b) | same reason as row 31 |
| 34 | 79 | (not quoted) | OUT (a) | motivation, remark or summary |

Section 2: IN 6 (rows 5, 7, 10 with 8 merged, 18, 22, 25); OUT 18 (rows 3, 9, 11, 12, 13, 14, 15, 16, 17, 19, 21, 24,
27, 28, 29, 31, 33, 34).

## 3. Tadmor 1984, Section 2 (journal pp. 370-372)

| # | Page | Sentence | Verdict | Reason |
|---|---|---|---|---|
| 1 | 370 | (not quoted) | none | definition, notation or set-up |
| 2 | 370 | (not quoted) | none | definition, notation or set-up |
| 3 | 370 | (not quoted) | OUT (a) | identity, rewriting or a name |
| 4 | 370 | (not quoted) | none | definition, notation or set-up |
| 5 | 370 | (not quoted) | OUT (a) | identity, rewriting or a name |
| 6 | 371 | (not quoted) | OUT (a) | identity, rewriting or a name |
| 7 | 371 | (not quoted) | none | announcement or transition |
| 8 | 371 | (not quoted) | OUT (a) | identity, rewriting or a name |
| 9 | 371 | (not quoted) | OUT (a) | motivation, remark or summary |
| 10 | 371 | (not quoted) | none | definition, notation or set-up |
| 11 | 371 | Lemma 2.1 | IN | T84-01 |
| 12 | 371 | (not quoted) | none | proof or derivation |
| 13 | 371 | (not quoted) | OUT (a) | convergence |
| 14 | 371 | (not quoted) | OUT (a) | property of the PDE or its exact solution |
| 15 | 371 | (not quoted) | OUT (a) | no specific scheme or method |
| 16 | 371 | "it is well known, for example, that the 3-point Courant-Isaacson-Rees scheme where Q_{v+1/2} = lambda \|Delta f/Delta v\|, may admit limit weak solutions violating the physically relevant entropy condition, e.g., [5], [12];" | IN | T84-02 |
| 17 | 371 | (not quoted) | OUT (a) | no specific scheme or method |
| 18 | 371 | (not quoted) | none | announcement or transition |
| 19 | 371-372 | (not quoted) | OUT (a) | identity, rewriting or a name |
| 20 | 372 | (not quoted) | OUT (a) | bibliographic or historical |
| 21 | 372 | (not quoted) | OUT (b) | class or form no claim kind takes |
| 22 | 372 | (not quoted) | OUT (b) | scheme or method not given |
| 23 | 372 | "Finally, we would like to point out that by halving the CFL number, one obtains a maximum principle; that is," Lemma 2.2 | IN | T84-03 |
| 24 | 372 | (not quoted) | none | proof or derivation |

Section 3: IN 3 (rows 11, 16, 23); OUT 13 (rows 3, 5, 6, 8, 9, 13, 14, 15, 17, 19, 20, 21, 22).

OUT by rule: (a) 39 rows, (b) 10 rows (Section 2 rows 3, 21, 24, 27, 28, 29, 31, 33; Section 3 rows 21, 22). "IN"
rows: 22, plus "IN, merged" (Section 2 row 8), which adds no claim.

## Read but not selected (outside the three sections)

Before the sections were fixed we read, in the same notes, Chapter 2 (pp. 13-19), the rest of Chapter 4 (pp.
37-58) and Chapter 5 (pp. 59-76), all of Tadmor 1984 and all of Gottlieb-Shu 1998. Sentences there that rule (a)
and (b) would likely admit, listed so that a reviewer can see what the section choice left out (no readings or
predictions were written for them; locations only, not quoted):

- Notes: Lemma 2.3 (p. 14), Lemmas 2.4 and 2.5 (pp. 16, 18), (2.17) (p. 15), two sentences on p. 16; one sentence on
  p. 51 (a restatement of MFA-09 to MFA-12); Lemma 4.9 (p. 51), Lemma 4.12 (i) (p. 53), Lemma 4.13 (p. 53); one
  sentence each on pp. 62 and 63, Exercise 5.3 (p. 63), sentences on pp. 66, 66-67 and 72, (5.34) (p. 73), Exercise
  5.9 (p. 73), (5.45) (p. 75), p. 76 ((5.46), Lemma 5.10 and one further sentence).
- Tadmor 1984: one sentence each on pp. 375, 376, 377 and 379.
- Gottlieb-Shu 1998: Lemma 1.1 and 1.2 (pp. 74-75).
