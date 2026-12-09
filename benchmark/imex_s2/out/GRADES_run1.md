# IMEX stage 2, run 1: grades

Predictions: benchmark/prereg/20261209T141930Z-prereg-imex-s2-predictions.md; grading rules: benchmark/imex_s2/grade_s2.py (docstring). Run on main 372997cfd284144e24a5a0246f507f88d05dbdb5; INPUTS sha256 57964f690a16f4bc46073eae547babbbfc0f3805552b1eb77bc05361d018101a.

**Keys: 54 of 59 hit** (every graded prediction of the key a hit; 59 claims, one per key). Of the 63 in-scope keys: 54 of 63; of the 89 frozen keys: 54 of 89.

Per repository: CliMA/ClimaTimeSteppers.jl 54 of 58; mberto79/XCALibre.jl 0 of 1.

Predictions: 110 of 115 hit; by kind: case letter 54 of 59; exact (R) 20 of 20; exact (S rule of (b)) 32 of 32; reading (a) (D) 4 of 4.

Reading (b), CONDITIONAL on its identification assumption (own column, never pooled with (a)): 0 of 0 graded (b) predictions hit. Trust: physverify/identify.py's identification is a heuristic-bounded search (addendum (b)(3), not a theorem); a (b) verdict holds only under its stated assumption.

## Counts

- keys whose (a) refused a rational-function entry: 0 []
- keys whose (b) is UNKNOWN('limit: field'): 0 []
- addendum (b)(6): keys with a decided (b) verdict: 2; keys whose reported verdict rests on (b) alone: 2 ['CliMA/ClimaTimeSteppers.jl#41', 'CliMA/ClimaTimeSteppers.jl#77']
- short (<= 4 significant digits) literals per key: none; zero literals per key: none
- rows that are no prediction under grading clarifications (8) (a literal with fewer than 4 places): 0 in total; per key: none
- Julia Float64 `/` in R entries (addendum (c)(1) reads each as exact division): 141 `/` written in the source (each once); 146 table entries that evaluate one (each source once, defaults not counted again; a written `/` used by two entries counts twice)
- routes: {'a:None': 6, 'a:exact': 20, 'exact': 32, 'none': 1}

## Per key

[T] beside every (b) verdict: CONDITIONAL on its identification assumption; identify.py has no independent re-check module; its uniqueness claim rests on exact Sturm counts after a float screen proved (docstring) never to drop a candidate with a root in the box, and on tests against brute-force enumeration at small heights (impl notes (6)).

