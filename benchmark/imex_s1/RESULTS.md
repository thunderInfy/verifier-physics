# IMEX stage 1: known-answer ladder run

The pre-registered ladder (benchmark/prereg/20261209T084957Z-prereg-imex-s1-ladder.md) run through
physverify/irk.py, irk_imex.py and irk_recheck.py by `uv run python benchmark/imex_s1/run_ladder.py`. Every row and
its certificate's key fields are in results.json; tests/test_imex_s1_results.py reruns the whole ladder (under a
second) and checks that every row reproduces, and that every string the run builds a table or expectation from is a
verbatim substring of the entry. The entry, benchmark/imex_s1/expected_oracle.py and physverify/ were not edited, and
the run does not import the oracle.

**Result: 1 miss in 129 claims** (ARS443 IMEX order 4, below). Every VERIFIED and REFUTED passed irk_recheck (the
API re-checks before it returns one); the 14 UNKNOWNs are the expected refusals (N6, N7) and limits (G3 and R3 order 6). The 15 recorded values (R(inf) of
every R_INF row, the N7 Sturm counts, the C4 cancelled factor) all equal the entry's.

## Run order (entry (i))

Each group's rows were written to results.json before the next group started.

| group | started (UTC) | finished (UTC) |
|---|---|---|
| negatives N1-N7 | 2026-12-09T09:35:01.557 | 09:35:01.609 |
| mutants M1-M11, M4b and controls C1-C4 | 09:35:01.610 | 09:35:01.850 |
| positives (e) | 09:35:01.854 | 09:35:02.071 |

Run time: 0.5 s for the whole ladder.

## How the run reads the entry

- Tables, constants, perturbations and expectations are parsed from strings copied verbatim from the entry.
- Each constant's polynomial is divided by its leading coefficient (irk.make_field takes a monic m; same root, same
  field), e.g. g2 is passed as x^2 - 2x + 1/2. The closed intervals of (c) are passed as irk's (lo, hi]; no endpoint
  is a root.
- Algebraic entries are reduced to power-basis coordinates with our own Fraction arithmetic in run_ladder.py (not
  physverify's). A check on that reduction: the P, Q, F and R(inf) that irk.py computes for every positive table
  equal the ones the entry states in (d).
- "c_E = c_I" has no claim kind. It is read from certificate["c"] of irk_imex.imex_order(..., check_c=True); the
  named stage is the first index where the two differ.
- The entry's tree names are compared after sorting children ([t,[t]] is physverify's [[t],t]). "Any order-n tree"
  is checked by the tree's vertex count.
- The L-stable claims of the positives IM, TR and G2 are run once, as N3, N2 and N3 (the entry points (e) to them).
- MATCH needs the verdict and, for a REFUTED, the named condition (verdict code POLE / AXIS / R_INF, failing tree,
  or stage) to be in the entry's set; for an expected UNKNOWN, the refusal code. "Stiffly accurate: no" is graded as
  REFUTED of the stiffly-accurate claim.

## The miss

**ARS443 IMEX order 4.** Expected UNKNOWN (limit: IMEX order conditions are generated up to order 3 in stage 1,
entry (a), DESIGN_IMEX.md decision 4). Got REFUTED at the coloured tree E[E,E,E], residual -1/36.
Diagnosis: on the checker's side, a scope mismatch. irk_imex.imex_order accepts p up to rk_box.MAX_ORDER = 5 (its
coloured-tree count table runs to order 5), not to the design's 3, so it decides a claim stage 1 was meant to call a
limit. The verdict is right as mathematics: E[E,E,E] is sum b_E,i c_E,i^3 = 1/4, and with b_E = (1/4, 7/4, 3/4, -7/4,
0), c_E = (0, 1/2, 2/3, 1/2, 1) the sum is 2/9, a residual of -1/36 (checked by hand). The oracle also finds order-4
bicoloured conditions failing (entry (e)). This is a miss under rule (j) all the same. It is not fixed here. One fix
is to cap imex_order at 3 for stage 1; the other is a dated entry that moves the IMEX limit to 5. Whichever the team
picks, it has to be stated before any further run.

