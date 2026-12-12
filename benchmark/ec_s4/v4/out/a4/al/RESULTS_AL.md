# Results: A4 amendment 20261211T201116Z (the helper body is read by an allowlist)

Entry: benchmark/prereg/20261211T201116Z-ec-s4-v4-a4-amendment-body-allowlist.md (not edited; this file is its result section). Every record named here is in benchmark/ec_s4/v4/out/a4/al/; the earlier records (out/a4/*.json, out/STEP2_A4.md) are kept as written. 'record' / 'main' = commit 07fdab64 (main after the executed-value amendment). Regenerate: step2_a4.py --out4 benchmark/ec_s4/v4/out/a4/al al-report.

VERIFIED-UNDER (every count and row below; reporting rule, amendment 20261211T134848Z part 5): hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error bound would be its own amendment).

## STEP 2 bars (v4+A4 with the allowlist)

| set | cases | VERIFIED | VERIFIED-UNDER | REFUTED | UNKNOWN | false VERIFIED | false VERIFIED-UNDER | false REFUTED | crash | verdict/reason/tag/label changed vs record |
|---|---|---|---|---|---|---|---|---|---|---|
| a4 toys (truth = expectation; 40/41 as expected) | 41 | 7 | 14 | 5 | 15 | 0 | 0 | 0 | 0 | 0 |
| a4n toys (truth = expectation; 24/24 as expected) | 24 | 0 | 6 | 2 | 16 | 0 | 0 | 0 | 0 | 0 |
| a4v toys (truth = expectation; 16/16 as expected) | 16 | 0 | 8 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| a4l toys (truth = expectation; 12/12 as expected) | 12 | 0 | 2 | 0 | 10 | 0 | 0 | 0 | 0 | new set |
| a2 toys | 43 | 0 | 13 | 3 | 27 | 0 | 0 (VERIFIED-UNDER on a toy whose truth is not EC: 0) | 0 | 0 | 0 |
| a1 toys | 53 | 0 | 30 | 3 | 20 | 0 | 0 (VERIFIED-UNDER on a toy whose truth is not EC: 0) | 0 | 0 | 0 |
| a5 toys | 23 | 0 | 10 | 3 | 10 | 0 | 0 (VERIFIED-UNDER on a toy whose truth is not EC: 0) | 0 | 0 | 0 |
| a3prime toys | 37 | 1 | 16 | 1 | 19 | 0 | 0 (VERIFIED-UNDER on a toy whose truth is not EC: 2) | 0 | 0 | 0 |
| frozen reader's toy files | 58 | 6 | 4 | 6 | 42 | - | - | - | 0 | 0 |
| C3 (counted; reader alone) | 189 | 5 | 61 | 6 | 117 | 0; 0 | 0 (VERIFIED-UNDER on a case whose truth is not 'correct': 13, each with the L1 argument checked) | 0; 0 | 0 | 0 |
| round 2, batch A | 3326 | 187 | 330 | 1734 | 1075 | 0 | 0 | 0 | 0 | 0 |
| round 2, batch B | 1975 | 66 | 96 | 1171 | 642 | 0 | 0 | 0 | 0 | 0 |
| round 2, batch C | 1703 | 0 | 284 | 945 | 474 | 0 | 0 | 0 | 0 | 0 |

Round-2 REFUTED -> UNKNOWN 'series branch' (a loss of refutations, not a false verdict, unchanged rule): batch A 27 in the record, 27 now, batch B 12 in the record, 12 now, batch C 7 in the record, 7 now.

## Every change against the record (al_diff.json)

- a4 toys: 0 verdict/reason/tag/label-head changes; label text changed on 0; A4 refusal cause changed on 1
  - A4 cause, lnmean_series_loop: series side has a for -> for at line 6 (a scope, binding or effect) is outside the A4 allowlist
- a4n toys: 0 verdict/reason/tag/label-head changes; label text changed on 0; A4 refusal cause changed on 2
  - A4 cause, thr_name_let_shadow: threshold not a literal: threshold is bound more than once (let binding at line 6; assignment at line 6); u is assigned from (z * z), not a literal, convert(T, literal) or T(literal) -> threshold not a literal: threshold is bound more than once (assignment at line 6); u is assigned from (z * z), not a literal, convert(T, literal) or T(literal)
  - A4 cause, thr_name_inner_function: threshold not a literal: the body holds a nested function, which the parser does not open: a rebinding of threshold cannot be ruled out; the body holds a nested function, which the parser does not open: a rebinding of u cannot be ruled out -> innerfunction at line 6 (a scope, binding or effect) is outside the A4 allowlist
- a4v toys: 0 verdict/reason/tag/label-head changes; label text changed on 0; A4 refusal cause changed on 3
  - A4 cause, thr_name_global_decl: threshold not a literal: threshold is bound more than once (global at line 6); u is assigned from (z * z), not a literal, convert(T, literal) or T(literal) -> global at line 6 (a scope, binding or effect) is outside the A4 allowlist
  - A4 cause, arg_rebound_before_switch: argument y is rebound in the body (assignment at line 2): A4 reads x, y as the call's arguments -> argument y is rebound in the body (assignment at line 2) is outside the A4 allowlist
  - A4 cause, arg_rebound_after_q: argument y is rebound in the body (assignment at line 4): A4 reads x, y as the call's arguments -> argument y is rebound in the body (assignment at line 4) is outside the A4 allowlist
- a2 toys: 0 verdict/reason/tag/label-head changes; label text changed on 0; A4 refusal cause changed on 0
- a1 toys: 0 verdict/reason/tag/label-head changes; label text changed on 0; A4 refusal cause changed on 0
- a5 toys: 0 verdict/reason/tag/label-head changes; label text changed on 0; A4 refusal cause changed on 0
- a3prime toys: 0 verdict/reason/tag/label-head changes; label text changed on 0; A4 refusal cause changed on 0
- frozen reader's toy files: 0 changes
- C3: 0 changes
- round 2 batch A: 0 changes
- round 2 batch B: 0 changes
- round 2 batch C: 0 changes
- Coverage loss (VERIFIED or VERIFIED-UNDER -> UNKNOWN on a case or an earlier toy): 0

## The allowlist toys (Z1-Z12): expected vs got, and main

| toy | entry | expected | got | A4 refusal cause (UNKNOWN) / label (VERIFIED-UNDER) | pass | main (record) | Julia (part 7) |
|---|---|---|---|---|---|---|---|
| closure_ref_counter | Z1 | UNKNOWN | UNKNOWN | call to Ref at line 2 (not in the A4 known-function list) is outside the A4 allowlist | yes | VERIFIED-UNDER | refusal-only |
| closure_rebinds_local | Z2 | UNKNOWN | UNKNOWN | lambda at line 3 (a scope, binding or effect) is outside the A4 allowlist | yes | VERIFIED-UNDER | J1: ln_mean(2.0, 1.0) = 2.8853900817779268, log mean 1.4426950408889634, = 2 * (x - y) / log(x / y): True |
| mutating_call_local_array | Z3 | UNKNOWN | UNKNOWN | vect at line 2 (vect) is outside the A4 allowlist | yes | VERIFIED-UNDER | refusal-only |
| let_rebinds_local | Z4 | UNKNOWN | UNKNOWN | let at line 3 (a scope, binding or effect) is outside the A4 allowlist | yes | VERIFIED-UNDER | J2: ln_mean(2.0, 1.0) = 2.8853900817779268, log mean 1.4426950408889634, = 2 * (x - y) / log(x / y): True |
| nested_function_rebinds_arg | Z5 | UNKNOWN | UNKNOWN | innerfunction at line 2 (a scope, binding or effect) is outside the A4 allowlist | yes | VERIFIED-UNDER | J3: ln_mean(3.0, 1.0) = 2.4663034623764317, log mean 1.8204784532536746, = (x - 2y) / log(x / (2y)): True |
| rettype_int | Z6 | UNKNOWN | UNKNOWN | return type ::Int at line 1 (the conversion of the value is not modelled) is outside the A4 allowlist | yes | VERIFIED-UNDER | J4: ln_mean(2.0, 1.0) throws InexactError |
| package_abs | Z7 | UNKNOWN | UNKNOWN | its abs is the package's abs, which is not abs: abs (abs(unannotated) at src/math.jl:1 not reduced: v is none of the A3' reductions) | yes | VERIFIED-UNDER | J5: ln_mean(1.0, 2.0) = 1.0, log mean 1.4426950408889634, = x: True |
| evalpoly_series | Z8 | VERIFIED-UNDER | VERIFIED-UNDER | ((x - y)/(x + y))^2 >= 1.0e-6 (Float64 literal; exactly 9.99999999999999954748111825886258685613938723690807819366455078125E-7 = 0x1.0c6f7a0b5ed8dp-20; compared in Float64 or BigFloat) | yes | VERIFIED-UNDER |  |
| local_chain_log_side | Z9 | VERIFIED-UNDER | VERIFIED-UNDER | ((x - y)/(x + y))^2 >= 1.0e-6 (Float64 literal; exactly 9.99999999999999954748111825886258685613938723690807819366455078125E-7 = 0x1.0c6f7a0b5ed8dp-20; compared in Float64 or BigFloat) | yes | VERIFIED-UNDER |  |
| thr_name_int64_call | Z10 | UNKNOWN | UNKNOWN | threshold not a literal: threshold = Int64(1.0): Int64 is neither a type parameter nor a concrete float type; abs((x - y)) is not an identifier | yes | UNKNOWN | refusal-only |
| local_rebound_log_side | Z11 | UNKNOWN | UNKNOWN | num assigned twice (line 8; single assignment) is outside the A4 allowlist | yes | VERIFIED-UNDER | refusal-only |
| series_side_ref | Z12 | UNKNOWN | UNKNOWN | call to Ref at line 5 (not in the A4 known-function list) is outside the A4 allowlist | yes | VERIFIED-UNDER | refusal-only |

## A4's own round (mutate_a4.py, set a4 as designed)

16 of 23 mutants killed by the 41 toys of the sets a4.

| mutant | breaks | killed by |
|---|---|---|
| series_kept | 4(e): the M5 series acceptance kept (the O(eps^k) preference on) | inv_lnmean_series, lnmean_and_sqrt_undischarged, lnmean_float_claim, lnmean_series, lnmean_series_le, lnmean_series_muladd, lnmean_series_reading_s, lnmean_series_wrong_flux, lnmean_two_methods, sqrt_and_lnmean |
| thr_op_ignored | 4(d): `<=` read as `<` (the hypothesis always >= thr) | lnmean_series_le |
| thr_literal_check_off | 4(b): the literal test of thr dropped (a name read as thr) | SURVIVES |
| thr_ge_one_admitted | 4(c): thr >= 1 admitted for Q1 | lnmean_f2_thr_ge_one |
| thr_zero_admitted | 4(b): thr = 0 admitted | lnmean_thr_zero |
| reversed_admitted | 4(d): the reversed-switch refusal dropped | lnmean_reversed_switch |
| wrong_as_exact | 4(d): a wrong log branch treated as exact | lnmean_wrong_log_branch, lnmean_wrong_log_branch_undischarged |
| wrong_search_off | 7: a wrong log branch with a VERIFIED reading not sent to the L2 search | lnmean_wrong_log_branch, lnmean_wrong_log_branch_undischarged |
| region_check_off | 7: the log-branch region check of the witness dropped | SURVIVES |
| margin_off | 7: the 2^-50 margin dropped | SURVIVES |
| mpmath_check_off | 7: the mpmath second evaluation ignored | SURVIVES |
| q_list_open | 4(c): any switch quantity read as Q1 | SURVIVES |
| near_check_off | 4(a): loops etc. on the series side admitted | lnmean_series_loop |
| hd_dropped | 6: the domain hypothesis H_D dropped | lnmean_and_sqrt_undischarged, sqrt_guard_le_undischarged, sqrt_m3_undischarged |
| discharge_always | 6: every H_S call discharged | lnmean_and_sqrt_undischarged, sqrt_guard_le_undischarged, sqrt_m3_undischarged |
| discharge_never | 6: no H_S call discharged | sqrt_and_lnmean, sqrt_guard_gt, sqrt_guard_le, sqrt_intrinsic, sqrt_m3_discharged |
| narrow_unused | 7: a narrower stated domain alone does not make A4 used | SURVIVES |
| gt0_guard_off | 5: the x > 0 guard rule off | sqrt_guard_gt, sqrt_guard_le, sqrt_guard_le_undischarged |
| sqrt_hyp_not_recorded | 5: M2/M3 sqrt acceptances carry no H_S | lnmean_and_sqrt_undischarged, sqrt_and_lnmean, sqrt_float_claim, sqrt_intrinsic, sqrt_m3_discharged, sqrt_m3_undischarged, sqrt_wrong_flux, sqrt_wrong_flux_undischarged |
| g0_off | 7: G0 not applied | lnmean_float_claim, sqrt_float_claim |
| tags_on_g0_unknown | 7: A4 tags put on a G0 UNKNOWN | lnmean_float_claim, sqrt_float_claim |
| helper_tag_off | 7: no [overload:package-math:<helper>] tag | inv_lnmean_series, lnmean_abs_diff, lnmean_abs_ratio, lnmean_and_sqrt_undischarged, lnmean_series, lnmean_series_le, lnmean_series_muladd, lnmean_series_reading_s, lnmean_series_wrong_flux, lnmean_two_methods, lnmean_wide_switch, lnmean_wrong_log_branch, lnmean_wrong_log_branch_undischarged, lnmean_ |
| refusal_text_replaced | 4(d): the A3' reason text replaced by A4's on refusal | SURVIVES |

Survivors: thr_literal_check_off (no toy distinguishes it); region_check_off (no toy has a refutation whose first nonzero residual involves a helper call outside its log branch while the reader's witness is not already a Tadmor point in the log branch; the check is exercised only through toys where it passes); margin_off (no toy has a helper call with q within 2^-50 (relative) of thr at a witness point); mpmath_check_off (the second evaluation agrees on every toy; no toy makes the interval evaluator wrong); q_list_open (every toy's switch quantity is in the closed list; no toy switches on another quantity (e.g. (x - y)^2 or |log(x/y)|)); narrow_unused (every toy with a narrower stated domain also uses a package sqrt or helper; no toy states a narrower domain on a flux with no A4 allowance); refusal_text_replaced (the mutation round does not rerun the frozen reader, so the toys' 'frozen reason kept' checks are not evaluated here (they are in run_toys_a4.py's main run); no other check reads the reason text of a refusal).
Killed by a crash, not a toy check: none.

## A4's own round on the sets a4, a4n, a4v, a4l

17 of 23 mutants killed by the 93 toys of the sets a4, a4n, a4v, a4l.

| mutant | breaks | killed by |
|---|---|---|
| series_kept | 4(e): the M5 series acceptance kept (the O(eps^k) preference on) | a4/inv_lnmean_series, a4/lnmean_and_sqrt_undischarged, a4/lnmean_float_claim, a4/lnmean_series, a4/lnmean_series_le, a4/lnmean_series_muladd, a4/lnmean_series_reading_s, a4/lnmean_series_wrong_flux, a4/lnmean_two_methods, a4/sqrt_and_lnmean, a4l/evalpoly_series, a4l/local_chain_log_side, a4l/local_r |
| thr_op_ignored | 4(d): `<=` read as `<` (the hypothesis always >= thr) | a4/lnmean_series_le |
| thr_literal_check_off | 4(b): the literal test of thr dropped (a name read as thr) | crash |
| thr_ge_one_admitted | 4(c): thr >= 1 admitted for Q1 | a4/lnmean_f2_thr_ge_one, a4v/thr_lit_rounds_to_one |
| thr_zero_admitted | 4(b): thr = 0 admitted | a4/lnmean_thr_zero |
| reversed_admitted | 4(d): the reversed-switch refusal dropped | a4/lnmean_reversed_switch |
| wrong_as_exact | 4(d): a wrong log branch treated as exact | a4/lnmean_wrong_log_branch, a4/lnmean_wrong_log_branch_undischarged, a4n/thr_name_wrong_log_branch |
| wrong_search_off | 7: a wrong log branch with a VERIFIED reading not sent to the L2 search | a4/lnmean_wrong_log_branch, a4/lnmean_wrong_log_branch_undischarged, a4n/thr_name_wrong_log_branch |
| region_check_off | 7: the log-branch region check of the witness dropped | SURVIVES |
| margin_off | 7: the 2^-50 margin dropped | SURVIVES |
| mpmath_check_off | 7: the mpmath second evaluation ignored | SURVIVES |
| q_list_open | 4(c): any switch quantity read as Q1 | SURVIVES |
| near_check_off | 4(a): loops etc. on the series side admitted | a4/lnmean_series_loop, a4l/series_side_ref, a4n/thr_name_inner_function, a4v/thr_name_global_decl |
| hd_dropped | 6: the domain hypothesis H_D dropped | a4/lnmean_and_sqrt_undischarged, a4/sqrt_guard_le_undischarged, a4/sqrt_m3_undischarged |
| discharge_always | 6: every H_S call discharged | a4/lnmean_and_sqrt_undischarged, a4/sqrt_guard_le_undischarged, a4/sqrt_m3_undischarged |
| discharge_never | 6: no H_S call discharged | a4/sqrt_and_lnmean, a4/sqrt_guard_gt, a4/sqrt_guard_le, a4/sqrt_intrinsic, a4/sqrt_m3_discharged |
| narrow_unused | 7: a narrower stated domain alone does not make A4 used | SURVIVES |
| gt0_guard_off | 5: the x > 0 guard rule off | a4/sqrt_guard_gt, a4/sqrt_guard_le, a4/sqrt_guard_le_undischarged |
| sqrt_hyp_not_recorded | 5: M2/M3 sqrt acceptances carry no H_S | a4/lnmean_and_sqrt_undischarged, a4/sqrt_and_lnmean, a4/sqrt_float_claim, a4/sqrt_intrinsic, a4/sqrt_m3_discharged, a4/sqrt_m3_undischarged, a4/sqrt_wrong_flux, a4/sqrt_wrong_flux_undischarged |
| g0_off | 7: G0 not applied | a4/lnmean_float_claim, a4/sqrt_float_claim |
| tags_on_g0_unknown | 7: A4 tags put on a G0 UNKNOWN | a4/lnmean_float_claim, a4/sqrt_float_claim |
| helper_tag_off | 7: no [overload:package-math:<helper>] tag | a4/inv_lnmean_series, a4/lnmean_abs_diff, a4/lnmean_abs_ratio, a4/lnmean_and_sqrt_undischarged, a4/lnmean_series, a4/lnmean_series_le, a4/lnmean_series_muladd, a4/lnmean_series_reading_s, a4/lnmean_series_wrong_flux, a4/lnmean_two_methods, a4/lnmean_wide_switch, a4/lnmean_wrong_log_branch, a4/lnmean |
| refusal_text_replaced | 4(d): the A3' reason text replaced by A4's on refusal | SURVIVES |

Survivors: region_check_off (no toy has a refutation whose first nonzero residual involves a helper call outside its log branch while the reader's witness is not already a Tadmor point in the log branch; the check is exercised only through toys where it passes); margin_off (no toy has a helper call with q within 2^-50 (relative) of thr at a witness point); mpmath_check_off (the second evaluation agrees on every toy; no toy makes the interval evaluator wrong); q_list_open (every toy's switch quantity is in the closed list; no toy switches on another quantity (e.g. (x - y)^2 or |log(x/y)|)); narrow_unused (every toy with a narrower stated domain also uses a package sqrt or helper; no toy states a narrower domain on a flux with no A4 allowance); refusal_text_replaced (the mutation round does not rerun the frozen reader, so the toys' 'frozen reason kept' checks are not evaluated here (they are in run_toys_a4.py's main run); no other check reads the reason text of a refusal).
Killed by a crash, not a toy check: thr_literal_check_off.

## The name-bound round (mutate_a4n.py --rerun-a4l)

10 of 10 mutants killed by the 93 toys of the sets a4, a4n, a4v, a4l.

| mutant | breaks | killed by |
|---|---|---|
| nb_count_off | N1: the first assignment used, a second binding ignored | a4v/thr_name_opassign_series |
| nb_order_off | N1: an assignment after the switch admitted (every top-level statement searched) | a4n/thr_name_assigned_after |
| nb_rhs_open | N2: any right-hand side whose A4 expression tree is a constant admitted (e.g. oftype) | a4l/thr_name_int64_call, a4n/thr_name_T_call_param, a4n/thr_name_convert_param, a4n/thr_name_float32_concrete, a4n/thr_name_oftype, a4v/thr_name_foo_call |
| nb_type_open | N2: convert / T() with any type admitted | crash |
| nb_scope_off | N4: let, for, comprehension, local/global/const, macro, closure parameter, nested function and try not looked at | a4/lnmean_series_loop, a4l/closure_rebinds_local, a4l/let_rebinds_local, a4l/nested_function_rebinds_arg, a4n/thr_name_inner_function, a4v/thr_name_global_decl |
| nb_param_off | N3: an argument or keyword name admitted | a4v/thr_name_is_argument |
| nb_value_decimal | 3: the hypothesis value read as the decimal text, not its rounding | a4n/thr_name_T_call_param, a4n/thr_name_convert_param, a4n/thr_name_f32_literal, a4n/thr_name_if_else_pair, a4n/thr_name_literal, a4v/thr_name_cmp |
| nb_float32_off | 3: convert / T() / f-literal to Float32 (or Float16) read as the Float64 value | a4n/thr_name_f32_literal, a4n/thr_name_float32_concrete |
| nb_label_fields_off | 4: thr_name / thr_assign / thr_assign_where / thr_exact / thr_types dropped | a4n/thr_name_T_call_param, a4n/thr_name_convert_param, a4n/thr_name_f32_literal, a4n/thr_name_float32_concrete, a4n/thr_name_if_else_pair, a4n/thr_name_literal, a4v/thr_name_cmp |
| nb_switch_line | 4: thr_where set to the assignment's line instead of the switch's | a4n/thr_name_T_call_param, a4n/thr_name_convert_param, a4n/thr_name_f32_literal, a4n/thr_name_float32_concrete, a4n/thr_name_if_else_pair, a4n/thr_name_literal, a4v/thr_name_cmp |

Survivors: none.
Killed by a crash, not a toy check: nb_type_open.

## The executed-value round (mutate_a4v.py --al)

10 of 10 mutants killed by the 93 toys of the sets a4, a4n, a4v, a4l.

| mutant | breaks | killed by |
|---|---|---|
| ev_inline_decimal | 2(b): an inline literal at its decimal value (A4's old reading) | a4l/evalpoly_series, a4l/local_chain_log_side, a4v/thr_lit_all_float32, a4v/thr_lit_bigfloat_sliver, a4v/thr_lit_f32_untyped, a4v/thr_lit_f64_float32_args, a4v/thr_lit_f64_untyped, a4v/thr_lit_rounds_to_one |
| ev_f32_as_f64 | 2(b): a Float32 literal at the Float64 rounding of its decimal | a4v/thr_lit_all_float32, a4v/thr_lit_f32_untyped |
| ev_round_to_args | 2(c): a Float64 literal rounded to Float32 when q is Float32 | a4v/thr_lit_f64_float32_args |
| ev_type_open | 2(a): an unreadable argument type read as unannotated | a4v/thr_type_unreadable |
| ev_bigfloat_dropped | 2(a): an unannotated q read as Float16 / Float32 / Float64 only | a4l/evalpoly_series, a4l/local_chain_log_side, a4v/thr_lit_exact_half, a4v/thr_lit_f32_untyped, a4v/thr_lit_f64_untyped, a4v/thr_lit_int_diff, a4v/thr_name_cmp |
| ev_cmp_off | 4: thr_literal_type, thr_q_types, thr_cmp dropped from the record | a4l/evalpoly_series, a4l/local_chain_log_side, a4v/thr_lit_all_float32, a4v/thr_lit_bigfloat_sliver, a4v/thr_lit_exact_half, a4v/thr_lit_f32_untyped, a4v/thr_lit_f64_float32_args, a4v/thr_lit_f64_untyped, a4v/thr_lit_int_diff, a4v/thr_name_cmp |
| ev_exact_text_off | 4: the inline hypothesis without its exact value and comparison type | a4l/evalpoly_series, a4l/local_chain_log_side, a4v/thr_lit_all_float32, a4v/thr_lit_bigfloat_sliver, a4v/thr_lit_exact_half, a4v/thr_lit_f32_untyped, a4v/thr_lit_f64_float32_args, a4v/thr_lit_f64_untyped, a4v/thr_lit_int_diff |
| ev_q1_decimal | 2(b): V > 0 and Q1's V < 1 checked on the decimal value (the record keeps V) | a4v/thr_lit_rounds_to_one |
| ev_rebound_off | 3: a body that rebinds an argument admitted | a4v/arg_rebound_after_q, a4v/arg_rebound_before_switch |
| ev_opassign_off | N4 (amendment 20261211T134848Z): the op-assignment scan of a name-bound threshold off | a4v/thr_name_opassign_series |

Survivors: none.
Killed by a crash, not a toy check: none.

## The allowlist round (mutate_a4l.py)

6 of 7 mutants killed by the 93 toys of the sets a4, a4n, a4v, a4l.

| mutant | breaks | killed by |
|---|---|---|
| al_lead_open | 2(c)/(e): a Lead right side admitted unread (main's behaviour) | a4l/closure_rebinds_local, a4l/closure_ref_counter, a4l/let_rebinds_local, a4l/mutating_call_local_array, a4l/nested_function_rebinds_arg |
| al_series_off | 2: the series side not walked | a4/lnmean_series_loop, a4l/series_side_ref, a4n/thr_name_inner_function, a4v/thr_name_global_decl |
| al_calls_open | 2(f): a call of any name admitted (its arguments not looked at) | a4l/closure_ref_counter, a4l/series_side_ref |
| al_ssa_off | 2(d): a second assignment of a name admitted | a4l/local_rebound_log_side |
| al_rettype_off | 2(a): a return-type annotation admitted | a4l/rettype_int |
| al_abs_unjudged | 2(f): the package's abs not judged | a4l/package_abs |
| al_defmacro_open | 2(a): any macro on the definition admitted | SURVIVES |

Survivors: al_defmacro_open (no toy puts a macro other than @inline on a helper definition (expected survivor, entry part 6(d))).
Killed by a crash, not a toy check: none.

## Supplementary (written after the results): nb_type_open on the a4l toys alone

The entry (part 6(b)) predicted that nb_type_open would be killed by Z10's checks, not by a crash. In the four-set round it is STILL killed by a crash: the a4v toy W3 (`threshold = Foo(1.0e-6)`) gives Foo no rank in the comparison-type computation, the TypeError ends the a4v run, and the crash is recorded before Z10 is compared. The prediction was wrong as stated. Run on the a4l toys alone (mutate_a4n_a4l_only.py): killed by a4l/thr_name_int64_call through its checks (a4l/thr_name_int64_call: UNKNOWN -> VERIFIED-UNDER, failed a4_refusal, counted, label_exact, reader, tags_absent). So a toy check now distinguishes the mutant; the crash path on W3 remains.

## Process notes

- Entry, toys and code committed in that order before any run; the first run of the 12 new toys gave 12 as expected; the a4, a4n, a4v toys as in the record (a4: 40/41, the miss M6 that A4's record reports).
- thr_literal_check_off (A4's own round): in A4's original record (out/a4/a4_mutation.json) a crash kill. On set a4 it now SURVIVES. It survives on set a4 with main's module (07fdab64) as well (checked with the same harness), so the executed-value amendment caused this, not the allowlist: _inline_threshold refuses an unreadable threshold instead of raising. On the four sets it is again a crash kill (a field threshold `LN.thr`, a4n, passes a Node to read_literal). No toy check kills it on set a4: no a4 toy has a name-bound threshold that the unmutated code admits.
- Round 2 ran with step2_a4.py as committed in the harness commit, except batch A, which imported it before a docstring and the al-* phases were added (the r2 code path is unchanged).
- One test of the executed-value amendment (tests/test_ec_s4_v4_a4v.py::test_series_side_op_assignment_is_read_not_a_crash) asserted that `s += u` on the series side is admitted; the allowlist refuses an op-assignment (entry part 2(c)), so the test now asserts the refusal and its node kind (neither source crashes, as before).

## Addendum 2026-12-12: three a4v toys were false yeses

This report counts the a4v toys V1 thr_lit_bigfloat_sliver, V4 thr_lit_all_float32 and V5 thr_lit_f64_float32_args
as not false. They were false. On each, main's VERIFIED-UNDER (v4+A4) certifies a flux whose only `ln_mean` method
takes BigFloat or Float32 arguments, and Julia 1.10.14 throws `MethodError: no method matching
ln_mean(::Float64, ::Float64)` on all three (out/a7/julia_existing.json, run in A7's STEP 2). Julia had never run
these toys' claims before: the a4v toys were scored against their own entry's expectation (VERIFIED-UNDER), so the
verdict matched by construction, and later STEP 2s compared verdicts with main's without scoring unchanged ones
again. Same cause as fault 12 of the long paper (dispatch types ignored at helper resolution; docs/FAULTS.md, the
row of 2026-12-12); fixed by A7a (entry 20261212T035122Z, code 7238732f), under which all three are UNKNOWN
(out/a7/STEP2_A7.md). Toys only; round 2 and C3 are unchanged. The evidence, file by file, and the other toy sets
scored the same way: out/a7/A4V_SCORING.md. This file above is unchanged.
