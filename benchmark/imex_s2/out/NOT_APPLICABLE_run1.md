# IMEX stage 2, run 1: prediction cells that do not apply (report only)

From benchmark/prereg/20261209T141930Z-prereg-imex-s2-predictions.md, benchmark/imex_s2/out/INPUTS.json (sha256 57964f690a16f4bc46073eae547babbbfc0f3805552b1eb77bc05361d018101a) and run_1.json only; no reader call, no grade. GRADES_run1.* are unchanged (benchmark/imex_s2/grade_s2.py, not_applicable).

Prediction cells that do not apply (REPORT ONLY, never graded): 145 in total, on 59 keys. On a key read as case R the (a) and (b) cells do not apply; on case S none of the three (the S rule of predictions (b) is graded instead of the exact cell); on case D the exact cell; on case X none (predictions (b); grading clarifications (2)).

- column exact: 39 (by case: D 6, S 32, X 1)
  - 3 x 'VERIFIED (exact)'
  - 36 x 'n/a (no prediction)'
- column a: 53 (by case: R 20, S 32, X 1)
  - 21 x 'PASS (a1), witness = the literature table'
  - 2 x 'PASS (a1), witness = the literature table, if every printed literal has >= 4 places'
  - 6 x 'PASS by (a1) or (a2) (route not predicted)'
  - 22 x 'PASS by (a1) or (a2) if the certificate's n >= m, else UNKNOWN (no square system)'
  - 2 x 'UNKNOWN (no square system)'
- column b: 53 (by case: R 20, S 32, X 1)
  - 22 x 'PASS (conditional), every literal in Q(sqrt k)'
  - 23 x 'PASS (conditional), literals read as rationals'
  - 8 x 'no prediction'

By case, column and form:

- case D: exact: 6 x 'n/a (no prediction)'
- case R: a: 18 x 'PASS (a1), witness = the literature table', 2 x 'PASS (a1), witness = the literature table, if every printed literal has >= 4 places'; b: 20 x 'PASS (conditional), literals read as rationals'
- case S: exact: 30 x 'n/a (no prediction)', 2 x 'VERIFIED (exact)'; a: 6 x 'PASS by (a1) or (a2) (route not predicted)', 22 x 'PASS by (a1) or (a2) if the certificate's n >= m, else UNKNOWN (no square system)', 2 x 'UNKNOWN (no square system)', 2 x 'PASS (a1), witness = the literature table'; b: 22 x 'PASS (conditional), every literal in Q(sqrt k)', 8 x 'no prediction', 2 x 'PASS (conditional), literals read as rationals'
- case X: exact: 1 x 'VERIFIED (exact)'; a: 1 x 'PASS (a1), witness = the literature table'; b: 1 x 'PASS (conditional), literals read as rationals'

