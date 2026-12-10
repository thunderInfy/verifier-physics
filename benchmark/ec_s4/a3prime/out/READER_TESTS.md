# The frozen reader's tests rerun on the A3' draft reader

Files: test_ec_s4_reader.py, test_ec_s4_reader_adversarial.py, test_ec_s4_reader_r2.py, test_ec_s4_reader_refreeze.py (copies; only the reader path is changed, to benchmark/ec_s4/a3prime/reader). Pass 2 also gives the adversarial suite's shared HELPERS (no branch at x == y) the branch `x == y ? x : ...` (resp. `1 / x`), so that its failures show what else changed.

## Pass 1: as is

Result: 42 failed, 230 passed in 10.26s

- FAILED test_adversarial_case[ctl_ranocha_1d]: AssertionError: ('UNKNOWN', 'operator overload: ln_mean')
- FAILED test_adversarial_case[ctl_ranocha_2d_normal]: AssertionError: ('UNKNOWN', 'operator overload: ln_mean')
- FAILED test_adversarial_case[ctl_ranocha_2d_orientation]: AssertionError: ('UNKNOWN', 'operator overload: ln_mean')
- FAILED test_adversarial_case[v_sign_error_f2]: AssertionError: ('UNKNOWN', 'operator overload: ln_mean')
- FAILED test_adversarial_case[v_wrong_average_consistent]: AssertionError: ('UNKNOWN', 'operator overload: ln_mean')
- FAILED test_adversarial_case[v_gamma_7_5_tadmor]: AssertionError: ('UNKNOWN', 'operator overload: ln_mean')
- FAILED test_adversarial_case[v_gamma_7_5_consistency]: AssertionError: ('UNKNOWN', 'operator overload: ln_mean')
- FAILED test_adversarial_case[v_gamma_hardcoded_1_4]: AssertionError: ('UNKNOWN', 'operator overload: ln_mean')
- FAILED test_adversarial_case[v_normal_n1_in_n2_slot]: AssertionError: ('UNKNOWN', 'operator overload: ln_mean')
- FAILED test_adversarial_case[v_orientation_2_wrong_component]: AssertionError: ('UNKNOWN', 'operator overload: ln_mean')
- FAILED test_adversarial_case[v_orientation_2_takes_branch_1]: AssertionError: ('UNKNOWN', 'operator overload: ln_mean')
- FAILED test_adversarial_case[v_helper_arguments_swapped]: AssertionError: ('UNKNOWN', 'operator overload: ln_mean')
- FAILED test_adversarial_case[v_inv_ln_mean_for_ln_mean]: AssertionError: ('UNKNOWN', 'operator overload: inv_ln_mean')
- FAILED test_adversarial_case[v_ln_mean_one_side]: AssertionError: ('UNKNOWN', 'operator overload: ln_mean')
- FAILED test_adversarial_case[v_velocity_denominator]: AssertionError: operator overload: ln_mean
- FAILED test_adversarial_case[v_velocity_denominator_square]: AssertionError: operator overload: ln_mean
- FAILED test_adversarial_case[v_sqrt_of_velocity_square]: AssertionError: operator overload: ln_mean
- FAILED test_adversarial_case[v_sqrt_of_momentum_square]: AssertionError: operator overload: ln_mean
- FAILED test_adversarial_case[v_ln_mean_of_velocity_product]: AssertionError: operator overload: ln_mean
- FAILED test_adversarial_case[v_log_of_velocity_product]: AssertionError: operator overload: ln_mean
- FAILED test_adversarial_case[v_field_name_lies]: AssertionError: ('UNKNOWN', 'operator overload: ln_mean')
- FAILED test_adversarial_case[r_inner_ctor_transforms]: AssertionError: ('UNKNOWN', 'operator overload: ln_mean')
- FAILED test_adversarial_case[r_outer_ctor_default]: AssertionError: ('UNKNOWN', 'operator overload: ln_mean')
- FAILED test_adversarial_case[v_const_field_shift]: AssertionError: operator overload: ln_mean
- FAILED test_adversarial_case[v_no_parameter_field]: AssertionError: operator overload: ln_mean
- FAILED test_adversarial_case[v_parameter_field_missing]: AssertionError: operator overload: ln_mean
- FAILED test_adversarial_case[r_gamma_fixed_by_source]: AssertionError: operator overload: ln_mean
- FAILED test_adversarial_case[r_log_identities]: AssertionError: ('UNKNOWN', 'operator overload: ln_mean')
- FAILED test_adversarial_case[v_unit_normal_assumed]: AssertionError: ('UNKNOWN', 'operator overload: ln_mean')
- FAILED test_adversarial_case[r_odd_but_legal_forms]: AssertionError: ('UNKNOWN', 'operator overload: ln_mean')
- FAILED test_adversarial_case[r_odd_forms_one_sign_flipped]: AssertionError: ('UNKNOWN', 'operator overload: ln_mean')
- FAILED test_parenthesised_destructuring_is_read: AssertionError: assert ('UNKNOWN' == 'VERIFIED'
- FAILED test_d7_unrelated_unindexed_definitions_do_not_matter: AssertionError: assert ('UNKNOWN' == 'UNKNOWN'
- FAILED test_ruling_d3b_cons2prim_pressure_is_the_atom_p: AssertionError: assert ('UNKNOWN' == 'VERIFIED'
- FAILED test_ruling_d3b_non_positive_denominators_refuse[(equations.gamma: AssertionError: assert ('UNKNOWN' == 'UNKNOWN'
- FAILED test_ruling_d3b_non_positive_denominators_refuse[(p_ll: AssertionError: assert ('UNKNOWN' == 'UNKNOWN'
- FAILED test_ruling_d3b_non_positive_denominators_refuse[(equations.gamma: AssertionError: assert ('UNKNOWN' == 'UNKNOWN'
- FAILED test_ruling_s3_the_helper_file_is_judged[helper_file0-arithmetic macro: @muladd (file level)-s_reading0]: AssertionError: assert ('UNKNOWN' == 'VERIFIED'
- FAILED test_r0_6_refuses_a_flux_that_would_be_refuted: AssertionError: assert 'UNKNOWN' == 'REFUTED'
- FAILED test_r0_6_a_helper_file_is_read: AssertionError: assert 'UNKNOWN' == 'VERIFIED'
- FAILED test_r0_6_a_constructor_file_is_read: AssertionError: assert 'UNKNOWN' == 'VERIFIED'
- FAILED test_recheck_uses_extension_for_formally_equal_lnmean_arguments: AssertionError: assert ('UNKNOWN' == 'REFUTED'

## Pass 2: helpers with a diagonal branch

Result: 1 failed, 271 passed in 16.67s

- FAILED test_recheck_uses_extension_for_formally_equal_lnmean_arguments: AssertionError: assert ('UNKNOWN' == 'REFUTED'

