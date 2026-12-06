# Round 4 scored run report (s14; 59 maps of the PIN R4 population)

report_r4.py sha256 `1bcfe0020713203e87dd64d0c91e22794972e6d8620141d970e6001450dac7cc`; harvest_r4.py sha256 `cb6a4d11c551962d93180d78614f3c089bada8ddc19240b7c0201016ca3aa269`; harvest.py sha256 `5eb06a33e63e2633d65a52b432c72a5a5c2f2fe199a7a8ba81450e5cdecf6406`; manifest sha256 `54ee1030a543d124a0cfa12d640178a9f109af9f75be90e0c8be9935b8754842`. Starts: 1 (restarts: 0).

Wording: a CANDIDATE is a candidate, never a defect, until it is traced ((f)) and checked (model-session review, founder-recorded). Every Trixi.jl line, row and item carries the label 'probe extended after observing this repo's failure sites; no outcome observed'.

## Rules stated before the run

- Recall is low by construction: callee matching is liberal (simple name and arity, no Julia type resolution) and the population still came out at 59, with 0 kept in sintefmath/Jutul.jl (371 in scope), code-saturne/code_saturne (134) and GeoscienceAustralia/anuga_core (111), so the miss is the gate's structure, not its matching; the recall gap goes to round 5 under its own dated line and predictions.
- KNOWN RULE ARTEFACT (disclosed, not fixed this round): the frozen own-body rule counts a loop index over an RHS buffer (for i in eachindex(integrator.du)) as an RHS result; it is the (c) evidence recorded for PERK_k2!.
- AMBIGUOUS-CONTRACT: not applicable under AMENDMENT C. The both-contract rule (b) and AMBIGUOUS-CONTRACT were withdrawn by s13 AMENDMENT C, which s14 keeps (the 13.5 gate under C, implemented by harvest.py); every verdict is the STATE verdict, and a map that is RK-FORM only when read as an increment is reported as INCREMENT-ONLY.
- The pyGIMLi order-3 stage-time defect is reported as 'already known (findings/pygimli_rk3_stage_time.md), not a round-4 discovery' and is excluded from every discovery count.
- Rates are given per stratum only (DIRECT n = 14, DELEGATE n = 45), each also excluding gimli-org/pyGIMLi; they are never pooled (R4-(iii)(5)). DELEGATE has 45 maps, all taken (no draw), so its counts are exact counts of the stratum; the Wilson intervals are given as REPORT RULE (ii) asks.

## Choices and caveats

