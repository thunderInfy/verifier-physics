# Test-suite audit: proposal (nothing deleted, moved or edited)

Audit of `tests/` at `cc5c40e9` (2026-12-14). 9,480 collected tests in 325 files (`test_lean.py` is excluded from
CI and the gate and is not costed). Every number is labelled **measured** (and how) or **estimated**.

## Summary

CI time is the time of the pytest step of the `tests` workflow on the gate run of this exact commit
(`gate/w1377`, run 49268865785): **1,040 s, measured** by CI's clock. Over the last 37 successful runs the step took
653 to 1,211 s (median 837 s, measured; `ci_runs.tsv`). Per-test CI seconds are **estimated**: each CI progress line
(72 tests) is measured, and its time is split over its tests by their junit times on this VM (`ci_align.py`).

| Option | Tests | Files | CI s now | CI s after (est.) | What loses protection |
|---|---:|---:|---:|---:|---|
| a. Remove SUPERSEDED / DUP | 0 | 0 | 0 | 0 | Nothing. The 3 removals first proposed were all withdrawn on review. |
| b. Fold parametrisations into loops; merge near-duplicates | 1,894 | 10 | 1.5 | ~0.3 | Nothing, if the asserts Codex listed move first (2 rows). Per-case failure ids become one failure per loop. |
| c. Hash manifest for static record tests | 26 | 13 | 0.1 | ~0.05 | Per-number failure messages, and re-validation of the record's internal arithmetic when a record is deliberately refreshed. |
| d. Opt-in `slow` tier, path-triggered at merge plus nightly | 90 | 14 | 182.5 | ~58 per merge on average (0 when no trigger path is touched; 182.5 when one is) | Merge-time detection of a change that breaks a finished experiment's rerun **without** touching `physverify/`, `schemes/`, `tools/`, the lock files or that experiment's `benchmark/` dir. That is caught by the nightly run within 24 h. |
| d2. Also the `r2_stored_j0b` regeneration (team's call) | 2 + fixture | 1 | 27.5 | ~0 (on top of d) | The paper-cited `test_counts_are_the_recorded_ones` would read the committed sha-pinned `j0b_r2.json` instead of a fresh rescoring. |
| e1. Shard CI into N=4 jobs by measured file time | all | all | 1,040 | ~285 wall | Nothing. Runner-minutes rise ~7% (free for a public repo). |
| e2. `pytest-xdist -n 4` in one job | all | all | 1,040 | ~300 to 740 (est.; VM measured 1.42x under shared load) | Nothing, but a wall-clock assert (`test_imex_box.py`) failed under contention on the VM. |
| **d + e1** | | | 1,040 | **~240 wall** (no trigger) to ~285 (trigger) | As for d. |

Bottom line: **test count is not the cost.** The 1,894 cases of option b take 1.5 s of CI. Half the CI time is spent
in 43 single tests (0.5% of tests, measured on the VM). Almost all of those are reruns or regenerations that guard
a paper number, a fault fix or a preregistered record. Cutting tests buys little. Sharding (e1) buys the most and
costs no protection. The tier (d) adds a further ~10%.

## Shape of the run

Full run on this VM, detached, `uv run pytest -q -p no:cacheprovider tests/ --ignore=tests/test_lean.py
--durations=0 --junitxml=/tmp/ta-junit.xml`. Result (**measured**): 9,452 passed, 24 skipped, 2 xfailed, 2 failed in
3,515 s (58 min 45 s wall). The VM was loaded by other work during the run: my own classification sessions and other
workers (load average 5 to 10 at times). Absolute VM seconds are therefore high. VM/CI ratio is 3.3; use ratios.
The 2 failures (`test_anuga_ct_r7.py::test_helpers_fresh_build_matches`,
`test_anuga_ct_r7_phase_a.py::test_phase_a_fresh_run_against_shipped_wheel`) are the round-7 fresh-run tests that
depend on this VM's `/tmp/w0708` toolchain and also fail on main here. CI skips them.

Collection alone (`uv run pytest --collect-only -q tests/ --ignore=tests/test_lean.py`): **35.7 s wall, measured**
while the full run was also going. On CI, the first progress line came 17 s after the step started (collection
plus 72 tests, measured).

| Share of summed junit time (VM, 3,466 s) | Files | Tests (by file) | Single tests that make it up |
|---|---:|---:|---:|
| 50% | 14 (4.3%) | 763 | 43 (0.5%) |
| 80% | 49 (15%) | 1,732 | 207 (2.2%) |
| 95% | 111 (34%) | 3,916 | 770 (8.1%) |

CI skipped 101 tests and this VM 24. The 77 tests that run here but not in CI are the Julia, `/tmp/w0708` and
clone-dependent ones (`tests/SKIPS.md`, class "expected"). `ci_tests.csv` has every test's CI outcome, aligned
character by character with the collection order. Both xfails and all 24 VM skips land on the right ids, so the
alignment checks out.

Top files by CI time (estimated per file; the full lists are in `shape.txt`, sorted by VM time and by test count):

| CI s | VM s | Tests | File | Category of its heavy test(s) |
|---:|---:|---:|---|---|
| 102.2 | 443.2 | 54 | `test_sign_cover.py` | CLAIM (workshop paper's `p1.assure.*` numbers) |
| 97.0 | 261.6 | 102 | `test_paper_numbers.py` | CLAIM (numbers.tex regenerates) |
| 68.0 | 202.1 | 82 | `test_partial_domain.py` | CLAIM/FAULT (paper says the table "fails today on any such cell") |
| 50.6 | 102.7 | 92 | `test_division_by_zero.py` | FAULT (FAULTS.md, 2026-11-29) and paper-cited |
| 44.2 | 117.2 | 66 | `test_mutation_holes.py` | FAULT (closed mutation holes stay closed) → tier d |
| 41.4 | 140.0 | 21 | `test_ec_s4_v5_s2b.py` | PREREG (v5 rerun, unpublished) → tier d |
| 34.0 | 72.0 | 37 | `test_empty_set_sweep.py` | FAULT (empty-range sweep, working tree) |
| 28.0 | 67.1 | 6 | `test_ec_s4_v4_r2_stored_j0b.py` | PREREG + paper-cited → d2 only |
| 25.0 | 53.0 | 7 | `test_empty_set_sweep_v4.py` | sweep at the v4 pin → tier d |
| 20.3 | 43.0 | 7 | `test_imex_s3_rerun_tie.py` | PREREG rerun → tier d |
| 19.9 | 33.3 | 5 | `test_commits_on_history.py` | FAULT (history guard) |
| 17.5 | 54.0 | 159 | `test_run_later.py` | CORE |

By category (CI s, estimated; `options.txt`): CLAIM 375 (36%), CORE 293 (28%), FAULT 196 (19%), PREREG 155 (15%),
RECORD 13 (1%), DUP 8 (1%). The cut-candidate categories (RECORD, DUP, SUPERSEDED) hold 2% of CI time between them.

Top files by test count: `test_crosscheck_ls.py` 1,119 tests in 3.1 s VM, `test_carry_rule.py` 553 in 5.9 s,
`test_typed_entry_v2.py` 399 in 0.5 s. Large parametrisations are cheap here.

## How the files were classified

- `classification.csv`: one row per file, or per test group where a file mixes categories (488 rows, all 326 files).
  Columns: category, what it guards, evidence path, proposed action, measured tests and seconds, estimated saving,
  the Codex verdict and the resolution. Six read-only sessions (Claude, same model as this worker) each read a slice
  of the files: test bodies, docstrings, the records they read, and greps of `docs/`, `papers/`, `benchmark/`,
  `research/`. I then re-read every proposed removal and the largest proposals myself. `refs.csv` (from `refs.py`)
  counts where each test file is named outside `tests/`. 86 files are named nowhere, but most of those still pin
  a record that a prereg or paper uses (`classification.csv` says which).
- 53 test files have tests cited by a paper's reproducibility markers (`tests/X.py::name` in `papers/*/*.tex`).
  `test_paper_numbers.py::test_every_repro_target_resolves` fails if one goes, so none is proposed for removal.
- Rows per category (final): PREREG 163, CORE 138, CLAIM 78, FAULT 44, RECORD 37, DUP 28, SUPERSEDED 0. No v4
  step is superseded by v5 in the sense of the brief: the scheme-claims paper still cites v4 (faults 8 to 12, J0,
  J0b) and no paper mentions v5. The one row first marked SUPERSEDED (`test_exec_spike.py` probe tests) is now
  CLAIM, because the artifact-harvest paper prints the spike's numbers.

## Option a: remove SUPERSEDED / DUP outright: nothing

Three removals were proposed during classification. All were withdrawn after reading the bodies:

| Test | Proposed because | Why it stays |
|---|---|---|
| `test_claims_r5_docs.py::test_committed_bundles_match_their_manifests` | `test_claims_r5_inputs.py` hashes the same bundle bytes | Not a literal duplicate. Only this test fails on an extra bundle directory, a change to `CAP_BYTES` or to the exclusion rules. |
| `test_ec_s4_v4_j0_cases.py::test_paper_numbers_print_these_counts` | `test_paper_numbers::test_j0_counts_cases_and_round_two_is_stored` pins the same counts | That test omits the printed row counts 2,436, 358 and 103 (in the paper). Moved to option b: merge **after** moving those three asserts. Codex agrees. |
| `test_exec_spike.py::test_probe_reads_shu_osher_and_butcher_exactly`, `::test_probe_keeps_float_literals_as_binary_values` | probe superseded by `exec_r2/probe.py` | The artifact-harvest paper prints the EXPLORATORY spike's numbers (`spikeArtifacts`, ... in its numbers.tex), produced by this probe. Cheap. Separate follow-up that adds coverage: test `exec_r2/probe.py`, which has no unit test. |

## Option b: fold parametrisations, merge near-duplicates

Every row keeps every assertion. The saving is pytest's per-item overhead: **1.2 s of CI, estimated**. Do this for
readability of `-q` output and the test count, not for time.

| Test | Items | CI s | Change | Guards / why nothing is lost |
|---|---:|---:|---|---|
| `test_crosscheck_ls.py::test_mutant_is_one_allowed_edit` | 1,109 | 0.47 | one test looping over all mutant items, via a per-item helper; the current early `return`s must not end the loop (Codex) | `items.jsonl` is sha-pinned and rebuilt byte for byte by two tests in the same file. Development set, cited by no paper or prereg. |
| `test_carry_rule.py::test_every_row_is_what_the_search_over_finite_models_gives` | 528 | 0.54 | one looping test | READING_POLICY_PREREG requires every row to be checked: loop, do not thin. |
| `test_typed_entry_v2.py::test_same_value_as_v1` | 220 | 0.13 | loop over the 4 languages inside one test per v1 string | No v1 string has a language-dependent form, so all 4x55 checks stay. |
| `test_artifact_harvest_hits.py::test_repository_record` | 30 | 0.03 | one loop | Same checks. The paper's 1,568 T regions come from these records. |
| `test_ec_s4_v4_j0_cases.py::test_paper_numbers_print_these_counts` | 1 | 0.23 | into `test_paper_numbers.py::test_j0_counts_cases_and_round_two_is_stored` after moving the asserts for 2,436 / 358 / 103 | Paper numbers stay pinned literally. |
| `test_anuga_ct_r7.py` toy-reference + demo tests | 2 | 0.07 | fold the flag test into `--check` after moving both success-flag asserts and the "exactly five mutant rows" assert (Codex); keep both `tests/SKIPS.md` rows in step | PREREG_R7 names MUTATION_DEMO_R7. Skipped in CI, so no CI saving. |
| `test_anuga_ct_r7_step4.py::test_controls_behave_and_fail_with_their_rule_off` | 1 | 0.03 | into `test_controls_generator_check` after moving the per-control asserts (Codex) | PREREG_R7 item 5 |
| `test_adapters_r5_dev.py::test_dry_run_attempt1_unpacks_byte_identical` | 1 | 0.03 | into the queue test that unpacks the same dry run | Same three files compared byte for byte (Codex OK) |
| `test_ec_s4_v4_a2.py::test_reader_trees_untouched` | 1 | 0.02 | into `test_ec_s4_v4_a1.py::test_reader_trees_untouched` | Same two tree digests (Codex OK) |
| `test_outside_v2_pin.py::test_items_byte_identical_to_freeze` | 1 | 0.00 | into `test_outside_v2_scores.py::test_readings_and_items_on_disk_are_frozen` | Same bytes (Codex verified the blob hash). Keep both **files**: `tools/mutate.py` and the mutation plan select them by name. |

Thinning to a branch-covering subset, rather than looping, would also save almost nothing (all four large
parametrisations together take 1.2 s of CI). The heavy parametrisations that cost time are `test_partial_domain_table`
(48 cases, 59 s CI) and `test_identically_zero_denominator_is_never_decided` (84 cases, 35 s CI). Neither can be thinned:
the paper states the first holds "on any such cell" and prints the size of the second's table.

## Option c: one sha256 manifest test for static record tests

13 rows, 26 tests, **0.1 s of CI** (measured VM 0.3 s). No time to gain. The only gain is fewer tests. The loss is
the per-number error message, and the check that a record's own numbers add up when someone deliberately
regenerates it. Codex marked these OK because they read frozen bytes only: the STEP 2 and mutation-record tests of
`test_ec_s4_v4{,_a1,_a1_r3,_a2,_a2x,_a3,_a4l,_a4s,_a4v,_a6,_a6r2,_a6s}.py`, and
`test_structure_s0_grep_count.py`'s two count tests. The manifest must list every file they read (Codex names the ones
easy to miss: `reader_tests.json`, `STEP2.md`, `nb_type_open_a4l_only.json`, the prefix files outside `out/r3/`).
Several STEP2 reports say "this test pins these results", so those sentences would need a note. **My
recommendation: don't do c.** It saves no time and loses diagnostics.

Withdrawn from c after Codex (they run live code, not just bytes): `test_ec_s4_v4_a4.py` /
`test_ec_s4_v4_a4n.py` STEP 2 (live `c3_summary`), `test_env_rebuild_r7.py`, `test_exec_spike.py` population,
`test_imex_s3_ssp433_edge.py`, `test_ood_other_r5.py`, `test_shape_tabulation.py`.

## Option d: an opt-in `slow` tier

Precedent: the `lean` marker in `pyproject.toml`. CI does not run those tests at all, and `test_lean.py` is
`--ignore`d. A tier nobody runs rots, so the proposal comes with its triggers:

1. A `slow` marker on the 90 tests below, excluded from the default command with `-m "not slow"`.
2. **At merge**: the gate also runs `-m slow` when the merge's diff touches `physverify/`, `schemes/`, `tools/`,
   `pyproject.toml`, `uv.lock`, `tests/conftest.py`, `.github/workflows/`, the test's own file, or the test's own
   experiment directory (column "own trigger"). This can be one extra step in the workflow, using `git diff
   --name-only` against the merge base.
3. **Nightly**: a scheduled workflow (`on: schedule`) runs the whole tier on main. A failure there alerts like a red
   gate run.
4. **Before a paper freeze** (anything that writes a `FROZEN` file or re-pins a paper): the full tier, by hand or
   with `workflow_dispatch`.

None of these 90 tests is cited by a paper's reproducibility marker (checked against all `tests/...::name` markers
in `papers/`). All of them rerun a finished experiment's pipeline over committed inputs, and the committed record
itself stays pinned in the gate by the other tests of the same file.

