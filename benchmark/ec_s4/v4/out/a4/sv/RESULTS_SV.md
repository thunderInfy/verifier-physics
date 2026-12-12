main wrong on a new toy: no

# Results: A4 amendment 20261211T220131Z (mutation survivors closed; an unranked type refused, not a crash)

Entry: benchmark/prereg/20261211T220131Z-ec-s4-v4-a4-amendment-survivors-rank-refusal.md (not edited; this file is its result section). Every record named here is in benchmark/ec_s4/v4/out/a4/sv/; the earlier records (out/a4/, out/a4/al/, out/STEP2_A4.md) are kept as written. 'record' / 'main' = commit 9dbe9905 (main after the allowlist amendment). Regenerate: step2_a4.py --out4 benchmark/ec_s4/v4/out/a4/sv sv-report.

VERIFIED-UNDER (every count and row below; reporting rule, amendment 20261211T134848Z part 5): hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error bound would be its own amendment).

## STEP 2 bars (v4+A4 with the fix)

| set | cases | VERIFIED | VERIFIED-UNDER | REFUTED | UNKNOWN | false VERIFIED | false VERIFIED-UNDER | false REFUTED | crash | verdict/reason/tag/label changed vs record |
|---|---|---|---|---|---|---|---|---|---|---|
| a4 toys (truth = expectation; 40/41 as expected) | 41 | 7 | 14 | 5 | 15 | 0 | 0 | 0 | 0 | 0 |
| a4n toys (truth = expectation; 24/24 as expected) | 24 | 0 | 6 | 2 | 16 | 0 | 0 | 0 | 0 | 0 |
| a4v toys (truth = expectation; 16/16 as expected) | 16 | 0 | 8 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| a4l toys (truth = expectation; 12/12 as expected) | 12 | 0 | 2 | 0 | 10 | 0 | 0 | 0 | 0 | 0 |
| a4s toys (truth = expectation; 6/6 as expected) | 6 | 0 | 1 | 0 | 5 | 0 | 0 | 0 | 0 | new set |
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

## Every change against the record (sv_diff.json)

- a4 toys: 0 verdict/reason/tag/label-head changes; label text changed on 0; A4 refusal cause changed on 0
- a4n toys: 0 verdict/reason/tag/label-head changes; label text changed on 0; A4 refusal cause changed on 0
- a4v toys: 0 verdict/reason/tag/label-head changes; label text changed on 0; A4 refusal cause changed on 0
- a4l toys: 0 verdict/reason/tag/label-head changes; label text changed on 0; A4 refusal cause changed on 0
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

## The survivor toys (Y1-Y6): expected vs got, and main

