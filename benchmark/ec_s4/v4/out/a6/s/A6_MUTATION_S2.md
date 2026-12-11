# A6 mutation round, single-method amendment 20261211T230653Z: mutants of dispatch_unique.py on the A6, round-2 and S toys

Entry 20261211T223154Z. The 35 mutants of round 1 (mutate_a6.MUTANTS, unchanged) and the new N1-N5 on the 33 A6 toys, the 16 round-2 toys and the 12 S toys. Killed = some toy's checks differ from those of the unmutated module (verdicts, reason codes, tags, absent tags, scope, A6 state, the reader's reason text where a toy fixes it), counting only toys that did not crash under the mutant; a mutant whose only differences are crashes is a crash kill. Rounds 1 and 2 (out/a6/A6_MUTATION.md, out/a6/A6_MUTATION_R2.md) are unchanged. Regenerate: `uv run python benchmark/ec_s4/v4/mutate_a6s.py`.

Unmutated failing toys (misses against their manifests): a6:macro_method, a6:sibling_abstract, a6:single_method_narrowed, a6r2:abstract_declared_below, a6r2:float_specific_declared, a6r2:two_line_declaration.

| mutant | origin | breaks | status | by A6 toys | by round-2 toys | by S toys | by S2 toys |
|---|---|---|---|---|---|---|---|
| c1_off | round 1 | (c1) an import / using of the name not seen | killed | a6:imported_name |  |  |  |
| c2_ext_off | round 1 | (c2) ext/ methods neither counted nor failing | killed | a6:ext_method |  |  |  |
| c2_unindexed_off | round 1 | (c2) unindexed src/ definitions neither counted nor failing | killed |  |  | a6s:two_line_declaration_qualified |  |
| c2_qualified_off | round 1 | (c2) a qualified / parenthesised / alias definition at an indexed line accepted | killed |  | a6r2:qualified_definition |  |  |
| c2_interpolated_off | round 1 | (c2) a definition with an interpolated or unreadable name accepted | killed |  | a6r2:interpolated_quote |  |  |
| c3_off | round 1 | (c3) a macro definition in the source not seen | killed |  | a6r2:macro_definition |  |  |
| c4_off | round 1 | (c4) eval / @eval not seen | killed |  | a6r2:eval_other_name |  |  |
| c5_off | round 1 | (c5) a non-annotation macro call naming the function not seen | killed |  | a6r2:macro_call_names |  |  |
| fails_ignored | round 1 | c1-c5 recorded but the call decided anyway | killed | a6:ext_method, a6:imported_name | a6r2:eval_other_name, a6r2:interpolated_quote, a6r2:macro_call_names, a6r2:macro_definition, a6r2:qualified_definition | a6s:two_line_declaration_qualified |  |
| count_indexed_only | round 1 | scope: only indexed src/ methods counted (ext/ and unindexed ones do not bring a call into scope) | killed | a6:ext_method |  |  |  |
| single_method_in_scope | round 1 | scope: a function with one method also in scope | killed | a6:float_specialised |  | a6s:abstract_param_applies, a6s:bounded_where_applies, a6s:diagonal_where, a6s:float64_single, a6s:k1_bounded_float32, a6s:k1_narrowed ... | a6s2:shadowed_tabled_name |
| bare_declaration_counted | round 1 | amendment 20261211T110315Z reverted: `function f end` counted as a method | killed |  | a6r2:one_line_declaration, a6r2:two_line_declaration | a6s:two_line_declaration_single, a6s:two_line_declaration_two_methods |  |
| macro_made_trusted | round 1 | a method made by a macro judged by its parsed signature | killed |  | a6r2:interpolated_signature |  |  |
| maybe_as_yes | round 1 | a position judged maybe read as yes | killed | a6:bounded_type_parameter, a6:single_method_narrowed | a6r2:abstract_declared_below, a6r2:diagonal_variable, a6r2:float_specific_declared, a6r2:unknown_argument | a6s:diagonal_where, a6s:float64_single, a6s:k1_bounded_float32, a6s:k1_narrowed, a6s:state_typed_single, a6s:unknown_argument_single | a6s2:key_abstract_state |
| maybe_as_no | round 1 | maybe methods ignored: one yes beside maybes is picked | killed | a6:narrowed_type_parameter | a6r2:interpolated_signature, a6r2:unknown_supertype_chain |  |  |
| most_specific_restored | round 1 | several applicable: the frozen resolve's most specific pick read | killed | a6:default_argument, a6:narrowed_type_parameter, a6:two_applicable, a6:untyped_fallback, a6:vararg | a6r2:interpolated_signature, a6r2:unknown_supertype_chain |  |  |
| defaults_ignored | round 1 | a default-argument method applies only with every argument given (the frozen rule) | killed | a6:default_argument |  |  |  |
| vararg_ignored | round 1 | a vararg parameter read as one positional parameter (the frozen rule) | killed | a6:vararg |  |  |  |
| not_read_check_off | round 1 | the one applicable method read even with keyword / default / vararg parameters | killed | a6:keyword_method |  |  |  |
| keywords_read | round 1 | a method with keyword parameters counted as plain | killed | a6:keyword_method |  |  |  |
| curly_bare | round 1 | a parameter type with {...} judged by its bare name (the frozen rule) | killed | a6:bounded_type_parameter, a6:single_method_narrowed |  | a6s:k1_bounded_float32, a6s:k1_narrowed |  |
| bounded_param_free | round 1 | a bounded type variable inside braces read as free | killed | a6:bounded_type_parameter |  | a6s:k1_bounded_float32 |  |
| bounded_var_yes | round 1 | a parameter typed by a bounded type variable read as yes | killed |  | a6r2:bounded_variable_disjoint |  |  |
| diagonal_ignored | round 1 | a type variable used in two places read as unconstrained | killed |  | a6r2:diagonal_variable |  |  |
| float_specific_yes | round 1 | a float-specific parameter type read as yes for a real scalar | equivalent |  |  |  |  |
| int64_alias_dropped | round 1 | Int no longer matches Int64 | killed | a6:int_literal_int64 |  |  |  |
| unknown_arg_yes | round 1 | an argument of unknown type matches any parameter type | killed |  | a6r2:abstract_declared_below, a6r2:float_specific_declared, a6r2:unknown_argument | a6s:state_typed_single, a6s:unknown_argument_single |  |
| subtype_param_yes | round 1 | a parameter type below the argument's declared type read as yes | killed |  |  |  | a6s2:key_abstract_state |
| unknown_chain_disjoint | round 1 | an unknown supertype chain read as disjoint | killed |  | a6r2:unknown_supertype_chain |  |  |
| r2_deferral_off | round 1 | A6 also decides calls R2 refuses (Float-type-specialised dispatch) | killed | a6:float_specialised |  |  |  |
| no_method_frozen | round 1 | no applicable method: the frozen resolve's answer used | killed |  | a6r2:no_method |  |  |
| tag_on_unknown | round 1 | the tag also on an UNKNOWN with a pick | killed |  | a6r2:float_specific_declared, a6r2:picked_then_unknown |  |  |
| tag_without_pick | round 1 | the tag on every decided verdict, with or without a pick | killed |  |  | a6s:abstract_param_applies, a6s:bounded_where_applies, a6s:two_line_declaration_single |  |
| no_tag | round 1 | the tag never added | killed | a6:evalpoly, a6:float_claim, a6:fragment, a6:free_type_parameter, a6:int_literal_int64, a6:muladd ... | a6r2:bounded_variable_disjoint, a6r2:one_line_declaration | a6s:two_line_declaration_two_methods |  |
| reason_not_rewritten | round 1 | the reason text of an A6 refusal left as the frozen text | killed |  | a6r2:diagonal_variable, a6r2:eval_other_name, a6r2:interpolated_quote, a6r2:interpolated_signature, a6r2:macro_call_names, a6r2:macro_definition ... | a6s:diagonal_where, a6s:float64_single, a6s:k1_bounded_float32, a6s:k1_narrowed, a6s:state_typed_single, a6s:two_line_declaration_qualified ... | a6s2:key_abstract_state, a6s2:shadowed_tabled_name |
| single_check_dropped | new | N1: a function's only method read whatever A6's rule says (the code before the entry) | killed | a6:single_method_narrowed | a6r2:abstract_declared_below, a6r2:float_specific_declared | a6s:diagonal_where, a6s:float64_single, a6s:k1_bounded_float32, a6s:k1_narrowed, a6s:state_typed_single, a6s:unknown_argument_single | a6s2:shadowed_tabled_name |
| single_maybe_as_yes | new | N2: a single method judged maybe read as yes | killed | a6:single_method_narrowed | a6r2:abstract_declared_below, a6r2:float_specific_declared | a6s:diagonal_where, a6s:float64_single, a6s:k1_bounded_float32, a6s:k1_narrowed, a6s:state_typed_single, a6s:unknown_argument_single |  |
| single_no_as_yes | new | N3: a single method judged no read as yes | killed |  |  |  | a6s2:shadowed_tabled_name |
| bare_declaration_pattern_restored | new | N4: the one-line `function f end` pattern in place of the parser's record | killed |  | a6r2:two_line_declaration | a6s:two_line_declaration_single, a6s:two_line_declaration_two_methods |  |
| single_frozen_pick_ignored | new | N5: A6 judges a single method also where the frozen resolve found none | killed |  |  | a6s:no_method_single |  |

**39 of 40 killed by a toy check, 0 crash kills, 1 equivalent, 0 open.**

## Equivalent mutants

| site | mutant | why no input separates it from the real code |
|---|---|---|
| dispatch_unique.bare_rel, `if t == "Float64" and bare in FLOAT_SPECIFIC:` | float_specific_yes | the line matters only for an argument of reader type Float64: in the scan an argument has a known type only as a declared parameter of a function reached through a call that was not maybe, so a Float64 one needs an earlier Float64 argument, which no key provides (states, orientation / normal, equations); and the evaluation runs only after a scan with no reason, where a float-specific parameter met an unknown argument (maybe) and refused (entry 20261211T230653Z, part 3) |

Open:
- none.
