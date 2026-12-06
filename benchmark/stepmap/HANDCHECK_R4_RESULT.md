# Round 4 hand check result: T1 (trace_list_r4.md) and A1-A5 (HANDCHECK_R4.md)

Status: model-session review, founder-recorded (founder-recorded 2026-12-06 (ARTIFACT_PREREG s14 RECORD round-4 hand check)).

A reviewing model session did these checks on 2026-12-06. A founder session reviews the result and records it.
Nothing was rerun: no map, probe, layer-2 run or report. No code, pinned file or generated file was changed. This
file is the only one added.

Sources read: the round-4 run's checkouts at their record commits (out/harvest_env/status.json; root
/tmp/w0708/h3/src/<owner>__<repo>). File sha256 values were checked where our adapters pin them: pyGIMLi
solver.py and moose compute_gold_values.py match the adapter docstrings, and the adapter files used for A1-A5 and T1
match the sha256 in adapters/harvest_r4/manifest.json. Run values come from out/harvest_r4_run/state.json. Report
lines were recomputed with report_r4.lines_of on that state, read only.

Verdicts: CONFIRMED / REFUSED / CANNOT CHECK. "Certified" is used here in rk_round2's sense (physverify/rk_round2.py:
37-38, 64-66). VERIFIED is certified. COMPUTED-WITHIN-BOUND is only a necessary condition and is never called
certified. COMPUTED-OUTSIDE-BOUND is a proof that no table within the stated radius of the doubles has that order.

---------------------------------------------------------------------------------------------------------------------

## T1. pyGIMLi RungeKutta.step order=3 [AUTONOMOUS-VS-NONAUTONOMOUS]: CONFIRMED (already known, not a discovery)

### (1) Report-code path: CONFIRMED. The CANDIDATE comes from two certified values.

benchmark/stepmap/report_r4.py:490-493:
```
    if isinstance(auto, Certified) and isinstance(nonauto, Certified) and not nonauto.at_least \
            and nonauto.order < auto.order:
        return (CANDIDATE, "AUTONOMOUS-VS-NONAUTONOMOUS",
                f"non-autonomous order {show(nonauto)} < autonomous order {show(auto)}" + (f"; {st}" if st else ""))
```
- The rule fires only when both sides are `Certified` and the non-autonomous value is not a lower bound. A missing
  profile gives `Inconclusive` (report_r4.py:401-408, 433-437), so an absent value cannot produce this line.
- Autonomous side (profile_value, report_r4.py:412-421): the run gives orders 1, 2 and 3 VERIFIED and order 4
  COMPUTED-OUTSIDE-BOUND, so `Certified(3, at_least=False)`. The entries are exact (all y_rule rows EXACT, n = 0;
  `used_float` false), so VERIFIED is an exact pass. OUTSIDE at radius 0 is an exact refutation of order 4: the table is
  SSPRK33, which does not have order 4.
- Non-autonomous side (nonautonomous_value, report_r4.py:435-441): `nonautonomous_exact_order` = 1 and
  `nonautonomous_within_bound_order` = 1, and 1 < EXTENDED_MAX_ORDER = 5, so `Certified(1, at_least=False)`
  ("order 2 excluded"). By hand: with c = (0, 0, 0), the order-2 condition sum_i b_i c_i = 1/2 reads 0 = 1/2, an
  exact failure. The profile's non-autonomous column reads NOT-CERTIFIED, and correctly so, because rows 2 and 3 of c
  are INCONSISTENT. The rule does not use that column.
- Stage-time text: rk_round2 `stage_times` = [CONSISTENT, INCONSISTENT, INCONSISTENT]. These rows, 2 and 3, are
  exactly where c_i = 0 differs from sum_j a_ij (1 and 1/2). The c the probe read is ['0', '0', '0'].
- The certified values hold for exact non-autonomous order 1, autonomous order 3, and c_i != sum_j a_ij in rows 2
  and 3, as the brief asks.

### (2) Source lines read: CONFIRMED

gimli-org/pyGIMLi pygimli/solver/solver.py:2775-2783 (the branch taken; 2774 is `elif self.order == 3:`):
```
            k1 = self.solver.explicitRHS(self.u, self.time)
            k1 = self.u + self.dt * k1
            k2 = self.solver.explicitRHS(k1, self.time)
            k2 = (3*self.u + k1 + self.dt*k2)/4
            k3 = self.solver.explicitRHS(k2, self.time)
```
solver.py:2783: `self.u = (self.u + 2*k2 + 2*self.dt*k3)/3`.