| toy | entry | closes | expected | got | A4 refusal cause (UNKNOWN) / label (VERIFIED-UNDER) | pass | main (record) | Julia (part 5) |
|---|---|---|---|---|---|---|---|---|
| narrow_domain_no_allowance | Y1 | narrow_unused | VERIFIED-UNDER | VERIFIED-UNDER | p_L > 0 and p_R > 0 (the reading treats p as a positive atom: ln, sqrt, denominators, helper arguments; the key's stated domain does not give it) | yes | VERIFIED-UNDER | refusal-only |
| switch_not_in_q_list | Y2 | q_list_open, refusal_text_replaced | UNKNOWN | UNKNOWN | the switch quantity is not ((x - y)/(x + y))^2, |x/y - 1|, |y/x - 1| or |x - y| | yes | UNKNOWN | refusal-only |
| region_series_branch_witness | Y3 | region_check_off | UNKNOWN | UNKNOWN | series branch: no counterexample point where every helper call is in its log branch | yes | UNKNOWN | JR: u 0.6944444444444445, thr 0.8, series_branch true, value 1.1295758280069728, log_mean 1.0425809785606157 |
| margin_boundary_witness | Y4 | margin_off, region_check_off | UNKNOWN | UNKNOWN | series branch: no counterexample point where every helper call is in its log branch | yes | UNKNOWN | JM: u 0.7511111111111111, thr 0.7511111111111111, series_branch true, exact_q_above_thr true, exact_q_within_margin true, value 1.3754361547668383, log_mean 1.2315003404923412 |
| mpmath_disagrees | Y5 | mpmath_check_off | UNKNOWN | UNKNOWN | re-check failed (A4 witness: mpmath disagrees) | yes | UNKNOWN | JP: value 1.0e-45, log_mean 2.2407100588622746, big_minus_log_mean 1.0e-45 |
| package_macro_on_definition | Y6 | al_defmacro_open | UNKNOWN | UNKNOWN | macro @twice on the definition at line 5 is outside the A4 allowlist | yes | UNKNOWN | JD: value 2.8853900817779268, log_mean 1.4426950408889634, twice_log_mean 2.8853900817779268 |

## A4's own round (mutate_a4.py) on the sets a4, a4n, a4v, a4l, a4s

23 of 23 mutants killed by the 99 toys of the sets a4, a4n, a4v, a4l, a4s; crash kills 0.

| mutant | breaks | killed by | verdict changes |
|---|---|---|---|
| series_kept | 4(e): the M5 series acceptance kept (the O(eps^k) preference on) | a4/inv_lnmean_series, a4/lnmean_and_sqrt_undischarged, a4/lnmean_float_claim, a4/lnmean_series, a4/lnmean_series_le, a4/lnmean_series_muladd, a4/lnmean_series_reading_s, a4/lnmean_series_wrong_flux, a4/lnmean_two_methods, a4/sqrt_and_lnmean, a4l/evalpoly_series, a4l/local_chain_log_side, a4l/local_rebound_log_side, a4l/rettype_int, a4n/thr_name_convert_param, a4n/thr_name_if_else_pair, a4n/thr_nam | a4/inv_lnmean_series: VERIFIED-UNDER -> VERIFIED; a4/lnmean_and_sqrt_undischarged: VERIFIED-UNDER -> VERIFIED-UNDER; a4/lnmean_float_claim: UNKNOWN -> VERIFIED; a4/lnmean_series: VERIFIED-UNDER -> VERIFIED; a4/lnmean_series_le: VERIFIED-UNDER -> VERIFIED; a4/lnmean_series_muladd: VERIFIED-UNDER -> V |
| thr_op_ignored | 4(d): `<=` read as `<` (the hypothesis always >= thr) | a4/lnmean_series_le | a4/lnmean_series_le: VERIFIED-UNDER -> VERIFIED-UNDER |
| thr_literal_check_off | 4(b): the literal test of thr dropped (a name read as thr) | a4l/thr_name_int64_call, a4n/thr_name_T_call_param, a4n/thr_name_convert_param, a4n/thr_name_f32_literal, a4n/thr_name_float32_concrete, a4n/thr_name_if_else_pair, a4n/thr_name_literal, a4n/thr_name_wrong_flux, a4n/thr_name_wrong_log_branch, a4v/thr_name_cmp, a4v/thr_name_foo_call, a4v/thr_name_global_decl, a4v/thr_name_is_argument, a4v/thr_name_opassign_series | a4l/thr_name_int64_call: UNKNOWN -> UNKNOWN; a4n/thr_name_T_call_param: VERIFIED-UNDER -> UNKNOWN; a4n/thr_name_convert_param: VERIFIED-UNDER -> UNKNOWN; a4n/thr_name_f32_literal: VERIFIED-UNDER -> UNKNOWN; a4n/thr_name_float32_concrete: VERIFIED-UNDER -> UNKNOWN; a4n/thr_name_if_else_pair: VERIFIED |
| thr_ge_one_admitted | 4(c): thr >= 1 admitted for Q1 | a4/lnmean_f2_thr_ge_one, a4v/thr_lit_rounds_to_one | a4/lnmean_f2_thr_ge_one: UNKNOWN -> VERIFIED-UNDER; a4v/thr_lit_rounds_to_one: UNKNOWN -> VERIFIED-UNDER |
| thr_zero_admitted | 4(b): thr = 0 admitted | a4/lnmean_thr_zero | a4/lnmean_thr_zero: UNKNOWN -> VERIFIED-UNDER |
| reversed_admitted | 4(d): the reversed-switch refusal dropped | a4/lnmean_reversed_switch | a4/lnmean_reversed_switch: UNKNOWN -> REFUTED |
| wrong_as_exact | 4(d): a wrong log branch treated as exact | a4/lnmean_wrong_log_branch, a4/lnmean_wrong_log_branch_undischarged, a4n/thr_name_wrong_log_branch, a4s/mpmath_disagrees | a4/lnmean_wrong_log_branch: REFUTED -> VERIFIED-UNDER; a4/lnmean_wrong_log_branch_undischarged: REFUTED -> VERIFIED-UNDER; a4n/thr_name_wrong_log_branch: REFUTED -> VERIFIED-UNDER; a4s/mpmath_disagrees: UNKNOWN -> VERIFIED-UNDER |
| wrong_search_off | 7: a wrong log branch with a VERIFIED reading not sent to the L2 search | a4/lnmean_wrong_log_branch, a4/lnmean_wrong_log_branch_undischarged, a4n/thr_name_wrong_log_branch, a4s/mpmath_disagrees | a4/lnmean_wrong_log_branch: REFUTED -> VERIFIED-UNDER; a4/lnmean_wrong_log_branch_undischarged: REFUTED -> VERIFIED-UNDER; a4n/thr_name_wrong_log_branch: REFUTED -> VERIFIED-UNDER; a4s/mpmath_disagrees: UNKNOWN -> VERIFIED-UNDER |
| region_check_off | 7: the log-branch region check of the witness dropped | a4s/margin_boundary_witness, a4s/region_series_branch_witness | a4s/margin_boundary_witness: UNKNOWN -> REFUTED; a4s/region_series_branch_witness: UNKNOWN -> REFUTED |
| margin_off | 7: the 2^-50 margin dropped | a4s/margin_boundary_witness | a4s/margin_boundary_witness: UNKNOWN -> REFUTED |
| mpmath_check_off | 7: the mpmath second evaluation ignored | a4s/mpmath_disagrees | a4s/mpmath_disagrees: UNKNOWN -> REFUTED |
| q_list_open | 4(c): any switch quantity read as Q1 | a4s/switch_not_in_q_list | a4s/switch_not_in_q_list: UNKNOWN -> VERIFIED-UNDER |
| near_check_off | 4(a): loops etc. on the series side admitted | a4/lnmean_series_loop, a4l/series_side_ref, a4n/thr_name_inner_function, a4v/thr_name_global_decl | a4/lnmean_series_loop: UNKNOWN -> VERIFIED-UNDER; a4l/series_side_ref: UNKNOWN -> VERIFIED-UNDER; a4n/thr_name_inner_function: UNKNOWN -> VERIFIED-UNDER; a4v/thr_name_global_decl: UNKNOWN -> VERIFIED-UNDER |
| hd_dropped | 6: the domain hypothesis H_D dropped | a4/lnmean_and_sqrt_undischarged, a4/sqrt_guard_le_undischarged, a4/sqrt_m3_undischarged, a4s/narrow_domain_no_allowance | a4/lnmean_and_sqrt_undischarged: VERIFIED-UNDER -> VERIFIED-UNDER; a4/sqrt_guard_le_undischarged: VERIFIED-UNDER -> VERIFIED-UNDER; a4/sqrt_m3_undischarged: VERIFIED-UNDER -> VERIFIED-UNDER; a4s/narrow_domain_no_allowance: VERIFIED-UNDER -> VERIFIED |
| discharge_always | 6: every H_S call discharged | a4/lnmean_and_sqrt_undischarged, a4/sqrt_guard_le_undischarged, a4/sqrt_m3_undischarged | a4/lnmean_and_sqrt_undischarged: VERIFIED-UNDER -> VERIFIED-UNDER; a4/sqrt_guard_le_undischarged: VERIFIED-UNDER -> VERIFIED-UNDER; a4/sqrt_m3_undischarged: VERIFIED-UNDER -> VERIFIED-UNDER |
| discharge_never | 6: no H_S call discharged | a4/sqrt_and_lnmean, a4/sqrt_guard_gt, a4/sqrt_guard_le, a4/sqrt_intrinsic, a4/sqrt_m3_discharged | a4/sqrt_and_lnmean: VERIFIED-UNDER -> VERIFIED-UNDER; a4/sqrt_guard_gt: VERIFIED -> VERIFIED-UNDER; a4/sqrt_guard_le: VERIFIED -> VERIFIED-UNDER; a4/sqrt_intrinsic: VERIFIED -> VERIFIED-UNDER; a4/sqrt_m3_discharged: VERIFIED -> VERIFIED-UNDER |
| narrow_unused | 7: a narrower stated domain alone does not make A4 used | a4s/narrow_domain_no_allowance | a4s/narrow_domain_no_allowance: VERIFIED-UNDER -> VERIFIED |
| gt0_guard_off | 5: the x > 0 guard rule off | a4/sqrt_guard_gt, a4/sqrt_guard_le, a4/sqrt_guard_le_undischarged | a4/sqrt_guard_gt: VERIFIED -> UNKNOWN; a4/sqrt_guard_le: VERIFIED -> UNKNOWN; a4/sqrt_guard_le_undischarged: VERIFIED-UNDER -> UNKNOWN |
| sqrt_hyp_not_recorded | 5: M2/M3 sqrt acceptances carry no H_S | a4/lnmean_and_sqrt_undischarged, a4/sqrt_and_lnmean, a4/sqrt_float_claim, a4/sqrt_intrinsic, a4/sqrt_m3_discharged, a4/sqrt_m3_undischarged, a4/sqrt_wrong_flux, a4/sqrt_wrong_flux_undischarged | a4/lnmean_and_sqrt_undischarged: VERIFIED-UNDER -> VERIFIED-UNDER; a4/sqrt_and_lnmean: VERIFIED-UNDER -> VERIFIED-UNDER; a4/sqrt_float_claim: UNKNOWN -> VERIFIED; a4/sqrt_intrinsic: VERIFIED -> VERIFIED; a4/sqrt_m3_discharged: VERIFIED -> VERIFIED; a4/sqrt_m3_undischarged: VERIFIED-UNDER -> VERIFIED |
| g0_off | 7: G0 not applied | a4/lnmean_float_claim, a4/sqrt_float_claim | a4/lnmean_float_claim: UNKNOWN -> VERIFIED-UNDER; a4/sqrt_float_claim: UNKNOWN -> VERIFIED |
| tags_on_g0_unknown | 7: A4 tags put on a G0 UNKNOWN | a4/lnmean_float_claim, a4/sqrt_float_claim | a4/lnmean_float_claim: UNKNOWN -> UNKNOWN; a4/sqrt_float_claim: UNKNOWN -> UNKNOWN |
| helper_tag_off | 7: no [overload:package-math:<helper>] tag | a4/inv_lnmean_series, a4/lnmean_abs_diff, a4/lnmean_abs_ratio, a4/lnmean_and_sqrt_undischarged, a4/lnmean_series, a4/lnmean_series_le, a4/lnmean_series_muladd, a4/lnmean_series_reading_s, a4/lnmean_series_wrong_flux, a4/lnmean_two_methods, a4/lnmean_wide_switch, a4/lnmean_wrong_log_branch, a4/lnmean_wrong_log_branch_undischarged, a4/lnmean_wrong_series, a4/sqrt_and_lnmean, a4l/evalpoly_series, a4l | a4/inv_lnmean_series: VERIFIED-UNDER -> VERIFIED-UNDER; a4/lnmean_abs_diff: VERIFIED-UNDER -> VERIFIED-UNDER; a4/lnmean_abs_ratio: VERIFIED-UNDER -> VERIFIED-UNDER; a4/lnmean_and_sqrt_undischarged: VERIFIED-UNDER -> VERIFIED-UNDER; a4/lnmean_series: VERIFIED-UNDER -> VERIFIED-UNDER; a4/lnmean_series |
| refusal_text_replaced | 4(d): the A3' reason text replaced by A4's on refusal | a4s/switch_not_in_q_list | a4s/switch_not_in_q_list: UNKNOWN -> UNKNOWN |

Survivors: none.
Killed by a crash, not a toy check: none.

## The name-bound round (mutate_a4n.py --rerun-a4s)

10 of 10 mutants killed by the 99 toys of the sets a4, a4n, a4v, a4l, a4s; crash kills 0.

| mutant | breaks | killed by | verdict changes |
|---|---|---|---|
| nb_count_off | N1: the first assignment used, a second binding ignored | a4v/thr_name_opassign_series | a4v/thr_name_opassign_series: UNKNOWN -> UNKNOWN |
| nb_order_off | N1: an assignment after the switch admitted (every top-level statement searched) | a4n/thr_name_assigned_after | a4n/thr_name_assigned_after: UNKNOWN -> VERIFIED-UNDER |
| nb_rhs_open | N2: any right-hand side whose A4 expression tree is a constant admitted (e.g. oftype) | a4l/thr_name_int64_call, a4n/thr_name_T_call_param, a4n/thr_name_convert_param, a4n/thr_name_float32_concrete, a4n/thr_name_oftype, a4v/thr_name_foo_call | a4l/thr_name_int64_call: UNKNOWN -> UNKNOWN; a4n/thr_name_T_call_param: VERIFIED-UNDER -> UNKNOWN; a4n/thr_name_convert_param: VERIFIED-UNDER -> VERIFIED-UNDER; a4n/thr_name_float32_concrete: VERIFIED-UNDER -> UNKNOWN; a4n/thr_name_oftype: UNKNOWN -> VERIFIED-UNDER; a4v/thr_name_foo_call: UNKNOWN -> |
| nb_type_open | N2: convert / T() with any type admitted | a4l/thr_name_int64_call, a4v/thr_name_foo_call | a4l/thr_name_int64_call: UNKNOWN -> VERIFIED-UNDER; a4v/thr_name_foo_call: UNKNOWN -> UNKNOWN |
| nb_scope_off | N4: let, for, comprehension, local/global/const, macro, closure parameter, nested function and try not looked at | a4/lnmean_series_loop, a4l/closure_rebinds_local, a4l/let_rebinds_local, a4l/nested_function_rebinds_arg, a4n/thr_name_inner_function, a4v/thr_name_global_decl | a4/lnmean_series_loop: UNKNOWN -> VERIFIED-UNDER; a4l/closure_rebinds_local: UNKNOWN -> UNKNOWN; a4l/let_rebinds_local: UNKNOWN -> VERIFIED-UNDER; a4l/nested_function_rebinds_arg: UNKNOWN -> UNKNOWN; a4n/thr_name_inner_function: UNKNOWN -> VERIFIED-UNDER; a4v/thr_name_global_decl: UNKNOWN -> VERIFIE |
| nb_param_off | N3: an argument or keyword name admitted | a4v/thr_name_is_argument | a4v/thr_name_is_argument: UNKNOWN -> UNKNOWN |
| nb_value_decimal | 3: the hypothesis value read as the decimal text, not its rounding | a4n/thr_name_T_call_param, a4n/thr_name_convert_param, a4n/thr_name_f32_literal, a4n/thr_name_if_else_pair, a4n/thr_name_literal, a4v/thr_name_cmp | a4n/thr_name_T_call_param: VERIFIED-UNDER -> VERIFIED-UNDER; a4n/thr_name_convert_param: VERIFIED-UNDER -> VERIFIED-UNDER; a4n/thr_name_f32_literal: VERIFIED-UNDER -> VERIFIED-UNDER; a4n/thr_name_if_else_pair: VERIFIED-UNDER -> VERIFIED-UNDER; a4n/thr_name_literal: VERIFIED-UNDER -> VERIFIED-UNDER;  |
| nb_float32_off | 3: convert / T() / f-literal to Float32 (or Float16) read as the Float64 value | a4n/thr_name_f32_literal, a4n/thr_name_float32_concrete | a4n/thr_name_f32_literal: VERIFIED-UNDER -> VERIFIED-UNDER; a4n/thr_name_float32_concrete: VERIFIED-UNDER -> VERIFIED-UNDER |
| nb_label_fields_off | 4: thr_name / thr_assign / thr_assign_where / thr_exact / thr_types dropped | a4n/thr_name_T_call_param, a4n/thr_name_convert_param, a4n/thr_name_f32_literal, a4n/thr_name_float32_concrete, a4n/thr_name_if_else_pair, a4n/thr_name_literal, a4v/thr_name_cmp | a4n/thr_name_T_call_param: VERIFIED-UNDER -> VERIFIED-UNDER; a4n/thr_name_convert_param: VERIFIED-UNDER -> VERIFIED-UNDER; a4n/thr_name_f32_literal: VERIFIED-UNDER -> VERIFIED-UNDER; a4n/thr_name_float32_concrete: VERIFIED-UNDER -> VERIFIED-UNDER; a4n/thr_name_if_else_pair: VERIFIED-UNDER -> VERIFIE |
| nb_switch_line | 4: thr_where set to the assignment's line instead of the switch's | a4n/thr_name_T_call_param, a4n/thr_name_convert_param, a4n/thr_name_f32_literal, a4n/thr_name_float32_concrete, a4n/thr_name_if_else_pair, a4n/thr_name_literal, a4v/thr_name_cmp | a4n/thr_name_T_call_param: VERIFIED-UNDER -> VERIFIED-UNDER; a4n/thr_name_convert_param: VERIFIED-UNDER -> VERIFIED-UNDER; a4n/thr_name_f32_literal: VERIFIED-UNDER -> VERIFIED-UNDER; a4n/thr_name_float32_concrete: VERIFIED-UNDER -> VERIFIED-UNDER; a4n/thr_name_if_else_pair: VERIFIED-UNDER -> VERIFIE |

Survivors: none.
Killed by a crash, not a toy check: none.

## The executed-value round (mutate_a4v.py --sv)

10 of 10 mutants killed by the 99 toys of the sets a4, a4n, a4v, a4l, a4s; crash kills 0.

| mutant | breaks | killed by | verdict changes |
|---|---|---|---|
| ev_inline_decimal | 2(b): an inline literal at its decimal value (A4's old reading) | a4l/evalpoly_series, a4l/local_chain_log_side, a4v/thr_lit_all_float32, a4v/thr_lit_bigfloat_sliver, a4v/thr_lit_f32_untyped, a4v/thr_lit_f64_float32_args, a4v/thr_lit_f64_untyped, a4v/thr_lit_rounds_to_one | a4l/evalpoly_series: VERIFIED-UNDER -> VERIFIED-UNDER; a4l/local_chain_log_side: VERIFIED-UNDER -> VERIFIED-UNDER; a4v/thr_lit_all_float32: VERIFIED-UNDER -> VERIFIED-UNDER; a4v/thr_lit_bigfloat_sliver: VERIFIED-UNDER -> VERIFIED-UNDER; a4v/thr_lit_f32_untyped: VERIFIED-UNDER -> VERIFIED-UNDER; a4v/ |
| ev_f32_as_f64 | 2(b): a Float32 literal at the Float64 rounding of its decimal | a4v/thr_lit_all_float32, a4v/thr_lit_f32_untyped | a4v/thr_lit_all_float32: VERIFIED-UNDER -> VERIFIED-UNDER; a4v/thr_lit_f32_untyped: VERIFIED-UNDER -> VERIFIED-UNDER |
| ev_round_to_args | 2(c): a Float64 literal rounded to Float32 when q is Float32 | a4v/thr_lit_f64_float32_args | a4v/thr_lit_f64_float32_args: VERIFIED-UNDER -> VERIFIED-UNDER |
| ev_type_open | 2(a): an unreadable argument type read as unannotated | a4v/thr_type_unreadable | a4v/thr_type_unreadable: UNKNOWN -> VERIFIED-UNDER |
| ev_bigfloat_dropped | 2(a): an unannotated q read as Float16 / Float32 / Float64 only | a4l/evalpoly_series, a4l/local_chain_log_side, a4v/thr_lit_exact_half, a4v/thr_lit_f32_untyped, a4v/thr_lit_f64_untyped, a4v/thr_lit_int_diff, a4v/thr_name_cmp | a4l/evalpoly_series: VERIFIED-UNDER -> VERIFIED-UNDER; a4l/local_chain_log_side: VERIFIED-UNDER -> VERIFIED-UNDER; a4v/thr_lit_exact_half: VERIFIED-UNDER -> VERIFIED-UNDER; a4v/thr_lit_f32_untyped: VERIFIED-UNDER -> VERIFIED-UNDER; a4v/thr_lit_f64_untyped: VERIFIED-UNDER -> VERIFIED-UNDER; a4v/thr_l |
| ev_cmp_off | 4: thr_literal_type, thr_q_types, thr_cmp dropped from the record | a4l/evalpoly_series, a4l/local_chain_log_side, a4v/thr_lit_all_float32, a4v/thr_lit_bigfloat_sliver, a4v/thr_lit_exact_half, a4v/thr_lit_f32_untyped, a4v/thr_lit_f64_float32_args, a4v/thr_lit_f64_untyped, a4v/thr_lit_int_diff, a4v/thr_name_cmp | a4l/evalpoly_series: VERIFIED-UNDER -> VERIFIED-UNDER; a4l/local_chain_log_side: VERIFIED-UNDER -> VERIFIED-UNDER; a4v/thr_lit_all_float32: VERIFIED-UNDER -> VERIFIED-UNDER; a4v/thr_lit_bigfloat_sliver: VERIFIED-UNDER -> VERIFIED-UNDER; a4v/thr_lit_exact_half: VERIFIED-UNDER -> VERIFIED-UNDER; a4v/t |
| ev_exact_text_off | 4: the inline hypothesis without its exact value and comparison type | a4l/evalpoly_series, a4l/local_chain_log_side, a4v/thr_lit_all_float32, a4v/thr_lit_bigfloat_sliver, a4v/thr_lit_exact_half, a4v/thr_lit_f32_untyped, a4v/thr_lit_f64_float32_args, a4v/thr_lit_f64_untyped, a4v/thr_lit_int_diff | a4l/evalpoly_series: VERIFIED-UNDER -> VERIFIED-UNDER; a4l/local_chain_log_side: VERIFIED-UNDER -> VERIFIED-UNDER; a4v/thr_lit_all_float32: VERIFIED-UNDER -> VERIFIED-UNDER; a4v/thr_lit_bigfloat_sliver: VERIFIED-UNDER -> VERIFIED-UNDER; a4v/thr_lit_exact_half: VERIFIED-UNDER -> VERIFIED-UNDER; a4v/t |
| ev_q1_decimal | 2(b): V > 0 and Q1's V < 1 checked on the decimal value (the record keeps V) | a4v/thr_lit_rounds_to_one | a4v/thr_lit_rounds_to_one: UNKNOWN -> VERIFIED-UNDER |
| ev_rebound_off | 3: a body that rebinds an argument admitted | a4v/arg_rebound_after_q, a4v/arg_rebound_before_switch | a4v/arg_rebound_after_q: UNKNOWN -> VERIFIED-UNDER; a4v/arg_rebound_before_switch: UNKNOWN -> VERIFIED-UNDER |
| ev_opassign_off | N4 (amendment 20261211T134848Z): the op-assignment scan of a name-bound threshold off | a4v/thr_name_opassign_series | a4v/thr_name_opassign_series: UNKNOWN -> UNKNOWN |

Survivors: none.
Killed by a crash, not a toy check: none.

## The allowlist round (mutate_a4l.py --out)

7 of 7 mutants killed by the 99 toys of the sets a4, a4n, a4v, a4l, a4s; crash kills 0.

| mutant | breaks | killed by | verdict changes |
|---|---|---|---|
| al_lead_open | 2(c)/(e): a Lead right side admitted unread (main's behaviour) | a4l/closure_rebinds_local, a4l/closure_ref_counter, a4l/let_rebinds_local, a4l/mutating_call_local_array, a4l/nested_function_rebinds_arg | a4l/closure_rebinds_local: UNKNOWN -> VERIFIED-UNDER; a4l/closure_ref_counter: UNKNOWN -> VERIFIED-UNDER; a4l/let_rebinds_local: UNKNOWN -> VERIFIED-UNDER; a4l/mutating_call_local_array: UNKNOWN -> VERIFIED-UNDER; a4l/nested_function_rebinds_arg: UNKNOWN -> VERIFIED-UNDER |
| al_series_off | 2: the series side not walked | a4/lnmean_series_loop, a4l/series_side_ref, a4n/thr_name_inner_function, a4v/thr_name_global_decl | a4/lnmean_series_loop: UNKNOWN -> VERIFIED-UNDER; a4l/series_side_ref: UNKNOWN -> VERIFIED-UNDER; a4n/thr_name_inner_function: UNKNOWN -> VERIFIED-UNDER; a4v/thr_name_global_decl: UNKNOWN -> VERIFIED-UNDER |
| al_calls_open | 2(f): a call of any name admitted (its arguments not looked at) | a4l/closure_ref_counter, a4l/series_side_ref | a4l/closure_ref_counter: UNKNOWN -> UNKNOWN; a4l/series_side_ref: UNKNOWN -> UNKNOWN |
| al_ssa_off | 2(d): a second assignment of a name admitted | a4l/local_rebound_log_side | a4l/local_rebound_log_side: UNKNOWN -> VERIFIED-UNDER |
| al_rettype_off | 2(a): a return-type annotation admitted | a4l/rettype_int | a4l/rettype_int: UNKNOWN -> VERIFIED-UNDER |
| al_abs_unjudged | 2(f): the package's abs not judged | a4l/package_abs | a4l/package_abs: UNKNOWN -> VERIFIED-UNDER |
| al_defmacro_open | 2(a): any macro on the definition admitted | a4s/package_macro_on_definition | a4s/package_macro_on_definition: UNKNOWN -> VERIFIED-UNDER |

Survivors: none.
Killed by a crash, not a toy check: none.

## Equivalents table

| site | mutant | why no input separates it |
|---|---|---|
| (none) | | every survivor of the allowlist amendment is killed by a toy check (entry part 3) |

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
