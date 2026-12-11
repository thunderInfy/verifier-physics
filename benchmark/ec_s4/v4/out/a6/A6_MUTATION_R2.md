# A6 mutation round 2: mutants of dispatch_unique.py on the A6 toys and the round-2 toys

Entry 20261211T204516Z. The 35 mutants of round 1 (mutate_a6.MUTANTS, unchanged) on the 33 A6 toys and the 16 round-2 toys (R1-R16). Killed = some toy's checks differ from those of the unmutated module (round-1 checks, plus the reader's reason text where a round-2 toy fixes it), or the run crashed. Round 1 is out/a6/A6_MUTATION.md, unchanged. Regenerate: `uv run python benchmark/ec_s4/v4/mutate_a6r2.py`.

Unmutated failing toys: a6:macro_method, a6:sibling_abstract (the two round-1 misses are a6:macro_method and a6:sibling_abstract).

| mutant | breaks | round 1 | round 2 | by round-1 toys | by round-2 toys |
|---|---|---|---|---|---|
| c1_off | (c1) an import / using of the name not seen | killed | killed | a6:imported_name |  |
| c2_ext_off | (c2) ext/ methods neither counted nor failing | killed | killed | a6:ext_method |  |
| c2_unindexed_off | (c2) unindexed src/ definitions neither counted nor failing | survived | killed |  | a6r2:two_line_declaration |
| c2_qualified_off | (c2) a qualified / parenthesised / alias definition at an indexed line accepted | survived | killed |  | a6r2:qualified_definition |
| c2_interpolated_off | (c2) a definition with an interpolated or unreadable name accepted | survived | killed |  | a6r2:interpolated_quote |
| c3_off | (c3) a macro definition in the source not seen | survived | killed |  | a6r2:macro_definition |
| c4_off | (c4) eval / @eval not seen | survived | killed |  | a6r2:eval_other_name |
| c5_off | (c5) a non-annotation macro call naming the function not seen | survived | killed |  | a6r2:macro_call_names |
| fails_ignored | c1-c5 recorded but the call decided anyway | killed | killed | a6:ext_method, a6:imported_name | a6r2:eval_other_name, a6r2:interpolated_quote, a6r2:macro_call_names, a6r2:macro_definition, a6r2:qualified_definition, a6r2:two_line_declaration |
| count_indexed_only | scope: only indexed src/ methods counted (ext/ and unindexed ones do not bring a call into scope) | killed | killed | a6:ext_method | a6r2:two_line_declaration |
| single_method_in_scope | scope: a function with one method also in scope | killed | killed | a6:float_specialised, a6:single_method_narrowed | a6r2:abstract_declared_below, a6r2:float_specific_declared |
| bare_declaration_counted | amendment 20261211T110315Z reverted: `function f end` counted as a method | survived | killed |  | a6r2:one_line_declaration |
| macro_made_trusted | a method made by a macro judged by its parsed signature | survived | killed |  | a6r2:interpolated_signature |
| maybe_as_yes | a position judged maybe read as yes | killed | killed | a6:bounded_type_parameter | a6r2:abstract_declared_below, a6r2:diagonal_variable, a6r2:float_specific_declared, a6r2:unknown_argument |
| maybe_as_no | maybe methods ignored: one yes beside maybes is picked | killed | killed | a6:narrowed_type_parameter | a6r2:interpolated_signature, a6r2:unknown_supertype_chain |
| most_specific_restored | several applicable: the frozen resolve's most specific pick read | killed | killed | a6:abstract_declared_argument, a6:default_argument, a6:narrowed_type_parameter, a6:two_applicable, a6:untyped_fallback, a6:vararg | a6r2:interpolated_signature, a6r2:unknown_supertype_chain |
| defaults_ignored | a default-argument method applies only with every argument given (the frozen rule) | killed | killed | a6:default_argument |  |
| vararg_ignored | a vararg parameter read as one positional parameter (the frozen rule) | killed | killed | a6:vararg |  |
| not_read_check_off | the one applicable method read even with keyword / default / vararg parameters | killed | killed | a6:keyword_method |  |
| keywords_read | a method with keyword parameters counted as plain | killed | killed | a6:keyword_method |  |
| curly_bare | a parameter type with {...} judged by its bare name (the frozen rule) | killed | killed | a6:bounded_type_parameter |  |
| bounded_param_free | a bounded type variable inside braces read as free | killed | killed | a6:bounded_type_parameter |  |
| bounded_var_yes | a parameter typed by a bounded type variable read as yes | survived | killed |  | a6r2:bounded_variable_disjoint |
| diagonal_ignored | a type variable used in two places read as unconstrained | survived | killed |  | a6r2:diagonal_variable |
| float_specific_yes | a float-specific parameter type read as yes for a real scalar | survived | killed |  | a6r2:float_specific_declared |
| int64_alias_dropped | Int no longer matches Int64 | killed | killed | a6:int_literal_int64 |  |
| unknown_arg_yes | an argument of unknown type matches any parameter type | survived | killed |  | a6r2:unknown_argument |
| subtype_param_yes | a parameter type below the argument's declared type read as yes | survived | killed |  | a6r2:abstract_declared_below |
| unknown_chain_disjoint | an unknown supertype chain read as disjoint | survived | killed |  | a6r2:unknown_supertype_chain |
| r2_deferral_off | A6 also decides calls R2 refuses (Float-type-specialised dispatch) | killed | killed | a6:float_specialised |  |
| no_method_frozen | no applicable method: the frozen resolve's answer used | survived | killed |  | a6r2:no_method |
| tag_on_unknown | the tag also on an UNKNOWN with a pick | survived | killed |  | a6r2:float_specific_declared, a6r2:picked_then_unknown |
| tag_without_pick | the tag on every decided verdict, with or without a pick | killed | killed | a6:single_method_narrowed |  |
| no_tag | the tag never added | killed | killed | a6:evalpoly, a6:float_claim, a6:fragment, a6:free_type_parameter, a6:int_literal_int64, a6:muladd, a6:other_arity, a6:other_dimension_swapped ... | a6r2:bounded_variable_disjoint, a6r2:one_line_declaration |
| reason_not_rewritten | the reason text of an A6 refusal left as the frozen text | survived | killed |  | a6r2:abstract_declared_below, a6r2:diagonal_variable, a6r2:eval_other_name, a6r2:float_specific_declared, a6r2:interpolated_quote, a6r2:interpolated_signature, a6r2:macro_call_names, a6r2:macro_definition ... |

