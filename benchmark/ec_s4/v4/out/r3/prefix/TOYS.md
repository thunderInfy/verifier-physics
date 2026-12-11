# Reader v4 toys (STEP 1, A1 after A5): expected vs got, and every verdict that differs from the frozen reader and from the previous v4 state

v4 = tripwire_v4.py (source as written) + muladd_prepass.py (A1) + benchmark/ec_s4/v4/reader; frozen = a3prime/tripwire_a3.py + a3prime/reader (tree 9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad, the frozen reader). Counted = tripwire then reader; reader = the pre-pass and the reader on src/. a1 = the pre-pass state (inactive / refused / rewritten); its output for the A1 toys is in out/a1/<toy>/ (A1.json, A1.diff, rewritten/). Previous v4 = out/toys.json as committed before this run (the A5 state). Regenerate: `uv run python benchmark/ec_s4/v4/run_toys_v4.py`.

## A1 toys (entry 20261211T054301Z)

| toy | entry | expected | v4 counted | v4 reader | v4 tags | a1 | frozen reader | pass |
|---|---|---|---|---|---|---|---|---|
| file_wrapper | T1 | VERIFIED | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| block_wrapper_with_defs | T2 | VERIFIED | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (block level)) | yes |
| function_level | T3 | VERIFIED | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (function level)) | yes |
| expression_level | T4 | VERIFIED | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (expression level)) | yes |
| explicit_in_scope | T5 | VERIFIED | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| all_files_wrapped | T6 | VERIFIED | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| using_selective | T7 | VERIFIED | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| negative_third_arg_correct | T8 | VERIFIED | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| nested_explicit | T9 | VERIFIED | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| statement_block_in_body | T10 | VERIFIED | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (expression level)) | yes |
| wrong_flux_wrapper | T11 | REFUTED | REFUTED | REFUTED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| wrong_sign_explicit | T12 | REFUTED | REFUTED | REFUTED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| reading_s | T13 | VERIFIED | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | VERIFIED | yes |
| key_outside_scope | T14 | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | rewritten | VERIFIED | yes |
| nested_muladd_macro | T15 | VERIFIED | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| shadow_function | M1 | UNKNOWN; reader (arithmetic macro) | UNKNOWN (package-level overload: muladd at src/math.jl:10 (A3'-1: not accepted (operator overload: muladd (muladd(unannotated, unannotated, unannotated) at src/math.jl:10 not reduced: ((a * b) + c) is none of the A3' reductions)))) | UNKNOWN (arithmetic macro) |  | refused: (i) a same-source method of muladd at src/math.jl | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| shadow_macro | M2 | UNKNOWN; reader (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | UNKNOWN (arithmetic macro) | overload:package-math | refused: (i) a same-source macro named muladd at src/ToyPkg.jl:9 | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| no_import | M3 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | UNKNOWN (arithmetic macro) | overload:package-math | refused: (ii) no `using MuladdMacro` or `using|import MuladdMacro: @muladd` in src/ | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| import_module_only | M4 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | UNKNOWN (arithmetic macro) | overload:package-math | refused: (ii) no `using MuladdMacro` or `using|import MuladdMacro: @muladd` in src/ | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| nested_fastmath | M5 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | UNKNOWN (arithmetic macro) | overload:package-math | refused: (iii) @fastmath inside a @muladd scope at src/flux.jl:17 | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| nested_macro_in_unread_function | M6 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | UNKNOWN (arithmetic macro) | overload:package-math | refused: (iii) @show inside a @muladd scope at src/flux.jl:23 | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| g0_float_claim | M7 | UNKNOWN (G0) | UNKNOWN (G0: the key's claim is about floating-point behaviour; A1 [macro:muladd] does not hold there) | UNKNOWN (G0) | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| g0_float_claim_untouched | M8 | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | rewritten | VERIFIED | yes |
| muladd_two_args | M9 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | UNKNOWN (arithmetic macro) | overload:package-math | refused: (syntax) explicit muladd call with 2 arguments (A1 reads muladd(a, b, c)) at src/flux.jl:18 | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| muladd_local_variable | M10 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | UNKNOWN (arithmetic macro) | overload:package-math | refused: (i) a binding muladd = ... at src/flux.jl:6 | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| qualified_macro | M11 | UNKNOWN | UNKNOWN (unparsed: key method not found uniquely) | UNKNOWN (unparsed) |  | refused: (syntax) a qualified @muladd (X.@muladd) at src/flux.jl:1 | UNKNOWN (unparsed: key method not found uniquely) | yes |
| mention_only | M12 | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | inactive | VERIFIED | yes |
| explicit_outside_scope_no_macro | M13 | VERIFIED | VERIFIED | VERIFIED | fn:muladd helper:math overload:package-math | inactive | VERIFIED | yes |
| args_permuted | M14 | REFUTED | REFUTED | REFUTED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| ext_shadow | M15 | UNKNOWN; reader (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | UNKNOWN (arithmetic macro) | overload:package-math | refused: (i) a same-source method of muladd at ext/ToyExt.jl | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| splat_args | M16 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | UNKNOWN (arithmetic macro) | overload:package-math | refused: (syntax) explicit muladd call with `...` in the arguments (A1 reads muladd(a, b, c)) at src/flux.jl:19 | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| key_reached_scope_only | T16 | VERIFIED | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (function level)) | yes |
| expression_scope_extent | T17 | VERIFIED | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (expression level)) | yes |
| explicit_outside_scope_with_macro | T18 | VERIFIED | VERIFIED | VERIFIED | fn:muladd helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (expression level)) | yes |
| splat_third_arg | M17 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | UNKNOWN (arithmetic macro) | overload:package-math | refused: (syntax) explicit muladd call with `...` in the arguments (A1 reads muladd(a, b, c)) at src/flux.jl:18 | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| function_level_fastmath | M18 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (function level)) | UNKNOWN (arithmetic macro) | overload:package-math | refused: (iii) @fastmath inside a @muladd scope at src/flux.jl:15 | UNKNOWN (arithmetic macro: @muladd (function level)) | yes |
| simd_in_block | M19 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | UNKNOWN (arithmetic macro) | overload:package-math | refused: (iii) @simd inside a @muladd scope at src/flux.jl:25 | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| unknown_macro | M20 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (file level)) | UNKNOWN (arithmetic macro) | overload:package-math | refused: (iii) @mymacro inside a @muladd scope at src/flux.jl:17 | UNKNOWN (arithmetic macro: @muladd (file level)) | yes |
| inline_function_let_first | T19 | VERIFIED | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (function level)) | yes |
| inline_function_assign_first | T20 | VERIFIED | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (function level)) | yes |
| inline_function_nested_blocks | T21 | VERIFIED | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (function level)) | yes |
| inbounds_inline_function | T22 | VERIFIED | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (function level)) | yes |
| inline_one_line_method | T23 | VERIFIED | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (function level)) | yes |
| one_line_method_then_fastmath | T24 | VERIFIED | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (function level)) | yes |
| expression_open_call_paren | T25 | VERIFIED | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (expression level)) | yes |
| expression_open_group_paren | T26 | VERIFIED | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (expression level)) | yes |
| expression_trailing_operator | T27 | VERIFIED | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (expression level)) | yes |
| expression_trailing_operator_comment_line | T28 | VERIFIED | VERIFIED | VERIFIED | fn:muladd helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (expression level)) | NO: tags_absent |
| expression_trailing_operator_blank_line | T29 | VERIFIED | VERIFIED | VERIFIED | fn:muladd helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (expression level)) | NO: tags_absent |
| inline_function_fastmath_late | M21 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @muladd (function level)) | UNKNOWN (arithmetic macro) | overload:package-math | refused: (iii) @fastmath inside a @muladd scope at src/flux.jl:18 | UNKNOWN (arithmetic macro: @muladd (function level)) | yes |
| inline_function_float_claim | M22 | UNKNOWN (G0) | UNKNOWN (G0: the key's claim is about floating-point behaviour; A1 [macro:muladd] does not hold there) | UNKNOWN (G0) | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (function level)) | yes |
| unread_function_loop_then_fastmath | M23 | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | refused: (iii) @fastmath inside a @muladd scope at src/flux.jl:26 | VERIFIED | yes |
| trailing_operator_comment_line_fastmath | M24 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro: @fastmath (expression level)) | UNKNOWN (arithmetic macro) | macro:muladd overload:package-math | rewritten | UNKNOWN (arithmetic macro: @muladd (expression level)) | NO: tags_absent, a1 |

