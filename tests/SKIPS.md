# Skips, xfails and guarded asserts in tests/

A green run that skipped a test is not evidence for what the test checks. This file lists every skip site of
`tests/*.py`: calls of `pytest.skip`, `pytest.mark.skip`, `pytest.mark.skipif`, `pytest.importorskip`,
`pytest.xfail` / `pytest.mark.xfail`, and `if ...: return` alone in a test body. `tests/test_skips_registered.py`
reads the table below: a site missing from it fails, and so does a row whose site is gone. It matches rows by file
and key (the function the site is in or decorates, or the name a module-level marker is assigned to); the line
number is for the reader and is not checked.

Classes:

- **expected**: a tool or input that is absent by design in CI: Julia, Lean/lake, the route (b) scratch toolchain
  under `/tmp/w0708` (bwrap, the pinned venv and sources), upstream clones under `/tmp/harvest` or
  `office-persist`, or a C compiler. CI (`.github/workflows/tests.yml`) has none of these except a C compiler.
- **other**: everything else. Each row says why it is kept.

Most of the history rows are of one kind: "shallow clone only". CI checks out the full history (`fetch-depth: 0`),
so these never skip there. In a full clone that lacks the commit, the shared helpers `assert_on_history` and
`fail_unless_shallow` in `conftest.py` fail the test instead of skipping it.

Audit of 2026-12-11. The full run on this VM before the audit was `uv run pytest -q -rs tests/
--ignore=tests/test_lean.py`; CI on main at c525d574 reported 8748 passed, 90 skipped, 2 xfailed.

## Registered sites

