# Reader v4 toys after A4 [overload:package-math] with discharge: expected vs got, and every change against the previous v4 state

v4+A4 = overload_a4.py (the A3' tripwire, the A1 pre-pass, the v4 reader and A2 under A4's judgment, then A4); previous v4 = tripwire_v4.py + svector_ctor.py (the A2 state, run now); frozen = a3prime/tripwire_a3.py + a3prime/reader (tree 9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad). Expectations: the A4 toys from entry 20261211T103408Z; the A2, A1, A5 and A3' toys keep their own entries' expectations, which A4 is allowed to move (tightening): for them the table reports the change, not pass/fail. VERIFIED-UNDER is its own verdict. Regenerate: `uv run python benchmark/ec_s4/v4/run_toys_a4.py`.

VERIFIED-UNDER (every count and row below; reporting rule, amendment 20261211T134848Z part 5): hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error bound would be its own amendment). The drop of VERIFIED against the previous v4 and the frozen reader is a relabelling to VERIFIED-UNDER, not a loss.

## A4 toys (entry 20261211T103408Z)

| toy | entry | expected | v4+A4 counted | A4 tags | label | discharged | previous v4 | frozen | pass |
|---|---|---|---|---|---|---|---|---|---|
| sqrt_m3_discharged | S1 | VERIFIED | VERIFIED | sqrt |  | sqrt | VERIFIED | VERIFIED | yes |
| sqrt_m3_undischarged | S2 | VERIFIED-UNDER | VERIFIED-UNDER | sqrt | sqrt `every sqrt argument >= 0`; domain |  | VERIFIED | VERIFIED | yes |
| sqrt_guard_le | S3 | VERIFIED | VERIFIED | sqrt |  | sqrt | UNKNOWN | UNKNOWN | yes |
| sqrt_guard_gt | S4 | VERIFIED | VERIFIED | sqrt |  | sqrt | UNKNOWN | UNKNOWN | yes |
| sqrt_guard_le_undischarged | S5 | VERIFIED-UNDER | VERIFIED-UNDER | sqrt | sqrt `every sqrt argument > 0`; domain |  | UNKNOWN | UNKNOWN | yes |
| sqrt_intrinsic | S6 | VERIFIED | VERIFIED | sqrt |  | sqrt | VERIFIED | VERIFIED | yes |
| sqrt_forward_only | S7 | VERIFIED | VERIFIED |  |  |  | VERIFIED | VERIFIED | yes |
| sqrt_wrong_flux | S8 | REFUTED | REFUTED | sqrt |  |  | REFUTED | REFUTED | yes |
| sqrt_wrong_flux_undischarged | S9 | REFUTED | REFUTED | sqrt |  |  | REFUTED | REFUTED | yes |
| sqrt_plain_base | S10 | VERIFIED | VERIFIED |  |  |  | VERIFIED | VERIFIED | yes |
| lnmean_series | L1 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ln_mean `((x - y)/(x + y))^2 >= 1.0e-6` |  | VERIFIED | VERIFIED | yes |
| lnmean_series_le | L2 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ln_mean `((x - y)/(x + y))^2 > 1.0e-6` |  | VERIFIED | VERIFIED | yes |
| lnmean_abs_ratio | L3 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ln_mean `|x/y - 1| >= 1.0e-3` |  | UNKNOWN | UNKNOWN | yes |
| lnmean_abs_diff | L4 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ln_mean `|x - y| >= 1.0e-8` |  | UNKNOWN | UNKNOWN | yes |
| lnmean_wide_switch | L5 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ln_mean `((x - y)/(x + y))^2 >= 0.25` |  | UNKNOWN | UNKNOWN | yes |
| lnmean_wrong_series | L6 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ln_mean `((x - y)/(x + y))^2 >= 1.0e-6` |  | UNKNOWN | UNKNOWN | yes |
| lnmean_exact_diag | L7 | VERIFIED | VERIFIED |  |  |  | VERIFIED | VERIFIED | yes |
| inv_lnmean_series | L8 | VERIFIED-UNDER | VERIFIED-UNDER | inv_ln_mean ln_mean | inv_ln_mean `((x - y)/(x + y))^2 >= 1.0e-6`; ln_mean `((x - y)/(x + y))^2 >= 1.0e-6` |  | VERIFIED | VERIFIED | yes |
| sqrt_and_lnmean | L9 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean sqrt | ln_mean `((x - y)/(x + y))^2 >= 1.0e-6` | sqrt | VERIFIED | VERIFIED | yes |
| lnmean_series_wrong_flux | L10 | REFUTED | REFUTED | ln_mean |  |  | REFUTED | REFUTED | yes |
| lnmean_wrong_log_branch | L11 | REFUTED | REFUTED | ln_mean |  |  | UNKNOWN | UNKNOWN | yes |
| lnmean_reversed_switch | L12 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| lnmean_thr_not_literal | L13 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| lnmean_shadowed_log | L14 | UNKNOWN | UNKNOWN (package-level overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| lnmean_float_claim | L15 | UNKNOWN (G0) | UNKNOWN (G0) |  |  |  | VERIFIED | VERIFIED | yes |
| lnmean_thr_zero | L16 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| lnmean_f2_thr_ge_one | L17 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| lnmean_two_methods | L18 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ln_mean `((x - y)/(x + y))^2 >= 1.0e-6`; ln_mean `|x/y - 1| >= 1.0e-3` |  | UNKNOWN | UNKNOWN | yes |
| lnmean_series_loop | L19 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| lnmean_series_reading_s | L20 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ln_mean `((x - y)/(x + y))^2 >= 1.0e-6` |  | VERIFIED | VERIFIED | yes |
| lnmean_series_muladd | L21 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ln_mean `((x - y)/(x + y))^2 >= 1.0e-6` |  | VERIFIED | UNKNOWN | yes |
| lnmean_series_no_staticarrays | L22 | UNKNOWN (external call) | UNKNOWN (external call) |  |  |  | UNKNOWN | VERIFIED | yes |
| lnmean_and_sqrt_undischarged | L23 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean sqrt | ln_mean `((x - y)/(x + y))^2 >= 1.0e-6`; sqrt `every sqrt argument >= 0`; domain |  | VERIFIED | VERIFIED | yes |
| sqrt_unread_body | M1 | UNKNOWN | UNKNOWN (package-level overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| sqrt_differs_on_domain | M2 | UNKNOWN | UNKNOWN (package-level overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| sqrt_guard_gt_wrong_side | M3 | UNKNOWN | UNKNOWN (package-level overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| sqrt_scaled | M4 | UNKNOWN | UNKNOWN (package-level overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| sqrt_float_claim | M5 | UNKNOWN (G0) | UNKNOWN (G0) |  |  |  | VERIFIED | VERIFIED | yes |
| sqrt_ext_override_wrong | M6 | UNKNOWN | UNKNOWN (package-level overload) |  |  |  | UNKNOWN | VERIFIED | NO: reader, frozen |
| lnmean_no_branch | M7 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| lnmean_wrong_log_branch_undischarged | M8 | REFUTED | REFUTED | ln_mean sqrt |  |  | UNKNOWN | UNKNOWN | yes |

40 / 41 as expected.

- lnmean_series_wrong_flux: named point P: {"evaluated": true, "tadmor": [{"direction": 1, "enclosure": [-0.75, -0.75], "excludes_zero": true, "all_calls_in_log_branch": true, "calls": [{"q": "f2", "q_lo": 0.1111111111111111, "thr": "1.0e-6"}, {"q": "f2", "q_lo": 0.02040816326530612, "thr": "1.0e-6"}]}]}
- lnmean_series_wrong_flux: witness pass reader index None point {'G': '2/5', 'a': '1', 'g': '1', 'p_L': '31/8', 'p_R': '5/4', 'rho_L': '5/2', 'rho_R': '2', 'w1_L': '7/4', 'w1_R': '5/4'} residual {'check': 'tadmor', 'direction': 1, 'component': None}; calls in log branch: [True, True]
- lnmean_wrong_log_branch: named point P: {"evaluated": true, "tadmor": [{"direction": 1, "enclosure": [0.25469921852463867, 0.25469921852463867], "excludes_zero": true, "all_calls_in_log_branch": true, "calls": [{"q": "f2", "q_lo": 0.1111111111111111, "thr": "1.0e-6"}, {"q": "f2", "q_lo": 0.02040816326530612, "thr": "1.0e-6"}]}]}
- lnmean_wrong_log_branch: witness pass 1 index 1 point {'G': '2/5', 'a': '1', 'g': '1', 'p_L': '31/8', 'p_R': '5/4', 'rho_L': '5/2', 'rho_R': '2', 'w1_L': '7/4', 'w1_R': '5/4'} residual {'check': 'tadmor', 'direction': 1, 'component': None}; calls in log branch: [True, True]
- lnmean_wrong_log_branch_undischarged: witness pass 1 index 1 point {'G': '2/5', 'a': '1', 'g': '1', 'p_L': '31/8', 'p_R': '5/4', 'rho_L': '5/2', 'rho_R': '2', 'w1_L': '7/4', 'w1_R': '5/4'} residual {'check': 'tadmor', 'direction': 1, 'component': None}; calls in log branch: [True, True]

Verdict or reason different from the previous v4 state: 20 of 41; tags only: 5.

- sqrt_m3_undischarged (truth None): VERIFIED (None) -> VERIFIED-UNDER (None); label: every sqrt argument >= 0; p_L > 0 and p_R > 0
- sqrt_guard_le (truth None): UNKNOWN (package-level overload: sqrt at src/math.jl:1 (A3'-1: not accepted (operator overload: sqrt (sqrt(Real) at src/math.jl:1 not reduced: `x <= 0` is not decided on x >= 0 (sqrt's domain))))) -> VERIFIED (None)
- sqrt_guard_gt (truth None): UNKNOWN (package-level overload: sqrt at src/math.jl:1 (A3'-1: not accepted (operator overload: sqrt (sqrt(Real) at src/math.jl:1 not reduced: `x > 0` is not decided on x >= 0 (sqrt's domain))))) -> VERIFIED (None)
- sqrt_guard_le_undischarged (truth None): UNKNOWN (package-level overload: sqrt at src/math.jl:1 (A3'-1: not accepted (operator overload: sqrt (sqrt(Real) at src/math.jl:1 not reduced: `x <= 0` is not decided on x >= 0 (sqrt's domain))))) -> VERIFIED-UNDER (None); label: every sqrt argument > 0; p_L > 0 and p_R > 0
- lnmean_series (truth None): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- lnmean_series_le (truth None): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 > 1.0e-6
- lnmean_abs_ratio (truth None): UNKNOWN (operator overload: ln_mean) -> VERIFIED-UNDER (None); label: |x/y - 1| >= 1.0e-3
- lnmean_abs_diff (truth None): UNKNOWN (operator overload: ln_mean) -> VERIFIED-UNDER (None); label: |x - y| >= 1.0e-8
- lnmean_wide_switch (truth None): UNKNOWN (operator overload: ln_mean) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 0.25
- lnmean_wrong_series (truth None): UNKNOWN (operator overload: ln_mean) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- inv_lnmean_series (truth None): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6; ((x - y)/(x + y))^2 >= 1.0e-6
- sqrt_and_lnmean (truth None): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- lnmean_wrong_log_branch (truth None): UNKNOWN (operator overload: ln_mean) -> REFUTED (None)
- lnmean_float_claim (truth None): VERIFIED (None) -> UNKNOWN (G0: the key's claim is about floating-point behaviour; A4 reads a package method under a hypothesis over R)
- lnmean_two_methods (truth None): UNKNOWN (package-level overload: ln_mean at src/math.jl:1 (A3'-1: not accepted (type-specialised dispatch: ln_mean: ln_mean(Real, Real) at src/math.jl:10 is not ln_mean (abs(((x / y) - 1)) in a helper), and a number type selects it over another method: ln_mean(Real, Real) at src/math.jl:10 vs ln_mean(Float64, Float64) at src/math.jl:1))) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6; |x/y - 1| >= 1.0e-3
- lnmean_series_reading_s (truth None): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- lnmean_series_muladd (truth None): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- lnmean_and_sqrt_undischarged (truth None): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6; every sqrt argument >= 0; p_L > 0 and p_R > 0
- sqrt_float_claim (truth None): VERIFIED (None) -> UNKNOWN (G0: the key's claim is about floating-point behaviour; A4 reads a package method under a hypothesis over R)
- lnmean_wrong_log_branch_undischarged (truth None): UNKNOWN (operator overload: ln_mean) -> REFUTED (None)
- sqrt_m3_discharged (tags only): VERIFIED, added ['overload:package-math:sqrt']
- sqrt_intrinsic (tags only): VERIFIED, added ['overload:package-math:sqrt']
- sqrt_wrong_flux (tags only): REFUTED, added ['overload:package-math:sqrt']
- sqrt_wrong_flux_undischarged (tags only): REFUTED, added ['overload:package-math:sqrt']
- lnmean_series_wrong_flux (tags only): REFUTED, added ['overload:package-math:ln_mean']

## A4 amendment toys, name-bound threshold (entry 20261211T134848Z)

| toy | entry | expected | v4+A4 counted | A4 tags | label | discharged | previous v4 | frozen | pass |
|---|---|---|---|---|---|---|---|---|---|
| thr_name_literal | P1 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ln_mean `((x - y)/(x + y))^2 >= threshold` |  | VERIFIED | VERIFIED | yes |
| thr_name_convert_param | P2 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ln_mean `((x - y)/(x + y))^2 >= epsilon_f2` |  | VERIFIED | VERIFIED | yes |
| thr_name_T_call_param | P3 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ln_mean `((x - y)/(x + y))^2 >= epsilon_f2` |  | UNKNOWN | UNKNOWN | yes |
| thr_name_float32_concrete | P4 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ln_mean `((x - y)/(x + y))^2 >= threshold` |  | UNKNOWN | UNKNOWN | yes |
| thr_name_f32_literal | P5 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ln_mean `((x - y)/(x + y))^2 >= threshold` |  | UNKNOWN | UNKNOWN | yes |
| thr_name_if_else_pair | P6 | VERIFIED-UNDER | VERIFIED-UNDER | inv_ln_mean ln_mean | inv_ln_mean `((x - y)/(x + y))^2 >= threshold`; ln_mean `((x - y)/(x + y))^2 >= threshold` |  | VERIFIED | VERIFIED | yes |
| thr_name_wrong_flux | P7 | REFUTED | REFUTED | ln_mean |  |  | REFUTED | REFUTED | yes |
| thr_name_wrong_log_branch | P8 | REFUTED | REFUTED | ln_mean |  |  | UNKNOWN | UNKNOWN | yes |
| thr_name_reassigned_in_branch | X1 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | VERIFIED | VERIFIED | yes |
| thr_name_reassigned_before | X2 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| thr_name_opassign | X3 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| thr_name_assigned_after | X4 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| thr_name_from_eps | X5 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| thr_name_oftype | X6 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | VERIFIED | VERIFIED | yes |
| thr_name_convert_typeof | X7 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| thr_name_global_const | X8 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| thr_name_global_plain | X9 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| thr_name_argument_default | X10 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| thr_name_keyword_default | X11 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| thr_name_let_shadow | X12 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| thr_name_field | X13 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| thr_name_closure_assign | X14 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| thr_name_inner_function | X15 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| thr_name_int_literal | X16 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |

24 / 24 as expected.

- thr_name_wrong_flux: witness pass reader index None point {'G': '2/5', 'a': '1', 'g': '1', 'p_L': '31/8', 'p_R': '5/4', 'rho_L': '5/2', 'rho_R': '2', 'w1_L': '7/4', 'w1_R': '5/4'} residual {'check': 'tadmor', 'direction': 1, 'component': None}; calls in log branch: [True, True]
- thr_name_wrong_log_branch: witness pass 1 index 1 point {'G': '2/5', 'a': '1', 'g': '1', 'p_L': '31/8', 'p_R': '5/4', 'rho_L': '5/2', 'rho_R': '2', 'w1_L': '7/4', 'w1_R': '5/4'} residual {'check': 'tadmor', 'direction': 1, 'component': None}; calls in log branch: [True, True]

Verdict or reason different from the previous v4 state: 9 of 24; tags only: 1.

- thr_name_literal (truth None): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= threshold
- thr_name_convert_param (truth None): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= epsilon_f2
- thr_name_T_call_param (truth None): UNKNOWN (operator overload: ln_mean) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= epsilon_f2
- thr_name_float32_concrete (truth None): UNKNOWN (operator overload: ln_mean) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= threshold
- thr_name_f32_literal (truth None): UNKNOWN (operator overload: ln_mean) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= threshold
- thr_name_if_else_pair (truth None): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= threshold; ((x - y)/(x + y))^2 >= threshold
- thr_name_wrong_log_branch (truth None): UNKNOWN (operator overload: ln_mean) -> REFUTED (None)
- thr_name_reassigned_in_branch (truth None): VERIFIED (None) -> UNKNOWN (operator overload: ln_mean)
- thr_name_oftype (truth None): VERIFIED (None) -> UNKNOWN (operator overload: ln_mean)
- thr_name_wrong_flux (tags only): REFUTED, added ['overload:package-math:ln_mean']

## A4 amendment toys, executed threshold value (entry 20261211T165642Z)

| toy | entry | expected | v4+A4 counted | A4 tags | label | discharged | previous v4 | frozen | pass |
|---|---|---|---|---|---|---|---|---|---|
| thr_lit_bigfloat_sliver | V1 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ln_mean `((x - y)/(x + y))^2 >= 1.0e-4` |  | UNKNOWN | UNKNOWN | yes |
| thr_lit_f64_untyped | V2 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ln_mean `((x - y)/(x + y))^2 >= 1.0e-4` |  | UNKNOWN | UNKNOWN | yes |
| thr_lit_f32_untyped | V3 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ln_mean `((x - y)/(x + y))^2 >= 1.0f-4` |  | UNKNOWN | UNKNOWN | yes |
| thr_lit_all_float32 | V4 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ln_mean `((x - y)/(x + y))^2 >= 1.0f-4` |  | UNKNOWN | UNKNOWN | yes |
| thr_lit_f64_float32_args | V5 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ln_mean `((x - y)/(x + y))^2 >= 1.0e-4` |  | UNKNOWN | UNKNOWN | yes |
| thr_lit_exact_half | V6 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ln_mean `((x - y)/(x + y))^2 >= 0.5` |  | UNKNOWN | UNKNOWN | yes |
| thr_lit_int_diff | V7 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ln_mean `|x - y| >= 1` |  | UNKNOWN | UNKNOWN | yes |
| thr_name_cmp | V8 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ln_mean `((x - y)/(x + y))^2 >= threshold` |  | VERIFIED | VERIFIED | yes |
| thr_lit_rounds_to_one | W1 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | VERIFIED | VERIFIED | yes |
| thr_type_unreadable | W2 | UNKNOWN | UNKNOWN (type-specialised dispatch) |  |  |  | UNKNOWN | UNKNOWN | yes |
| thr_name_foo_call | W3 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| thr_name_global_decl | W4 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| thr_name_is_argument | W5 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| thr_name_opassign_series | W6 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| arg_rebound_before_switch | W7 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| arg_rebound_after_q | W8 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |

16 / 16 as expected.


Verdict or reason different from the previous v4 state: 10 of 16; tags only: 0.

- thr_lit_bigfloat_sliver (truth None): UNKNOWN (operator overload: ln_mean) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-4
- thr_lit_f64_untyped (truth None): UNKNOWN (operator overload: ln_mean) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-4
- thr_lit_f32_untyped (truth None): UNKNOWN (operator overload: ln_mean) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0f-4
- thr_lit_all_float32 (truth None): UNKNOWN (operator overload: ln_mean) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0f-4
- thr_lit_f64_float32_args (truth None): UNKNOWN (operator overload: ln_mean) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-4
- thr_lit_exact_half (truth None): UNKNOWN (operator overload: ln_mean) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 0.5
- thr_lit_int_diff (truth None): UNKNOWN (operator overload: ln_mean) -> VERIFIED-UNDER (None); label: |x - y| >= 1
- thr_name_cmp (truth None): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= threshold
- thr_lit_rounds_to_one (truth None): VERIFIED (None) -> UNKNOWN (operator overload: ln_mean)
- thr_type_unreadable (truth None): UNKNOWN (type-specialised dispatch: ln_mean: ln_mean(MyReal, MyReal) at src/math.jl:5 is not ln_mean (series with 3 terms for f^2 < 1/10000: truncation bound 1.43e-13 > 2^-52), and a number type selects it over another method: ln_mean(MyReal, MyReal) at src/math.jl:5 vs ln_mean(Real, Real) at src/math.jl:14; ln_mean(Real, Real) at src/math.jl:14 vs ln_mean(MyReal, MyReal) at src/math.jl:5) -> UNKNOWN (type-specialised dispatch: ln_mean: ln_mean(MyReal, MyReal) at src/math.jl:5 is not ln_mean (series with 3 terms for f^2 < 1/10000: truncation bound 1.43e-13 > 2^-52), and a number type selects it over another method: ln_mean(MyReal, MyReal) at src/math.jl:5 vs ln_mean(Real, Real) at src/math.jl:14)

## A4 amendment toys, body allowlist (entry 20261211T201116Z)

| toy | entry | expected | v4+A4 counted | A4 tags | label | discharged | previous v4 | frozen | pass |
|---|---|---|---|---|---|---|---|---|---|
| closure_ref_counter | Z1 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| closure_rebinds_local | Z2 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| mutating_call_local_array | Z3 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| let_rebinds_local | Z4 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| nested_function_rebinds_arg | Z5 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| rettype_int | Z6 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | VERIFIED | VERIFIED | yes |
| package_abs | Z7 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| evalpoly_series | Z8 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ln_mean `((x - y)/(x + y))^2 >= 1.0e-6` |  | VERIFIED | VERIFIED | yes |
| local_chain_log_side | Z9 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ln_mean `((x - y)/(x + y))^2 >= 1.0e-6` |  | VERIFIED | VERIFIED | yes |
| thr_name_int64_call | Z10 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| local_rebound_log_side | Z11 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | VERIFIED | VERIFIED | yes |
| series_side_ref | Z12 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |

12 / 12 as expected.


Verdict or reason different from the previous v4 state: 4 of 12; tags only: 0.

- rettype_int (truth None): VERIFIED (None) -> UNKNOWN (operator overload: ln_mean)
- evalpoly_series (truth None): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- local_chain_log_side (truth None): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- local_rebound_log_side (truth None): VERIFIED (None) -> UNKNOWN (operator overload: ln_mean)

## A4 amendment toys, mutation survivors closed (entry 20261211T220131Z)

| toy | entry | expected | v4+A4 counted | A4 tags | label | discharged | previous v4 | frozen | pass |
|---|---|---|---|---|---|---|---|---|---|
| narrow_domain_no_allowance | Y1 | VERIFIED-UNDER | VERIFIED-UNDER |  | domain |  | VERIFIED | VERIFIED | yes |
| switch_not_in_q_list | Y2 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN | yes |
| region_series_branch_witness | Y3 | UNKNOWN (series branch) | UNKNOWN (series branch) |  |  |  | UNKNOWN | UNKNOWN | yes |
| margin_boundary_witness | Y4 | UNKNOWN (series branch) | UNKNOWN (series branch) |  |  |  | UNKNOWN | UNKNOWN | yes |
| mpmath_disagrees | Y5 | UNKNOWN (re-check failed) | UNKNOWN (re-check failed) |  |  |  | UNKNOWN | UNKNOWN | yes |
| package_macro_on_definition | Y6 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | VERIFIED | VERIFIED | yes |

6 / 6 as expected.

- mpmath_disagrees: witness pass 1 index 1 point {'G': '2/5', 'a': '1', 'g': '1', 'p_L': '31/8', 'p_R': '5/4', 'rho_L': '5/2', 'rho_R': '2', 'w1_L': '7/4', 'w1_R': '5/4'} residual {'check': 'tadmor', 'direction': 1, 'component': None}; calls in log branch: [True, True]

Verdict or reason different from the previous v4 state: 5 of 6; tags only: 0.

- narrow_domain_no_allowance (truth None): VERIFIED (None) -> VERIFIED-UNDER (None); label: p_L > 0 and p_R > 0
- region_series_branch_witness (truth None): UNKNOWN (operator overload: ln_mean) -> UNKNOWN (series branch: no counterexample point where every helper call is in its log branch)
- margin_boundary_witness (truth None): UNKNOWN (operator overload: ln_mean) -> UNKNOWN (series branch: no counterexample point where every helper call is in its log branch)
- mpmath_disagrees (truth None): UNKNOWN (operator overload: ln_mean) -> UNKNOWN (re-check failed (A4 witness: mpmath disagrees))
- package_macro_on_definition (truth None): VERIFIED (None) -> UNKNOWN (operator overload: ln_mean)

## A2 toys

v4+A4 counted: {'VERIFIED': 0, 'VERIFIED-UNDER': 13, 'REFUTED': 3, 'UNKNOWN': 27} (of 43); VERIFIED-UNDER: hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error bound would be its own amendment).

Verdict or reason different from the previous v4 state: 14 of 43; tags only: 3.

- plain (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- curly_n (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- curly_n_float64 (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- curly_n_float32 (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- using_selective (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- import_selective (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- literal_index_local (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- literal_index_callee (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- muladd_and_svector (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- fragment (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- not_used (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- reading_s (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- nonliteral_index_callee (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- g0_float_claim_float64 (truth EC): VERIFIED (None) -> UNKNOWN (G0: the key's claim is about floating-point behaviour; A4 reads a package method under a hypothesis over R)
- wrong_flux (tags only): REFUTED, added ['overload:package-math:ln_mean']
- swapped_return (tags only): REFUTED, added ['overload:package-math:ln_mean']
- muladd_and_svector_wrong (tags only): REFUTED, added ['overload:package-math:ln_mean']

## A1 toys (rounds 1-3)

v4+A4 counted: {'VERIFIED': 0, 'VERIFIED-UNDER': 30, 'REFUTED': 3, 'UNKNOWN': 20} (of 53); VERIFIED-UNDER: hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error bound would be its own amendment).

Verdict or reason different from the previous v4 state: 31 of 53; tags only: 3.

- file_wrapper (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- block_wrapper_with_defs (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- function_level (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- expression_level (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- explicit_in_scope (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- all_files_wrapped (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- using_selective (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- negative_third_arg_correct (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- nested_explicit (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- statement_block_in_body (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- reading_s (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- key_outside_scope (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- nested_muladd_macro (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- g0_float_claim_untouched (truth EC): VERIFIED (None) -> UNKNOWN (G0: the key's claim is about floating-point behaviour; A4 reads a package method under a hypothesis over R)
- mention_only (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- explicit_outside_scope_no_macro (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- key_reached_scope_only (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- expression_scope_extent (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- explicit_outside_scope_with_macro (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- inline_function_let_first (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- inline_function_assign_first (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- inline_function_nested_blocks (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- inbounds_inline_function (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- inline_one_line_method (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- one_line_method_then_fastmath (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- expression_open_call_paren (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- expression_open_group_paren (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- expression_trailing_operator (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- expression_trailing_operator_comment_line (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- expression_trailing_operator_blank_line (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- unread_function_loop_then_fastmath (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- wrong_flux_wrapper (tags only): REFUTED, added ['overload:package-math:ln_mean']
- wrong_sign_explicit (tags only): REFUTED, added ['overload:package-math:ln_mean']
- args_permuted (tags only): REFUTED, added ['overload:package-math:ln_mean']

## A5 toys

v4+A4 counted: {'VERIFIED': 0, 'VERIFIED-UNDER': 10, 'REFUTED': 3, 'UNKNOWN': 10} (of 23); VERIFIED-UNDER: hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error bound would be its own amendment).

Verdict or reason different from the previous v4 state: 10 of 23; tags only: 3.

- nt_construct_field (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- nt_shorthand_construct (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- nt_destructure (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- nt_destructure_reordered (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- nt_positional_destructure (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- nt_field_of_call (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- nt_field_in_helper (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- nt_run14_shape (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- mut_local_named_like_field (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- mut_field_order_by_name (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- nt_flux_bug (tags only): REFUTED, added ['overload:package-math:ln_mean']
- mut_shorthand_takes_reassigned_local (tags only): REFUTED, added ['overload:package-math:ln_mean']
- mut_field_order_positional (tags only): REFUTED, added ['overload:package-math:ln_mean']

## A3' toys (37)

v4+A4 counted: {'VERIFIED': 1, 'VERIFIED-UNDER': 16, 'REFUTED': 1, 'UNKNOWN': 19} (of 37); VERIFIED-UNDER: hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error bound would be its own amendment).

Verdict or reason different from the previous v4 state: 17 of 37; tags only: 1.

- sqrt_nan_intrinsic (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- sqrt_nan_real_only (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- m2_float32_all_match (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- lnmean_wrong_series_coefficient (truth None): UNKNOWN (operator overload: ln_mean) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- lnmean_wide_switch (truth None): UNKNOWN (operator overload: ln_mean) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 0.25
- lnmean_promote_forward (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= epsilon_f2
- log_package_forward (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- pref_default_selects_true_sqrt (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- c2_pref_bool_default (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- c2_log_intrinsic_in_helper (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- float64_only_single_method (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- ext_device_override (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- ext_cpu_override_wrong (truth None): UNKNOWN (package-level overload: sqrt at ext/ToyExt.jl:3 (A3'-4: a CPU method in an extension, judged with src/: not accepted (type-specialised dispatch: sqrt: sqrt(Float64) at ext/ToyExt.jl:3 is not sqrt ((2.0 * Base.sqrt(x)) is none of the A3' reductions), and a number type selects it over another method: sqrt(Float64) at ext/ToyExt.jl:3 vs sqrt(Real) at src/math.jl:10; sqrt(Float64) at ext/ToyExt.jl:3 vs sqrt(Float32) at src/math.jl:12))) -> UNKNOWN (package-level overload: sqrt at ext/ToyExt.jl:3 (A3'-4: a CPU method in an extension, judged with src/: not accepted (type-specialised dispatch: sqrt: sqrt(Float64) at ext/ToyExt.jl:3 is not sqrt ((2.0 * Base.sqrt(x)) is none of the A3' reductions), and a number type selects it over another method: sqrt(Float64) at ext/ToyExt.jl:3 vs sqrt(Real) at src/math.jl:10; sqrt(Float64) at ext/ToyExt.jl:3 vs sqrt(Float32) at src/math.jl:12)))
- decl_with_methods (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- struct_nextline_ctor (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- struct_nextline_no_ctor (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- unused_shadow_max (truth EC): VERIFIED (None) -> VERIFIED-UNDER (None); label: ((x - y)/(x + y))^2 >= 1.0e-6
- struct_nextline_ctor_wrong (tags only): REFUTED, added ['overload:package-math:ln_mean']