- The table by hand: stage 2 is k1 = u + h f1, so a21 = 1. Stage 3 is (3u + u + h f1 + h f2)/4 = u + h/4 f1 + h/4
  f2, so a31 = a32 = 1/4. The output is (u + 2 stage3 + 2h f3)/3 = u + h/6 f1 + h/6 f2 + 2h/3 f3. This matches the
  read A = [[0,0,0],[1,0,0],[1/4,1/4,0]], b = [1/6,1/6,2/3].
- All three RHS calls pass `self.time` (2775, 2778, 2781), so c = (0, 0, 0).
- The claim cite holds: there is no comment or docstring on 2774-2783, and the class docstring is
  `"""TODO DOCUMENT ME"""` (2710). NO STATED CLAIM is right.

### (3) Constants provenance (PIN 13.9): CONFIRMED

- The coefficients of the configuration come from the integer literals 3, 4, 2, 2, 3 at solver.py:2779 and 2783,
  plus the implicit 1s. There is no float literal on the branch.
- The probe ran with exact times (`used_float` false), so every operation was exact rational arithmetic and no
  floating-point operation came before the probe. Each entry is an exact rational, computed from integer literals.
  It is neither "an exact float literal" nor "computed with more than one floating-point operation".
- c comes from no constant at all: it is the unmodified `self.time` argument.
- The listed class attributes rk4a / rk4b / rk4c (2711-2725) are float quotients evaluated at class definition, one
  division each. Only the order-5 branch reads them (2800, 2806-2812), so they play no part in T1.

### (4) Adapter fault ruled out: CONFIRMED

benchmark/stepmap/adapters/pygimli.py:28-31:
```
            rk = RungeKutta(types.SimpleNamespace(explicitRHS=lambda u, tt: f(tt, u)))
            rk.order = order
            rk.time, rk.dt, rk.tMax, rk.u, rk.resU = t, h, 1, y, 0
            return rk.step()
```
- The wrapper only swaps argument order and passes `tt` through unchanged, so it cannot set the stage times.
  c = 0 comes from the source passing `self.time` at every stage.
- tMax = 1 exceeds t + h at all three probed pairs (largest 3/4 + 1/16 = 13/16), so the dt clamp at solver.py:2765
  does not fire.
- resU is read only by order 5.
- The adapter file is byte-identical to its round-3 manifest entry.

### Agreement with the round-2 finding: CONFIRMED

findings/pygimli_rk3_stage_time.md reads the same file (same sha256) and the same branch.
- It reports stage times 0, 0, 0 for order 3.
- It reports order 3 on y' = -y and order 1 on y' = cos t and y' = -y + t.

Round 4 gives the same picture:
- certified autonomous order 3 and non-autonomous order 1;
- layer 2 (lines_of): decay and rotation CONSISTENT with 3, forced and riccati CONSISTENT with 1, all MET.

It stays "already known (findings/pygimli_rk3_stage_time.md), not a round-4 discovery" (KNOWN_R4,
report_r4.py:376-377). harvest_report_r4.md counts it under "already known", with 0 discoveries for pyGIMLi.

Open doubts on T1: none.

---------------------------------------------------------------------------------------------------------------------

## A1. ClimaTimeSteppers rosenbrock.jl:154 step_u! (DIRECT), SSPKnoth: CONFIRMED, with Q1's reading of "what is certified"

Source lines:
- CliMA/ClimaTimeSteppers.jl src/solvers/rosenbrock.jl:121-125:
  ```
      if !isnothing(prob.f.T_imp!)
          W = prob.f.T_imp!.jac_prototype
      else
          W = nothing
      end
  ```
- rosenbrock.jl:240-250 (abridged to the lines that act when has_T_imp(f) is false):
  ```
          for j in 1:(i - 1)
              fU .+= (C[i, j] / float(dt)) .* k[j]
          end
          fU .*= -float(dtγ)
          ...            k[i] .= .-fU        (249)
  ```
- rosenbrock.jl:281-291 (tableau): α = [0 0 0; 1 0 0; 1/4 1/4 0], `b = @SMatrix [1 / 6 1 / 6 2 / 3]`, Γ = [1 0 0;
  0 1 0; -3/4 -3/4 1].
- rosenbrock.jl:47-52: `A = α / Γ`, `C = diag_invΓ .- inv(Γ)`, `m = b / Γ`.
- src/functions.jl:166 (the T_exp!-only branch, 164-168): `T_exp_T_lim! = (du_exp, _du_lim, u, p, t) ->
  T_exp!(du_exp, u, p, t)`. dss!, constrain_state! and cache! default to `Returns(nothing)` (functions.jl:143-146).

Reasoning:
- With T_imp! = nothing: W = nothing; Wfact is skipped (170-173); tgrad! = nothing (161); fU = f(U_i) (230-233).
- dtγ = h Γ11 = h (168), so k_i = h f(U_i) + sum_j C_ij k_j. Γ has unit diagonal, so I - C = Γ^-1 and k = Γ K,
  where K_i = h f(U_i). Then U_i = u + (α Γ^-1 Γ K)_i = u + sum_j α_ij K_j and u_new = u + b Γ^-1 Γ K = u + sum b_j K_j.
