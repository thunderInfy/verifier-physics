# IMEX stage 1: known-answer ladder, run 2

Second run, after the checker was capped at IMEX order 3 (erratum entry benchmark/prereg/20261209T102918Z-erratum-imex-s1-ladder.md). The first run's 1 miss stands in RESULTS.md.

This is a second run after a fix (not a fresh blind test). The whole ladder (benchmark/prereg/20261209T084957Z-prereg-imex-s1-ladder.md) was run again from scratch by `uv run python benchmark/imex_s1/run_ladder.py --run 2`, in the entry's order (negatives, then mutants and controls, then positives), each group written to results_run2.json before the next started. The entry, benchmark/imex_s1/expected_oracle.py and the transcription in run_ladder.py are those of run 1; the one change to physverify/ is irk_imex.IMEX_MAX_ORDER = 3. This file is generated from results_run2.json by run_ladder.py; tests/test_imex_s1_results.py reruns the ladder and checks that every row reproduces (it does not assert zero misses).

**Result: 0 misses in 129 claims.**

Rows whose verdict, named condition or result differ from run 1: 1.
- ARS443 IMEX order 4: run 1 REFUTED (E[E,E,E]) (MISS), run 2 UNKNOWN (LIMIT) (MATCH); reason: order 4: IMEX order is decided for 1..3 (stage-1 scope limit 3)

## Run order (entry (i))

| group | started (UTC) | finished (UTC) |
|---|---|---|
| negatives N1-N7 | 2026-12-09T10:30:54.993+00:00 | 2026-12-09T10:30:55.055+00:00 |
| mutants M1-M11, M4b and controls C1-C4 | 2026-12-09T10:30:55.057+00:00 | 2026-12-09T10:30:55.297+00:00 |
| positives (e) | 2026-12-09T10:30:55.301+00:00 | 2026-12-09T10:30:55.483+00:00 |

Run time: 0.5 s for the whole ladder.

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
| 125 | ARS443 IMEX order 4 | imex_order p=4 | UNKNOWN (LIMIT) | UNKNOWN (LIMIT) | MATCH |
| 126 | ARS443 c_E = c_I | c_equal | VERIFIED | VERIFIED | MATCH |
| 127 | ARS443 A-stable | a_stable on A_I | VERIFIED | VERIFIED | MATCH |
| 128 | ARS443 L-stable | l_stable on A_I | VERIFIED | VERIFIED | MATCH |
| 129 | ARS443 stiffly accurate | stiffly_accurate on A_I | VERIFIED | VERIFIED | MATCH |