| key | case read (predicted) | column | cell form | cell text |
|---|---|---|---|---|
| CliMA/ClimaTimeSteppers.jl#10 | R (R) | a | PASS (a1), witness = the literature table | PASS (a1), witness = the literature table |
| CliMA/ClimaTimeSteppers.jl#10 | R (R) | b | PASS (conditional), literals read as rationals | PASS (conditional), literals read as rationals |
| CliMA/ClimaTimeSteppers.jl#11 | R (R) | a | PASS (a1), witness = the literature table | PASS (a1), witness = the literature table |
| CliMA/ClimaTimeSteppers.jl#11 | R (R) | b | PASS (conditional), literals read as rationals | PASS (conditional), literals read as rationals |
| CliMA/ClimaTimeSteppers.jl#12 | R (R) | a | PASS (a1), witness = the literature table | PASS (a1), witness = the literature table |
| CliMA/ClimaTimeSteppers.jl#12 | R (R) | b | PASS (conditional), literals read as rationals | PASS (conditional), literals read as rationals |
| CliMA/ClimaTimeSteppers.jl#13 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#13 | S (S) | a | PASS by (a1) or (a2) (route not predicted) | PASS by (a1) or (a2) (route not predicted): n = 10 decimal entries (A_I 3, b_I 2, A_E 3, b_E 2 in the [BPR12] table) >= m = 6 |
| CliMA/ClimaTimeSteppers.jl#13 | S (S) | b | PASS (conditional), every literal in Q(sqrt k) | PASS (conditional), every literal in Q(sqrt 2) |
| CliMA/ClimaTimeSteppers.jl#14 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#14 | S (S) | a | PASS by (a1) or (a2) if the certificate's n >= m, else UNKNOWN (no square system) | PASS by (a1) or (a2) if the certificate's n >= m = 6, else UNKNOWN (no square system); n not counted (tableau not seen) |
| CliMA/ClimaTimeSteppers.jl#14 | S (S) | b | no prediction | no prediction |
| CliMA/ClimaTimeSteppers.jl#15 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#15 | S (S) | a | UNKNOWN (no square system) | UNKNOWN (no square system, ikraw Q1): a 3-row pair of ARS type has at most n = 12 nonzero entries (A_E 3, A_I 3, b_E 3, b_I 3) and at least m = 18 order <= 3 coloured conditions involve A entries; no rational witness expected (irrational table) |
| CliMA/ClimaTimeSteppers.jl#15 | S (S) | b | no prediction | no prediction |
| CliMA/ClimaTimeSteppers.jl#16 | D (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#17 | R (R) | a | PASS (a1), witness = the literature table, if every printed literal has >= 4 places | PASS (a1), witness = the literature table, if every printed literal has >= 4 places (simplest rational in each half-ulp box is the exact entry) |
| CliMA/ClimaTimeSteppers.jl#17 | R (R) | b | PASS (conditional), literals read as rationals | PASS (conditional), literals read as rationals |
| CliMA/ClimaTimeSteppers.jl#18 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#18 | S (S) | a | PASS by (a1) or (a2) (route not predicted) | PASS by (a1) or (a2) (route not predicted): n = 14 (A_E 3, A_I 5, b_E 3, b_I 3) >= m = 6 |
| CliMA/ClimaTimeSteppers.jl#18 | S (S) | b | PASS (conditional), every literal in Q(sqrt k) | PASS (conditional), every literal in Q(sqrt 2) |
| CliMA/ClimaTimeSteppers.jl#21 | D (D) | exact | n/a (no prediction) | n/a (no exact table exists in the literature) |
| CliMA/ClimaTimeSteppers.jl#22 | R (R) | a | PASS (a1), witness = the literature table | PASS (a1), witness = the literature table |
| CliMA/ClimaTimeSteppers.jl#22 | R (R) | b | PASS (conditional), literals read as rationals | PASS (conditional), literals read as rationals |
| CliMA/ClimaTimeSteppers.jl#23 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#23 | S (S) | a | PASS by (a1) or (a2) if the certificate's n >= m, else UNKNOWN (no square system) | PASS by (a1) or (a2) if the certificate's n >= m = 6, else UNKNOWN (no square system); n not counted (table not rebuilt) |
| CliMA/ClimaTimeSteppers.jl#23 | S (S) | b | PASS (conditional), every literal in Q(sqrt k) | PASS (conditional), every literal in Q(sqrt 2) |
| CliMA/ClimaTimeSteppers.jl#24 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#24 | S (S) | a | PASS by (a1) or (a2) if the certificate's n >= m, else UNKNOWN (no square system) | PASS by (a1) or (a2) if the certificate's n >= m = 6, else UNKNOWN (no square system); n not counted (table not rebuilt) |
| CliMA/ClimaTimeSteppers.jl#24 | S (S) | b | PASS (conditional), every literal in Q(sqrt k) | PASS (conditional), every literal in Q(sqrt 2) |
| CliMA/ClimaTimeSteppers.jl#25 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#25 | S (S) | a | PASS by (a1) or (a2) if the certificate's n >= m, else UNKNOWN (no square system) | PASS by (a1) or (a2) if the certificate's n >= m = 6, else UNKNOWN (no square system); n not counted (table not rebuilt) |
| CliMA/ClimaTimeSteppers.jl#25 | S (S) | b | PASS (conditional), every literal in Q(sqrt k) | PASS (conditional), every literal in Q(sqrt 2) |
| CliMA/ClimaTimeSteppers.jl#26 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#26 | S (S) | a | PASS by (a1) or (a2) if the certificate's n >= m, else UNKNOWN (no square system) | PASS by (a1) or (a2) if the certificate's n >= m = 6, else UNKNOWN (no square system); n not counted (table not rebuilt) |
| CliMA/ClimaTimeSteppers.jl#26 | S (S) | b | PASS (conditional), every literal in Q(sqrt k) | PASS (conditional), every literal in Q(sqrt 2) |
| CliMA/ClimaTimeSteppers.jl#27 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#27 | S (S) | a | PASS by (a1) or (a2) if the certificate's n >= m, else UNKNOWN (no square system) | PASS by (a1) or (a2) if the certificate's n >= m = 6, else UNKNOWN (no square system); n not counted (table not rebuilt) |
| CliMA/ClimaTimeSteppers.jl#27 | S (S) | b | PASS (conditional), every literal in Q(sqrt k) | PASS (conditional), every literal in Q(sqrt 3) |
| CliMA/ClimaTimeSteppers.jl#28 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#28 | S (S) | a | PASS by (a1) or (a2) if the certificate's n >= m, else UNKNOWN (no square system) | PASS by (a1) or (a2) if the certificate's n >= m = 6, else UNKNOWN (no square system); n not counted (table not rebuilt) |
| CliMA/ClimaTimeSteppers.jl#28 | S (S) | b | PASS (conditional), every literal in Q(sqrt k) | PASS (conditional), every literal in Q(sqrt 2) |
| CliMA/ClimaTimeSteppers.jl#29 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#29 | S (S) | a | PASS by (a1) or (a2) if the certificate's n >= m, else UNKNOWN (no square system) | PASS by (a1) or (a2) if the certificate's n >= m = 6, else UNKNOWN (no square system); n not counted (table not rebuilt) |
| CliMA/ClimaTimeSteppers.jl#29 | S (S) | b | PASS (conditional), every literal in Q(sqrt k) | PASS (conditional), every literal in Q(sqrt 2) |
| CliMA/ClimaTimeSteppers.jl#30 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#30 | S (S) | a | PASS by (a1) or (a2) if the certificate's n >= m, else UNKNOWN (no square system) | PASS by (a1) or (a2) if the certificate's n >= m = 6, else UNKNOWN (no square system); n not counted (table not rebuilt) |
| CliMA/ClimaTimeSteppers.jl#30 | S (S) | b | no prediction | no prediction (the paper's printed decimal is not within 1 ulp of (2 -/+ sqrt 3)/3; identification may fail) |
| CliMA/ClimaTimeSteppers.jl#31 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#31 | S (S) | a | PASS by (a1) or (a2) if the certificate's n >= m, else UNKNOWN (no square system) | PASS by (a1) or (a2) if the certificate's n >= m = 6, else UNKNOWN (no square system); n not counted (table not rebuilt) |
| CliMA/ClimaTimeSteppers.jl#31 | S (S) | b | no prediction | no prediction (the paper's printed decimal is not within 1 ulp of (2 -/+ sqrt 3)/3; identification may fail) |
| CliMA/ClimaTimeSteppers.jl#32 | R (R) | a | PASS (a1), witness = the literature table | PASS (a1), witness = the literature table |
| CliMA/ClimaTimeSteppers.jl#32 | R (R) | b | PASS (conditional), literals read as rationals | PASS (conditional), literals read as rationals |
| CliMA/ClimaTimeSteppers.jl#33 | R (R) | a | PASS (a1), witness = the literature table | PASS (a1), witness = the literature table |
| CliMA/ClimaTimeSteppers.jl#33 | R (R) | b | PASS (conditional), literals read as rationals | PASS (conditional), literals read as rationals |
| CliMA/ClimaTimeSteppers.jl#34 | R (R) | a | PASS (a1), witness = the literature table | PASS (a1), witness = the literature table |
| CliMA/ClimaTimeSteppers.jl#34 | R (R) | b | PASS (conditional), literals read as rationals | PASS (conditional), literals read as rationals |
| CliMA/ClimaTimeSteppers.jl#35 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#35 | S (S) | a | PASS by (a1) or (a2) if the certificate's n >= m, else UNKNOWN (no square system) | PASS by (a1) or (a2) if n >= m, else UNKNOWN (no square system); expected UNKNOWN: two implicit stages leave few irrational entries against the order-3 conditions that involve them; n not counted |
| CliMA/ClimaTimeSteppers.jl#35 | S (S) | b | PASS (conditional), every literal in Q(sqrt k) | PASS (conditional), every literal in Q(sqrt 3) |
| CliMA/ClimaTimeSteppers.jl#36 | R (R) | a | PASS (a1), witness = the literature table | PASS (a1), witness = the literature table |
| CliMA/ClimaTimeSteppers.jl#36 | R (R) | b | PASS (conditional), literals read as rationals | PASS (conditional), literals read as rationals |
| CliMA/ClimaTimeSteppers.jl#37 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#37 | S (S) | a | PASS by (a1) or (a2) (route not predicted) | PASS by (a1) or (a2) (route not predicted): with rational entries exact, n = 3 (A_I) >= m = 2 (E[I], I[I]); with all entries decimal, n >= 9 >= m = 6 |
| CliMA/ClimaTimeSteppers.jl#37 | S (S) | b | PASS (conditional), every literal in Q(sqrt k) | PASS (conditional), every literal in Q(sqrt 2) |
| CliMA/ClimaTimeSteppers.jl#38 | R (R) | a | PASS (a1), witness = the literature table | PASS (a1), witness = the literature table |
| CliMA/ClimaTimeSteppers.jl#38 | R (R) | b | PASS (conditional), literals read as rationals | PASS (conditional), literals read as rationals |
| CliMA/ClimaTimeSteppers.jl#39 | S (R) | exact | VERIFIED (exact) | VERIFIED (exact) |
| CliMA/ClimaTimeSteppers.jl#39 | S (R) | a | PASS (a1), witness = the literature table | PASS (a1), witness = the literature table |
| CliMA/ClimaTimeSteppers.jl#39 | S (R) | b | PASS (conditional), literals read as rationals | PASS (conditional), literals read as rationals |
| CliMA/ClimaTimeSteppers.jl#41 | D (D) | exact | n/a (no prediction) | n/a (no exact table in the literature) |
| CliMA/ClimaTimeSteppers.jl#47 | R (R) | a | PASS (a1), witness = the literature table | PASS (a1), witness = the literature table |
| CliMA/ClimaTimeSteppers.jl#47 | R (R) | b | PASS (conditional), literals read as rationals | PASS (conditional), literals read as rationals |
| CliMA/ClimaTimeSteppers.jl#48 | R (R) | a | PASS (a1), witness = the literature table | PASS (a1), witness = the literature table |
| CliMA/ClimaTimeSteppers.jl#48 | R (R) | b | PASS (conditional), literals read as rationals | PASS (conditional), literals read as rationals |
| CliMA/ClimaTimeSteppers.jl#49 | R (R) | a | PASS (a1), witness = the literature table | PASS (a1), witness = the literature table |
| CliMA/ClimaTimeSteppers.jl#49 | R (R) | b | PASS (conditional), literals read as rationals | PASS (conditional), literals read as rationals |
| CliMA/ClimaTimeSteppers.jl#50 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#50 | S (S) | a | UNKNOWN (no square system) | UNKNOWN (no square system, ikraw Q1): a 3-row pair of ARS type has at most n = 12 nonzero entries (A_E 3, A_I 3, b_E 3, b_I 3) and at least m = 18 order <= 3 coloured conditions involve A entries; no rational witness expected (irrational table) |
| CliMA/ClimaTimeSteppers.jl#50 | S (S) | b | no prediction | no prediction |
| CliMA/ClimaTimeSteppers.jl#51 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#51 | S (S) | a | PASS by (a1) or (a2) if the certificate's n >= m, else UNKNOWN (no square system) | PASS by (a1) or (a2) if the certificate's n >= m = 6, else UNKNOWN (no square system); n not counted (tableau not seen) |
| CliMA/ClimaTimeSteppers.jl#51 | S (S) | b | no prediction | no prediction |
| CliMA/ClimaTimeSteppers.jl#52 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#52 | S (S) | a | PASS by (a1) or (a2) (route not predicted) | PASS by (a1) or (a2) (route not predicted): n = 10 decimal entries (A_I 3, b_I 2, A_E 3, b_E 2 in the [BPR12] table) >= m = 6 |
| CliMA/ClimaTimeSteppers.jl#52 | S (S) | b | PASS (conditional), every literal in Q(sqrt k) | PASS (conditional), every literal in Q(sqrt 2) |
| CliMA/ClimaTimeSteppers.jl#53 | D (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#54 | R (R) | a | PASS (a1), witness = the literature table, if every printed literal has >= 4 places | PASS (a1), witness = the literature table, if every printed literal has >= 4 places (simplest rational in each half-ulp box is the exact entry) |
| CliMA/ClimaTimeSteppers.jl#54 | R (R) | b | PASS (conditional), literals read as rationals | PASS (conditional), literals read as rationals |
| CliMA/ClimaTimeSteppers.jl#55 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#55 | S (S) | a | PASS by (a1) or (a2) if the certificate's n >= m, else UNKNOWN (no square system) | PASS by (a1) or (a2) if the certificate's n >= m = 6, else UNKNOWN (no square system); n not counted (table not rebuilt) |
| CliMA/ClimaTimeSteppers.jl#55 | S (S) | b | PASS (conditional), every literal in Q(sqrt k) | PASS (conditional), every literal in Q(sqrt 2) |
| CliMA/ClimaTimeSteppers.jl#56 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#56 | S (S) | a | PASS by (a1) or (a2) if the certificate's n >= m, else UNKNOWN (no square system) | PASS by (a1) or (a2) if the certificate's n >= m = 6, else UNKNOWN (no square system); n not counted (table not rebuilt) |
| CliMA/ClimaTimeSteppers.jl#56 | S (S) | b | PASS (conditional), every literal in Q(sqrt k) | PASS (conditional), every literal in Q(sqrt 2) |
| CliMA/ClimaTimeSteppers.jl#57 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#57 | S (S) | a | PASS by (a1) or (a2) if the certificate's n >= m, else UNKNOWN (no square system) | PASS by (a1) or (a2) if the certificate's n >= m = 6, else UNKNOWN (no square system); n not counted (table not rebuilt) |
| CliMA/ClimaTimeSteppers.jl#57 | S (S) | b | PASS (conditional), every literal in Q(sqrt k) | PASS (conditional), every literal in Q(sqrt 2) |
| CliMA/ClimaTimeSteppers.jl#58 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#58 | S (S) | a | PASS by (a1) or (a2) if the certificate's n >= m, else UNKNOWN (no square system) | PASS by (a1) or (a2) if the certificate's n >= m = 6, else UNKNOWN (no square system); n not counted (table not rebuilt) |
| CliMA/ClimaTimeSteppers.jl#58 | S (S) | b | PASS (conditional), every literal in Q(sqrt k) | PASS (conditional), every literal in Q(sqrt 2) |
| CliMA/ClimaTimeSteppers.jl#59 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#59 | S (S) | a | PASS by (a1) or (a2) if the certificate's n >= m, else UNKNOWN (no square system) | PASS by (a1) or (a2) if the certificate's n >= m = 6, else UNKNOWN (no square system); n not counted (table not rebuilt) |
| CliMA/ClimaTimeSteppers.jl#59 | S (S) | b | PASS (conditional), every literal in Q(sqrt k) | PASS (conditional), every literal in Q(sqrt 3) |
| CliMA/ClimaTimeSteppers.jl#60 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#60 | S (S) | a | PASS by (a1) or (a2) if the certificate's n >= m, else UNKNOWN (no square system) | PASS by (a1) or (a2) if the certificate's n >= m = 6, else UNKNOWN (no square system); n not counted (table not rebuilt) |
| CliMA/ClimaTimeSteppers.jl#60 | S (S) | b | PASS (conditional), every literal in Q(sqrt k) | PASS (conditional), every literal in Q(sqrt 2) |
| CliMA/ClimaTimeSteppers.jl#61 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#61 | S (S) | a | PASS by (a1) or (a2) if the certificate's n >= m, else UNKNOWN (no square system) | PASS by (a1) or (a2) if the certificate's n >= m = 6, else UNKNOWN (no square system); n not counted (table not rebuilt) |
| CliMA/ClimaTimeSteppers.jl#61 | S (S) | b | PASS (conditional), every literal in Q(sqrt k) | PASS (conditional), every literal in Q(sqrt 2) |
| CliMA/ClimaTimeSteppers.jl#62 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#62 | S (S) | a | PASS by (a1) or (a2) if the certificate's n >= m, else UNKNOWN (no square system) | PASS by (a1) or (a2) if the certificate's n >= m = 6, else UNKNOWN (no square system); n not counted (table not rebuilt) |
| CliMA/ClimaTimeSteppers.jl#62 | S (S) | b | no prediction | no prediction (the paper's printed decimal is not within 1 ulp of (2 -/+ sqrt 3)/3; identification may fail) |
| CliMA/ClimaTimeSteppers.jl#63 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#63 | S (S) | a | PASS by (a1) or (a2) if the certificate's n >= m, else UNKNOWN (no square system) | PASS by (a1) or (a2) if the certificate's n >= m = 6, else UNKNOWN (no square system); n not counted (table not rebuilt) |
| CliMA/ClimaTimeSteppers.jl#63 | S (S) | b | no prediction | no prediction (the paper's printed decimal is not within 1 ulp of (2 -/+ sqrt 3)/3; identification may fail) |
| CliMA/ClimaTimeSteppers.jl#64 | R (R) | a | PASS (a1), witness = the literature table | PASS (a1), witness = the literature table |
| CliMA/ClimaTimeSteppers.jl#64 | R (R) | b | PASS (conditional), literals read as rationals | PASS (conditional), literals read as rationals |
| CliMA/ClimaTimeSteppers.jl#65 | R (R) | a | PASS (a1), witness = the literature table | PASS (a1), witness = the literature table |
| CliMA/ClimaTimeSteppers.jl#65 | R (R) | b | PASS (conditional), literals read as rationals | PASS (conditional), literals read as rationals |
| CliMA/ClimaTimeSteppers.jl#66 | R (R) | a | PASS (a1), witness = the literature table | PASS (a1), witness = the literature table |
| CliMA/ClimaTimeSteppers.jl#66 | R (R) | b | PASS (conditional), literals read as rationals | PASS (conditional), literals read as rationals |
| CliMA/ClimaTimeSteppers.jl#67 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#67 | S (S) | a | PASS by (a1) or (a2) if the certificate's n >= m, else UNKNOWN (no square system) | PASS by (a1) or (a2) if n >= m, else UNKNOWN (no square system); expected UNKNOWN: two implicit stages leave few irrational entries against the order-3 conditions that involve them; n not counted |
| CliMA/ClimaTimeSteppers.jl#67 | S (S) | b | PASS (conditional), every literal in Q(sqrt k) | PASS (conditional), every literal in Q(sqrt 3) |
| CliMA/ClimaTimeSteppers.jl#68 | R (R) | a | PASS (a1), witness = the literature table | PASS (a1), witness = the literature table |
| CliMA/ClimaTimeSteppers.jl#68 | R (R) | b | PASS (conditional), literals read as rationals | PASS (conditional), literals read as rationals |
| CliMA/ClimaTimeSteppers.jl#69 | D (D) | exact | n/a (no prediction) | n/a (no exact table exists in the literature) |
| CliMA/ClimaTimeSteppers.jl#70 | R (R) | a | PASS (a1), witness = the literature table | PASS (a1), witness = the literature table |
| CliMA/ClimaTimeSteppers.jl#70 | R (R) | b | PASS (conditional), literals read as rationals | PASS (conditional), literals read as rationals |
| CliMA/ClimaTimeSteppers.jl#73 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#73 | S (S) | a | PASS by (a1) or (a2) (route not predicted) | PASS by (a1) or (a2) (route not predicted): n = 14 (A_E 3, A_I 5, b_E 3, b_I 3) >= m = 6 |
| CliMA/ClimaTimeSteppers.jl#73 | S (S) | b | PASS (conditional), every literal in Q(sqrt k) | PASS (conditional), every literal in Q(sqrt 2) |
| CliMA/ClimaTimeSteppers.jl#74 | S (S) | exact | n/a (no prediction) | n/a: the literature table is irrational; exact rationals in the source would not be this table (no prediction) |
| CliMA/ClimaTimeSteppers.jl#74 | S (S) | a | PASS by (a1) or (a2) (route not predicted) | PASS by (a1) or (a2) (route not predicted): with rational entries exact, n = 3 (A_I) >= m = 2 (E[I], I[I]); with all entries decimal, n >= 9 >= m = 6 |
| CliMA/ClimaTimeSteppers.jl#74 | S (S) | b | PASS (conditional), every literal in Q(sqrt k) | PASS (conditional), every literal in Q(sqrt 2) |
| CliMA/ClimaTimeSteppers.jl#75 | R (R) | a | PASS (a1), witness = the literature table | PASS (a1), witness = the literature table |
| CliMA/ClimaTimeSteppers.jl#75 | R (R) | b | PASS (conditional), literals read as rationals | PASS (conditional), literals read as rationals |
| CliMA/ClimaTimeSteppers.jl#76 | S (R) | exact | VERIFIED (exact) | VERIFIED (exact) |
| CliMA/ClimaTimeSteppers.jl#76 | S (R) | a | PASS (a1), witness = the literature table | PASS (a1), witness = the literature table |
| CliMA/ClimaTimeSteppers.jl#76 | S (R) | b | PASS (conditional), literals read as rationals | PASS (conditional), literals read as rationals |
| CliMA/ClimaTimeSteppers.jl#77 | D (D) | exact | n/a (no prediction) | n/a (no exact table in the literature) |
| mberto79/XCALibre.jl#0 | X (R) | exact | VERIFIED (exact) | VERIFIED (exact) |
| mberto79/XCALibre.jl#0 | X (R) | a | PASS (a1), witness = the literature table | PASS (a1), witness = the literature table |
| mberto79/XCALibre.jl#0 | X (R) | b | PASS (conditional), literals read as rationals | PASS (conditional), literals read as rationals |