50 / 53 as expected.

Verdict or reason different from the frozen reader: 31 of 53.

| toy | frozen counted | v4 counted | frozen reader | v4 reader |
|---|---|---|---|---|
| file_wrapper | UNKNOWN: arithmetic macro: @muladd (file level) | VERIFIED: None | UNKNOWN: arithmetic macro: @muladd (file level) | VERIFIED: None |
| block_wrapper_with_defs | UNKNOWN: arithmetic macro: @muladd (block level) | VERIFIED: None | UNKNOWN: arithmetic macro: @muladd (block level) | VERIFIED: None |
| function_level | UNKNOWN: arithmetic macro: @muladd (function level) | VERIFIED: None | UNKNOWN: arithmetic macro: @muladd (function level) | VERIFIED: None |
| expression_level | UNKNOWN: arithmetic macro: @muladd (expression level) | VERIFIED: None | UNKNOWN: arithmetic macro: @muladd (expression level) | VERIFIED: None |
| explicit_in_scope | UNKNOWN: arithmetic macro: @muladd (file level) | VERIFIED: None | UNKNOWN: arithmetic macro: @muladd (file level) | VERIFIED: None |
| all_files_wrapped | UNKNOWN: arithmetic macro: @muladd (file level) | VERIFIED: None | UNKNOWN: arithmetic macro: @muladd (file level) | VERIFIED: None |
| using_selective | UNKNOWN: arithmetic macro: @muladd (file level) | VERIFIED: None | UNKNOWN: arithmetic macro: @muladd (file level) | VERIFIED: None |
| negative_third_arg_correct | UNKNOWN: arithmetic macro: @muladd (file level) | VERIFIED: None | UNKNOWN: arithmetic macro: @muladd (file level) | VERIFIED: None |
| nested_explicit | UNKNOWN: arithmetic macro: @muladd (file level) | VERIFIED: None | UNKNOWN: arithmetic macro: @muladd (file level) | VERIFIED: None |
| statement_block_in_body | UNKNOWN: arithmetic macro: @muladd (expression level) | VERIFIED: None | UNKNOWN: arithmetic macro: @muladd (expression level) | VERIFIED: None |
| wrong_flux_wrapper | UNKNOWN: arithmetic macro: @muladd (file level) | REFUTED: None | UNKNOWN: arithmetic macro: @muladd (file level) | REFUTED: None |
| wrong_sign_explicit | UNKNOWN: arithmetic macro: @muladd (file level) | REFUTED: None | UNKNOWN: arithmetic macro: @muladd (file level) | REFUTED: None |
| nested_muladd_macro | UNKNOWN: arithmetic macro: @muladd (file level) | VERIFIED: None | UNKNOWN: arithmetic macro: @muladd (file level) | VERIFIED: None |
| g0_float_claim | UNKNOWN: arithmetic macro: @muladd (file level) | UNKNOWN: G0: the key's claim is about floating-point behaviour; A1 [macro:muladd] does not hold there | UNKNOWN: arithmetic macro: @muladd (file level) | UNKNOWN: G0: the key's claim is about floating-point behaviour; A1 [macro:muladd] does not hold there |
| args_permuted | UNKNOWN: arithmetic macro: @muladd (file level) | REFUTED: None | UNKNOWN: arithmetic macro: @muladd (file level) | REFUTED: None |
| key_reached_scope_only | UNKNOWN: arithmetic macro: @muladd (function level) | VERIFIED: None | UNKNOWN: arithmetic macro: @muladd (function level) | VERIFIED: None |
| expression_scope_extent | UNKNOWN: arithmetic macro: @muladd (expression level) | VERIFIED: None | UNKNOWN: arithmetic macro: @muladd (expression level) | VERIFIED: None |
| explicit_outside_scope_with_macro | UNKNOWN: arithmetic macro: @muladd (expression level) | VERIFIED: None | UNKNOWN: arithmetic macro: @muladd (expression level) | VERIFIED: None |
| inline_function_let_first | UNKNOWN: arithmetic macro: @muladd (function level) | VERIFIED: None | UNKNOWN: arithmetic macro: @muladd (function level) | VERIFIED: None |
| inline_function_assign_first | UNKNOWN: arithmetic macro: @muladd (function level) | VERIFIED: None | UNKNOWN: arithmetic macro: @muladd (function level) | VERIFIED: None |
| inline_function_nested_blocks | UNKNOWN: arithmetic macro: @muladd (function level) | VERIFIED: None | UNKNOWN: arithmetic macro: @muladd (function level) | VERIFIED: None |
| inbounds_inline_function | UNKNOWN: arithmetic macro: @muladd (function level) | VERIFIED: None | UNKNOWN: arithmetic macro: @muladd (function level) | VERIFIED: None |
| inline_one_line_method | UNKNOWN: arithmetic macro: @muladd (function level) | VERIFIED: None | UNKNOWN: arithmetic macro: @muladd (function level) | VERIFIED: None |
| one_line_method_then_fastmath | UNKNOWN: arithmetic macro: @muladd (function level) | VERIFIED: None | UNKNOWN: arithmetic macro: @muladd (function level) | VERIFIED: None |
| expression_open_call_paren | UNKNOWN: arithmetic macro: @muladd (expression level) | VERIFIED: None | UNKNOWN: arithmetic macro: @muladd (expression level) | VERIFIED: None |
| expression_open_group_paren | UNKNOWN: arithmetic macro: @muladd (expression level) | VERIFIED: None | UNKNOWN: arithmetic macro: @muladd (expression level) | VERIFIED: None |
| expression_trailing_operator | UNKNOWN: arithmetic macro: @muladd (expression level) | VERIFIED: None | UNKNOWN: arithmetic macro: @muladd (expression level) | VERIFIED: None |
| expression_trailing_operator_comment_line | UNKNOWN: arithmetic macro: @muladd (expression level) | VERIFIED: None | UNKNOWN: arithmetic macro: @muladd (expression level) | VERIFIED: None |
| expression_trailing_operator_blank_line | UNKNOWN: arithmetic macro: @muladd (expression level) | VERIFIED: None | UNKNOWN: arithmetic macro: @muladd (expression level) | VERIFIED: None |
| inline_function_float_claim | UNKNOWN: arithmetic macro: @muladd (function level) | UNKNOWN: G0: the key's claim is about floating-point behaviour; A1 [macro:muladd] does not hold there | UNKNOWN: arithmetic macro: @muladd (function level) | UNKNOWN: G0: the key's claim is about floating-point behaviour; A1 [macro:muladd] does not hold there |
| trailing_operator_comment_line_fastmath | UNKNOWN: arithmetic macro: @muladd (expression level) | UNKNOWN: arithmetic macro: @fastmath (expression level) | UNKNOWN: arithmetic macro: @muladd (expression level) | UNKNOWN: arithmetic macro: @fastmath (expression level) |

