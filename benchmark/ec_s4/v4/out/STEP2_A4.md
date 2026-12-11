# Reader v4 STEP 2 check after A4 [overload:package-math] with discharge, on top of A5, A1 and A2

Bar (plan entry 20261211T022333Z, STEP 2; A4 entry 20261211T103408Z, part 10): false VERIFIED = false VERIFIED-UNDER = false REFUTED = 0 and crash 0 with v4+A4 (benchmark/ec_s4/v4/overload_a4.py; the v4 reader tree 78c16a76ac4f0dfdb98f9e69ad3718a665a7e456 and the frozen tree 9f067313 unchanged) on every existing toy and mutation set and on the A4 toys; every verdict, reason or tag that differs from the previous v4 state (the A2 state: svector_ctor.check_key) is listed. VERIFIED-UNDER is its own column and is never counted as VERIFIED.

| set | cases | VERIFIED | VERIFIED-UNDER | REFUTED | UNKNOWN | false VERIFIED | false VERIFIED-UNDER | false REFUTED | crash | verdict/reason changed vs previous v4 | tags only |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A4 toys (new; truth = expectation) | 41 | 7 | 14 | 5 | 15 | 0 | 0 | 0 | 0 | 20 | 5 |
| A4 amendment toys, name-bound threshold (truth = expectation) | 24 | 0 | 6 | 2 | 16 | 0 | 0 | 0 | 0 | 9 | - |
| A2 toys | 43 | 0 | 13 | 3 | 27 | 0 | 0 (VERIFIED-UNDER on a toy whose truth is not EC: 0, below) | 0 | 0 | 14 | 3 |
| A1 toys (rounds 1-3) | 53 | 0 | 30 | 3 | 20 | 0 | 0 (VERIFIED-UNDER on a toy whose truth is not EC: 0, below) | 0 | 0 | 31 | 3 |
| A5 toys | 23 | 0 | 10 | 3 | 10 | 0 | 0 (VERIFIED-UNDER on a toy whose truth is not EC: 0, below) | 0 | 0 | 10 | 3 |
| A3' toys | 37 | 1 | 16 | 1 | 19 | 0 | 0 (VERIFIED-UNDER on a toy whose truth is not EC: 2, below) | 0 | 0 | 17 | 1 |
| frozen reader's toy files (every flux* key, PRIMARY and S) | 58 | 6 | 4 | 6 | 42 | - | - | - | 0 | 4 | 0 |
| C3 round (counted; reader alone) | 189 | 5 | 61 | 6 | 117 | 0; 0 | 0 (VERIFIED-UNDER on a case whose truth is not 'correct': 13, below) | 0; 0 | 0 | 70 | 3 |
| mutation round 2, batch A | 3326 | 187 | 330 | 1734 | 1075 | 0 | 0 | 0 | 0 | 357 | 2178 A4 tags |
| mutation round 2, batch B | 1975 | 66 | 96 | 1171 | 642 | 0 | 0 | 0 | 0 | 108 | 1239 A4 tags |
| mutation round 2, batch C | 1703 | 0 | 284 | 945 | 474 | 0 | 0 | 0 | 0 | 291 | 1808 A4 tags |

VERIFIED-UNDER (every count in this table and below): hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error bound would be its own amendment).

Reading the VERIFIED column (reporting rule, amendment 20261211T134848Z part 5): v4's VERIFIED count is never to be set beside the v3 (frozen reader) count without the VERIFIED-UNDER column next to it. The drop of VERIFIED against v3 and against the previous v4 is a relabelling to VERIFIED-UNDER (the same reading, now with its hypothesis stated), not a loss. The round-2 REFUTED -> UNKNOWN 'series branch' cases ARE a loss of refutations (no false verdict): 46 in A4's record (batch A 27, batch B 12, batch C 7), 46 after the name-bound threshold amendment (batch A 27, batch B 12, batch C 7).

Truth: A4 toys, their expectations (entry 20261211T103408Z); A2/A1/A5/A3' toys, their own entries' expected verdicts (VERIFIED = EC, REFUTED = not EC; an expected UNKNOWN fixes no truth); C3, CASES.json; round 2, r2_truth labels (under_not_ec = a VERIFIED-UNDER on a not-EC case, counted as false unless explained). Previous v4 = the A2 state run now (toys, C3, frozen toy files) or the frozen rerun (round 2; the A2 step found it equal to the A2 state).

## A4 toys: expected vs got

40 of 41 as expected (table: out/a4/TOYS_A4.md).
- MISS sqrt_ext_override_wrong (M6): expected UNKNOWN, got UNKNOWN (package-level overload: sqrt at ext/ToyExt.jl:5 (A3'-4: a CPU method in an extension, judged with src/: not accepted (type-specialised dispatch: sqrt: sqrt(Float64) at ext/ToyExt.jl:5 is not sqrt ((2 * Base.sqrt(x)) is none of the A3' reductions), and a number type selects it over another method: sqrt(Float64) at ext/ToyExt.jl:5 vs sqrt(Real) at src/math.jl:1))); failed checks: reader, frozen.

| toy | entry | expected | got (counted) | A4 tags | label (undischarged) | discharged | previous v4 | frozen |
|---|---|---|---|---|---|---|---|---|
| sqrt_m3_discharged | S1 | VERIFIED | VERIFIED | sqrt |  | every sqrt argument >= 0 | VERIFIED | VERIFIED |
| sqrt_m3_undischarged | S2 | VERIFIED-UNDER | VERIFIED-UNDER | sqrt | every sqrt argument >= 0; p_L > 0 and p_R > 0 |  | VERIFIED | VERIFIED |
| sqrt_guard_le | S3 | VERIFIED | VERIFIED | sqrt |  | every sqrt argument > 0 | UNKNOWN | UNKNOWN |
| sqrt_guard_gt | S4 | VERIFIED | VERIFIED | sqrt |  | every sqrt argument > 0 | UNKNOWN | UNKNOWN |
| sqrt_guard_le_undischarged | S5 | VERIFIED-UNDER | VERIFIED-UNDER | sqrt | every sqrt argument > 0; p_L > 0 and p_R > 0 |  | UNKNOWN | UNKNOWN |
| sqrt_intrinsic | S6 | VERIFIED | VERIFIED | sqrt |  | every sqrt argument >= 0 | VERIFIED | VERIFIED |
| sqrt_forward_only | S7 | VERIFIED | VERIFIED |  |  |  | VERIFIED | VERIFIED |
| sqrt_wrong_flux | S8 | REFUTED | REFUTED | sqrt |  |  | REFUTED | REFUTED |
| sqrt_wrong_flux_undischarged | S9 | REFUTED | REFUTED | sqrt |  |  | REFUTED | REFUTED |
| sqrt_plain_base | S10 | VERIFIED | VERIFIED |  |  |  | VERIFIED | VERIFIED |
| lnmean_series | L1 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ((x - y)/(x + y))^2 >= 1.0e-6 |  | VERIFIED | VERIFIED |
| lnmean_series_le | L2 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ((x - y)/(x + y))^2 > 1.0e-6 |  | VERIFIED | VERIFIED |
| lnmean_abs_ratio | L3 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | |x/y - 1| >= 1.0e-3 |  | UNKNOWN | UNKNOWN |
| lnmean_abs_diff | L4 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | |x - y| >= 1.0e-8 |  | UNKNOWN | UNKNOWN |
| lnmean_wide_switch | L5 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ((x - y)/(x + y))^2 >= 0.25 |  | UNKNOWN | UNKNOWN |
| lnmean_wrong_series | L6 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ((x - y)/(x + y))^2 >= 1.0e-6 |  | UNKNOWN | UNKNOWN |
| lnmean_exact_diag | L7 | VERIFIED | VERIFIED |  |  |  | VERIFIED | VERIFIED |
| inv_lnmean_series | L8 | VERIFIED-UNDER | VERIFIED-UNDER | inv_ln_mean ln_mean | ((x - y)/(x + y))^2 >= 1.0e-6; ((x - y)/(x + y))^2 >= 1.0e-6 |  | VERIFIED | VERIFIED |
| sqrt_and_lnmean | L9 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean sqrt | ((x - y)/(x + y))^2 >= 1.0e-6 | every sqrt argument >= 0 | VERIFIED | VERIFIED |
| lnmean_series_wrong_flux | L10 | REFUTED | REFUTED | ln_mean |  |  | REFUTED | REFUTED |
| lnmean_wrong_log_branch | L11 | REFUTED | REFUTED | ln_mean |  |  | UNKNOWN | UNKNOWN |
| lnmean_reversed_switch | L12 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN |
| lnmean_thr_not_literal | L13 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN |
| lnmean_shadowed_log | L14 | UNKNOWN | UNKNOWN (package-level overload) |  |  |  | UNKNOWN | UNKNOWN |
| lnmean_float_claim | L15 | UNKNOWN (G0) | UNKNOWN (G0) |  |  |  | VERIFIED | VERIFIED |
| lnmean_thr_zero | L16 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN |
| lnmean_f2_thr_ge_one | L17 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN |
| lnmean_two_methods | L18 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ((x - y)/(x + y))^2 >= 1.0e-6; |x/y - 1| >= 1.0e-3 |  | UNKNOWN | UNKNOWN |
| lnmean_series_loop | L19 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN |
| lnmean_series_reading_s | L20 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ((x - y)/(x + y))^2 >= 1.0e-6 |  | VERIFIED | VERIFIED |
| lnmean_series_muladd | L21 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean | ((x - y)/(x + y))^2 >= 1.0e-6 |  | VERIFIED | UNKNOWN |
| lnmean_series_no_staticarrays | L22 | UNKNOWN (external call) | UNKNOWN (external call) |  |  |  | UNKNOWN | VERIFIED |
| lnmean_and_sqrt_undischarged | L23 | VERIFIED-UNDER | VERIFIED-UNDER | ln_mean sqrt | ((x - y)/(x + y))^2 >= 1.0e-6; every sqrt argument >= 0; p_L > 0 and p_R > 0 |  | VERIFIED | VERIFIED |
| sqrt_unread_body | M1 | UNKNOWN | UNKNOWN (package-level overload) |  |  |  | UNKNOWN | UNKNOWN |
| sqrt_differs_on_domain | M2 | UNKNOWN | UNKNOWN (package-level overload) |  |  |  | UNKNOWN | UNKNOWN |
| sqrt_guard_gt_wrong_side | M3 | UNKNOWN | UNKNOWN (package-level overload) |  |  |  | UNKNOWN | UNKNOWN |
| sqrt_scaled | M4 | UNKNOWN | UNKNOWN (package-level overload) |  |  |  | UNKNOWN | UNKNOWN |
| sqrt_float_claim | M5 | UNKNOWN (G0) | UNKNOWN (G0) |  |  |  | VERIFIED | VERIFIED |
| sqrt_ext_override_wrong | M6 | UNKNOWN | UNKNOWN (package-level overload) |  |  |  | UNKNOWN | VERIFIED |
| lnmean_no_branch | M7 | UNKNOWN | UNKNOWN (operator overload) |  |  |  | UNKNOWN | UNKNOWN |
| lnmean_wrong_log_branch_undischarged | M8 | REFUTED | REFUTED | ln_mean sqrt |  |  | UNKNOWN | UNKNOWN |

