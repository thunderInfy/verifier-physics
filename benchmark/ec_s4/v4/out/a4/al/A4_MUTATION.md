# A4 mutation round (overload_a4.py)

16 of 23 mutants killed by the 41 toys of the sets a4 (killed: some toy's checks differ from the unmutated module's, or the run crashes). Survivors are gaps of the toy set, reported; no toy was added after this run.

VERIFIED-UNDER in the changes below (reporting rule, amendment 20261211T134848Z part 5): hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error bound would be its own amendment).

| mutant | breaks | killed by | verdict changes |
|---|---|---|---|
| series_kept | 4(e): the M5 series acceptance kept (the O(eps^k) preference on) | inv_lnmean_series, lnmean_and_sqrt_undischarged, lnmean_float_claim, lnmean_series, lnmean_series_le, lnmean_series_muladd, lnmean_series_reading_s, lnmean_series_wrong_flux, lnmean_two_methods, sqrt_and_lnmean | inv_lnmean_series: VERIFIED-UNDER -> VERIFIED; lnmean_and_sqrt_undischarged: VERIFIED-UNDER -> VERIFIED-UNDER; lnmean_float_claim: UNKNOWN -> VERIFIED; lnmean_series: VERIFIED-UNDER -> VERIFIED; lnmean_series_le: VERIFIED-UNDER -> VERIFIED; lnmean_series_muladd: VERIFIED-UNDER -> VERIFIED; lnmean_series_reading_s: VERIFIED-UNDER -> VERIFIED; lnmean_series_wrong_flux: REFUTED -> REFUTED; lnmean_two_methods: VERIFIED-UNDER -> VERIFIED-UNDER; sqrt_and_lnmean: VERIFIED-UNDER -> VERIFIED |
| thr_op_ignored | 4(d): `<=` read as `<` (the hypothesis always >= thr) | lnmean_series_le | lnmean_series_le: VERIFIED-UNDER -> VERIFIED-UNDER |
| thr_literal_check_off | 4(b): the literal test of thr dropped (a name read as thr) | SURVIVES |  |
| thr_ge_one_admitted | 4(c): thr >= 1 admitted for Q1 | lnmean_f2_thr_ge_one | lnmean_f2_thr_ge_one: UNKNOWN -> VERIFIED-UNDER |
| thr_zero_admitted | 4(b): thr = 0 admitted | lnmean_thr_zero | lnmean_thr_zero: UNKNOWN -> VERIFIED-UNDER |
| reversed_admitted | 4(d): the reversed-switch refusal dropped | lnmean_reversed_switch | lnmean_reversed_switch: UNKNOWN -> REFUTED |
| wrong_as_exact | 4(d): a wrong log branch treated as exact | lnmean_wrong_log_branch, lnmean_wrong_log_branch_undischarged | lnmean_wrong_log_branch: REFUTED -> VERIFIED-UNDER; lnmean_wrong_log_branch_undischarged: REFUTED -> VERIFIED-UNDER |
| wrong_search_off | 7: a wrong log branch with a VERIFIED reading not sent to the L2 search | lnmean_wrong_log_branch, lnmean_wrong_log_branch_undischarged | lnmean_wrong_log_branch: REFUTED -> VERIFIED-UNDER; lnmean_wrong_log_branch_undischarged: REFUTED -> VERIFIED-UNDER |
| region_check_off | 7: the log-branch region check of the witness dropped | SURVIVES |  |
| margin_off | 7: the 2^-50 margin dropped | SURVIVES |  |
| mpmath_check_off | 7: the mpmath second evaluation ignored | SURVIVES |  |
| q_list_open | 4(c): any switch quantity read as Q1 | SURVIVES |  |
| near_check_off | 4(a): loops etc. on the series side admitted | lnmean_series_loop | lnmean_series_loop: UNKNOWN -> VERIFIED-UNDER |
| hd_dropped | 6: the domain hypothesis H_D dropped | lnmean_and_sqrt_undischarged, sqrt_guard_le_undischarged, sqrt_m3_undischarged | lnmean_and_sqrt_undischarged: VERIFIED-UNDER -> VERIFIED-UNDER; sqrt_guard_le_undischarged: VERIFIED-UNDER -> VERIFIED-UNDER; sqrt_m3_undischarged: VERIFIED-UNDER -> VERIFIED-UNDER |
| discharge_always | 6: every H_S call discharged | lnmean_and_sqrt_undischarged, sqrt_guard_le_undischarged, sqrt_m3_undischarged | lnmean_and_sqrt_undischarged: VERIFIED-UNDER -> VERIFIED-UNDER; sqrt_guard_le_undischarged: VERIFIED-UNDER -> VERIFIED-UNDER; sqrt_m3_undischarged: VERIFIED-UNDER -> VERIFIED-UNDER |
| discharge_never | 6: no H_S call discharged | sqrt_and_lnmean, sqrt_guard_gt, sqrt_guard_le, sqrt_intrinsic, sqrt_m3_discharged | sqrt_and_lnmean: VERIFIED-UNDER -> VERIFIED-UNDER; sqrt_guard_gt: VERIFIED -> VERIFIED-UNDER; sqrt_guard_le: VERIFIED -> VERIFIED-UNDER; sqrt_intrinsic: VERIFIED -> VERIFIED-UNDER; sqrt_m3_discharged: VERIFIED -> VERIFIED-UNDER |
| narrow_unused | 7: a narrower stated domain alone does not make A4 used | SURVIVES |  |
| gt0_guard_off | 5: the x > 0 guard rule off | sqrt_guard_gt, sqrt_guard_le, sqrt_guard_le_undischarged | sqrt_guard_gt: VERIFIED -> UNKNOWN; sqrt_guard_le: VERIFIED -> UNKNOWN; sqrt_guard_le_undischarged: VERIFIED-UNDER -> UNKNOWN |
| sqrt_hyp_not_recorded | 5: M2/M3 sqrt acceptances carry no H_S | lnmean_and_sqrt_undischarged, sqrt_and_lnmean, sqrt_float_claim, sqrt_intrinsic, sqrt_m3_discharged, sqrt_m3_undischarged, sqrt_wrong_flux, sqrt_wrong_flux_undischarged | lnmean_and_sqrt_undischarged: VERIFIED-UNDER -> VERIFIED-UNDER; sqrt_and_lnmean: VERIFIED-UNDER -> VERIFIED-UNDER; sqrt_float_claim: UNKNOWN -> VERIFIED; sqrt_intrinsic: VERIFIED -> VERIFIED; sqrt_m3_discharged: VERIFIED -> VERIFIED; sqrt_m3_undischarged: VERIFIED-UNDER -> VERIFIED-UNDER; sqrt_wrong_flux: REFUTED -> REFUTED; sqrt_wrong_flux_undischarged: REFUTED -> REFUTED |
| g0_off | 7: G0 not applied | lnmean_float_claim, sqrt_float_claim | lnmean_float_claim: UNKNOWN -> VERIFIED-UNDER; sqrt_float_claim: UNKNOWN -> VERIFIED |
| tags_on_g0_unknown | 7: A4 tags put on a G0 UNKNOWN | lnmean_float_claim, sqrt_float_claim | lnmean_float_claim: UNKNOWN -> UNKNOWN; sqrt_float_claim: UNKNOWN -> UNKNOWN |
| helper_tag_off | 7: no [overload:package-math:<helper>] tag | inv_lnmean_series, lnmean_abs_diff, lnmean_abs_ratio, lnmean_and_sqrt_undischarged, lnmean_series, lnmean_series_le, lnmean_series_muladd, lnmean_series_reading_s, lnmean_series_wrong_flux, lnmean_two_methods, lnmean_wide_switch, lnmean_wrong_log_branch, lnmean_wrong_log_branch_undischarged, lnmean_wrong_series, sqrt_and_lnmean | inv_lnmean_series: VERIFIED-UNDER -> VERIFIED-UNDER; lnmean_abs_diff: VERIFIED-UNDER -> VERIFIED-UNDER; lnmean_abs_ratio: VERIFIED-UNDER -> VERIFIED-UNDER; lnmean_and_sqrt_undischarged: VERIFIED-UNDER -> VERIFIED-UNDER; lnmean_series: VERIFIED-UNDER -> VERIFIED-UNDER; lnmean_series_le: VERIFIED-UNDER -> VERIFIED-UNDER; lnmean_series_muladd: VERIFIED-UNDER -> VERIFIED-UNDER; lnmean_series_reading_s: VERIFIED-UNDER -> VERIFIED-UNDER; lnmean_series_wrong_flux: REFUTED -> REFUTED; lnmean_two_methods: VERIFIED-UNDER -> VERIFIED-UNDER; lnmean_wide_switch: VERIFIED-UNDER -> VERIFIED-UNDER; lnmean_wrong_log_branch: REFUTED -> REFUTED; lnmean_wrong_log_branch_undischarged: REFUTED -> REFUTED; lnmean_wrong_series: VERIFIED-UNDER -> VERIFIED-UNDER; sqrt_and_lnmean: VERIFIED-UNDER -> VERIFIED-UNDER |
| refusal_text_replaced | 4(d): the A3' reason text replaced by A4's on refusal | SURVIVES |  |

Survivors:
- thr_literal_check_off: 
- region_check_off: no toy has a refutation whose first nonzero residual involves a helper call outside its log branch while the reader's witness is not already a Tadmor point in the log branch; the check is exercised only through toys where it passes
- margin_off: no toy has a helper call with q within 2^-50 (relative) of thr at a witness point
- mpmath_check_off: the second evaluation agrees on every toy; no toy makes the interval evaluator wrong
- q_list_open: every toy's switch quantity is in the closed list; no toy switches on another quantity (e.g. (x - y)^2 or |log(x/y)|)
- narrow_unused: every toy with a narrower stated domain also uses a package sqrt or helper; no toy states a narrower domain on a flux with no A4 allowance
- refusal_text_replaced: the mutation round does not rerun the frozen reader, so the toys' 'frozen reason kept' checks are not evaluated here (they are in run_toys_a4.py's main run); no other check reads the reason text of a refusal