- So the map run this way is the explicit RK method (α, b) with c = row sums of α. The stage time is t + αi dt with
  αi = sum_j α_ij (189-193, 231), which gives c = (0, 1, 1/2).
- The read table is that: A = α exactly, c = (0, 1, 1/2), b = the doubles nearest 1/6, 1/6, 2/3. Here `1 / 6` is a
  Float64 quotient evaluated when the tableau is built, and m = b/Γ and the C terms are float operations on it, so
  the effective b entries are computed doubles, not exact literals.
- f! = (du .= f(t, u)) overwrites du at each call. p = nothing reaches only f. tspan = (t0, t0 + h): step_u! never
  reads the end of tspan (see A4 on integrators.jl:449-451; this map is called with the cache directly).
- `copy(y0)` keeps int.u from aliasing the probe's y.
- The adapter files are byte-identical to the round-3 manifest. Nothing in the choices can change A, b or c.

Open doubts:
- Not a doubt about the choices: the map counts as "COMPUTED exact" (see Q2).
- Its orders 1-3 are COMPUTED-WITHIN-BOUND only, and the report calls that "certified" (see the list at the end).

## A2. moose compute_gold_values.py:35 SSPRK.solveStep (DIRECT), tables ssprk11/22/33: CONFIRMED

Source lines:
- idaholab/moose test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:39-45:
  ```
          for i in range(self.s):
              for k in range(i + 1):
                  u[i + 1] += self.a[i][k] * u[k]
              u[i + 1] += self.b[i] * dt * f(u[i], t_old + self.c[i] * dt)
          return u[self.s]
  ```
- compute_gold_values.py:63-67: ssprk33 = SSPRK("SSPRK33", np.array([[1.0, 0.0, 0.0], [0.75, 0.25, 0.0], [1.0 / 3.0,
  0.0, 2.0 / 3.0]]), [1.0, 0.25, 2.0 / 3.0], [0.0, 1.0, 0.5]).

Reasoning:
- The only choice is "every SSPRK instance the file defines". Lines 61-68 define exactly three, and the adapter
  (adapters/moose.py:31) runs exactly those three, so the choice is forced.
- The adapter's other act is the argument swap `lambda u, tt: f(tt, u)` (moose.py:29), which passes both arguments
  through unchanged.
- The SSPRK33 b entries are doubles because `1.0 / 3.0` and `2.0 / 3.0` are Python float quotients evaluated when
  the module is imported, before the probe sees them. The output y-coefficient is
  fl(1/3) + fl(2/3) = 1 - 2^-54, read FLOATING with n = 2 and CONSISTENT-WITHIN-BOUND.
- Importing the module runs its gold-value loop on floats (70-77). That is harmless and does not touch the tables.

Open doubts: none on the choices. The COMPUTED-WITHIN-BOUND label versus A1's COMPUTED is discussed in Q2.

## A3. Trixi.jl methods_SSP.jl:170 step! (DIRECT), SimpleSSPRK33: CONFIRMED

Source lines:
- trixi-framework/Trixi.jl src/time_integration/methods_SSP.jl:190-193:
  ```
      for stage in eachindex(alg.c)
          t_stage = integrator.t + dt * alg.c[stage]
          # compute du
          integrator.f(du, u, integrator.p, t_stage)
  ```
- methods_SSP.jl:200-202: `for stage_callback in alg.stage_callbacks` / `stage_callback(integrator.u, integrator,
  stage)` / `end` (empty: `SimpleSSPRK33(; stage_callbacks = ())`, 30).
- methods_SSP.jl:208-213: `if !iszero(a)` ... `u[i] = (a * u_tmp[i] + b * u[i]) / d`, with numerator_a = (0, 3, 1),
  numerator_b = (1, 1, 2) and denominator = (1, 4, 3) as Float64 literals (36-38).

Reasoning:
- SimpleSSPRK33 is the only SimpleAlgorithmSSP subtype (23), so the algorithm choice is forced.
- The tspan, f! wrapper, callback and p choices are covered in Q4.
- The read b = 1/6, 1/6, 2/3 is exact. The constants 0, 1, 2, 3, 4 are exactly representable, and the probe does
  the division by d on its forms (the y-coefficient (1 + 2)/3 = 1 stays EXACT). So VERIFIED at orders 1-3 is an
  exact pass on the table as computed.

Open doubts: none on the choices.

## A4. ClimaTimeSteppers integrators.jl:449 step_u!(integrator) (DELEGATE), 34 configurations: CONFIRMED for the 34 configurations run; the "every algorithm type" choice is REFUSED as stated