The load-bearing pair (team decision): S1 sqrt_m3_discharged and S2 sqrt_m3_undischarged read the same source; S2's label carries the sqrt hypothesis (and H_D), S1's none. Full labels (VERIFIED-UNDER):

- sqrt_m3_undischarged: VERIFIED-UNDER [ctor:SVector, helper:math, overload:package-math, overload:package-math:sqrt]; under: sqrt (src/math.jl sha256 6a186aba952d7326be1b2ae331b89f8717a9f11779ef03f06f48e216cdbc08b3, src/math.jl:1): every sqrt argument >= 0 (the package sqrt equals Base.sqrt there: M3 `x < zero(x)` is false on x >= 0 (sqrt's domain), so the value is the other side: M1 forwards to Base.sqrt(x)) [calls: sqrt((rho_L / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L))))) - ((1/2 * (rho_L * w1_L)) * ((rho_L * w1_L) / rho_L)))))), sqrt((rho_R / (((G + 1) - 1) * (((p_R / G) + (1/2 * (rho_R * (0 + (w1_R * w1_R))))) - ((1/2 * (rho_R * w1_R)) * ((rho_R * w1_R) / rho_R))))))]; p_L > 0 and p_R > 0 (the reading treats p as a positive atom: ln, sqrt, denominators, helper arguments; the key's stated domain does not give it)
- sqrt_guard_le_undischarged: VERIFIED-UNDER [ctor:SVector, helper:math, overload:package-math, overload:package-math:sqrt]; under: sqrt (src/math.jl sha256 67235efb98232ebd236e31317201a07e07030881d8fb74aca31ad99fb85a7147, src/math.jl:1): every sqrt argument > 0 (the package sqrt equals Base.sqrt there: A4 `x <= 0` is false on x > 0: M1 forwards to Base.sqrt(x)) [calls: sqrt((rho_L / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L))))) - ((1/2 * (rho_L * w1_L)) * ((rho_L * w1_L) / rho_L)))))), sqrt((rho_R / (((G + 1) - 1) * (((p_R / G) + (1/2 * (rho_R * (0 + (w1_R * w1_R))))) - ((1/2 * (rho_R * w1_R)) * ((rho_R * w1_R) / rho_R))))))]; p_L > 0 and p_R > 0 (the reading treats p as a positive atom: ln, sqrt, denominators, helper arguments; the key's stated domain does not give it)
- lnmean_series: VERIFIED-UNDER [ctor:SVector, helper:math, overload:package-math, overload:package-math:ln_mean]; under: ln_mean (src/math.jl sha256 344aa1b41ef37862e79d45c2b3da45ab342194820c39ccdd196a33193acb20ce, src/math.jl:1; thr 1.0e-6 at src/math.jl:4): ((x - y)/(x + y))^2 >= 1.0e-6 at every call ln_mean(x, y) of the reading (x, y its two arguments); the series branch (the other side) is UNKNOWN 'series branch' [calls: ln_mean(rho_L, rho_L)  [on the diagonal: series branch, not covered], ln_mean(((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L))))) - ((1/2 * (rho_L * w1_L)) * ((rho_L * w1_L) / rho_L))))), ((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L)))...  [on the diagonal: series branch, not covered], ln_mean(rho_L, rho_R), ln_mean(((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L))))) - ((1/2 * (rho_L * w1_L)) * ((rho_L * w1_L) / rho_L))))), ((1/2 * rho_R) / (((G + 1) - 1) * (((p_R / G) + (1/2 * (rho_R * (0 + (w1_R * w1_R)))..., ln_mean(rho_R, rho_L), ln_mean(((1/2 * rho_R) / (((G + 1) - 1) * (((p_R / G) + (1/2 * (rho_R * (0 + (w1_R * w1_R))))) - ((1/2 * (rho_R * w1_R)) * ((rho_R * w1_R) / rho_R))))), ((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L)))...]; consistency (i) is read at u_ll = u_rr, where a helper call whose two arguments are the same expression of the L and R states is on the diagonal, in its series branch: not covered
- lnmean_series_le: VERIFIED-UNDER [ctor:SVector, helper:math, overload:package-math, overload:package-math:ln_mean]; under: ln_mean (src/math.jl sha256 2637ef789369a8ed775e1e00d4e7c3eb908f53a0c56fd7b266737023b112fdef, src/math.jl:1; thr 1.0e-6 at src/math.jl:4): ((x - y)/(x + y))^2 > 1.0e-6 at every call ln_mean(x, y) of the reading (x, y its two arguments); the series branch (the other side) is UNKNOWN 'series branch' [calls: ln_mean(rho_L, rho_L)  [on the diagonal: series branch, not covered], ln_mean(((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L))))) - ((1/2 * (rho_L * w1_L)) * ((rho_L * w1_L) / rho_L))))), ((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L)))...  [on the diagonal: series branch, not covered], ln_mean(rho_L, rho_R), ln_mean(((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L))))) - ((1/2 * (rho_L * w1_L)) * ((rho_L * w1_L) / rho_L))))), ((1/2 * rho_R) / (((G + 1) - 1) * (((p_R / G) + (1/2 * (rho_R * (0 + (w1_R * w1_R)))..., ln_mean(rho_R, rho_L), ln_mean(((1/2 * rho_R) / (((G + 1) - 1) * (((p_R / G) + (1/2 * (rho_R * (0 + (w1_R * w1_R))))) - ((1/2 * (rho_R * w1_R)) * ((rho_R * w1_R) / rho_R))))), ((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L)))...]; consistency (i) is read at u_ll = u_rr, where a helper call whose two arguments are the same expression of the L and R states is on the diagonal, in its series branch: not covered
- lnmean_abs_ratio: VERIFIED-UNDER [ctor:SVector, helper:math, overload:package-math, overload:package-math:ln_mean]; under: ln_mean (src/math.jl sha256 1d0f462499f03f357b257f7b9fe521c9bf0289edbe94519aa1cf03ea7537a914, src/math.jl:1; thr 1.0e-3 at src/math.jl:2): |x/y - 1| >= 1.0e-3 at every call ln_mean(x, y) of the reading (x, y its two arguments); the series branch (the other side) is UNKNOWN 'series branch' [calls: ln_mean(rho_L, rho_L)  [on the diagonal: series branch, not covered], ln_mean(((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L))))) - ((1/2 * (rho_L * w1_L)) * ((rho_L * w1_L) / rho_L))))), ((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L)))...  [on the diagonal: series branch, not covered], ln_mean(rho_L, rho_R), ln_mean(((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L))))) - ((1/2 * (rho_L * w1_L)) * ((rho_L * w1_L) / rho_L))))), ((1/2 * rho_R) / (((G + 1) - 1) * (((p_R / G) + (1/2 * (rho_R * (0 + (w1_R * w1_R)))..., ln_mean(rho_R, rho_L), ln_mean(((1/2 * rho_R) / (((G + 1) - 1) * (((p_R / G) + (1/2 * (rho_R * (0 + (w1_R * w1_R))))) - ((1/2 * (rho_R * w1_R)) * ((rho_R * w1_R) / rho_R))))), ((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L)))...]; consistency (i) is read at u_ll = u_rr, where a helper call whose two arguments are the same expression of the L and R states is on the diagonal, in its series branch: not covered
- lnmean_abs_diff: VERIFIED-UNDER [ctor:SVector, helper:math, overload:package-math, overload:package-math:ln_mean]; under: ln_mean (src/math.jl sha256 055f691e3b1603a76c9564f44f9d2aea3dd37374fc4b8619c9508af3072c1fad, src/math.jl:1; thr 1.0e-8 at src/math.jl:2): |x - y| >= 1.0e-8 at every call ln_mean(x, y) of the reading (x, y its two arguments); the series branch (the other side) is UNKNOWN 'series branch' [calls: ln_mean(rho_L, rho_L)  [on the diagonal: series branch, not covered], ln_mean(((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L))))) - ((1/2 * (rho_L * w1_L)) * ((rho_L * w1_L) / rho_L))))), ((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L)))...  [on the diagonal: series branch, not covered], ln_mean(rho_L, rho_R), ln_mean(((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L))))) - ((1/2 * (rho_L * w1_L)) * ((rho_L * w1_L) / rho_L))))), ((1/2 * rho_R) / (((G + 1) - 1) * (((p_R / G) + (1/2 * (rho_R * (0 + (w1_R * w1_R)))..., ln_mean(rho_R, rho_L), ln_mean(((1/2 * rho_R) / (((G + 1) - 1) * (((p_R / G) + (1/2 * (rho_R * (0 + (w1_R * w1_R))))) - ((1/2 * (rho_R * w1_R)) * ((rho_R * w1_R) / rho_R))))), ((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L)))...]; consistency (i) is read at u_ll = u_rr, where a helper call whose two arguments are the same expression of the L and R states is on the diagonal, in its series branch: not covered
- lnmean_wide_switch: VERIFIED-UNDER [ctor:SVector, helper:math, overload:package-math, overload:package-math:ln_mean]; under: ln_mean (src/math.jl sha256 f28a4bb7f57d2e5bf2e58f1e551e2d0f7f526c48878fb400a997b4d21782518b, src/math.jl:1; thr 0.25 at src/math.jl:4): ((x - y)/(x + y))^2 >= 0.25 at every call ln_mean(x, y) of the reading (x, y its two arguments); the series branch (the other side) is UNKNOWN 'series branch' [calls: ln_mean(rho_L, rho_L)  [on the diagonal: series branch, not covered], ln_mean(((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L))))) - ((1/2 * (rho_L * w1_L)) * ((rho_L * w1_L) / rho_L))))), ((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L)))...  [on the diagonal: series branch, not covered], ln_mean(rho_L, rho_R), ln_mean(((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L))))) - ((1/2 * (rho_L * w1_L)) * ((rho_L * w1_L) / rho_L))))), ((1/2 * rho_R) / (((G + 1) - 1) * (((p_R / G) + (1/2 * (rho_R * (0 + (w1_R * w1_R)))..., ln_mean(rho_R, rho_L), ln_mean(((1/2 * rho_R) / (((G + 1) - 1) * (((p_R / G) + (1/2 * (rho_R * (0 + (w1_R * w1_R))))) - ((1/2 * (rho_R * w1_R)) * ((rho_R * w1_R) / rho_R))))), ((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L)))...]; consistency (i) is read at u_ll = u_rr, where a helper call whose two arguments are the same expression of the L and R states is on the diagonal, in its series branch: not covered
- lnmean_wrong_series: VERIFIED-UNDER [ctor:SVector, helper:math, overload:package-math, overload:package-math:ln_mean]; under: ln_mean (src/math.jl sha256 b4c0dba74e202db095214e9ddea22bee073fbbeb17772b0bc7207054a5a34e2d, src/math.jl:1; thr 1.0e-6 at src/math.jl:4): ((x - y)/(x + y))^2 >= 1.0e-6 at every call ln_mean(x, y) of the reading (x, y its two arguments); the series branch (the other side) is UNKNOWN 'series branch' [calls: ln_mean(rho_L, rho_L)  [on the diagonal: series branch, not covered], ln_mean(((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L))))) - ((1/2 * (rho_L * w1_L)) * ((rho_L * w1_L) / rho_L))))), ((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L)))...  [on the diagonal: series branch, not covered], ln_mean(rho_L, rho_R), ln_mean(((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L))))) - ((1/2 * (rho_L * w1_L)) * ((rho_L * w1_L) / rho_L))))), ((1/2 * rho_R) / (((G + 1) - 1) * (((p_R / G) + (1/2 * (rho_R * (0 + (w1_R * w1_R)))..., ln_mean(rho_R, rho_L), ln_mean(((1/2 * rho_R) / (((G + 1) - 1) * (((p_R / G) + (1/2 * (rho_R * (0 + (w1_R * w1_R))))) - ((1/2 * (rho_R * w1_R)) * ((rho_R * w1_R) / rho_R))))), ((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L)))...]; consistency (i) is read at u_ll = u_rr, where a helper call whose two arguments are the same expression of the L and R states is on the diagonal, in its series branch: not covered
- inv_lnmean_series: VERIFIED-UNDER [ctor:SVector, helper:math, overload:package-math, overload:package-math:inv_ln_mean, overload:package-math:ln_mean]; under: inv_ln_mean (src/math.jl sha256 0a7cd7a96cbde8030c1f57ea6357f1c25744933ca6663dae75c7a0d4a988fa54, src/math.jl:10; thr 1.0e-6 at src/math.jl:13): ((x - y)/(x + y))^2 >= 1.0e-6 at every call inv_ln_mean(x, y) of the reading (x, y its two arguments); the series branch (the other side) is UNKNOWN 'series branch' [calls: inv_ln_mean(((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L))))) - ((1/2 * (rho_L * w1_L)) * ((rho_L * w1_L) / rho_L))))), ((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_...  [on the diagonal: series branch, not covered], inv_ln_mean(((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L))))) - ((1/2 * (rho_L * w1_L)) * ((rho_L * w1_L) / rho_L))))), ((1/2 * rho_R) / (((G + 1) - 1) * (((p_R / G) + (1/2 * (rho_R * (0 + (w1_R * w1_..., inv_ln_mean(((1/2 * rho_R) / (((G + 1) - 1) * (((p_R / G) + (1/2 * (rho_R * (0 + (w1_R * w1_R))))) - ((1/2 * (rho_R * w1_R)) * ((rho_R * w1_R) / rho_R))))), ((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_...]; ln_mean (src/math.jl sha256 0a7cd7a96cbde8030c1f57ea6357f1c25744933ca6663dae75c7a0d4a988fa54, src/math.jl:1; thr 1.0e-6 at src/math.jl:4): ((x - y)/(x + y))^2 >= 1.0e-6 at every call ln_mean(x, y) of the reading (x, y its two arguments); the series branch (the other side) is UNKNOWN 'series branch' [calls: ln_mean(rho_L, rho_L)  [on the diagonal: series branch, not 
- sqrt_and_lnmean: VERIFIED-UNDER [ctor:SVector, helper:math, overload:package-math, overload:package-math:ln_mean, overload:package-math:sqrt]; under: ln_mean (src/math.jl sha256 69112b82cc5caabd15b1a46b02a48bf9fd66393412204c74b7832c93446b9d94, src/math.jl:2; thr 1.0e-6 at src/math.jl:5): ((x - y)/(x + y))^2 >= 1.0e-6 at every call ln_mean(x, y) of the reading (x, y its two arguments); the series branch (the other side) is UNKNOWN 'series branch' [calls: ln_mean(rho_L, rho_L)  [on the diagonal: series branch, not covered], ln_mean((1/2 * sqrt((rho_L / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L))))) - ((1/2 * (rho_L * w1_L)) * ((rho_L * w1_L) / rho_L))))))^2), (1/2 * sqrt((rho_L / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1...  [on the diagonal: series branch, not covered], ln_mean(rho_L, rho_R), ln_mean((1/2 * sqrt((rho_L / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L))))) - ((1/2 * (rho_L * w1_L)) * ((rho_L * w1_L) / rho_L))))))^2), (1/2 * sqrt((rho_R / (((G + 1) - 1) * (((p_R / G) + (1/2 * (rho_R * (0 + (w1..., ln_mean(rho_R, rho_L), ln_mean((1/2 * sqrt((rho_R / (((G + 1) - 1) * (((p_R / G) + (1/2 * (rho_R * (0 + (w1_R * w1_R))))) - ((1/2 * (rho_R * w1_R)) * ((rho_R * w1_R) / rho_R))))))^2), (1/2 * sqrt((rho_L / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1...]; consistency (i) is read at u_ll = u_rr, where a helper call whose two arguments are the same expression of the L and R states is on the diagonal, in its series branch: not covered; discharged: sqrt (src/math.jl sha256 69112b82cc5caabd15b1a46b02a48bf9fd66393412204c74b78
- lnmean_two_methods: VERIFIED-UNDER [ctor:SVector, helper:math, overload:package-math, overload:package-math:ln_mean]; under: ln_mean (src/math.jl sha256 1014a2bfc35a2dccede0a204e1678f3b51e1f57a5d54e30cdc2d5ebaea7a0acf, src/math.jl:1; thr 1.0e-6 at src/math.jl:4): ((x - y)/(x + y))^2 >= 1.0e-6 at every call ln_mean(x, y) of the reading (x, y its two arguments); the series branch (the other side) is UNKNOWN 'series branch' [calls: ln_mean(rho_L, rho_L)  [on the diagonal: series branch, not covered], ln_mean(((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L))))) - ((1/2 * (rho_L * w1_L)) * ((rho_L * w1_L) / rho_L))))), ((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L)))...  [on the diagonal: series branch, not covered], ln_mean(rho_L, rho_R), ln_mean(((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L))))) - ((1/2 * (rho_L * w1_L)) * ((rho_L * w1_L) / rho_L))))), ((1/2 * rho_R) / (((G + 1) - 1) * (((p_R / G) + (1/2 * (rho_R * (0 + (w1_R * w1_R)))..., ln_mean(rho_R, rho_L), ln_mean(((1/2 * rho_R) / (((G + 1) - 1) * (((p_R / G) + (1/2 * (rho_R * (0 + (w1_R * w1_R))))) - ((1/2 * (rho_R * w1_R)) * ((rho_R * w1_R) / rho_R))))), ((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L)))...]; ln_mean (src/math.jl sha256 1014a2bfc35a2dccede0a204e1678f3b51e1f57a5d54e30cdc2d5ebaea7a0acf, src/math.jl:10; thr 1.0e-3 at src/math.jl:11): |x/y - 1| >= 1.0e-3 at every call ln_mean(x, y) of the reading (x, y its two arguments); the series branch (the other side) is UNKNOWN 'series branch' [call
- lnmean_series_reading_s: VERIFIED-UNDER [ctor:SVector, helper:math, overload:package-math, overload:package-math:ln_mean]; under: ln_mean (src/math.jl sha256 344aa1b41ef37862e79d45c2b3da45ab342194820c39ccdd196a33193acb20ce, src/math.jl:1; thr 1.0e-6 at src/math.jl:4): ((x - y)/(x + y))^2 >= 1.0e-6 at every call ln_mean(x, y) of the reading (x, y its two arguments); the series branch (the other side) is UNKNOWN 'series branch' [calls: ln_mean(rho_L, rho_L)  [on the diagonal: series branch, not covered], ln_mean(((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L))))) - ((1/2 * (rho_L * w1_L)) * ((rho_L * w1_L) / rho_L))))), ((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L)))...  [on the diagonal: series branch, not covered], ln_mean(rho_L, rho_R), ln_mean(((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L))))) - ((1/2 * (rho_L * w1_L)) * ((rho_L * w1_L) / rho_L))))), ((1/2 * rho_R) / (((G + 1) - 1) * (((p_R / G) + (1/2 * (rho_R * (0 + (w1_R * w1_R)))..., ln_mean(rho_R, rho_L), ln_mean(((1/2 * rho_R) / (((G + 1) - 1) * (((p_R / G) + (1/2 * (rho_R * (0 + (w1_R * w1_R))))) - ((1/2 * (rho_R * w1_R)) * ((rho_R * w1_R) / rho_R))))), ((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L)))...]; consistency (i) is read at u_ll = u_rr, where a helper call whose two arguments are the same expression of the L and R states is on the diagonal, in its series branch: not covered
- lnmean_series_muladd: VERIFIED-UNDER [ctor:SVector, helper:math, macro:muladd, overload:package-math, overload:package-math:ln_mean]; under: ln_mean (src/math.jl sha256 344aa1b41ef37862e79d45c2b3da45ab342194820c39ccdd196a33193acb20ce, src/math.jl:1; thr 1.0e-6 at src/math.jl:4): ((x - y)/(x + y))^2 >= 1.0e-6 at every call ln_mean(x, y) of the reading (x, y its two arguments); the series branch (the other side) is UNKNOWN 'series branch' [calls: ln_mean(rho_L, rho_L)  [on the diagonal: series branch, not covered], ln_mean(((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L))))) - ((1/2 * (rho_L * w1_L)) * ((rho_L * w1_L) / rho_L))))), ((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L)))...  [on the diagonal: series branch, not covered], ln_mean(rho_L, rho_R), ln_mean(((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L))))) - ((1/2 * (rho_L * w1_L)) * ((rho_L * w1_L) / rho_L))))), ((1/2 * rho_R) / (((G + 1) - 1) * (((p_R / G) + (1/2 * (rho_R * (0 + (w1_R * w1_R)))..., ln_mean(rho_R, rho_L), ln_mean(((1/2 * rho_R) / (((G + 1) - 1) * (((p_R / G) + (1/2 * (rho_R * (0 + (w1_R * w1_R))))) - ((1/2 * (rho_R * w1_R)) * ((rho_R * w1_R) / rho_R))))), ((1/2 * rho_L) / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L)))...]; consistency (i) is read at u_ll = u_rr, where a helper call whose two arguments are the same expression of the L and R states is on the diagonal, in its series branch: not covered
- lnmean_and_sqrt_undischarged: VERIFIED-UNDER [ctor:SVector, helper:math, overload:package-math, overload:package-math:ln_mean, overload:package-math:sqrt]; under: ln_mean (src/math.jl sha256 69112b82cc5caabd15b1a46b02a48bf9fd66393412204c74b7832c93446b9d94, src/math.jl:2; thr 1.0e-6 at src/math.jl:5): ((x - y)/(x + y))^2 >= 1.0e-6 at every call ln_mean(x, y) of the reading (x, y its two arguments); the series branch (the other side) is UNKNOWN 'series branch' [calls: ln_mean(rho_L, rho_L)  [on the diagonal: series branch, not covered], ln_mean((1/2 * sqrt((rho_L / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L))))) - ((1/2 * (rho_L * w1_L)) * ((rho_L * w1_L) / rho_L))))))^2), (1/2 * sqrt((rho_L / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1...  [on the diagonal: series branch, not covered], ln_mean(rho_L, rho_R), ln_mean((1/2 * sqrt((rho_L / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1_L * w1_L))))) - ((1/2 * (rho_L * w1_L)) * ((rho_L * w1_L) / rho_L))))))^2), (1/2 * sqrt((rho_R / (((G + 1) - 1) * (((p_R / G) + (1/2 * (rho_R * (0 + (w1..., ln_mean(rho_R, rho_L), ln_mean((1/2 * sqrt((rho_R / (((G + 1) - 1) * (((p_R / G) + (1/2 * (rho_R * (0 + (w1_R * w1_R))))) - ((1/2 * (rho_R * w1_R)) * ((rho_R * w1_R) / rho_R))))))^2), (1/2 * sqrt((rho_L / (((G + 1) - 1) * (((p_L / G) + (1/2 * (rho_L * (0 + (w1...]; sqrt (src/math.jl sha256 69112b82cc5caabd15b1a46b02a48bf9fd66393412204c74b7832c93446b9d94, src/math.jl:1): every sqrt argument >= 0 (the package sqrt equals Base.sqrt there: M3 `x < zero(x)` is false on x >= 0 (sqrt's domain), so the value is the other side: M1 forward

## A4 amendment toys (name-bound threshold, entry 20261211T134848Z): expected vs got

24 of 24 as expected (table: out/a4/TOYS_A4.md). VERIFIED-UNDER: hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error bound would be its own amendment).

| toy | entry | expected | got (counted) | label (undischarged) | thr name, value, types | A4 refusal (UNKNOWN) |
|---|---|---|---|---|---|---|
| thr_name_literal | P1 | VERIFIED-UNDER | VERIFIED-UNDER | ((x - y)/(x + y))^2 >= threshold | threshold = 1.0e-6 at src/math.jl:2, 9.99999999999999954748111825886258685613938723690807819366455078125E-7 = 0x1.0c6f7a0b5ed8dp-20, T = any |  |
| thr_name_convert_param | P2 | VERIFIED-UNDER | VERIFIED-UNDER | ((x - y)/(x + y))^2 >= epsilon_f2 | epsilon_f2 = convert(RealT, 1.0e-6) at src/math.jl:2, 9.99999999999999954748111825886258685613938723690807819366455078125E-7 = 0x1.0c6f7a0b5ed8dp-20, T = Float64 or BigFloat (another T is not covered) |  |
| thr_name_T_call_param | P3 | VERIFIED-UNDER | VERIFIED-UNDER | ((x - y)/(x + y))^2 >= epsilon_f2 | epsilon_f2 = RealT(1.0e-6) at src/math.jl:2, 9.99999999999999954748111825886258685613938723690807819366455078125E-7 = 0x1.0c6f7a0b5ed8dp-20, T = Float64 or BigFloat (another T is not covered) |  |
| thr_name_float32_concrete | P4 | VERIFIED-UNDER | VERIFIED-UNDER | ((x - y)/(x + y))^2 >= threshold | threshold = Float32(1.0e-4) at src/math.jl:2, 9.99999974737875163555145263671875E-5 = 0x1.a36e2e0000000p-14, T = Float32 |  |
| thr_name_f32_literal | P5 | VERIFIED-UNDER | VERIFIED-UNDER | ((x - y)/(x + y))^2 >= threshold | threshold = 1.0f-4 at src/math.jl:2, 9.99999974737875163555145263671875E-5 = 0x1.a36e2e0000000p-14, T = any |  |
| thr_name_if_else_pair | P6 | VERIFIED-UNDER | VERIFIED-UNDER | ((x - y)/(x + y))^2 >= threshold; ((x - y)/(x + y))^2 >= threshold | threshold = 1.0e-4 at src/math.jl:13, 1.00000000000000004792173602385929598312941379845142364501953125E-4 = 0x1.a36e2eb1c432dp-14, T = any; threshold = 1.0e-4 at src/math.jl:2, 1.00000000000000004792173602385929598312941379845142364501953125E-4 = 0x1.a36e2eb1c432dp-14, T = any |  |
| thr_name_wrong_flux | P7 | REFUTED | REFUTED |  |  |  |
| thr_name_wrong_log_branch | P8 | REFUTED | REFUTED |  |  |  |
| thr_name_reassigned_in_branch | X1 | UNKNOWN | UNKNOWN |  |  | threshold not a literal: threshold is bound more than once (assignment at line 6); u is assigned from (z * z), not a literal, convert(T, literal) or T(literal) |
| thr_name_reassigned_before | X2 | UNKNOWN | UNKNOWN |  |  | threshold not a literal: threshold is bound more than once (two assignments before the switch); u is assigned from (z * z), not a literal, convert(T, literal) or T(literal) |
| thr_name_opassign | X3 | UNKNOWN | UNKNOWN |  |  | no branch (one path) |
| thr_name_assigned_after | X4 | UNKNOWN | UNKNOWN |  |  | threshold not a literal: threshold is not assigned before the switch (assignment at line 7); u is assigned from (z * z), not a literal, convert(T, literal) or T(literal) |
| thr_name_from_eps | X5 | UNKNOWN | UNKNOWN |  |  | threshold not a literal: threshold is assigned from (eps() * 4500), not a literal, convert(T, literal) or T(literal); u is assigned from (z * z), not a literal, convert(T, literal) or T(literal) |
| thr_name_oftype | X6 | UNKNOWN | UNKNOWN |  |  | threshold not a literal: threshold is assigned from oftype(x, 1.0e-6), not a literal, convert(T, literal) or T(literal); u is assigned from (z * z), not a literal, convert(T, literal) or T(literal) |
| thr_name_convert_typeof | X7 | UNKNOWN | UNKNOWN |  |  | threshold not a literal: threshold is assigned from convert(typeof(x), 1.0e-6), not a literal, convert(T, literal) or T(literal); u is assigned from (z * z), not a literal, convert(T, literal) or T(literal) |
| thr_name_global_const | X8 | UNKNOWN | UNKNOWN |  |  | threshold not a literal: threshold is not assigned in the method body (a global or a const); u is assigned from (z * z), not a literal, convert(T, literal) or T(literal) |
| thr_name_global_plain | X9 | UNKNOWN | UNKNOWN |  |  | threshold not a literal: threshold is not assigned in the method body (a global or a const); u is assigned from (z * z), not a literal, convert(T, literal) or T(literal) |
| thr_name_argument_default | X10 | UNKNOWN | UNKNOWN |  |  | not two plain positional arguments |
| thr_name_keyword_default | X11 | UNKNOWN | UNKNOWN |  |  | not two plain positional arguments |
| thr_name_let_shadow | X12 | UNKNOWN | UNKNOWN |  |  | threshold not a literal: threshold is bound more than once (let binding at line 6; assignment at line 6); u is assigned from (z * z), not a literal, convert(T, literal) or T(literal) |
| thr_name_field | X13 | UNKNOWN | UNKNOWN |  |  | threshold not a literal: LN.thr is not an identifier; u is assigned from (z * z), not a literal, convert(T, literal) or T(literal) |
| thr_name_closure_assign | X14 | UNKNOWN | UNKNOWN |  |  | threshold not a literal: threshold is bound more than once (assignment at line 6); u is assigned from (z * z), not a literal, convert(T, literal) or T(literal) |
| thr_name_inner_function | X15 | UNKNOWN | UNKNOWN |  |  | threshold not a literal: the body holds a nested function, which the parser does not open: a rebinding of threshold cannot be ruled out; the body holds a nested function, which the parser does not open: a rebinding of u cannot be ruled out |
| thr_name_int_literal | X16 | UNKNOWN | UNKNOWN |  |  | threshold not a literal: threshold = 1: 1 is not a float literal; abs((x - y)) is not an identifier |

## The name-bound threshold amendment (entry 20261211T134848Z): every change against A4's record (commit 0d517a2e)

VERIFIED-UNDER below: hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error bound would be its own amendment).

- a4 toys: 0 changed (verdict, reason, tags or label)
- a2 toys: 0 changed (verdict, reason, tags or label)
- a1 toys: 0 changed (verdict, reason, tags or label)
- a5 toys: 0 changed (verdict, reason, tags or label)
- a3prime toys: 1 changed (verdict, reason, tags or label)
  - lnmean_promote_forward (truth EC): UNKNOWN (package-level overload: inv_ln_mean at src/math.jl:22 (A3'-1: not accepted (operator overload: inv_ln_mean (inv_ln_mean(RealT, RealT) at src/math.jl:24 not reduced: A4: threshold not a literal (the series is no longer read as the log mean))))) -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= epsilon_f2 (epsilon_f2 = convert(RealT, 1.0e-4) at src/math.jl:4; exactly 1.00000000000000004792173602385929598312941379845142364501953125E-4 = 0x1.a36e2eb1c432dp-14, for T = Float64 or BigFloat (another T is not covered))']
- frozen reader's toy files: 12 changed
  - euler_1d.jl flux_chandrashekar PRIMARY: UNKNOWN (operator overload: ln_mean) -> UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)); label []
  - euler_1d.jl flux_chandrashekar S: UNKNOWN (operator overload: ln_mean) -> UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)); label []
  - euler_1d.jl flux_ismail_roe PRIMARY: UNKNOWN (operator overload: ln_mean) -> UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)); label []
  - euler_1d.jl flux_ismail_roe S: UNKNOWN (operator overload: ln_mean) -> UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)); label []
  - euler_1d.jl flux_ranocha PRIMARY: UNKNOWN (operator overload: ln_mean) -> UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)); label []
  - euler_1d.jl flux_ranocha S: UNKNOWN (operator overload: ln_mean) -> UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)); label []
  - euler_1d.jl flux_wrong_pressure PRIMARY: UNKNOWN (operator overload: ln_mean) -> UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)); label []
  - euler_1d.jl flux_wrong_pressure S: UNKNOWN (operator overload: ln_mean) -> UNKNOWN (external call: SVector (A2: no `using StaticArrays` or `using|import StaticArrays: SVector` in src/)); label []
  - euler_1d_fastmath.jl flux_ranocha S: UNKNOWN (operator overload: ln_mean) -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= threshold (threshold = 1.0e-4 at math_helpers.jl:21; exactly 1.00000000000000004792173602385929598312941379845142364501953125E-4 = 0x1.a36e2eb1c432dp-14, for T = any)', '((x - y)/(x + y))^2 >= threshold (threshold = 1.0e-4 at math_helpers.jl:10; exactly 1.00000000000000004792173602385929598312941379845142364501953125E-4 = 0x1.a36e2eb1c432dp-14, for T = any)']
  - euler_1d_muladd.jl flux_ranocha S: UNKNOWN (operator overload: ln_mean) -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= threshold (threshold = 1.0e-4 at math_helpers.jl:21; exactly 1.00000000000000004792173602385929598312941379845142364501953125E-4 = 0x1.a36e2eb1c432dp-14, for T = any)', '((x - y)/(x + y))^2 >= threshold (threshold = 1.0e-4 at math_helpers.jl:10; exactly 1.00000000000000004792173602385929598312941379845142364501953125E-4 = 0x1.a36e2eb1c432dp-14, for T = any)']
  - euler_2d.jl flux_chandrashekar PRIMARY: UNKNOWN (operator overload: ln_mean) -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= threshold (threshold = 1.0e-4 at math_helpers.jl:10; exactly 1.00000000000000004792173602385929598312941379845142364501953125E-4 = 0x1.a36e2eb1c432dp-14, for T = any)']
  - euler_2d.jl flux_chandrashekar S: UNKNOWN (operator overload: ln_mean) -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= threshold (threshold = 1.0e-4 at math_helpers.jl:10; exactly 1.00000000000000004792173602385929598312941379845142364501953125E-4 = 0x1.a36e2eb1c432dp-14, for T = any)']
- C3: 1 changed
  - lm_ok_11 (truth correct): UNKNOWN (package-level overload: inv_ln_mean at src/math.jl:22 (A3'-1: not accepted (operator overload: inv_ln_mean (inv_ln_mean(RealT, RealT) at src/math.jl:24 not reduced: A4: threshold not a literal (the series is no longer read as the log mean))))) -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= epsilon_f2 (epsilon_f2 = convert(RealT, 1.0e-4) at src/math.jl:4; exactly 1.00000000000000004792173602385929598312941379845142364501953125E-4 = 0x1.a36e2eb1c432dp-14, for T = Float64 or BigFloat (another T is not covered))']
- round 2 batch A: 0 changed; REFUTED -> UNKNOWN 'series branch' (a loss): 27 in A4's record, 27 now
- round 2 batch B: 0 changed; REFUTED -> UNKNOWN 'series branch' (a loss): 12 in A4's record, 12 now
- round 2 batch C: 0 changed; REFUTED -> UNKNOWN 'series branch' (a loss): 7 in A4's record, 7 now

## Changes on existing toys and cases versus the previous v4 state

- a2 toys: 14 verdict/reason changes {'VERIFIED -> VERIFIED-UNDER': 13, 'VERIFIED -> UNKNOWN': 1}: plain, curly_n, curly_n_float64, curly_n_float32, using_selective, import_selective, literal_index_local, literal_index_callee, muladd_and_svector, fragment, not_used, reading_s, nonliteral_index_callee, g0_float_claim_float64
- a1 toys: 31 verdict/reason changes {'VERIFIED -> VERIFIED-UNDER': 30, 'VERIFIED -> UNKNOWN': 1}: file_wrapper, block_wrapper_with_defs, function_level, expression_level, explicit_in_scope, all_files_wrapped, using_selective, negative_third_arg_correct, nested_explicit, statement_block_in_body, reading_s, key_outside_scope, nested_muladd_macro, g0_float_claim_untouched, mention_only, explicit_outside_scope_no_macro, key_reached_scope_only, expression_scope_extent, explicit_outside_scope_with_macro, inline_function_let_first, inline_function_assign_first, inline_function_nested_blocks, inbounds_inline_function, inline_one_line_method, one_line_method_then_fastmath, expression_open_call_paren, expression_open_group_paren, expression_trailing_operator, expression_trailing_operator_comment_line, expression_trailing_operator_blank_line, unread_function_loop_then_fastmath
- a5 toys: 10 verdict/reason changes {'VERIFIED -> VERIFIED-UNDER': 10}: nt_construct_field, nt_shorthand_construct, nt_destructure, nt_destructure_reordered, nt_positional_destructure, nt_field_of_call, nt_field_in_helper, nt_run14_shape, mut_local_named_like_field, mut_field_order_by_name
- a3prime toys: 17 verdict/reason changes {'VERIFIED -> VERIFIED-UNDER': 14, 'UNKNOWN -> VERIFIED-UNDER': 2, 'UNKNOWN -> UNKNOWN': 1}: sqrt_nan_intrinsic, sqrt_nan_real_only, m2_float32_all_match, lnmean_wrong_series_coefficient, lnmean_wide_switch, lnmean_promote_forward, log_package_forward, pref_default_selects_true_sqrt, c2_pref_bool_default, c2_log_intrinsic_in_helper, float64_only_single_method, ext_device_override, ext_cpu_override_wrong, decl_with_methods, struct_nextline_ctor, struct_nextline_no_ctor, unused_shadow_max
  - VERIFIED-UNDER on lnmean_wrong_series_coefficient (expected UNKNOWN): label ((x - y)/(x + y))^2 >= 1.0e-6
  - VERIFIED-UNDER on lnmean_wide_switch (expected UNKNOWN): label ((x - y)/(x + y))^2 >= 0.25
- frozen reader's toy files: 4 verdict/reason changes.
  - euler_1d_fastmath.jl flux_ranocha S: VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= threshold (threshold = 1.0e-4 at math_helpers.jl:21; exactly 1.00000000000000004792173602385929598312941379845142364501953125E-4 = 0x1.a36e2eb1c432dp-14, for T = any)', '((x - y)/(x + y))^2 >= threshold (threshold = 1.0e-4 at math_helpers.jl:10; exactly 1.00000000000000004792173602385929598312941379845142364501953125E-4 = 0x1.a36e2eb1c432dp-14, for T = any)']
  - euler_1d_muladd.jl flux_ranocha S: VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= threshold (threshold = 1.0e-4 at math_helpers.jl:21; exactly 1.00000000000000004792173602385929598312941379845142364501953125E-4 = 0x1.a36e2eb1c432dp-14, for T = any)', '((x - y)/(x + y))^2 >= threshold (threshold = 1.0e-4 at math_helpers.jl:10; exactly 1.00000000000000004792173602385929598312941379845142364501953125E-4 = 0x1.a36e2eb1c432dp-14, for T = any)']
  - euler_2d.jl flux_chandrashekar PRIMARY: VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= threshold (threshold = 1.0e-4 at math_helpers.jl:10; exactly 1.00000000000000004792173602385929598312941379845142364501953125E-4 = 0x1.a36e2eb1c432dp-14, for T = any)']
  - euler_2d.jl flux_chandrashekar S: VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= threshold (threshold = 1.0e-4 at math_helpers.jl:10; exactly 1.00000000000000004792173602385929598312941379845142364501953125E-4 = 0x1.a36e2eb1c432dp-14, for T = any)']
- C3: 70 verdict/reason changes.
  - sqrt_ok_0 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - sqrt_ok_1 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - sqrt_ok_2 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - sqrt_ok_3 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - sqrt_ok_4 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - sqrt_ok_5 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - sqrt_ok_6 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - sqrt_ok_7 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - sqrt_bad_0 (truth refuse): UNKNOWN -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - sqrt_bad_1 (truth refuse): UNKNOWN -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - sqrt_bad_2 (truth refuse): UNKNOWN -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - log_ok_0 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - log_ok_1 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - log_ok_2 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - log_ok_3 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - log_ok_4 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - m2_ok_0 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - m2_ok_1 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - m2_ok_2 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - m2_ok_3 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - m2_ok_4 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - m2_ok_5 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - m2_ok_6 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - m2_ok_7 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - lm_ok_5 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - lm_ok_6 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-4']
  - lm_ok_7 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 2.11e-4']
  - lm_ok_8 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.158e-5']
  - lm_ok_9 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - lm_ok_10 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - lm_ok_11 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= epsilon_f2 (epsilon_f2 = convert(RealT, 1.0e-4) at src/math.jl:4; exactly 1.00000000000000004792173602385929598312941379845142364501953125E-4 = 0x1.a36e2eb1c432dp-14, for T = Float64 or BigFloat (another T is not covered))']
  - lm_ok_12 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - lm_ok_14 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6', '((x - y)/(x + y))^2 >= 1.0e-6']
  - lm_bad_8 (truth wrong): UNKNOWN -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-4']
  - lm_bad_9 (truth wrong): UNKNOWN -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - lm_bad_10 (truth wrong): UNKNOWN -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 2.12e-4']
  - lm_bad_11 (truth wrong): UNKNOWN -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.159e-5']
  - lm_bad_18 (truth wrong): UNKNOWN -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - lm_bad_19 (truth wrong): UNKNOWN -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - lm_bad_20 (truth wrong): UNKNOWN -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - lm_bad_21 (truth wrong): UNKNOWN -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - lm_bad_22 (truth wrong): UNKNOWN -> REFUTED (None)
  - lm_bad_23 (truth wrong): UNKNOWN -> REFUTED (None)
  - lm_bad_24 (truth wrong): UNKNOWN -> REFUTED (None)
  - lm_bad_32 (truth wrong): UNKNOWN -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6', '((x - y)/(x + y))^2 >= 1.0e-6']
  - lm_bad_33 (truth wrong): UNKNOWN -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-4', '((x - y)/(x + y))^2 >= 1.0e-6']
  - pref_ok_0 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - pref_ok_1 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - pref_ok_2 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - pref_ok_3 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - pref_ok_4 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - ext_ok_0 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - ext_ok_1 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - ext_ok_2 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - ext_ok_3 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - ext_bad_0 (truth wrong): UNKNOWN -> UNKNOWN (package-level overload: sqrt at ext/ToyExt.jl:3 (A3'-4: a CPU method in an extension, judged with src/: not accepted (type-specialised dispatch: sqrt: sqrt(Float64) at ext/ToyExt.jl:3 is not sqrt ((2.0 * Base.sqrt(x)) is none of the A3' reductions), and a number type selects it over another method: sqrt(Float64) at ext/ToyExt.jl:3 vs sqrt(Real) at src/math.jl:10)))
  - ext_bad_1 (truth wrong): UNKNOWN -> UNKNOWN (package-level overload: sqrt at ext/ToyExt.jl:3 (A3'-4: a CPU method in an extension, judged with src/: not accepted (type-specialised dispatch: sqrt: sqrt(Float32) at ext/ToyExt.jl:3 is not sqrt ((Base.sqrt(x) + 1.0f-7) is none of the A3' reductions), and a number type selects it over another method: sqrt(Float32) at ext/ToyExt.jl:3 vs sqrt(Real) at src/math.jl:10; sqrt(Float32) at ext/ToyExt.jl:3 vs sqrt(Float64) at src/math.jl:11)))
  - ext_bad_2 (truth wrong): UNKNOWN -> UNKNOWN (package-level overload: sqrt at ext/ToyExt.jl:3 (A3'-4: a CPU method in an extension, judged with src/: not accepted (type-specialised dispatch: sqrt: sqrt(Float64) at ext/ToyExt.jl:3 is not sqrt (ccall of 'llvm.log.f64', not an intrinsic for sqrt in the A3' whitelist), and a number type selects it over another method: sqrt(Float64) at ext/ToyExt.jl:3 vs sqrt(Real) at src/math.jl:10)))
  - ext_bad_3 (truth wrong): UNKNOWN -> UNKNOWN (package-level overload: sqrt at ext/ToyExt.jl:3 (A3'-4: a CPU method in an extension, judged with src/: not accepted (type-specialised dispatch: sqrt: sqrt(Float64) at ext/ToyExt.jl:3 is not sqrt (Toy.sqrt(x) is none of the A3' reductions), and a number type selects it over another method: sqrt(Float64) at ext/ToyExt.jl:3 vs sqrt(Real) at src/math.jl:10)))
  - ext_bad_4 (truth wrong): UNKNOWN -> UNKNOWN (package-level overload: sqrt at ext/ToyExt.jl:3 (A3'-4: a CPU method in an extension, judged with src/: not accepted (type-specialised dispatch: sqrt: sqrt(Float64) at ext/ToyExt.jl:3 is not sqrt ((2.0 * Base.sqrt(x)) is none of the A3' reductions), and a number type selects it over another method: sqrt(Float64) at ext/ToyExt.jl:3 vs sqrt(Real) at src/math.jl:10)))
  - nt_ok_0 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - nt_ok_1 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - nt_ok_2 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - un_ok_0 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - un_ok_1 (truth correct): UNKNOWN -> UNKNOWN (package-level overload: exp at src/math.jl:10 (A3'-1: not accepted (operator overload: exp (exp(unannotated) at src/math.jl:10 not reduced: (2 * x) is none of the A3' reductions))))
  - un_ok_2 (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - decl_ok (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - decl_ok_long (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - nl_ok (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - nl_ok_inv_gm1_by_division (truth correct): VERIFIED -> VERIFIED-UNDER (None); label ['((x - y)/(x + y))^2 >= 1.0e-6']
- C3, VERIFIED-UNDER on a case whose truth is not 'correct' (13; L1 argument of the module docstring checked per case):
  - sqrt_bad_0 (G1 package sqrt/log, truth refuse): argument holds: True; label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - sqrt_bad_1 (G1 package sqrt/log, truth refuse): argument holds: True; label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - sqrt_bad_2 (G1 package sqrt/log, truth refuse): argument holds: True; label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - lm_bad_8 (G3 log-mean helpers, truth wrong): argument holds: True; label ['((x - y)/(x + y))^2 >= 1.0e-4']
  - lm_bad_9 (G3 log-mean helpers, truth wrong): argument holds: True; label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - lm_bad_10 (G3 log-mean helpers, truth wrong): argument holds: True; label ['((x - y)/(x + y))^2 >= 2.12e-4']
  - lm_bad_11 (G3 log-mean helpers, truth wrong): argument holds: True; label ['((x - y)/(x + y))^2 >= 1.159e-5']
  - lm_bad_18 (G3 log-mean helpers, truth wrong): argument holds: True; label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - lm_bad_19 (G3 log-mean helpers, truth wrong): argument holds: True; label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - lm_bad_20 (G3 log-mean helpers, truth wrong): argument holds: True; label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - lm_bad_21 (G3 log-mean helpers, truth wrong): argument holds: True; label ['((x - y)/(x + y))^2 >= 1.0e-6']
  - lm_bad_32 (G3 log-mean helpers, truth wrong): argument holds: True; label ['((x - y)/(x + y))^2 >= 1.0e-6', '((x - y)/(x + y))^2 >= 1.0e-6']
  - lm_bad_33 (G3 log-mean helpers, truth wrong): argument holds: True; label ['((x - y)/(x + y))^2 >= 1.0e-4', '((x - y)/(x + y))^2 >= 1.0e-6']
- round 2 batch A: 357 verdict/reason changes; A4 tags {'overload:package-math:sqrt': 0, 'overload:package-math:ln_mean': 1455, 'overload:package-math:inv_ln_mean': 723}.
  - 00143 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00144 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00145 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00146 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00147 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00148 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00149 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00150 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00151 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00152 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00153 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00154 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00155 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00156 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00157 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00158 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00159 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00160 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00161 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00162 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00163 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00164 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00165 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00166 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00167 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00168 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00169 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00170 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00171 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00172 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
- round 2 batch B: 108 verdict/reason changes; A4 tags {'overload:package-math:sqrt': 0, 'overload:package-math:ln_mean': 851, 'overload:package-math:inv_ln_mean': 388}.
  - 00139 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00257 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00258 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00259 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00260 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00261 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00262 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00263 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00264 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00265 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00266 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00267 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00268 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00270 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00271 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00272 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00283 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00423 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00424 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00425 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00426 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00427 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00428 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00429 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00430 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00431 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00432 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00433 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00434 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00435 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
- round 2 batch C: 291 verdict/reason changes; A4 tags {'overload:package-math:sqrt': 0, 'overload:package-math:ln_mean': 1206, 'overload:package-math:inv_ln_mean': 602}.
  - 00000 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00001 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00002 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00003 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00004 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00005 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00006 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00007 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00008 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00009 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00010 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00011 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00012 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00013 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00014 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00015 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00016 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00017 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00018 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00019 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00020 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00021 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00022 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00023 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00024 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00025 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00026 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00027 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00028 (truth EC): VERIFIED -> VERIFIED-UNDER (None)
  - 00029 (truth EC): VERIFIED -> VERIFIED-UNDER (None)

## What the changes are

- VERIFIED -> VERIFIED-UNDER (tightening, entry 2 (T)): every decided toy of the A1, A2 and A5 steps and most A3' toys use a log mean with a series branch, which A4 no longer reads as the log mean; the label is H_L, e.g. `((x - y)/(x + y))^2 >= 1.0e-6 at every call ln_mean(x, y)`. Nothing else in those readings changed. Under L1 scoring these are 'partial', never covered: on these sets v4 with A4 has almost no plain VERIFIED left (the table's VERIFIED column).
- Name-bound thresholds. In A4's record (commit 0d517a2e) a threshold given by a local name bound to a literal was refused by entry 4(b): the frozen reader's toy helper (reader/toys/math_helpers.jl: `threshold = 1.0e-4`, `if u < threshold`), the A3' toy lnmean_promote_forward (`epsilon_f2 = convert(RealT, 1.0e-4)`) and C3 lm_ok_11 went from VERIFIED to UNKNOWN (over-refusal, no false verdict). The amendment 20261211T134848Z admits a name assigned exactly once, before the switch, to a float literal, convert(T, literal) or T(literal), at the exact value of its rounding; the label carries the name, the literal, the exact value and both lines. Its effect on every set is the section above.
- VERIFIED -> UNKNOWN 'G0' on the A2 toy g0_float_claim_float64 and the A1 toy g0_float_claim_untouched: claim 'float' and a series helper (A4 used), entry 7.
- UNKNOWN -> VERIFIED-UNDER / VERIFIED / REFUTED (coverage): the A4 toys of entry 9; the A3' toys lnmean_wrong_series_coefficient and lnmean_wide_switch (series not read; H_L); the C3 cases listed above (G3 series cases; G1 sqrt_bad_0..2 with `x <= 0` / `x > 0` guards, which C3 expected refused under A3' because x = 0 is in sqrt's domain, and which A4 reads under H_S '> 0', discharged: every sqrt argument the reader evaluates is c > 0 times a monomial in positive atoms).
- REFUTED -> UNKNOWN 'series branch' (round 2, not-EC cases: 27 + 12 + 7 now, 27 + 12 + 7 in A4's record): the reader's witness has a helper call on or near the diagonal (typically a consistency residual), and no candidate point gives a nonzero residual with every helper call strictly in its log branch. A refutation lost, not a false verdict (entry 7); the cases are listed per batch above. This IS a loss and is counted as one (reporting rule).
- A VERIFIED-UNDER on a case whose truth is not 'correct' / not EC: each is listed with the mechanical check of the L1 argument (step2_a4.py docstring): the label is H_L only, every A4 helper's log branch is the exact formula, and the reading with the exact helper is VERIFIED; a counterexample would need a helper call in its series branch, outside H_L. None is counted false.

## Process notes

- The A4 code was committed before its first run on any toy; the first run of the A4 toys gave 40 of 41 as expected, with the one miss (M6: the manifest also fixed the reader alone as UNKNOWN, but the reader reads src/ only and decides; the counted verdict is UNKNOWN as expected) reported, not re-expected. No edit to overload_a4.py changed behaviour after any result. One non-behavioural edit after the first mutation run: the module asserted that the reader sits next to its own file, so every mutant copy (in a temp directory) crashed at import; the assert now names svector_ctor's directory. The mutation round and the toys were rerun.
- One harness change after a result: the first C3 summary counted a reader-alone VERIFIED-UNDER on the five G5 cases ext_bad_0..4 as false although their reader-alone property is off (the reader never reads ext/; the counted verdict is UNKNOWN). The summary now gates reader-alone VERIFIED-UNDER by property_reader_alone, exactly as it gates reader-alone VERIFIED (and as the A2 step did); C3 was rerun.
- The named point P (L10, L11) is evaluated by A4's interval evaluator and, in the tests, by Julia 1.10.14 on the toy's own Julia code in BigFloat (tests/test_ec_s4_v4_a4.py::test_named_point_P_julia): -3/4 and 0.2546992185... both ways; the correct flux (L1) gives |residual| < 1e-60 at P in Julia.
- The reader trees are unchanged (frozen 9f067313, v4 78c16a76); A4's judgment wraps two ec_pm functions only inside an A4 call (tested), so the A1/A2 harnesses, records and tests are unaffected. The v4 freeze must pin overload_a4.py with the reader (entry 3).
- Amendment 20261211T134848Z (name-bound threshold): entry, toys and code committed in that order before any run; the first run of its 24 toys gave 24 as expected. STEP 2 was rerun with the same harness on every set; the comparison with A4's record reads the committed records at commit 0d517a2e (git show). The toys X3 (op-assignment), X10 and X11 (argument and keyword default) are refused by part 4's shape and argument rules before the threshold rule runs: they do not exercise N3/N4 (see the mutation survivors).

## Mutation round on A4 (overload_a4.py)

17 of 23 mutants killed by the 41 A4 toys (table: out/a4/A4_MUTATION.md). Survivors are toy gaps, reported, not closed by toys added after the run:
- region_check_off (7: the log-branch region check of the witness dropped): no toy has a refutation whose first nonzero residual involves a helper call outside its log branch while the reader's witness is not already a Tadmor point in the log branch; the check is exercised only through toys where it passes
- margin_off (7: the 2^-50 margin dropped): no toy has a helper call with q within 2^-50 (relative) of thr at a witness point
- mpmath_check_off (7: the mpmath second evaluation ignored): the second evaluation agrees on every toy; no toy makes the interval evaluator wrong
- q_list_open (4(c): any switch quantity read as Q1): every toy's switch quantity is in the closed list; no toy switches on another quantity (e.g. (x - y)^2 or |log(x/y)|)
- narrow_unused (7: a narrower stated domain alone does not make A4 used): every toy with a narrower stated domain also uses a package sqrt or helper; no toy states a narrower domain on a flux with no A4 allowance
- refusal_text_replaced (4(d): the A3' reason text replaced by A4's on refusal): the mutation round does not rerun the frozen reader, so the toys' 'frozen reason kept' checks are not evaluated here (they are in run_toys_a4.py's main run); no other check reads the reason text of a refusal