| Site | Key | Class | Reason |
|---|---|---|---|
| `conftest.py:33` | `fail_unless_shallow` | other | The one shared history skip: fires only when `git rev-parse --is-shallow-repository` says true, and the test fails in a full clone. Never fires in CI. |
| `test_adapters_r5_dev.py:80` | `test_expected_answer_passes_sandboxed_smoke` | expected | bwrap and the route (b) scratch toolchain `/tmp/w0708` (not in CI). |
| `test_adapters_r5_dev.py:90` | `test_fixture_smoke_with_relative_src_passes` | expected | bwrap and `/tmp/w0708` (not in CI). |
| `test_adapters_r5_smoke.py:137` | `test_smoke_python_fixture_pass_and_fail` | expected | bwrap and `/tmp/w0708` (not in CI). |
| `test_adapters_r5_smoke.py:152` | `test_smoke_julia_fixture_pass_and_fail` | expected | Julia under `/tmp/w0708` and bwrap (not in CI). |
| `test_adapters_r6.py:317` | `test_julia_fixture_old_fails_typed_new_passes` | expected | Julia, bwrap and `/tmp/w0708` (not in CI). |
| `test_all_n.py:164` | `test_the_lean_file_checks_with_core_lean` | expected | No `lean` binary (CI has no Lean). |
| `test_anuga_ct_r7.py:133` | `test_wheel_check_fresh_build_matches` | expected | The anuga wheel and record-commit clone in the scratch area (not in CI). |
| `test_anuga_ct_r7.py:186` | `test_helpers_fresh_build_matches` | expected | The anuga scratch clone, gcc and gcov (the clone is not in CI). |
| `test_anuga_ct_r7.py:240` | `test_harness_c_toy_reference_passes_and_every_mutant_fails` | expected | gcc (present in CI's ubuntu image, so it runs there). |
| `test_anuga_ct_r7.py:247` | `test_mutation_demo_committed_matches` | expected | gcc (present in CI, so it runs there). |
| `test_anuga_ct_r7_phase_a.py:171` | `test_phase_a_fresh_run_against_shipped_wheel` | expected | The anuga scratch venv and source, gcc and gcov (scratch not in CI). |
| `test_anuga_ct_r7_phase_b.py:139` | `test_fresh_run_equals_report` | expected | The anuga scratch venv `/tmp/w0708/r7_anuga` (not in CI). |
| `test_c_reader.py:154` | `test_the_compiled_text_is_run_float_bit_for_bit` | expected | A C compiler `cc` (present in CI, so it runs there). |
| `test_c_loop_reader.py:84` | `test_the_compiled_text_is_the_assignment_list_of_chainProg_bit_for_bit` | expected | A C compiler `cc` (present in CI, so it runs there). |
| `test_c_loop_reader.py:92` | `test_a_changed_text_does_not_give_these_bits` | expected | A C compiler `cc` (present in CI, so it runs there). |
| `test_chain_drift.py:79` | `test_a_short_run_gives_the_recorded_numbers` | expected | A C compiler `cc` (present in CI, so it runs there). |
| `test_chain_drift.py:89` | `test_a_wrong_program_is_seen` | expected | A C compiler `cc` (present in CI, so it runs there). |
| `test_chain_drift.py:103` | `test_after_enough_rounds_only_even_or_odd_matters` | expected | A C compiler `cc` (present in CI, so it runs there). |
| `test_chain_iterates.py:72` | `test_the_changed_programs_give_the_same_bits` | expected | A C compiler `cc` (present in CI, so it runs there). |
| `test_chain_iterates.py:78` | `test_a_small_case_gives_the_recorded_numbers` | expected | A C compiler `cc` (present in CI, so it runs there). |
| `test_commits_on_history.py:184` | `test_a_missing_commit_fails_unless_listed` | other | Shallow clone only: there a missing object may be an unfetched old commit, so the check proves nothing. Never fires in CI. |
| `test_commits_on_history.py:214` | `test_newly_scanned_types_are_judged_on_prose_only` | other | Shallow clone only, same reason. Never fires in CI. |
| `test_convexity_assumption.py:79` | `test_a_non_convex_flux_is_not_verified_to_select_the_entropy_solution` | other | Strict xfail: pins a known open fault (docs/FAULTS.md, 2026-11-30: the entropy-solution claim checks no convexity of the flux; the fix waits for the next real Lean measurement). Strict, so it turns into a failure the day the fault is fixed and the mark must be removed. |
| `test_depth_induction.py:58` | `needs_lean` | expected | No Lean/lake or no Mathlib build in `lean/.lake` (CI has none): runs `lake env lean` on the standalone depth-induction files under `research/next-paper/depth-induction/`. Without Lean the same file checks that they are what `assemble.py` writes from the specs and that the closed files start with the accepted one-step source (`test_files_are_what_assemble_writes`, `test_closed_files_start_with_the_accepted_one_step_source`). |
| `test_ec_s4_differential.py:133` | `needs_julia` | expected | No Julia binary (CI has none). |
| `test_ec_s4_heldout.py:216` | `test_registry_regenerates` | expected | The Julia General registry clone in `office-persist` (not in CI). |
| `test_ec_s4_heldout.py:219` | `test_registry_regenerates` | expected | That clone exists but is not at the recorded commit: a local upstream clone, not part of the repo. |
| `test_ec_s4_heldout.py:224` | `test_listings_regenerate` | expected | The held-out upstream clones in `office-persist` (not in CI). |
| `test_ec_s4_run14.py:44` | `needs_julia` | expected | No Julia binary (CI has none). |
| `test_ec_s4_run14.py:207` | `toy_run` | expected | No Julia binary (CI has none). |
| `test_ec_s4_truth_d.py:35` | `needs_julia` | expected | No Julia binary (CI has none). |
| `test_ec_s4_v4_a1_julia.py:118` | `test_rerun_matches_record` | expected | No Julia binary (CI has none). |
| `test_ec_s4_v4_a4.py:213` | `test_named_point_P_julia` | expected | No Julia binary (CI has none). |
| `test_ec_s4_v4_a2x.py:193` | `test_julia_live_rebound_index_throws` | expected | No Julia binary, or StaticArrays not loadable in its environment (CI has neither; the check needs the real package by design). |
| `test_ec_s4_v4_ix.py:214` | `test_julia_live_rebound_index_throws` | expected | No Julia binary, or StaticArrays not loadable in its environment (CI has neither; the check needs the real package by design). |
| `test_ec_s4_v4_a4v.py:141` | `test_sliver_point_takes_the_series_branch_in_julia` | expected | No Julia binary (CI has none); the check needs Julia 1.10.14 by design. |
| `test_ec_s4_v5_spike.py:119` | `needs_julia` | expected | No Julia binary, no StaticArrays depot under `office-persist/w0708`, or no Trixi.jl clone under `office-persist` (CI has none); the live IR-hash check needs all three by design. |
| `test_ec_s4_v5_spike.py:208` | `needs_julia113` | expected | No Julia 1.13.4 or h3 Trixi.jl environment under `office-persist/w0708` (reached through the `/tmp/w0708` link its manifest names), no Julia 1.10.14, or no Trixi.jl clone (CI has none); the live slice-equals-real check loads the real package by design. |
| `test_ec_s4_v5_s2.py:619` | `needs_julia113` | expected | No Julia 1.13.4 or h3 Trixi.jl environment under `office-persist/w0708` (reached through the `/tmp/w0708` link), no Julia 1.10.14, or no Trixi.jl clone (CI has none); the live check re-exports one key's IR from the real package on the pinned Julia by design. The committed exports are checked without Julia by the other tests of the file. |
| `test_ec_s4_v5_s2c.py:288` | `needs_julia113` | expected | No Julia 1.13.4 or h3 Trixi.jl environment under `office-persist/w0708` (CI has none); the live check re-runs the S2c BigFloat / Float64 sanity driver on the 1D Ranocha key and compares with the committed sanity rows. The bound itself never uses Julia: the committed bounds, verdicts and report are checked without Julia by the other tests of the file. |
| `test_ec_s4_v5_s2b.py:339` | `needs_julia113` | expected | No Julia 1.13.4 or h3 Trixi.jl environment under `office-persist/w0708` (reached through the `/tmp/w0708` link), no Julia 1.10.14, or no Trixi.jl clone (CI has none); the live checks re-run one key's line export and one Trixi key's Float64 differential on the pinned Julia by design. The committed lines, points and verdicts are checked without Julia by the other tests of the file (the verdicts are recomputed from the committed points). |
| `test_ec_s4_v4_a4l.py:172` | `test_julia_on_the_toys_main_read_wrongly` | expected | No Julia binary (CI has none); the committed record is checked before the skip, the rerun needs Julia 1.10.14 by design. |
| `test_ec_s4_v4_a4s.py:154` | `test_julia_on_the_boundary_toys` | expected | No Julia binary (CI has none); the committed record is checked before the skip, the rerun needs Julia 1.10.14 by design. |
| `test_ec_s4_v4_a6.py:285` | `test_julia_cross_check_live` | expected | No Julia binary (CI has none). |
| `test_ec_s4_v4_a6r2.py:168` | `test_julia_live_r2` | expected | No Julia binary (CI has none). |
| `test_ec_s4_v4_a6_which.py:123` | `test_which_harness_sees_the_dead_method_of_the_toys` | expected | No Julia binary (CI has none). |
| `test_ec_s4_v4_a6s.py:111` | `test_julia_live` | expected | No Julia binary (CI has none). |
| `test_ec_s4_v4_f5.py:229` | `test_julia_live_on_the_false_yes_toys` | expected | No Julia binary, or StaticArrays not loadable in its environment (CI has neither); the committed Julia record is checked by `test_julia_record` without Julia. |
| `test_ec_s4_v4_blind1.py:179` | `test_julia_live_on_blind_toys` | expected | No Julia binary, or StaticArrays not loadable in its environment (CI has neither); the committed Julia record is checked by `test_julia_record_explicit_outcomes` and `test_record_counts_and_rescoring` without Julia. |
| `test_ec_s4_v4_j0.py:239` | `test_julia_live_on_fixtures` | expected | No Julia binary, or StaticArrays not loadable in the J0 depot (CI has neither); the gate's cases are checked without Julia by the unit tests of the same file, and the J0 records by `test_records_by_sha256` and `test_rescoring_from_the_run_files_reproduces_the_report`. |
| `test_ec_s4_v4_j0.py:335` | `test_julia_env_live` | expected | No Julia binary, or StaticArrays not loadable in the J0 depot (CI has neither); the version every J0 row carries is checked without Julia by `test_julia_version_on_every_verdict`, and that the gate writes it by `test_gate_writes_the_version_into_every_new_result`. |
| `test_ec_s4_v4_j0.py:366` | `test_myvec_fragment_fails_in_every_include_order_live` | expected | No Julia binary, or StaticArrays not loadable in the J0 depot (CI has neither); that MyVec is defined in no file of the fragment, and the recorded load failure, are checked without Julia by `test_myvec_is_defined_in_no_file_of_the_fragment`. |
| `test_ec_s4_v4_r2_stored.py:265` | `test_j0_live_on_two_stored_cases` | expected | No Julia binary, or StaticArrays not loadable in the J0 depot (CI has neither); the round-2 stored J0 rows are checked without Julia by `test_j0_rows_are_every_yes_with_the_julia_version`, `test_julia_results_on_record_carry_their_environment` and `test_report_regenerates_from_the_run_files`. |
| `test_ec_s4_v4_r2_stored_j0b.py:142` | `test_live_julia_on_three_regenerated_normal_form_cases` | expected | No Julia binary, or StaticArrays not loadable in the J0 depot (CI has neither); J0b on the stored round 2 is checked without Julia by `test_report_regenerates_from_the_run_files`, `test_counts_are_the_recorded_ones` and `test_every_yes_row_once_with_its_own_stacks_call` (rescoring from the recorded Julia results). |
| `test_ec_s4_v4_j0b.py:196` | `test_julia_live_on_fixtures` | expected | No Julia binary, or StaticArrays not loadable in the J0 depot (CI has neither); J0b's gate cases are checked without Julia by the unit tests of the same file on the reader's real readings of the same fixtures, and J0's recorded rows by `test_j0_rows_reproduced_by_j0b_gate`. |
| `test_ec_s4_v4_a7.py:240` | `test_julia_live_on_a7_toys` | expected | No Julia binary, or StaticArrays not loadable in its environment (CI has neither); the committed Julia record is checked by `test_julia_record` without Julia. |
| `test_exec_r2_manifest.py:89` | `test_python_adapter_rerun_matches_committed_output` | expected | The route (b) venv under `/tmp/w0708` and bwrap (not in CI). |
| `test_exec_r2_manifest.py:94` | `test_python_adapter_rerun_matches_committed_output` | expected | The upstream source archive under `/tmp/w0708/src` (not in CI). |
| `test_frozen_paper.py:21` | `pytestmark` | other | Needs the git binary to build a scratch repository; git is always present in CI, so it never skips there. |
| `test_g1_member_r7.py:135` | `needs_r7` | expected | The round 7 Trixi.jl source tree (an upstream clone, not in CI). |
| `test_g1_writers_r7.py:185` | `test_built_folders_match_record_and_are_blind` | expected | The built inputs need a Trixi.jl clone (not in CI). |
| `test_g1_writers_r7.py:209` | `test_from_built_on_built_folders_gives_recorded_src` | expected | The same Trixi.jl-built inputs (not in CI). |
| `test_g1enc_prereg.py:83` | `test_held_file_matches_if_present` | other | The G1-enc referee's held files (answer key, generator, `v2/MANIFEST.json`) are not on main until the referee runs are done; PREREG.md section 9 pins each by sha256 and this test checks a file against its pin once it is published. Skips in CI until then, by design. |
| `test_g1enc_prereg.py:89` | `test_held_dir_matches_if_present` | other | The same for the held `v2/` bundles (one listing sha256 over the folder). Skips in CI until they are published. |
| `test_godunov_theorem.py:84` | `needs_lean` | expected | No Lean/lake or no Mathlib build in `lean/.lake` (CI has none): runs `check_godunov.py` on a copy of the Burgers spec with another `godunov` flux, which Lean must refuse. Without Lean the same file checks that the committed record of the accepted run is about the current spec, sources, toolchain and Mathlib pin, and lapses when one of them changes. |
| `test_imex_s2_harvest.py:210` | `test_reextraction_from_clones` | expected | The upstream clones of the imex_s2 repos (not in CI). |
| `test_imex_s2_inputs.py:232` | `test_committed_inputs_rebuilt_from_the_clones_at_the_record_commit` | expected | The upstream clones at the record commits (not in CI). |
| `test_iv_rounding.py:1430` | `test_assumption_line_counts_what_the_tests_check` | other | Fires only when tests of the file are deselected (it counts what the whole file ran). A full run, as in CI, never skips it. |
| `test_kernel.py:280` | `test_c_differential` | expected | A C compiler `cc` (present in CI, so it runs there). |
| `test_kernel.py:305` | `test_c_differential_catches_a_misordered_printer` | expected | A C compiler `cc` (present in CI). |
| `test_lean.py:698` | `needs_lean` | expected | No Lean/lake; `test_lean.py` is outside the CI command anyway. |
| `test_lean.py:1061` | `test_harten_builds_and_instances_use_standard_axioms` | expected | Runs `lake build`, which needs a local Mathlib build. |
| `test_lean.py:1096` | `test_burgers_o2_builds_and_instances_use_standard_axioms` | expected | Runs `lake build`, which needs a local Mathlib build. |
| `test_lean.py:1161` | `test_sw_hll_builds_and_instances_use_standard_axioms` | expected | Runs `lake build`, which needs a local Mathlib build. |
| `test_lean.py:1312` | `test_a_proof_text_cannot_change_a_later_statement` | expected | No `lean` binary. |
| `test_loader_v2.py:159` | `test_real_pygimli_v2_record_refused_by_round1_guards_with_stage_times_read` | expected | The pyGIMLi upstream clone under `/tmp/harvest/clones` (not in CI). |
| `test_loader_v2.py:162` | `test_real_pygimli_v2_record_refused_by_round1_guards_with_stage_times_read` | expected | The record commit is not in that upstream clone (an external repo, not this one's history). |
| `test_loader_v2.py:692` | `test_round1_typed_items_same_values_on_the_clone` | expected | The RootedTrees.jl upstream clone (not in CI). |
| `test_loader_v2.py:695` | `test_round1_typed_items_same_values_on_the_clone` | expected | The record commit is not in that upstream clone. |
| `test_loader_v2.py:1012` | `test_r56_real_pygimli_record_still_refused_by_round1_g3_with_g8_resolved` | expected | The pyGIMLi upstream clone (not in CI). |
| `test_loader_v2.py:1015` | `test_r56_real_pygimli_record_still_refused_by_round1_g3_with_g8_resolved` | expected | The record commit is not in that upstream clone. |
| `test_midpoint_rounding.py:97` | `test_compiled_c_is_run_float_bit_for_bit` | expected | A C compiler `cc` (present in CI, so it runs there). |
| `test_midpoint_rounding.py:106` | `test_observed_drift_is_below_the_proved_bound` | expected | A C compiler `cc` (present in CI, so it runs there). |
| `test_monotone_sharp.py:97` | `needs_lean` | expected | No Lean/lake (CI has no Lean): re-runs the Lean check of the sharpness theorem; the committed record (`parametric/burgers-rusanov-monotone-sharp.record.json`, Lean's answer of 2026-12-11 on lean-build) is checked without Lean by `test_the_record_is_what_the_checker_gives_now_and_lean_accepted_it`. |
| `test_mutation_holes.py:110` | `suite_fails_with` | other | The mutated line of a hole without a `resited` record is no longer in its file exactly once, so the mutant cannot be applied (a `resited` line not there exactly once fails in `resolve_resited` instead; both are found by their text, so line drift alone does neither). Kept as the guard for a future rewrite; the set of such holes is pinned by `test_the_holes_whose_line_moved_are_the_listed_ones` (`DRIFTED`), so a new drift fails there instead of skipping. Empty now: the three closed holes found drifted on 2026-12-11 (checks.py:428, limiters.py:619, ssp.py:628) were re-derived on the current code (`resited` in `benchmark/mutation/survivors_posthoc.json`: checks.py:844:87, replay.py:64:60, ssp.py:689:12, at 655:12 until the ssp_linear coefficient-sum guard moved it on 2026-12-17) and their closing tests kill them there, so this skip fires for no hole. |
| `test_mutation_holes.py:173` | `test_hole` | other | Strict xfail with `raises=StillOpen`: one per open mutation hole (one now), so a hole that gets closed fails until it moves to `closed_since`. |
| `test_mutation_tool.py:152` | `test_the_plan_was_committed_before_the_results` | other | Shallow clone only. Never fires in CI. |
| `test_outside_heldout.py:74` | `test_stored_verdicts_are_what_the_checker_gives_now` | other | Skips whenever `physverify/` or `lean/` differ from the held-out pin, which is the normal state on main (so it skips in CI). By design: the verdicts belong to the pin, and `test_heldout_record_is_intact` checks them by sha256. Rescoring with today's checker would test something else. |
| `test_paper_numbers.py:1855` | `test_every_commit_the_paper_names_is_an_ancestor_of_head` | other | Shallow clone only. Never fires in CI. |
| `test_paper_numbers.py:3151` | `test_outside_set_two_was_scored_at_a_pin_with_a_kind_added_after_its_freeze` | other | Shallow clone only. Until 2026-12-11 it also skipped when commit 63337e1 was missing; that case now fails (`assert_on_history`). |
| `test_paper_numbers.py:3780` | `test_the_timeline_is_the_record` | other | Shallow clone only. Never fires in CI. |
| `test_pipeline.py:222` | `test_the_chain_is_complete_when_every_theorem_is_accepted_and_the_c_test_passes` | expected | A C compiler `cc` (present in CI, so it runs there). |
| `test_pipeline.py:255` | `test_c_matches_the_python_doubles_bit_for_bit` | expected | A C compiler `cc` (present in CI, so it runs there). |
| `test_pipeline_chain.py:32` | `needs_cc` | expected | A C compiler `cc` (present in CI, so it runs there). |
| `test_pipeline_quartic.py:208` | `test_c_matches_the_python_doubles_bit_for_bit` | expected | A C compiler `cc` (present in CI, so it runs there). |
| `test_population_r4.py:153` | `julia` | expected | The pinned Julia binary (not in CI). |
| `test_prereg_layout.py:125` | `_require_history` | other | Shallow clone only (the add-once history of `benchmark/prereg/`). Never fires in CI. |
| `test_probe_g1_member_r7.py:231` | `fake_run` | expected | The probe's Julia (not in CI). |
| `test_quartic_rounding.py:108` | `test_compiled_c_is_run_float_bit_for_bit` | expected | A C compiler `cc` (present in CI, so it runs there). |
| `test_quartic_rounding.py:119` | `test_observed_drift_is_below_the_proved_bound` | expected | A C compiler `cc` (present in CI, so it runs there). |
| `test_r4_exactnum.py:31` | `test_exactnum_negative_checks` | expected | Route (b) Julia (not in CI). |
| `test_r4_iib_muladd.py:30` | `test_form_muladd_checks` | expected | Route (b) Julia (not in CI). |
| `test_run_r5.py:766` | `test_dev_halfheun_probe` | expected | bwrap, `/tmp/w0708` and the worktree venv (not in CI). |
| `test_s13_amend_c.py:61` | `_line_commit` | other | Shallow clone only; the test fails in a full clone (`pytest.fail` right after). |
| `test_s13_amend_d.py:67` | `_line_commit` | other | Shallow clone only; fails in a full clone. |
| `test_s13_pin_population.py:91` | `_line_commit` | other | Shallow clone only; fails in a full clone. |
| `test_step_choice.py:164` | `test_the_chain_is_complete_when_every_theorem_is_accepted` | expected | A C compiler `cc` (present in CI, so it runs there). |
| `test_stepmap_julia.py:122` | `test_julia_fixtures` | expected | Route (b) Julia (not in CI). |
| `test_stepmap_julia.py:136` | `test_julia_mutant_list_regenerates` | expected | Julia and the pinned ClimaTimeSteppers source under `/tmp/w0708` (not in CI). |
| `test_stepmap_layer2.py:64` | `test_pygimli_order3_consistent_with_1_on_forced` | expected | The route (b) venv and pyGIMLi source under `/tmp/w0708` (not in CI). |
| `test_stepmap_population.py:136` | `test_rerun_is_byte_identical` | expected | The upstream clones and Julia (not in CI). |
| `test_stepmap_soundness.py:149` | `test_mutant_list_regenerates` | expected | The pinned pyGIMLi and MOOSE sources under `/tmp/w0708` (not in CI). |
| `test_venv_py_freeze_r7.py:21` | `live` | expected | `/tmp/w0708/venv-py` (not in CI). |
| `test_venv_py_freeze_r7.py:45` | `test_live_interpreter_equals_committed` | other | The system python3.12 behind venv-py was rebuilt after the freeze, so the frozen interpreter is no longer installed and its sha256 cannot be rechecked. Fires only when `sys.version` differs from the committed string; the same version with a different binary fails. |

## Converted on 2026-12-11: these now fail where they used to skip

What each of these depends on is on main: a tracked file, a declared dependency, or a commit of main's history
(which CI fetches). "History" rows now call `assert_on_history` / `fail_unless_shallow`, so they skip only in a
shallow clone.

| Was | Depends on | Now |
|---|---|---|
| `conftest.py` `scored_tree`: skip if git cannot run or SCORED_COMMIT is missing | history | `assert_on_history(SCORED_COMMIT)` |
| `test_policy_dev_round2.py` `_at_scored_commit`: same two skips | history | `assert_on_history` |
| `test_differential.py` `test_the_full_preregistration_is_added_before_the_first_full_results`: skip if `git log` finds no add | history | `fail_unless_shallow` |
| `test_differential.py` `_kinds_at`: skip if `git show` fails | history | `assert_on_history` + assert |
| `test_differential.py` two live-solver tests: skip if z3 / cvc5 not importable | dev dependency group (`uv sync` installs it) | assert importable |
| `test_differential_fix1.py` `test_the_preregistration_is_committed_before_any_code_change_of_the_branch`: bare `return` when no commit adds PREREG_FIX1.md | history | `fail_unless_shallow` |
| `test_empty_set_sweep.py` `now`, `test_empty_set_sweep_v4.py` `now` and `test_the_empty_stencil_and_stages_of_the_new_kinds_at_the_v4_pin`: skip without the pin | history | `assert_on_history` |
| `test_frozen_pin_layer_b.py` `needs_history` (skipif on `cat-file`) | history | fixture calling `assert_on_history` |
| `test_irk_recheck_agreement.py`, `test_ls_recheck_agreement.py`: skip if `git show` of the old file fails | history | `show_on_history` |
| `test_measure_lean_carry.py` `test_the_measured_run_has_a_twin_on_main`: skip without 0830584 | history | `assert_on_history` |
| `test_run_later.py` `needs_pin`, `scored`, `test_lean_key_at_the_pin_is_the_stores_key`: skip without the pin commits | history | fixture / `assert_on_history` |
| `test_run_later.py` `test_the_types_of_the_bound_keys`: skip if docs/spec-format.md has no `### 3.1 CFL keys` | tracked file | assert the section is there |
| `test_spec_format_doc.py`, `test_reconstruction_spec_format_doc.py` (4 sites): skip without the pin | history | `_require_pin` -> `assert_on_history` |
| `test_soundness_amendments.py` `test_apply_without_sentences...`: skip if the dev pin's checker commit is missing | history | `assert_on_history` + assert the file is there |
| `test_soundness_amendments.py` `test_results_dev_amended_page_is_what_the_script_writes`: skip if RESULTS_dev_amended.md is absent | tracked file | assert |
| `test_dev_pin.py`: skip if DEV_PIN.md is not committed | tracked file | assert |
| `test_dev_p.py` `needs_verdicts` (2 tests): skipif the dev verdict files are absent | tracked files | marker removed; `test_the_dev_verdict_files_are_committed` |
| `test_anuga_ct_r7_step4.py` `test_controls_generator_check`: skip if CONTROLS_R7.json is absent | tracked file | assert |
| `test_anuga_ct_r7_phase_b.py`: two skipifs on `have_history()`, and `test_generator_check` quietly running `--no-git` without it | history | `_history` fixture (`fail_unless_shallow`); `--check` always with git |
| `test_anuga_ct_r7.py` `test_wheel_check_git_tree`: skipif no git | git (the repo cannot be checked out without it) | marker removed |
| `test_exec_spike.py` `test_results_json_population`: bare `return` if results.json is absent | tracked file | assert |
| `test_imex_s2_reconcile.py` `test_real_outputs`: skip without the triage outputs; RECONCILED.{json,md} compared only if present | tracked files | assert all are there |
| `test_claims_r5_docs.py` two skipifs on the docs bundles | tracked files | assert |
| `test_name_in_code_invariance.py`: skip per collected record with no `name_in_code` (18 of 31) | data | parametrized over the 13 records that have one; counts pinned by `test_some_committed_records_have_a_name_in_code` |
| `test_replay.py`: skip if `ssp.method_K` does not support a parametrized method | module in the repo | no guard (all three are supported) |
| `test_stencil_box_tvd.py`: skip if a shift leaves -3..3 | the parametrization | assert (it never fired) |

## Guarded asserts and branches reviewed, not skips

The meta-test does not read these (they are ordinary branches); they were checked by hand on 2026-12-11.

- `test_p2_crossfamily_step3.py`: checked an entry's index row only if the untracked `benchmark/prereg/INDEX.md`
  existed, so CI never ran it. **Fixed separately** (another branch); not touched here.
- `test_r4_report_rules.py` `test_round3_report_regenerates_byte_identical`: compares HANDCHECK.md only when the run's
  source trees under `/tmp/w0708/h3` exist (it quotes their lines). Expected: an upstream tree, not in CI.
- `test_outside_v3_scores.py` `test_specs_and_sensitivity_equal_the_translation_commit_which_precedes_the_first_run`:
  compares trees of the recorded pre-rebase commit only if that commit is in the clone. Kept: it is by definition
  not on main's history (a rebase replaced it); the translation commit on main is checked unconditionally above it.
- `test_collected_outputs.py`, `test_extracted_outputs.py` (`if escapes.exists()`), `test_run_later.py`
  (`if rule_file.is_file() ...`): if/else with asserts on both sides, not skips.
- `test_exact_decimals.py` `test_no_pinned_spec_has_a_json_float`: `continue` on absent spec files, but the count of
  specs read is pinned (`seen == 27`), so a missing file fails.