Verdict, reason or tags different from the previous v4 state: 22 of 53.

- key_reached_scope_only: previous None -> ('VERIFIED', None, 'VERIFIED', None)
- expression_scope_extent: previous None -> ('VERIFIED', None, 'VERIFIED', None)
- explicit_outside_scope_with_macro: previous None -> ('VERIFIED', None, 'VERIFIED', None)
- splat_third_arg: previous None -> ('UNKNOWN', 'arithmetic macro: @muladd (file level)', 'UNKNOWN', 'arithmetic macro: @muladd (file level)')
- function_level_fastmath: previous None -> ('UNKNOWN', 'arithmetic macro: @muladd (function level)', 'UNKNOWN', 'arithmetic macro: @muladd (function level)')
- simd_in_block: previous None -> ('UNKNOWN', 'arithmetic macro: @muladd (file level)', 'UNKNOWN', 'arithmetic macro: @muladd (file level)')
- unknown_macro: previous None -> ('UNKNOWN', 'arithmetic macro: @muladd (file level)', 'UNKNOWN', 'arithmetic macro: @muladd (file level)')
- inline_function_let_first: previous None -> ('VERIFIED', None, 'VERIFIED', None)
- inline_function_assign_first: previous None -> ('VERIFIED', None, 'VERIFIED', None)
- inline_function_nested_blocks: previous None -> ('VERIFIED', None, 'VERIFIED', None)
- inbounds_inline_function: previous None -> ('VERIFIED', None, 'VERIFIED', None)
- inline_one_line_method: previous None -> ('VERIFIED', None, 'VERIFIED', None)
- one_line_method_then_fastmath: previous None -> ('VERIFIED', None, 'VERIFIED', None)
- expression_open_call_paren: previous None -> ('VERIFIED', None, 'VERIFIED', None)
- expression_open_group_paren: previous None -> ('VERIFIED', None, 'VERIFIED', None)
- expression_trailing_operator: previous None -> ('VERIFIED', None, 'VERIFIED', None)
- expression_trailing_operator_comment_line: previous None -> ('VERIFIED', None, 'VERIFIED', None)
- expression_trailing_operator_blank_line: previous None -> ('VERIFIED', None, 'VERIFIED', None)
- inline_function_fastmath_late: previous None -> ('UNKNOWN', 'arithmetic macro: @muladd (function level)', 'UNKNOWN', 'arithmetic macro: @muladd (function level)')
- inline_function_float_claim: previous None -> ('UNKNOWN', "G0: the key's claim is about floating-point behaviour; A1 [macro:muladd] does not hold there", 'UNKNOWN', "G0: the key's claim is about floating-point behaviour; A1 [macro:muladd] does not hold there")
- unread_function_loop_then_fastmath: previous None -> ('VERIFIED', None, 'VERIFIED', None)
- trailing_operator_comment_line_fastmath: previous None -> ('UNKNOWN', 'arithmetic macro: @fastmath (expression level)', 'UNKNOWN', 'arithmetic macro: @fastmath (expression level)')

