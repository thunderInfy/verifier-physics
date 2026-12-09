# IMEX stage 2, run 1: report

Date: 2026-12-09. Status labels: VERIFIED = exact or interval-certified and re-checked; CONDITIONAL [T] = holds only
under the identification assumption of reading (b); UNKNOWN = the verifier declines to say.

## 1. The question

Stage B froze 89 claims from public code that the verifier was out of domain for: implicit and IMEX Runge-Kutta
tables. Stage 2 asked two things. Which of those claims can the verifier now decide? And did we predict, in writing and
before reading, which ones it would decide?

## 2. What was frozen before any reading

- Keys: 89 frozen, 63 in scope, 59 graded (one claim per key; CliMA/ClimaTimeSteppers.jl 58, mberto79/XCALibre.jl 1).
  The 4 in-scope keys not graded are the LIMIT keys: they are listed in the predictions entry without predictions,
  and the reader limits behind them were stated before reading. So 63 - 4 = 59.
- Predictions: benchmark/prereg/20261209T141930Z-prereg-imex-s2-predictions.md, then addenda (b), (c), the
  implementation notes and the grading clarification, each dated and committed before run 1.
- Sources are read from git at each repository's record commit (ClimaTimeSteppers 70702b21, XCALibre e22f1a32), with
  the sha256 of each source file recorded in INPUTS.json. The local ClimaTimeSteppers checkout's file is byte-identical.
- Run 1: one run, as registered, on main 372997c, 47.3 s, no stop and no recheck failure.

## 3. Results

**54 of 59 graded keys hit** (a key hits only if every graded cell hits). Counted against the 63 in-scope keys: 54
of 63. Against all 89 frozen keys: 54 of 89. By prediction: 110 of 115.

| kind of prediction | hits |
|---|---|
| case letter (R exact / S symbolic / D decimal / X no table) | 54 of 59 |
| exact reading, case R | 20 of 20 |
| exact reading, case S | 32 of 32 |
| reading (a) (interval box), case D | 4 of 4 |
| reading (b) (identification), conditional | 0 of 0 graded |

**Every miss is a case-letter miss, and all five were known from the harvest before run 1:**

- ARS343 (#16, #53): predicted S, source is D (it binds two decimals, γ and a42, and derives the rest).
- SSP332 (#39, #76): predicted R, source is S (it builds A_I on γ = 1 - √2/2).
- XCALibre #0 'Euler': predicted R, the source has no table at all (an empty type), so it is a refusal I did not predict.

No verdict prediction missed. That claim is narrower than it sounds. Most hits are case R and case S keys, where the
check is exact arithmetic on a table that is written exactly. That is the easy part, and we predicted it as easy.

96 cells across 32 keys were not applicable because the key is case S; they are not graded. (145 not-applicable cells in total; the other 49 are the (a) and (b) cells of the 20 case R keys (40), the exact cells of the 6 case D keys (6), and all 3 cells of the case X key, XCALibre #0 (3).) The 'PASS if n >= m' cells and the '(b) PASS in Q(√k)' cells
in my predictions were all on keys that turned out to be case S, so they never applied and were not graded.

## 4. Count is not rank

I wrote 'PASS if n >= m' from a count of variables against conditions, and a count isn't a rank. Run 1 shows it on
the one key where it could: DBM453 (#21, #69) has n = 25 literal variables against m = 20 order-3 conditions, so the
count says a square system exists. The Jacobian has numerical rank 13 at the printed values (a float64 diagnostic;
Newton from those values did not converge, consistent with no isolated root), so it does not. The verdict is
UNKNOWN. Its (a) cell said 'no prediction', so this is not graded. Of the 7 dependent conditions, 5 have
coefficients of ±1 or ±2 to float precision (I[I], E[I,I], I[E,I], I[E[I]], I[I,I]; for example
I[I] = -E[E] + E[I] + I[E]). The other 2, I[I[E]] and I[I[I]], have non-integer coefficients (0.3238..., 0.4671...,
0.0201...), the same for both. The source's last row of A_I repeats b_E (4 identical decimals, read as separate,
untied literals under (c)(3)), which may explain some of this. That is an observation, not a claim. It points at the
later route (section 7).

## 5. One new conditional result

SSP433 (#41, #77). Reading (a) is UNKNOWN (3 literals, 4 conditions, no square system), as predicted. Reading (b)
had no prediction (the source gives no closed form) and still decided: it identified α, β and η as roots of
3x² - 9x + 2, 24x² - 18x + 1 and 48x² + 48x - 7. All three lie in Q(√57) (α = (9 - √57)/6), and the order-3
conditions hold exactly there.

This is CONDITIONAL [T] and ungraded. It holds if each printed decimal is that algebraic number. Two things support
it, and neither is a proof. (i) The chance control identified 0 of 1000 random decimals at 16 and 12 digits
(benchmark/imex_s2/out/B_PRERUN.json). (ii) A
published version of the scheme (Filbet's lecture notes, eq. 28) prints decimals plus one exact relation, β = α/4.
The identification reproduces that relation, (9 - √57)/24 = α/4, without being given it. We found no closed form in
the sources we checked. That does not mean nobody has written one, and we do not claim novelty.

ARS343's γ was identified (the stage 1 cubic), but a42 was not, so (b) is UNKNOWN there.

## 6. Findings (reported, never graded)

- ARK2GKC (#18, #73): the docstring says the table comes from [GKC2013], but the shipped default
  (paper_version = false) uses a32 = 1/2, not the paper's 1/2 + √2/3. We read the default, as registered.
- Julia division: 141 '/' are written in the source, they make up 146 table entries, and 330 are summed over keys.
  Each one evaluates in Float64 at run time. We read them as exact rationals, because the claim is about the table
  the author wrote.
- Stated n and m in my prediction cells differ from the certificates (ARS343: 18 < 20 written, n = 2, m = 18 actual;
  SSP433: 9 < 12 written, 3 < 4 actual; DBM453: 'about 34' written, 25 actual). I counted decimal entries; (c)(3)
  counts literal variables. No grade is affected.
- Runner defect: run_1.json records tree_clean = false because the runner writes its own placeholder before it
  checks git status. The tree was clean at launch (the worker checked; the commit message says so). No verdict is
  affected; it gets fixed before any run 2.

## 7. Limits and next

- What stays UNKNOWN, and why: ARS343 (overdetermined, and a42 not identified), DBM453 (rank deficient under (a); no literal identified under (b), 0 of 25), SSP433
  under (a) (overdetermined).
- Later route, with its own preregistered ladder: certify a root of a maximal independent subset of the conditions
  by Krawczyk, then prove the dependent conditions follow by a syzygy that holds identically as a polynomial in the
  literal variables, not just at the root. The certified statement then becomes 'a point on the solution manifold',
  not 'an isolated root'.
- Trust: identify.py has no independent re-check module, so every (b) verdict carries [T].
