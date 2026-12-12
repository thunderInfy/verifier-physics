# STEP 2 after the reader-wide index allowlist IX: new svector_ctor.py + index_allowlist.py against main's

Entry 20261212T012511Z part 7(d), with 20261212T013601Z. new = this tree's svector_ctor.py and index_allowlist.py; main = svector_ctor.py at main 85ed2f5e (A2 with the denylist (viii)), put first on sys.path in its own process; everything else (reader tree 78c16a76, muladd_prepass, evalpoly_sum, dispatch_unique, overload_a4, tripwire_v4) is the same file in both. a6 stack = tripwire_v4 + dispatch_unique (the full v4); a4 stack = overload_a4 (judge_package, check_key, combine). 'fired' = the rule recorded a failure (new: certificate['ix'] or A2's (viii); main: A2's (viii)). Round 2: the new code against main's record (frozen rerun cases_<B>.jsonl for verdict and reason, out/a6/r2.json for tag counts), as STEP2_A2X did. Regenerate: the phases in step2_ix.py's docstring.

| set | stack | cases | verdict/reason changed | tags only | fired (new / main) | crash |
|---|---|---|---|---|---|---|
| toys a2x | a6 | 30 | 13 | 0 | 15 / 15 | 0 |
| toys a2gap | a6 | 4 | 0 | 0 | 0 / 0 | 0 |
| toys a2 | a6 | 43 | 0 | 0 | 0 / 0 | 0 |
| toys a1 | a6 | 53 | 0 | 0 | 0 / 0 | 0 |
| toys a5 | a6 | 23 | 0 | 0 | 0 / 0 | 0 |
| toys a3prime | a6 | 37 | 0 | 0 | 0 / 0 | 0 |
| toys a3 | a6 | 51 | 0 | 0 | 6 / 0 | 0 |
| toys a6 | a6 | 33 | 0 | 0 | 0 / 0 | 0 |
| toys a6r2 | a6 | 16 | 0 | 0 | 0 / 0 | 0 |
| toys ix | a6 | 40 | 19 | 0 | 31 / 0 | 0 |
| toys a4 | a4 | 41 | 0 | 0 | 0 / 0 | 0 |
| toys a4n | a4 | 24 | 0 | 0 | 1 / 0 | 0 |
| toys a4v | a4 | 16 | 0 | 0 | 0 / 0 | 0 |
| toys a4l | a4 | 12 | 0 | 0 | 1 / 0 | 0 |
| toys a4s | a4 | 6 | 0 | 0 | 0 / 0 | 0 |
| toys a2x | a4 | 30 | 13 | 0 | 15 / 15 | 0 |
| toys ix | a4 | 40 | 19 | 0 | 31 / 0 | 0 |
| frozen reader's toy files (flux* keys, PRIMARY and S) | a6 | 58 | 0 | 0 | 2 / 0 | 0 |
| C3 round | a6 | 189 | 0 | 0 | 0 / 0 | 0 |
| C3 round | a4 | 189 | 0 | 0 | 0 / 0 | 0 |
| round 2 batch A (vs main's record) | a6 | 3326 | 0 | tag counts equal main's: True | 0 (reasons) / - | 0 |
| round 2 batch B (vs main's record) | a6 | 1975 | 0 | tag counts equal main's: True | 0 (reasons) / - | 0 |
| round 2 batch C (vs main's record) | a6 | 1703 | 0 | tag counts equal main's: True | 0 (reasons) / - | 0 |

C3 false verdicts with the new code: a6: {'false_REFUTED_counted': 0, 'false_REFUTED_reader_alone': 0, 'false_VERIFIED_counted': 0, 'VERIFIED_UNDER_on_not_correct_truth': 0, 'false_VERIFIED_reader_alone': 0}; a4: {'false_REFUTED_counted': 0, 'false_REFUTED_reader_alone': 0, 'false_VERIFIED_counted': 0, 'VERIFIED_UNDER_on_not_correct_truth': 13, 'false_VERIFIED_reader_alone': 0}.

VERIFIED-UNDER (A4's verdict on the a4 stack; equal to main's on every existing set, judged in out/STEP2_A4.md; on the new ix toys main's VERIFIED-UNDER where Julia throws was false and is now UNKNOWN, listed below): the hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error bound would be its own amendment).

Round 2 outcomes with the new code: A: {'ok': 2278, 'unknown_ok': 972, 'unknown_ec': 70, 'undecided': 6}; B: {'ok': 1345, 'unknown_ec': 13, 'unknown_ok': 617}; C: {'ok': 1236, 'unknown_ok': 434, 'unknown_ec': 32, 'undecided': 1}.

## Every verdict, reason or tag change, explained

- [a6/a2x] g4_rebound_float: main UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) -> new UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign target at src/equations.jl:13))). reason text only (same verdict and code): the (viii) cause is now the rule's ('assign' -> 'assign target', 'opassign' -> '/= target', B3's let -> 'in a nested scope (let ...)').
- [a6/a2x] g3_key_rebound_float: main UNKNOWN (unparsed: SVector (A2: index name orientation rebound in the body (assign at src/flux.jl:4))) -> new UNKNOWN (unparsed: SVector (A2: index name orientation rebound in the body (assign target at src/flux.jl:4))). reason text only (same verdict and code): the (viii) cause is now the rule's ('assign' -> 'assign target', 'opassign' -> '/= target', B3's let -> 'in a nested scope (let ...)').
- [a6/a2x] g4_rebound_let: main UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) -> new UNKNOWN (unparsed: SVector (A2: index name i in a nested scope (let at src/equations.jl:13))). reason text only (same verdict and code): the (viii) cause is now the rule's ('assign' -> 'assign target', 'opassign' -> '/= target', B3's let -> 'in a nested scope (let ...)').
- [a6/a2x] g4_rebound_opassign: main UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (opassign at src/equations.jl:13))) -> new UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (/= target at src/equations.jl:13))). reason text only (same verdict and code): the (viii) cause is now the rule's ('assign' -> 'assign target', 'opassign' -> '/= target', B3's let -> 'in a nested scope (let ...)').
- [a6/a2x] g4_rebound_tuple: main UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) -> new UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign target at src/equations.jl:13))). reason text only (same verdict and code): the (viii) cause is now the rule's ('assign' -> 'assign target', 'opassign' -> '/= target', B3's let -> 'in a nested scope (let ...)').
- [a6/a2x] g4_rebound_local: main UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) -> new UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (local at src/equations.jl:13))). reason text only (same verdict and code): the (viii) cause is now the rule's ('assign' -> 'assign target', 'opassign' -> '/= target', B3's let -> 'in a nested scope (let ...)').
- [a6/a2x] g4_rebound_int: main UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) -> new UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign target at src/equations.jl:13))). reason text only (same verdict and code): the (viii) cause is now the rule's ('assign' -> 'assign target', 'opassign' -> '/= target', B3's let -> 'in a nested scope (let ...)').
- [a6/a2x] g4_rebound_after_use: main UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:14))) -> new UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign target at src/equations.jl:14))). reason text only (same verdict and code): the (viii) cause is now the rule's ('assign' -> 'assign target', 'opassign' -> '/= target', B3's let -> 'in a nested scope (let ...)').
- [a6/a2x] g4_passed_on_rebound: main UNKNOWN (unparsed: SVector (A2: index name j rebound in the body (assign at src/equations.jl:15))) -> new UNKNOWN (unparsed: SVector (A2: index name j rebound in the body (assign target at src/equations.jl:15))). reason text only (same verdict and code): the (viii) cause is now the rule's ('assign' -> 'assign target', 'opassign' -> '/= target', B3's let -> 'in a nested scope (let ...)').
- [a6/a2x] g3_g4_callee_param_rebound: main UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:15))) -> new UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign target at src/equations.jl:15))). reason text only (same verdict and code): the (viii) cause is now the rule's ('assign' -> 'assign target', 'opassign' -> '/= target', B3's let -> 'in a nested scope (let ...)').
- [a6/a2x] g4_rebound_typeassert: main UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) -> new UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign target at src/equations.jl:13))). reason text only (same verdict and code): the (viii) cause is now the rule's ('assign' -> 'assign target', 'opassign' -> '/= target', B3's let -> 'in a nested scope (let ...)').
- [a6/a2x] g4_rebound_paren: main UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) -> new UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign target at src/equations.jl:13))). reason text only (same verdict and code): the (viii) cause is now the rule's ('assign' -> 'assign target', 'opassign' -> '/= target', B3's let -> 'in a nested scope (let ...)').
- [a6/a2x] g4_rebound_namedtuple: main UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) -> new UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign target at src/equations.jl:13))). reason text only (same verdict and code): the (viii) cause is now the rule's ('assign' -> 'assign target', 'opassign' -> '/= target', B3's let -> 'in a nested scope (let ...)').
- [a6/ix] ix_tuple_rebound: main VERIFIED (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (assign target at src/equations.jl:13))). main's true VERIFIED (Julia: reference) refused by design (entry, part 3).
- [a6/ix] ix_rebound_float: main VERIFIED (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (assign target at src/equations.jl:13))). main's false VERIFIED (Julia: throws ArgumentError) refused by the rule.
- [a6/ix] ix_rebound_input: main VERIFIED (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (assign target at src/equations.jl:13))). main's false VERIFIED (Julia: throws ArgumentError) refused by the rule.
- [a6/ix] ix_key_rebound_float: main VERIFIED (None) -> new UNKNOWN (unparsed: index (IX: index name orientation rebound in the body (assign target at src/flux.jl:2))). main's false VERIFIED (Julia: throws ArgumentError) refused by the rule.
- [a6/ix] ix_rebound_let: main VERIFIED (None) -> new UNKNOWN (unparsed: index (IX: index name i in a nested scope (let at src/equations.jl:13))). main's false VERIFIED (Julia: throws ArgumentError) refused by the rule.
- [a6/ix] ix_rebound_opassign: main VERIFIED (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (/= target at src/equations.jl:13))). main's false VERIFIED (Julia: throws ArgumentError) refused by the rule.
- [a6/ix] ix_rebound_tuple: main VERIFIED (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (assign target at src/equations.jl:13))). main's false VERIFIED (Julia: throws ArgumentError) refused by the rule.
- [a6/ix] ix_rebound_local: main VERIFIED (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (local at src/equations.jl:13))). main's false VERIFIED (Julia: load error ErrorException) refused by the rule.
- [a6/ix] ix_rebound_int: main VERIFIED (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (assign target at src/equations.jl:13))). main's true VERIFIED (Julia: reference) refused by design (entry, part 3).
- [a6/ix] ix_rebound_after_use: main VERIFIED (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (assign target at src/equations.jl:14))). main's true VERIFIED (Julia: reference) refused by design (entry, part 3).
- [a6/ix] ix_passed_on_rebound: main VERIFIED (None) -> new UNKNOWN (unparsed: index (IX: index name j rebound in the body (assign target at src/equations.jl:15))). main's false VERIFIED (Julia: throws ArgumentError) refused by the rule.
- [a6/ix] ix_g3_callee_param_rebound: main VERIFIED (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (assign target at src/equations.jl:15))). main's false VERIFIED (Julia: throws ArgumentError) refused by the rule.
- [a6/ix] ix_bare_local: main VERIFIED (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (local at src/equations.jl:13))). main's false VERIFIED (Julia: load error ErrorException) refused by the rule.
- [a6/ix] ix_rebound_typeassert: main VERIFIED (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (assign target at src/equations.jl:13))). main's false VERIFIED (Julia: throws ArgumentError) refused by the rule.
- [a6/ix] ix_rebound_paren: main VERIFIED (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (assign target at src/equations.jl:13))). main's false VERIFIED (Julia: throws ArgumentError) refused by the rule.
- [a6/ix] ix_rebound_namedtuple: main VERIFIED (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (assign target at src/equations.jl:13))). main's false VERIFIED (Julia: throws ArgumentError) refused by the rule.
- [a6/ix] ix_rebound_wrong: main REFUTED (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (assign target at src/equations.jl:13))). main's false REFUTED (Julia: throws ArgumentError) refused by the rule.
- [a6/ix] ix_rebound_inbounds: main VERIFIED (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (assign target at src/equations.jl:13))). main's false VERIFIED (Julia: throws ArgumentError) refused by the rule.
- [a6/ix] ix_ntuple_field_name: main VERIFIED (None) -> new UNKNOWN (unparsed: index (IX: index name i in a token the parser does not keep (3 tokens, 1 reads, at src/equations.jl:13))). main's true VERIFIED (Julia: reference) refused by design (entry, part 3).
- [a4/a2x] g4_rebound_float: main UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) -> new UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign target at src/equations.jl:13))). reason text only (same verdict and code): the (viii) cause is now the rule's ('assign' -> 'assign target', 'opassign' -> '/= target', B3's let -> 'in a nested scope (let ...)').
- [a4/a2x] g3_key_rebound_float: main UNKNOWN (unparsed: SVector (A2: index name orientation rebound in the body (assign at src/flux.jl:4))) -> new UNKNOWN (unparsed: SVector (A2: index name orientation rebound in the body (assign target at src/flux.jl:4))). reason text only (same verdict and code): the (viii) cause is now the rule's ('assign' -> 'assign target', 'opassign' -> '/= target', B3's let -> 'in a nested scope (let ...)').
- [a4/a2x] g4_rebound_let: main UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) -> new UNKNOWN (unparsed: SVector (A2: index name i in a nested scope (let at src/equations.jl:13))). reason text only (same verdict and code): the (viii) cause is now the rule's ('assign' -> 'assign target', 'opassign' -> '/= target', B3's let -> 'in a nested scope (let ...)').
- [a4/a2x] g4_rebound_opassign: main UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (opassign at src/equations.jl:13))) -> new UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (/= target at src/equations.jl:13))). reason text only (same verdict and code): the (viii) cause is now the rule's ('assign' -> 'assign target', 'opassign' -> '/= target', B3's let -> 'in a nested scope (let ...)').
- [a4/a2x] g4_rebound_tuple: main UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) -> new UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign target at src/equations.jl:13))). reason text only (same verdict and code): the (viii) cause is now the rule's ('assign' -> 'assign target', 'opassign' -> '/= target', B3's let -> 'in a nested scope (let ...)').
- [a4/a2x] g4_rebound_local: main UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) -> new UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (local at src/equations.jl:13))). reason text only (same verdict and code): the (viii) cause is now the rule's ('assign' -> 'assign target', 'opassign' -> '/= target', B3's let -> 'in a nested scope (let ...)').
- [a4/a2x] g4_rebound_int: main UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) -> new UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign target at src/equations.jl:13))). reason text only (same verdict and code): the (viii) cause is now the rule's ('assign' -> 'assign target', 'opassign' -> '/= target', B3's let -> 'in a nested scope (let ...)').
- [a4/a2x] g4_rebound_after_use: main UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:14))) -> new UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign target at src/equations.jl:14))). reason text only (same verdict and code): the (viii) cause is now the rule's ('assign' -> 'assign target', 'opassign' -> '/= target', B3's let -> 'in a nested scope (let ...)').
- [a4/a2x] g4_passed_on_rebound: main UNKNOWN (unparsed: SVector (A2: index name j rebound in the body (assign at src/equations.jl:15))) -> new UNKNOWN (unparsed: SVector (A2: index name j rebound in the body (assign target at src/equations.jl:15))). reason text only (same verdict and code): the (viii) cause is now the rule's ('assign' -> 'assign target', 'opassign' -> '/= target', B3's let -> 'in a nested scope (let ...)').
- [a4/a2x] g3_g4_callee_param_rebound: main UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:15))) -> new UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign target at src/equations.jl:15))). reason text only (same verdict and code): the (viii) cause is now the rule's ('assign' -> 'assign target', 'opassign' -> '/= target', B3's let -> 'in a nested scope (let ...)').
- [a4/a2x] g4_rebound_typeassert: main UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) -> new UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign target at src/equations.jl:13))). reason text only (same verdict and code): the (viii) cause is now the rule's ('assign' -> 'assign target', 'opassign' -> '/= target', B3's let -> 'in a nested scope (let ...)').
- [a4/a2x] g4_rebound_paren: main UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) -> new UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign target at src/equations.jl:13))). reason text only (same verdict and code): the (viii) cause is now the rule's ('assign' -> 'assign target', 'opassign' -> '/= target', B3's let -> 'in a nested scope (let ...)').
- [a4/a2x] g4_rebound_namedtuple: main UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign at src/equations.jl:13))) -> new UNKNOWN (unparsed: SVector (A2: index name i rebound in the body (assign target at src/equations.jl:13))). reason text only (same verdict and code): the (viii) cause is now the rule's ('assign' -> 'assign target', 'opassign' -> '/= target', B3's let -> 'in a nested scope (let ...)').
- [a4/ix] ix_tuple_rebound: main VERIFIED-UNDER (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (assign target at src/equations.jl:13))). main's true VERIFIED-UNDER (Julia: reference) refused by design (entry, part 3).
- [a4/ix] ix_rebound_float: main VERIFIED-UNDER (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (assign target at src/equations.jl:13))). main's false VERIFIED-UNDER (Julia: throws ArgumentError) refused by the rule.
- [a4/ix] ix_rebound_input: main VERIFIED-UNDER (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (assign target at src/equations.jl:13))). main's false VERIFIED-UNDER (Julia: throws ArgumentError) refused by the rule.
- [a4/ix] ix_key_rebound_float: main VERIFIED-UNDER (None) -> new UNKNOWN (unparsed: index (IX: index name orientation rebound in the body (assign target at src/flux.jl:2))). main's false VERIFIED-UNDER (Julia: throws ArgumentError) refused by the rule.
- [a4/ix] ix_rebound_let: main VERIFIED-UNDER (None) -> new UNKNOWN (unparsed: index (IX: index name i in a nested scope (let at src/equations.jl:13))). main's false VERIFIED-UNDER (Julia: throws ArgumentError) refused by the rule.
- [a4/ix] ix_rebound_opassign: main VERIFIED-UNDER (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (/= target at src/equations.jl:13))). main's false VERIFIED-UNDER (Julia: throws ArgumentError) refused by the rule.
- [a4/ix] ix_rebound_tuple: main VERIFIED-UNDER (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (assign target at src/equations.jl:13))). main's false VERIFIED-UNDER (Julia: throws ArgumentError) refused by the rule.
- [a4/ix] ix_rebound_local: main VERIFIED-UNDER (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (local at src/equations.jl:13))). main's false VERIFIED-UNDER (Julia: load error ErrorException) refused by the rule.
- [a4/ix] ix_rebound_int: main VERIFIED-UNDER (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (assign target at src/equations.jl:13))). main's true VERIFIED-UNDER (Julia: reference) refused by design (entry, part 3).
- [a4/ix] ix_rebound_after_use: main VERIFIED-UNDER (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (assign target at src/equations.jl:14))). main's true VERIFIED-UNDER (Julia: reference) refused by design (entry, part 3).
- [a4/ix] ix_passed_on_rebound: main VERIFIED-UNDER (None) -> new UNKNOWN (unparsed: index (IX: index name j rebound in the body (assign target at src/equations.jl:15))). main's false VERIFIED-UNDER (Julia: throws ArgumentError) refused by the rule.
- [a4/ix] ix_g3_callee_param_rebound: main VERIFIED-UNDER (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (assign target at src/equations.jl:15))). main's false VERIFIED-UNDER (Julia: throws ArgumentError) refused by the rule.
- [a4/ix] ix_bare_local: main VERIFIED-UNDER (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (local at src/equations.jl:13))). main's false VERIFIED-UNDER (Julia: load error ErrorException) refused by the rule.
- [a4/ix] ix_rebound_typeassert: main VERIFIED-UNDER (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (assign target at src/equations.jl:13))). main's false VERIFIED-UNDER (Julia: throws ArgumentError) refused by the rule.
- [a4/ix] ix_rebound_paren: main VERIFIED-UNDER (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (assign target at src/equations.jl:13))). main's false VERIFIED-UNDER (Julia: throws ArgumentError) refused by the rule.
- [a4/ix] ix_rebound_namedtuple: main VERIFIED-UNDER (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (assign target at src/equations.jl:13))). main's false VERIFIED-UNDER (Julia: throws ArgumentError) refused by the rule.
- [a4/ix] ix_rebound_wrong: main REFUTED (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (assign target at src/equations.jl:13))). main's false REFUTED (Julia: throws ArgumentError) refused by the rule.
- [a4/ix] ix_rebound_inbounds: main VERIFIED-UNDER (None) -> new UNKNOWN (unparsed: index (IX: index name i rebound in the body (assign target at src/equations.jl:13))). main's false VERIFIED-UNDER (Julia: throws ArgumentError) refused by the rule.
- [a4/ix] ix_ntuple_field_name: main VERIFIED-UNDER (None) -> new UNKNOWN (unparsed: index (IX: index name i in a token the parser does not keep (3 tokens, 1 reads, at src/equations.jl:13))). main's true VERIFIED-UNDER (Julia: reference) refused by design (entry, part 3).

0 change(s) without an explanation.

## Where the rule fired without changing anything

Existing cases already UNKNOWN for the reader's own reason, on which the rule also records a failure (a second recorded cause; verdict and reason are main's):

- [a6/a3] generator_nonliteral_bound: UNKNOWN (loop: comprehension)
- [a6/a3] generator_length_bound: UNKNOWN (loop: comprehension)
- [a6/a3] empty_range_sum: UNKNOWN (loop: comprehension)
- [a6/a3] generator_filter: UNKNOWN (loop: comprehension)
- [a6/a3] generator_step: UNKNOWN (loop: comprehension)
- [a6/a3] generator_body_lambda: UNKNOWN (loop: comprehension)
- [a4/a4n] thr_name_inner_function: UNKNOWN (operator overload: ln_mean)
- [a4/a4l] nested_function_rebinds_arg: UNKNOWN (operator overload: ln_mean)
- [frozen toys] euler_1d.jl:flux_with_loop:PRIMARY: UNKNOWN (loop: for)
- [frozen toys] euler_1d.jl:flux_with_loop:S: UNKNOWN (loop: for)

Over-refusals on existing sets (a decided verdict on main turned UNKNOWN by the rule): none.

## Addendum 2026-12-12: three a4v toys were false yeses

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
