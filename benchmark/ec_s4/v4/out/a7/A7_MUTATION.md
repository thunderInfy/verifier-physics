# A7 mutation round: mutants of a7_allowlist.py

Entry 20261212T035122Z part 7(b). On the 53 f5 toys and the 35 a7 toys, both stacks (s6 = tripwire_v4 + dispatch_unique, s4 = overload_a4), the mutated module and a pinned svector_ctor.py first on sys.path, a fresh process per set and stack. Killed = some toy's verdict, reason code or A7 first-failure rule differs from the unmutated module's. A crash is not a kill. Regenerate: `uv run python benchmark/ec_s4/v4/mutate_a7.py`.

| mutant | plan | breaks | expected kill | result | by toys |
|---|---|---|---|---|---|
| call_hook_off | m1 | the evaluation hook on call_function records nothing | F19, F22 | killed | a7/assert_float64/s4, a7/assert_float64/s6, a7/callee_abstractvector_tuple_arg/s4, a7/callee_float_literal_arg/s4, a7/callee_svector_int_param/s4, a7/ctor_outer_integer/s4, a7/ctor_outer_integer/s6, a7/ctor_typed_local_int/s4 ... |
| helper_hook_off | m2 | the helper hook records nothing | F17, D4 | killed | a7/helper_forward_most_specific/s4, a7/helper_forward_most_specific/s6, a7/helper_integer_only/s6, a7/helper_where_integer/s6, f5/ln_mean_float32/s4, f5/ln_mean_float32/s6, f5/return_type_ln_mean/s6 |
| key_not_judged | m3 | the key's resolution not judged (no call of the key recorded) | F19, D10 | killed | a7/assert_float64/s4, a7/assert_float64/s6, a7/key_equations_real/s4, a7/key_equations_real/s6, a7/key_equations_real_wrong/s4, a7/key_equations_real_wrong/s6, a7/key_return_int/s4, a7/key_return_int/s6 ... |
| ctor_not_judged | m4 | constructor resolutions not judged | F22, D13 | killed | a7/ctor_outer_integer/s4, a7/ctor_outer_integer/s6, f5/outer_ctor_float32_only/s4, f5/outer_ctor_float32_only/s6 |
| read_no_admitted | m5 | the method read admitted when no / unknown | F17 | killed | a7/callee_abstractvector_tuple_arg/s4, a7/callee_float_literal_arg/s4, a7/callee_svector_int_param/s4, a7/ctor_outer_integer/s4, a7/ctor_outer_integer/s6, a7/key_equations_real/s4, a7/key_equations_real/s6, a7/key_equations_real_wrong/s4 ... |
| others_ignored | m6 | other methods that may apply ignored | F2 | killed | f5/default_overwrites_explicit/s4 |
| diagonal_clause_off | m7 | the diagonal specificity clause removed | D2 | killed | a7/helper_forward_pair/s4, a7/helper_forward_pair/s6 |
| self_call_off | m8 | the helper self-call check removed | D5 | killed | a7/helper_forward_most_specific/s4, a7/helper_forward_most_specific/s6 |
| const_as_float64 | m9 | a constant scalar described as Float64 | D15 | killed | a7/callee_float_literal_arg/s4 |
| vec_as_state | m10 | a non-state vector admitted by AbstractVector and the other vector types | D8 | killed | a7/callee_abstractvector_tuple_arg/s4 |
| param_any_x | m11 | S{X} (and every fixed type parameter) admitted for any X | D10 | killed | a7/callee_svector_int_param/s4, a7/key_equations_real/s4, a7/key_equations_real/s6, a7/key_equations_real_wrong/s4, a7/key_equations_real_wrong/s6, f5/key_float32_equations/s4, f5/key_float32_equations/s6 |
| bound_ignored | m12 | a (diagonal) type variable's bound ignored | D16 | killed | a7/helper_where_integer/s6 |
| rettype_off | m13 | return types not checked | F47 | killed | a7/key_return_int/s4, a7/key_return_int/s6, a7/ret_float64_callee/s4, a7/ret_float64_callee/s6, f5/return_type_callee/s4, f5/return_type_callee/s6, f5/return_type_ln_mean/s6 |
| body_annotation_off | m14 | `::` in bodies not checked | F49, F50 | killed | a7/assert_float64/s4, a7/assert_float64/s6, a7/ctor_typed_local_int/s4, a7/ctor_typed_local_int/s6, a7/typed_local_float64/s4, a7/typed_local_float64/s6, f5/type_assert/s4, f5/type_assert/s6 ... |
| helper_bodies_off | m15 | helper bodies not checked by A7b | F48 | killed | f5/return_type_ln_mean/s6 |
| eval_tokens_off | m16 | the eval / @eval / Meta. token checks removed | F11 | survived |  |
| include_off | m17 | the include path check removed | F12 | killed | f5/include_non_jl/s4, f5/include_non_jl/s6 |
| qualified_admitted | m18 | qualified definitions admitted | F30, F36 | killed | a7/pkg_base_show_own_type/s4, a7/pkg_base_show_own_type/s6, a7/pkg_getproperty_piracy/s4, a7/pkg_getproperty_piracy/s6, a7/pkg_indexed_iterate_piracy/s4, a7/pkg_indexed_iterate_piracy/s6, f5/broadcast_user_type/s4, f5/broadcast_user_type/s6 ... |
| operators_admitted | m19 | operator-named definitions admitted | P12 | killed | a7/burgers_unqualified_div/s4, a7/burgers_unqualified_div/s6 |
| imports_admitted | m20 | definitions of imported names admitted | P9 | killed | a7/pkg_import_getindex/s4, a7/pkg_import_getindex/s6 |
| const_over_function | m21 | const over a function name admitted | F38 | killed | f5/const_shadows_function/s4, f5/const_shadows_function/s6 |
| top_level_admitted | m22 | every top-level statement admitted | F39, P8 | killed | a7/pkg_global_unrelated/s4, a7/pkg_global_unrelated/s6, a7/pkg_macro_definition_unused/s4, a7/pkg_macro_definition_unused/s6, f5/global_assign_function/s4, f5/global_assign_function/s6, f5/propagate_inbounds_qualified/s4, f5/propagate_inbounds_qualified/s6 |
| macro_def_admitted | m23 | macro definitions admitted | P5 | killed | a7/pkg_macro_definition_unused/s4, a7/pkg_macro_definition_unused/s6 |
| parenthesised_admitted | m24 | parenthesised definitions admitted | P10 | killed | a7/pkg_callable_typeof/s4, a7/pkg_callable_typeof/s6 |
| refuted_kept | m25 | only VERIFIED turned to UNKNOWN (REFUTED kept) | D17 | killed | a7/key_equations_real_wrong/s4, a7/key_equations_real_wrong/s6 |
| a7a_code_unparsed | m26 | the A7a reason code 'unparsed' | F17 | killed | a7/callee_abstractvector_tuple_arg/s4, a7/callee_float_literal_arg/s4, a7/callee_svector_int_param/s4, a7/ctor_outer_integer/s4, a7/ctor_outer_integer/s6, a7/helper_forward_most_specific/s4, a7/helper_forward_most_specific/s6, a7/helper_integer_only/s6 ... |

25 of 26 killed by a check; 0 crashed; 1 survived, of which 0 argued equivalent below and 1 open (eval_tokens_off).

## Equivalents table

| mutant | why no input separates it |
|---|---|
| eval_tokens_off | not equivalent: on every toy an eval / @eval / Meta.parse also sits in a top-level statement the top-level rule refuses (or in a read body); `const X = eval(Meta.parse("f(x) = x"))` separates them (the const form is admitted, the token rule refuses it). No f5 / a7 toy has that form; tests/test_ec_s4_v4_a7.py checks it as a unit case. |

