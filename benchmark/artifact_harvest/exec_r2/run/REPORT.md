# Route (b), round 2: the one run on the round-2 records (2026-12-04)

Rules: benchmark/ARTIFACT_PREREG.md s12 (DESIGN round 2 (b), AMENDMENT route (b), PIN route (b)) and the docstring of
exec_r2/run_route_b.py. The PIN route (b) line was committed alone, before this run. It names main ebc5270 and the
sha256 of the 5 adapters, probe.py, run_adapter.py/.jl, stmt_eval.jl, run_route_b.py and manifest.json. Every file
it names is unchanged here (tests/test_route_b_pins.py).

Command (run once, default inputs; `--dest` is required by the runner, see its usage line):

    uv run python benchmark/artifact_harvest/exec_r2/run_route_b.py --dest benchmark/artifact_harvest/exec_r2/run

It exited 0 (no unknown cause, no crash) and printed `{"artifacts": 74, "round1": 3, "a": 12, "b": 3, "either": 15}`.
Its outputs are report.md (the runner's own report), summary.json, route_b.jsonl (74 rows) and verdicts.jsonl. This
file and agreement_ab.py/.json were written after the run. The agreement is EXPLORATORY (see below).

## Typed counts

| | round 1 | (a) | (b) | either (union of ids) |
|---|---|---|---|---|
| all 74 | 3 | 12 | 3 | 15 |

| repository | artifacts | round 1 | (a) | (b) | either |
|---|---|---|---|---|---|
| CliMA/ClimaTimeSteppers.jl | 3 | 0 | 3 | 0 | 3 |
| GeoscienceAustralia/anuga_core | 11 | 0 | 0 | 0 | 0 |
| SciML/RootedTrees.jl | 11 | 3 | 6 | 0 | 6 |
| code-saturne/code_saturne | 4 | 0 | 0 | 0 | 0 |
| conservation-laws/ryujin | 12 | 0 | 0 | 0 | 0 |
| gimli-org/pyGIMLi | 3 | 0 | 0 | 3 | 3 |
| idaholab/moose | 12 | 0 | 3 | 0 | 3 |
| jacobwilliams/Fortran-Astrodynamics-Toolkit | 8 | 0 | 0 | 0 | 0 |
| mberto79/XCALibre.jl | 9 | 0 | 0 | 0 | 0 |
| trixi-framework/Trixi.jl | 1 | 0 | 0 | 0 | 0 |

(a) and (b) are disjoint, so the union is 12 + 3 = 15. That equals the ceiling of 15 the AMENDMENT computed before the
run. The ceiling came from pyGIMLi's 3 being the only accepting-reachable artifacts beyond (a)'s 12.

**Pre-stated interpretation.** The AMENDMENT route (b) line had already triggered it before this run, because the ceiling
of 15 of 74 is below 20. The run does not trigger it, and the union of 15 does not change it. Text extraction into a
fixed form is not the bottleneck to fix next, and round 3 changes the unit of verification.
**Beside it:** 35 of the 74 are Fortran, C or C++ files (ryujin 12 .h, Fortran-Astrodynamics-Toolkit 8 .f90, moose
6 .h + 3 .C, code_saturne 4 .h, anuga_core 2 .c). They are not executable on this VM. gcc exists, but g++ and gfortran
do not, and there is no root to install them. That is a limit of this VM's toolchain, not of the method. The manifest's
"not executable on this VM" count is 42: those 35 plus anuga_core's 7 .py artifacts. Their stage arithmetic runs in the
compiled extension, whose meson build declares 'cpp', so it cannot build without a C++ compiler.

## seen_by_spike, apart

21 of the 74 were extracted by the EXPLORATORY spike: ClimaTimeSteppers.jl T0007.1-3, RootedTrees.jl T0001.1, T0009.1,
T0015.1 and T0019.1-6, pyGIMLi T0002.1-3, moose T0030.1-3, and XCALibre.jl T0007.5-7. Of these, (b) typed 3 (all
pyGIMLi) and either route typed 10. The other 53 artifacts: (b) 0, either 5 (moose's 3 by (a) and RootedTrees.jl's 2
by (a) that the spike did not see). So 10 of the union's 15 come from artifacts the spike had already seen.

## Per ACCEPTING artifact

There are 9 ACCEPTING artifacts. All adapter outputs have positions_from = code. The equality rule: exact == exact, and
a double == the nearest double of the adjudicated rational.

| artifact | lexical-only under | positions reproduced | extra non-c | typed (b) | why not |
|---|---|---|---|---|---|
| pyGIMLi T0002.1 (solver.py 2768-2772, order 1) | v2 loader only (G3 bare unit); round-1 has G1 schema other | 2/2 | none | yes | |
| pyGIMLi T0002.2 (solver.py 2774-2783, order 3) | v2 loader only (G3 bare unit, G8 incomplete, factor hidden in name, ...: stage vector); round-1 has G1 schema other | 8/8 | none | yes | |
| pyGIMLi T0002.3 (solver.py 2785-2795, order 4) | v2 loader only (divisor_refused, implicit_unit_refused, G3, G10 other, G11 other, G8, factor hidden in name: stage vector, occurrence reused); round-1 has G1 schema other | 11/11 | none | yes | |
| ClimaTimeSteppers.jl T0007.1-3 | neither (both loaders: no cause under v2, since (a) types them; round-1 G1 invented off-schema field) | not compared by the runner | | no | not refused for lexical causes only under either loader |
| moose T0030.1-3 | neither (G1 under both loaders) | not compared by the runner | | no | not refused for lexical causes only under either loader |

All 3 pyGIMLi artifacts qualified through the v2 blind loader only. The round-1 loader refuses each of them with a G1
(not lexical) cause among others. The AMENDMENT accepts either loader.

### Verdicts (table_kind COMPUTED; c observed from the time argument of each right-hand-side call)

The stated double radius is rk_round2's default ulp/2. It assumes one correctly rounded operation per coefficient,
and the adapters do not check that. An exact executed value has radius 0.

- **T0002.1** (order 1, explicit Euler): all entries exact. p=1 VERIFIED (autonomous) and VERIFIED (non-autonomous);
  p>=2 COMPUTED-OUTSIDE-BOUND. c = (0), consistent. Not a CANDIDATE.
- **T0002.2** (order 3, SSPRK(3,3) in Shu-Osher form): all entries exact (radius 0). Butcher reading A21 = 1,
  A31 = A32 = 1/4, b = (1/6, 1/6, 2/3). Autonomous p=1,2,3 VERIFIED, p=4,5 COMPUTED-OUTSIDE-BOUND. Observed
  c = (0, 0, 0), but the row sums are (0, 1, 1/2), so rows 2 and 3 are INCONSISTENT. Non-autonomous: NOT CERTIFIED at
  every p (the exact extended conditions hold only up to order 1). **CANDIDATE: yes.** The rule is
  run_round2_text.negatives: NOT CERTIFIED (non-autonomous) with inconsistent observed c, where the autonomous verdict
  at the same p is certified. It fires at p = 1, 2, 3.
- **T0002.3** (order 4, classical RK4): A and c are exact. b = (1/6, 1/3, 1/3, 1/6) is executed as **doubles**
  (the line is `self.u += 1./6. * self.dt * (k1 + 2.0 * k2 + 2.0 * k3 + k4)`; executed: the nearest doubles of 1/6 and 1/3), radius ulp/2. p=1-4 COMPUTED-WITHIN-BOUND for both autonomous and
  non-autonomous, p=5 COMPUTED-OUTSIDE-BOUND. c = (0, 1/2, 1/2, 1), consistent in every row. Not a CANDIDATE.

This matches the expectation we wrote down to check: pyGIMLi order 3 is certified for autonomous problems, NOT
CERTIFIED for non-autonomous ones, with inconsistent observed c, and comes out as a CANDIDATE. **Route (b) independently
reproduces the stage-time defect found by the convergence study (findings/pygimli_rk3_stage_time.md).** This is a
reproduction, not a discovery. The answer was known beforehand and served as the gating c-control (control.json reads
c = (0, 0, 0) on the same step).

**Correction to the PIN route (b) line.** It says "pyGIMLi computes exactly (radius 0)". That holds for T0002.1 and
T0002.2. It does not hold for T0002.3, whose four b coefficients are doubles in out/gimli-org__pyGIMLi.json (the code
computes `1./6.` in floating point, and 2.0 times it is the nearest double of 1/3). The verdicts above use the runner's double radius ulp/2 for them, as the
pinned runner does. The prereg line was not edited after the run.

## Candidates

1 artifact, 3 rows: pyGIMLi T0002.2 (pygimli/solver/solver.py:2774-2783), non-autonomous NOT-CERTIFIED at p = 1, 2, 3,
with stage times inconsistent in rows 2 and 3. None is called a defect on (b)'s word. This one was already established
by an independent check (the convergence study above).

## Route agreement (a) vs (b): EXPLORATORY

(b) typed nothing that (a) also typed, so the pre-stated "agreement where both routes type" has **0 artifacts**.
ClimaTimeSteppers.jl T0007.1-3 do not qualify for (b), because (a) types them and so the v2 loader refuses nothing.
moose T0030.1-3 have a G1 cause under both loaders, and (a) did not type them. (a)'s 3 moose artifacts are C++ headers,
which are not executable on this VM.

So agreement_ab.py (written after the run, imports the pinned equality rule run_route_b.equal, changes no count) sets
each artifact (a) typed that has adapter values beside what execution reads, position by position:

| artifact | adapter status | positions compared | agree | (a) kind | executed kind | c (a) / executed |
|---|---|---|---|---|---|---|
| ClimaTimeSteppers.jl T0007.1 | ACCEPTING | 6 | 6/6 | exact rational | A exact, b double (1/2) | not observed / (0, 1) |
| ClimaTimeSteppers.jl T0007.2 | ACCEPTING | 12 | 12/12 | exact rational | double | not observed / (0, 1, 1/2) |
| ClimaTimeSteppers.jl T0007.3 | ACCEPTING | 20 | 20/20 | exact rational | double | not observed / (0, 1/2, 1/2, 1) |
| RootedTrees.jl T0001.1 | NON-ACCEPTING | 20 | 20/20 | exact rational | exact | not observed / (0, 1/2, 1/2, 1) |
| RootedTrees.jl T0009.1 | NON-ACCEPTING | 6 | 6/6 | exact rational | exact | not observed / (0, 1/2) |
| RootedTrees.jl T0015.1 | NON-ACCEPTING | 6 | 6/6 | exact rational | double | not observed / (0, 1) |
| RootedTrees.jl T0019.1 | NON-ACCEPTING | 12 | 12/12 | exact rational | double | not observed / (0, 1, 1/2) |

Every compared position agrees. (a) types each one as an exact rational of kind INTENDED, read from the literal.
Execution reads a double wherever the code builds Float64, and the equality is the nearest double of (a)'s rational.
So (a) and execution agree on values, but they type different things: the rational the code's text intends, against
the double the code stores. Execution also supplies c, which (a) does not observe for any of these. NON-ACCEPTING rows
clear nothing and are listed for the reproduction chain only. RootedTrees.jl T0013.1-2 ('not code', a comment block)
carry no executed values and are left out.
