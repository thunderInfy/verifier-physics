# IMEX stage 2, run 1 report: erratum and pointers (2026-12-09)

This file corrects and annotates `benchmark/imex_s2/REPORT_run1.md`, which stays byte-identical (sha256 recorded below). No grade, prediction or verdict of run 1 changes. Each item says what the report says, what is now known, and where it comes from.

## E1. Trust line (section 'Trust', line 99)

The report says: "identify.py has no independent re-check module, so every (b) verdict carries [T]."

Now: the conditional check of reading (b) is re-checked by `physverify/identify_recheck.py` (stdlib only, its own reader and coloured trees). That check is "if each literal equals the claimed algebraic number, the pair has (or lacks) order p". The identification, i.e. that the claimed polynomial is the only admissible one within H_max, has no re-check and still carries [T]. Result on run 1 (`benchmark/imex_s2/out/B_RECHECK_run1.md`): both reading (b) VERIFIED verdicts (SSP433, #41 and #77, field Q(√57)) are RECHECKED. None FAILED. The 4 UNKNOWN keys are NOT RECHECKED because there is nothing conditional to check. The run 1 verdicts are unchanged.

## E2. 'Numerical rank 13' (section 4, line 52)

The report says the Jacobian "has numerical rank 13 at the printed values (a float64 diagnostic)". That number is correct as a float64 numerical rank. The exact rank at the printed decimals, taken as exact rationals, is **14**. Float64 cannot see the difference: the printed point satisfies c_E = c_I only to about 1e-17 per row. Moving the four A_E_i_1 entries onto c_E = c_I (by -1e-17, 3e-17, -6e-17, -9e-19) gives exact rank 13. Anyone quoting the section should say "numerical rank 13 (exact rank 14)". The conclusion that the count n ≥ m did not give a square regular system still stands. Source: `benchmark/imex_s3/exploratory/DBM453_IDENTITIES.md` (exploratory).

## E3. The non-integer coefficients (section 4, lines 56-58)

The report says I[I[E]] and I[I[I]] have non-integer coefficients (0.3238..., 0.4671..., 0.0201...) and that the repeated decimals of A_I row 5 = b_E "may explain some of this". They do. Those coefficients are an artefact of reading the 4 repeated decimals as separate variables and expressing a gradient at one point. When the repeated decimals are taken as one variable each (text tie, "T1"), I[I[E]] and I[I[I]] are identically equal to kept conditions (E[I[E]] and E[I[I]]), coefficient 1. So are I[I], I[E,I] and I[E[I]]. E[I,I] and I[I,I] become identities only if c_E = c_I is also assumed ("T2"), which the source does not state. With no ties ("T0") none of the 7 dependences is structural: the generic rank is 20 = m. The 5 integer combinations the report lists (I[I], E[I,I], I[E,I], I[E[I]], I[I,I]) hold at the printed point only (to float64 precision in the diagnostic), not identically, under T0.

This corrects how the report read its own diagnostic. It is **not** a stage 3 result: the text tie is a stage 3 reading rule (prereg addendum (t)), and no reading has yet been run under it under prereg. The analysis above is exploratory (`benchmark/imex_s3/exploratory/DBM453_IDENTITIES.md`).

## Record

- REPORT_run1.md sha256: dab094c8eaac04302e8642a580cf9f1c49269ef314985df71e66dac6bb79be4c
- main at time of writing: 7677c7f
