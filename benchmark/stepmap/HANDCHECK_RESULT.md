# Round 3 harvest: hand-check result (13.7)

Written by us on 2026-12-05, after the run, against the two lists committed before any check (`HANDCHECK.md`,
`HANDCHECK_ADDENDUM.md`). No verdict, count or file of the run was changed: `harvest.py`, `state.json`,
`harvest_report.md` and every pinned file are as committed. Nothing was re-run except our own table reconstruction
(`handcheck_r3_tables.py`, which reads the committed `state.json`).

Sources read. The run's own copies (`/tmp/w0708/h3/src/<repo>`) are no longer on the machine. We read the same record
commits from: ClimaTimeSteppers.jl and Trixi.jl, the `git archive` exports of round 3 (`/tmp/w0708/src3/<repo>`; their
export records give a tree sha256 equal to the pinned one); pyGIMLi and moose, the trees the pinned 13.5 harness used
(`/tmp/w0708/src/<repo>`, same record commits; `pygimli/solver/solver.py` has sha256 `74eada56...7113` and
`compute_gold_values.py` has `f5e3c207...8fc7d`, the values pinned in `adapters/pygimli.py:4` and
`adapters/moose.py:4`). Paths below are relative to each repository at its record commit
(`out/harvest_env/status.json`); `harvest.py` lines are at the run's harvest.py (sha256 `5eb06a33...6406`).

Constant provenance (PIN 13.9) was checked by rebuilding every accepted table from the constants the source states,
in exact arithmetic over the doubles the source computes: `uv run python benchmark/stepmap/handcheck_r3_tables.py`.
All 11 configurations of A1-A4 come out identical, entry for entry, to the A, b, c the run read (and, for moose, to
the output coefficient of y_n). The test `tests/test_r3_handcheck_result.py` re-runs this.

## Summary

| item | map / configuration | classification |
|---|---|---|
| A1 | ClimaTimeSteppers `lsrk.jl:56 step_u!` (LSRKEulerMethod, LSRK54CarpenterKennedy, LSRK144NiegemannDiehlBusch) | CONFIRMED |
| A2 | ClimaTimeSteppers `rosenbrock.jl:154 step_u!` (SSPKnoth, J = 0) | ADAPTER-CAVEAT |
| A3 | pyGIMLi `solver.py:2763 RungeKutta.step` (orders 1, 3, 4, 5) | CONFIRMED |
| A4 | moose `compute_gold_values.py:35 SSPRK.solveStep` (ssprk11, ssprk22, ssprk33) | CONFIRMED |
| C1 | ClimaTimeSteppers LSRK144: 'certified order 0 < claimed 4' | REPORT-ARTIFACT |
| C2 | pyGIMLi order=5: 'certified order 4 < claimed 5' | REPORT-ARTIFACT |
| C3 | pyGIMLi order=3 on 'forced': 'layer-1 order 0, layer 2 fits 1' | REPORT-ARTIFACT |
| C4 | pyGIMLi order=3 on 'riccati': 'layer-1 order 0, layer 2 fits 1' | REPORT-ARTIFACT |

Where we differ from the working hypothesis we were given:
- C2: the decided order range (1..4) is not the whole cause. The method is order 4, not 5 (layer 2 fits 4.0 on all
  four problems; the order-5 condition b.c^4 = 1/5 has residual -9.3e-5 on the exact table read), so a checker that
  decided order 5 would still print this candidate. The artifact is our claim translation: harvest.py:703 reads the
  value of the `order` attribute (a branch selector) as an order claim, while the source's comment on that branch
  (solver.py:2798) says "low storage Version of rk4".
- Trixi (known doubt 2): the 2N crash is reached through a template choice (the time span); the SSP and PERK2
  construction failures are not. Details at the end.

## A. Accepted maps with adapter choices

### A1. CliMA/ClimaTimeSteppers.jl:src/solvers/lsrk.jl:56:step_u! (DIRECT, R0 adapter)