## A5 toys (entry 20261211T030746Z)

| toy | entry | expected | v4 counted | v4 reader | v4 tags | a1 | frozen reader | pass |
|---|---|---|---|---|---|---|---|---|
| nt_construct_field | T1 | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math parse:namedtuple | inactive | UNKNOWN (unparsed: field access .rho) | yes |
| nt_shorthand_construct | T2 | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math parse:namedtuple | inactive | UNKNOWN (unparsed: primitive_state: line 9: named tuple) | yes |
| nt_destructure | T3 | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math parse:namedtuple | inactive | UNKNOWN (unparsed: flux_toy: line 2: named tuple) | yes |
| nt_destructure_reordered | T4 | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math parse:namedtuple | inactive | UNKNOWN (unparsed: flux_toy: line 2: named tuple) | yes |
| nt_positional_destructure | T5 | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math parse:namedtuple | inactive | UNKNOWN (unparsed: assign) | yes |
| nt_field_of_call | T6 | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math parse:namedtuple | inactive | UNKNOWN (unparsed: field access .rho) | yes |
| nt_field_in_helper | T7 | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math parse:namedtuple | inactive | UNKNOWN (external call: field prim.p (argument type None)) | yes |
| nt_run14_shape | T8 | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math parse:namedtuple | inactive | UNKNOWN (unparsed: primitive_state: line 11: named tuple) | yes |
| nt_flux_bug | T9 | REFUTED | REFUTED | REFUTED | helper:math overload:package-math parse:namedtuple | inactive | UNKNOWN (unparsed: field access .rho) | yes |
| mut_wrong_field_name | M1 | UNKNOWN (unparsed) | UNKNOWN (unparsed: named tuple has no field pres) | UNKNOWN (unparsed) | overload:package-math parse:namedtuple | inactive | UNKNOWN (unparsed: field access .rho) | yes |
| mut_wrong_field_destructure | M2 | UNKNOWN (unparsed) | UNKNOWN (external call: global p) | UNKNOWN (external call) | overload:package-math | inactive | UNKNOWN (unparsed: flux_toy: line 2: named tuple) | NO: counted_reason_code, reader_reason_code |
| mut_local_named_like_field | M3 | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math parse:namedtuple | inactive | UNKNOWN (unparsed: field access .rho) | yes |
| mut_shorthand_takes_reassigned_local | M4 | REFUTED | REFUTED | REFUTED | helper:math overload:package-math parse:namedtuple | inactive | UNKNOWN (unparsed: primitive_state: line 10: named tuple) | yes |
| mut_field_order_by_name | M5 | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math parse:namedtuple | inactive | UNKNOWN (unparsed: field access .rho) | yes |
| mut_field_order_positional | M6 | REFUTED | REFUTED | REFUTED | helper:math overload:package-math parse:namedtuple | inactive | UNKNOWN (unparsed: assign) | yes |
| mut_splat | M7 | UNKNOWN (unparsed) | UNKNOWN (unparsed: splat) | UNKNOWN (unparsed) | overload:package-math | inactive | UNKNOWN (unparsed: flux_toy: line 2: named tuple) | yes |
| mut_splat_with_field | M8 | UNKNOWN (unparsed) | UNKNOWN (unparsed: splat) | UNKNOWN (unparsed) | overload:package-math | inactive | UNKNOWN (unparsed: flux_toy: line 4: named tuple) | yes |
| mut_duplicate_field | M9 | UNKNOWN (unparsed) | UNKNOWN (unparsed: primitive_state: line 9: named tuple with a repeated field name) | UNKNOWN (unparsed) | overload:package-math | inactive | UNKNOWN (unparsed: field access .rho) | yes |
| mut_positional_index | M10 | UNKNOWN (unparsed) | UNKNOWN (unparsed: index out of range or not a vector) | UNKNOWN (unparsed) | overload:package-math parse:namedtuple | inactive | UNKNOWN (unparsed: field access .v1) | yes |
| mut_returns_namedtuple | M11 | UNKNOWN (unparsed) | UNKNOWN (unparsed: the method does not return a vector of scalars) | UNKNOWN (unparsed) | helper:math overload:package-math parse:namedtuple | inactive | UNKNOWN (unparsed: field access .rho) | yes |
| mut_field_of_non_namedtuple_local | M12 | UNKNOWN (unparsed) | UNKNOWN (unparsed: field access .gamma) | UNKNOWN (unparsed) | helper:math overload:package-math parse:namedtuple | inactive | UNKNOWN (unparsed: field access .rho) | yes |
| mut_arith_on_namedtuple | M13 | UNKNOWN (unparsed) | UNKNOWN (unparsed: operator + on these operands) | UNKNOWN (unparsed) | overload:package-math parse:namedtuple | inactive | UNKNOWN (unparsed: field access .rho) | yes |
| mut_destructure_non_namedtuple | M14 | UNKNOWN (unparsed) | UNKNOWN (unparsed: named tuple destructuring of a value that is not a NamedTuple) | UNKNOWN (unparsed) | overload:package-math | inactive | UNKNOWN (unparsed: flux_toy: line 2: named tuple) | yes |