Source lines:
- CliMA/ClimaTimeSteppers.jl src/integrators.jl:449-451:
  ```
  NVTX.@annotate function step_u!(integrator)
      step_u!(integrator, integrator.cache)
  end
  ```
- src/solvers/imex_ark.jl:53-55:
  ```
      newtons_method_cache =
          !has_T_imp(f) || isnothing(newtons_method) ? nothing :
          allocate_cache(newtons_method, u0, jac_prototype)
  ```
- imex_ark.jl:81-83:
  ```
      inc_exp = has_T_exp(f) ? fused_raw_increment(dt, b_exp, T_exp, v_s) : NullBroadcasted()
      inc_imp =
          !has_T_imp(f) ? NullBroadcasted() : fused_raw_increment(dt, b_imp, T_imp, v_s)
  ```
- imex_ark.jl:198, 209: `no_implicit_stage = !has_T_imp(f) || iszero(dtγ)` ... `no_implicit_stage && return` (no
  Newton solve).
- src/solvers/imex_ssprk.jl:107 `inc_imp_final = !has_T_imp(f) ? 0 : ...`, 166 `inc_imp = !has_T_imp(f) ? 0 : ...`,
  and 177 the same `solve_stage_implicit!`.

Reasoning:
- step_u!(integrator) only dispatches to the cache's step and bypasses `__step!`, which is where dt is changed for
  tstops (integrators.jl:423-427). So tspan = (t0, t0 + h) acts only through init: dt = h, because tf > t0
  (integrators.jl:208-213).
- Without T_imp! the IMEX-ARK path forms U_i = u + h sum_j a_exp[i,j] T_exp_j and u_new = u + h sum_j b_exp[j]
  T_exp_j, with stage time t + dt c_exp[i] (imex_ark.jl:120). That is the explicit tableau alone.
- The SSP path (SSP222/322/332/433 by default_constraint, imex_tableaus.jl:662, and SSP22Heuns / SSP33ShuOsher by
  explicit_tableaus.jl:82) runs the same explicit tableau in its low-storage Shu-Osher form, U_exp = (1 - β) u +
  β (U_exp + dt T_exp) (imex_ssprk.jl:163, 122), and also does no implicit work.
- ExplicitAlgorithm passes newtons_method = nothing (explicit_tableaus.jl:66-72).
- NewtonsMethod() is never used, because no cache is allocated.
- SSPKnoth here equals A1 (RosenbrockAlgorithm, the same rosenbrock.jl:154 step).
- The two excluded families are rightly excluded:
  - lsrk.jl:49-51 and 65 build the tableau in eltype(du) and call f in the 6-argument incrementing form.
  - multirate.jl:71, mis.jl:95 and wickerskamarock.jl:55 need a split f.
- For 3 configurations the read tables were compared, entry by entry, with the source's own literals (Q3). All
  agree: equal, or the nearest double where the source evaluates a Float64 expression.

REFUSED part:
- The choice says "every algorithm type CTS.init pairs with step_u!(integrator) from the five inputs ... the 26
  Unconstrained IMEXARKAlgorithmName types and the 4 IMEXSSPRKAlgorithmName types". Two subtypes with source
  defaults for every field are missing, and neither is listed in CTS_ALGS or CTS_EXCLUDED
  (harvest_adapters_r4.py:53-84):
  - src/solvers/imex_tableaus.jl:744-745: `Base.@kwdef struct SSP333{FT <: AbstractFloat} <: IMEXSSPRKAlgorithmName`
    / `β::FT = 1 / 2 + √3 / 6`
  - imex_tableaus.jl:877-878: `Base.@kwdef struct ARK2GKC <: IMEXARKAlgorithmName` / `paper_version::Bool = false`
- Both are exported (imex_tableaus.jl:5-6), and `SSP333()` and `ARK2GKC()` build from defaults, exactly as
  `T()` in the template's `_algorithm` (cts__TimeStepperIntegrator.jl:40) would call them. So the count is 27
  Unconstrained and 5 IMEXSSPRK types, not 26 and 4.
- This does not change what is certified for the 34 configurations that ran. It does make the "every" claim and
  the configuration count wrong.
- The map verdict (ACCEPTED iff every configuration ACCEPTED, harvest.py:372-373) is conditional on the set run.
- From the source alone: SSP333's explicit tableau is SSPRK33 (imex_tableaus.jl:750-756), the same table as SSP332.
  ARK2GKC's default explicit tableau ((2-√2); 1/2, 1/2; b = √2/4, √2/4, 1-√2/2) satisfies sum b = 1 and sum b c =
  1/2 in exact arithmetic. So we expect both would be ACCEPTED, with orders at or above their stated orders (3 and 2).
  This is a conjecture: they were not run.