1. Constants. The step (lsrk.jl:56-67) runs the 2N recursion `du = f(u, t + C[s] dt) + A[s] du; u += dt B[s] du`
   (lsrk.jl:62-65). The tables: LSRKEulerMethod lsrk.jl:217 (A = 0, B = 1, C = 0); LSRK54CarpenterKennedy
   lsrk.jl:117-143 (`RT(p // q)` rationals at 119-139); LSRK144NiegemannDiehlBusch lsrk.jl:153-207 (decimal literals at
   156-203). Converting these with RT = Float64 and running the recursion in exact arithmetic gives exactly the
   tables in HANDCHECK.md A1 (all three configurations, every entry of A, b and c). Every constant traces to a cited
   line.
2. Choices. (a) One configuration per `LowStorageRungeKutta2N` subtype: the file defines exactly three (lsrk.jl:1, 115,
   151, 216). (b) `tableau(alg, Float64)`: init_cache uses `eltype(du)` (lsrk.jl:51); Float64 is what a Float64 user
   gets, and the probe's state type has no float eltype to take. With a wider RT the LSRK54 entries would be closer
   to the rationals and the LSRK144 decimals unchanged; either way the run reports the Float64 table, labelled
   COMPUTED. (c) State shape (2,), p = nothing: step_u! only forwards p to f (lsrk.jl:64). (d) The NamedTuple
   integrator stub supplies exactly the fields step_u! reads (u, p, t, dt at 59; sol.prob.f at 64). (e) The
   incrementing form `du .= a .* f(t, u) .+ b .* du` is the form the source states (docstring lsrk.jl:7-8; comment
   lsrk.jl:62; call `f(du, u, p, stage_time, 1, A[stage])` at 64). A different f! would have changed the table, and
   the rebuilt table (which uses the stated form) equals the read one. None of the choices could have produced the
   acceptance.
3. CONFIRMED. The acceptance (RK form, tables as above) stands for all three configurations. For LSRK144 the order
   profile is missing (item C1); that affects the claim check, not the acceptance.

Classification: CONFIRMED

### A2. CliMA/ClimaTimeSteppers.jl:src/solvers/rosenbrock.jl:154:step_u! (DIRECT, R2' template, adapter-mediated)

1. Constants. SSPKnoth tableau rosenbrock.jl:279-293: alpha (281-285), b = (1/6, 1/6, 2/3) (286), Gamma (287-291);
   derived A = alpha Gamma^-1, C = diag(Gamma^-1) - Gamma^-1, m = b Gamma^-1 (rosenbrock.jl:47-52). With
   T_imp! = nothing: W = nothing (121-125), no Wfact (170-173), no tgrad (161, 179), dtg = dt Gamma[1,1] = dt (168),
   k_i = -fU = dt (f(U_i) + sum_j C_ij k_j / dt) (240-249), U_i = u + sum_j A_ij k_j (198-201), u += sum m_i k_i
   (253-255), stage times t + (row sum of alpha) dt (189-193, 231). Gamma^-1 = [[1,0,0],[0,1,0],[3/4,3/4,1]], so
   A = alpha, m = (2/3, 2/3, 2/3) in Float64, and the Butcher weights are m_1 - 3/4 m_3 = fl(2/3)/4 = fl(1/6) and
   fl(2/3). The rebuilt table equals the read one: A = alpha, b = the doubles of (1/6, 1/6, 2/3), c = (0, 1, 1/2):
   the Shu-Osher SSPRK33 table. Every constant traces to a cited line.
2. Choices. f enters as the explicit tendency T_exp! (T_imp! = nothing) because the five inputs give no Jacobian.
   This choice decides what is certified: the run certifies the tableau's method with J = 0, an explicit RK method,
   not the Rosenbrock method and not the W-method. Confirmed in the generated report: the configuration line carries
   the CAVEAT "the adapter runs with T_imp! = nothing, so W = nothing and the tableau acts with J = 0: a verdict here
   is about that explicit reduction, not the Rosenbrock method or the W-method" (harvest.py:779-781). No Rosenbrock
   order is claimed as verified: harvest.py:843-851 skips the claim check for this configuration (only a stated
   W-method order would be checked, and `w_method_order` is None, harvest.py:771), and j0_notes_of (877-881) would
   only note a shortfall against the Rosenbrock order 2; certified order 3 >= 2, so no note. The report prints
   "certified order 3; claim 2" on one line; read with its caveat, the 3 is the order of the explicit reduction (the
   SSPRK33 table, also the repository's own expectation with only an explicit tendency, test/utils/
   convergence_utils.jl:49, reported and not used). The other choices (f! form, p = nothing, tspan (t0, t0 + h) with
   save = false, copy(y0) because int.u aliases prob.u0, ClimaODEFunction's no-op dss!/cache!/constrain_state!
   defaults, src/functions.jl:142-146) do not change the table.
