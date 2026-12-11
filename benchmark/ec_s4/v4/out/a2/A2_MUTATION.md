# A2 mutation round: mutants of svector_ctor.py on the 43 A2 toys

Killed = some toy's checks differ from those of the unmutated module (whose failing toys are: swapped_cons2prim), or the run crashed. Regenerate: `uv run python benchmark/ec_s4/v4/mutate_a2.py`.

| mutant | breaks | killed | by toys |
|---|---|---|---|
| shadow_method_off | (i) a same-source method of SVector not seen | yes | ext_shadow, fragment_shadow, shadow_method_other_arity, shadow_method_same_arity |
| shadow_type_off | (i) a same-source struct / type SVector not seen | yes | shadow_struct |
| shadow_binding_off | (i) a binding `SVector = ...` not seen | yes | shadow_binding |
| shadow_typector_off | (i) a `(::Type{SVector})(...)` method not seen | yes | type_ctor_shadow |
| shadow_import_other_off | (i) SVector imported from another module not seen | yes | other_module_svector |
| shadow_src_only | (i) ext/ not checked | yes | ext_shadow |
| import_always | (ii) the import condition always holds | yes | fragment_with_using_other, import_module_only, muladd_svector_no_import, no_import, using_other_name, using_renamed |
| import_module_counts | (ii) plain `import StaticArrays` accepted | yes | import_module_only |
| import_alias_ignored | (ii) `using StaticArrays: SVector as SV` accepted | yes | using_renamed |
| import_any_name | (ii) `using StaticArrays: <any name>` accepted | yes | using_other_name, using_renamed |
| fragment_always | fragment rule always on (imports never checked, fragment tag everywhere) | yes | fragment_with_using_other, import_module_only, muladd_svector_no_import, no_import, using_other_name, using_renamed |
| fragment_never | fragment rule off (the plan's letter: import required in fragments too) | yes | fragment |
| fragment_any_using | a fragment with any using/import still counted a fragment | yes | fragment_with_using_other |
| n_check_off | (iv) SVector{n} with n != argument count admitted | yes | curly_n_mismatch |
| n_only_too_large | (iv) only n larger than the argument count refused | yes | curly_n_mismatch |
| n_literal_off | (iv) a non-literal n admitted | yes | curly_n_not_literal |
| t_any | (iv) any element type T admitted | yes | t_expression, t_integer |
| qualified_ok | (iii) a qualified X.SVector(...) admitted | yes | qualified |
| args_check_off | (v) splat / keyword arguments not refused by A2 | yes | splat |
| index_off | (vi) non-literal indexing of an SVector admitted | yes | nonliteral_index_local |
| index_names_ok | (vi) an index that is a name (the orientation) admitted | yes | nonliteral_index_local |
| index_locals_off | (vi) only a direct SVector(...)[i] checked, not a local bound to one | yes | nonliteral_index_local |
| value_check_off | (vii) SVector named other than as a callee admitted | yes | ctor_as_value |
| g0_off | G0 never applied | yes | g0_float_claim_float32 |
| g0_float64 | G0 applied to T = Float64 too | yes | g0_float_claim_float64 |
| used_never | A2 never used (always inactive) | yes | ctor_as_value, curly_n, curly_n_float32, curly_n_float64, curly_n_mismatch, curly_n_not_literal, ext_shadow, fragment, fragment_shadow, fragment_with_using_other, g0_float_claim_float32, g0_float_claim_float64, import_module_only, import_selective, index_out_of_range, literal_index_callee, literal_index_local, muladd_and_svector, muladd_and_svector_wrong, muladd_svector_no_import, no_import, nonliteral_index_callee, nonliteral_index_local, other_module_svector, plain, qualified, reading_s, shadow_binding, shadow_method_other_arity, shadow_method_same_arity, shadow_struct, splat, svector_macro, swapped_cons2prim, swapped_return, t_expression, t_integer, type_ctor_shadow, using_other_name, using_renamed, using_selective, wrong_flux |
| used_key_only | only the key's method counted as read (cons2prim, helpers not) | yes | ctor_as_value, svector_macro |
| refusal_ignored | a refusal recorded but the verdict kept and tagged | yes | curly_n_mismatch, curly_n_not_literal, ext_shadow, fragment_shadow, fragment_with_using_other, import_module_only, muladd_svector_no_import, no_import, nonliteral_index_local, other_module_svector, qualified, shadow_binding, shadow_method_other_arity, t_expression, t_integer, type_ctor_shadow, using_other_name, using_renamed |
| refusal_keeps_decided | a refused decided verdict kept (untagged) | yes | curly_n_mismatch, curly_n_not_literal, ext_shadow, fragment_shadow, fragment_with_using_other, import_module_only, muladd_svector_no_import, no_import, nonliteral_index_local, other_module_svector, qualified, shadow_binding, shadow_method_other_arity, t_expression, t_integer, type_ctor_shadow, using_other_name, using_renamed |
| tag_on_unknown | [ctor:SVector] on UNKNOWN verdicts too | yes | index_out_of_range, svector_macro, swapped_cons2prim |
| fragment_tag_off | [ctor:SVector:fragment] never added | yes | fragment |
| failure_order_off | the reason code from the first failure found, not the first by (i)-(vii) | NO |  |

31 of 32 killed.

