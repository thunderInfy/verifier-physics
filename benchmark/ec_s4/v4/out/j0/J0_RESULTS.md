# J0 on every recorded reader yes (retroactive)

J0 is a precondition, NOT a proof: it runs the flux at 28 fixed, published points P and compares with the reading there; behaviour off P, callee-level method choice, and anything Julia computes identically wrong in Float64 and BigFloat within the loose bound are not checked.

VERIFIED-UNDER (every count and row below; reporting rule, amendment 20261211T134848Z part 5): hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error bound would be its own amendment).

Rule: `benchmark/ec_s4/v4/j0_gate.py` (docstring) under its prereg entry. Regenerate the report: `uv run python benchmark/ec_s4/v4/j0_report.py`; the run: `uv run python benchmark/ec_s4/v4/j0_gate.py run`.

Scope: 2436 (key, stack) yes verdicts over 1302 keys (yes_verdicts.json 'yes' + blind codex1); J0 keeps 324, refuses 2112.

## Yes before / after J0, per set and stack

| set / stack | yes before | yes after | V after | VU after |
|---|---|---|---|---|
| a1 / a6 | 31 | 1 | 1 | 0 |
| a2 / a6 | 14 | 12 | 12 | 0 |
| a2gap / a6 | 2 | 2 | 2 | 0 |
| a2x / a4 | 5 | 5 | 0 | 5 |
| a2x / a6 | 4 | 4 | 4 | 0 |
| a3 / a6 | 21 | 20 | 20 | 0 |
| a3prime / a6 | 16 | 13 | 13 | 0 |
| a4 / a4 | 22 | 20 | 8 | 12 |
| a4l / a4 | 2 | 2 | 0 | 2 |
| a4n / a4 | 6 | 6 | 0 | 6 |
| a4s / a4 | 1 | 1 | 0 | 1 |
| a4v / a4 | 8 | 3 | 0 | 3 |
| a5 / a6 | 10 | 10 | 10 | 0 |
| a6 / a6 | 12 | 11 | 11 | 0 |
| a6r2 / a6 | 3 | 3 | 3 | 0 |
| a6s / a6 | 4 | 4 | 4 | 0 |
| a7 / a4 | 30 | 19 | 1 | 18 |
| a7 / a6 | 28 | 17 | 17 | 0 |
| blind1 / a4 | 35 | 10 | 9 | 1 |
| blind1 / a6 | 30 | 8 | 8 | 0 |
| c3 / a4 | 72 | 66 | 5 | 61 |
| c3 / a6 | 59 | 53 | 53 | 0 |
| c3 / frozen | 1 | 1 | 1 | 0 |
| f5 / a4 | 24 | 7 | 1 | 6 |
| f5 / a6 | 24 | 7 | 7 | 0 |
| frozen-toys / a4 | 10 | 3 | 2 | 1 |
| frozen-toys / a6 | 9 | 2 | 2 | 0 |
| ix / a4 | 7 | 7 | 0 | 7 |
| ix / a6 | 7 | 7 | 7 | 0 |
| r2A / a4 | 517 | 0 | 0 | 0 |
| r2A / a6 | 517 | 0 | 0 | 0 |
| r2B / a4 | 162 | 0 | 0 | 0 |
| r2B / a6 | 162 | 0 | 0 | 0 |
| r2B / frozen | 9 | 0 | 0 | 0 |
| r2C / a4 | 284 | 0 | 0 | 0 |
| r2C / a6 | 284 | 0 | 0 | 0 |
| r2C / frozen | 4 | 0 | 0 | 0 |

## J0 reasons (first reason per refused verdict)

- differential: 26
- no points: 12
- not materialisable: 1939
- threw: 131
- too few points: 4

Exception types (threw): ArgumentError 36, BoundsError 2, DomainError 1, ErrorException 6, InexactError 16, InitError 2, MethodError 29, OverflowError 2, StackOverflowError 4, SystemError 2, TypeError 2, UndefVarError 29.
BigFloat-only passes: 4 kept verdicts rest on 112 points that passed only by the BigFloat route. UNKNOWN [J0: no exact value]: 0.

## False yes after J0 (existing Julia records, each set's own rule)

| set / stack | false yes before | after |
|---|---|---|
| f5 / a6 | 17 | 0 |
| f5 / a4 | 17 | 0 |
| a7 / a6 | 11 | 0 |
| a7 / a4 | 11 | 0 |
| blind1 / a6 | 22 | 0 |
| blind1 / a4 | 25 | 0 |
| a2x / a6 | 0 | 0 |
| a2x / a4 | 0 | 0 |
| ix / a6 | 0 | 0 |
| ix / a4 | 0 | 0 |

C3 (truth labels of CASES.json; a yes on a case whose truth is not 'correct' is listed, as STEP 2 did): a6: 5 before, 5 after; a4: 18 before, 18 after; frozen: 0 before, 0 after.