3. The acceptance stands only as a statement about the J = 0 explicit reduction.

Classification: ADAPTER-CAVEAT

### A3. gimli-org/pyGIMLi:pygimli/solver/solver.py:2763:RungeKutta.step (DIRECT, R0 adapter)

1. Constants. order=1: explicit Euler, solver.py:2768-2772. order=3: solver.py:2774-2783 (`k2 = (3*self.u + k1 +
   self.dt*k2)/4`, `self.u = (self.u + 2*k2 + 2*self.dt*k3)/3`), which expands to A = [[0],[1],[1/4,1/4]],
   b = (1/6, 1/6, 2/3), with every stage evaluated at `self.time` (2775, 2778, 2781), so c read = (0, 0, 0). order=4:
   solver.py:2785-2795 (b from `1./6. * self.dt * (k1 + 2.0*k2 + 2.0*k3 + k4)`, a double). order=5: the 2N recursion
   at 2797-2812 with the class attributes rk4a, rk4b, rk4c (2711-2725; float divisions, the same doubles as
   ClimaTimeSteppers' LSRK54CarpenterKennedy, and the read tables are identical). All four rebuilt tables equal the
   read ones. Every constant traces to a cited line.
2. Choices. (a) Orders 1, 3, 4, 5: the branches step() has (2768, 2774, 2785, 2797); the order is only settable as
   the attribute (default 5 at 2731, no constructor argument). (b) explicitRHS = f with swapped arguments: the call
   form is `explicitRHS(u, t)` (2775 etc.). (c) start() not called, time = t, dt = h, tMax = 1, u = y, resU = 0 set
   directly: start() (2748-2761) would set time = 0, which a step at t cannot use; resU = 0 is multiplied by
   rk4a[0] = 0.0 in the first stage (2811), so it matches start()'s zeroed copy. tMax = 1: the clamp at 2765-2766
   fires only if time + dt > tMax; the probed (t, h) pairs are (1/2, 1/8), (3/4, 1/16), (5/8, 1/32) (trace of
   w/c0541102b28db098), so t + h <= 13/16 < 1 and h is never changed. None of the choices produces the acceptance;
   the order=3 stage-time defect is read faithfully (c = (0, 0, 0)), not hidden.
3. CONFIRMED for all four configurations.

Classification: CONFIRMED

### A4. idaholab/moose:test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:35:SSPRK.solveStep (DIRECT, R0 adapter)

1. Constants. solveStep (35-45) is the Shu-Osher form `u[i+1] = sum_k a[i][k] u[k] + b[i] dt f(u[i], t_old + c[i] dt)`;
   tables at 61-68 (ssprk11 61, ssprk22 62, ssprk33 63-68 with the float literals 1.0/3.0 and 2.0/3.0 at 65-66).
   Rebuilt in exact arithmetic over those doubles: ssprk11 = Euler, ssprk22 = Heun (A = [[0],[1]], b = (1/2, 1/2),
   c = (0, 1)), ssprk33 = A [[0],[1],[1/4,1/4]], b = (fl(2/3)/4, fl(2/3)/4, fl(2/3)), c = (0, 1, 1/2), and output
   coefficient of y_n = fl(1/3) + fl(2/3) = 1 - 2^-54, which is exactly the read gamma_out
   18014398509481983/18014398509481984 and is why ssprk33 is COMPUTED-WITHIN-BOUND. All equal the read tables.
2. Choices. Tables ssprk11/22/33: every SSPRK instance the file defines (61-68). f(u, t) argument order from the call
   at 43 (glue). Harmless to the verdict.
3. CONFIRMED.

Classification: CONFIRMED

## C. The 4 DIRECT CANDIDATEs (R0 adapters)

### C1. ClimaTimeSteppers step_u! LSRK144NiegemannDiehlBusch: 'certified order 0 < claimed 4'

- Code path. Layer 1 accepted and read the 14-stage table (state.json: verdict ACCEPTED, table_kind COMPUTED).
  attach_verdicts called rk_round2 (physverify/stepmap/recognise.py:410-411), which refused: rk_box.py:342-343 /
  370-371 (`MAX_STAGES = 8`, rk_box.py:107), caught at recognise.py:412-414 and stored as
  `rk_round2 = {"error": "Unsupported: 14 stages: this module decides 1..8"}` (state.json). In the report,
  candidates_of takes the claim (4, harvest.py:709) and certified_order (harvest.py:801-810), where
  `(cfg.get("rk_round2") or {}).get("orders") or {}` (803) is empty, so p = 0, and 0 < 4 appends the candidate
  (harvest.py:861-866). A refusal was turned into 'certified order 0'.
- Repository. The constants trace to lsrk.jl:153-207 and the table matches (A1). As a cross-check outside the pinned
  checker (not a verdict): on the exact table read, the 8 classical order conditions up to order 4 have residuals of
  1e-16 to 3e-15, consistent with order 4 at the precision of the 16-digit literals, and b.c^4 = 1/5 fails
  (-1.4e-3), so the table is an order-4 method as lsrk.jl:13 and 148 say. No defect is shown.

Classification: REPORT-ARTIFACT

### C2. pyGIMLi RungeKutta.step order=5: 'certified order 4 < claimed 5'

- Code path. The profile decides orders 1..4 only (recognise.py:69 `ORDERS = range(1, 5)`, passed at 411); orders
  1-4 are COMPUTED-WITHIN-BOUND on both sides, so certified_order = 4 (harvest.py:801-810). The claim 5 comes from
  harvest.py:703, which takes the value of the `order` attribute as an order claim; 4 < 5 appends the candidate
  (harvest.py:861-866).
- Repository. The source states no order 5: the class is undocumented ("TODO DOCUMENT ME", 2710), `order` is a
  branch selector (default 5 at 2731), and the comment on this branch says "low storage Version of rk4" (2798). The
  coefficients (2711-2725) are the 5-stage order-4 2N set also used by ClimaTimeSteppers' LSRK54CarpenterKennedy
  (identical read tables). The method is order 4: order conditions up to 4 hold to 1e-17 on the exact table read,
  b.c^4 = 1/5 fails (-9.3e-5), and layer 2 fits 4.01, 3.99, 4.02, 4.00 (decay, forced, riccati, rotation; CONSISTENT
  with p = 4). So the candidate is our claim translation; the 1..4 range only means the checker could not have said
  more. No defect is shown (one could call the selector value 5 misleading, but nothing in the repository claims
  fifth order).

Classification: REPORT-ARTIFACT

### C3 and C4. pyGIMLi RungeKutta.step order=3 on 'forced' (C3) and 'riccati' (C4): 'layer-1 order 0, layer 2 fits 1'

- Code path. rk_round2 found stage-time rows 2 and 3 INCONSISTENT (c = (0, 0, 0) against row sums (0, 1, 1/2);
  state.json `stage_times` = [CONSISTENT, INCONSISTENT, INCONSISTENT]); by its rule (physverify/rk_round2.py:64) the
  non-autonomous verdict is then NOT-CERTIFIED at every order. It also computed the extended non-autonomous order:
  `nonautonomous_exact_order = 1` (recognise.py:391; state.json). In the report, layer2_status (harvest.py:813-836)
  takes p = certified_order(cfg, "nonautonomous") for the non-autonomous problems (823-824); NOT-CERTIFIED is not in
  CERT (787), so p = 0 (801-810); with p = 0 the verdict is "no certified order" (826), and verdict_by_p['1'] =
  CONSISTENT puts 1 in consistent_with_other_p (827). candidates_of then appends 'layer 1 vs layer 2' because that list
  is non-empty and the verdict is not CONSISTENT (harvest.py:855-860). The 'order 0' is a NOT-CERTIFIED column read as
  0; harvest.py never reads `nonautonomous_exact_order`.
- The two layers agree: layer 1's extended non-autonomous order is 1 and layer 2 fits 0.9999 (forced) and 1.0004
  (riccati), CONSISTENT with p = 1 only. On the autonomous problems layer 1 VERIFIED order 3 and layer 2 fits 3.001
  (decay) and 2.999 (rotation). There is no disagreement between the layers.
- Repository. The order-3 branch does have the round-2 stage-time defect: every stage is evaluated at `self.time`
  (solver.py:2775, 2778, 2781), so on y' = g(t) the step is y + h (1/6 + 1/6 + 2/3) g(t_n) = explicit Euler, order 1
  against its order 3. This is the known prior finding (benchmark/artifact_harvest/findings/pygimli_rk3_stage_time.md,
  the 13.5 positive control). Round 3 reproduces it; it is not a new round-3 defect and is not counted here. C3 and C4
  are two report lines about that one known fact.

Classification (C3): REPORT-ARTIFACT

Classification (C4): REPORT-ARTIFACT

## Known doubt 1: the step-map upper bounds

Recounted from adapters/harvest/reasons.json (sha256 `a70e7deb...be80`) over the 392 maps of state.json: DIRECT has
212 'not a step map', 22 'needs mesh/domain/solver set-up', 2 'f is not a right-hand side of y' and 6 with an
adapter; the DELEGATE sample has 134, 11, 4 and 1. So DIRECT holds at least 6 and at most 242 - 212 = 30 step maps,
and the DELEGATE sample at least 1 and at most 150 - 134 = 16. The report's 35 and 18 come from harvest.py:1038,
which counts the run cause 'no adapter: not a step map'; the 7 mdolab/adflow maps (5 DIRECT, 2 DELEGATE) are 'not a
step map' in reasons.json but have run cause 'environment' (the environment check comes first), so they were counted
as possible step maps. The correct bounds are 30 (DIRECT) and 16 (DELEGATE). harvest_report.md stays as generated;
harvest_report_notes.md already states 30/16.

## Known doubt 2: the Trixi UNKNOWNs

Not a verdict on Trixi. The traces hold no stack trace (stderr.txt is empty; the 2N trace records one pair,
t = 1/2, h = 1/8, status error, `calls: []`, so f was never called). From the source (Trixi.jl at the record commit,
Julia base of the run's Julia):
- SimpleIntegrator2N (both configurations), 'decompose(::ExactNum)', crash inside step!. Before the first f call,
  step! (methods_2N.jl:131) calls limit_dt! (methods_2N.jl:142; time_integration.jl:46-55), which evaluates
  `isapprox(integrator.t + integrator.dt, t_end)` (time_integration.jl:49). Base isapprox (base/floatfuncs.jl:222-227)
  returns at `x == y` if that holds and otherwise calls isfinite, which for a Real that is not a float is
  `decompose(x)[3] != 0` (base/float.jl:712); the probe's ExactNum (benchmark/stepmap/julia/StepProbe.jl:114-177)
  defines no decompose or isfinite. With the template's t_end = t0 + 10h (trixi__SimpleIntegrator2N.jl), t + dt != t_end,
  so isfinite is reached. With t_end = t0 + h the `==` would short-circuit and this call would not fail; we have not
  run that, so we cannot say whether the rest of step! would then go through. So this one is both: the probe's number
  type lacks an operation, and the template's time-span choice routes step! to it.
- SimpleIntegratorSSP and PairedExplicitRK2, 'ExactNum(::Int64)', construction failure in init. Both inits compute
  `tdir = sign(ode.tspan[end] - ode.tspan[1])` (methods_SSP.jl:128; methods_PERK2.jl:227). Base `sign(x::Real)`
  (base/number.jl:206) evaluates `oftype(one(x), -1)` whatever the sign of x (ifelse evaluates both branches), and
  oftype converts -1 to ExactNum (base/essentials.jl:716), i.e. calls ExactNum(-1); ExactNum has only 2- and
  3-argument constructors (StepProbe.jl:114-119), hence 'no method matching ExactNum(::Int64)'. The 2N init (same
  ODEProblem, same promote) has no sign call and built without error, which supports this reading; it is read from the
  source, not confirmed by a stack trace. Any time span gives this; only giving the template non-ExactNum times would
  avoid it, which is a probe-level change. So these two are the probe's number type, not a template choice.

## Count

Round 3 demonstrated 0 repository defects; the 4 DIRECT candidates are 4 report-code artifacts (C1, C2, C3, C4). The pyGIMLi order-3 stage-time defect is reproduced but is the known round-2 finding and is not counted again.