Open doubts:
- The choice text cites only imex_ark.jl for "no Newton cache / implicit increments NullBroadcasted". For the 6
  configurations on the SSP path, the operative lines are imex_ssprk.jl:70-72, 107, 166 and 177. The conclusion is
  the same.

## A5. Trixi.jl methods_PERK2.jl:244 step! (DELEGATE), PairedExplicitRK2(2, ""): CONFIRMED

Source lines:
- trixi-framework/Trixi.jl src/time_integration/paired_explicit_runge_kutta/methods_PERK2.jl:76-81:
  ```
      num_coeffs_max = num_stages - 2
      a_matrix = zeros(2, num_coeffs_max)
      a_matrix[1, :] = c[3:end]
      if num_coeffs_max > 0
          path_monomial_coeffs = joinpath(base_path_monomial_coeffs,
  ```
- methods_PERK2.jl:161: `return PairedExplicitRK2(num_stages, a_matrix, c, 1 - bS, bS, cS, dt_opt)`. Also
  methods_PERK2.jl:8-15: c[k] = cS (k-1)/(num_stages-1), so c = (0, 0.5).
- paired_explicit_runge_kutta.jl:96-104 (PERK_k2!): `u_tmp[i] = u[i] + alg.c[2] * dt * k1[i]` and
  `integrator.f(integrator.du, integrator.u_tmp, p, integrator.t + alg.c[2] * integrator.dt)`.
- methods_PERK2.jl:269-272: `integrator.u[i] += integrator.dt * (alg.b1 * integrator.k1[i] + alg.bS *
  integrator.du[i])`.

Reasoning:
- With num_stages = 2 no file is opened. a_matrix is 2x0, and the higher-stage loop `for stage in
  3:(alg.num_stages)` (265) is empty.
- b1 = 1 - 1.0 = 0 and bS = 1. The method is explicit midpoint: A21 = c2 = 1/2, b = (0, 1), c = (0, 1/2), all
  exactly representable. This matches the read and the VERIFIED profile.
- The num_stages choice is forced as stated: every other stage count needs a coefficient file, a semidiscretization
  or the Convex/ECOS extension (152, 166, 177). The defaults bS and cS are the source's own.
- f!, tspan, callback and p are covered in Q4.

Open doubt (minor, carried from round 3): the claim cite methods_PERK2.jl:107 points at "The following structures
and methods provide a minimal implementation of". The words "the second-order paired explicit Runge-Kutta (PERK)
method" are on line 108. The claim itself is right.

---------------------------------------------------------------------------------------------------------------------

## Founder questions

### Q1 (A1, A4 SSPKnoth): what is certified with W = nothing, J = 0

- What is certified: the explicit Runge-Kutta table that the map computes when T_imp! = nothing. That is A = α,
  b = (fl(1/6), fl(1/6), fl(2/3)) as computed doubles, c = (0, 1, 1/2). The algebra is in A1.
- Labels for that table (state.json, both SSPKnoth configurations):
  - orders 1-3 are COMPUTED-WITHIN-BOUND, autonomous and non-autonomous. That is a necessary condition, not a
    certificate, in rk_round2's terms;
  - order 4 is COMPUTED-OUTSIDE-BOUND, a proof that no table within the radius has order 4;
  - nonautonomous_exact_order 0, within_bound_order 3.
- What is not certified: the Rosenbrock method SSPKnoth with an exact Jacobian, and the W-method.
- Does any report line read it as the Rosenbrock method? No. The round-3 J = 0 rule (J0_R4, report_r4.py:347-349,
  520-526; harvest.J0_REDUCTION, harvest.py:768-774) has `w_method_order` None. So no CLAIM line is produced and the
  stated Rosenbrock order 2 (rosenbrock.jl:269) is never compared. lines_of gives the two SSPKnoth configurations only
  a LAYERS line ("layer 2 not run").
- A J0-NOTE would fire only if the certified order were below 2. It is 3, so none is printed.
- The caveat "a verdict here is about that explicit reduction, not the Rosenbrock method or the W-method" is attached
  to both configurations in harvest_report_r4.json (config rows). In the .md it appears through the adapter-choice
  line "i.e. the tableau's method with J = 0".
- Counts: the map rosenbrock.jl:154 counts once in DIRECT "ACCEPTED 6 (COMPUTED exact 5 ...)", and SSPKnoth once
  among the 34 configurations of the A4 map. Both counts are of accepted RK-FORM step maps, and the headline does not
  name a method, so no count reads it as Rosenbrock. Its "COMPUTED exact" label is misleading (Q2).
