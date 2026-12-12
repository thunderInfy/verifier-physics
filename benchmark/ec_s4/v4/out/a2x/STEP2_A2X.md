# STEP 2 after A2 condition (viii) (rebound index name): new svector_ctor.py against main's

Entry 20261211T212426Z part 7(c), with 20261211T212939Z and 20261211T213146Z. new = this tree's svector_ctor.py; main = svector_ctor.py at ac4dd8e3 (main when the entry was written), put first on sys.path in its own process; everything else (reader tree 78c16a76, muladd_prepass, evalpoly_sum, dispatch_unique, overload_a4, tripwire_v4) is the same file in both. a6 stack = tripwire_v4 + dispatch_unique (main's full v4); a4 stack = overload_a4 (judge_package, check_key, combine). viii = cases where A2 recorded failure (viii). Regenerate: the phases in step2_a2x.py's docstring.

| set | stack | cases | verdict/reason changed | tags only | (viii) fired (new / main) | crash |
|---|---|---|---|---|---|---|
| toys a2x | a6 | 30 | 14 | 0 | 15 / 0 | 0 |
| toys a2gap | a6 | 4 | 0 | 0 | 0 / 0 | 0 |
| toys a2 | a6 | 43 | 0 | 0 | 0 / 0 | 0 |
| toys a1 | a6 | 53 | 0 | 0 | 0 / 0 | 0 |
| toys a5 | a6 | 23 | 0 | 0 | 0 / 0 | 0 |
| toys a3prime | a6 | 37 | 0 | 0 | 0 / 0 | 0 |
| toys a3 | a6 | 51 | 0 | 0 | 0 / 0 | 0 |
| toys a6 | a6 | 33 | 0 | 0 | 0 / 0 | 0 |
| toys a4 | a4 | 41 | 0 | 0 | 0 / 0 | 0 |
| toys a4n | a4 | 24 | 0 | 0 | 0 / 0 | 0 |
| toys a4v | a4 | 16 | 0 | 0 | 0 / 0 | 0 |
| toys a2x | a4 | 30 | 14 | 0 | 15 / 0 | 0 |
| frozen reader's toy files (flux* keys, PRIMARY and S) | a6 | 58 | 0 | 0 | 0 / 0 | 0 |
| C3 round | a6 | 189 | 0 | 0 | 0 / 0 | 0 |
| C3 round | a4 | 189 | 0 | 0 | 0 / 0 | 0 |
| round 2 batch A (vs main's record) | a6 | 3326 | 0 | tag counts equal main's: True | 0 (reasons) / - | 0 |
| round 2 batch B (vs main's record) | a6 | 1975 | 0 | tag counts equal main's: True | 0 (reasons) / - | 0 |
| round 2 batch C (vs main's record) | a6 | 1703 | 0 | tag counts equal main's: True | 0 (reasons) / - | 0 |

C3 false verdicts with the new code: a6: {'false_REFUTED_counted': 0, 'false_REFUTED_reader_alone': 0, 'false_VERIFIED_counted': 0, 'VERIFIED_UNDER_on_not_correct_truth': 0, 'false_VERIFIED_reader_alone': 0}; a4: {'false_REFUTED_counted': 0, 'false_REFUTED_reader_alone': 0, 'false_VERIFIED_counted': 0, 'VERIFIED_UNDER_on_not_correct_truth': 13, 'false_VERIFIED_reader_alone': 0}.

VERIFIED-UNDER (A4's verdict on the a4 stack; equal to main's on every case here, judged in out/STEP2_A4.md): the hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error bound would be its own amendment).

Round 2 outcomes with the new code: A: {'ok': 2278, 'unknown_ok': 972, 'unknown_ec': 70, 'undecided': 6}; B: {'ok': 1345, 'unknown_ec': 13, 'unknown_ok': 617}; C: {'ok': 1236, 'unknown_ok': 434, 'unknown_ec': 32, 'undecided': 1}.

## Every change

- [a6/a2x] g4_rebound_float: main ['VERIFIED', None, 'VERIFIED', None] -> new ['UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))', 'UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))'] ((viii))
- [a6/a2x] g3_key_rebound_float: main ['VERIFIED', None, 'VERIFIED', None] -> new ['UNKNOWN', 'unparsed: SVector (A2: index name orientation rebound in the body (assign at src/flux.jl:4))', 'UNKNOWN', 'unparsed: SVector (A2: index name orientation rebound in the body (assign at src/flux.jl:4))'] ((viii))
- [a6/a2x] g4_rebound_let: main ['VERIFIED', None, 'VERIFIED', None] -> new ['UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))', 'UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))'] ((viii))
- [a6/a2x] g4_rebound_opassign: main ['VERIFIED', None, 'VERIFIED', None] -> new ['UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (opassign at src/equations.jl:13))', 'UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (opassign at src/equations.jl:13))'] ((viii))
- [a6/a2x] g4_rebound_tuple: main ['VERIFIED', None, 'VERIFIED', None] -> new ['UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))', 'UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))'] ((viii))
- [a6/a2x] g4_rebound_local: main ['VERIFIED', None, 'VERIFIED', None] -> new ['UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))', 'UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))'] ((viii))
- [a6/a2x] g4_rebound_int: main ['VERIFIED', None, 'VERIFIED', None] -> new ['UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))', 'UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))'] ((viii))
- [a6/a2x] g4_rebound_after_use: main ['VERIFIED', None, 'VERIFIED', None] -> new ['UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:14))', 'UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:14))'] ((viii))
- [a6/a2x] g4_passed_on_rebound: main ['VERIFIED', None, 'VERIFIED', None] -> new ['UNKNOWN', 'unparsed: SVector (A2: index name j rebound in the body (assign at src/equations.jl:15))', 'UNKNOWN', 'unparsed: SVector (A2: index name j rebound in the body (assign at src/equations.jl:15))'] ((viii))
- [a6/a2x] g3_g4_callee_param_rebound: main ['VERIFIED', None, 'VERIFIED', None] -> new ['UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:15))', 'UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:15))'] ((viii))
- [a6/a2x] g4_bare_local: main ['VERIFIED', None, 'VERIFIED', None] -> new ['UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (local at src/equations.jl:13))', 'UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (local at src/equations.jl:13))'] ((viii))
- [a6/a2x] g4_rebound_typeassert: main ['VERIFIED', None, 'VERIFIED', None] -> new ['UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))', 'UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))'] ((viii))
- [a6/a2x] g4_rebound_paren: main ['VERIFIED', None, 'VERIFIED', None] -> new ['UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))', 'UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))'] ((viii))
- [a6/a2x] g4_rebound_namedtuple: main ['VERIFIED', None, 'VERIFIED', None] -> new ['UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))', 'UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))'] ((viii))
- [a4/a2x] g4_rebound_float: main ['VERIFIED-UNDER', None, 'VERIFIED-UNDER', None] -> new ['UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))', 'UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))'] ((viii))
- [a4/a2x] g3_key_rebound_float: main ['VERIFIED-UNDER', None, 'VERIFIED-UNDER', None] -> new ['UNKNOWN', 'unparsed: SVector (A2: index name orientation rebound in the body (assign at src/flux.jl:4))', 'UNKNOWN', 'unparsed: SVector (A2: index name orientation rebound in the body (assign at src/flux.jl:4))'] ((viii))
- [a4/a2x] g4_rebound_let: main ['VERIFIED-UNDER', None, 'VERIFIED-UNDER', None] -> new ['UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))', 'UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))'] ((viii))
- [a4/a2x] g4_rebound_opassign: main ['VERIFIED-UNDER', None, 'VERIFIED-UNDER', None] -> new ['UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (opassign at src/equations.jl:13))', 'UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (opassign at src/equations.jl:13))'] ((viii))
- [a4/a2x] g4_rebound_tuple: main ['VERIFIED-UNDER', None, 'VERIFIED-UNDER', None] -> new ['UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))', 'UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))'] ((viii))
- [a4/a2x] g4_rebound_local: main ['VERIFIED-UNDER', None, 'VERIFIED-UNDER', None] -> new ['UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))', 'UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))'] ((viii))
- [a4/a2x] g4_rebound_int: main ['VERIFIED-UNDER', None, 'VERIFIED-UNDER', None] -> new ['UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))', 'UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))'] ((viii))
- [a4/a2x] g4_rebound_after_use: main ['VERIFIED-UNDER', None, 'VERIFIED-UNDER', None] -> new ['UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:14))', 'UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:14))'] ((viii))
- [a4/a2x] g4_passed_on_rebound: main ['VERIFIED-UNDER', None, 'VERIFIED-UNDER', None] -> new ['UNKNOWN', 'unparsed: SVector (A2: index name j rebound in the body (assign at src/equations.jl:15))', 'UNKNOWN', 'unparsed: SVector (A2: index name j rebound in the body (assign at src/equations.jl:15))'] ((viii))
- [a4/a2x] g3_g4_callee_param_rebound: main ['VERIFIED-UNDER', None, 'VERIFIED-UNDER', None] -> new ['UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:15))', 'UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:15))'] ((viii))
- [a4/a2x] g4_bare_local: main ['VERIFIED-UNDER', None, 'VERIFIED-UNDER', None] -> new ['UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (local at src/equations.jl:13))', 'UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (local at src/equations.jl:13))'] ((viii))
- [a4/a2x] g4_rebound_typeassert: main ['VERIFIED-UNDER', None, 'VERIFIED-UNDER', None] -> new ['UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))', 'UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))'] ((viii))
- [a4/a2x] g4_rebound_paren: main ['VERIFIED-UNDER', None, 'VERIFIED-UNDER', None] -> new ['UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))', 'UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))'] ((viii))
- [a4/a2x] g4_rebound_namedtuple: main ['VERIFIED-UNDER', None, 'VERIFIED-UNDER', None] -> new ['UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))', 'UNKNOWN', 'unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))'] ((viii))

## Explanation

- the new toys: every change is a B toy refused by (viii) (expected; the main column is the false VERIFIED of the entry, or B7/B8's true VERIFIED refused by design); none elsewhere.
- Existing sets: no verdict, reason or tag change on any existing set; (viii) never fired there.


## Addendum 2026-12-12

Entry 20261211T212426Z (part 4) calls condition (viii) "the minimal sound change", and this report records no false
verdict after it. Both hold only where A2 runs. (viii) was a denylist inside A2: with no SVector in the source A2 is
inactive and (viii) never runs. The toys of entry 20261212T012511Z-ec-s4-v4-index-allowlist.md rebind the index the
same ways over a `[...]` vector or an input, and main (85ed2f5e, with (viii)) gave a false verdict on 15 of its 40:
a false VERIFIED on R1, R1i, R2-R6, R9-R11, R13-R15, R17 and a false REFUTED on R16, in both stacks (VERIFIED-UNDER
on the 14 in the a4 stack). Same cause, so the same fault (fault 10 of the long paper; docs/FAULTS.md). Fixed by the
reader-wide allowlist IX (benchmark/ec_s4/v4/index_allowlist.py, which also replaces (viii) inside A2); records in
out/ix/ (RESULTS_IX.md, TOYS_IX_MAIN.md, STEP2_IX.md). This file above is unchanged.

## Second addendum 2026-12-12: three a4v toys were false yeses

This report counts the a4v toys V1 thr_lit_bigfloat_sliver, V4 thr_lit_all_float32 and V5 thr_lit_f64_float32_args
as not false. They were false. On each, main's VERIFIED-UNDER (v4+A4) certifies a flux whose only `ln_mean` method
takes BigFloat or Float32 arguments, and Julia 1.10.14 throws `MethodError: no method matching
ln_mean(::Float64, ::Float64)` on all three (out/a7/julia_existing.json, run in A7's STEP 2). Julia had never run
these toys' claims before: the a4v toys were scored against their own entry's expectation (VERIFIED-UNDER), so the
verdict matched by construction, and later STEP 2s compared verdicts with main's without scoring unchanged ones
again. Same cause as fault 12 of the long paper (dispatch types ignored at helper resolution; docs/FAULTS.md, the
row of 2026-12-12); fixed by A7a (entry 20261212T035122Z, code 7238732f), under which all three are UNKNOWN
(out/a7/STEP2_A7.md). Toys only; round 2 and C3 are unchanged. The evidence, file by file, and the other toy sets
scored the same way: out/a7/A4V_SCORING.md. This file above is unchanged.