## A note that is not a miss

N7(d) (x^5 - 2): the entry expects "degree 5 > 3"; physverify refuses with FIELD_DEGREE "deg m = 5 > 4" (its
MAX_FIELD_DEGREE is 4, entry (c) says degree <= 3). The named reason is the degree, as expected, so the row matches,
but the two bounds differ. No ladder constant has degree 4, so the difference changes no verdict here.

## Every row

| # | label | claim | expected | actual | result |
|---|---|---|---|---|---|
| 1 | N1 A-stable | a_stable | REFUTED (AXIS) | REFUTED (AXIS) | MATCH |
| 2 | N1 L-stable | l_stable | REFUTED (AXIS) | REFUTED (AXIS) | MATCH |
| 3 | N2 TR L-stable | l_stable | REFUTED (R_INF) | REFUTED (R_INF) | MATCH |
| 4 | N3 IM L-stable | l_stable | REFUTED (R_INF) | REFUTED (R_INF) | MATCH |
| 5 | N3 G2 L-stable | l_stable | REFUTED (R_INF) | REFUTED (R_INF) | MATCH |
| 6 | N3 G3 L-stable | l_stable | REFUTED (R_INF) | REFUTED (R_INF) | MATCH |
| 7 | N4 IM order 3 | order p=3 | REFUTED ([t,t] or [[t]]) | REFUTED ([[t]]) | MATCH |
| 8 | N5 BE order 2 | order p=2 | REFUTED ([t]) | REFUTED ([t]) | MATCH |
| 9 | N5 TR order 3 | order p=3 | REFUTED ([t,t] or [[t]]) | REFUTED ([[t]]) | MATCH |
| 10 | N5 R2 order 4 | order p=4 | REFUTED (any order 4) | REFUTED ([[[t]]]) | MATCH |
| 11 | N5 G2 order 5 | order p=5 | REFUTED (any order 5) | REFUTED ([[[[t]]]]) | MATCH |
| 12 | N5 SD2 order 3 | order p=3 | REFUTED ([t,t] or [[t]]) | REFUTED ([[t]]) | MATCH |
| 13 | N5 SD3 order 4 | order p=4 | REFUTED (any order 4) | REFUTED ([[[t]]]) | MATCH |
| 14 | N5 ARS443 implicit order 4 | order p=4 on A_I | REFUTED (any order 4) | REFUTED ([[[t]]]) | MATCH |
| 15 | N5 ARS222 IMEX order 3 | imex_order p=3 | REFUTED (any order 3) | REFUTED (E[E,E]) | MATCH |
| 16 | N6 BDF2 | refuse | UNKNOWN (OUT_OF_SCOPE_MULTISTEP) | UNKNOWN (OUT_OF_SCOPE_MULTISTEP) | MATCH |
| 17 | N6 ROS2 | refuse | UNKNOWN (OUT_OF_SCOPE_ROSENBROCK) | UNKNOWN (OUT_OF_SCOPE_ROSENBROCK) | MATCH |
| 18 | N6 Newton tolerance | refuse | UNKNOWN (OUT_OF_SCOPE_SOLVER_TOLERANCE) | UNKNOWN (OUT_OF_SCOPE_SOLVER_TOLERANCE) | MATCH |
| 19 | N6 parametrised-family order | parametrised_order | UNKNOWN (OUT_OF_SCOPE_PARAMETRISED_FAMILY) | UNKNOWN (OUT_OF_SCOPE_PARAMETRISED_FAMILY) | MATCH |
| 20 | N7(a) field | field | UNKNOWN (FIELD_REDUCIBLE) | UNKNOWN (FIELD_REDUCIBLE) | MATCH |
| 21 | N7(a) table on it (BE, order 1) | field_table | UNKNOWN (FIELD_REDUCIBLE) | UNKNOWN (FIELD_REDUCIBLE) | MATCH |
| 22 | N7(b) field | field | UNKNOWN (FIELD_INTERVAL) | UNKNOWN (FIELD_INTERVAL) | MATCH |
| 23 | N7(b) table on it (BE, order 1) | field_table | UNKNOWN (FIELD_INTERVAL) | UNKNOWN (FIELD_INTERVAL) | MATCH |
| 24 | N7(c) field | field | UNKNOWN (FIELD_INTERVAL) | UNKNOWN (FIELD_INTERVAL) | MATCH |
| 25 | N7(c) table on it (BE, order 1) | field_table | UNKNOWN (FIELD_INTERVAL) | UNKNOWN (FIELD_INTERVAL) | MATCH |
| 26 | N7(d) field | field | UNKNOWN (FIELD_DEGREE) | UNKNOWN (FIELD_DEGREE) | MATCH |
| 27 | N7(d) table on it (BE, order 1) | field_table | UNKNOWN (FIELD_DEGREE) | UNKNOWN (FIELD_DEGREE) | MATCH |
| 28 | M1 order 3 | order p=3 on A_I; A_I[3][2]: 1/6 -> 103/600 | REFUTED ([t]) | REFUTED ([t]) | MATCH |
| 29 | M1 A-stable | a_stable on A_I; A_I[3][2]: 1/6 -> 103/600 | REFUTED (AXIS) | REFUTED (AXIS) | MATCH |
| 30 | M1 L-stable | l_stable on A_I; A_I[3][2]: 1/6 -> 103/600 | REFUTED (AXIS) | REFUTED (AXIS) | MATCH |
| 31 | M1 stiffly accurate | stiffly_accurate on A_I; A_I[3][2]: 1/6 -> 103/600 | VERIFIED | VERIFIED | MATCH |
| 32 | M2 L-stable | l_stable; A[2][1]: 3/4 -> 19/25 | REFUTED (R_INF) | REFUTED (R_INF) | MATCH |
| 33 | M2 A-stable | a_stable; A[2][1]: 3/4 -> 19/25 | VERIFIED | VERIFIED | MATCH |
| 34 | M2 order 3 | order p=3; A[2][1]: 3/4 -> 19/25 | REFUTED ([t]) | REFUTED ([t]) | MATCH |
| 35 | M2 stiffly accurate | stiffly_accurate; A[2][1]: 3/4 -> 19/25 | REFUTED | REFUTED (1) | MATCH |
| 36 | M3 L-stable | l_stable on A_I; A_I[5][2]: 3/2 -> 151/100 | REFUTED (R_INF) | REFUTED (R_INF) | MATCH |
| 37 | M3 A-stable | a_stable on A_I; A_I[5][2]: 3/2 -> 151/100 | VERIFIED | VERIFIED | MATCH |
| 38 | M3 order 3 | order p=3 on A_I; A_I[5][2]: 3/2 -> 151/100 | REFUTED ([t]) | REFUTED ([t]) | MATCH |
| 39 | M3 stiffly accurate | stiffly_accurate on A_I; A_I[5][2]: 3/2 -> 151/100 | REFUTED | REFUTED (2) | MATCH |
| 40 | M4 A-stable | a_stable on A_I; A_I[3][5]: 0 -> -1/4 | REFUTED (POLE) | REFUTED (POLE) | MATCH |
| 41 | M4 L-stable | l_stable on A_I; A_I[3][5]: 0 -> -1/4 | REFUTED (POLE) | REFUTED (POLE) | MATCH |
| 42 | M4 order 3 | order p=3 on A_I; A_I[3][5]: 0 -> -1/4 | REFUTED ([t]) | REFUTED ([t]) | MATCH |
| 43 | M4 stiffly accurate | stiffly_accurate on A_I; A_I[3][5]: 0 -> -1/4 | VERIFIED | VERIFIED | MATCH |
| 44 | M4b A-stable | a_stable; A[1][1]: 1 -> -1/100 | REFUTED (POLE) | REFUTED (POLE) | MATCH |
| 45 | M4b L-stable | l_stable; A[1][1]: 1 -> -1/100 | REFUTED (POLE) | REFUTED (POLE) | MATCH |
| 46 | M4b order 1 | order p=1; A[1][1]: 1 -> -1/100 | VERIFIED | VERIFIED | MATCH |
| 47 | M4b stiffly accurate | stiffly_accurate; A[1][1]: 1 -> -1/100 | REFUTED | REFUTED (1) | MATCH |
| 48 | M5 A-stable | a_stable; A[1][1]: 1/2 -> 49/100 | REFUTED (AXIS) | REFUTED (AXIS) | MATCH |
| 49 | M5 order 2 | order p=2; A[1][1]: 1/2 -> 49/100 | REFUTED ([t]) | REFUTED ([t]) | MATCH |
| 50 | M5 L-stable | l_stable; A[1][1]: 1/2 -> 49/100 | REFUTED (AXIS) | REFUTED (AXIS) | MATCH |
| 51 | M6 A-stable | a_stable; A[1][1]: 1/4 -> 6/25 | REFUTED (AXIS) | REFUTED (AXIS) | MATCH |
| 52 | M6 order 4 | order p=4; A[1][1]: 1/4 -> 6/25 | REFUTED ([t]) | REFUTED ([t]) | MATCH |
| 53 | M7 order 3 | order p=3; A[2][1]: (1 - g3)/2 -> (1 - g3)/2 + 1/100 | REFUTED ([t]) | REFUTED ([t]) | MATCH |
| 54 | M7 A-stable | a_stable; A[2][1]: (1 - g3)/2 -> (1 - g3)/2 + 1/100 | REFUTED (AXIS) | REFUTED (AXIS) | MATCH |
| 55 | M7 L-stable | l_stable; A[2][1]: (1 - g3)/2 -> (1 - g3)/2 + 1/100 | REFUTED (AXIS) | REFUTED (AXIS) | MATCH |
| 56 | M7 stiffly accurate | stiffly_accurate; A[2][1]: (1 - g3)/2 -> (1 - g3)/2 + 1/100 | VERIFIED | VERIFIED | MATCH |
| 57 | M8 explicit order 2 | order p=2 on A_E; A_E[3][1]: d -> d + 1/100 | VERIFIED | VERIFIED | MATCH |
| 58 | M8 implicit order 2 | order p=2 on A_I; A_E[3][1]: d -> d + 1/100 | VERIFIED | VERIFIED | MATCH |
| 59 | M8 IMEX order 2 | imex_order p=2; A_E[3][1]: d -> d + 1/100 | REFUTED (I[E]) | REFUTED (I[E]) | MATCH |
| 60 | M9 c_E = c_I | c_equal; A_E[2][1]: 1/2 -> 51/100 | REFUTED (2) | REFUTED (2) | MATCH |
| 61 | M9 IMEX order 3 | imex_order p=3; A_E[2][1]: 1/2 -> 51/100 | REFUTED (E[E] or I[E]) | REFUTED (E[E]) | MATCH |
| 62 | M9 explicit order 3 | order p=3 on A_E; A_E[2][1]: 1/2 -> 51/100 | REFUTED ([t]) | REFUTED ([t]) | MATCH |
| 63 | M10 explicit order 3 | order p=3 on A_E; A_E[5][1]: 1/4 -> 13/50 | VERIFIED | VERIFIED | MATCH |
| 64 | M10 implicit order 3 | order p=3 on A_I; A_E[5][1]: 1/4 -> 13/50 | VERIFIED | VERIFIED | MATCH |
| 65 | M10 IMEX order 3 | imex_order p=3; A_E[5][1]: 1/4 -> 13/50 | REFUTED (I[E]) | REFUTED (I[E]) | MATCH |
| 66 | M10 c_E = c_I | c_equal; A_E[5][1]: 1/4 -> 13/50 | REFUTED (5) | REFUTED (5) | MATCH |
| 67 | M11 order 3 | order p=3; A[2][1]: 3/4 -> 3/4 + 2^-60 | REFUTED ([t]) | REFUTED ([t]) | MATCH |
| 68 | M11 L-stable | l_stable; A[2][1]: 3/4 -> 3/4 + 2^-60 | REFUTED (R_INF) | REFUTED (R_INF) | MATCH |
| 69 | M11 A-stable | a_stable; A[2][1]: 3/4 -> 3/4 + 2^-60 | VERIFIED | VERIFIED | MATCH |
| 70 | M11 stiffly accurate | stiffly_accurate; A[2][1]: 3/4 -> 3/4 + 2^-60 | REFUTED | REFUTED (1) | MATCH |
| 71 | C1 A-stable | a_stable; A[1][1]: 1/2 -> 51/100 | VERIFIED | VERIFIED | MATCH |
| 72 | C1 L-stable | l_stable; A[1][1]: 1/2 -> 51/100 | REFUTED (R_INF) | REFUTED (R_INF) | MATCH |
| 73 | C1 order 2 | order p=2; A[1][1]: 1/2 -> 51/100 | REFUTED ([t]) | REFUTED ([t]) | MATCH |
| 74 | C2 A-stable | a_stable; A[1][1]: 1/4 -> 13/50 | VERIFIED | VERIFIED | MATCH |
| 75 | C2 L-stable | l_stable; A[1][1]: 1/4 -> 13/50 | REFUTED (R_INF) | REFUTED (R_INF) | MATCH |
| 76 | C3 A-stable | a_stable | REFUTED (POLE) | REFUTED (POLE) | MATCH |
| 77 | C4 order 3 | order p=3 on A_I; A_I[1][1]: 0 -> -1/100 | VERIFIED | VERIFIED | MATCH |
| 78 | C4 A-stable (+ cancelled gcd 1 + z/100) | a_stable on A_I; A_I[1][1]: 0 -> -1/100 | VERIFIED | VERIFIED | MATCH |
| 79 | C4 L-stable (+ cancelled gcd 1 + z/100) | l_stable on A_I; A_I[1][1]: 0 -> -1/100 | VERIFIED | VERIFIED | MATCH |
| 80 | C4 stiffly accurate | stiffly_accurate on A_I; A_I[1][1]: 0 -> -1/100 | VERIFIED | VERIFIED | MATCH |
| 81 | BE order 1 | order p=1 | VERIFIED | VERIFIED | MATCH |
| 82 | BE A-stable | a_stable | VERIFIED | VERIFIED | MATCH |
| 83 | BE L-stable | l_stable | VERIFIED | VERIFIED | MATCH |
| 84 | BE stiffly accurate | stiffly_accurate | VERIFIED | VERIFIED | MATCH |
| 85 | IM order 2 | order p=2 | VERIFIED | VERIFIED | MATCH |
| 86 | IM A-stable | a_stable | VERIFIED | VERIFIED | MATCH |
| 87 | IM stiffly accurate | stiffly_accurate | REFUTED | REFUTED (1) | MATCH |
| 88 | TR order 2 | order p=2 | VERIFIED | VERIFIED | MATCH |
| 89 | TR A-stable | a_stable | VERIFIED | VERIFIED | MATCH |
| 90 | TR stiffly accurate | stiffly_accurate | VERIFIED | VERIFIED | MATCH |
| 91 | G2 order 4 | order p=4 | VERIFIED | VERIFIED | MATCH |
| 92 | G2 A-stable | a_stable | VERIFIED | VERIFIED | MATCH |
| 93 | G2 stiffly accurate | stiffly_accurate | REFUTED | REFUTED (1 or 2) | MATCH |
| 94 | R2 order 3 | order p=3 | VERIFIED | VERIFIED | MATCH |
| 95 | R2 A-stable | a_stable | VERIFIED | VERIFIED | MATCH |
| 96 | R2 L-stable | l_stable | VERIFIED | VERIFIED | MATCH |
| 97 | R2 stiffly accurate | stiffly_accurate | VERIFIED | VERIFIED | MATCH |
| 98 | SD2 order 2 | order p=2 | VERIFIED | VERIFIED | MATCH |
| 99 | SD2 A-stable | a_stable | VERIFIED | VERIFIED | MATCH |
| 100 | SD2 L-stable | l_stable | VERIFIED | VERIFIED | MATCH |
| 101 | SD2 stiffly accurate | stiffly_accurate | VERIFIED | VERIFIED | MATCH |
| 102 | SD3 order 3 | order p=3 | VERIFIED | VERIFIED | MATCH |
| 103 | SD3 A-stable | a_stable | VERIFIED | VERIFIED | MATCH |
| 104 | SD3 L-stable | l_stable | VERIFIED | VERIFIED | MATCH |
| 105 | SD3 stiffly accurate | stiffly_accurate | VERIFIED | VERIFIED | MATCH |
| 106 | G3 order 5 | order p=5 | VERIFIED | VERIFIED | MATCH |
| 107 | G3 order 6 | order p=6 | UNKNOWN (LIMIT) | UNKNOWN (LIMIT) | MATCH |
| 108 | G3 A-stable | a_stable | VERIFIED | VERIFIED | MATCH |
| 109 | G3 stiffly accurate | stiffly_accurate | REFUTED | REFUTED (1 or 2 or 3) | MATCH |
| 110 | R3 order 5 | order p=5 | VERIFIED | VERIFIED | MATCH |
| 111 | R3 order 6 | order p=6 | UNKNOWN (LIMIT) | UNKNOWN (LIMIT) | MATCH |
| 112 | R3 A-stable | a_stable | VERIFIED | VERIFIED | MATCH |
| 113 | R3 L-stable | l_stable | VERIFIED | VERIFIED | MATCH |
| 114 | R3 stiffly accurate | stiffly_accurate | VERIFIED | VERIFIED | MATCH |
| 115 | ARS222 implicit order 2 | order p=2 on A_I | VERIFIED | VERIFIED | MATCH |
| 116 | ARS222 explicit order 2 | order p=2 on A_E | VERIFIED | VERIFIED | MATCH |
| 117 | ARS222 IMEX order 2 | imex_order p=2 | VERIFIED | VERIFIED | MATCH |
| 118 | ARS222 c_E = c_I | c_equal | VERIFIED | VERIFIED | MATCH |
| 119 | ARS222 A-stable | a_stable on A_I | VERIFIED | VERIFIED | MATCH |
| 120 | ARS222 L-stable | l_stable on A_I | VERIFIED | VERIFIED | MATCH |
| 121 | ARS222 stiffly accurate | stiffly_accurate on A_I | VERIFIED | VERIFIED | MATCH |
| 122 | ARS443 implicit order 3 | order p=3 on A_I | VERIFIED | VERIFIED | MATCH |
| 123 | ARS443 explicit order 3 | order p=3 on A_E | VERIFIED | VERIFIED | MATCH |
| 124 | ARS443 IMEX order 3 | imex_order p=3 | VERIFIED | VERIFIED | MATCH |
| 125 | ARS443 IMEX order 4 | imex_order p=4 | UNKNOWN (LIMIT) | REFUTED (E[E,E,E]) | MISS |
| 126 | ARS443 c_E = c_I | c_equal | VERIFIED | VERIFIED | MATCH |
| 127 | ARS443 A-stable | a_stable on A_I | VERIFIED | VERIFIED | MATCH |
| 128 | ARS443 L-stable | l_stable on A_I | VERIFIED | VERIFIED | MATCH |
| 129 | ARS443 stiffly accurate | stiffly_accurate on A_I | VERIFIED | VERIFIED | MATCH |