| key | scheme | case | graded predictions | result | (b), conditional | why |
|---|---|---|---|---|---|---|
| CliMA/ClimaTimeSteppers.jl#10 | ARS111 | R | case letter: HIT; exact (R): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#11 | ARS121 | R | case letter: HIT; exact (R): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#12 | ARS122 | R | case letter: HIT; exact (R): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#13 | ARS222 | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#14 | ARS232 | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#15 | ARS233 | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#16 | ARS343 | D | case letter: MISS; reading (a) (D): HIT | MISS | UNKNOWN (conditional) [T]; prediction: none | case letter: predicted case S, the source is case D (addendum (c)(4)) |
| CliMA/ClimaTimeSteppers.jl#17 | ARS443 | R | case letter: HIT; exact (R): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#18 | ARK2GKC | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - | FINDING (report only, not a grade): the docstring of ARK2GKC(; paper_version = false) opens "An IMEX ARK algorithm from [GKC2013] ... and 2nd order accuracy", while the shipped default paper_version = false uses a32 = 1 / 2, not the paper's a32 = 1 / 2 + sqrt(2) / 3 (src/solvers/imex_tableaus.jl at the record commit, lines 870-881); the docstring's last sentences say the default uses other, "more stable but less accurate" coefficients. The table read here (addendum (c)(2)) is the default, not the cited paper's. |
| CliMA/ClimaTimeSteppers.jl#21 | DBM453 | D | case letter: HIT | HIT | UNKNOWN (conditional) [T]; prediction: none |  |
| CliMA/ClimaTimeSteppers.jl#22 | HOMMEM1 | R | case letter: HIT; exact (R): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#23 | IMKG232a | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#24 | IMKG232b | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#25 | IMKG242a | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#26 | IMKG242b | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#27 | IMKG243a | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#28 | IMKG252a | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#29 | IMKG252b | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#30 | IMKG253a | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#31 | IMKG253b | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#32 | IMKG254a | R | case letter: HIT; exact (R): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#33 | IMKG254b | R | case letter: HIT; exact (R): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#34 | IMKG254c | R | case letter: HIT; exact (R): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#35 | IMKG342a | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#36 | IMKG343a | R | case letter: HIT; exact (R): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#37 | SSP222 | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#38 | SSP322 | R | case letter: HIT; exact (R): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#39 | SSP332 | S | case letter: MISS; exact (S rule of (b)): HIT | MISS | - | case letter: predicted case R, the source is case S (addendum (c)(4)) |
| CliMA/ClimaTimeSteppers.jl#41 | SSP433 | D | case letter: HIT; reading (a) (D): HIT | HIT | VERIFIED (conditional) [T]; prediction: none |  |
| CliMA/ClimaTimeSteppers.jl#47 | ARS111 | R | case letter: HIT; exact (R): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#48 | ARS121 | R | case letter: HIT; exact (R): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#49 | ARS122 | R | case letter: HIT; exact (R): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#50 | ARS233 | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#51 | ARS232 | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#52 | ARS222 | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#53 | ARS343 | D | case letter: MISS; reading (a) (D): HIT | MISS | UNKNOWN (conditional) [T]; prediction: none | case letter: predicted case S, the source is case D (addendum (c)(4)) |
| CliMA/ClimaTimeSteppers.jl#54 | ARS443 | R | case letter: HIT; exact (R): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#55 | IMKG232a | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#56 | IMKG232b | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#57 | IMKG242a | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#58 | IMKG242b | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#59 | IMKG243a | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#60 | IMKG252a | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#61 | IMKG252b | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#62 | IMKG253a | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#63 | IMKG253b | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#64 | IMKG254a | R | case letter: HIT; exact (R): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#65 | IMKG254b | R | case letter: HIT; exact (R): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#66 | IMKG254c | R | case letter: HIT; exact (R): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#67 | IMKG342a | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#68 | IMKG343a | R | case letter: HIT; exact (R): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#69 | DBM453 | D | case letter: HIT | HIT | UNKNOWN (conditional) [T]; prediction: none |  |
| CliMA/ClimaTimeSteppers.jl#70 | HOMMEM1 | R | case letter: HIT; exact (R): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#73 | ARK2GKC | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - | FINDING (report only, not a grade): the docstring of ARK2GKC(; paper_version = false) opens "An IMEX ARK algorithm from [GKC2013] ... and 2nd order accuracy", while the shipped default paper_version = false uses a32 = 1 / 2, not the paper's a32 = 1 / 2 + sqrt(2) / 3 (src/solvers/imex_tableaus.jl at the record commit, lines 870-881); the docstring's last sentences say the default uses other, "more stable but less accurate" coefficients. The table read here (addendum (c)(2)) is the default, not the cited paper's. |
| CliMA/ClimaTimeSteppers.jl#74 | SSP222 | S | case letter: HIT; exact (S rule of (b)): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#75 | SSP322 | R | case letter: HIT; exact (R): HIT | HIT | - |  |
| CliMA/ClimaTimeSteppers.jl#76 | SSP332 | S | case letter: MISS; exact (S rule of (b)): HIT | MISS | - | case letter: predicted case R, the source is case S (addendum (c)(4)) |
| CliMA/ClimaTimeSteppers.jl#77 | SSP433 | D | case letter: HIT; reading (a) (D): HIT | HIT | VERIFIED (conditional) [T]; prediction: none |  |
| mberto79/XCALibre.jl#0 | Euler | X | case letter: MISS | MISS | - | case letter: predicted case R, the source is case X (addendum (c)(4)) |

