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