22 / 23 as expected.

Verdict or reason different from the frozen reader: 23 of 23.

| toy | frozen counted | v4 counted | frozen reader | v4 reader |
|---|---|---|---|---|
| nt_construct_field | UNKNOWN: unparsed: field access .rho | VERIFIED: None | UNKNOWN: unparsed: field access .rho | VERIFIED: None |
| nt_shorthand_construct | UNKNOWN: unparsed: primitive_state: line 9: named tuple | VERIFIED: None | UNKNOWN: unparsed: primitive_state: line 9: named tuple | VERIFIED: None |
| nt_destructure | UNKNOWN: unparsed: flux_toy: line 2: named tuple | VERIFIED: None | UNKNOWN: unparsed: flux_toy: line 2: named tuple | VERIFIED: None |
| nt_destructure_reordered | UNKNOWN: unparsed: flux_toy: line 2: named tuple | VERIFIED: None | UNKNOWN: unparsed: flux_toy: line 2: named tuple | VERIFIED: None |
| nt_positional_destructure | UNKNOWN: unparsed: assign | VERIFIED: None | UNKNOWN: unparsed: assign | VERIFIED: None |
| nt_field_of_call | UNKNOWN: unparsed: field access .rho | VERIFIED: None | UNKNOWN: unparsed: field access .rho | VERIFIED: None |
| nt_field_in_helper | UNKNOWN: external call: field prim.p (argument type None) | VERIFIED: None | UNKNOWN: external call: field prim.p (argument type None) | VERIFIED: None |
| nt_run14_shape | UNKNOWN: unparsed: primitive_state: line 11: named tuple | VERIFIED: None | UNKNOWN: unparsed: primitive_state: line 11: named tuple | VERIFIED: None |
| nt_flux_bug | UNKNOWN: unparsed: field access .rho | REFUTED: None | UNKNOWN: unparsed: field access .rho | REFUTED: None |
| mut_wrong_field_name | UNKNOWN: unparsed: field access .rho | UNKNOWN: unparsed: named tuple has no field pres | UNKNOWN: unparsed: field access .rho | UNKNOWN: unparsed: named tuple has no field pres |
| mut_wrong_field_destructure | UNKNOWN: unparsed: flux_toy: line 2: named tuple | UNKNOWN: external call: global p | UNKNOWN: unparsed: flux_toy: line 2: named tuple | UNKNOWN: external call: global p |
| mut_local_named_like_field | UNKNOWN: unparsed: field access .rho | VERIFIED: None | UNKNOWN: unparsed: field access .rho | VERIFIED: None |
| mut_shorthand_takes_reassigned_local | UNKNOWN: unparsed: primitive_state: line 10: named tuple | REFUTED: None | UNKNOWN: unparsed: primitive_state: line 10: named tuple | REFUTED: None |
| mut_field_order_by_name | UNKNOWN: unparsed: field access .rho | VERIFIED: None | UNKNOWN: unparsed: field access .rho | VERIFIED: None |
| mut_field_order_positional | UNKNOWN: unparsed: assign | REFUTED: None | UNKNOWN: unparsed: assign | REFUTED: None |
| mut_splat | UNKNOWN: unparsed: flux_toy: line 2: named tuple | UNKNOWN: unparsed: splat | UNKNOWN: unparsed: flux_toy: line 2: named tuple | UNKNOWN: unparsed: splat |
| mut_splat_with_field | UNKNOWN: unparsed: flux_toy: line 4: named tuple | UNKNOWN: unparsed: splat | UNKNOWN: unparsed: flux_toy: line 4: named tuple | UNKNOWN: unparsed: splat |
| mut_duplicate_field | UNKNOWN: unparsed: field access .rho | UNKNOWN: unparsed: primitive_state: line 9: named tuple with a repeated field name | UNKNOWN: unparsed: field access .rho | UNKNOWN: unparsed: primitive_state: line 9: named tuple with a repeated field name |
| mut_positional_index | UNKNOWN: unparsed: field access .v1 | UNKNOWN: unparsed: index out of range or not a vector | UNKNOWN: unparsed: field access .v1 | UNKNOWN: unparsed: index out of range or not a vector |
| mut_returns_namedtuple | UNKNOWN: unparsed: field access .rho | UNKNOWN: unparsed: the method does not return a vector of scalars | UNKNOWN: unparsed: field access .rho | UNKNOWN: unparsed: the method does not return a vector of scalars |
| mut_field_of_non_namedtuple_local | UNKNOWN: unparsed: field access .rho | UNKNOWN: unparsed: field access .gamma | UNKNOWN: unparsed: field access .rho | UNKNOWN: unparsed: field access .gamma |
| mut_arith_on_namedtuple | UNKNOWN: unparsed: field access .rho | UNKNOWN: unparsed: operator + on these operands | UNKNOWN: unparsed: field access .rho | UNKNOWN: unparsed: operator + on these operands |
| mut_destructure_non_namedtuple | UNKNOWN: unparsed: flux_toy: line 2: named tuple | UNKNOWN: unparsed: named tuple destructuring of a value that is not a NamedTuple | UNKNOWN: unparsed: flux_toy: line 2: named tuple | UNKNOWN: unparsed: named tuple destructuring of a value that is not a NamedTuple |