- Stated order: no stated order is compared. For reference only, and not a claim, the repository's own test table
  gives the explicit-only order of SSPKnoth as 3, matching our order 3 within bound:
  test/utils/convergence_utils.jl:49 `imex_convergence_orders(::SSPKnoth) = (2, 3, 2)`, the "(implicit only, explicit
  only, both)" orders of convergence_utils.jl:12-17.

### Q2 (labelling): COMPUTED (A1 SSPKnoth) versus COMPUTED-WITHIN-BOUND (A2 moose ssprk33) for the same doubles

The rule is in the pinned recogniser, not in harvest.py. physverify/stepmap/recognise.py:346, 350:
```
    y_floating = any(r["kind"] == FLOATING for r in yrule)
    ...
           "table_kind": None if problems else (CWB if y_floating else "COMPUTED"),
```
as its docstring states (recognise.py:45-47: "its table_kind is COMPUTED-WITHIN-BOUND if any y-coefficient is
FLOATING ..., else COMPUTED").

harvest.py only aggregates per map (harvest.py:579-582):
```
    if all(c["verdict"] == ACCEPTED for c in cfgs):
        tk = "COMPUTED" if all(c.get("table_kind") == "COMPUTED" for c in cfgs) else "COMPUTED-WITHIN-BOUND"
```
report_r4.py:836-837 then counts maps with table_kind COMPUTED as "accepted_computed_exact".

One consistent rule: table_kind depends only on the y-coefficients (each stage's and the output's coefficient of
y_n). It ignores whether the A, b and c entries are exact. The two cases differ only in the shape of the code:

| configuration | output update in the source | output y-coefficient | table_kind |
|---|---|---|---|
| SSPKnoth (A1; A4) | `u .+= m[i] .* k[i]` (rosenbrock.jl:254): y never multiplied | 1, EXACT, n = 0 | COMPUTED |
| moose ssprk33 (A2) | `u[i+1] += self.a[i][k] * u[k]` with a = fl(1/3), fl(2/3) (compute_gold_values.py:41, 65) | 1 - 2^-54, FLOATING, n = 2 | COMPUTED-WITHIN-BOUND |
| CTS SSP33ShuOsher / SSP332 / SSP433 (A4) | `u = (1 - β[s]) * u + β[s] * U_exp` (imex_ssprk.jl:122), β a double | 1, FLOATING, n = 1 | COMPUTED-WITHIN-BOUND |
| Trixi SimpleSSPRK33 (A3) | `(a * u_tmp + b * u) / d` with 1.0, 2.0, 3.0 (methods_SSP.jl:212) | 1, EXACT, n = 0 | COMPUTED |

The b entries of the first three rows are the same doubles, and their order labels are the same (1-3
COMPUTED-WITHIN-BOUND, 4 OUTSIDE).

So the labels are consistent with the rule, but the rule does not measure what the report's word "exact" says:
- harvest_report_r4.md (choices and caveats, from report_r4.py:730-732) says "a map is labelled COMPUTED only if
  every one of its configurations is COMPUTED (exact)".
- The headline says "COMPUTED exact N".
- But COMPUTED means "no FLOATING y-coefficient", not "an exact table".

Effect on the headline split:
- DIRECT: "ACCEPTED 6 (COMPUTED exact 5, COMPUTED-WITHIN-BOUND 1)". Of the 5 maps labelled COMPUTED exact, 4 have
  configurations whose entries are inexact doubles and whose decided orders are only COMPUTED-WITHIN-BOUND:
  - rosenbrock.jl:154 (SSPKnoth);
  - Trixi methods_2N.jl:131 (both configurations, no VERIFIED at all);
  - CTS lsrk.jl:56 (LSRK54CarpenterKennedy within bound; LSRK144 refused by the checker);
  - pyGIMLi solver.py:2763 (orders 4 and 5 within bound).
- If "exact" meant "every configuration's decided orders come from an exact table" (no COMPUTED-WITHIN-BOUND label
  and no checker refusal), DIRECT would read exact 1 (Trixi methods_SSP.jl:170), not 5, out of 6 accepted.
- DELEGATE "ACCEPTED 3 (COMPUTED exact 1, ...)" would be unchanged (PERK2 is exact; the CTS map and 3Sstar are
  within bound either way).
- The excluding-pyGIMLi DIRECT row: "COMPUTED exact 4" would become 1.
- The accepted totals do not change. Only the split and its wording do.
- We do not propose a fix here. One honest fix is to rename the column to what it measures ("y-coefficients exact"),
  or to add a column "table exact".

### Q3 (A4 IMEX): read-back versus cited tables, and the explicit-order argument

Paper tables: the docstrings cite papers by key only ([ARS1997] section 2; [KC2019] Table 8; [SVTG2019] Table 3;
[VSRUW2019] Appendix A). None of them quotes the paper's table. So checking the read-back against the cited paper's
table is not checkable from the repo. What we can check is the read-back against the source's own transcription
(the literals in imex_tableaus.jl). We did this for three types, comparing every entry exactly
(state.json versus the literals, Fraction arithmetic):

| type | source | result |
|---|---|---|
| ARS443 [ARS1997] | imex_tableaus.jl:350-358, rational literals | A and b equal the source (1/2, 1/4, 7/4, 3/4, -7/4 exact; 11/18, 1/18, 5/6 the nearest doubles). Stage 5 is not read: b_exp defaults to the last row (`b_exp = a_exp[end, :]`, imex_tableaus.jl:66) with b5 = 0 and an empty column 5, so its tendency is never evaluated (inds_T_exp, imex_ark.jl:42). c3 is fl(fl(11/18) + fl(1/18)), the source's row-sum default (imex_tableaus.jl:67), 0.67 ulp from 2/3 |
| ARS233 [ARS1997] | imex_tableaus.jl:237-244, γ = 1/2 + √3/6 | every entry equals the Float64 evaluation of the source expression (γ, γ-1, 2-2γ; b = 0, 1/2, 1/2) |
| ARK437L2SA1 [KC2019] | imex_tableaus.jl:906-980, Rational{Int64} literals | all 21 nonzero A entries and 5 nonzero b entries are the nearest doubles of the source rationals. c is exact (247/1000, 4276536705230/10142255878289, 67/200, 3/40, 7/10, 1) |

The argument "an additive RK method of order p has an explicit tableau of order p":
- An ARK method (A^E, b^E; A^I, b^I) has order p for y' = f^E(y) + f^I(y) iff sum_i b^{σ}_i Φ_i(τ) = 1/γ(τ) for
  every bicoloured rooted tree τ with at most p vertices. The root's colour σ selects b, and each edge uses the
  A of its child's colour.
- The trees with every vertex coloured E give exactly the classical conditions of (A^E, b^E). Equivalently, set
  f^I ≡ 0 and the ARK step is the explicit RK step.
- For example, with c^E = A^E 1:
  - p = 1: sum b^E_i = 1;
  - p = 2: sum b^E_i c^E_i = 1/2;
  - p = 3: sum b^E_i (c^E_i)^2 = 1/3 and sum b^E_i a^E_ij c^E_j = 1/6.
- The argument is valid in that direction: ARK order p implies explicit order >= p. It needs the stated order to be
  the classical ARK order for an arbitrary splitting (not a stiff-limit or linear-problem order). The docstrings
  only say "N-th order accuracy", so that reading is an assumption.
- c^E = A^E 1 is asserted in the source (imex_tableaus.jl:82, in floating point).

Explicit order below the claimed order: none of the 30 IMEX configurations has a certified explicit order below its
claim (lines_of on state.json, CLAIM lines):
- 28 are MET at or above the claim: VERIFIED, or COMPUTED-WITHIN-BOUND (DBM453, ARK437L2SA1, SSP332, SSP433).
- 2 are INCONCLUSIVE:
  - ARS343: claim 3, certified >= 2 within bound, order 3 UNDECIDED;
  - ARK548L2SA2: claim 5, above the checker's orders 1..4.
- The report treats those two as "claim above the decided range" (harvest_report_r4.md, DELEGATE, 2 lines), not as
  MET or CANDIDATE.
- SSP332 claims 2 and its explicit tableau is SSPRK33 (order 3 within bound). That is above the claim and is
  reported MET.

Cross-check, not a claim: the repository's test table (convergence_utils.jl:20-49) expects explicit-only orders
above our classical orders for ARS232 (3 versus our 2, order 3 OUTSIDE), IMKG242a/b, IMKG243a, IMKG342a/343a (4
versus 2 or 3), HOMMEM1 (3 versus 2) and ARS343 (4 versus >= 2). For ARS232 we checked by hand:
- sum b c^2 = (1-γ)γ^2 + γ = √2/4 ≠ 1/3, so classical order 3 fails;
- sum b A c = γ^2 (1-δ) = 1/6 holds.

So the test's 3 is a linear-problem order, which needs only the "tall tree" conditions, not a classical order. We
expect the others to be of the same kind, but have not checked them. Nothing in the report uses these test values.

### Q4 (A3, A5 Trixi): the f! wrapper and tspan cannot change the stage combination

- The tspan end is read in three places, and none changes dt from h:
  - tstops: the options push last(tspan) and 2 last(tspan) (methods_SSP.jl:66, 69; paired_explicit_runge_kutta.jl:
    29, 32);
  - modify_dt_for_tstops! (methods_SSP.jl:245-259; paired_explicit_runge_kutta.jl:155-169). It takes the branch
    `integrator.dt = integrator.tdir * min(abs(integrator.dtcache), abs(tdir_tstop - tdir_t))` (non-adaptive,
    dtcache = h != 0, dtchangeable true, force_stepfail false: init passes `false, true, false`, methods_SSP.jl:134,
    methods_PERK2.jl:236). With first tstop t0 + 10h and tdir = sign(10h) = 1 (methods_SSP.jl:128), dt = min(h,
    10h) = h;
  - limit_dt! (time_integration.jl:46-51):
    ```
        if integrator.t + integrator.dt > t_end ||
           isapprox(integrator.t + integrator.dt, t_end)
            integrator.dt = t_end - integrator.t
            terminate!(integrator)
    ```
    t0 + h is neither above t0 + 10h nor approximately equal to it at any probed pair, so dt stays h and finalstep
    stays false. Even if it fired, terminate! only sets finalstep (methods_SSP.jl:233-236). The step after it is the
    same code with a different dt, which the recogniser would read as h-dependent; it did not.
- tstops: add_tstop! is called only by callbacks, and there are none.
- stage_callbacks: SimpleSSPRK33() has `stage_callbacks = ()` (methods_SSP.jl:30), so the loop at 200-202 is empty.
  PERK2 has no stage callbacks.
- callback = nothing: initialize_callbacks! and handle_callbacks! act only `if callbacks isa CallbackSet`
  (time_integration.jl:59, 74), so both are no-ops. check_max_iter! uses maxiters = typemax(Int).
- f! wrapper: `du .= f(tt, u)` (trixi__SimpleIntegratorSSP.jl:34, trixi__PairedExplicitRK2Integrator.jl:35)
  overwrites du completely at each call. It reads u only at call time and passes tt unchanged. step! (methods_SSP.jl:
  193; paired_explicit_runge_kutta.jl:91, 102) supplies the stage state and the stage time, so the wrapper adds no
  term and no coefficient.
- p: Trixi's ODEProblem default (NullParameters). step! passes it only to f (methods_SSP.jl:193;
  methods_PERK2.jl:261-262).