- Round-3 'no adapter' readings carried over: every map seen in round 3 without a round-3 adapter keeps its round-3 'no adapter' reason, cite and evidence (adapters/harvest/reasons.json), unchanged and not re-read in round 4 (harvest_adapters_r4.py; listed per map below as UNKNOWN 'no adapter'). Maps: 16.
- ClimaTimeSteppers step_u!(integrator) template (cts__TimeStepperIntegrator.jl): the LowStorageRungeKutta2N family and the Multirate / MultirateInfinitesimalStep / WickerSkamarockRungeKutta families are excluded (not instantiated); the reasons are in the map's adapter choices below. The 2-argument LSRK step_u! is probed by its own round-3 R0 adapter.
- IMEX claim argument: for the ClimaTimeSteppers IMEX algorithm types the stated order is that of the IMEX pair, and the adapter runs the explicit tableau alone (T_imp! = nothing). An additive Runge-Kutta method of order p has an explicit tableau of order p (the additive order conditions contain the explicit tableau's classical ones), so the stated order is read as a claim about the configuration as run.
- COMPUTED vs COMPUTED-WITHIN-BOUND (harvest.py): a map is labelled COMPUTED only if every one of its configurations is COMPUTED (exact); one COMPUTED-WITHIN-BOUND configuration makes the whole map COMPUTED-WITHIN-BOUND. The per-map split is below.
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u!: COMPUTED-WITHIN-BOUND (31 configurations COMPUTED exact, 3 COMPUTED-WITHIN-BOUND)
  - CliMA/ClimaTimeSteppers.jl:src/solvers/lsrk.jl:56:step_u!: COMPUTED (3 configurations COMPUTED exact, 0 COMPUTED-WITHIN-BOUND)
  - CliMA/ClimaTimeSteppers.jl:src/solvers/rosenbrock.jl:154:step_u!: COMPUTED (1 configurations COMPUTED exact, 0 COMPUTED-WITHIN-BOUND)
  - gimli-org/pyGIMLi:pygimli/solver/solver.py:2763:RungeKutta.step: COMPUTED (4 configurations COMPUTED exact, 0 COMPUTED-WITHIN-BOUND)
  - idaholab/moose:test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:35:SSPRK.solveStep: COMPUTED-WITHIN-BOUND (2 configurations COMPUTED exact, 1 COMPUTED-WITHIN-BOUND)
  - trixi-framework/Trixi.jl:src/time_integration/methods_2N.jl:131:step!: COMPUTED (2 configurations COMPUTED exact, 0 COMPUTED-WITHIN-BOUND) (probe extended after observing this repo's failure sites; no outcome observed)
  - trixi-framework/Trixi.jl:src/time_integration/methods_3Sstar.jl:175:step!: COMPUTED-WITHIN-BOUND (0 configurations COMPUTED exact, 3 COMPUTED-WITHIN-BOUND) (probe extended after observing this repo's failure sites; no outcome observed)
  - trixi-framework/Trixi.jl:src/time_integration/methods_SSP.jl:170:step!: COMPUTED (1 configurations COMPUTED exact, 0 COMPUTED-WITHIN-BOUND) (probe extended after observing this repo's failure sites; no outcome observed)
  - trixi-framework/Trixi.jl:src/time_integration/paired_explicit_runge_kutta/methods_PERK2.jl:244:step!: COMPUTED (1 configurations COMPUTED exact, 0 COMPUTED-WITHIN-BOUND) (probe extended after observing this repo's failure sites; no outcome observed)

## Step-map bounds from the frozen adapter decisions ((d); adapters/harvest_r4/manifest.json)

- DIRECT: at least 6, at most 7 of 14 maps (7 read as 'not a step map'; no adapter by reason: not a step map 7, needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 1, f is not a right-hand side of y 0, signature unreadable 0)
- DELEGATE: at least 3, at most 11 of 45 maps (34 read as 'not a step map'; no adapter by reason: not a step map 34, needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 7, f is not a right-hand side of y 1, signature unreadable 0)

## Per repository (REPORT RULE (i))

| repository | maps | DIRECT | DELEGATE | own body | one level | seen | new | ACCEPTED | INCREMENT-ONLY | ABI | REJECTED | UNKNOWN | CANDIDATE lines (discoveries) | already known | NO STATED CLAIM configs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CliMA/ClimaTimeSteppers.jl | 12 | 4 | 8 | 4 | 8 | 6 | 6 | 3 | 0 | 0 | 0 | 9 | 0 | 0 | 0 |
| WIAS-PDELib/VoronoiFVM.jl | 3 | 0 | 3 | 2 | 1 | 0 | 3 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 |
| gimli-org/pyGIMLi | 21 | 1 | 20 | 5 | 16 | 4 | 17 | 1 | 0 | 0 | 0 | 20 | 0 | 1 | 1 |
| idaholab/moose | 2 | 1 | 1 | 1 | 1 | 2 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 3 |
| mdolab/adflow | 1 | 0 | 1 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| simpeg/simpeg | 5 | 1 | 4 | 1 | 4 | 2 | 3 | 0 | 0 | 0 | 0 | 5 | 0 | 0 | 0 |
| trixi-framework/Trixi.jl (probe extended after observing this repo's failure sites; no outcome observed) | 13 | 6 | 7 | 6 | 7 | 8 | 5 | 4 | 0 | 0 | 0 | 9 | 0 | 0 | 2 |
| usnistgov/fipy | 2 | 1 | 1 | 0 | 2 | 1 | 1 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 |

## Headline per stratum (accepted RK-FORM and certified, split by table_kind)

### DIRECT

- all: 14 maps: ACCEPTED 6 (COMPUTED exact 5, COMPUTED-WITHIN-BOUND 1); AMBIGUOUS-CONTRACT not applicable under AMENDMENT C; INCREMENT-ONLY 0; AFFINE-BUT-INCONSISTENT (not flagged) 0; REJECTED 0 (none); UNKNOWN 8 (no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 1, no adapter: not a step map 7)
  - accepted rate 6/14 = 0.429 (Wilson 95% [0.214, 0.674]); COMPUTED exact 5/14 = 0.357 (Wilson 95% [0.163, 0.612]); COMPUTED-WITHIN-BOUND 1/14 = 0.071 (Wilson 95% [0.013, 0.315])
  - 13.8: if none of the sampled rejections is confirmed 6/14 = 0.429 (Wilson 95% [0.214, 0.674]); if all sampled sites confirm 6/14 = 0.429 (Wilson 95% [0.214, 0.674]); both bounds are under 50%: the recogniser is the bottleneck (13.8)
- excluding gimli-org/pyGIMLi: 13 maps: ACCEPTED 5 (COMPUTED exact 4, COMPUTED-WITHIN-BOUND 1); AMBIGUOUS-CONTRACT not applicable under AMENDMENT C; INCREMENT-ONLY 0; AFFINE-BUT-INCONSISTENT (not flagged) 0; REJECTED 0 (none); UNKNOWN 8 (no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 1, no adapter: not a step map 7)
  - accepted rate 5/13 = 0.385 (Wilson 95% [0.177, 0.645]); COMPUTED exact 4/13 = 0.308 (Wilson 95% [0.127, 0.576]); COMPUTED-WITHIN-BOUND 1/13 = 0.077 (Wilson 95% [0.014, 0.333])
  - 13.8: if none of the sampled rejections is confirmed 5/13 = 0.385 (Wilson 95% [0.177, 0.645]); if all sampled sites confirm 5/13 = 0.385 (Wilson 95% [0.177, 0.645]); both bounds are under 50%: the recogniser is the bottleneck (13.8)
- entered by own body: 9 maps: ACCEPTED 6 (COMPUTED exact 5, COMPUTED-WITHIN-BOUND 1); AMBIGUOUS-CONTRACT not applicable under AMENDMENT C; INCREMENT-ONLY 0; AFFINE-BUT-INCONSISTENT (not flagged) 0; REJECTED 0 (none); UNKNOWN 3 (no adapter: not a step map 3); excluding pyGIMLi: 8 maps: ACCEPTED 5 (COMPUTED exact 4, COMPUTED-WITHIN-BOUND 1); AMBIGUOUS-CONTRACT not applicable under AMENDMENT C; INCREMENT-ONLY 0; AFFINE-BUT-INCONSISTENT (not flagged) 0; REJECTED 0 (none); UNKNOWN 3 (no adapter: not a step map 3)
- entered by one level: 5 maps: ACCEPTED 0 (COMPUTED exact 0, COMPUTED-WITHIN-BOUND 0); AMBIGUOUS-CONTRACT not applicable under AMENDMENT C; INCREMENT-ONLY 0; AFFINE-BUT-INCONSISTENT (not flagged) 0; REJECTED 0 (none); UNKNOWN 5 (no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 1, no adapter: not a step map 4); excluding pyGIMLi: 5 maps: ACCEPTED 0 (COMPUTED exact 0, COMPUTED-WITHIN-BOUND 0); AMBIGUOUS-CONTRACT not applicable under AMENDMENT C; INCREMENT-ONLY 0; AFFINE-BUT-INCONSISTENT (not flagged) 0; REJECTED 0 (none); UNKNOWN 5 (no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 1, no adapter: not a step map 4)
- seen in round 3: 14 maps: ACCEPTED 6 (COMPUTED exact 5, COMPUTED-WITHIN-BOUND 1); AMBIGUOUS-CONTRACT not applicable under AMENDMENT C; INCREMENT-ONLY 0; AFFINE-BUT-INCONSISTENT (not flagged) 0; REJECTED 0 (none); UNKNOWN 8 (no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 1, no adapter: not a step map 7); excluding pyGIMLi: 13 maps: ACCEPTED 5 (COMPUTED exact 4, COMPUTED-WITHIN-BOUND 1); AMBIGUOUS-CONTRACT not applicable under AMENDMENT C; INCREMENT-ONLY 0; AFFINE-BUT-INCONSISTENT (not flagged) 0; REJECTED 0 (none); UNKNOWN 8 (no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 1, no adapter: not a step map 7)
- new: 0 maps: ACCEPTED 0 (COMPUTED exact 0, COMPUTED-WITHIN-BOUND 0); AMBIGUOUS-CONTRACT not applicable under AMENDMENT C; INCREMENT-ONLY 0; AFFINE-BUT-INCONSISTENT (not flagged) 0; REJECTED 0 (none); UNKNOWN 0 (none); excluding pyGIMLi: 0 maps: ACCEPTED 0 (COMPUTED exact 0, COMPUTED-WITHIN-BOUND 0); AMBIGUOUS-CONTRACT not applicable under AMENDMENT C; INCREMENT-ONLY 0; AFFINE-BUT-INCONSISTENT (not flagged) 0; REJECTED 0 (none); UNKNOWN 0 (none)
- CANDIDATE lines: 0 counted as discoveries; 1 already known (not counted)

### DELEGATE

- all: 45 maps: ACCEPTED 3 (COMPUTED exact 1, COMPUTED-WITHIN-BOUND 2); AMBIGUOUS-CONTRACT not applicable under AMENDMENT C; INCREMENT-ONLY 0; AFFINE-BUT-INCONSISTENT (not flagged) 0; REJECTED 0 (none); UNKNOWN 42 (environment 1, no adapter: f is not a right-hand side of y 1, no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 7, no adapter: not a step map 33)
  - accepted rate 3/45 = 0.067 (Wilson 95% [0.023, 0.179]); COMPUTED exact 1/45 = 0.022 (Wilson 95% [0.004, 0.116]); COMPUTED-WITHIN-BOUND 2/45 = 0.044 (Wilson 95% [0.012, 0.148])
  - 13.8: if none of the sampled rejections is confirmed 3/45 = 0.067 (Wilson 95% [0.023, 0.179]); if all sampled sites confirm 3/45 = 0.067 (Wilson 95% [0.023, 0.179]); both bounds are under 50%: the recogniser is the bottleneck (13.8)
- excluding gimli-org/pyGIMLi: 25 maps: ACCEPTED 3 (COMPUTED exact 1, COMPUTED-WITHIN-BOUND 2); AMBIGUOUS-CONTRACT not applicable under AMENDMENT C; INCREMENT-ONLY 0; AFFINE-BUT-INCONSISTENT (not flagged) 0; REJECTED 0 (none); UNKNOWN 22 (environment 1, no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 7, no adapter: not a step map 14)
  - accepted rate 3/25 = 0.120 (Wilson 95% [0.042, 0.300]); COMPUTED exact 1/25 = 0.040 (Wilson 95% [0.007, 0.195]); COMPUTED-WITHIN-BOUND 2/25 = 0.080 (Wilson 95% [0.022, 0.250])
  - 13.8: if none of the sampled rejections is confirmed 3/25 = 0.120 (Wilson 95% [0.042, 0.300]); if all sampled sites confirm 3/25 = 0.120 (Wilson 95% [0.042, 0.300]); both bounds are under 50%: the recogniser is the bottleneck (13.8)
- entered by own body: 10 maps: ACCEPTED 1 (COMPUTED exact 0, COMPUTED-WITHIN-BOUND 1); AMBIGUOUS-CONTRACT not applicable under AMENDMENT C; INCREMENT-ONLY 0; AFFINE-BUT-INCONSISTENT (not flagged) 0; REJECTED 0 (none); UNKNOWN 9 (no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 2, no adapter: not a step map 7); excluding pyGIMLi: 6 maps: ACCEPTED 1 (COMPUTED exact 0, COMPUTED-WITHIN-BOUND 1); AMBIGUOUS-CONTRACT not applicable under AMENDMENT C; INCREMENT-ONLY 0; AFFINE-BUT-INCONSISTENT (not flagged) 0; REJECTED 0 (none); UNKNOWN 5 (no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 2, no adapter: not a step map 3)
- entered by one level: 35 maps: ACCEPTED 2 (COMPUTED exact 1, COMPUTED-WITHIN-BOUND 1); AMBIGUOUS-CONTRACT not applicable under AMENDMENT C; INCREMENT-ONLY 0; AFFINE-BUT-INCONSISTENT (not flagged) 0; REJECTED 0 (none); UNKNOWN 33 (environment 1, no adapter: f is not a right-hand side of y 1, no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 5, no adapter: not a step map 26); excluding pyGIMLi: 19 maps: ACCEPTED 2 (COMPUTED exact 1, COMPUTED-WITHIN-BOUND 1); AMBIGUOUS-CONTRACT not applicable under AMENDMENT C; INCREMENT-ONLY 0; AFFINE-BUT-INCONSISTENT (not flagged) 0; REJECTED 0 (none); UNKNOWN 17 (environment 1, no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 5, no adapter: not a step map 11)
- seen in round 3: 9 maps: ACCEPTED 1 (COMPUTED exact 1, COMPUTED-WITHIN-BOUND 0); AMBIGUOUS-CONTRACT not applicable under AMENDMENT C; INCREMENT-ONLY 0; AFFINE-BUT-INCONSISTENT (not flagged) 0; REJECTED 0 (none); UNKNOWN 8 (no adapter: f is not a right-hand side of y 1, no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 1, no adapter: not a step map 6); excluding pyGIMLi: 6 maps: ACCEPTED 1 (COMPUTED exact 1, COMPUTED-WITHIN-BOUND 0); AMBIGUOUS-CONTRACT not applicable under AMENDMENT C; INCREMENT-ONLY 0; AFFINE-BUT-INCONSISTENT (not flagged) 0; REJECTED 0 (none); UNKNOWN 5 (no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 1, no adapter: not a step map 4)
- new: 36 maps: ACCEPTED 2 (COMPUTED exact 0, COMPUTED-WITHIN-BOUND 2); AMBIGUOUS-CONTRACT not applicable under AMENDMENT C; INCREMENT-ONLY 0; AFFINE-BUT-INCONSISTENT (not flagged) 0; REJECTED 0 (none); UNKNOWN 34 (environment 1, no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 6, no adapter: not a step map 27); excluding pyGIMLi: 19 maps: ACCEPTED 2 (COMPUTED exact 0, COMPUTED-WITHIN-BOUND 2); AMBIGUOUS-CONTRACT not applicable under AMENDMENT C; INCREMENT-ONLY 0; AFFINE-BUT-INCONSISTENT (not flagged) 0; REJECTED 0 (none); UNKNOWN 17 (environment 1, no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 6, no adapter: not a step map 10)
- CANDIDATE lines: 0 counted as discoveries; 0 already known (not counted)

## Totals (counts only; rates are never pooled)

- all: 59 maps: ACCEPTED 9 (COMPUTED exact 6, COMPUTED-WITHIN-BOUND 3); AMBIGUOUS-CONTRACT not applicable under AMENDMENT C; INCREMENT-ONLY 0; AFFINE-BUT-INCONSISTENT (not flagged) 0; REJECTED 0 (none); UNKNOWN 50 (environment 1, no adapter: f is not a right-hand side of y 1, no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 8, no adapter: not a step map 40)
- excluding gimli-org/pyGIMLi: 38 maps: ACCEPTED 8 (COMPUTED exact 5, COMPUTED-WITHIN-BOUND 3); AMBIGUOUS-CONTRACT not applicable under AMENDMENT C; INCREMENT-ONLY 0; AFFINE-BUT-INCONSISTENT (not flagged) 0; REJECTED 0 (none); UNKNOWN 30 (environment 1, no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 8, no adapter: not a step map 21)
- entered by own body: 19 maps: ACCEPTED 7 (COMPUTED exact 5, COMPUTED-WITHIN-BOUND 2); AMBIGUOUS-CONTRACT not applicable under AMENDMENT C; INCREMENT-ONLY 0; AFFINE-BUT-INCONSISTENT (not flagged) 0; REJECTED 0 (none); UNKNOWN 12 (no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 2, no adapter: not a step map 10)
- entered by one level: 40 maps: ACCEPTED 2 (COMPUTED exact 1, COMPUTED-WITHIN-BOUND 1); AMBIGUOUS-CONTRACT not applicable under AMENDMENT C; INCREMENT-ONLY 0; AFFINE-BUT-INCONSISTENT (not flagged) 0; REJECTED 0 (none); UNKNOWN 38 (environment 1, no adapter: f is not a right-hand side of y 1, no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 6, no adapter: not a step map 30)
- seen in round 3: 23 maps: ACCEPTED 7 (COMPUTED exact 6, COMPUTED-WITHIN-BOUND 1); AMBIGUOUS-CONTRACT not applicable under AMENDMENT C; INCREMENT-ONLY 0; AFFINE-BUT-INCONSISTENT (not flagged) 0; REJECTED 0 (none); UNKNOWN 16 (no adapter: f is not a right-hand side of y 1, no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 2, no adapter: not a step map 13)
- new: 36 maps: ACCEPTED 2 (COMPUTED exact 0, COMPUTED-WITHIN-BOUND 2); AMBIGUOUS-CONTRACT not applicable under AMENDMENT C; INCREMENT-ONLY 0; AFFINE-BUT-INCONSISTENT (not flagged) 0; REJECTED 0 (none); UNKNOWN 34 (environment 1, no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 6, no adapter: not a step map 27)

## Every map

- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! [DELEGATE, one level, new]: ACCEPTED (COMPUTED-WITHIN-BOUND), adapter-mediated
  - ClimaTimeSteppers step_u!(integrator) ARS111: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) ARS121: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) ARS122: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) ARS233: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) ARS232: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) ARS222: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) ARS343: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) ARS443: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) IMKG232a: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) IMKG232b: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) IMKG242a: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) IMKG242b: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) IMKG243a: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) IMKG252a: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) IMKG252b: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) IMKG253a: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) IMKG253b: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) IMKG254a: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) IMKG254b: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) IMKG254c: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) IMKG342a: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) IMKG343a: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) DBM453: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) HOMMEM1: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) ARK437L2SA1: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) ARK548L2SA2: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) SSP222: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) SSP322: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) SSP332: ACCEPTED, COMPUTED-WITHIN-BOUND
  - ClimaTimeSteppers step_u!(integrator) SSP433: ACCEPTED, COMPUTED-WITHIN-BOUND
  - ClimaTimeSteppers step_u!(integrator) RK4: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) SSP22Heuns: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u!(integrator) SSP33ShuOsher: ACCEPTED, COMPUTED-WITHIN-BOUND
  - ClimaTimeSteppers step_u!(integrator) SSPKnoth: ACCEPTED, COMPUTED
  - adapter choices the source does not force: algorithm: every algorithm type CTS.init pairs with step_u!(integrator) from the five inputs, one config each: the 26 Unconstrained IMEXARKAlgorithmName types and the 4 IMEXSSPRKAlgorithmName types as IMEXAlgorithm(name, NewtonsMethod()), RK4 / SSP22Heuns / SSP33ShuOsher as ExplicitAlgorithm(name), SSPKnoth as RosenbrockAlgorithm(tableau(SSPKnoth())); excluded algorithm family: LowStorageRungeKutta2N (LSRKEulerMethod, LSRK54CarpenterKennedy, LSRK144NiegemannDiehlBusch): not instantiated; init_cache builds the tableau in the state's element type, tableau(alg, eltype(du)) (lsrk.jl:49-51), and the step calls f in the incrementing form f(du, u, p, t, 1, A) (lsrk.jl:65), so through CTS.init the tableau would be converted to the probe's form type; the 2-argument map step_u!(int, ::LowStorageRungeKutta2NIncCache) (lsrk.jl:56) is probed by its own round-3 R0 adapter (RT = Float64); excluded algorithm family: Multirate (multirate.jl:31), MultirateInfinitesimalStep (mis.jl:17) and WickerSkamarockRungeKutta (wickerskamarock.jl:15): not instantiated; their caches need a split right-hand side (prob.f isa SplitFunction, multirate.jl:71; prob.f.f1, mis.jl:95, wickerskamarock.jl:55), a fast/slow split that is not one of the five inputs; f enters as the explicit tendency T_exp! of ClimaODEFunction only (T_imp! = nothing: no Newton cache, imex_ark.jl:53-55, implicit increments NullBroadcasted, imex_ark.jl:82-83, so an IMEX algorithm runs its explicit tableau alone; for SSPKnoth W = nothing and J = 0, rosenbrock.jl:121-125, as in round 3); NewtonsMethod() with its defaults for the IMEX constructors (unused without T_imp!); f!(du, u, p, t) = (du .= f(t, u)); p = nothing; tspan = (t0, t0 + h); init(prob, alg; dt = h, save = false); int.u is prob.u0, so y0 is copied; state shape (2,), the probe's element type
