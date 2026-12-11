# A6 mutation round: mutants of dispatch_unique.py on the A6 toys

Killed = some toy's checks differ from those of the unmutated module, or the run crashed. Regenerate: `uv run python benchmark/ec_s4/v4/mutate_a6.py`.

33 A6 toys; unmutated failing toys (the two misses): a6:macro_method, a6:sibling_abstract.

| mutant | breaks | killed | by toys |
|---|---|---|---|
| c1_off | (c1) an import / using of the name not seen | yes | a6:imported_name |
| c2_ext_off | (c2) ext/ methods neither counted nor failing | yes | a6:ext_method |
| c2_unindexed_off | (c2) unindexed src/ definitions neither counted nor failing | NO |  |
| c2_qualified_off | (c2) a qualified / parenthesised / alias definition at an indexed line accepted | NO |  |
| c2_interpolated_off | (c2) a definition with an interpolated or unreadable name accepted | NO |  |
| c3_off | (c3) a macro definition in the source not seen | NO |  |
| c4_off | (c4) eval / @eval not seen | NO |  |
| c5_off | (c5) a non-annotation macro call naming the function not seen | NO |  |
| fails_ignored | c1-c5 recorded but the call decided anyway | yes | a6:ext_method, a6:imported_name |
| count_indexed_only | scope: only indexed src/ methods counted (ext/ and unindexed ones do not bring a call into scope) | yes | a6:ext_method |
| single_method_in_scope | scope: a function with one method also in scope | yes | a6:float_specialised, a6:single_method_narrowed |
| bare_declaration_counted | amendment 20261211T110315Z reverted: `function f end` counted as a method | NO |  |
| macro_made_trusted | a method made by a macro judged by its parsed signature | NO |  |
| maybe_as_yes | a position judged maybe read as yes | yes | a6:bounded_type_parameter |
| maybe_as_no | maybe methods ignored: one yes beside maybes is picked | yes | a6:narrowed_type_parameter |
| most_specific_restored | several applicable: the frozen resolve's most specific pick read | yes | a6:abstract_declared_argument, a6:default_argument, a6:narrowed_type_parameter, a6:two_applicable, a6:untyped_fallback, a6:vararg |
| defaults_ignored | a default-argument method applies only with every argument given (the frozen rule) | yes | a6:default_argument |
| vararg_ignored | a vararg parameter read as one positional parameter (the frozen rule) | yes | a6:vararg |
| not_read_check_off | the one applicable method read even with keyword / default / vararg parameters | yes | a6:keyword_method |
| keywords_read | a method with keyword parameters counted as plain | yes | a6:keyword_method |
| curly_bare | a parameter type with {...} judged by its bare name (the frozen rule) | yes | a6:bounded_type_parameter |
| bounded_param_free | a bounded type variable inside braces read as free | yes | a6:bounded_type_parameter |
| bounded_var_yes | a parameter typed by a bounded type variable read as yes | NO |  |
| diagonal_ignored | a type variable used in two places read as unconstrained | NO |  |
| float_specific_yes | a float-specific parameter type read as yes for a real scalar | NO |  |
| int64_alias_dropped | Int no longer matches Int64 | yes | a6:int_literal_int64 |
| unknown_arg_yes | an argument of unknown type matches any parameter type | NO |  |
| subtype_param_yes | a parameter type below the argument's declared type read as yes | NO |  |
| unknown_chain_disjoint | an unknown supertype chain read as disjoint | NO |  |
| r2_deferral_off | A6 also decides calls R2 refuses (Float-type-specialised dispatch) | yes | a6:float_specialised |
| no_method_frozen | no applicable method: the frozen resolve's answer used | NO |  |
| tag_on_unknown | the tag also on an UNKNOWN with a pick | NO |  |
| tag_without_pick | the tag on every decided verdict, with or without a pick | yes | a6:single_method_narrowed |
| no_tag | the tag never added | yes | a6:evalpoly, a6:float_claim, a6:fragment, a6:free_type_parameter, a6:int_literal_int64, a6:muladd, a6:other_arity, a6:other_dimension_swapped ... |
| reason_not_rewritten | the reason text of an A6 refusal left as the frozen text | NO |  |

18 of 35 killed.

Survivors:
- c2_unindexed_off: (not predicted before the run)
- c2_qualified_off: no toy has a qualified, parenthesised or alias definition of a several-method function in src/ at a line the reader indexed (M9's qualified definition is in ext/).
- c2_interpolated_off: no toy has an interpolated definition (`@eval $f(...) = ...`); M11 uses @eval with a plain name, which c4 refuses anyway.
- c3_off: M10's macro body also holds an unindexed definition (c2), and the frozen D7 refuses it first, so c3 alone is not exercised.
- c4_off: (not predicted before the run)
- c5_off: M11 is also caught by c4 (eval); no toy calls a non-annotation macro naming the function without eval.
- bare_declaration_counted: no A6 toy has a forward declaration; the existing A5 toy T8 and A3' toy decl_with_methods (first run, out/a6/run1/) are where it shows.
- macro_made_trusted: (not predicted before the run)
- bounded_var_yes: no toy has a parameter typed by a bare bounded type variable (`x::T where T <: Real`); M5 has its bounded variable inside braces.
- diagonal_ignored: no toy has a type variable used in two parameters.
- float_specific_yes: (not predicted before the run)
- unknown_arg_yes: (not predicted before the run)
- subtype_param_yes: M13 (velocity(u::SVector) beside velocity(u::AbstractVector)) has a yes beside it, so turning the maybe into yes still leaves two applicable methods.
- unknown_chain_disjoint: no toy has a parameter type whose supertype chain is unknown (an external type).
- no_method_frozen: no toy has a call where every method is 'no' while the frozen resolve picks one.
- tag_on_unknown: (not predicted before the run)
- reason_not_rewritten: the toys fix the reason code only ('external call'), not its text; the text is checked by the record tests, not by the toys.