| Test(s) | Tests | CI s | Category | Own trigger | Merges that would still run it (measured, 192 merges) | What still guards it in the gate |
|---|---:|---:|---|---|---:|---|
| `test_mutation_holes.py` closed/resited/open holes, mechanism, closing tests | 63 | 44.0 | FAULT | `benchmark/mutation/` + the 15 closing-test files | 18% | The closing tests themselves run in their own files on every merge. Only "the closing test still kills its mutant" moves. |
| `test_ec_s4_v5_s2b.py::test_trixi_verdicts_regenerate_without_julia` | 1 | 41.4 | PREREG | `benchmark/ec_s4/` | 51% | The committed Trixi rows and report (other tests of the file). v5 is unpublished. |
| `test_empty_set_sweep_v4.py::test_the_v4_table_is_what_the_sweep_gives_at_the_v4_pin` | 1 | 24.8 | FAULT | `benchmark/later_readings/` | 19% | `test_empty_set_sweep.py` (working-tree sweep of the earlier key file) stays. Any `physverify/` change triggers this one. |
| `test_imex_s3_rerun_tie.py::test_committed_json_matches_a_rerun` | 1 | 20.3 | PREREG | `benchmark/imex_s3/`, `benchmark/imex_s2/` | 28% | Record and input hashes (rest of the file) |
| `test_imex_s3_ladder_outputs.py::test_run_matches_a_rerun` | 1 | 14.1 | PREREG | `benchmark/imex_s3/` | 21% | LADDER_PLAN pins 7 module sha256s. Every stored certificate rechecks. |
| `test_ec_s4_review_r2.py::test_reader_subset_no_false_verdicts` | 1 | 11.4 | CORE | `benchmark/ec_s4/` | 51% | Committed verdicts (rest of the file) |
| `test_ec_s4_review_r2_batch_c.py::test_batch_c_subset_no_false_verdicts` | 1 | 10.2 | CORE | `benchmark/ec_s4/` | 51% | Same |
| `test_ec_s4_v5_s2.py::test_dev_table_rows_regenerate` | 1 | 4.3 | RECORD | `benchmark/ec_s4/` | 51% | Dev table bytes |
| `test_round1_runner.py`, `test_round1_report_followup.py` (all) | 16 | 4.2 | RECORD | `benchmark/artifact_harvest/` | 18% | The runner is sha-pinned by prereg (`test_extraction_pins.py`). The paper's round-1 numbers come from the committed JSON. |
| `test_ls_recheck_agreement.py::test_both_rechecks_give_the_committed_outcomes_on_a_fixed_part` | 1 | 2.9 | RECORD | `benchmark/crosscheck_ls/` | 18% | The 9 door samples and the planted-fault test stay. |
| `test_ec_s4_v4_j0.py`, `_j0b.py` rescoring | 2 | 3.5 | PREREG | `benchmark/ec_s4/` | 51% | Outputs sha-pinned. Add a sha check of `j0_report.py` first. |
| `test_ec_s4_v4_blind1.py::test_live_reader_rerun_matches_record` | 1 | 1.4 | PREREG | `benchmark/ec_s4/` | 51% | The 22/25 counts are pinned in 2 to 4 other places. |
| **total** | **90** | **182.5** | | | | expected saving **~124 s per merge** (`merge_paths.txt`, estimate) |

