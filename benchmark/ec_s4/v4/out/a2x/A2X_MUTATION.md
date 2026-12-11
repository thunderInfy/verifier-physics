# A2 amendment mutation round: mutants of condition (viii) in svector_ctor.py

On the 30 a2x toys, the 43 A2 toys and the 4 gap toys (tripwire_v4 + svector_ctor.check_key). Killed = some toy's checks differ from those of the unmutated module (whose failing toys are: a2/swapped_cons2prim, a2x/g4_passed_on_wrong), or the run crashed. Plan labels: entry 20261211T212426Z part 8 and 20261211T213146Z (m6 is not a separate site: a let binding is an assignment node, covered by m14). Regenerate: `uv run python benchmark/ec_s4/v4/mutate_a2x.py`.

| mutant | plan | breaks | killed | by toys |
|---|---|---|---|---|
| viii_off | m1 | (viii) removed | yes | a2x/g3_g4_callee_param_rebound, a2x/g3_key_rebound_float, a2x/g4_bare_local, a2x/g4_passed_on_rebound, a2x/g4_rebound_after_use, a2x/g4_rebound_and_qualified, a2x/g4_rebound_float, a2x/g4_rebound_int ... |
| key_only | m2 | (viii) only in the key's own method (the toys' key is flux_toy) | yes | a2x/g3_g4_callee_param_rebound, a2x/g4_bare_local, a2x/g4_passed_on_rebound, a2x/g4_rebound_after_use, a2x/g4_rebound_and_qualified, a2x/g4_rebound_float, a2x/g4_rebound_int, a2x/g4_rebound_let ... |
| callees_only | m3 | (viii) only in callees, not the key | yes | a2x/g3_key_rebound_float |
| opassign_off | m4 | op-assignment targets not counted | yes | a2x/g4_rebound_opassign |
| tuple_off | m5 | tuple targets not unwrapped | yes | a2x/g4_rebound_tuple |
| declaration_off | m7 | bare local / global / const declarations not counted | yes | a2x/g4_bare_local |
| any_param | m8 | widened: any rebound parameter, not only index names | yes | a2x/g4_vector_rebound |
| vi_objects_only | m9 | narrowed to (vi)'s objects: the index of an SVector application only | yes | a2x/g3_g4_callee_param_rebound, a2x/g3_key_rebound_float, a2x/g4_bare_local, a2x/g4_passed_on_rebound, a2x/g4_rebound_after_use, a2x/g4_rebound_and_qualified, a2x/g4_rebound_float, a2x/g4_rebound_int ... |
| code_external | m10 | code 'external call' instead of 'unparsed' | yes | a2x/g3_g4_callee_param_rebound, a2x/g3_key_rebound_float, a2x/g4_bare_local, a2x/g4_passed_on_rebound, a2x/g4_rebound_after_use, a2x/g4_rebound_float, a2x/g4_rebound_int, a2x/g4_rebound_let ... |
| before_only | m11 | only bindings on a line before the first index use | yes | a2x/g4_rebound_after_use |
| orientation_only | m12 | index names taken from the key's Integer parameter (orientation) only | yes | a2x/g3_g4_callee_param_rebound, a2x/g4_bare_local, a2x/g4_passed_on_rebound, a2x/g4_rebound_after_use, a2x/g4_rebound_and_qualified, a2x/g4_rebound_float, a2x/g4_rebound_int, a2x/g4_rebound_let ... |
| viii_first | m13 | (viii) first in the failure order | yes | a2x/g4_rebound_and_qualified |
| assign_off | m14 | plain assignment targets not counted (let and local assignments included) | yes | a2x/g3_g4_callee_param_rebound, a2x/g3_key_rebound_float, a2x/g4_passed_on_rebound, a2x/g4_rebound_after_use, a2x/g4_rebound_and_qualified, a2x/g4_rebound_float, a2x/g4_rebound_int, a2x/g4_rebound_let ... |
| typeassert_off | m15 | typeassert target not unwrapped | yes | a2x/g4_rebound_typeassert |
| paren_off | m16 | parenthesised target not unwrapped | yes | a2x/g4_rebound_paren |
| ntuple_off | m17 | named-tuple destructuring target not counted | yes | a2x/g4_rebound_namedtuple |

16 of 16 killed.

## Survivors: equivalents table

None: every mutant was killed by a toy, so no equivalence is claimed.

Baseline failing toys are expectation misses recorded before this round: a2/swapped_cons2prim (T11, out/a2/TOYS_A2.md) and a2x/g4_passed_on_wrong (W5, correction 20261211T212939Z); both UNKNOWN 'ln of non-monomial', not false verdicts.

