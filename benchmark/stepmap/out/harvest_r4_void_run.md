# Round 4: the voided first scored run, and how this run compares with it

## Why the first run was voided

A first round-4 scored run (Step 0, run record, the 59 maps, report; 2026-12-05 23:32Z to 23:45Z) was voided
before merge. Five comment lines in files frozen by its RUN_RECORD.json named upstream repositories' record
commits by their hex id: three in code (report_r4.py x2, harvest_adapters_r4.py x1) and two in adapter templates
(adapters/harvest_r4/cts__TimeStepperIntegrator.jl:3, trixi__SimpleIntegrator3Sstar.jl:3). Such ids fail
tests/test_commits_on_history.py, which checks that every commit id named in the repository is on our history (CI
has no upstream objects). Our rule is that any edit to a frozen file after a run starts voids that run, so the
whole run was redone: Step 0, run record, the 59 maps and the report.

## What changed before this run

1. The five comment lines now point to out/harvest_env/status.json for the record commit. Comments only; the
   adapter instance files and every round-3 adapter are byte-identical. manifest.json was regenerated:
   template_sha256 of cts__TimeStepperIntegrator.jl 4eab8eec... -> 92acd9ba..., of trixi__SimpleIntegrator3Sstar.jl
   8e541a0a... -> 48a2b4a6..., harvest_adapters_r4_py_sha256 0b566091... -> fdaf33c0... (that file's own comment
   change); no other field moved. Manifest sha256 7c050a93... -> 54ee1030....
2. Report and env-check wording, as the team's corrections to the run brief asked, committed before Step 0. Text
   only: no verdict, claim, count or adapter logic changed.
   - report_r4.py: AMBIGUOUS-CONTRACT is reported as 'not applicable under AMENDMENT C' (was 0) in the rules
     note, every count line and the JSON field `ambiguous_contract`.
   - report_r4.py: a new 'Choices and caveats' section. It lists four things that have not changed since the
     first run: the 16 round-3 'no adapter' readings carried over, the LSRK and multirate exclusions of the
     step_u!(integrator) template, the IMEX claim argument, and how harvest.py labels a map COMPUTED or
     COMPUTED-WITHIN-BOUND (with the per-map split by configuration).
   - harvest_r4.py: env_check.json's description gives the actual number of repositories (8; it said 10).

## Comparison (this run against the voided one, file by file)

Compared: out/harvest_r4_step0/, out/harvest_r4_run/ (state.json, run.log, every w/ trace, stderr and layer-2
file, pins, env_check.json, RUN_RECORD.json, precompile.log, detach.log), harvest_report_r4.json/.md,
trace_list_r4.json/.md, rejection_sample_r4.json and HANDCHECK_R4.md. JSON was compared field by field, logs after
replacing timestamps, sha256 values and the worktree name.

**No difference in any verdict, flag, table (A, b, c), table_kind, cause, class, site, claim line, count, rate,
interval, CANDIDATE, INCONCLUSIVE or NO STATED CLAIM line, trace list or 13.7 list.**

Expected differences, all of them:

- Timestamps: step0.json, pins_before.json, gate.log, env_check.json, pins_start0.json, pins_after_last_map.json,
  state.json `starts[0].at`, run.log, detach.log, precompile.log (load times also differ: 4.2 s / 29.4 s here
  against 1.4 s / 23.2 s).
- sha256 of the changed files: report_r4.py (5a7d3feb... -> 1bcfe002...), harvest_r4.py (4c20cca8... ->
  cb6a4d11...), harvest_adapters_r4.py, the 2 templates and the manifest, in RUN_RECORD.json, step0.json,
  state.json `starts[0]`, harvest_report_r4.json/.md and trace_list_r4.json; env_check.json's own sha256 in
  RUN_RECORD.json. harvest.py, every adapter instance, every round-3 adapter, run_layer2.py, run_probe.jl,
  StepProbe.jl, sb.sh and r4_exactnum_diag.jl have the same sha256 as before.
- trace.jsonl, all 45 Julia configurations: the field `file` (the absolute adapter path) names this worktree
  instead of the first run's. Nothing else in any trace differs. stderr.txt and layer2.json files are identical.
- The wording of item 2 above: env_check.json `what`; harvest_report_r4.json `notes.ambiguous_contract` and the 26
  `ambiguous_contract` count fields (0 -> 'not applicable under AMENDMENT C'); harvest_report_r4.md, the same text and
  the new 'Choices and caveats' section. Nothing else in the .md differs.
- Step 0: gate_score.json is byte-identical; step0.json differs only in `at` and the two sha256 values.

Not in the first run: one aborted start of this run (out/harvest_r4_run_aborted_start/). We passed a relative run
directory, so bwrap could not create its bind target and all 52 configurations stopped at sandbox set-up before
any map code ran. With the code and run record unchanged, the state was moved aside and the run started once more
with the absolute directory.