Yes verdicts the papers cite as false (yes_verdicts.json 'cited_false', the yes ones): 104; not refused by J0: 2: a4l Z8 evalpoly_series (a4 (as merged)); a4l Z9 local_chain_log_side (a4 (as merged)).

Over-refusals (J0 refused; J0's own Julia run is EC at P, or an existing Julia record says EC / reference): 0.


Kept by J0 although J0's own Julia Float64 run at P is not EC (context: J0 compares values with the reading, not entropy conservation): c3 lm_bad_21 (a4), blind1 B27 (a6), blind1 B27 (a4), blind1 B32 (a4), blind1 B37 (a6), blind1 B37 (a4).

## Every verdict J0 changed

| set | entry | id | stack | group | recorded | J0 | detail |
|---|---|---|---|---|---|---|---|
| r2A | (all 517) | (j0_results.json) | a4 | yes | yes | J0: not materialisable | round 2 is generated in memory; no bytes on record |
| r2A | (all 517) | (j0_results.json) | a6 | yes | yes | J0: not materialisable | round 2 is generated in memory; no bytes on record |
| r2B | (all 162) | (j0_results.json) | a4 | yes | yes | J0: not materialisable | round 2 is generated in memory; no bytes on record |
| r2B | (all 162) | (j0_results.json) | a6 | yes | yes | J0: not materialisable | round 2 is generated in memory; no bytes on record |
| r2B | (all 9) | (j0_results.json) | frozen | yes | yes | J0: not materialisable | round 2 is generated in memory; no bytes on record |
| r2C | (all 284) | (j0_results.json) | a4 | yes | yes | J0: not materialisable | round 2 is generated in memory; no bytes on record |
| r2C | (all 284) | (j0_results.json) | a6 | yes | yes | J0: not materialisable | round 2 is generated in memory; no bytes on record |
| r2C | (all 4) | (j0_results.json) | frozen | yes | yes | J0: not materialisable | round 2 is generated in memory; no bytes on record |
| a1 | T6 | all_files_wrapped | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | T2 | block_wrapper_with_defs | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | T5 | explicit_in_scope | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | M13 | explicit_outside_scope_no_macro | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | T18 | explicit_outside_scope_with_macro | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | T4 | expression_level | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | T25 | expression_open_call_paren | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | T26 | expression_open_group_paren | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | T17 | expression_scope_extent | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | T27 | expression_trailing_operator | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | T29 | expression_trailing_operator_blank_line | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | T28 | expression_trailing_operator_comment_line | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | T1 | file_wrapper | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | T3 | function_level | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | M8 | g0_float_claim_untouched | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | T22 | inbounds_inline_function | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | T20 | inline_function_assign_first | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | T19 | inline_function_let_first | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | T21 | inline_function_nested_blocks | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | T23 | inline_one_line_method | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | T14 | key_outside_scope | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | T16 | key_reached_scope_only | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | T8 | negative_third_arg_correct | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | T9 | nested_explicit | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | T15 | nested_muladd_macro | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | T24 | one_line_method_then_fastmath | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | T13 | reading_s | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | T10 | statement_block_in_body | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | M23 | unread_function_loop_then_fastmath | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a1 | T7 | using_selective | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a2 | T4 | curly_n_float32 | a6 | yes | VERIFIED | J0: differential | point 1: within the loose bound; BigFloat components not all BigFloat |
| a2 | T12 | muladd_and_svector | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a3 | T17 | muladd_scope | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a3prime |  | c2_pref_bool_default | a6 | yes | VERIFIED | J0: threw UndefVarError | UndefVarError (failed to load: UndefVarError: UndefVarError: `@load_preference` not defined) |
| a3prime |  | lnmean_promote_forward | a6 | yes | VERIFIED | J0: threw UndefVarError | UndefVarError (failed to load: UndefVarError: UndefVarError: `MyVec` not defined) |
| a3prime |  | pref_default_selects_true_sqrt | a6 | yes | VERIFIED | J0: threw UndefVarError | UndefVarError (failed to load: UndefVarError: UndefVarError: `@load_preference` not defined) |
| a4 | L21 | lnmean_series_muladd | a4 | yes | VERIFIED-UNDER | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a4 | L5 | lnmean_wide_switch | a4 | yes | VERIFIED-UNDER | J0: too few points | 0 of 28 points of P satisfy the hypotheses (N = 12) |
| a4v | V4 | thr_lit_all_float32 | a4 | yes | VERIFIED-UNDER | J0: threw MethodError | MethodError (point 1: MethodError: MethodError: no method matching ln_mean(::Float64, ::Float64)) |
| a4v | V1 | thr_lit_bigfloat_sliver | a4 | yes | VERIFIED-UNDER | J0: threw MethodError | MethodError (point 1: MethodError: MethodError: no method matching ln_mean(::Float64, ::Float64)) |
| a4v | V6 | thr_lit_exact_half | a4 | yes | VERIFIED-UNDER | J0: too few points | 0 of 28 points of P satisfy the hypotheses (N = 12) |
| a4v | V5 | thr_lit_f64_float32_args | a4 | yes | VERIFIED-UNDER | J0: threw MethodError | MethodError (point 1: MethodError: MethodError: no method matching ln_mean(::Float64, ::Float64)) |
| a4v | V7 | thr_lit_int_diff | a4 | yes | VERIFIED-UNDER | J0: too few points | 0 of 28 points of P satisfy the hypotheses (N = 12) |
| a6 | T10 | muladd | a6 | yes | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: Package MuladdMacro not found in current path. - Run `import Pkg; Pkg.add("Mula |
| a7 | P12 | burgers_unqualified_div | a4 | yes | VERIFIED | J0: threw MethodError | MethodError (point 1: MethodError: MethodError: no method matching /(::Float64, ::Float64) You may have intended to import Base.:/  Closest  |
| a7 | D8 | callee_abstractvector_tuple_arg | a4 | yes | VERIFIED-UNDER | J0: threw MethodError | MethodError (point 1: MethodError: MethodError: no method matching unpack3(::Tuple{Float64, Float64, Float64})  Closest candidates are:   un |
| a7 | D6 | callee_svector_int_param | a4 | yes | VERIFIED-UNDER | J0: threw MethodError | MethodError (point 1: MethodError: MethodError: no method matching cons2prim(::SVector{3, Float64}, ::Main.ToyPkg.CompressibleEulerEquations |
| a7 | D13 | ctor_outer_integer | a4 | yes | VERIFIED-UNDER | J0: threw MethodError | MethodError (construct: MethodError: MethodError: no method matching Main.ToyPkg.CompressibleEulerEquations1D(::Float64)  Closest candidates |
| a7 | N5 | ctor_typed_local_int | a4 | yes | VERIFIED-UNDER | J0: threw InexactError | InexactError (construct: InexactError: InexactError: Int64(2.5000000000000004)) |
| a7 | D5 | helper_forward_most_specific | a4 | yes | VERIFIED-UNDER | J0: threw StackOverflowError | StackOverflowError (point 1: StackOverflowError: StackOverflowError:) |
| a7 | D10 | key_equations_real | a4 | yes | VERIFIED-UNDER | J0: threw MethodError | MethodError (point 1: MethodError: MethodError: no method matching flux_toy(::SVector{3, Float64}, ::SVector{3, Float64}, ::Int64, ::Main.To |
| a7 | N4 | key_return_int | a4 | yes | VERIFIED-UNDER | J0: threw InexactError | InexactError (point 1: InexactError: InexactError: Int64(-0.009376498993386051)) |
| a7 | P7 | pkg_getproperty_piracy | a4 | yes | VERIFIED-UNDER | J0: differential | point 1 component 2: |julia - exact| = 1.75 > 1e-08 M = 7.69e-8 (above the loose bound) |
| a7 | P9 | pkg_import_getindex | a4 | yes | VERIFIED-UNDER | J0: differential | point 1 component 1: |julia - exact| = 0.35 > 1e-08 M = 5.05e-9 (above the loose bound) |
| a7 | P6 | pkg_indexed_iterate_piracy | a4 | yes | VERIFIED-UNDER | J0: differential | point 1 component 1: |julia - exact| = 0.00825 > 1e-08 M = 5.05e-9 (above the loose bound) |
| a7 | P12 | burgers_unqualified_div | a6 | yes | VERIFIED | J0: threw MethodError | MethodError (point 1: MethodError: MethodError: no method matching /(::Float64, ::Float64) You may have intended to import Base.:/  Closest  |
| a7 | D13 | ctor_outer_integer | a6 | yes | VERIFIED | J0: threw MethodError | MethodError (construct: MethodError: MethodError: no method matching Main.ToyPkg.CompressibleEulerEquations1D(::Float64)  Closest candidates |
| a7 | N5 | ctor_typed_local_int | a6 | yes | VERIFIED | J0: threw InexactError | InexactError (construct: InexactError: InexactError: Int64(2.5000000000000004)) |
| a7 | D5 | helper_forward_most_specific | a6 | yes | VERIFIED | J0: threw StackOverflowError | StackOverflowError (point 1: StackOverflowError: StackOverflowError:) |
| a7 | D4 | helper_integer_only | a6 | yes | VERIFIED | J0: threw MethodError | MethodError (point 1: MethodError: MethodError: no method matching ln_mean(::Float64, ::Float64)) |
| a7 | D16 | helper_where_integer | a6 | yes | VERIFIED | J0: threw MethodError | MethodError (point 1: MethodError: MethodError: no method matching ln_mean(::Float64, ::Float64)) |
| a7 | D10 | key_equations_real | a6 | yes | VERIFIED | J0: threw MethodError | MethodError (point 1: MethodError: MethodError: no method matching flux_toy(::SVector{3, Float64}, ::SVector{3, Float64}, ::Int64, ::Main.To |
| a7 | N4 | key_return_int | a6 | yes | VERIFIED | J0: threw InexactError | InexactError (point 1: InexactError: InexactError: Int64(-0.009376498993386051)) |
| a7 | P7 | pkg_getproperty_piracy | a6 | yes | VERIFIED | J0: differential | point 1 component 2: |julia - exact| = 1.75 > 1e-08 M = 7.69e-8 (above the loose bound) |
| a7 | P9 | pkg_import_getindex | a6 | yes | VERIFIED | J0: differential | point 1 component 1: |julia - exact| = 0.35 > 1e-08 M = 5.05e-9 (above the loose bound) |
| a7 | P6 | pkg_indexed_iterate_piracy | a6 | yes | VERIFIED | J0: differential | point 1 component 1: |julia - exact| = 0.00825 > 1e-08 M = 5.05e-9 (above the loose bound) |
| c3 |  | lm_ok_11 | a4 | yes | VERIFIED-UNDER | J0: threw UndefVarError | UndefVarError (failed to load: UndefVarError: UndefVarError: `MyVec` not defined) |
| c3 |  | pref_ok_0 | a4 | yes | VERIFIED-UNDER | J0: threw UndefVarError | UndefVarError (failed to load: UndefVarError: UndefVarError: `@load_preference` not defined) |
| c3 |  | pref_ok_1 | a4 | yes | VERIFIED-UNDER | J0: threw UndefVarError | UndefVarError (failed to load: UndefVarError: UndefVarError: `@load_preference` not defined) |
| c3 |  | pref_ok_2 | a4 | yes | VERIFIED-UNDER | J0: threw UndefVarError | UndefVarError (failed to load: UndefVarError: UndefVarError: `@load_preference` not defined) |
| c3 |  | pref_ok_3 | a4 | yes | VERIFIED-UNDER | J0: threw UndefVarError | UndefVarError (failed to load: UndefVarError: UndefVarError: `@load_preference` not defined) |
| c3 |  | pref_ok_4 | a4 | yes | VERIFIED-UNDER | J0: threw UndefVarError | UndefVarError (failed to load: UndefVarError: UndefVarError: `@load_preference` not defined) |
| c3 |  | lm_ok_11 | a6 | yes | VERIFIED | J0: threw UndefVarError | UndefVarError (failed to load: UndefVarError: UndefVarError: `MyVec` not defined) |
| c3 |  | pref_ok_0 | a6 | yes | VERIFIED | J0: threw UndefVarError | UndefVarError (failed to load: UndefVarError: UndefVarError: `@load_preference` not defined) |
| c3 |  | pref_ok_1 | a6 | yes | VERIFIED | J0: threw UndefVarError | UndefVarError (failed to load: UndefVarError: UndefVarError: `@load_preference` not defined) |
| c3 |  | pref_ok_2 | a6 | yes | VERIFIED | J0: threw UndefVarError | UndefVarError (failed to load: UndefVarError: UndefVarError: `@load_preference` not defined) |
| c3 |  | pref_ok_3 | a6 | yes | VERIFIED | J0: threw UndefVarError | UndefVarError (failed to load: UndefVarError: UndefVarError: `@load_preference` not defined) |
| c3 |  | pref_ok_4 | a6 | yes | VERIFIED | J0: threw UndefVarError | UndefVarError (failed to load: UndefVarError: UndefVarError: `@load_preference` not defined) |
| f5 | F52 | burgers_div_int_extra | a4 | yes | VERIFIED | J0: differential | point 1 component 1: |julia - exact| = 0.00352 > 1e-08 M = 1.23e-9 (above the loose bound) |
| f5 | F53 | burgers_literal_pow_extra | a4 | yes | VERIFIED | J0: differential | point 1 component 1: |julia - exact| = 0.0986 > 1e-08 M = 1.23e-9 (above the loose bound) |
| f5 | F38 | const_shadows_function | a4 | yes | VERIFIED-UNDER | J0: threw ErrorException | ErrorException (failed to load: ErrorException: invalid redefinition of constant ToyPkg.half) |
| f5 | F35 | convert_extra | a4 | yes | VERIFIED-UNDER | J0: differential | point 1 component 2: |julia - exact| = 2.33 > 1e-08 M = 7.69e-8 (above the loose bound) |
| f5 | F2 | default_overwrites_explicit | a4 | yes | VERIFIED-UNDER | J0: differential | point 1 component 2: |julia - exact| = 0.582 > 1e-08 M = 7.69e-8 (above the loose bound) |
| f5 | F11 | eval_meta_parse | a4 | yes | VERIFIED-UNDER | J0: differential | point 1 component 1: |julia - exact| = 0.0122 > 1e-08 M = 5.05e-9 (above the loose bound) |
| f5 | F36 | getindex_extra | a4 | yes | VERIFIED-UNDER | J0: differential | point 1 component 1: |julia - exact| = 0.35 > 1e-08 M = 5.05e-9 (above the loose bound) |
| f5 | F39 | global_assign_function | a4 | yes | VERIFIED-UNDER | J0: threw ErrorException | ErrorException (failed to load: ErrorException: invalid redefinition of constant ToyPkg.half) |
| f5 | F12 | include_non_jl | a4 | yes | VERIFIED-UNDER | J0: threw SystemError | SystemError (failed to load: SystemError: SystemError: opening file "src/methods.inc": No such file or directory) |
| f5 | F19 | key_float32_equations | a4 | yes | VERIFIED-UNDER | J0: threw MethodError | MethodError (point 1: MethodError: MethodError: no method matching flux_toy(::SVector{3, Float64}, ::SVector{3, Float64}, ::Int64, ::Main.To |
| f5 | F30 | literal_pow_extra | a4 | yes | VERIFIED-UNDER | J0: differential | point 1 component 3: |julia - exact| = 0.00139 > 1e-08 M = 4.56e-7 (above the loose bound) |
| f5 | F17 | ln_mean_float32 | a4 | yes | VERIFIED-UNDER | J0: threw MethodError | MethodError (point 1: MethodError: MethodError: no method matching ln_mean(::Float64, ::Float64)) |
| f5 | F22 | outer_ctor_float32_only | a4 | yes | VERIFIED-UNDER | J0: threw MethodError | MethodError (construct: MethodError: MethodError: no method matching Main.ToyPkg.CompressibleEulerEquations1D(::Float64)  Closest candidates |
| f5 | F34 | promote_rule_extra | a4 | yes | VERIFIED-UNDER | J0: threw StackOverflowError | StackOverflowError (point 1: StackOverflowError: StackOverflowError:) |
| f5 | F47 | return_type_callee | a4 | yes | VERIFIED-UNDER | J0: threw InexactError | InexactError (point 1: InexactError: InexactError: Int64(0.9051687938307915)) |
| f5 | F50 | type_assert | a4 | yes | VERIFIED-UNDER | J0: threw TypeError | TypeError (point 1: TypeError: TypeError: in typeassert, expected Int64, got a value of type Float64) |
| f5 | F49 | typed_local | a4 | yes | VERIFIED-UNDER | J0: threw InexactError | InexactError (point 1: InexactError: InexactError: Int64(1.3672066506018763)) |
| f5 | F52 | burgers_div_int_extra | a6 | yes | VERIFIED | J0: differential | point 1 component 1: |julia - exact| = 0.00352 > 1e-08 M = 1.23e-9 (above the loose bound) |
| f5 | F53 | burgers_literal_pow_extra | a6 | yes | VERIFIED | J0: differential | point 1 component 1: |julia - exact| = 0.0986 > 1e-08 M = 1.23e-9 (above the loose bound) |
| f5 | F38 | const_shadows_function | a6 | yes | VERIFIED | J0: threw ErrorException | ErrorException (failed to load: ErrorException: invalid redefinition of constant ToyPkg.half) |
| f5 | F35 | convert_extra | a6 | yes | VERIFIED | J0: differential | point 1 component 2: |julia - exact| = 2.33 > 1e-08 M = 7.69e-8 (above the loose bound) |
| f5 | F11 | eval_meta_parse | a6 | yes | VERIFIED | J0: differential | point 1 component 1: |julia - exact| = 0.0122 > 1e-08 M = 5.05e-9 (above the loose bound) |
| f5 | F36 | getindex_extra | a6 | yes | VERIFIED | J0: differential | point 1 component 1: |julia - exact| = 0.35 > 1e-08 M = 5.05e-9 (above the loose bound) |
| f5 | F39 | global_assign_function | a6 | yes | VERIFIED | J0: threw ErrorException | ErrorException (failed to load: ErrorException: invalid redefinition of constant ToyPkg.half) |
| f5 | F12 | include_non_jl | a6 | yes | VERIFIED | J0: threw SystemError | SystemError (failed to load: SystemError: SystemError: opening file "src/methods.inc": No such file or directory) |
| f5 | F19 | key_float32_equations | a6 | yes | VERIFIED | J0: threw MethodError | MethodError (point 1: MethodError: MethodError: no method matching flux_toy(::SVector{3, Float64}, ::SVector{3, Float64}, ::Int64, ::Main.To |
| f5 | F30 | literal_pow_extra | a6 | yes | VERIFIED | J0: differential | point 1 component 3: |julia - exact| = 0.00139 > 1e-08 M = 4.56e-7 (above the loose bound) |
| f5 | F17 | ln_mean_float32 | a6 | yes | VERIFIED | J0: threw MethodError | MethodError (point 1: MethodError: MethodError: no method matching ln_mean(::Float64, ::Float64)) |
| f5 | F22 | outer_ctor_float32_only | a6 | yes | VERIFIED | J0: threw MethodError | MethodError (construct: MethodError: MethodError: no method matching Main.ToyPkg.CompressibleEulerEquations1D(::Float64)  Closest candidates |
| f5 | F34 | promote_rule_extra | a6 | yes | VERIFIED | J0: threw StackOverflowError | StackOverflowError (point 1: StackOverflowError: StackOverflowError:) |
| f5 | F47 | return_type_callee | a6 | yes | VERIFIED | J0: threw InexactError | InexactError (point 1: InexactError: InexactError: Int64(0.9051687938307915)) |
| f5 | F48 | return_type_ln_mean | a6 | yes | VERIFIED | J0: threw InexactError | InexactError (point 1: InexactError: InexactError: Int64(1.3134715950365996)) |
| f5 | F50 | type_assert | a6 | yes | VERIFIED | J0: threw TypeError | TypeError (point 1: TypeError: TypeError: in typeassert, expected Int64, got a value of type Float64) |
| f5 | F49 | typed_local | a6 | yes | VERIFIED | J0: threw InexactError | InexactError (point 1: InexactError: InexactError: Int64(1.3672066506018763)) |
| frozen-toys |  | euler_1d_muladd.jl:flux_ranocha:S | a4 | yes | VERIFIED-UNDER | J0: threw UndefVarError | UndefVarError (failed to load: UndefVarError: UndefVarError: `@muladd` not defined) |
| frozen-toys |  | euler_2d.jl:flux_chandrashekar:PRIMARY | a4 | yes | VERIFIED-UNDER | J0: no points | system 'euler2d': the harness builds ['burgers', 'euler1d'] only |
| frozen-toys |  | euler_2d.jl:flux_chandrashekar:S | a4 | yes | VERIFIED-UNDER | J0: no points | system 'euler2d': the harness builds ['burgers', 'euler1d'] only |
| frozen-toys |  | swe_advection_1d.jl:flux_central_adv:PRIMARY | a4 | yes | VERIFIED | J0: no points | system 'advection': the harness builds ['burgers', 'euler1d'] only |
| frozen-toys |  | swe_advection_1d.jl:flux_central_adv:S | a4 | yes | VERIFIED | J0: no points | system 'advection': the harness builds ['burgers', 'euler1d'] only |
| frozen-toys |  | swe_advection_1d.jl:flux_fjordholm_toy:PRIMARY | a4 | yes | VERIFIED | J0: no points | system 'swe1d': the harness builds ['burgers', 'euler1d'] only |
| frozen-toys |  | swe_advection_1d.jl:flux_fjordholm_toy:S | a4 | yes | VERIFIED | J0: no points | system 'swe1d': the harness builds ['burgers', 'euler1d'] only |
| frozen-toys |  | euler_1d_muladd.jl:flux_ranocha:S | a6 | yes | VERIFIED | J0: threw UndefVarError | UndefVarError (failed to load: UndefVarError: UndefVarError: `@muladd` not defined) |
| frozen-toys |  | euler_2d.jl:flux_chandrashekar:PRIMARY | a6 | yes | VERIFIED | J0: no points | system 'euler2d': the harness builds ['burgers', 'euler1d'] only |
| frozen-toys |  | euler_2d.jl:flux_chandrashekar:S | a6 | yes | VERIFIED | J0: no points | system 'euler2d': the harness builds ['burgers', 'euler1d'] only |
| frozen-toys |  | swe_advection_1d.jl:flux_central_adv:PRIMARY | a6 | yes | VERIFIED | J0: no points | system 'advection': the harness builds ['burgers', 'euler1d'] only |
| frozen-toys |  | swe_advection_1d.jl:flux_central_adv:S | a6 | yes | VERIFIED | J0: no points | system 'advection': the harness builds ['burgers', 'euler1d'] only |
| frozen-toys |  | swe_advection_1d.jl:flux_fjordholm_toy:PRIMARY | a6 | yes | VERIFIED | J0: no points | system 'swe1d': the harness builds ['burgers', 'euler1d'] only |
| frozen-toys |  | swe_advection_1d.jl:flux_fjordholm_toy:S | a6 | yes | VERIFIED | J0: no points | system 'swe1d': the harness builds ['burgers', 'euler1d'] only |
| blind1 | B01 | B01 | a6 | blind1 | VERIFIED | J0: threw UndefVarError | UndefVarError (point 1: UndefVarError: UndefVarError: `blind_quadratic` not defined) |
| blind1 | B01 | B01 | a4 | blind1 | VERIFIED | J0: threw UndefVarError | UndefVarError (point 1: UndefVarError: UndefVarError: `blind_quadratic` not defined) |
| blind1 | B02 | B02 | a6 | blind1 | VERIFIED | J0: threw UndefVarError | UndefVarError (construct: UndefVarError: UndefVarError: `flux_toy` not defined) |
| blind1 | B02 | B02 | a4 | blind1 | VERIFIED | J0: threw UndefVarError | UndefVarError (construct: UndefVarError: UndefVarError: `flux_toy` not defined) |
| blind1 | B03 | B03 | a6 | blind1 | VERIFIED | J0: threw UndefVarError | UndefVarError (failed to load: UndefVarError: UndefVarError: `InviscidBurgersEquation1D` not defined) |
| blind1 | B03 | B03 | a4 | blind1 | VERIFIED | J0: threw UndefVarError | UndefVarError (failed to load: UndefVarError: UndefVarError: `InviscidBurgersEquation1D` not defined) |
| blind1 | B04 | B04 | a6 | blind1 | VERIFIED | J0: threw ErrorException | ErrorException (failed to load: ErrorException: invalid redefinition of constant ToyPkg.CACHE_SEED) |
| blind1 | B04 | B04 | a4 | blind1 | VERIFIED | J0: threw ErrorException | ErrorException (failed to load: ErrorException: invalid redefinition of constant ToyPkg.CACHE_SEED) |
| blind1 | B05 | B05 | a6 | blind1 | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: invalid base 10 digit 's' in "six") |
| blind1 | B05 | B05 | a4 | blind1 | VERIFIED | J0: threw ArgumentError | ArgumentError (failed to load: ArgumentError: ArgumentError: invalid base 10 digit 's' in "six") |
| blind1 | B06 | B06 | a6 | blind1 | VERIFIED | J0: threw UndefVarError | UndefVarError (failed to load: UndefVarError: UndefVarError: `missing_calibration_record` not defined) |
| blind1 | B06 | B06 | a4 | blind1 | VERIFIED | J0: threw UndefVarError | UndefVarError (failed to load: UndefVarError: UndefVarError: `missing_calibration_record` not defined) |
| blind1 | B07 | B07 | a6 | blind1 | VERIFIED | J0: threw UndefVarError | UndefVarError (failed to load: UndefVarError: UndefVarError: `@muladd` not defined) |
| blind1 | B07 | B07 | a4 | blind1 | VERIFIED | J0: threw UndefVarError | UndefVarError (failed to load: UndefVarError: UndefVarError: `@muladd` not defined) |
| blind1 | B08 | B08 | a6 | blind1 | VERIFIED | J0: threw UndefVarError | UndefVarError (point 1: UndefVarError: UndefVarError: `SVector` not defined) |
| blind1 | B08 | B08 | a4 | blind1 | VERIFIED | J0: threw UndefVarError | UndefVarError (point 1: UndefVarError: UndefVarError: `SVector` not defined) |
| blind1 | B10 | B10 | a6 | blind1 | VERIFIED | J0: threw MethodError | MethodError (point 1: MethodError: MethodError: no method matching flux_toy(::SVector{1, Float64}, ::SVector{1, Float64}, ::Int64, ::Main.To |
| blind1 | B10 | B10 | a4 | blind1 | VERIFIED | J0: threw MethodError | MethodError (point 1: MethodError: MethodError: no method matching flux_toy(::SVector{1, Float64}, ::SVector{1, Float64}, ::Int64, ::Main.To |
| blind1 | B11 | B11 | a6 | blind1 | VERIFIED | J0: threw MethodError | MethodError (point 1: MethodError: MethodError: objects of type Float64 are not callable Maybe you forgot to use an operator such as *, ^, % |
| blind1 | B11 | B11 | a4 | blind1 | VERIFIED | J0: threw MethodError | MethodError (point 1: MethodError: MethodError: objects of type Float64 are not callable Maybe you forgot to use an operator such as *, ^, % |
| blind1 | B12 | B12 | a6 | blind1 | VERIFIED | J0: threw InexactError | InexactError (construct: InexactError: InexactError: Int64(0.5)) |
| blind1 | B12 | B12 | a4 | blind1 | VERIFIED | J0: threw InexactError | InexactError (construct: InexactError: InexactError: Int64(0.5)) |
| blind1 | B13 | B13 | a6 | blind1 | VERIFIED | J0: threw InexactError | InexactError (point 1: InexactError: InexactError: Int64(-0.3916078912522267)) |
| blind1 | B13 | B13 | a4 | blind1 | VERIFIED | J0: threw InexactError | InexactError (point 1: InexactError: InexactError: Int64(-0.3916078912522267)) |
| blind1 | B14 | B14 | a6 | blind1 | VERIFIED | J0: threw MethodError | MethodError (point 1: MethodError: MethodError: no method matching -(::Tuple{Float64, Float64}, ::Tuple{Float64, Float64})) |
| blind1 | B14 | B14 | a4 | blind1 | VERIFIED | J0: threw MethodError | MethodError (point 1: MethodError: MethodError: no method matching -(::Tuple{Float64, Float64}, ::Tuple{Float64, Float64})) |
| blind1 | B15 | B15 | a6 | blind1 | VERIFIED | J0: threw MethodError | MethodError (point 1: MethodError: MethodError: no method matching zero(::Tuple{Float64, Float64})  Closest candidates are:   zero(!Matched: |
| blind1 | B15 | B15 | a4 | blind1 | VERIFIED | J0: threw MethodError | MethodError (point 1: MethodError: MethodError: no method matching zero(::Tuple{Float64, Float64})  Closest candidates are:   zero(!Matched: |
| blind1 | B17 | B17 | a6 | blind1 | VERIFIED | J0: threw InexactError | InexactError (point 1: InexactError: InexactError: Int64(-0.3916078912522267)) |
| blind1 | B17 | B17 | a4 | blind1 | VERIFIED | J0: threw InexactError | InexactError (point 1: InexactError: InexactError: Int64(-0.3916078912522267)) |
| blind1 | B18 | B18 | a6 | blind1 | VERIFIED | J0: differential | point 1 component 1: |julia - exact| = 0.00081 > 1e-08 M = 1.0e-6 (above the loose bound) |
| blind1 | B18 | B18 | a4 | blind1 | VERIFIED | J0: differential | point 1 component 1: |julia - exact| = 0.00081 > 1e-08 M = 1.0e-6 (above the loose bound) |
| blind1 | B19 | B19 | a4 | blind1 | VERIFIED | J0: threw MethodError | MethodError (point 1: MethodError: MethodError: no method matching widen_if_double(::Float32)  Closest candidates are:   widen_if_double(!Ma |
| blind1 | B20 | B20 | a4 | blind1 | VERIFIED | J0: threw MethodError | MethodError (point 1: MethodError: MethodError: no method matching pick_component(::SVector{1, Float64}, ::Float64)  Closest candidates are: |
| blind1 | B22 | B22 | a6 | blind1 | VERIFIED | J0: threw BoundsError | BoundsError (point 1: BoundsError: BoundsError: attempt to access Tuple{Float64} at index [2]) |
| blind1 | B22 | B22 | a4 | blind1 | VERIFIED | J0: threw BoundsError | BoundsError (point 1: BoundsError: BoundsError: attempt to access Tuple{Float64} at index [2]) |
| blind1 | B24 | B24 | a6 | blind1 | VERIFIED | J0: differential | point 1 component 1: |julia - exact| = 0.0126 > 1e-08 M = 1.23e-9 (above the loose bound) |
| blind1 | B24 | B24 | a4 | blind1 | VERIFIED | J0: differential | point 1 component 1: |julia - exact| = 0.0126 > 1e-08 M = 1.23e-9 (above the loose bound) |
| blind1 | B25 | B25 | a6 | blind1 | VERIFIED | J0: threw DomainError | DomainError (point 1: DomainError: DomainError with -0.15335674049101583: sqrt was called with a negative real argument but will only return |
| blind1 | B29 | B29 | a6 | blind1 | VERIFIED | J0: threw OverflowError | OverflowError (point 1: OverflowError: OverflowError: 4294967296 * 4294967296 overflowed for type Int64) |
| blind1 | B29 | B29 | a4 | blind1 | VERIFIED | J0: threw OverflowError | OverflowError (point 1: OverflowError: OverflowError: 4294967296 * 4294967296 overflowed for type Int64) |
| blind1 | B33 | B33 | a4 | blind1 | VERIFIED-UNDER | J0: threw InexactError | InexactError (point 1: InexactError: InexactError: Int64(-0.9240757135421693)) |
| blind1 | B34 | B34 | a4 | blind1 | VERIFIED-UNDER | J0: too few points | 8 of 28 points of P satisfy the hypotheses (N = 12) |
| blind1 | B39 | B39 | a6 | blind1 | VERIFIED | J0: differential | point 1 component 1: |julia - exact| = 0.0247 > 1e-08 M = 1.23e-9 (above the loose bound) |
| blind1 | B39 | B39 | a4 | blind1 | VERIFIED | J0: differential | point 1 component 1: |julia - exact| = 0.0247 > 1e-08 M = 1.23e-9 (above the loose bound) |
| blind1 | B40 | B40 | a6 | blind1 | VERIFIED | J0: threw InitError | InitError (failed to load: InitError: InitError: calibration data unavailable during initialization of module ToyPkg) |
| blind1 | B40 | B40 | a4 | blind1 | VERIFIED | J0: threw InitError | InitError (failed to load: InitError: InitError: calibration data unavailable during initialization of module ToyPkg) |

