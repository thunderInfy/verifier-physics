# Round 3 scored harvest run (AMENDMENT C contract rule, AMENDMENT D adapters)

## Record, committed before the first harvested map is called

`RUN_RECORD.json` holds the sha256 of the adapter manifest
(`6ea0bfc9edee7ad121b629da8e0e509f5d037c5f483d4f4ae89b46f44f1dcbde`) and of every file the scored result depends on
that we wrote: each R0 adapter, each R2' template and instance file named by the manifest, reasons.json,
harvest_adapters.py (the R2' rule text), the environment status, harvest.py, run_layer2.py, run_probe.jl and sb.sh.
`harvest.py run` refuses to start or restart if any of them differs from this record; it also checks every adapter
and template against the manifest and the 62 pinned files (PIN_CANDIDATE.md, PIN_POPULATION.md and the files they
list, the line-B sampler files) at every start. Before this commit the frozen files were re-checked: every adapter,
template and instance file, harvest_adapters.py and reasons.json match the manifest; the 62 pinned files match.

## Claim rules, fixed in this commit (harvest.py `J0_REDUCTION`, `CLAIMS`, `CAVEATS`)

1. ClimaTimeSteppers Rosenbrock (SSPKnoth) configuration. The adapter passes f as T_exp! with T_imp! = nothing, so
   the source takes W = nothing (rosenbrock.jl:121-125) and the tableau acts with J = 0. The order one can expect is
   the tableau's W-method order (order for arbitrary W), not its Rosenbrock order (exact J). The claim checked is the
   W-method order the repository's source states for SSPKnoth, if it states one. It states none: rosenbrock.jl:269
   ("A 3-stage, 2nd-order Rosenbrock method") and docs/src/algorithm_formulations/rosenbrock.md:145 ("second-order
   accurate Rosenbrock") are Rosenbrock orders, and no file of the source tree contains "W-method" or "arbitrary W".
   So that configuration is at best VERIFIED / COMPUTED-WITHIN-BOUND and is never a CANDIDATE defect. An order
   shortfall against the Rosenbrock order 2 is reported as "J=0 reduction: below claimed Rosenbrock order (expected
   unless W-method)"; any other non-ACCEPTED result there is a J = 0 note. We read "never a CANDIDATE" as covering
   every candidate kind, AFFINE-BUT-INCONSISTENT included. Either kind of note puts the map on the adapter-mediated
   hand-check list.
   Reported, not used as a claim: the repository's test/utils/convergence_utils.jl:49 sets
   `imex_convergence_orders(::SSPKnoth) = (2, 3, 2)`, whose docstring (11-17) makes the second entry the order "when
   using only an explicit tendency", i.e. this J = 0 reduction. It is a test expectation, not a stated W-method order.
2. Trixi PERK2 configuration: the claim (order 2, methods_PERK2.jl:107) is about the 2-stage instance the adapter
   builds (explicit midpoint, `PairedExplicitRK2(2, "")`, no coefficient file) only; nothing is said about other
   stage counts.

Caveats printed next to these two verdicts: PERK2 covers only the 2-stage instance; the Rosenbrock verdict is about
the explicit J = 0 reduction, not the Rosenbrock method or the W-method.

## The run

`harvest.py run /tmp/w0735/run` (every probe and layer-2 call under sb.sh: bwrap, no network, sources read-only;
600 s probe, 300 s layer 2; resumable through state.json), started with `office detach` and a log. Every start and
restart is logged in `run.log` with the sha256 of harvest.py and of the manifest. A restart with no code change is
the same run; any driver or adapter change after the start means stop, report, fix and re-run everything.

## Result of the run (one start, 0 restarts; 2026-12-05 09:29:39Z to 09:31:31Z)

`run.log`, `state.json` (one result per map, 392), `pins_start0.json` and `pins_after_last_map.json` (62 pinned files
unchanged before the first and after the last harvested map), `detach.log` and `w/` (the traces, stderr, layer-2
output and construction-error files of the 7 maps that were called; working directories named by the first 16 hex of
sha256(id), then the configuration index). harvest.py sha256 at the start equals RUN_RECORD.json.

4 maps ACCEPTED (ClimaTimeSteppers LSRK step_u!, ClimaTimeSteppers Rosenbrock step_u!, pyGIMLi RungeKutta.step,
moose SSPRK.solveStep). The 3 Trixi maps are UNKNOWN: SimpleIntegrator2N (both configurations) crashes inside step!
with `MethodError: no method matching decompose(::ExactNum)` (the probe's exact number type meets an operation it
does not define); SimpleIntegratorSSP and PERK2 fail adapter construction with `MethodError: no method matching
ExactNum(::Int64)`. Not patched (AMENDMENT D (ii)). The other 385 maps were not called.
