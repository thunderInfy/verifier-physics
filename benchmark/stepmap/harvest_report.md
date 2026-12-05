# Round 3 harvest report (s13.6-13.8, AMENDMENT C contract rule, AMENDMENT D adapters)

harvest.py sha256 `5eb06a33e63e2633d65a52b432c72a5a5c2f2fe199a7a8ba81450e5cdecf6406`, manifest sha256 `6ea0bfc9edee7ad121b629da8e0e509f5d037c5f483d4f4ae89b46f44f1dcbde`; starts: 1 (restarts: 0; a restart with no code change is the same run).

## Population finding (read from the code before the run; before any verdict)

Of 392 harvested maps, 7 got an adapter; 346 are not step maps, 33 need mesh/domain/solver set-up beyond (f, alg, y0, h, t0), 6 have f not as a right-hand side of y, and 0 have an unreadable signature (recounted from reasons.json, sha256 `a70e7deb760e9d992f637581ee5815987d79632b109fd203984cae52d4cbde80`).

- DIRECT: 242 maps; adapter 6; not a step map 212; needs mesh/solver set-up 22; f not a RHS 2; signature unreadable 0
- DELEGATE: 150 maps; adapter 1; not a step map 134; needs mesh/solver set-up 11; f not a RHS 4; signature unreadable 0

So almost every UNKNOWN below is a map that is not a step map or that the five inputs cannot drive; the 13.8 rate is low for that reason (see 'How many maps are step maps').

## DIRECT (242 maps; population 242; headline, exact counts over all DIRECT maps)

- accepted: 4 (exact table 3, within bound 1)
- INCREMENT-ONLY (AFFINE-BUT-INCONSISTENT, contract evidence needed; never a CANDIDATE): 0
- AFFINE-BUT-INCONSISTENT not flagged: 0
- rejections by class: none
- UNKNOWN by cause:
  - adapter construction failed: 1 (trixi-framework/Trixi.jl 1)
  - crash: 1 (trixi-framework/Trixi.jl 1)
  - environment: 6 (mdolab/adflow 5, vavrines/Kinetic.jl 1)
  - no adapter: f is not a right-hand side of y: 2 (CliMA/ClimaTimeSteppers.jl 1, gimli-org/pyGIMLi 1)
  - no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0): 21 (FiniteVolumeTransportPhenomena/JFVTool.jl 2, GeoscienceAustralia/anuga_core 16, trixi-framework/Trixi.jl 2, usnistgov/fipy 1)
  - no adapter: not a step map: 207 (CliMA/ClimaTimeSteppers.jl 28, FiniteVolumeTransportPhenomena/JFVTool.jl 23, GeoscienceAustralia/anuga_core 9, WIAS-PDELib/VoronoiFVM.jl 18, code-saturne/code_saturne 1, gimli-org/pyGIMLi 10, idaholab/moose 1, mberto79/XCALibre.jl 12, simpeg/discretize 2, simpeg/simpeg 17, sintefmath/Jutul.jl 11, stfc/PSyclone 18, trixi-framework/Trixi.jl 57)
- candidates: 4
  - CliMA/ClimaTimeSteppers.jl:src/solvers/lsrk.jl:56:step_u! | ClimaTimeSteppers step_u! LSRK144NiegemannDiehlBusch: below the translated claim: certified order 0 < claimed 4 (lsrk.jl:13 docstring '14 stages, order 4')
  - gimli-org/pyGIMLi:pygimli/solver/solver.py:2763:RungeKutta.step | pyGIMLi RungeKutta.step order=3: layer 1 vs layer 2 on forced: layer-1 order 0, layer 2 fits 1 (CONSISTENT with p = 1)
  - gimli-org/pyGIMLi:pygimli/solver/solver.py:2763:RungeKutta.step | pyGIMLi RungeKutta.step order=3: layer 1 vs layer 2 on riccati: layer-1 order 0, layer 2 fits 1 (CONSISTENT with p = 1)
  - gimli-org/pyGIMLi:pygimli/solver/solver.py:2763:RungeKutta.step | pyGIMLi RungeKutta.step order=5: below the translated claim: certified order 4 < claimed 5 (solver.py:2763-2815, the order attribute)