**35 of 35 killed, 0 equivalent, 0 open.**

## The 17 round-1 survivors

| survivor | planned toy (entry) | status | killed by the planned toy | every round-2 toy that kills it |
|---|---|---|---|---|
| c2_unindexed_off | a6r2:two_line_declaration | killed | yes | a6r2:two_line_declaration |
| c2_qualified_off | a6r2:qualified_definition | killed | yes | a6r2:qualified_definition |
| c2_interpolated_off | a6r2:interpolated_quote | killed | yes | a6r2:interpolated_quote |
| c3_off | a6r2:macro_definition | killed | yes | a6r2:macro_definition |
| c4_off | a6r2:eval_other_name | killed | yes | a6r2:eval_other_name |
| c5_off | a6r2:macro_call_names | killed | yes | a6r2:macro_call_names |
| bare_declaration_counted | a6r2:one_line_declaration | killed | yes | a6r2:one_line_declaration |
| macro_made_trusted | a6r2:interpolated_signature | killed | yes | a6r2:interpolated_signature |
| bounded_var_yes | a6r2:bounded_variable_disjoint | killed | yes | a6r2:bounded_variable_disjoint |
| diagonal_ignored | a6r2:diagonal_variable | killed | yes | a6r2:diagonal_variable |
| float_specific_yes | a6r2:float_specific_declared | killed | yes | a6r2:float_specific_declared |
| unknown_arg_yes | a6r2:unknown_argument | killed | yes | a6r2:unknown_argument |
| subtype_param_yes | a6r2:abstract_declared_below | killed | yes | a6r2:abstract_declared_below |
| unknown_chain_disjoint | a6r2:unknown_supertype_chain | killed | yes | a6r2:unknown_supertype_chain |
| no_method_frozen | a6r2:no_method | killed | yes | a6r2:no_method |
| tag_on_unknown | a6r2:picked_then_unknown | killed | yes | a6r2:float_specific_declared, a6r2:picked_then_unknown |
| reason_not_rewritten | a6r2:two_line_declaration, a6r2:qualified_definition, a6r2:interpolated_quote, a6r2:macro_definition ... | killed | yes | a6r2:abstract_declared_below, a6r2:diagonal_variable, a6r2:eval_other_name, a6r2:float_specific_declared, a6r2:interpolated_quote, a6r2:interpolated_signature, a6r2:macro_call_names, a6r2:macro_definition ... |

Equivalent mutants (one line each on why no input separates them from the real code):
- none.

Open:
- none.
