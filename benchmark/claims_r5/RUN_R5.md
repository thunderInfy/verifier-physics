# Round 5 stage B: how the team runs `run_r5.py`

`benchmark/claims_r5/run_r5.py` turns the frozen adapter manifest into CheckerResults, verdicts and the stage B report
(benchmark/ARTIFACT_PREREG.md s15, 15.B1-15.B7). It was written after stage A closed and before any stage B probe,
and was tested only on the 13.5 gate's committed round-4 scores, synthetic manifests in temporary git repositories,
synthetic harvest records, and the DEV halfheun dry-run adapter (`dev` command, fake repository). No population
adapter under `benchmark/adapters_r5/adapters/` was imported, probed or run while writing it.

## Before the first population probe

1. All adapters smoke-checked and committed; `manifest_r5.py collect`; commit the manifest (the freeze commit).
2. Commit the driver's prereg entry `benchmark/prereg/<UTC timestamp>-pin-r5-driver.md` (draft text:
   `RUN_R5_PREREG_DRAFT.md`). It must name `benchmark/claims_r5/run_r5.py`, `report_r5.py` and `verdict_r5.py`
   with their sha256 in the form `<path> sha256 <hex>`. `run` and `controls` read the entry and refuse to start
   if it is missing, uncommitted, lacks one of the three, or any file it names differs from its sha256.

## The command sequence

Run from the repository root; `RUN` is a scratch directory outside the repository (e.g. `/tmp/r5_stage_b`).
The gate and the probes take a long time on the 2-CPU VM. Start them with `office detach` and keep the log.

```
uv run python benchmark/claims_r5/run_r5.py freeze-check                 # must print "ok": true
uv run python benchmark/claims_r5/run_r5.py check-pins RUN/pins_before.json   # STOP on any mismatch
uv run python benchmark/claims_r5/run_r5.py gate RUN                     # 15.B5 GATE; any difference = STOP (Q13)
uv run python benchmark/claims_r5/run_r5.py env-check RUN/env_check.json # informational; `run` re-checks itself
uv run python benchmark/claims_r5/run_r5.py run RUN                      # every READY manifest entry, resumable
uv run python benchmark/claims_r5/run_r5.py controls RUN                 # 15.B5 POSITIVE / NEGATIVE, round-4 adapters
uv run python benchmark/claims_r5/run_r5.py check-pins RUN/pins_after.json    # STOP on any mismatch
uv run python benchmark/claims_r5/run_r5.py report RUN                   # -> benchmark/claims_r5/REPORT_R5_STAGE_B.{json,md}
```

`run` repeats the driver-pin, freeze, pin and gate checks itself before the first entry. It checks the pins again
after the last entry (`RUN/pins_after_last_map.json`). A restart in the same `RUN` is refused if run_r5.py,
report_r5.py, verdict_r5.py or the manifest changed since the first start.

`report` refuses to write the report when a STOP applies. That covers a 13.5 gate difference, the positive control
not CANDIDATE ORDER-BELOW (soundness), and any ORDER-BELOW on a negative control. It writes `RUN/STOP.json` and
exits non-zero. After the trace (model-session review, founder-recorded) is committed, run
`report RUN --after-trace <trace file>`; the STOP list stays at the top of the report. `--hand-checked FILE`
(a JSON list of claim keys) passes DEFAULT-CONFIG hand-check records to report_r5.

`dev RUN` runs the DEV halfheun dry-run adapter through the same probe and verdict code. It uses the fake
repository, not a population one, and is what the tests run.

## What is reused (nothing copied)

