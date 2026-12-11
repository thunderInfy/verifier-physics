# A3 mutation round: mutants of evalpoly_sum.py on the A3 toys; A2's mutants rerun with the gap toys

Killed = some toy's checks differ from those of the unmutated module, or the run crashed. Regenerate: `uv run python benchmark/ec_s4/v4/mutate_a3.py`.

## evalpoly_sum.py on the 51 A3 toys (unmutated failing toys: none)

| mutant | breaks | killed | by toys |
|---|---|---|---|
| method_check_off | (i) a same-source method of evalpoly / sum not seen | yes | a3:base_sum_method, a3:ext_method, a3:same_source_evalpoly, a3:same_source_sum |
| other_use_off | (ii) the name used other than as a callee not seen | yes | a3:binding_sum, a3:local_named_sum, a3:sum_as_value |
| import_use_off | (ii) the name in a using / import not seen | NO |  |
| ext_not_scanned | (i)-(ii) ext/ not scanned | yes | a3:ext_method |
| source_conditions_ignored | a source-wide failure recorded but the rewrite done anyway | yes | a3:base_sum_method, a3:binding_sum, a3:ext_method, a3:local_named_sum, a3:same_source_evalpoly, a3:same_source_sum, a3:sum_as_value |
| qualifier_any | (a) any qualifier X.name admitted, not only Base | yes | a3:qualified_other |
| splat_ok | (b) a splat in the call admitted | yes | a3:evalpoly_splat |
| semicolon_ok | (b) top-level `;` (keyword arguments) admitted | NO |  |
| keyword_eq_ok | (b) a top-level `name = value` argument admitted | NO |  |
| evalpoly_any_coefficients | (c) any second argument read as a one-coefficient tuple | yes | a3:coeffs_variable, a3:empty_tuple_evalpoly, a3:evalpoly_vector_coeffs |
| evalpoly_extra_args_ok | (c) evalpoly with more than two arguments admitted | NO |  |
| empty_tuple_ok | (c)/(d) the empty tuple admitted (read as `()`) | yes | a3:empty_tuple_evalpoly, a3:empty_tuple_sum |
| vector_literal_ok | (c)/(d) a vector literal [a, b] read as a tuple | yes | a3:evalpoly_vector_coeffs |
| coefficients_reversed | meaning: evalpoly's coefficients taken in reverse order | yes | a3:base_evalpoly, a3:evalpoly_linear, a3:evalpoly_multiline, a3:evalpoly_quadratic, a3:evalpoly_reversed, a3:fragment, a3:muladd_scope, a3:nested ... |
| power_off_by_one | meaning: c_i multiplied by x^(i+1) for i >= 2 | yes | a3:evalpoly_quadratic, a3:nested |
| sum_function_arg_ok | (d) sum(f, itr) read as sum(itr), f dropped | yes | a3:sum_function_argument |
| nonliteral_bound_ok | (d) a non-literal bound read as 1:2 | yes | a3:generator_length_bound, a3:generator_nonliteral_bound |
| negative_bound_sign_lost | (d) a negative bound read without its minus | NO |  |
| empty_range_ok | (d) an empty range admitted (read as `()`) | yes | a3:empty_range_sum |
| filter_ok | (d) an `if` filter or a second `for` clause not refused by its own check | NO |  |
| step_ok | (d) the one-colon check dropped (a step range reaches the bound check) | NO |  |
| in_only | (d) only `for v in`, not `=` or `∈` | yes | a3:sum_generator_elem, a3:sum_generator_eq |
| cap_off | (d) the 64-term cap dropped | yes | a3:too_many_terms |
| body_keywords_ok | (d) keywords in the generator body admitted | NO |  |
| body_lambda_ok | (d) `->` and `=` in the generator body admitted | yes | a3:generator_body_lambda |
| loopvar_call_ok | (d) the loop variable followed by ( [ { . admitted | NO |  |
| juxtaposition_bare | rewrite: a juxtaposed loop variable substituted bare (2i -> 21) | yes | a3:sum_generator_juxtaposed |
| field_substituted | rewrite: a field name equal to the loop variable substituted too | NO |  |
| single_pass | rewrite: one pass only (an outer application around an inner one is not reached) | yes | a3:nested, a3:nested_generator_shadow |
| outermost_first | rewrite: outermost in-scope applications first instead of innermost | NO |  |
| inactive_always | A3 never active | yes | a3:base_evalpoly, a3:base_sum, a3:base_sum_method, a3:binding_sum, a3:callee_sum, a3:coeffs_variable, a3:empty_range_sum, a3:empty_tuple_evalpoly ... |
| touched_always | tags whenever something was rewritten, read or not | yes | a3:not_used |
| touched_never | no A3 tag ever | yes | a3:base_evalpoly, a3:base_sum, a3:callee_sum, a3:evalpoly_linear, a3:evalpoly_multiline, a3:evalpoly_one_coefficient, a3:evalpoly_quadratic, a3:evalpoly_reversed ... |
| tag_on_unknown | A3 tags on a touched UNKNOWN too | yes | a3:muladd_g0 |
| unknown_tag_strip_off | a G0 UNKNOWN keeps the A2 / A3 tags it had | yes | a3:g0_evalpoly, a3:g0_sum |
| g0_off | G0 never applied | yes | a3:g0_evalpoly, a3:g0_sum |
| g0_untouched | G0 (and the tags) also when A3 rewrote only functions the reading did not read | NO |  |

25 of 37 killed.

Survivors:
- import_use_off: no toy names evalpoly or sum in a using / import statement (e.g. `import Base: sum`); a same-source method after such an import is still caught by (i).
- semicolon_ok: the only `;` toy (M21) is also refused by the top-level `=` check (`init = 0.0`), so the `;` check is not tested alone.
- keyword_eq_ok: the only keyword toy (M21) is refused first by the `;` check; a keyword passed after a comma (`sum(t, init = 0.0)`) is also refused as a two-argument sum.
- evalpoly_extra_args_ok: no toy calls evalpoly with three or more arguments (Julia has no such method).
- negative_bound_sign_lost: no toy has a negative generator bound.
- filter_ok: with the filter check dropped, `1:2 if i > 0` still fails the bound check (`2 if i > 0` is not an integer literal): two checks guard the same toy.
- step_ok: with one colon not required, `1:1:2` still fails the bound check (`1:2` is not an integer literal).
- body_keywords_ok: no toy has a keyword (let, if, begin, ...) in a generator body; the nested generator of T23 is rewritten before its outer one, so its `for` is gone by then.
- loopvar_call_ok: no toy follows the loop variable by `(`, `[`, `{` or `.`.
- field_substituted: no toy has a field name equal to the loop variable (e.g. `eq.i`).
- outermost_first: equivalent on these toys: an outer application whose body still holds an inner generator is refused (its body has `for`), so the inner one is rewritten first either way; for a sum of evalpolys (T14) both orders give the same text.
- g0_untouched: every float-claim toy (M10, M11, M25) has A3 touching the reading; none has a float claim with A3 rewriting only an unread function.

## svector_ctor.py (mutate_a2.MUTANTS) on the 47 A2 + gap toys (unmutated failing toys: a2:swapped_cons2prim, a2gap:orientation_index_call_result, a2gap:orientation_index_through_parameter, a2gap:swapped_rho_p_cons2prim, a2gap:two_a2_failures)

| mutant | breaks | killed | by toys |
|---|---|---|---|
| shadow_method_off | (i) a same-source method of SVector not seen | yes | a2:ext_shadow, a2:fragment_shadow, a2:shadow_method_other_arity, a2:shadow_method_same_arity |
| shadow_type_off | (i) a same-source struct / type SVector not seen | yes | a2:shadow_struct |
| shadow_binding_off | (i) a binding `SVector = ...` not seen | yes | a2:shadow_binding |
| shadow_typector_off | (i) a `(::Type{SVector})(...)` method not seen | yes | a2:type_ctor_shadow |
| shadow_import_other_off | (i) SVector imported from another module not seen | yes | a2:other_module_svector |
| shadow_src_only | (i) ext/ not checked | yes | a2:ext_shadow |
| import_always | (ii) the import condition always holds | yes | a2:fragment_with_using_other, a2:import_module_only, a2:muladd_svector_no_import, a2:no_import, a2:using_other_name, a2:using_renamed |
| import_module_counts | (ii) plain `import StaticArrays` accepted | yes | a2:import_module_only |
| import_alias_ignored | (ii) `using StaticArrays: SVector as SV` accepted | yes | a2:using_renamed |
| import_any_name | (ii) `using StaticArrays: <any name>` accepted | yes | a2:using_other_name, a2:using_renamed |
| fragment_always | fragment rule always on (imports never checked, fragment tag everywhere) | yes | a2:fragment_with_using_other, a2:import_module_only, a2:muladd_svector_no_import, a2:no_import, a2:using_other_name, a2:using_renamed |
| fragment_never | fragment rule off (the plan's letter: import required in fragments too) | yes | a2:fragment |
| fragment_any_using | a fragment with any using/import still counted a fragment | yes | a2:fragment_with_using_other |
| n_check_off | (iv) SVector{n} with n != argument count admitted | yes | a2:curly_n_mismatch |
| n_only_too_large | (iv) only n larger than the argument count refused | yes | a2:curly_n_mismatch |
| n_literal_off | (iv) a non-literal n admitted | yes | a2:curly_n_not_literal |
| t_any | (iv) any element type T admitted | yes | a2:t_expression, a2:t_integer |
| qualified_ok | (iii) a qualified X.SVector(...) admitted | yes | a2:qualified, a2gap:two_a2_failures |
| args_check_off | (v) splat / keyword arguments not refused by A2 | yes | a2:splat |
| index_off | (vi) non-literal indexing of an SVector admitted | yes | a2:nonliteral_index_local |
| index_names_ok | (vi) an index that is a name (the orientation) admitted | yes | a2:nonliteral_index_local |
| index_locals_off | (vi) only a direct SVector(...)[i] checked, not a local bound to one | yes | a2:nonliteral_index_local |
| value_check_off | (vii) SVector named other than as a callee admitted | yes | a2:ctor_as_value |
| g0_off | G0 never applied | yes | a2:g0_float_claim_float32 |
| g0_float64 | G0 applied to T = Float64 too | yes | a2:g0_float_claim_float64 |
| used_never | A2 never used (always inactive) | yes | a2:ctor_as_value, a2:curly_n, a2:curly_n_float32, a2:curly_n_float64, a2:curly_n_mismatch, a2:curly_n_not_literal, a2:ext_shadow, a2:fragment ... |
| used_key_only | only the key's method counted as read (cons2prim, helpers not) | yes | a2:ctor_as_value, a2:svector_macro |
| refusal_ignored | a refusal recorded but the verdict kept and tagged | yes | a2:curly_n_mismatch, a2:curly_n_not_literal, a2:ext_shadow, a2:fragment_shadow, a2:fragment_with_using_other, a2:import_module_only, a2:muladd_svector_no_import, a2:no_import ... |
| refusal_keeps_decided | a refused decided verdict kept (untagged) | yes | a2:curly_n_mismatch, a2:curly_n_not_literal, a2:ext_shadow, a2:fragment_shadow, a2:fragment_with_using_other, a2:import_module_only, a2:muladd_svector_no_import, a2:no_import ... |
| tag_on_unknown | [ctor:SVector] on UNKNOWN verdicts too | yes | a2:index_out_of_range, a2:svector_macro, a2:swapped_cons2prim |
| fragment_tag_off | [ctor:SVector:fragment] never added | yes | a2:fragment |
| failure_order_off | the reason code from the first failure found, not the first by (i)-(vii) | yes | a2gap:two_a2_failures |

32 of 32 killed.