## Findings beside keys (reported, never a grade)

- CliMA/ClimaTimeSteppers.jl#18: FINDING (report only, not a grade): the docstring of ARK2GKC(; paper_version = false) opens "An IMEX ARK algorithm from [GKC2013] ... and 2nd order accuracy", while the shipped default paper_version = false uses a32 = 1 / 2, not the paper's a32 = 1 / 2 + sqrt(2) / 3 (src/solvers/imex_tableaus.jl at the record commit, lines 870-881); the docstring's last sentences say the default uses other, "more stable but less accurate" coefficients. The table read here (addendum (c)(2)) is the default, not the cited paper's.
- CliMA/ClimaTimeSteppers.jl#73: FINDING (report only, not a grade): the docstring of ARK2GKC(; paper_version = false) opens "An IMEX ARK algorithm from [GKC2013] ... and 2nd order accuracy", while the shipped default paper_version = false uses a32 = 1 / 2, not the paper's a32 = 1 / 2 + sqrt(2) / 3 (src/solvers/imex_tableaus.jl at the record commit, lines 870-881); the docstring's last sentences say the default uses other, "more stable but less accurate" coefficients. The table read here (addendum (c)(2)) is the default, not the cited paper's.

## Extras (for a hand check; not graded)

- CliMA/ClimaTimeSteppers.jl#10: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#10: a: VERIFIED, route exact, n = 0, m = 0, recheck ok [0.001 s]
- CliMA/ClimaTimeSteppers.jl#11: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#11: a: VERIFIED, route exact, n = 0, m = 0, recheck ok [0.001 s]
- CliMA/ClimaTimeSteppers.jl#12: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#12: a: VERIFIED, route exact, n = 0, m = 0, recheck ok [0.002 s]
- CliMA/ClimaTimeSteppers.jl#13: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#14: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#15: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#16: a: UNKNOWN, route None, n = 2, m = 18, recheck ok (no condition excluded over the box; no exact witness among 16 candidate points (all candidate points tried); fewer decimal entries (2) than conditions that involve them (18): no square system to certify (n = 2, n_in_conditions = 2, m = 18)) [0.022 s]
- CliMA/ClimaTimeSteppers.jl#16: b: UNKNOWN (1 of 2 literal(s) not identified: a42 = 0.5529291480359398 (no admissible candidate)) [1.152 s]
- CliMA/ClimaTimeSteppers.jl#17: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#17: a: VERIFIED, route exact, n = 0, m = 0, recheck ok [0.02 s]
- CliMA/ClimaTimeSteppers.jl#18: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#21: a: UNKNOWN, route None, n = 25, m = 20, recheck ok (no condition excluded over the box; coloured conditions dependent: Jacobian rank 13 < m = 20 at the printed values (numerical rank), no square regular system; no exact witness among 512 candidate points (bound MAX_WITNESS_POINTS = 512 reached); Newton did not converge in 12 steps (n = 25, n_in_conditions = 25, m = 20)) [2.918 s]
- CliMA/ClimaTimeSteppers.jl#21: b: UNKNOWN (25 of 25 literal(s) not identified: A_E_2_1 = 0.10306208811591838 (no admissible candidate), A_E_3_1 = 0.94124866143519894 (no admissible candidate), A_E_3_2 = 1.6626399742527356 (no admissible candidate), A_E_4_1 = 1.3670975201437765 (no admissible candidate), A_E_4_2 = 1.3815852911016873 (no admissible candidate), A_E_4_3 = 1.2673234025619065 (no admissible candidate), A_E_5_1 = 0.81287582068772448 (no admissible candidate), A_E_5_2 = 0.81223739060505738 (no admissible candidate), A_E_5_3 = 0.90644429603699305 (no admissible candidate), A_E_5_4 = 0.094194134045674111 (no admissible candidate), b_E_1 = 0.87795339639076675 (no admissible candidate), b_E_2 = 0.72692641526151547 (no admissible candidate), b_E_3 = 0.7520413715737272 (no admissible candidate), b_E_4 = 0.22898029400415088 (no admissible candidate), γ = 0.32591194130117247 (no admissible candidate), A_I_2_1 = 0.2228498531852541 (no admissible candidate), A_I_3_1 = 0.46801347074080545 (no admissible candidate), A_I_3_2 = 0.86349284225716961 (no admissible candidate), A_I_4_1 = 0.46509906651927421 (no admissible candidate), A_I_4_2 = 0.81063103116959553 (no admissible candidate), A_I_4_3 = 0.61036726756832357 (no admissible candidate), A_I_5_1 = 0.87795339639076675 (no admissible candidate), A_I_5_2 = 0.72692641526151547 (no admissible candidate), A_I_5_3 = 0.7520413715737272 (no admissible candidate), A_I_5_4 = 0.22898029400415088 (no admissible candidate)) [15.824 s]
- CliMA/ClimaTimeSteppers.jl#21: rank diagnostic (float, no verdict depends on it): rank 13 of m = 20; independent ['E', 'I', 'E[E]', 'E[I]', 'I[E]', 'E[E,E]', 'E[E,I]', 'E[E[E]]', 'E[E[I]]', 'E[I[E]]', 'E[I[I]]', 'I[E,E]', 'I[E[E]]']; dependent [{'condition': 'I[I]', 'on': {'E[E]': -1.0000000000000042, 'E[I]': 0.9999999999999978, 'I[E]': 1.0000000000000013}}, {'condition': 'E[I,I]', 'on': {'E[E,E]': -0.9999999999999988, 'E[E,I]': 1.9999999999999998}}, {'condition': 'I[E,I]', 'on': {'E[E,E]': -1.0000000000000002, 'E[E,I]': 0.9999999999999991, 'I[E,E]': 1.0000000000000024}}, {'condition': 'I[E[I]]', 'on': {'E[E[E]]': -0.9999999999999969, 'E[E[I]]': 1.000000000000001, 'I[E[E]]': 0.9999999999999978}}, {'condition': 'I[I,I]', 'on': {'E[E,E]': -1.9999999999999984, 'E[E,I]': 1.999999999999996, 'I[E,E]': 1.0000000000000038}}, {'condition': 'I[I[E]]', 'on': {'E[E]': -0.3238417108147868, 'I[E]': 0.3238417108147875, 'E[E,E]': -0.02008721659177668, 'E[E[E]]': -0.4670611086141358, 'E[I[E]]': 0.999999999999999, 'I[E,E]': 0.02008721659177624, 'I[E[E]]': 0.46706110861413597}}, {'condition': 'I[I[I]]', 'on': {'E[E]': -0.32384171081478524, 'I[E]': 0.32384171081478597, 'E[E,E]': -0.020087216591777313, 'E[E[E]]': -0.46706110861413425, 'E[I[I]]': 1.0000000000000007, 'I[E,E]': 0.020087216591777722, 'I[E[E]]': 0.4670611086141345}}]
- CliMA/ClimaTimeSteppers.jl#22: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#22: a: VERIFIED, route exact, n = 0, m = 0, recheck ok [0.007 s]
- CliMA/ClimaTimeSteppers.jl#23: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#24: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#25: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#26: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#27: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#28: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#29: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#30: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#31: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#32: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#32: a: VERIFIED, route exact, n = 0, m = 0, recheck ok [0.008 s]
- CliMA/ClimaTimeSteppers.jl#33: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#33: a: VERIFIED, route exact, n = 0, m = 0, recheck ok [0.009 s]
- CliMA/ClimaTimeSteppers.jl#34: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#34: a: VERIFIED, route exact, n = 0, m = 0, recheck ok [0.023 s]
- CliMA/ClimaTimeSteppers.jl#35: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#36: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#36: a: VERIFIED, route exact, n = 0, m = 0, recheck ok [0.017 s]
- CliMA/ClimaTimeSteppers.jl#37: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#38: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#38: a: VERIFIED, route exact, n = 0, m = 0, recheck ok [0.004 s]
- CliMA/ClimaTimeSteppers.jl#39: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#41: a: UNKNOWN, route None, n = 3, m = 4, recheck ok (no condition excluded over the box; no exact witness among 64 candidate points (all candidate points tried); fewer decimal entries (3) than conditions that involve them (4): no square system to certify (n = 3, n_in_conditions = 3, m = 4)) [0.014 s]
- CliMA/ClimaTimeSteppers.jl#41: b: VERIFIED [0.962 s]
- CliMA/ClimaTimeSteppers.jl#47: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#47: a: VERIFIED, route exact, n = 0, m = 0, recheck ok [0.001 s]
- CliMA/ClimaTimeSteppers.jl#48: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#48: a: VERIFIED, route exact, n = 0, m = 0, recheck ok [0.001 s]
- CliMA/ClimaTimeSteppers.jl#49: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#49: a: VERIFIED, route exact, n = 0, m = 0, recheck ok [0.003 s]
- CliMA/ClimaTimeSteppers.jl#50: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#51: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#52: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#53: a: UNKNOWN, route None, n = 2, m = 18, recheck ok (no condition excluded over the box; no exact witness among 16 candidate points (all candidate points tried); fewer decimal entries (2) than conditions that involve them (18): no square system to certify (n = 2, n_in_conditions = 2, m = 18)) [0.023 s]
- CliMA/ClimaTimeSteppers.jl#53: b: UNKNOWN (1 of 2 literal(s) not identified: a42 = 0.5529291480359398 (no admissible candidate)) [1.131 s]
- CliMA/ClimaTimeSteppers.jl#54: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#54: a: VERIFIED, route exact, n = 0, m = 0, recheck ok [0.018 s]
- CliMA/ClimaTimeSteppers.jl#55: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#56: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#57: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#58: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#59: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#60: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#61: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#62: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#63: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#64: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#64: a: VERIFIED, route exact, n = 0, m = 0, recheck ok [0.007 s]
- CliMA/ClimaTimeSteppers.jl#65: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#65: a: VERIFIED, route exact, n = 0, m = 0, recheck ok [0.007 s]
- CliMA/ClimaTimeSteppers.jl#66: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#66: a: VERIFIED, route exact, n = 0, m = 0, recheck ok [0.007 s]
- CliMA/ClimaTimeSteppers.jl#67: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#68: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#68: a: VERIFIED, route exact, n = 0, m = 0, recheck ok [0.017 s]
- CliMA/ClimaTimeSteppers.jl#69: a: UNKNOWN, route None, n = 25, m = 20, recheck ok (no condition excluded over the box; coloured conditions dependent: Jacobian rank 13 < m = 20 at the printed values (numerical rank), no square regular system; no exact witness among 512 candidate points (bound MAX_WITNESS_POINTS = 512 reached); Newton did not converge in 12 steps (n = 25, n_in_conditions = 25, m = 20)) [2.904 s]
- CliMA/ClimaTimeSteppers.jl#69: b: UNKNOWN (25 of 25 literal(s) not identified: A_E_2_1 = 0.10306208811591838 (no admissible candidate), A_E_3_1 = 0.94124866143519894 (no admissible candidate), A_E_3_2 = 1.6626399742527356 (no admissible candidate), A_E_4_1 = 1.3670975201437765 (no admissible candidate), A_E_4_2 = 1.3815852911016873 (no admissible candidate), A_E_4_3 = 1.2673234025619065 (no admissible candidate), A_E_5_1 = 0.81287582068772448 (no admissible candidate), A_E_5_2 = 0.81223739060505738 (no admissible candidate), A_E_5_3 = 0.90644429603699305 (no admissible candidate), A_E_5_4 = 0.094194134045674111 (no admissible candidate), b_E_1 = 0.87795339639076675 (no admissible candidate), b_E_2 = 0.72692641526151547 (no admissible candidate), b_E_3 = 0.7520413715737272 (no admissible candidate), b_E_4 = 0.22898029400415088 (no admissible candidate), γ = 0.32591194130117247 (no admissible candidate), A_I_2_1 = 0.2228498531852541 (no admissible candidate), A_I_3_1 = 0.46801347074080545 (no admissible candidate), A_I_3_2 = 0.86349284225716961 (no admissible candidate), A_I_4_1 = 0.46509906651927421 (no admissible candidate), A_I_4_2 = 0.81063103116959553 (no admissible candidate), A_I_4_3 = 0.61036726756832357 (no admissible candidate), A_I_5_1 = 0.87795339639076675 (no admissible candidate), A_I_5_2 = 0.72692641526151547 (no admissible candidate), A_I_5_3 = 0.7520413715737272 (no admissible candidate), A_I_5_4 = 0.22898029400415088 (no admissible candidate)) [15.09 s]
- CliMA/ClimaTimeSteppers.jl#69: rank diagnostic (float, no verdict depends on it): rank 13 of m = 20; independent ['E', 'I', 'E[E]', 'E[I]', 'I[E]', 'E[E,E]', 'E[E,I]', 'E[E[E]]', 'E[E[I]]', 'E[I[E]]', 'E[I[I]]', 'I[E,E]', 'I[E[E]]']; dependent [{'condition': 'I[I]', 'on': {'E[E]': -1.0000000000000042, 'E[I]': 0.9999999999999978, 'I[E]': 1.0000000000000013}}, {'condition': 'E[I,I]', 'on': {'E[E,E]': -0.9999999999999988, 'E[E,I]': 1.9999999999999998}}, {'condition': 'I[E,I]', 'on': {'E[E,E]': -1.0000000000000002, 'E[E,I]': 0.9999999999999991, 'I[E,E]': 1.0000000000000024}}, {'condition': 'I[E[I]]', 'on': {'E[E[E]]': -0.9999999999999969, 'E[E[I]]': 1.000000000000001, 'I[E[E]]': 0.9999999999999978}}, {'condition': 'I[I,I]', 'on': {'E[E,E]': -1.9999999999999984, 'E[E,I]': 1.999999999999996, 'I[E,E]': 1.0000000000000038}}, {'condition': 'I[I[E]]', 'on': {'E[E]': -0.3238417108147868, 'I[E]': 0.3238417108147875, 'E[E,E]': -0.02008721659177668, 'E[E[E]]': -0.4670611086141358, 'E[I[E]]': 0.999999999999999, 'I[E,E]': 0.02008721659177624, 'I[E[E]]': 0.46706110861413597}}, {'condition': 'I[I[I]]', 'on': {'E[E]': -0.32384171081478524, 'I[E]': 0.32384171081478597, 'E[E,E]': -0.020087216591777313, 'E[E[E]]': -0.46706110861413425, 'E[I[I]]': 1.0000000000000007, 'I[E,E]': 0.020087216591777722, 'I[E[E]]': 0.4670611086141345}}]
- CliMA/ClimaTimeSteppers.jl#70: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#70: a: VERIFIED, route exact, n = 0, m = 0, recheck ok [0.007 s]
- CliMA/ClimaTimeSteppers.jl#73: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#74: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#75: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#75: a: VERIFIED, route exact, n = 0, m = 0, recheck ok [0.004 s]
- CliMA/ClimaTimeSteppers.jl#76: exact: VERIFIED
- CliMA/ClimaTimeSteppers.jl#77: a: UNKNOWN, route None, n = 3, m = 4, recheck ok (no condition excluded over the box; no exact witness among 64 candidate points (all candidate points tried); fewer decimal entries (3) than conditions that involve them (4): no square system to certify (n = 3, n_in_conditions = 3, m = 4)) [0.013 s]
- CliMA/ClimaTimeSteppers.jl#77: b: VERIFIED [0.241 s]