- CliMA/ClimaTimeSteppers.jl:src/nl_solvers/newtons_method.jl:567:solve_krylov! [DELEGATE, one level, new]: UNKNOWN, cause no adapter: not a step map
- CliMA/ClimaTimeSteppers.jl:src/nl_solvers/newtons_method.jl:745:solve_newton! [DIRECT, one level, seen in round 3]: UNKNOWN, cause no adapter: not a step map
- CliMA/ClimaTimeSteppers.jl:src/solvers/imex_ark.jl:108:update_stage! [DELEGATE, one level, seen in round 3]: UNKNOWN, cause no adapter: not a step map
- CliMA/ClimaTimeSteppers.jl:src/solvers/imex_ark.jl:110:update_stage! [DELEGATE, one level, new]: UNKNOWN, cause no adapter: not a step map
- CliMA/ClimaTimeSteppers.jl:src/solvers/imex_ark.jl:114:update_stage! [DELEGATE, one level, new]: UNKNOWN, cause no adapter: not a step map
- CliMA/ClimaTimeSteppers.jl:src/solvers/imex_ark.jl:177:solve_stage_implicit! [DELEGATE, own body, new]: UNKNOWN, cause no adapter: not a step map
- CliMA/ClimaTimeSteppers.jl:src/solvers/imex_ark.jl:298:solve_implicit_equation! [DIRECT, one level, seen in round 3]: UNKNOWN, cause no adapter: not a step map
- CliMA/ClimaTimeSteppers.jl:src/solvers/imex_ssprk.jl:141:update_stage! [DELEGATE, own body, new]: UNKNOWN, cause no adapter: not a step map
- CliMA/ClimaTimeSteppers.jl:src/solvers/lsrk.jl:56:step_u! [DIRECT, own body, seen in round 3]: ACCEPTED (COMPUTED)
  - ClimaTimeSteppers step_u! LSRK144NiegemannDiehlBusch: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u! LSRK54CarpenterKennedy: ACCEPTED, COMPUTED
  - ClimaTimeSteppers step_u! LSRKEulerMethod: ACCEPTED, COMPUTED
  - adapter choices the source does not force: algorithm: each of the 3 LowStorageRungeKutta2N subtypes in lsrk.jl, one config each; tableau(alg, Float64) (RT = Float64); state shape (2,); p = nothing; integrator = NamedTuple stub (u, p, t, dt, sol.prob.f) of the pinned 13.5 harness; f!(du, u, p, t, a, b): du .= a .* f(t, u) .+ b .* du (the incrementing call form the lsrk.jl docstring states)
