# A4 amendment mutation round (body allowlist; entry 20261211T201116Z part 6(d))

6 of 7 mutants killed by the 93 toys of the sets a4, a4n, a4v, a4l (killed: some toy's checks or counted verdict differ from the unmutated module's, or the run crashes). Survivors are gaps of the toy set, reported; no toy was added after this run.

Reporting rule (VERIFIED-UNDER, entry 20261211T134848Z part 5): hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error bound would be its own amendment).

| mutant | breaks | killed by | verdict changes |
|---|---|---|---|
| al_lead_open | 2(c)/(e): a Lead right side admitted unread (main's behaviour) | a4l/closure_rebinds_local, a4l/closure_ref_counter, a4l/let_rebinds_local, a4l/mutating_call_local_array, a4l/nested_function_rebinds_arg | a4l/closure_rebinds_local: UNKNOWN -> VERIFIED-UNDER; a4l/closure_ref_counter: UNKNOWN -> VERIFIED-UNDER; a4l/let_rebinds_local: UNKNOWN -> VERIFIED-UNDER; a4l/mutating_call_local_array: UNKNOWN -> VERIFIED-UNDER; a4l/nested_function_rebinds_arg: UNKNOWN -> VERIFIED-UNDER |
| al_series_off | 2: the series side not walked | a4/lnmean_series_loop, a4l/series_side_ref, a4n/thr_name_inner_function, a4v/thr_name_global_decl | a4/lnmean_series_loop: UNKNOWN -> VERIFIED-UNDER; a4l/series_side_ref: UNKNOWN -> VERIFIED-UNDER; a4n/thr_name_inner_function: UNKNOWN -> VERIFIED-UNDER; a4v/thr_name_global_decl: UNKNOWN -> VERIFIED-UNDER |
| al_calls_open | 2(f): a call of any name admitted (its arguments not looked at) | a4l/closure_ref_counter, a4l/series_side_ref | a4l/closure_ref_counter: UNKNOWN -> UNKNOWN; a4l/series_side_ref: UNKNOWN -> UNKNOWN |
| al_ssa_off | 2(d): a second assignment of a name admitted | a4l/local_rebound_log_side | a4l/local_rebound_log_side: UNKNOWN -> VERIFIED-UNDER |
| al_rettype_off | 2(a): a return-type annotation admitted | a4l/rettype_int | a4l/rettype_int: UNKNOWN -> VERIFIED-UNDER |
| al_abs_unjudged | 2(f): the package's abs not judged | a4l/package_abs | a4l/package_abs: UNKNOWN -> VERIFIED-UNDER |
| al_defmacro_open | 2(a): any macro on the definition admitted | SURVIVES |  |

Survivors:
- al_defmacro_open: no toy puts a macro other than @inline on a helper definition (expected survivor, entry part 6(d))