- `benchmark/stepmap/harvest.py` (through harvest_r4.py's copy): `_probe_config` runs the probe and layer 2 under
  sb.sh with timeouts of 600 s and 300 s, applies AMENDMENT C `decide`, records raise sites and catches construction
  failures. It also gives `gate` and `gate_score`.
- `benchmark/stepmap/harvest_r4.py`: `pinned_files` (round-4 checker pin lists), `gate_compare` (Step 0 item 1) and
  `probe_coverage` (the Trixi.jl rule).
- `benchmark/adapters_r5/manifest_r5.py` `check`, `smoke.py` `env_check`, `queue_r5.py` `load_queue`,
  `build_queue`, `primary`.
- `benchmark/claims_r5/verdict_r5.py` `from_config`, `verdict`; `report_r5.py` `build`, `render_md`,
  `positive_control`, `negative_controls`, `control_claim`; `resolve`, `domain`, `claims_v0`, `inputs_hash`.

## Where the control maps come from

All controls are probed with the **round-4 adapters** of `benchmark/stepmap/adapters/harvest_r4/manifest.json`. Each
configuration's adapter (and template) is checked against that manifest's sha256 and probed with
`harvest._probe_config`, as round 4 probed it. No round-5 adapter is used for a control. The table is
`NEGATIVE_MAPS` in run_r5.py:

| s15 label | round-4 map | configurations |
|---|---|---|
| CTS step_u! | `CliMA/ClimaTimeSteppers.jl:src/solvers/lsrk.jl:56:step_u!` | all 3 (LSRK144, LSRK54, LSRKEuler) |
| Trixi 2N | `.../methods_2N.jl:131:step!` | all 2 |
| Trixi SSP | `.../methods_SSP.jl:170:step!` | SimpleSSPRK33 |
| Trixi 3Sstar | `.../methods_3Sstar.jl:175:step!` | all 3 |
| Trixi PERK2 | `.../methods_PERK2.jl:244:step!` | PairedExplicitRK2 |
| moose | `idaholab/moose:test/.../compute_gold_values.py:35:SSPRK.solveStep` | ssprk11, 22, 33 |
| pyGIMLi order=1 | `gimli-org/pyGIMLi:pygimli/solver/solver.py:2763:RungeKutta.step` | order=1 |
| pyGIMLi order=2 | (none: round 4 ran order=1, 3, 4, 5) | reported 'not named', with a note |
| POSITIVE | the pyGIMLi map above | order=3, probed once |

## Non-forced choices (each marked `# S15-OPEN:` in run_r5.py)

1. **Environment not OK.** At run time, or `NOT RUN (environment)` at smoke time: the claim counts as reached
   (its adapter resolved). Its result is UNKNOWN with cause `NOT RUN (environment): <reason>`, as round 4's UNKNOWN
   'environment', and no probe runs.
2. **Compiled at the adapter stage.** `NO ADAPTER: compiled` gets no probe. The pinned domain.py classifies by
   repository class, so report_r5.build still expects an outcome for such a claim. The driver records it as
   NOT REACHED with cause `NO ADAPTER: compiled`, so it is counted apart from `NOT REACHED (resolution)` and
   `(excluded_dir)` but sits under IN DOMAIN, not under OUT OF DOMAIN 'compiled' as the CLARIFICATION's LANGUAGE
   clause says. Moving it would mean changing domain.py or report_r5.py, both pinned. The team decides (see the
   doubts in the final report).
3. **No fixed-dt entry / second smoke failure.** Reached, UNKNOWN, with cause `adapter: no fixed-dt entry`
   (15.B2) or `adapter: second smoke failure`.
4. **FUNCTION-NOT-A-STEP** is never set by the driver. It needs a reading of the trace, done by hand.
5. **The gate.** "Same expected outcomes as the round-4 Step 0" is read as Step 0 item 1, the gate compared with
   both round-4 reruns. Items 2 and 3 replay round-4 report rules and are not rerun.
6. **Trixi.jl probe coverage.** The round-4 rule is carried unchanged. It changes only the cause of an UNKNOWN.
7. **Julia configuration name** is the manifest key. It labels the result and selects nothing.
8. **Control pairing.** A docs claim names a round-4 control configuration when its function string, or the last
   component of its leading dotted name, equals a whitespace token of the configuration name (e.g.
   `Trixi.PairedExplicitRK2` matches `Trixi step! PairedExplicitRK2Integrator PairedExplicitRK2`). Only the stage B
   population (IN DOMAIN, order non-null) is paired. In the pinned queue no key is a pyGIMLi function, so the
   positive control is not reached by any docs claim and the founder control claim runs once (Q1).
9. **'CTS step_u!'** is the lsrk.jl:56 map, the one round 4's own Step 0 calls by that name. The integrators.jl:449
   step_u! map runs IMEX tables and is not this control. **'pyGIMLi order=2'** has no round-4 configuration.
10. **CONTROL CONFIGURATIONS ADD** (ClimaTimeSteppers SSP333, ARK2GKC): no adapter exists for them, so report_r5
    reports them 'not run'. They need adapters before the run if the team wants them run.
11. **STOP and trace.** No report file until a trace file is named (`--after-trace`).
12. **Several driver entries.** The last `*-pin-r5-driver.md` in file-name order is in force. A changed driver is
    a new dated entry, never an edit, and a run already started must be restarted in a new `RUN`.
13. **Configurations per key.** One per adapter (README point 6), probed as configuration 0 of the key.