- CliMA/ClimaTimeSteppers.jl:src/solvers/rosenbrock.jl:154:step_u! [DIRECT, own body, seen in round 3]: ACCEPTED (COMPUTED), adapter-mediated
  - ClimaTimeSteppers step_u! RosenbrockCache SSPKnoth: ACCEPTED, COMPUTED
  - adapter choices the source does not force: algorithm: RosenbrockAlgorithm(tableau(SSPKnoth())) (rosenbrock.jl:277, the only RosenbrockAlgorithmName subtype); f enters as the explicit tendency T_exp! of ClimaODEFunction (T_imp! = nothing: the source takes W = nothing, rosenbrock.jl:121-125, and k = -fU, 249, i.e. the tableau's method with J = 0); the repository's own Rosenbrock tests pass T_imp! with a Jacobian (Wfact), which the five inputs do not give; f!(du, u, p, t) = (du .= f(t, u)); p = nothing; tspan = (t0, t0 + h); init(prob, alg; dt = h, save = false); int.u is prob.u0, so y0 is copied; state shape (2,), the probe's element type
- CliMA/ClimaTimeSteppers.jl:src/utilities/async_utils.jl:55:step_stages! [DELEGATE, one level, seen in round 3]: UNKNOWN, cause no adapter: not a step map
- WIAS-PDELib/VoronoiFVM.jl:src/vfvm_solver.jl:13:solve_step! [DELEGATE, own body, new]: UNKNOWN, cause no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0)
- WIAS-PDELib/VoronoiFVM.jl:src/vfvm_solver.jl:267:solve_transient! [DELEGATE, own body, new]: UNKNOWN, cause no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0)
- WIAS-PDELib/VoronoiFVM.jl:src/vfvm_solver.jl:551:CommonSolve.solve! [DELEGATE, one level, new]: UNKNOWN, cause no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0)
- gimli-org/pyGIMLi:doc/paper/cg17/example-2.py:69:solveERT [DELEGATE, one level, seen in round 3]: UNKNOWN, cause no adapter: not a step map
- gimli-org/pyGIMLi:pygimli/frameworks/inversion.py:376:InversionBase.oneStep [DELEGATE, one level, new]: UNKNOWN, cause no adapter: not a step map
- gimli-org/pyGIMLi:pygimli/frameworks/inversion.py:731:GaussNewtonInversion.modelUpdate [DELEGATE, own body, new]: UNKNOWN, cause no adapter: not a step map
- gimli-org/pyGIMLi:pygimli/frameworks/lsqrinversion.py:28:LSQRInversion.oneStep [DELEGATE, own body, new]: UNKNOWN, cause no adapter: not a step map
- gimli-org/pyGIMLi:pygimli/frameworks/methodManager.py:416:MethodManager.invert [DELEGATE, one level, new]: UNKNOWN, cause no adapter: not a step map
- gimli-org/pyGIMLi:pygimli/frameworks/methodManager.py:809:MeshMethodManager.invert [DELEGATE, one level, new]: UNKNOWN, cause no adapter: not a step map
- gimli-org/pyGIMLi:pygimli/frameworks/methodManager.py:892:MeshMethodManager.showFit [DELEGATE, one level, new]: UNKNOWN, cause no adapter: not a step map
- gimli-org/pyGIMLi:pygimli/frameworks/modelling.py:119:Modelling.__call__ [DELEGATE, one level, new]: UNKNOWN, cause no adapter: not a step map
- gimli-org/pyGIMLi:pygimli/physics/em/hemmodelling.py:79:HEMmodelling.response_mt [DELEGATE, one level, new]: UNKNOWN, cause no adapter: not a step map
- gimli-org/pyGIMLi:pygimli/physics/em/mt1dmodelling.py:81:MT1dSmoothModelling.response [DELEGATE, one level, seen in round 3]: UNKNOWN, cause no adapter: f is not a right-hand side of y
- gimli-org/pyGIMLi:pygimli/physics/em/vmd.py:262:VMDTimeDomainModelling.calcRhoa [DELEGATE, one level, new]: UNKNOWN, cause no adapter: not a step map
- gimli-org/pyGIMLi:pygimli/physics/em/vmd.py:279:VMDTimeDomainModelling.calcEphiT [DELEGATE, own body, new]: UNKNOWN, cause no adapter: not a step map
- gimli-org/pyGIMLi:pygimli/physics/em/vmd.py:72:VMDModelling.calcEPhiF [DELEGATE, own body, new]: UNKNOWN, cause no adapter: not a step map
- gimli-org/pyGIMLi:pygimli/physics/ert/ertModelling.py:204:ERTModelling.response [DELEGATE, one level, new]: UNKNOWN, cause no adapter: not a step map
- gimli-org/pyGIMLi:pygimli/physics/ert/ertModelling.py:347:ERTModellingReference.createJacobian [DELEGATE, one level, new]: UNKNOWN, cause no adapter: not a step map
- gimli-org/pyGIMLi:pygimli/physics/ert/ipModelling.py:73:DCIPMModelling.__init__ [DELEGATE, one level, seen in round 3]: UNKNOWN, cause no adapter: not a step map
- gimli-org/pyGIMLi:pygimli/physics/ert/ipModelling.py:8:IPSeigelModelling.__init__ [DELEGATE, one level, new]: UNKNOWN, cause no adapter: not a step map
- gimli-org/pyGIMLi:pygimli/physics/traveltime/modelling.py:102:TravelTimeDijkstraModelling.response [DELEGATE, one level, new]: UNKNOWN, cause no adapter: not a step map
- gimli-org/pyGIMLi:pygimli/physics/ves/vesModelling.py:442:VESRhoModelling.response [DELEGATE, one level, new]: UNKNOWN, cause no adapter: not a step map
- gimli-org/pyGIMLi:pygimli/solver/solver.py:2739:RungeKutta.run [DELEGATE, one level, new]: UNKNOWN, cause no adapter: not a step map
- gimli-org/pyGIMLi:pygimli/solver/solver.py:2763:RungeKutta.step [DIRECT, own body, seen in round 3]: ACCEPTED (COMPUTED)
  - pyGIMLi RungeKutta.step order=1: ACCEPTED, COMPUTED
  - pyGIMLi RungeKutta.step order=3: ACCEPTED, COMPUTED
  - pyGIMLi RungeKutta.step order=4: ACCEPTED, COMPUTED
  - pyGIMLi RungeKutta.step order=5: ACCEPTED, COMPUTED
  - adapter choices the source does not force: orders 1, 3, 4, 5 (rk.order is set by the adapter; the 13.5 adapter's set, reused); solver = SimpleNamespace(explicitRHS=lambda u, t: f(t, u)) (argument order from the call site solver.py, glue); start() not called: time, dt, tMax = 1, u, resU = 0 set on the instance as start() would
- idaholab/moose:test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:25:SSPRK.solve [DELEGATE, one level, seen in round 3]: UNKNOWN, cause no adapter: not a step map
- idaholab/moose:test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:35:SSPRK.solveStep [DIRECT, own body, seen in round 3]: ACCEPTED (COMPUTED-WITHIN-BOUND)
  - moose SSPRK.solveStep ssprk11: ACCEPTED, COMPUTED
  - moose SSPRK.solveStep ssprk22: ACCEPTED, COMPUTED
  - moose SSPRK.solveStep ssprk33: ACCEPTED, COMPUTED-WITHIN-BOUND
  - adapter choices the source does not force: tables ssprk11, ssprk22, ssprk33 (every SSPRK instance the file defines)
- mdolab/adflow:adflow/pyADflow.py:1847:ADFLOW.solveCL [DELEGATE, one level, new]: UNKNOWN, cause environment
- simpeg/simpeg:examples/20-published/plot_heagyetal2017_casing.py:432:PrimSecCasingExample.solvePrimary [DELEGATE, one level, new]: UNKNOWN, cause no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0)
- simpeg/simpeg:examples/20-published/plot_heagyetal2017_casing.py:605:PrimSecCasingExample.solveSecondary [DELEGATE, one level, seen in round 3]: UNKNOWN, cause no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0)
- simpeg/simpeg:simpeg/electromagnetics/static/induced_polarization/simulation.py:130:BaseIPSimulation.forward [DELEGATE, one level, new]: UNKNOWN, cause no adapter: not a step map
- simpeg/simpeg:simpeg/electromagnetics/static/spectral_induced_polarization/simulation.py:428:BaseSIPSimulation.forward [DELEGATE, own body, new]: UNKNOWN, cause no adapter: not a step map
- simpeg/simpeg:simpeg/models.py:32:Model.transformDeriv [DIRECT, one level, seen in round 3]: UNKNOWN, cause no adapter: not a step map
- trixi-framework/Trixi.jl:src/callbacks_step/euler_acoustics_coupling.jl:171:(::EulerAcousticsCouplingCallback) [DIRECT, one level, seen in round 3]: UNKNOWN, cause no adapter: not a step map (probe extended after observing this repo's failure sites; no outcome observed)
- trixi-framework/Trixi.jl:src/semidiscretization/semidiscretization_euler_gravity.jl:238:rhs_hyperbolic! [DELEGATE, one level, new]: UNKNOWN, cause no adapter: not a step map (probe extended after observing this repo's failure sites; no outcome observed)
- trixi-framework/Trixi.jl:src/time_integration/methods_2N.jl:131:step! [DIRECT, own body, seen in round 3]: ACCEPTED (COMPUTED), adapter-mediated (probe extended after observing this repo's failure sites; no outcome observed)
  - Trixi step! SimpleIntegrator2N CarpenterKennedy2N54: ACCEPTED, COMPUTED (probe extended after observing this repo's failure sites; no outcome observed)
  - Trixi step! SimpleIntegrator2N CarpenterKennedy2N43: ACCEPTED, COMPUTED (probe extended after observing this repo's failure sites; no outcome observed)
  - adapter choices the source does not force: algorithm: each SimpleAlgorithm2N subtype in methods_2N.jl (CarpenterKennedy2N54 :24, CarpenterKennedy2N43 :63), one config each; f!(du, u, p, t) = (du .= f(t, u)): step! calls integrator.f(du, u, p, t) (in place forced; the wrapper is ours); p omitted (SciMLBase NullParameters; step! only forwards it to f); callback = nothing (the default; no callback runs); tspan = (t0, t0 + 10h): only limit_dt! and tstops read the end; dt stays h; state shape (2,), the probe's element type (no Float64 conversion) (probe extended after observing this repo's failure sites; no outcome observed)
- trixi-framework/Trixi.jl:src/time_integration/methods_3Sstar.jl:175:step! [DELEGATE, own body, new]: ACCEPTED (COMPUTED-WITHIN-BOUND), adapter-mediated (probe extended after observing this repo's failure sites; no outcome observed)
  - Trixi step! SimpleIntegrator3Sstar HypDiffN3Erk3Sstar52: ACCEPTED, COMPUTED-WITHIN-BOUND (probe extended after observing this repo's failure sites; no outcome observed)
  - Trixi step! SimpleIntegrator3Sstar ParsaniKetchesonDeconinck3Sstar94: ACCEPTED, COMPUTED-WITHIN-BOUND (probe extended after observing this repo's failure sites; no outcome observed)
  - Trixi step! SimpleIntegrator3Sstar ParsaniKetchesonDeconinck3Sstar32: ACCEPTED, COMPUTED-WITHIN-BOUND (probe extended after observing this repo's failure sites; no outcome observed)
  - adapter choices the source does not force: algorithm: each SimpleAlgorithm3Sstar subtype in methods_3Sstar.jl (HypDiffN3Erk3Sstar52 :17, ParsaniKetchesonDeconinck3Sstar94 :57, ParsaniKetchesonDeconinck3Sstar32 :109), one config each; f!(du, u, p, t) = (du .= f(t, u)): step! calls prob.f(du, u, p, t_stage) (methods_3Sstar.jl:193; the wrapper is ours); p omitted (SciMLBase NullParameters; step! only forwards it to f); callback = nothing (the default; no callback runs); tspan = (t0, t0 + 10h): only limit_dt! and tstops read the end; dt stays h; state shape (2,), the probe's element type (no Float64 conversion) (probe extended after observing this repo's failure sites; no outcome observed)
- trixi-framework/Trixi.jl:src/time_integration/methods_SSP.jl:147:solve! [DELEGATE, one level, new]: UNKNOWN, cause no adapter: not a step map (probe extended after observing this repo's failure sites; no outcome observed)
- trixi-framework/Trixi.jl:src/time_integration/methods_SSP.jl:170:step! [DIRECT, own body, seen in round 3]: ACCEPTED (COMPUTED), adapter-mediated (probe extended after observing this repo's failure sites; no outcome observed)
  - Trixi step! SimpleIntegratorSSP SimpleSSPRK33: ACCEPTED, COMPUTED (probe extended after observing this repo's failure sites; no outcome observed)
  - adapter choices the source does not force: algorithm: SimpleSSPRK33() (methods_SSP.jl:23, the only SimpleAlgorithmSSP subtype), default stage_callbacks = (); f!(du, u, p, t) = (du .= f(t, u)): step! calls integrator.f(du, u, p, t) (in place forced; the wrapper is ours); p omitted (SciMLBase NullParameters; step! only forwards it to f); callback = nothing (the default; no callback runs); tspan = (t0, t0 + 10h): only limit_dt! and tstops read the end; dt stays h; state shape (2,), the probe's element type (no Float64 conversion) (probe extended after observing this repo's failure sites; no outcome observed)
- trixi-framework/Trixi.jl:src/time_integration/paired_explicit_runge_kutta/methods_PERK2.jl:244:step! [DELEGATE, one level, seen in round 3]: ACCEPTED (COMPUTED), adapter-mediated (probe extended after observing this repo's failure sites; no outcome observed)
  - Trixi step! PairedExplicitRK2Integrator PairedExplicitRK2: ACCEPTED, COMPUTED (probe extended after observing this repo's failure sites; no outcome observed)
  - adapter choices the source does not force: algorithm: PairedExplicitRK2(2, "") (methods_PERK2.jl:152): num_stages = 2 is the only instance built without a coefficient file, a semidiscretization or the Convex/ECOS extension (num_coeffs_max = 0, methods_PERK2.jl:76-81); default bS = 1.0, cS = 0.5; f!(du, u, p, t) = (du .= f(t, u)): step! calls integrator.f(du, u, p, t) (in place forced; the wrapper is ours); p omitted (SciMLBase NullParameters; step! only forwards it to f); callback = nothing (the default; no callback runs); tspan = (t0, t0 + 10h): only limit_dt! and tstops read the end; dt stays h; state shape (2,), the probe's element type (no Float64 conversion) (probe extended after observing this repo's failure sites; no outcome observed)
- trixi-framework/Trixi.jl:src/time_integration/paired_explicit_runge_kutta/methods_PERK3.jl:241:step! [DELEGATE, one level, new]: UNKNOWN, cause no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) (probe extended after observing this repo's failure sites; no outcome observed)
- trixi-framework/Trixi.jl:src/time_integration/paired_explicit_runge_kutta/methods_PERK4.jl:240:PERK4_kS2_to_kS! [DIRECT, own body, seen in round 3]: UNKNOWN, cause no adapter: not a step map (probe extended after observing this repo's failure sites; no outcome observed)
- trixi-framework/Trixi.jl:src/time_integration/paired_explicit_runge_kutta/methods_PERK4.jl:282:step! [DELEGATE, one level, new]: UNKNOWN, cause no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) (probe extended after observing this repo's failure sites; no outcome observed)
- trixi-framework/Trixi.jl:src/time_integration/paired_explicit_runge_kutta/paired_explicit_runge_kutta.jl:108:PERK_ki! [DIRECT, own body, seen in round 3]: UNKNOWN, cause no adapter: not a step map (probe extended after observing this repo's failure sites; no outcome observed)
- trixi-framework/Trixi.jl:src/time_integration/paired_explicit_runge_kutta/paired_explicit_runge_kutta.jl:96:PERK_k2! [DIRECT, own body, seen in round 3]: UNKNOWN, cause no adapter: not a step map (probe extended after observing this repo's failure sites; no outcome observed)
- trixi-framework/Trixi.jl:src/time_integration/time_integration.jl:111:solve! [DELEGATE, one level, seen in round 3]: UNKNOWN, cause no adapter: not a step map (probe extended after observing this repo's failure sites; no outcome observed)
- usnistgov/fipy:fipy/steppers/stepper.py:42:Stepper.step [DIRECT, one level, seen in round 3]: UNKNOWN, cause no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0)
- usnistgov/fipy:fipy/terms/__init__.py:6:ExplicitVariableError.__init__ [DELEGATE, one level, new]: UNKNOWN, cause no adapter: not a step map

## Rejections by class, with raise site

- none

## UNKNOWN by cause

- environment: 1
  - mdolab/adflow:adflow/pyADflow.py:1847:ADFLOW.solveCL
- no adapter: f is not a right-hand side of y: 1
  - gimli-org/pyGIMLi:pygimli/physics/em/mt1dmodelling.py:81:MT1dSmoothModelling.response
- no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0): 8
  - WIAS-PDELib/VoronoiFVM.jl:src/vfvm_solver.jl:13:solve_step!
  - WIAS-PDELib/VoronoiFVM.jl:src/vfvm_solver.jl:267:solve_transient!
  - WIAS-PDELib/VoronoiFVM.jl:src/vfvm_solver.jl:551:CommonSolve.solve!
  - simpeg/simpeg:examples/20-published/plot_heagyetal2017_casing.py:432:PrimSecCasingExample.solvePrimary
  - simpeg/simpeg:examples/20-published/plot_heagyetal2017_casing.py:605:PrimSecCasingExample.solveSecondary
  - trixi-framework/Trixi.jl:src/time_integration/paired_explicit_runge_kutta/methods_PERK3.jl:241:step! (probe extended after observing this repo's failure sites; no outcome observed)
  - trixi-framework/Trixi.jl:src/time_integration/paired_explicit_runge_kutta/methods_PERK4.jl:282:step! (probe extended after observing this repo's failure sites; no outcome observed)
  - usnistgov/fipy:fipy/steppers/stepper.py:42:Stepper.step
- no adapter: not a step map: 40
  - CliMA/ClimaTimeSteppers.jl:src/nl_solvers/newtons_method.jl:567:solve_krylov!
  - CliMA/ClimaTimeSteppers.jl:src/nl_solvers/newtons_method.jl:745:solve_newton!
  - CliMA/ClimaTimeSteppers.jl:src/solvers/imex_ark.jl:108:update_stage!
  - CliMA/ClimaTimeSteppers.jl:src/solvers/imex_ark.jl:110:update_stage!
  - CliMA/ClimaTimeSteppers.jl:src/solvers/imex_ark.jl:114:update_stage!
  - CliMA/ClimaTimeSteppers.jl:src/solvers/imex_ark.jl:177:solve_stage_implicit!
  - CliMA/ClimaTimeSteppers.jl:src/solvers/imex_ark.jl:298:solve_implicit_equation!
  - CliMA/ClimaTimeSteppers.jl:src/solvers/imex_ssprk.jl:141:update_stage!
  - CliMA/ClimaTimeSteppers.jl:src/utilities/async_utils.jl:55:step_stages!
  - gimli-org/pyGIMLi:doc/paper/cg17/example-2.py:69:solveERT
  - gimli-org/pyGIMLi:pygimli/frameworks/inversion.py:376:InversionBase.oneStep
  - gimli-org/pyGIMLi:pygimli/frameworks/inversion.py:731:GaussNewtonInversion.modelUpdate
  - gimli-org/pyGIMLi:pygimli/frameworks/lsqrinversion.py:28:LSQRInversion.oneStep
  - gimli-org/pyGIMLi:pygimli/frameworks/methodManager.py:416:MethodManager.invert
  - gimli-org/pyGIMLi:pygimli/frameworks/methodManager.py:809:MeshMethodManager.invert
  - gimli-org/pyGIMLi:pygimli/frameworks/methodManager.py:892:MeshMethodManager.showFit
  - gimli-org/pyGIMLi:pygimli/frameworks/modelling.py:119:Modelling.__call__
  - gimli-org/pyGIMLi:pygimli/physics/em/hemmodelling.py:79:HEMmodelling.response_mt
  - gimli-org/pyGIMLi:pygimli/physics/em/vmd.py:262:VMDTimeDomainModelling.calcRhoa
  - gimli-org/pyGIMLi:pygimli/physics/em/vmd.py:279:VMDTimeDomainModelling.calcEphiT
  - gimli-org/pyGIMLi:pygimli/physics/em/vmd.py:72:VMDModelling.calcEPhiF
  - gimli-org/pyGIMLi:pygimli/physics/ert/ertModelling.py:204:ERTModelling.response
  - gimli-org/pyGIMLi:pygimli/physics/ert/ertModelling.py:347:ERTModellingReference.createJacobian
  - gimli-org/pyGIMLi:pygimli/physics/ert/ipModelling.py:73:DCIPMModelling.__init__
  - gimli-org/pyGIMLi:pygimli/physics/ert/ipModelling.py:8:IPSeigelModelling.__init__
  - gimli-org/pyGIMLi:pygimli/physics/traveltime/modelling.py:102:TravelTimeDijkstraModelling.response
  - gimli-org/pyGIMLi:pygimli/physics/ves/vesModelling.py:442:VESRhoModelling.response
  - gimli-org/pyGIMLi:pygimli/solver/solver.py:2739:RungeKutta.run
  - idaholab/moose:test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:25:SSPRK.solve
  - simpeg/simpeg:simpeg/electromagnetics/static/induced_polarization/simulation.py:130:BaseIPSimulation.forward
  - simpeg/simpeg:simpeg/electromagnetics/static/spectral_induced_polarization/simulation.py:428:BaseSIPSimulation.forward
  - simpeg/simpeg:simpeg/models.py:32:Model.transformDeriv
  - trixi-framework/Trixi.jl:src/callbacks_step/euler_acoustics_coupling.jl:171:(::EulerAcousticsCouplingCallback) (probe extended after observing this repo's failure sites; no outcome observed)
  - trixi-framework/Trixi.jl:src/semidiscretization/semidiscretization_euler_gravity.jl:238:rhs_hyperbolic! (probe extended after observing this repo's failure sites; no outcome observed)
  - trixi-framework/Trixi.jl:src/time_integration/methods_SSP.jl:147:solve! (probe extended after observing this repo's failure sites; no outcome observed)
  - trixi-framework/Trixi.jl:src/time_integration/paired_explicit_runge_kutta/methods_PERK4.jl:240:PERK4_kS2_to_kS! (probe extended after observing this repo's failure sites; no outcome observed)
  - trixi-framework/Trixi.jl:src/time_integration/paired_explicit_runge_kutta/paired_explicit_runge_kutta.jl:108:PERK_ki! (probe extended after observing this repo's failure sites; no outcome observed)
  - trixi-framework/Trixi.jl:src/time_integration/paired_explicit_runge_kutta/paired_explicit_runge_kutta.jl:96:PERK_k2! (probe extended after observing this repo's failure sites; no outcome observed)
  - trixi-framework/Trixi.jl:src/time_integration/time_integration.jl:111:solve! (probe extended after observing this repo's failure sites; no outcome observed)
  - usnistgov/fipy:fipy/terms/__init__.py:6:ExplicitVariableError.__init__

## CANDIDATE lines (R4-(i) (a); every one is on the trace list)

- gimli-org/pyGIMLi:pygimli/solver/solver.py:2763:RungeKutta.step | pyGIMLi RungeKutta.step order=3 [AUTONOMOUS-VS-NONAUTONOMOUS]: non-autonomous order 1 (extended non-autonomous conditions hold exactly up to 1, order 2 excluded) < autonomous order 3 (autonomous profile: 1..3 VERIFIED, 4 COMPUTED-OUTSIDE-BOUND); stage times inconsistent in rows [2, 3] (c_i != sum_j a_ij; c = ['0', '0', '0']) -- already known (findings/pygimli_rk3_stage_time.md), not a round-4 discovery

## INCONCLUSIVE lines by reason (R4-(i) (b))

- DIRECT, 13.4 fit consistent with no p: 2
  - idaholab/moose:test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:35:SSPRK.solveStep | moose SSPRK.solveStep ssprk33 [LAYERS]: decay: layer 2: 13.4 fit 2.9685605443633265 (spread 0.44024437704685626) CONSISTENT with no p
  - idaholab/moose:test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:35:SSPRK.solveStep | moose SSPRK.solveStep ssprk33 [LAYERS]: rotation: layer 2: 13.4 fit 2.968907839906793 (spread 0.4435873184037664) CONSISTENT with no p
- DIRECT, checker refusal: 1
  - CliMA/ClimaTimeSteppers.jl:src/solvers/lsrk.jl:56:step_u! | ClimaTimeSteppers step_u! LSRK144NiegemannDiehlBusch [CLAIM]: claim 4 (src/solvers/lsrk.jl:13): checker refusal: Unsupported: 14 stages: this module decides 1..8
- DIRECT, layer 2 not run (no pinned Julia layer-2 code): 7
  - CliMA/ClimaTimeSteppers.jl:src/solvers/lsrk.jl:56:step_u! | ClimaTimeSteppers step_u! LSRK144NiegemannDiehlBusch [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/solvers/lsrk.jl:56:step_u! | ClimaTimeSteppers step_u! LSRK54CarpenterKennedy [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/solvers/lsrk.jl:56:step_u! | ClimaTimeSteppers step_u! LSRKEulerMethod [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/solvers/rosenbrock.jl:154:step_u! | ClimaTimeSteppers step_u! RosenbrockCache SSPKnoth [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - trixi-framework/Trixi.jl:src/time_integration/methods_2N.jl:131:step! | Trixi step! SimpleIntegrator2N CarpenterKennedy2N54 [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python) (probe extended after observing this repo's failure sites; no outcome observed)
  - trixi-framework/Trixi.jl:src/time_integration/methods_2N.jl:131:step! | Trixi step! SimpleIntegrator2N CarpenterKennedy2N43 [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python) (probe extended after observing this repo's failure sites; no outcome observed)
  - trixi-framework/Trixi.jl:src/time_integration/methods_SSP.jl:170:step! | Trixi step! SimpleIntegratorSSP SimpleSSPRK33 [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python) (probe extended after observing this repo's failure sites; no outcome observed)
- DELEGATE, claim above the decided range: 2
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) ARS343 [CLAIM]: stated claim 3 (src/solvers/imex_tableaus.jl:307) is above the highest decided order: certified >= 2 (autonomous profile: 1..2 COMPUTED-WITHIN-BOUND, 3 UNDECIDED (undecided above))
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) ARK548L2SA2 [CLAIM]: stated claim 5 (src/solvers/imex_tableaus.jl:988) is above the highest decided order: certified >= 4 (autonomous profile: 1..4 COMPUTED-WITHIN-BOUND; the checker decides orders 1..4 only)
- DELEGATE, layer 2 not run (no pinned Julia layer-2 code): 38
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) ARS111 [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) ARS121 [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) ARS122 [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) ARS233 [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) ARS232 [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) ARS222 [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) ARS343 [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) ARS443 [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) IMKG232a [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) IMKG232b [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) IMKG242a [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) IMKG242b [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) IMKG243a [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) IMKG252a [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) IMKG252b [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) IMKG253a [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) IMKG253b [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) IMKG254a [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) IMKG254b [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) IMKG254c [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) IMKG342a [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) IMKG343a [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) DBM453 [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) HOMMEM1 [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) ARK437L2SA1 [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) ARK548L2SA2 [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) SSP222 [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) SSP322 [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) SSP332 [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) SSP433 [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) RK4 [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) SSP22Heuns [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) SSP33ShuOsher [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) SSPKnoth [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python)
  - trixi-framework/Trixi.jl:src/time_integration/methods_3Sstar.jl:175:step! | Trixi step! SimpleIntegrator3Sstar HypDiffN3Erk3Sstar52 [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python) (probe extended after observing this repo's failure sites; no outcome observed)
  - trixi-framework/Trixi.jl:src/time_integration/methods_3Sstar.jl:175:step! | Trixi step! SimpleIntegrator3Sstar ParsaniKetchesonDeconinck3Sstar94 [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python) (probe extended after observing this repo's failure sites; no outcome observed)
  - trixi-framework/Trixi.jl:src/time_integration/methods_3Sstar.jl:175:step! | Trixi step! SimpleIntegrator3Sstar ParsaniKetchesonDeconinck3Sstar32 [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python) (probe extended after observing this repo's failure sites; no outcome observed)
  - trixi-framework/Trixi.jl:src/time_integration/paired_explicit_runge_kutta/methods_PERK2.jl:244:step! | Trixi step! PairedExplicitRK2Integrator PairedExplicitRK2 [LAYERS]: layer 2 not run: no pinned Julia layer-2 code (13.4 code is Python) (probe extended after observing this repo's failure sites; no outcome observed)

## NO STATED CLAIM (R4-(i) (c), (e))

Configurations run with NO STATED CLAIM: 6.
- gimli-org/pyGIMLi:pygimli/solver/solver.py:2763:RungeKutta.step | pyGIMLi RungeKutta.step order=3: no comment or docstring on the branch pygimli/solver/solver.py:2774-2783 (class docstring 'TODO DOCUMENT ME', pygimli/solver/solver.py:2710); order == 3 (pygimli/solver/solver.py:2774) is a branch selector; no listed method name on the class, step or this branch (rk4a/rk4b/rk4c, pygimli/solver/solver.py:2711-2725, are not the token 'rk4')
- idaholab/moose:test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:35:SSPRK.solveStep | moose SSPRK.solveStep ssprk11: no listed method name on the code that runs: class SSPRK (test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:17-45) has no docstring or comment and its identifiers hold none ('SSPRK' alone is not listed); solveStep (test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:35-45) has no branch on the method, the table is data; 'SSPRK11' occurs only at test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:61, a string argument and the module-level name of the script's gold-value driver, which is not the code that runs (s14 R4-(i) DATA)
- idaholab/moose:test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:35:SSPRK.solveStep | moose SSPRK.solveStep ssprk22: no listed method name on the code that runs: class SSPRK (test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:17-45) has no docstring or comment and its identifiers hold none ('SSPRK' alone is not listed); solveStep (test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:35-45) has no branch on the method, the table is data; 'SSPRK22' occurs only at test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:62, a string argument and the module-level name of the script's gold-value driver, which is not the code that runs (s14 R4-(i) DATA)
- idaholab/moose:test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:35:SSPRK.solveStep | moose SSPRK.solveStep ssprk33: no listed method name on the code that runs: class SSPRK (test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:17-45) has no docstring or comment and its identifiers hold none ('SSPRK' alone is not listed); solveStep (test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:35-45) has no branch on the method, the table is data; 'SSPRK33' occurs only at test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:63-64, a string argument and the module-level name of the script's gold-value driver, which is not the code that runs (s14 R4-(i) DATA)
- trixi-framework/Trixi.jl:src/time_integration/methods_3Sstar.jl:175:step! | Trixi step! SimpleIntegrator3Sstar ParsaniKetchesonDeconinck3Sstar94: the docstring (src/time_integration/methods_3Sstar.jl:49-56) cites a paper only; no order is stated on the type, its fields or step!, and no convention in the source gives the digits of the name a meaning (probe extended after observing this repo's failure sites; no outcome observed)
- trixi-framework/Trixi.jl:src/time_integration/methods_3Sstar.jl:175:step! | Trixi step! SimpleIntegrator3Sstar ParsaniKetchesonDeconinck3Sstar32: the docstring (src/time_integration/methods_3Sstar.jl:101-108) cites a paper only; no order is stated on the type, its fields or step!, and no convention in the source gives the digits of the name a meaning (probe extended after observing this repo's failure sites; no outcome observed)

Configurations that had a round-3 claim and moved to NO STATED CLAIM under (c), per repository (counted over the configurations run in round 4):
- gimli-org/pyGIMLi: 1 (pyGIMLi RungeKutta.step order=3)
- idaholab/moose: 3 (moose SSPRK.solveStep ssprk11; moose SSPRK.solveStep ssprk22; moose SSPRK.solveStep ssprk33)

## 13.7

Rejection sample (seed '20261205:rej4'): 0 of 0 rejections; ACCEPTED maps with a non-forced adapter choice: 5. The list is rejection_sample_r4.json and the check list HANDCHECK_R4.md; checks are model-session review, founder-recorded and have not been done.

Trace list ((f)): 1 CANDIDATE lines in trace_list_r4.json / trace_list_r4.md, with a checklist; each is checked by model-session review, founder-recorded; none is traced here.

## Layer 2 (13.4; Python configurations only, no pinned Julia layer-2 code)

- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) ARK437L2SA1: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) ARK548L2SA2: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) ARS111: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) ARS121: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) ARS122: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) ARS222: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) ARS232: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) ARS233: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) ARS343: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) ARS443: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) DBM453: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) HOMMEM1: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) IMKG232a: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) IMKG232b: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) IMKG242a: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) IMKG242b: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) IMKG243a: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) IMKG252a: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) IMKG252b: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) IMKG253a: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) IMKG253b: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) IMKG254a: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) IMKG254b: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) IMKG254c: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) IMKG342a: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) IMKG343a: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) RK4: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) SSP222: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) SSP22Heuns: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) SSP322: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) SSP332: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) SSP33ShuOsher: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) SSP433: not run
- CliMA/ClimaTimeSteppers.jl:src/integrators.jl:449:step_u! | ClimaTimeSteppers step_u!(integrator) SSPKnoth: not run
- CliMA/ClimaTimeSteppers.jl:src/solvers/lsrk.jl:56:step_u! | ClimaTimeSteppers step_u! LSRK144NiegemannDiehlBusch: not run
- CliMA/ClimaTimeSteppers.jl:src/solvers/lsrk.jl:56:step_u! | ClimaTimeSteppers step_u! LSRK54CarpenterKennedy: not run
- CliMA/ClimaTimeSteppers.jl:src/solvers/lsrk.jl:56:step_u! | ClimaTimeSteppers step_u! LSRKEulerMethod: not run
- CliMA/ClimaTimeSteppers.jl:src/solvers/rosenbrock.jl:154:step_u! | ClimaTimeSteppers step_u! RosenbrockCache SSPKnoth: not run
- gimli-org/pyGIMLi:pygimli/solver/solver.py:2763:RungeKutta.step | pyGIMLi RungeKutta.step order=1: CONSISTENT
- gimli-org/pyGIMLi:pygimli/solver/solver.py:2763:RungeKutta.step | pyGIMLi RungeKutta.step order=3: INCONCLUSIVE
- gimli-org/pyGIMLi:pygimli/solver/solver.py:2763:RungeKutta.step | pyGIMLi RungeKutta.step order=4: CONSISTENT
- gimli-org/pyGIMLi:pygimli/solver/solver.py:2763:RungeKutta.step | pyGIMLi RungeKutta.step order=5: CONSISTENT
- idaholab/moose:test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:35:SSPRK.solveStep | moose SSPRK.solveStep ssprk11: CONSISTENT
- idaholab/moose:test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:35:SSPRK.solveStep | moose SSPRK.solveStep ssprk22: CONSISTENT
- idaholab/moose:test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:35:SSPRK.solveStep | moose SSPRK.solveStep ssprk33: INCONCLUSIVE
- trixi-framework/Trixi.jl:src/time_integration/methods_2N.jl:131:step! | Trixi step! SimpleIntegrator2N CarpenterKennedy2N43: not run (probe extended after observing this repo's failure sites; no outcome observed)
- trixi-framework/Trixi.jl:src/time_integration/methods_2N.jl:131:step! | Trixi step! SimpleIntegrator2N CarpenterKennedy2N54: not run (probe extended after observing this repo's failure sites; no outcome observed)
- trixi-framework/Trixi.jl:src/time_integration/methods_3Sstar.jl:175:step! | Trixi step! SimpleIntegrator3Sstar HypDiffN3Erk3Sstar52: not run (probe extended after observing this repo's failure sites; no outcome observed)
- trixi-framework/Trixi.jl:src/time_integration/methods_3Sstar.jl:175:step! | Trixi step! SimpleIntegrator3Sstar ParsaniKetchesonDeconinck3Sstar32: not run (probe extended after observing this repo's failure sites; no outcome observed)
- trixi-framework/Trixi.jl:src/time_integration/methods_3Sstar.jl:175:step! | Trixi step! SimpleIntegrator3Sstar ParsaniKetchesonDeconinck3Sstar94: not run (probe extended after observing this repo's failure sites; no outcome observed)
- trixi-framework/Trixi.jl:src/time_integration/methods_SSP.jl:170:step! | Trixi step! SimpleIntegratorSSP SimpleSSPRK33: not run (probe extended after observing this repo's failure sites; no outcome observed)
- trixi-framework/Trixi.jl:src/time_integration/paired_explicit_runge_kutta/methods_PERK2.jl:244:step! | Trixi step! PairedExplicitRK2Integrator PairedExplicitRK2: not run (probe extended after observing this repo's failure sites; no outcome observed)