- J = 0 notes (never CANDIDATEs): 0
- maps that got an adapter (verdict per configuration, with the caveats):
  - CliMA/ClimaTimeSteppers.jl:src/solvers/lsrk.jl:56:step_u! [R0]: ACCEPTED (COMPUTED)
    - ClimaTimeSteppers step_u! LSRK144NiegemannDiehlBusch: ACCEPTED, COMPUTED, certified order autonomous 0 / non-autonomous 0; claim 4 (lsrk.jl:13 docstring '14 stages, order 4')
    - ClimaTimeSteppers step_u! LSRK54CarpenterKennedy: ACCEPTED, COMPUTED, certified order autonomous 4 / non-autonomous 4; claim 4 (lsrk.jl:12 docstring '5 stages, order 4')
    - ClimaTimeSteppers step_u! LSRKEulerMethod: ACCEPTED, COMPUTED, certified order autonomous 1 / non-autonomous 1; claim 1 (lsrk.jl:11 docstring 'forward Euler (1 stage, order 1)')
  - CliMA/ClimaTimeSteppers.jl:src/solvers/rosenbrock.jl:154:step_u! [R2', adapter-mediated]: ACCEPTED (COMPUTED)
    - ClimaTimeSteppers step_u! RosenbrockCache SSPKnoth: ACCEPTED, COMPUTED, certified order autonomous 3 / non-autonomous 3; claim 2 (rosenbrock.jl:269 docstring 'A 3-stage, 2nd-order Rosenbrock method' (claimed for the Rosenbrock method; the adapter runs it with J = 0)). CAVEAT: the adapter runs with T_imp! = nothing, so W = nothing and the tableau acts with J = 0: a verdict here is about that explicit reduction, not the Rosenbrock method or the W-method
  - gimli-org/pyGIMLi:pygimli/solver/solver.py:2763:RungeKutta.step [R0]: ACCEPTED (COMPUTED)
    - pyGIMLi RungeKutta.step order=1: ACCEPTED, COMPUTED, certified order autonomous 1 / non-autonomous 1; claim 1 (solver.py:2763-2815, the order attribute (step() branches on it))
    - pyGIMLi RungeKutta.step order=3: ACCEPTED, COMPUTED, certified order autonomous 3 / non-autonomous 0; claim 3 (solver.py:2763-2815, the order attribute)
    - pyGIMLi RungeKutta.step order=4: ACCEPTED, COMPUTED, certified order autonomous 4 / non-autonomous 4; claim 4 (solver.py:2763-2815, the order attribute)
    - pyGIMLi RungeKutta.step order=5: ACCEPTED, COMPUTED, certified order autonomous 4 / non-autonomous 4; claim 5 (solver.py:2763-2815, the order attribute)
  - idaholab/moose:test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:35:SSPRK.solveStep [R0]: ACCEPTED (COMPUTED-WITHIN-BOUND)
    - moose SSPRK.solveStep ssprk11: ACCEPTED, COMPUTED, certified order autonomous 1 / non-autonomous 1; claim 1 (compute_gold_values.py:61, name SSPRK11 (SSPRK(s, p): p = 1))
    - moose SSPRK.solveStep ssprk22: ACCEPTED, COMPUTED, certified order autonomous 2 / non-autonomous 2; claim 2 (compute_gold_values.py:62, name SSPRK22 (p = 2))
    - moose SSPRK.solveStep ssprk33: ACCEPTED, COMPUTED-WITHIN-BOUND, certified order autonomous 3 / non-autonomous 3; claim 3 (compute_gold_values.py:63, name SSPRK33 (p = 3))
  - trixi-framework/Trixi.jl:src/time_integration/methods_2N.jl:131:step! [R2', adapter-mediated]: UNKNOWN
    - Trixi step! SimpleIntegrator2N CarpenterKennedy2N54: UNKNOWN, cause crash; claim 4 (methods_2N.jl:18 docstring 'Fourth-order 2N-storage Runge-Kutta schemes' (the name: 5 stages, order 4))
    - Trixi step! SimpleIntegrator2N CarpenterKennedy2N43: UNKNOWN, cause crash; claim 3 (methods_2N.jl:57 docstring 'Third-order 2N-storage Runge-Kutta schemes' (the name: 4 stages, order 3))
  - trixi-framework/Trixi.jl:src/time_integration/methods_SSP.jl:170:step! [R2', adapter-mediated]: UNKNOWN
    - Trixi step! SimpleIntegratorSSP SimpleSSPRK33: UNKNOWN, cause adapter construction failed: AdapterConstructionFailed: MethodError: no method matching ExactNum(::Int64); claim 3 (methods_SSP.jl:15 docstring 'The third-order SSP Runge-Kutta method of Shu and Osher')
- per repository: CliMA/ClimaTimeSteppers.jl: ACCEPTED 2, UNKNOWN no adapter: f is not a right-hand side of y 1, UNKNOWN no adapter: not a step map 28; FiniteVolumeTransportPhenomena/JFVTool.jl: UNKNOWN no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 2, UNKNOWN no adapter: not a step map 23; GeoscienceAustralia/anuga_core: UNKNOWN no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 16, UNKNOWN no adapter: not a step map 9; WIAS-PDELib/VoronoiFVM.jl: UNKNOWN no adapter: not a step map 18; code-saturne/code_saturne: UNKNOWN no adapter: not a step map 1; gimli-org/pyGIMLi: ACCEPTED 1, UNKNOWN no adapter: f is not a right-hand side of y 1, UNKNOWN no adapter: not a step map 10; idaholab/moose: ACCEPTED 1, UNKNOWN no adapter: not a step map 1; mberto79/XCALibre.jl: UNKNOWN no adapter: not a step map 12; mdolab/adflow: UNKNOWN environment 5; simpeg/discretize: UNKNOWN no adapter: not a step map 2; simpeg/simpeg: UNKNOWN no adapter: not a step map 17; sintefmath/Jutul.jl: UNKNOWN no adapter: not a step map 11; stfc/PSyclone: UNKNOWN no adapter: not a step map 18; trixi-framework/Trixi.jl: UNKNOWN adapter construction failed 1, UNKNOWN crash 1, UNKNOWN no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 2, UNKNOWN no adapter: not a step map 57; usnistgov/fipy: UNKNOWN no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 1; vavrines/Kinetic.jl: UNKNOWN environment 1
- 13.8 bounds: 4/242 if no sampled rejection is confirmed, 4/242 if all are. 13.8's pre-stated reading: both bounds are under 50%: the recogniser is the bottleneck and round 4 works on it, not on coverage. AMENDMENT D (vi): this rate is over the pinned population, non-step maps included, so it is low for population reasons (see 'Population finding' and 'How many maps are step maps').
- EXPLORATORY (never the 13.8 headline): accepted among maps that got an adapter: 4/6 (Wilson 95% [0.3000, 0.9032]).

## DELEGATE (150 maps; population 1123; seeded sample of 150 of 1123: rates are estimates with 95% Wilson intervals, never pooled with DIRECT)

- accepted: 0 (exact table 0, within bound 0)
- INCREMENT-ONLY (AFFINE-BUT-INCONSISTENT, contract evidence needed; never a CANDIDATE): 0
- AFFINE-BUT-INCONSISTENT not flagged: 0
- rejections by class: none
- UNKNOWN by cause:
  - adapter construction failed: 1 (trixi-framework/Trixi.jl 1)
  - environment: 2 (mdolab/adflow 2)
  - no adapter: f is not a right-hand side of y: 4 (gimli-org/pyGIMLi 4)
  - no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0): 11 (GeoscienceAustralia/anuga_core 6, gimli-org/pyGIMLi 1, mberto79/XCALibre.jl 2, simpeg/simpeg 1, sintefmath/Jutul.jl 1)
  - no adapter: not a step map: 132 (CliMA/ClimaTimeSteppers.jl 4, FiniteVolumeTransportPhenomena/JFVTool.jl 1, GeoscienceAustralia/anuga_core 6, SciML/FiniteVolumeMethod.jl 1, SciML/RootedTrees.jl 1, WIAS-PDELib/VoronoiFVM.jl 2, code-saturne/code_saturne 18, gimli-org/pyGIMLi 9, idaholab/moose 15, mberto79/XCALibre.jl 7, sintefmath/Jutul.jl 47, stfc/PSyclone 2, trixi-framework/Trixi.jl 18, usnistgov/fipy 1)
- candidates: 0
- J = 0 notes (never CANDIDATEs): 0
- maps that got an adapter (verdict per configuration, with the caveats):
  - trixi-framework/Trixi.jl:src/time_integration/paired_explicit_runge_kutta/methods_PERK2.jl:244:step! [R2', adapter-mediated]: UNKNOWN
    - Trixi step! PairedExplicitRK2Integrator PairedExplicitRK2: UNKNOWN, cause adapter construction failed: AdapterConstructionFailed: MethodError: no method matching ExactNum(::Int64); claim 2 (methods_PERK2.jl:107 docstring 'the second-order paired explicit Runge-Kutta'; checked for the 2-stage instance only (explicit midpoint), nothing said about other stage counts). CAVEAT: the adapter covers only the 2-stage instance (explicit midpoint), built without a coefficient file (PairedExplicitRK2(2, "")); the verdict and the claim say nothing about other stage counts
- per repository: CliMA/ClimaTimeSteppers.jl: UNKNOWN no adapter: not a step map 4; FiniteVolumeTransportPhenomena/JFVTool.jl: UNKNOWN no adapter: not a step map 1; GeoscienceAustralia/anuga_core: UNKNOWN no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 6, UNKNOWN no adapter: not a step map 6; SciML/FiniteVolumeMethod.jl: UNKNOWN no adapter: not a step map 1; SciML/RootedTrees.jl: UNKNOWN no adapter: not a step map 1; WIAS-PDELib/VoronoiFVM.jl: UNKNOWN no adapter: not a step map 2; code-saturne/code_saturne: UNKNOWN no adapter: not a step map 18; gimli-org/pyGIMLi: UNKNOWN no adapter: f is not a right-hand side of y 4, UNKNOWN no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 1, UNKNOWN no adapter: not a step map 9; idaholab/moose: UNKNOWN no adapter: not a step map 15; mberto79/XCALibre.jl: UNKNOWN no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 2, UNKNOWN no adapter: not a step map 7; mdolab/adflow: UNKNOWN environment 2; simpeg/simpeg: UNKNOWN no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 1; sintefmath/Jutul.jl: UNKNOWN no adapter: needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0) 1, UNKNOWN no adapter: not a step map 47; stfc/PSyclone: UNKNOWN no adapter: not a step map 2; trixi-framework/Trixi.jl: UNKNOWN adapter construction failed 1, UNKNOWN no adapter: not a step map 18; usnistgov/fipy: UNKNOWN no adapter: not a step map 1
- 13.8 bounds: 0/150 if no sampled rejection is confirmed, 0/150 if all are; Wilson 95% [0.0000, 0.0250] / [0.0000, 0.0250]. 13.8's pre-stated reading: both bounds are under 50%: the recogniser is the bottleneck and round 4 works on it, not on coverage. AMENDMENT D (vi): this rate is over the pinned population, non-step maps included, so it is low for population reasons (see 'Population finding' and 'How many maps are step maps').
- DELEGATE accepted share 0/150, Wilson 95% [0.0000, 0.0250] (estimate for the 1123)
- EXPLORATORY (never the 13.8 headline): accepted among maps that got an adapter: 0/1 (Wilson 95% [0.0000, 0.7935]).

## How many maps are step maps

By the adapter reasons read from the code before the run, DIRECT holds at least 6 and at most 35 step maps of its 242 (207 are 'not a step map': quadrature 'integrate*', boundary conditions, callbacks, GUI, solver set-up, tests); the DELEGATE sample holds at least 1 and at most 18 of its 150 (132 not a step map). 13.8's X = 50% is computed over the pinned population, non-step maps included. 13.8 on DIRECT is low for population reasons: STEP_NAME matches quadrature 'integrate*' and similar names; a corrected STEP_NAME is round-4 material, pinned separately. No map leaves the denominator.

## Disclosures

- Contract rule (b) of the 2026-12-05 AMENDMENT failed its own gate (4 verdicts changed against run 2c) and was withdrawn by AMENDMENT C; its gate record (out/harvest_gate/) is kept as committed.
- A duplicate harvest worker ran Step 0 only and was discarded unread; it scored 0 harvested maps.
- An earlier harvest worker under C committed an adapter rule R0-R3 that gave 3 of 392 maps an adapter (its R2 refused every object/instance/local/global-julia/delegate map). It was stopped before the scored run; no harvested map was called. AMENDMENT D's rule R2' superseded it before any map was called; the earlier commit is kept as history.
- Timeouts 600 s for the layer-1 probe run and 300 s for layer 2, set before the run (a deviation from the earlier 300 s per contract; one probe run serves both contract analyses).
- The per-map reading behind the 'no adapter' reasons (adapters/harvest/reasons.json) was done before the run by five read-only reading sessions, split by repository, from the same written instructions, and checked by us (every id once, reasons from the fixed list, cites resolve; two out-of-range cites corrected before the run).
- After the R2' templates, reasons.json and the manifest were committed, the work was paused on purpose before the environment summary and the run, so that the team could read the templates. The team read them and changed nothing; no map was called during the pause.
- The pre-run adapter check (out/harvest_smoke/) had two failed attempts before its result (our smoke script's JSON writer; instance files that used include in a bare Module); the instance files were fixed before the templates and manifest were committed.
- Installer fixes, each logged in out/harvest_env/install.log and applied before the run: a first pass that ran the unfixed install script by mistake (markers removed by hand, logs kept); simpeg (setuptools_scm pretend version only for the discretize build step; OK on pass 4); Kinetic.jl (pyjulia compiled_modules=False, KitBase added; still FAILED: its dependency FiniteMesh's build runs a system pip3, which this machine does not have). mdolab/adflow FAILED (no libmpi on this machine). System libraries were not chased; the 8 maps of those two repositories are UNKNOWN 'environment' (none of them had an adapter).
- Claim rules fixed in the run commit before the first harvested map was called: the ClimaTimeSteppers Rosenbrock (SSPKnoth) configuration runs the tableau with J = 0, so only a W-method order stated in the source would be checked there; the source states none, so that configuration is never a CANDIDATE and an order shortfall is reported as 'J=0 reduction: below claimed Rosenbrock order (expected unless W-method)'. The repository's test/utils/convergence_utils.jl:49 expects order 3 with only an explicit tendency; it is reported, not used as a claim. The Trixi PERK2 claim (order 2) is about the 2-stage instance only.

## 13.7

Rejection sample (seed '20261205:rej3'): 0 of 0 rejections; accepted with adapter choices: 4. The list is rejection_sample.json and the checklist HANDCHECK.md (including every adapter-mediated CANDIDATE or REJECTED map); the hand check is the founders' and has not been done.

Cross-check with the round-2 typed artifacts: 21 pairs, 1 agree exactly.

## Layer 2 (13.4)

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
- trixi-framework/Trixi.jl:src/time_integration/methods_2N.jl:131:step! | Trixi step! SimpleIntegrator2N CarpenterKennedy2N43: not run
- trixi-framework/Trixi.jl:src/time_integration/methods_2N.jl:131:step! | Trixi step! SimpleIntegrator2N CarpenterKennedy2N54: not run
- trixi-framework/Trixi.jl:src/time_integration/methods_SSP.jl:170:step! | Trixi step! SimpleIntegratorSSP SimpleSSPRK33: no layer-1 order to test
- trixi-framework/Trixi.jl:src/time_integration/paired_explicit_runge_kutta/methods_PERK2.jl:244:step! | Trixi step! PairedExplicitRK2Integrator PairedExplicitRK2: no layer-1 order to test