- So with these choices the stage combination is exactly the source's (methods_SSP.jl:196-213; methods_PERK2.jl:
  261-272 with paired_explicit_runge_kutta.jl:90-106).

---------------------------------------------------------------------------------------------------------------------

## What we think the report states wrongly (nothing here is fixed)

1. **"COMPUTED exact".** The split counts maps with no FLOATING y-coefficient (recognise.py:346, 350), not maps
   with exact tables. harvest_report_r4.md, "Choices and caveats" ("COMPUTED (exact)") and every headline line, from
   report_r4.py:730-732, 836-837 and 1072. DIRECT "COMPUTED exact 5" includes four maps with inexact tables whose
   orders are within bound only. Under a table-exact reading DIRECT is 1 of 6, and 1 of 5 excluding pyGIMLi (Q2).
2. **"certified" for COMPUTED-WITHIN-BOUND.** report_r4.py:67 puts COMPUTED-WITHIN-BOUND in POSITIVE ("certified to
   hold"). MET lines then read, for example, "certified order 3 (autonomous profile: 1..3 COMPUTED-WITHIN-BOUND, ...)
   meets stated claim 2" (SSP332), and likewise for DBM453, SSP433, SSP33ShuOsher, RK4 and ARK437L2SA1. The headline
   is also titled "accepted RK-FORM and certified". rk_round2.py:37-38 and 64-66 say COMPUTED-WITHIN-BOUND is "a
   necessary condition only, never called certified".
   - The basis is printed beside the number, so nothing is hidden, but the word is wrong for those lines.
   - CANDIDATE soundness is unaffected: a CANDIDATE needs the failing order to be NEGATIVE, a real exclusion.
3. **A4 "every algorithm type ... the 26 Unconstrained ... and the 4 IMEXSSPRKAlgorithmName types".** SSP333 and
   ARK2GKC are omitted and unlisted (imex_tableaus.jl:744, 877). The counts are 27 and 5 (A4).
4. **A4's cited lines** for "an IMEX algorithm runs its explicit tableau alone" (imex_ark.jl:53-55, 82-83) do not
   cover the 6 configurations that run imex_ssprk.jl. The conclusion still holds there (imex_ssprk.jl:70-72, 107,
   166, 177).
5. **Minor:** the PERK2 claim cite methods_PERK2.jl:107 should be 108, where the words "second-order" stand (A5).

## Merge note

This file is under benchmark/. paper_numbers.py hashes every file there into `% inputs known_faults`
(paper_numbers.py:4707-4718, READS "known_faults"), so papers/scheme-claims/numbers.tex will need its input-hash
line refreshed, as for the other round-4 files. That is a generated file, which this brief does not allow us to
change.
