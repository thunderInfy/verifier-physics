# J0b on the stored round 2

J0b (`j0b_gate.py`, amendment 20261212T124723Z; window for this run: amendment 20261212T165145Z) on every yes of the three stacks of the stored round 2 (`out/r2_stored/run/<stack>.jsonl`), the case files materialised and each compared with the manifest's sha256 (`r2_stored_j0b.py`). Before = J0 on the same rows (`run/j0/gated.json`). A precondition, NOT a proof: J0b runs each flux at 28 fixed points per system, at every orientation 1..d or at a fixed list of normals, and compares with the reader's exact reading there; other points, normals, gamma / gravity / velocity values and callee-level method choice are not checked. A new run on regenerated cases; we cannot show the bytes equal those of the original in-memory run, so this does not re-label it.

VERIFIED-UNDER (every count and row below; reporting rule, amendment 20261211T134848Z part 5): hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error bound would be its own amendment)

Counts are CASES, rows in brackets; a case = (set, id). Per stack a case has one row; over all stacks a case is counted under an outcome if at least one of its rows has it (so outcome columns can sum to more than the yes cases).

Julia per row: Julia 1.10.14 / StaticArrays 1.9.26 (recorded by the run): 2889 rows

Call form and equations type per row from the row's own stack's reading (J0b part 5): 0 rows (0 cases) are called differently than an a6-first choice would call them.

## Per stack

| | yes | J0 kept | J0b kept | J0 refused by reason | J0b refused by reason |
|---|---|---|---|---|---|
| a6 | 963 (963) | 162 (162) | 963 (963) | no points 768 (768), threw MethodError 33 (33) | - |
| a4 | 963 (963) | 162 (162) | 963 (963) | no points 768 (768), threw MethodError 33 (33) | - |
| frozen | 963 (963) | 162 (162) | 963 (963) | no points 768 (768), threw MethodError 33 (33) | - |
| all stacks | 963 (2889) | 162 (486) | 963 (2889) | no points 768 (2304), threw MethodError 33 (99) | - |

## Per system (all stacks)

| | yes | J0 kept | J0b kept | J0 refused by reason | J0b refused by reason |
|---|---|---|---|---|---|
| burgers | 62 (186) | 29 (87) | 62 (186) | threw MethodError 33 (99) | - |
| euler1d | 133 (399) | 133 (399) | 133 (399) | - | - |
| euler2d | 293 (879) | 0 (0) | 293 (879) | no points 293 (879) | - |
| euler3d | 284 (852) | 0 (0) | 284 (852) | no points 284 (852) | - |
| swe1d | 58 (174) | 0 (0) | 58 (174) | no points 58 (174) | - |
| swe2d | 133 (399) | 0 (0) | 133 (399) | no points 133 (399) | - |

## Per stack and system

| | yes | J0 kept | J0b kept | J0 refused by reason | J0b refused by reason |
|---|---|---|---|---|---|
| a6 / burgers | 62 (62) | 29 (29) | 62 (62) | threw MethodError 33 (33) | - |
| a6 / euler1d | 133 (133) | 133 (133) | 133 (133) | - | - |
| a6 / euler2d | 293 (293) | 0 (0) | 293 (293) | no points 293 (293) | - |
| a6 / euler3d | 284 (284) | 0 (0) | 284 (284) | no points 284 (284) | - |
| a6 / swe1d | 58 (58) | 0 (0) | 58 (58) | no points 58 (58) | - |
| a6 / swe2d | 133 (133) | 0 (0) | 133 (133) | no points 133 (133) | - |
| a4 / burgers | 62 (62) | 29 (29) | 62 (62) | threw MethodError 33 (33) | - |
| a4 / euler1d | 133 (133) | 133 (133) | 133 (133) | - | - |
| a4 / euler2d | 293 (293) | 0 (0) | 293 (293) | no points 293 (293) | - |
| a4 / euler3d | 284 (284) | 0 (0) | 284 (284) | no points 284 (284) | - |
| a4 / swe1d | 58 (58) | 0 (0) | 58 (58) | no points 58 (58) | - |
| a4 / swe2d | 133 (133) | 0 (0) | 133 (133) | no points 133 (133) | - |
| frozen / burgers | 62 (62) | 29 (29) | 62 (62) | threw MethodError 33 (33) | - |
| frozen / euler1d | 133 (133) | 133 (133) | 133 (133) | - | - |
| frozen / euler2d | 293 (293) | 0 (0) | 293 (293) | no points 293 (293) | - |
| frozen / euler3d | 284 (284) | 0 (0) | 284 (284) | no points 284 (284) | - |
| frozen / swe1d | 58 (58) | 0 (0) | 58 (58) | no points 58 (58) | - |
| frozen / swe2d | 133 (133) | 0 (0) | 133 (133) | no points 133 (133) | - |

## Yes rows J0b refuses on the differential (false-yes candidates): 0 rows, 0 cases

None.

Yes rows J0b keeps on a case labelled not EC / error: 0 rows (0 cases).

J0b outcome by truth label (rows): a4 kept / EC: 963; a6 kept / EC: 963; frozen kept / EC: 963.

## The burgers_n cases (J0's MethodError harness fault): 33 cases (99 rows)

J0 -> J0b (call form J0b used): J0: threw MethodError -> kept (normal): 99 rows.

## Rows whose outcome changed: 2403 rows, 801 cases

| system | form | J0 | J0b | rows |
|---|---|---|---|---|
| burgers | normal | J0: threw MethodError | kept | 99 |
| euler2d | normal | J0: no points | kept | 414 |
| euler2d | orientation | J0: no points | kept | 465 |
| euler3d | normal | J0: no points | kept | 426 |
| euler3d | orientation | J0: no points | kept | 426 |
| swe1d | orientation | J0: no points | kept | 174 |
| swe2d | normal | J0: no points | kept | 183 |
| swe2d | orientation | J0: no points | kept | 216 |

Rows whose reader verdict now differs from the stored run's: 0.
