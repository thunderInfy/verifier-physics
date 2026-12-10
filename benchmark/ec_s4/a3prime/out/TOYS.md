# A3' toys: expected (written before the first run, make_toys.py) vs got

Counted = A3' tripwire (tripwire_a3.py) then the draft reader; reader = the draft reader alone on src/.

| toy | rule | expected counted | got counted | expected reader | got reader | tags got | pass |
|---|---|---|---|---|---|---|---|
| sqrt_nan_intrinsic | A3'-1 | VERIFIED | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | yes |
| sqrt_nan_real_only | A3'-1 | VERIFIED | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | yes |
| sqrt_off_by_factor | A3'-1 | UNKNOWN (package-level overload) | UNKNOWN (package-level overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| sqrt_plus_epsilon | A3'-1 | UNKNOWN (package-level overload) | UNKNOWN (package-level overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| sqrt_guard_wrong_side | A3'-1 | UNKNOWN (package-level overload) | UNKNOWN (package-level overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| sqrt_wrong_intrinsic | A3'-1 / A3'-3 | UNKNOWN (package-level overload) | UNKNOWN (package-level overload) | UNKNOWN (type-specialised dispatch) | UNKNOWN (type-specialised dispatch) |  | yes |
| m2_f32_intrinsic_in_float64_method | A3'-1 M2 (C1) | UNKNOWN (package-level overload) | UNKNOWN (package-level overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| m2_return_type_mismatch | A3'-1 M2 (C1) | UNKNOWN (package-level overload) | UNKNOWN (package-level overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| m2_argument_type_mismatch | A3'-1 M2 (C1) | UNKNOWN (package-level overload) | UNKNOWN (package-level overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| m2_method_type_mismatch | A3'-1 M2 (C1) | UNKNOWN (package-level overload) | UNKNOWN (package-level overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| m2_float32_all_match | A3'-1 M2 (C1) | VERIFIED | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | yes |
| m2_return_annotation_mismatch | A3'-1 M2 (C1) | UNKNOWN (package-level overload) | UNKNOWN (package-level overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| lnmean_named_but_arithmetic | A3'-1 (helpers) | UNKNOWN (operator overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| lnmean_wrong_series_coefficient | A3'-1 (helpers) | UNKNOWN (operator overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| lnmean_wide_switch | A3'-1 (helpers) | UNKNOWN (operator overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| lnmean_no_diagonal_branch | A3'-1 (helpers) | UNKNOWN (operator overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| lnmean_exact_with_diagonal | A3'-1 (helpers) | VERIFIED | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | yes |
| lnmean_promote_forward | A3'-1 (helpers) | VERIFIED | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | yes |
| log_package_forward | A3'-1 | VERIFIED | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | yes |
| log_package_wrong_in_helper | A3'-1 | UNKNOWN (package-level overload) | UNKNOWN (package-level overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| pref_default_selects_true_sqrt | A3'-2 | VERIFIED | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | yes |
| pref_default_selects_wrong_sqrt | A3'-2 | UNKNOWN (package-level overload) | UNKNOWN (package-level overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| pref_not_static | A3'-2 | UNKNOWN (package-level overload) | UNKNOWN (package-level overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) |  | yes |
| float64_only_with_wrong_generic | A3'-3 | UNKNOWN (package-level overload) | UNKNOWN (package-level overload) | UNKNOWN (type-specialised dispatch) | UNKNOWN (type-specialised dispatch) |  | yes |
| float64_only_single_method | A3'-3 | VERIFIED | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | yes |
| ext_device_override | A3'-4 | VERIFIED | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math + scope line | yes |
| ext_cpu_override_wrong | A3'-4 | UNKNOWN (package-level overload) | UNKNOWN (package-level overload) | VERIFIED | VERIFIED |  | yes |
| decl_with_methods | A3'-5a | VERIFIED | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | yes |
| decl_without_methods | A3'-5a | UNKNOWN (external call) | UNKNOWN (external call) | UNKNOWN (external call) | UNKNOWN (external call) | overload:package-math | yes |
| struct_nextline_ctor | A3'-5b | VERIFIED | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | yes |
| struct_nextline_ctor_wrong | A3'-5b | REFUTED | REFUTED | REFUTED | REFUTED | helper:math overload:package-math | yes |
| struct_nextline_no_ctor | A3'-5b | VERIFIED | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | yes |
| unused_shadow_max | A3'-1 (unused) | VERIFIED | VERIFIED | VERIFIED | VERIFIED | helper:math overload:package-math | yes |
| used_shadow_max | A3'-1 (unused) | UNKNOWN (operator overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) | overload:package-math | yes |
| qualified_max_unused | A3'-1 (unused) | UNKNOWN (operator overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) | UNKNOWN (operator overload) | overload:package-math | yes |

35 / 35 toys as expected.