"Merges" are the 192 successful `gate/*` runs since 2026-12-09, each diffed against the previous merge on main
(`merge_paths.py`, measured). Over those merges: `physverify/` was touched by 10%, `tools/` 8%, BASE 18%,
`benchmark/` 75%, `papers/` 34%, `tests/` 76%. A whole-`benchmark/` or whole-`tests/` trigger would fire on most
merges, which is why the triggers are per experiment directory.

**d2 (team's call).** `test_ec_s4_v4_r2_stored_j0b.py`'s rescoring fixture costs 26 s of CI. It is shared with the
paper-cited `test_counts_are_the_recorded_ones`, so moving only the uncited tests would move the cost onto the cited
one. d2 moves the regeneration tests to the tier and makes the cited test read the committed, sha-pinned
`j0b_r2.json`, keeping its per-row checks and the markdown heading check (Codex: otherwise it LOSES those).
`tests/SKIPS.md` names these tests and needs its rows edited.

**Not proposed for the tier**, although heavy: `test_paper_numbers.py::test_numbers_tex_is_what_paper_numbers_gives_now`
(59 s), the `test_sign_cover.py` table tests (~80 s), `test_partial_domain_table` (59 s), the `test_division_by_zero`
repository scan, `test_empty_set_sweep.py`, and `test_commits_on_history.py`. Each guards a paper number or a fault
fix against changes that `benchmark/` and `papers/` merges, three quarters of all merges, can cause.

## Option e: run the same tests in parallel

The merge gate waits for the overall conclusion of the `tests` workflow run, so a matrix inside that workflow
still gates correctly. A failed shard fails the run.

### e1: sharding (a matrix of N jobs split by measured file time)

Greedy longest-first assignment of files to shards using CI seconds per file (`options.py`; **estimate**). Per-job
overhead is 25 s: 10 s measured from job start to pytest, plus ~15 s collection, estimated from CI's first progress
line.

| N | Slowest shard (est.) | Wall (est.) | Runner-minutes (est.) | With tier d off the run |
|---:|---:|---:|---:|---:|
| 1 | 1,040 s | 17.8 min | 17.8 | 14.7 min |
| 2 | 520 s | 9.1 min | 18.2 | 7.6 min |
| 4 | 260 s | 4.8 min | 19.0 | 4.0 min |
| 8 | 130 s | 2.6 min | 20.7 | |

The floor is the largest file: `test_sign_cover.py` (102 s CI), then `test_paper_numbers.py` (97 s). A standard tool
is `pytest-split` (`--splits N --group k`, reading a committed `.test_durations`). It assigns every collected test
to exactly one group, so a new file cannot be silently dropped, but the durations file needs refreshing now and
then. On the gate run of this commit the step took 1,040 s; the median over 37 runs is 837 s. Scale the table by
0.8 for a typical run. Each shard checks out with `fetch-depth: 0`: 3 s measured on the current job. The
session fixture `scored_tree` (a `git archive` of one commit) is built once per shard that uses it.

### e2: pytest-xdist

**Measured on this VM** with pytest-xdist 3.9.0 installed into the worktree's own `.venv` (no repo file changed):
`python -m pytest -q -p no:cacheprovider -n 4 --dist loadfile tests/ --ignore=tests/test_lean.py`.

| Run (same VM, same commit) | Wall | CPU used | Summed junit time | Result |
|---|---:|---:|---:|---|
| serial (the timed run above) | 58 min 45 s | ~1 core | 3,466 s | 2 failed (env) |
| `-n 4 --dist loadfile` | 41 min 23 s | 184% | 9,206 s (2.66x) | 3 failed: the 2 env ones and `test_imex_box.py::test_timing_degenerate_order3_six_stages` (38.1 s, limit 30 s) |

The VM is shared and its load was 5 to 10 during the run, so the 4 workers got under 2 cores between them. Each
test ran 2.66x slower and the speed-up was only 1.42x. On a dedicated 4-vCPU GitHub runner the speed-up should be
higher, but subprocess-heavy tests still oversubscribe the CPUs. **Estimate for CI: 1.4x to 3.5x, so 5 to 12 min.**
This one isn't measured; one trial run on a branch would settle it. xdist needs: `pytest-xdist` in the dev group
(uv.lock changes), and a decision on the wall-clock asserts (`test_imex_box.py` failed here under contention;
`test_rk_box.py`'s 30 s limit is the same kind). **Recommendation: prefer e1.** Shards are separate machines, so
there is no contention and no timing assert changes; the wall time is predictable from the measured file times.

### What could break in parallel (checked by grep)

- Fixed `/tmp` paths: 20 files name `/tmp/...`, but only as strings or read-only paths (`/tmp/w0708` toolchain,
  `/tmp/r6_rewrite_inputs` used as a label in generated text). No test writes a fixed `/tmp` path. Scratch goes to
  `tmp_path`.
- Git state: `test_spec_answer.py` runs `git worktree add` into `tmp_path` and removes it afterwards. Two at once
  can race on `.git/worktrees` locks. Same file for all, so `--dist loadfile` keeps it in one worker.
- Writes into the repo: none found outside `tmp_path`.
- Wall-clock asserts that may fail on a contended runner: `test_imex_box.py` (two timing tests,
  `< IMEX_MAX_SECONDS/4` and `/2`), `test_rk_box.py` (`LIMIT_SECONDS = 30`). Not an issue for e1, where one job runs
  serially as today.
- Session fixtures (`checked`, `scored_tree` in `conftest.py`) and module fixtures are rebuilt per worker or shard.
  The repeated cost is small for `loadfile` / file-level shards.
- Subprocess-heavy tests (`test_mutation_holes.py` runs a child pytest per hole; the `sign_cover table --check`
  subprocesses) use extra CPUs beyond the worker count.
- **Install xdist into the project venv** (a dev dependency), not with `uv run --with pytest-xdist`. Under `--with`,
  pytest runs from an overlay interpreter. Many tests start `sys.executable -S` or a cleaned environment
  (`run_later`, `no_answer_sweep`, `spec_answer`, the `*_spec_format_doc` pin checks, the empty-set sweeps), and in
  those children numpy and mpmath are missing. **Measured:** 32 such failures in a first `-n 4` run. The same
  tests fail serially under `--with` and pass in the project venv.

## Other no-loss savings found (not costed precisely; each is an estimate)

| Where | Today (CI s) | Idea |
|---|---:|---|
| `test_commits_on_history.py` | 19.9 | `_tracked_texts()` is read uncached by 3 tests. Cache it once per session. |
| `test_empty_set_sweep.py` + `_v4.py` | 59 | Both sweep the working tree. One shared sweep (agent's reading of both files) would save one of them. |
| `test_rk_box.py` + `test_rk_box_implicit.py` | 3.5 | The byte-for-byte regression reruns the same 24 `rk_box.order` cases. |
| `test_sign_cover.py` | 102 | The module fixture `harten_all` (in-process, 26.5 s CI) and the pinned-run `table --check` subprocess (26.5 s CI) appear to do the same whole-domain Harten work. Unverified. |
| CI `on: push` to main | +1 run per merge | Each merge runs the workflow twice on the same SHA: `gate/<id>` and the push to main. Costs runner minutes, not latency. |

## Codex cross-check of the removal list (options a, b, c)

- Command: `codex exec -c model_reasoning_effort="high" "<prompt>"` in this worktree. Model **gpt-6.3-astra**
  (from the session header in its log), effort **high**, Codex CLI v0.177.3. Prompt verbatim: `codex_prompt.txt`.
  Answer verbatim: `codex_crosscheck.md`.
- Input: `crosscheck_list.csv` (file, tests, proposed action; 56 rows). It held no reasoning. **Caveat:** Codex
  also opened `classification_rows.csv` in the same directory, which holds our notes (its "Other findings" cite
  it), so its read was not fully blind to our reasoning.
- Result: **20 OK, 36 LOSES, 0 UNSURE.** Every LOSES was accepted. 33 rows were withdrawn to keep. In 3 (the J0
  printed counts and the two ANUGA merges) the merge now requires moving the named asserts first. No disagreement
  was resolved against Codex.
- The biggest class of LOSES: I had marked 13 per-file "prereg entry text" rows (`test_ec_s4_v4*`) as duplicates of
  `test_prereg_layout.py::test_entries_are_never_edited_renamed_or_deleted`. Codex showed that the layout test only
  checks history immutability (and is skipped in a shallow clone). The per-file tests check each entry's own sha256,
  toy ids, rules and links to earlier entries. The same applies to the 5 section-13 tests I had proposed folding
  into `test_s13_amend_d.py`.

| Test(s) | Proposed | Codex: what would be lost | Resolution |
|---|---|---|---|
| `test_agreement_round2_excl.py` test_pinned_script_sha256_unchanged | merge-into | The target checks the latest preregistration pin | withdrawn: keep |
| `test_anuga_ct_r7.py` test_harness_c_toy_reference_passes_and_every_mutant_fail... | merge-into | `--check` reruns the demo and compares the records, but does not require both success flags or exactly five mutant rows | merge only after moving the named asserts |
| `test_anuga_ct_r7_step4.py` test_controls_behave_and_fail_with_their_rule_off | merge-into | The generator checks fresh equality and aggregate success | merge only after moving the named asserts |
| `test_delegate_sample.py` test_rerun_is_byte_identical | merge-into | In-process serialization does not exercise isolated Python startup, CLI argument parsing, `--out`, writing the requested file or subprocess success | withdrawn: keep |
| `test_ec_s4_v4.py` test_entry_comes_first_and_says_what_was_decided | merge-into | History immutability does not check the A5 heading, decision order, judgment-based 0.25 correction, MuladdMacro decision, 256-bit decision or all 23 toy identifiers. | withdrawn: keep |
| `test_ec_s4_v4.py` test_frozen_reader_untouched_and_v4_is_a_separate_tree | merge-into | A1 pins the two main tree hashes, but omits the A3′ tree, the seven unchanged modules' explicit comparison and the assertion that v4's A2 scanner imports frozen `ec_jl` | withdrawn: keep |
| `test_ec_s4_v4.py` test_no_false_verdict_on_a5_toys | merge-into | The match test checks expected verdicts and manifest tags, but `RT.checks` never checks `recheck_ok` | withdrawn: keep |
| `test_ec_s4_v4_a1.py` test_entry_first_line_and_toys, test_round2_entry_names_t... | merge-into | Loses A1 and round-2 toy names, survivor-to-toy promises, closed macro allowlist, sealed batch E, kill criterion and the check that round 2 quotes round 1's actual hash | withdrawn: keep |
| `test_ec_s4_v4_a2.py` test_entries | merge-into | Loses a fixed A2 entry digest, toy IDs, fragment/G0/tree rules, clarification-to-original hash link and explicit index membership | withdrawn: keep |
| `test_ec_s4_v4_a2x.py` test_entries | merge-into | Loses the original amendment SHA, the W5b correction and B11–B15 extension checks | withdrawn: keep |
| `test_ec_s4_v4_a3.py` test_entry, test_reader_trees_untouched | merge-into | A1 covers the tree digests and thereby the absence of `evalpoly_sum.py` | withdrawn: keep |
| `test_ec_s4_v4_a4.py` test_entry, test_reader_trees_untouched | merge-into | Loses A4's fixed entry SHA, toy list, VERIFIED-UNDER, G0, series-branch, reporting and coverage/tightening requirements | withdrawn: keep |
| `test_ec_s4_v4_a4.py` test_step2_record_a4, test_a4_mutation_record | hash-manifest | Live `step2_a4.c3_summary` execution checks six zero-error counters on 189 rows, including conditional `VERIFIED-UNDER` soundness | withdrawn: keep |
| `test_ec_s4_v4_a4l.py` test_entry, test_reader_trees_untouched | merge-into | Loses the helper-body allowlist amendment SHA, prior SHA, record commit, tree references, toy IDs and index check | withdrawn: keep |
| `test_ec_s4_v4_a4n.py` test_entry, test_reader_trees_untouched | merge-into | Loses the amendment SHA, rehash of the original A4 entry, prior and tree hash references, toy IDs and mandatory physical-interpretation sentence | withdrawn: keep |
| `test_ec_s4_v4_a4n.py` test_step2_record_against_a4, test_a4n_mutation_record | hash-manifest | Also runs the current `c3_summary` on 189 rows | withdrawn: keep |
| `test_ec_s4_v4_a4s.py` test_entry, test_reader_trees_untouched | merge-into | Loses the survivor amendment's fixed hash, previous amendment/record links, toy IDs and explicit prediction that main was not wrong on a new toy | withdrawn: keep |
| `test_ec_s4_v4_a4v.py` test_entry, test_reader_trees_untouched | merge-into | Loses the executed-value amendment SHA, prior amendment/tree links, toy IDs and index membership | withdrawn: keep |
| `test_ec_s4_v4_a6.py` test_entry_and_amendment, test_reader_trees_untouched | merge-into | Loses fixed entry SHA, toy IDs, dispatch/tightening wording, both index entries and the bare-declaration amendment's linkage to the original entry and original `dispatch_ | withdrawn: keep |
| `test_ec_s4_v4_a6r2.py` test_entry | merge-into | Loses the amendment's two required digest references, 17 survivor names, R1–R16 identifiers, no-equivalent-mutants declaration and index check. | withdrawn: keep |
| `test_ec_s4_v4_a6s.py` test_entry_and_record | merge-into | Loses the independently fixed amendment digest and the RECORD's explicit “main wrong on a new toy: yes” declaration and hash linkage | withdrawn: keep |
| `test_ec_s4_v4_ix.py` test_toys_as_expected_except_the_corrected_two,test_no_de... | merge-into | The target checks expectations and the F2/F8 exceptions | withdrawn: keep |
| `test_ec_s4_v4_j0_cases.py` test_paper_numbers_print_these_counts | merge-into | The named target omits the printed row counts 2,436, 358 and 103 | merge only after moving the named asserts |
| `test_ec_s4_v4_r2_stored_j0b.py` test_counts_are_the_recorded_ones | thin | Exact paper marker | withdrawn: keep |
| `test_env_rebuild_r7.py` test_committed_record_consistent | hash-manifest | Checks the recorded digests against three actual lockfiles and runs the current `entries`/`norm` logic to establish round-3 entry preservation, allowing only the Trixi pa | withdrawn: keep |
| `test_exec_spike.py` test_results_json_population;test_adapter_hashes_match_co... | hash-manifest | Discovers adjudicated records and adapters dynamically, reconstructs the complete 74-artifact population and verifies referenced adapter bytes | withdrawn: keep |
| `test_imex_s2_triage_inputs.py` test_input_hashes | merge-into | The named target covers three files | withdrawn: keep |
| `test_imex_s3_ssp433_edge.py` all | hash-manifest | Calls `compute()` at import, reconstructs the system and exact rational root for both keys, checks boundary/interior relations, determinant, undershoot and all 20 conditi | withdrawn: keep |
| `test_ood_other_r5.py` all | hash-manifest | Reconstructs the queue subset and 41/8 split, validates the closed subcodes, recomputes the README table and scans the FiPy document bundle for uniqueness and the 163-lin | withdrawn: keep |
| `test_outside_v3_pin.py` test_items_byte_identical_to_freeze | merge-into | The named target compares disk bytes only | withdrawn: keep |
| `test_s13_amend_c.py` all | merge-into | Amendment D preserves the accumulated prefix, but does not establish C's own SHA, placement after the population pin, prefix at `d95bdf4`, or that C's introducing commit  | withdrawn: keep |
| `test_s13_float_amendment.py` test_prefix_is_mains_file; test_last_three_bullets_of_sec... | merge-into | D covers the final bytes, but omits the two separately fixed historical prefix hashes and lengths, exact three-bullet order, and the floating-point amendment's own SHA an | withdrawn: keep |
| `test_s13_pin.py` all | merge-into | D does not recompute the section-13 digest over the precise pre-pin byte range and compare both the known digest and the digest printed in the PIN line | withdrawn: keep |
| `test_s13_pin_population.py` test_two_lines_once_and_last; test_amendment_text; test_f... | merge-into | D does not verify the exact two-line append, original prefix at `8dd36f4`, introducing commit and parent, amendment SHA or exact population PIN text | withdrawn: keep |
| `test_s13_pin_round3.py` test_pin_line_once_and_last; test_file_before_pin_is_mains | merge-into | D omits the exact 13.9 PIN-line SHA, its uniqueness, location and equality of the prefix to `32b192d` | withdrawn: keep |
| `test_shape_tabulation.py` test_check_passes; test_page_is_committed_byte_for_byte | hash-manifest | Executes `load()` across the classifications, binners, layer-B files and view, checks 217/151 claims and regenerates the page | withdrawn: keep |

## Things I could not resolve

- **Per-test CI times are estimates.** CI's clock measures each line of 72 tests; the split inside a line uses VM
  junit weights. A test whose CI/VM ratio differs from its line neighbours' is mis-costed. File totals over many
  lines are more reliable than single tests.
- **The VM was loaded** during both timed runs (other workers plus my own sessions). VM seconds are pessimistic.
  The xdist timing is the most affected.
- **Trigger paths for the tier** were read from the paths each test file names. A test that imports a helper
  outside its own directory may need a wider trigger (e.g. `test_empty_set_sweep_v4.py` imports
  `test_empty_set_sweep.py`; its own test file is a trigger, but that other file is not yet). Grep the imports
  before marking.
- **The mutation baseline** (`benchmark/mutation/baseline.json`) names test files and their timings, and
  `tools/mutate.py` selects tests by file. Merging, renaming or marking tests in those files changes what a future
  mutation run measures. None of options a to e renames a file, but folding parametrised cases into loops changes
  the test ids the mutation tool sees.
- **`tests/test_ec_s4_run14.py` is pinned byte for byte** by a prereg entry (sha256 `47c583d0…`). Any edit,
  including adding a marker, needs a dated prereg note first. It is not in the proposed tier.
