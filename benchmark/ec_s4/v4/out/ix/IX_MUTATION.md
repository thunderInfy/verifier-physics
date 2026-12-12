# Index allowlist mutation round: mutants of the rule IX (index_allowlist.py, svector_ctor.py)

Entry 20261212T012511Z part 7(c), correction 20261212T013601Z. On the 40 ix toys, the 30 a2x toys, the 43 A2 toys and the 4 gap toys (tripwire_v4 + svector_ctor.check_key, the mutated modules first on sys.path, a fresh process per set). Killed = some toy's checks differ from those of the unmutated modules (whose failing toys are: a2/swapped_cons2prim, a2x/g4_passed_on_wrong, ix/ix_do_block, ix/ix_for_eq). A crash is not a kill. Regenerate: `uv run python benchmark/ec_s4/v4/mutate_ix.py`.

| mutant | plan | file | breaks | result | by toys |
|---|---|---|---|---|---|
| ix_reader_wide_off | m1 | svector_ctor.py | the rule not applied where A2 is inactive | killed | ix/ix_anon_function, ix/ix_bare_local, ix/ix_broadcast_arg, ix/ix_closure, ix/ix_comprehension, ix/ix_fastmath_rebound, ix/ix_for_in, ix/ix_g3_callee_param_rebound ... |
| viii_off | m2 | svector_ctor.py | A2's (viii) no longer the rule | killed | a2x/g3_g4_callee_param_rebound, a2x/g3_key_rebound_float, a2x/g4_bare_local, a2x/g4_passed_on_rebound, a2x/g4_rebound_after_use, a2x/g4_rebound_and_qualified, a2x/g4_rebound_float, a2x/g4_rebound_int ... |
| assign_target_read | m3 | index_allowlist.py | assignment targets read | killed | a2x/g3_g4_callee_param_rebound, a2x/g3_key_rebound_float, a2x/g4_passed_on_rebound, a2x/g4_rebound_after_use, a2x/g4_rebound_and_qualified, a2x/g4_rebound_float, a2x/g4_rebound_int, a2x/g4_rebound_paren ... |
| opassign_target_read | m4 | index_allowlist.py | op-assignment targets read | killed | a2x/g4_rebound_opassign, ix/ix_rebound_opassign |
| declarations_read | m5 | index_allowlist.py | local / global / const read through | killed | a2x/g4_bare_local, ix/ix_bare_local |
| let_read | m6 | index_allowlist.py | let read through (bindings and body) | killed | ix/ix_rebound_let |
| loops_read | m7 | index_allowlist.py | for / while read through (head and body) | killed | ix/ix_for_in, ix/ix_while_rebound |
| comprehension_read | m8 | index_allowlist.py | comprehensions and generators read through | killed | ix/ix_comprehension, ix/ix_generator |
| lambda_read | m9 | index_allowlist.py | anonymous functions read through | killed | ix/ix_closure |
| every_macro_read | m10 | index_allowlist.py | every macro read through | killed | ix/ix_fastmath_rebound |
| unlisted_read | m11 | index_allowlist.py | any unlisted node kind read through (its children walked) | killed | ix/ix_broadcast_arg |
| token_check_off | m12 | index_allowlist.py | token check removed | killed | ix/ix_ntuple_field_name |
| dropped_off | m13 | index_allowlist.py | nested-function / try rule removed | killed | ix/ix_anon_function, ix/ix_nested_function |
| parse_admitted | m14 | index_allowlist.py | a body that does not parse admitted | survived |  |
| key_only | m15 | svector_ctor.py | reader-wide: the key's function only (the toys' key is flux_toy) | killed | ix/ix_anon_function, ix/ix_bare_local, ix/ix_broadcast_arg, ix/ix_closure, ix/ix_comprehension, ix/ix_fastmath_rebound, ix/ix_for_in, ix/ix_g3_callee_param_rebound ... |
| code_external | m16 | svector_ctor.py | code 'external call' instead of 'unparsed' | killed | ix/ix_bare_local, ix/ix_g3_callee_param_rebound, ix/ix_key_rebound_float, ix/ix_ntuple_field_name, ix/ix_passed_on_rebound, ix/ix_rebound_after_use, ix/ix_rebound_float, ix/ix_rebound_inbounds ... |
| verified_only | m17 | svector_ctor.py | only VERIFIED turned to UNKNOWN (REFUTED kept) | killed | ix/ix_rebound_wrong |
| annot_macro_opaque | m18 | index_allowlist.py | closing: annotation macros not read through | killed | ix/ix_inbounds_read, ix/ix_rebound_inbounds |
| call_args_opaque | m19 | index_allowlist.py | closing: call arguments not reads | killed | ix/ix_generator |
| rhs_opaque | m20 | index_allowlist.py | closing: an assignment's right-hand side not a read | killed | a2/nonliteral_index_callee, a2gap/orientation_index_call_result, a2x/g3_two_calls, a2x/g3_two_calls_wrong, a2x/g3_wrong_component, ix/ix_closure, ix/ix_g3_callee_param_rebound, ix/ix_inbounds_read ... |

19 of 20 killed by a check; 0 crashed; 1 survived, of which 1 argued equivalent below and 0 open.

## Equivalents table

| site | mutant | why no input separates it |
|---|---|---|
| index_allowlist.py: a body that does not parse admitted | parse_admitted | index_allowlist.failures is reached through svector_ctor only with a parsed body (analyse parses and returns with (vii) before (viii) on a parse error) or, reader-wide, only when A2 is inactive, which a read function that does not parse rules out (analyse lists it as an application and fails it with (vii), so A2 is active); correction 20261212T013601Z, 2. |

Baseline failing toys are expectation misses recorded before this round: a2/swapped_cons2prim (T11), a2x/g4_passed_on_wrong (W5), ix/ix_for_eq (F2) and ix/ix_do_block (F8) (correction 20261212T013601Z); none is a false verdict.