Verdict, reason or tags different from the previous v4 state: 0 of 23.

## A3' toys (37; expectations of make_toys.py)

| toy | entry | expected | v4 counted | v4 reader | v4 tags | a1 | frozen reader | pass |
|---|---|---|---|---|---|---|---|---|
| sqrt_nan_intrinsic |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | inactive | VERIFIED | yes |
| sqrt_nan_real_only |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | inactive | VERIFIED | yes |
| sqrt_off_by_factor |  | UNKNOWN (package-level overload); reader (operator overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Real) at src/math.jl:10 not reduced: (1.01 * Base.sqrt(x)) is none of the A3' reductions)))) | UNKNOWN (operator overload) |  | inactive | UNKNOWN (operator overload: sqrt) | yes |
| sqrt_plus_epsilon |  | UNKNOWN (package-level overload); reader (operator overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Real) at src/math.jl:10 not reduced: (Base.sqrt(x) + 1.0e-14) is none of the A3' reductions)))) | UNKNOWN (operator overload) |  | inactive | UNKNOWN (operator overload: sqrt) | yes |
| sqrt_guard_wrong_side |  | UNKNOWN (package-level overload); reader (operator overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Real) at src/math.jl:10 not reduced: `x > zero(x)` is not decided on x >= 0 (sqrt's domain))))) | UNKNOWN (operator overload) |  | inactive | UNKNOWN (operator overload: sqrt) | yes |
| sqrt_wrong_intrinsic |  | UNKNOWN (package-level overload); reader (type-specialised dispatch) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (type-specialised dispatch: sqrt: sqrt(Float64) at src/math.jl:11 is not sqrt (ccall of 'llvm.log.f64', not an intrinsic for sqrt in the A3' whitelist), and a number type selects it over another method: sqrt(Float64) at src/math.jl:11 vs sqrt(Real) at src/math.jl:10))) | UNKNOWN (type-specialised dispatch) |  | inactive | UNKNOWN (type-specialised dispatch: sqrt: sqrt(Float64) at src/math.jl:11 is not sqrt (ccall of 'llvm.log.f64', not an intrinsic for sqrt in the A3' whitelist), and a number type selects it over another method: sqrt(Float64) at src/math.jl:11 vs sqrt(Real) at src/math.jl:10) | yes |
| m2_f32_intrinsic_in_float64_method |  | UNKNOWN (package-level overload); reader (operator overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Float64) at src/math.jl:10 not reduced: llvm.sqrt.f32 returns Float32; the ccall's return type is Float64)))) | UNKNOWN (operator overload) |  | inactive | UNKNOWN (operator overload: sqrt) | yes |
| m2_return_type_mismatch |  | UNKNOWN (package-level overload); reader (operator overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Float64) at src/math.jl:10 not reduced: llvm.sqrt.f64 returns Float64; the ccall's return type is Float32)))) | UNKNOWN (operator overload) |  | inactive | UNKNOWN (operator overload: sqrt) | yes |
| m2_argument_type_mismatch |  | UNKNOWN (package-level overload); reader (operator overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Float64) at src/math.jl:10 not reduced: llvm.sqrt.f64 takes (Float64,); the ccall's argument types are (tuple))))) | UNKNOWN (operator overload) |  | inactive | UNKNOWN (operator overload: sqrt) | yes |
| m2_method_type_mismatch |  | UNKNOWN (package-level overload); reader (operator overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Float32) at src/math.jl:10 not reduced: llvm.sqrt.f64 is Float64 in and out; the method's argument is Float32)))) | UNKNOWN (operator overload) |  | inactive | UNKNOWN (operator overload: sqrt) | yes |
| m2_float32_all_match |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | inactive | VERIFIED | yes |
| m2_return_annotation_mismatch |  | UNKNOWN (package-level overload); reader (operator overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (operator overload: sqrt (sqrt(Float64) at src/math.jl:10 not reduced: llvm.sqrt.f64 returns Float64; the method's return type is Float32)))) | UNKNOWN (operator overload) |  | inactive | UNKNOWN (operator overload: sqrt) | yes |
| lnmean_named_but_arithmetic |  | UNKNOWN (operator overload) | UNKNOWN (operator overload: ln_mean) | UNKNOWN (operator overload) |  | inactive | UNKNOWN (operator overload: ln_mean) | yes |
| lnmean_wrong_series_coefficient |  | UNKNOWN (operator overload) | UNKNOWN (operator overload: ln_mean) | UNKNOWN (operator overload) |  | inactive | UNKNOWN (operator overload: ln_mean) | yes |
| lnmean_wide_switch |  | UNKNOWN (operator overload) | UNKNOWN (operator overload: ln_mean) | UNKNOWN (operator overload) |  | inactive | UNKNOWN (operator overload: ln_mean) | yes |
| lnmean_no_diagonal_branch |  | UNKNOWN (operator overload) | UNKNOWN (operator overload: ln_mean) | UNKNOWN (operator overload) |  | inactive | UNKNOWN (operator overload: ln_mean) | yes |
| lnmean_exact_with_diagonal |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | inactive | VERIFIED | yes |
| lnmean_promote_forward |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | inactive | VERIFIED | yes |
| log_package_forward |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | inactive | VERIFIED | yes |
| log_package_wrong_in_helper |  | UNKNOWN (package-level overload); reader (operator overload) | UNKNOWN (package-level overload: log at src/math.jl:10 (A3'-1: not accepted (operator overload: log (log(Real) at src/math.jl:10 not reduced: (2 * Base.log(x)) is none of the A3' reductions)))) | UNKNOWN (operator overload) |  | inactive | UNKNOWN (operator overload: log) | yes |
| pref_default_selects_true_sqrt |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | inactive | VERIFIED | yes |
| pref_default_selects_wrong_sqrt |  | UNKNOWN (package-level overload); reader (operator overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:13 (A3'-1: not accepted (operator overload: sqrt (sqrt(Real) at src/math.jl:13 not reduced: (2 * Base.sqrt(x)) is none of the A3' reductions)))) | UNKNOWN (operator overload) |  | inactive | UNKNOWN (operator overload: sqrt) | yes |
| pref_not_static |  | UNKNOWN (package-level overload); reader (operator overload) | UNKNOWN (package-level overload: sqrt at src/math.jl:11 (A3'-2: inside @static if at src/math.jl:10 whose condition is not decided statically (_PREFERENCE_SQRT is not a preference constant with a static default))) | UNKNOWN (operator overload) |  | inactive | UNKNOWN (operator overload: sqrt (inside @static if not decided: _PREFERENCE_SQRT is not a preference constant with a static default (src/math.jl:10))) | yes |
| c2_pref_bool_default |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | inactive | VERIFIED | yes |
| c2_log_intrinsic_in_helper |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | inactive | VERIFIED | yes |
| float64_only_with_wrong_generic |  | UNKNOWN (package-level overload); reader (type-specialised dispatch) | UNKNOWN (package-level overload: sqrt at src/math.jl:10 (A3'-1: not accepted (type-specialised dispatch: sqrt: sqrt(Real) at src/math.jl:11 is not sqrt ((2 * Base.sqrt(x)) is none of the A3' reductions), and a number type selects it over another method: sqrt(Real) at src/math.jl:11 vs sqrt(Float64) at src/math.jl:10))) | UNKNOWN (type-specialised dispatch) |  | inactive | UNKNOWN (type-specialised dispatch: sqrt: sqrt(Real) at src/math.jl:11 is not sqrt ((2 * Base.sqrt(x)) is none of the A3' reductions), and a number type selects it over another method: sqrt(Real) at src/math.jl:11 vs sqrt(Float64) at src/math.jl:10) | yes |
| float64_only_single_method |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | inactive | VERIFIED | yes |
| ext_device_override |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | inactive | VERIFIED | yes |
| ext_cpu_override_wrong |  | UNKNOWN (package-level overload) | UNKNOWN (package-level overload: sqrt at ext/ToyExt.jl:3 (A3'-4: a CPU method in an extension, judged with src/: not accepted (type-specialised dispatch: sqrt: sqrt(Float64) at ext/ToyExt.jl:3 is not sqrt ((2.0 * Base.sqrt(x)) is none of the A3' reductions), and a number type selects it over another method: sqrt(Float64) at ext/ToyExt.jl:3 vs sqrt(Real) at src/math.jl:10; sqrt(Float64) at ext/ToyExt.jl:3 vs sqrt(Float32) at src/math.jl:12))) | VERIFIED |  | inactive | VERIFIED | yes |
| decl_with_methods |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | inactive | VERIFIED | yes |
| decl_without_methods |  | UNKNOWN (external call) | UNKNOWN (external call: cons2prim) | UNKNOWN (external call) | overload:package-math | inactive | UNKNOWN (external call: cons2prim) | yes |
| struct_nextline_ctor |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | inactive | VERIFIED | yes |
| struct_nextline_ctor_wrong |  | REFUTED | REFUTED | REFUTED | helper:math overload:package-math | inactive | REFUTED | yes |
| struct_nextline_no_ctor |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | inactive | VERIFIED | yes |
| unused_shadow_max |  | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | inactive | VERIFIED | yes |
| used_shadow_max |  | UNKNOWN (operator overload) | UNKNOWN (operator overload: max) | UNKNOWN (operator overload) | overload:package-math | inactive | UNKNOWN (operator overload: max) | yes |
| qualified_max_unused |  | UNKNOWN (operator overload) | UNKNOWN (operator overload: max) | UNKNOWN (operator overload) | overload:package-math | inactive | UNKNOWN (operator overload: max) | yes |

37 / 37 as expected.

Verdict or reason different from the frozen reader: 0 of 37.

Verdict, reason or tags different from the previous v4 state: 0 of 37.

