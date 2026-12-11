# Reader v4 STEP 2 regression after A1 round 3 (entry 20261211T083105Z, item 8)

The pre-pass changed (rules (a) and (b) of the round-3 entry), so every set was re-run with v4 = tripwire_v4 + the
changed muladd_prepass.py + the v4 reader (tree 78c16a76, unchanged). Records in this directory; the round-1/2 records
in out/ (TOYS.md, toys.json, STEP2.md, c3.json, r2.json, frozen_toys_a1.json, reader_tests.json) are not overwritten.
"Previous v4" = out/toys.json and out/c3.json as committed before round 3. out/r3/prefix/ is the toy run before the code
change (50/53 A1 toys; T28, T29, M24 failing: the bug the entry records).

| set | cases | false VERIFIED | false REFUTED | crash | changed vs frozen | changed vs previous v4 |
|---|---|---|---|---|---|---|
| A1 toys (38 earlier + 15 round 3) | 53 | 0 | 0 | 0 | 30 (all expected; TOYS.md) | 0 of the 31 in out/toys.json (verdict, reason, tags, pre-pass state) |
| A5 toys | 23 | 0 | 0 | 0 | 23 (as at A5) | 0 |
| A3' toys | 37 | 0 | 0 | 0 | 0 | 0 |
| frozen reader's @muladd / @fastmath toy files | 12 | - | - | 0 | 0 | - |
| frozen reader's own tests on the v4 reader modules | 272 passed | - | - | - | 0 failing | - |
| C3 round, through the pre-pass | 189 | 0; 0 | 0; 0 | 0 | 0 | 0 (rows identical to out/c3.json) |
| mutation round 2, batch A | 3326 | 0 | 0 | 0 | 0 | 0 |
| mutation round 2, batch B | 1975 | 0 | 0 | 0 | 0 | 0 |
| mutation round 2, batch C | 1703 | 0 | 0 | 0 | 0 | 0 |

A1 toys: 53 / 53 as expected (frozen expectations included). A5 toy M2 still differs from its expectation in the
reason code only (UNKNOWN as expected), as at A5. Pre-pass state on A5, A3', C3, round 2: inactive everywhere (no
`@muladd` macro), so rule (b) cannot move them. `step2.py c3` prints every C3 id as "changed vs the previous c3.json";
that comparison drops the `a1` field from the new rows only, so it never matches. The rows are byte-for-byte equal
(tests/test_ec_s4_v4_a1_r3.py checks it).

Mutation round 3: out/PREPASS_MUTATION_R3.md, 30 of 31 killed; r3_guard_off survives, as the entry predicted.

Regenerate: `sh`-run, in order, `run_toys_v4.py --out out/r3`, `step2.py reader-tests|c3|frozen-toys --outdir out/r3`,
`step2.py r2 --batch A|B|C --out W/r2_<B>.jsonl`, `step2.py r2-compare --work W --outdir out/r3` (seed out/r3 with
out/toys.json and out/c3.json first, for the previous-state columns).
