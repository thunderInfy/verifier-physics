# A1 pre-pass mutation round 3 (entry 20261211T083105Z)

The 27 mutants of rounds 1 and 2 plus four for round 3 (r3_*), on muladd_prepass.py after rules (a) and (b) of the round-3 entry, run on the 53 A1 toys (rounds 1-2's 38 plus T19-T29 and M21-M24, written with their expectations in entry 20261211T083105Z before the code change). Killed = some toy fails a check of run_toys_v4.checks (verdict, reason code, tags, absent tags, pre-pass state) or the run crashes. Rounds 1 and 2 are in PREPASS_MUTATION.md and PREPASS_MUTATION_R2.md. Regenerate: `uv run python benchmark/ec_s4/v4/mutate_prepass.py --round3`.

## The 53 A1 toys, unmutated pre-pass (v4) and frozen reader

| toy | entry | expected | v4 counted | v4 tags | a1 | frozen reader | pass |
|---|---|---|---|---|---|---|---|
| file_wrapper | T1 | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| block_wrapper_with_defs | T2 | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| function_level | T3 | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| expression_level | T4 | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| explicit_in_scope | T5 | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| all_files_wrapped | T6 | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| using_selective | T7 | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| negative_third_arg_correct | T8 | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| nested_explicit | T9 | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| statement_block_in_body | T10 | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| wrong_flux_wrapper | T11 | REFUTED | REFUTED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| wrong_sign_explicit | T12 | REFUTED | REFUTED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| reading_s | T13 | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | VERIFIED | yes |
| key_outside_scope | T14 | VERIFIED | VERIFIED | helper:math overload:package-math | rewritten | VERIFIED | yes |
| nested_muladd_macro | T15 | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| shadow_function | M1 | UNKNOWN | UNKNOWN (package-level overload) |  | refused: (i) a same-source method of muladd at src/math.jl | UNKNOWN | yes |
| shadow_macro | M2 | UNKNOWN | UNKNOWN (arithmetic macro) | overload:package-math | refused: (i) a same-source macro named muladd at src/ToyPkg.jl:9 | UNKNOWN | yes |
| no_import | M3 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro) | overload:package-math | refused: (ii) no `using MuladdMacro` or `using|import MuladdMacro: @muladd` in src/ | UNKNOWN | yes |
| import_module_only | M4 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro) | overload:package-math | refused: (ii) no `using MuladdMacro` or `using|import MuladdMacro: @muladd` in src/ | UNKNOWN | yes |
| nested_fastmath | M5 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro) | overload:package-math | refused: (iii) @fastmath inside a @muladd scope at src/flux.jl:17 | UNKNOWN | yes |
| nested_macro_in_unread_function | M6 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro) | overload:package-math | refused: (iii) @show inside a @muladd scope at src/flux.jl:23 | UNKNOWN | yes |
| g0_float_claim | M7 | UNKNOWN (G0) | UNKNOWN (G0) | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| g0_float_claim_untouched | M8 | VERIFIED | VERIFIED | helper:math overload:package-math | rewritten | VERIFIED | yes |
| muladd_two_args | M9 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro) | overload:package-math | refused: (syntax) explicit muladd call with 2 arguments (A1 reads muladd(a, b, c)) at src/flux.jl:18 | UNKNOWN | yes |
| muladd_local_variable | M10 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro) | overload:package-math | refused: (i) a binding muladd = ... at src/flux.jl:6 | UNKNOWN | yes |
| qualified_macro | M11 | UNKNOWN | UNKNOWN (unparsed) |  | refused: (syntax) a qualified @muladd (X.@muladd) at src/flux.jl:1 | UNKNOWN | yes |
| mention_only | M12 | VERIFIED | VERIFIED | helper:math overload:package-math | inactive | VERIFIED | yes |
| explicit_outside_scope_no_macro | M13 | VERIFIED | VERIFIED | fn:muladd helper:math overload:package-math | inactive | VERIFIED | yes |
| args_permuted | M14 | REFUTED | REFUTED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| ext_shadow | M15 | UNKNOWN | UNKNOWN (arithmetic macro) | overload:package-math | refused: (i) a same-source method of muladd at ext/ToyExt.jl | UNKNOWN | yes |
| splat_args | M16 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro) | overload:package-math | refused: (syntax) explicit muladd call with `...` in the arguments (A1 reads muladd(a, b, c)) at src/flux.jl:19 | UNKNOWN | yes |
| key_reached_scope_only | T16 | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| expression_scope_extent | T17 | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| explicit_outside_scope_with_macro | T18 | VERIFIED | VERIFIED | fn:muladd helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| splat_third_arg | M17 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro) | overload:package-math | refused: (syntax) explicit muladd call with `...` in the arguments (A1 reads muladd(a, b, c)) at src/flux.jl:18 | UNKNOWN | yes |
| function_level_fastmath | M18 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro) | overload:package-math | refused: (iii) @fastmath inside a @muladd scope at src/flux.jl:15 | UNKNOWN | yes |
| simd_in_block | M19 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro) | overload:package-math | refused: (iii) @simd inside a @muladd scope at src/flux.jl:25 | UNKNOWN | yes |
| unknown_macro | M20 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro) | overload:package-math | refused: (iii) @mymacro inside a @muladd scope at src/flux.jl:17 | UNKNOWN | yes |
| inline_function_let_first | T19 | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| inline_function_assign_first | T20 | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| inline_function_nested_blocks | T21 | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| inbounds_inline_function | T22 | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| inline_one_line_method | T23 | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| one_line_method_then_fastmath | T24 | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| expression_open_call_paren | T25 | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| expression_open_group_paren | T26 | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| expression_trailing_operator | T27 | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| expression_trailing_operator_comment_line | T28 | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| expression_trailing_operator_blank_line | T29 | VERIFIED | VERIFIED | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| inline_function_fastmath_late | M21 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro) | overload:package-math | refused: (iii) @fastmath inside a @muladd scope at src/flux.jl:18 | UNKNOWN | yes |
| inline_function_float_claim | M22 | UNKNOWN (G0) | UNKNOWN (G0) | helper:math macro:muladd overload:package-math | rewritten | UNKNOWN | yes |
| unread_function_loop_then_fastmath | M23 | VERIFIED | VERIFIED | helper:math overload:package-math | refused: (iii) @fastmath inside a @muladd scope at src/flux.jl:26 | VERIFIED | yes |
| trailing_operator_comment_line_fastmath | M24 | UNKNOWN (arithmetic macro) | UNKNOWN (arithmetic macro) | overload:package-math | refused: (iii) @fastmath inside a @muladd scope at src/flux.jl:19 | UNKNOWN | yes |

