# STEP 2 rerun after A6 mutation round 2 (entry 20261211T204516Z)

v4+A6 (dispatch_unique.py, unchanged by the round) rerun on every existing set and compared item by item with main's A6 records in out/a6/ (toys_a6.json, c3.json, frozen_toys.json, r2.json). Regenerate: the phases of `benchmark/ec_s4/v4/step2_a6r2.py`.

## Toy sets (v4+A6)

| set | toys | as expected now | as expected in main's record | crash | changed vs main's record |
|---|---|---|---|---|---|
| a6 | 33 | 31 | 31 | 0 | 0 |
| a3 | 51 | 51 | 51 | 0 | 0 |
| a2gap | 4 | 4 | 4 | 0 | 0 |
| a2 | 43 | 42 | 42 | 0 | 0 |
| a1 | 53 | 53 | 53 | 0 | 0 |
| a5 | 23 | 22 | 22 | 0 | 0 |
| a3prime | 37 | 37 | 37 | 0 | 0 |

## C3

189 cases; cases 189, false_VERIFIED_counted 0, false_VERIFIED_reader_alone 0, false_REFUTED_counted 0, false_REFUTED_reader_alone 0, crash 0, changed_vs_main_v4 1, tags_only 0, crash_main 0, a6_states {'inactive': 188, 'refused': 1}.
Changed vs main's record (verdict, reason, tags, a6 state): 0.

## Frozen toy files

58 rows, crash 0, changed vs main's record: 0.

## Mutation round 2 batches A, B, C

| batch | cases | outcomes | changed vs main's v4 | same as main's A6 record (cases, outcomes, truth x verdict, tags, change list) |
|---|---|---|---|---|
| A | 3326 | {'ok': 2278, 'unknown_ok': 972, 'unknown_ec': 70, 'undecided': 6} | 0 | cases, outcomes, truth_x_verdict, tag_counts, changed_vs_main_v4 |
| B | 1975 | {'ok': 1345, 'unknown_ec': 13, 'unknown_ok': 617} | 0 | cases, outcomes, truth_x_verdict, tag_counts, changed_vs_main_v4 |
| C | 1703 | {'ok': 1236, 'unknown_ok': 434, 'unknown_ec': 32, 'undecided': 1} | 0 | cases, outcomes, truth_x_verdict, tag_counts, changed_vs_main_v4 |

**Items that differ from main's A6 records: 0.**

## Notes (written after the runs)

- Round-2 toys R1-R16: 16/16 as expected with v4+A6 on the first run (out/a6/r2/TOYS_A6R2.md); mutation round 35 of 35 killed, 0 equivalent, 0 open, each round-1 survivor killed by the toy the entry planned for it (out/a6/A6_MUTATION_R2.md). No reader bug: no false VERIFIED, VERIFIED-UNDER or REFUTED and no crash of v4+A6 on any toy; Julia agrees with all 6 A6 picks of the round-2 toys.
- Two predictions of the entry did not hold; both are about the comparison readers or Julia, not v4+A6, and are reported, not re-expected. (1) R10 diagonal_variable: the entry predicted the frozen reader (and main's v4) give a false VERIFIED by reading the diagonal method. They do read it (the frozen resolve treats the unbounded T as untyped), but then refuse `equations.gamma` read through a parameter typed by a type variable: UNKNOWN (external call: field equations.gamma (argument type None)). So there is no false verdict there, only a pick Julia would not make. (2) R8 interpolated_signature: Julia fails to load the file as expected, but the entry also expected which() to fail; the module keeps the E1D method defined before the bad line, so which() finds it (src/equations.jl:5).
- R8 kills macro_made_trusted only with text Julia does not load. The entry argues that on loadable packages the mutant is equivalent (c5 refuses every call of a function with a macro-made method first); we count it killed because the reader reads that text and the mutant gives a false VERIFIED on it.
- Over-refusals the round pins (truth VERIFIED, or Julia picks a unique method; A6 gives UNKNOWN by its rules): R1 (two-line forward declaration, already reported in STEP2_A6.md), R3, R4, R5, R6 (coarse c2 / c3 / c4 / c5), R11 (argument declared Float64 read as a real scalar of unfixed float type), R12, R13 (scan-phase argument type unknown or abstract), R14 (Base type outside A6's supertype table).