53 / 53 as expected (the frozen reader's expected verdict included).

## Mutants

Unmutated baseline: 0 failing toys.

| mutant | what it breaks | killed | by (entry ids) |
|---|---|---|---|
| shadow_macro_off | (i) a same-source `macro muladd` not seen | yes | M2 |
| shadow_binding_off | (i) a binding `muladd = ...` not seen | yes | M10 |
| shadow_method_off | (i) a same-source method of muladd not seen | yes | M1, M15 |
| shadow_src_only | (i) ext/ not checked for shadowing | yes | M15 |
| import_always | (ii) the import condition always holds | yes | M3, M4 |
| import_module_counts | (ii) plain `import MuladdMacro` accepted | yes | M4 |
| nested_any_ok | (iii) any nested macro admitted | yes | M5, M6, M18, M19, M20, M21, M23, M24 |
| nested_annotations_refused | (iii) the annotations refused too (over-strict) | yes | M7, M8, M14, M22, T1, T2, T3, T5, T6, T7, T8, T9, T11, T12, T13, T14, T15, T16, T19, T20, T21, T22, T23, T24 |
| qualified_ok | a qualified X.@muladd not refused | yes | M11 |
| arg_count_any | explicit muladd with any argument count rewritten | yes | M9 |
| splat_ok | a splat or keyword in muladd's arguments not refused | yes | M17 |
| op_swap | muladd(a, b, c) rewritten as (a) + (b) * (c) | yes | M14, T5, T8, T9, T17, T19, T20, T21, T22, T25, T26, T27, T28, T29 |
| sign_flip | muladd(a, b, c) rewritten as a*b - c | yes | T5, T8, T9, T12, T17, T19, T20, T21, T22, T25, T26, T27, T28, T29 |
| first_arg_negated | muladd(a, b, c) rewritten as (-a)*b + c | yes | T5, T8, T9, T17, T19, T20, T21, T22, T25, T26, T27, T28, T29 |
| call_not_rewritten | explicit muladd calls in a scope left as written | yes | * |
| begin_kept | `begin` / `end` of a statement-level @muladd begin kept | yes | M14, T1, T2, T5, T6, T7, T8, T9, T11, T12, T13, T15 |
| macro_kept | the @muladd token itself not deleted | yes | T3, T4, T10, T15, T16, T17, T18, T19, T20, T21, T22, T23, T24, T25, T26, T27, T28, T29 |
| refusal_ignored | a refusal recorded but the rewrite used anyway | yes | M1, M2, M3, M4, M5, M6, M9, M10, M11, M15, M16, M17, M18, M19, M20, M21, M23, M24 |
| never_active | the pre-pass never active | yes | M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11, M14, M15, M16, M17, M18, M19, M20, M21, M22, M23, M24, T1, T2, T3, T4, T5, T6, T7, T8, T9, T10, T11, T12, T13, T14, T15, T16, T17, T18, T19, T20, T21, T22, T23, T24, T25, T26, T27, T28, T29 |
| tag_never | [macro:muladd] never added | yes | M7, M14, M22, T1, T2, T3, T4, T5, T6, T7, T8, T9, T10, T11, T12, T13, T15, T16, T17, T18, T19, T20, T21, T22, T23, T24, T25, T26, T27, T28, T29 |
| tag_always | [macro:muladd] on every rewritten source's verdict | yes | M8, T14 |
| tag_key_only | only the key's method counted as read (helpers, reached methods not) | yes | T16, T23, T24 |
| tag_first_line_only | a function counted only by its first line (not its body) | yes | T4, T10, T17, T18, T25, T26, T27, T28, T29 |
| g0_off | G0 not applied | yes | M7, M22 |
| g0_untouched_too | G0 applied whether or not the reading touches a scope | yes | M8 |
| scope_one_token | an expression-level scope cut to its first token | yes | M22, M24, T3, T16, T17, T19, T20, T21, T22, T25, T26, T27, T28, T29 |
| calls_everywhere | explicit muladd calls rewritten in every active file, inside a scope or not | yes | T18, T24 |
| r3_scope_first_line | a statement-end scope cut at its first newline | yes | M22, T3, T16, T19, T20, T21, T22 |
| r3_scope_first_end | a statement-end scope cut just past the first `end` keyword | yes | M22, T19, T21, T23, T24 |
| r3_continuation_off | rule (b) removed: a trailing operator does not continue past a blank or comment line | yes | M24, T28, T29 |
| r3_guard_off | rule (a)'s check removed (annotation-prefixed function scope not checked against its `end`) | **no** |  |

30 of 31 killed.

r3_guard_off is predicted to survive (entry 20261211T083105Z, 9): the check it removes fires only if the statement-end scope of an annotation-prefixed function stops before the function's matching `end`, which the statement-end parse never does (entry, 2). A survivor here means no toy makes them disagree, not a wrong scope.
