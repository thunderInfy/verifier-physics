# Newton's Method

```@meta
CurrentModule = ClimaTimeSteppers
```

This page documents the nonlinear solver infrastructure used by the implicit
stages of IMEX and Rosenbrock methods. For the mathematical background, see
the [Newton's method formulation](../algorithm_formulations/newtons_method.md).

## Newton Solver

[`NewtonsMethod`](@ref) is the top-level type passed to [`IMEXAlgorithm`](@ref).
It controls how many iterations to run, when to recompute the Jacobian,
whether to use a Krylov linear solver, and optional convergence checking
and line search.

[code block removed]

## Krylov Linear Solver

When the Jacobian is too expensive to form or factor, a Krylov method
(e.g. GMRES) can solve the linear system approximately. The accuracy is
controlled by a *forcing term* that sets the Krylov tolerance.

[code block removed]
[docstring: ForcingTerm (src/nl_solvers/newtons_method.jl, line 196)]
signature: abstract type ForcingTerm end

    ForcingTerm

Abstract type for the relative tolerance schedule `rtol[n]` used by
[`KrylovMethod`](@ref) inside Newton-Krylov iterations. Called via
`get_rtol!(method, cache, f, n)`, which returns `rtol[n]`. Allocate
`cache` with `allocate_cache(method, x_prototype)`.

See [`ConstantForcing`](@ref), [`EisenstatWalkerForcing`](@ref), and
[Eisenstat & Walker (1996)](http://softlib.rice.edu/pub/CRPC-TRs/reports/CRPC-TR94463.pdf)
for convergence guarantees.

[docstring: ConstantForcing (src/nl_solvers/newtons_method.jl, line 211)]
signature: struct ConstantForcing{T} <: ForcingTerm

    ConstantForcing(rtol)

A [`ForcingTerm`](@ref) that returns the fixed value `rtol ∈ [0, 1)` on every
Newton iteration.

# Convergence properties
- `rtol > 0`: linear convergence with asymptotic rate ≤ `rtol`
- `rtol = 0`: exact Krylov solve → quadratic Newton convergence

Smaller `rtol` gives faster asymptotic convergence but increases the risk of
*oversolving* (spending Krylov iterations on accuracy that Newton discards).

[code block removed]

## Jacobian-Free Newton-Krylov (JFNK)

When combined with a Jacobian-free JVP, the Newton-Krylov method never
forms or stores the Jacobian matrix — it only needs the action ``Jv``,
approximated via finite differences.

[docstring: JacobianFreeJVP (src/nl_solvers/newtons_method.jl, line 149)]
signature: abstract type JacobianFreeJVP end

    JacobianFreeJVP

Abstract type for matrix-free Jacobian-vector product strategies.
Subtypes compute `j(x) * Δx` without forming `j` explicitly, using only
function evaluations of `f`. Called via
`jvp!(method, cache, jΔx, Δx, x, f!, f, prepare_for_f!)`;
`jΔx` is modified in-place. Allocate `cache` with
`allocate_cache(method, x_prototype)`.

See [`ForwardDiffJVP`](@ref).

[code block removed]
[docstring: ForwardDiffStepSize (src/nl_solvers/newtons_method.jl, line 34)]
signature: abstract type ForwardDiffStepSize end

    ForwardDiffStepSize

Abstract type for step-size strategies used by [`ForwardDiffJVP`](@ref).
Subtypes are callable: `ε = step_size(Δx, x)` returns the base step `ε`
before any `step_adjustment` scaling.

See [`ForwardDiffStepSize1`](@ref), [`ForwardDiffStepSize2`](@ref),
[`ForwardDiffStepSize3`](@ref).

[docstring: ForwardDiffStepSize1 (src/nl_solvers/newtons_method.jl, line 107)]
signature: struct ForwardDiffStepSize1 <: ForwardDiffStepSize end

    ForwardDiffStepSize1()

A [`ForwardDiffStepSize`](@ref) derived from a truncation-vs-roundoff error
analysis of the forward difference approximation
`j(x) * Δx ≈ (f(x + ε Δx) - f(x)) / ε`. Not commonly used with Newton-Krylov
methods in practice, but provides intuition for setting `step_adjustment` in a
[`ForwardDiffJVP`](@ref).

Reference: [Oregon State roundoff/truncation notes](https://web.engr.oregonstate.edu/~webbky/MAE4020_5020_files/Section%204%20Roundoff%20and%20Truncation%20Error.pdf).

# Returns

The optimal step size that minimizes the error upper bound is

    `ε = step_adjustment * sqrt(eps(FT)) / ‖Δx‖`,

where `step_adjustment = 2 * sqrt(S * R)` (default 1). Increase
`step_adjustment` when `f` is very smooth (`S ≫ 1`) or has large roundoff
(`R ≫ 1`). For a central difference approximation, the `sqrt` becomes a cube
root (generally, an `n`-th root for order `n - 1`).

# Derivation

## Forward difference error decomposition

The first-order Taylor expansion of `f(x + ε Δx)` around `x` is

    `f(x + ε Δx) = f(x) + j(x)(ε Δx) + e_trunc(x, ε Δx)`,

where `j(x) = f'(x)`. In floating point we can only evaluate `f̂(x)`, with

    `f(x) = f̂(x) + e_round(x)`.

Substituting and rearranging gives the approximation error

    `‖error‖ = ‖e_trunc(x, ε Δx) - e_round(x + ε Δx) + e_round(x)‖ / ε`.

Applying the triangle inequality and approximating
`‖e_round(x + ε Δx)‖ ≈ ‖e_round(x)‖` for small `ε`:

    `‖error‖ ≤ (‖e_trunc(x, ε Δx)‖ + 2 ‖e_round(x)‖) / ε`.

## Bounding truncation error

From Taylor's theorem for multivariate vector-valued functions
([proof](https://math.stackexchange.com/questions/3478229)):

    `‖e_trunc(x, ε Δx)‖ ≤ sup_{x̂ ∈ X} ‖f''(x̂)‖ / 2 · ‖ε Δx‖²`.

Defining the smoothness parameter `S = ‖f(x)‖ / sup ‖f''(x̂)‖` (default `S ≈ 1`;
larger values indicate a small Hessian relative to `f`):

    `‖e_trunc(x, ε Δx)‖ ≤ ε² / (2S) · ‖Δx‖² · ‖f(x)‖`.

## Bounding roundoff error

Assuming componentwise roundoff `|e_round(x)[i]| ≤ R · eps(FT) · |f(x)[i]|`
(default `R ≈ 1`):

    `‖e_round(x)‖ ≤ R · eps(FT) · ‖f(x)‖`.

## Optimal step size

Substituting both bounds into the error bound:

    `‖error‖ ≤ ε/(2S) · ‖Δx‖² · ‖f(x)‖ + 2R · eps(FT) · ‖f(x)‖ / ε`.

Minimizing over `ε` (set derivative to zero) gives
`ε = 2√(SR) · √eps(FT) / ‖Δx‖`, i.e., `step_adjustment = 2√(SR)`.

[docstring: ForwardDiffStepSize2 (src/nl_solvers/newtons_method.jl, line 119)]
signature: struct ForwardDiffStepSize2 <: ForwardDiffStepSize end

    ForwardDiffStepSize2()

A [`ForwardDiffStepSize`](@ref) from Knoll & Keyes, "Jacobian-free
Newton–Krylov methods: a survey of approaches and applications".
This is the step size used by the Fortran package NITSOL:

    `ε = √(eps(FT) * (1 + ‖x‖)) / ‖Δx‖`.

[docstring: ForwardDiffStepSize3 (src/nl_solvers/newtons_method.jl, line 133)]
signature: struct ForwardDiffStepSize3 <: ForwardDiffStepSize end

    ForwardDiffStepSize3()

A [`ForwardDiffStepSize`](@ref) from Knoll & Keyes, "Jacobian-free
Newton–Krylov methods: a survey of approaches and applications".
This is the average step size obtained from element-wise forward differences:

    `ε = √eps(FT) · Σᵢ(1 + |xᵢ|) / (length(x) · ‖Δx‖)`.

This is the default step size used by [`ForwardDiffJVP`](@ref).


## Convergence Checking

These types control when Newton's method should terminate early (before
`max_iters`) based on the residual or update norm.

[code block removed]
[docstring: ConvergenceCondition (src/utilities/convergence_condition.jl, line 31)]
signature: abstract type ConvergenceCondition end

    ConvergenceCondition

An abstract type for objects that can check whether a sequence of non-negative
scalar values `val[0], val[1], val[2], ...` has converged to some limit `L`,
given the errors `err[iter] = |val[iter] - L|`.

Every subtype of `ConvergenceCondition` must define
    `has_converged(::ConvergenceCondition, cache, val, err, iter)`.
The `cache`, which is set to `nothing` by default, may be used to store
information from previous iterations that is useful for determining convergence.
In order to have access to a `cache` of some particular type, a subtype of
`ConvergenceCondition` should define
    `cache_type(::ConvergenceCondition, ::Type{FT})`.
To specify on which iterations this cache should be updated, it should define
    `needs_cache_update(::ConvergenceCondition, iter)`.
To specify how the cache should be update on those iterations, it should define
    `updated_cache(::ConvergenceCondition, cache, val, err, iter)`.

Although `cache_type` can call `promote_type` to prevent potential type
instability errors, this should be avoided in order to ensure that users write
type-stable code.

[docstring: MaximumError (src/utilities/convergence_condition.jl, line 41)]
signature: struct MaximumError{FT} <: ConvergenceCondition

    MaximumError(max_err)

Checks whether `err[iter] ≤ max_err`. Since `err[iter] ≥ 0`, this can only be
`true` if `max_err ≥ 0`.

[docstring: MaximumRelativeError (src/utilities/convergence_condition.jl, line 52)]
signature: struct MaximumRelativeError{FT} <: ConvergenceCondition

    MaximumRelativeError(max_rel_err)

Checks whether `err[iter] ≤ max_rel_err * val[iter]`. Since `err[iter] ≥ 0` and
`val[iter] ≥ 0`, this can only be `true` if `max_rel_err ≥ 0`.

[docstring: MaximumErrorReduction (src/utilities/convergence_condition.jl, line 66)]
signature: struct MaximumErrorReduction{FT} <: ConvergenceCondition

    MaximumErrorReduction(max_reduction)

Checks whether `err[iter] ≤ max_reduction * err[0]` for all `iter ≥ 1`. Since
`err[iter] ≥ 0`, this can only be `true` if `max_reduction ≥ 0`. Also, it must
be the case that `max_reduction ≤ 1` in order for the sequence to not diverge
(i.e., to avoid `err[iter] > err[0]`).

[docstring: MinimumRateOfConvergence (src/utilities/convergence_condition.jl, line 94)]
signature: struct MinimumRateOfConvergence{FT, FT2} <: ConvergenceCondition

    MinimumRateOfConvergence(rate, order = 1)

Stop iterating when convergence is too slow. Reports `has_converged = true`
(i.e., "stop the iteration") when `err[iter] ≥ rate * err[iter - 1]^order`
for any `iter ≥ 1`. In other words, if the error fails to decrease fast
enough relative to the previous iteration, the solver gives up.

!!! note
    Despite the name `has_converged`, a `true` result here means the
    iteration should *stop* because convergence is stalling — not that the
    sequence has converged to the limit. This is a **divergence / stagnation
    detector**, consistent with the `ConvergenceChecker` interface where
    `is_converged!` returning `true` triggers a `break`.

Typical values: `rate ∈ (0, 1]`, `order ≥ 1`.

[docstring: MultipleConditions (src/utilities/convergence_condition.jl, line 113)]
signature: struct MultipleConditions{CC, C} <: ConvergenceCondition

    MultipleConditions(condition_combiner = all, conditions...)

Checks multiple `ConvergenceCondition`s, combining their results with either
`all` or `any`.


## Update Signals

The update signal system controls *when* several hooks are re-invoked
during a step. Handlers ([`UpdateEvery`](@ref), [`UpdateEveryN`](@ref),
[`UpdateEveryDt`](@ref)) subscribe to a signal *type*; dispatch is by
subtype match, so a broader signal type fires on any of its subtype
signals.

The Jacobian update policy (`update_j`) uses the Newton-specific signals
(`NewTimeStep` / `NewNewtonSolve` / `NewNewtonIteration`); freezing the
Jacobian across iterations (chord method) or across timesteps reduces
cost at the expense of convergence rate.

The `cache!` / `constrain_state!` update policies
(`update_cache` / `update_constrain_state` on [`ClimaODEFunction`](@ref))
use the DSS-related signal hierarchy:

- [`WithDSS`](@ref) — every `dss!` call site (pre-implicit DSS,
  post-`initialize_imp!` DSS, post-Newton DSS, and end of step).
- [`EndOfStage`](@ref) — state-ready-for-tendency-evaluation moments
  (post-Newton in implicit stages, right after DSS in explicit-only
  stages, and end of step). Subtype of `WithDSS`.
- [`EndOfStep`](@ref) — end of a full time step. Subtype of
  `EndOfStage`.

So `UpdateEvery(WithDSS)` fires on every DSS site; `UpdateEvery(EndOfStage)`
fires only on state-ready moments; `UpdateEvery(EndOfStep)` fires only at
end of step. On FSAL tableaux (see [`is_fsal`](@ref)), the redundant
post-Newton fire at end of stage `s` is skipped because `u ≡ U_s`
already.

[docstring: UpdateSignalHandler (src/utilities/update_signal_handler.jl, line 20)]
signature: abstract type UpdateSignalHandler end

    UpdateSignalHandler

Decide whether to update a value upon receiving an appropriate
[`UpdateSignal`](@ref). Query via
`needs_update!(::UpdateSignalHandler, ::UpdateSignal)`.

[docstring: UpdateEvery (src/utilities/update_signal_handler.jl, line 96)]
signature: struct UpdateEvery{U <: UpdateSignal} <: UpdateSignalHandler end

    UpdateEvery(update_signal_type)

Perform the update whenever `needs_update!` receives an `UpdateSignal`
whose type is `update_signal_type` **or a subtype of it**. The subtype
matching means a broad handler like `UpdateEvery(WithDSS)` fires on any
`EndOfStage` / `EndOfStep` event as well.

[docstring: UpdateEveryN (src/utilities/update_signal_handler.jl, line 110)]
signature: struct UpdateEveryN{U <: UpdateSignal, C, R <: Union{Nothing, UpdateSignal}} <:

    UpdateEveryN(n, update_signal_type, reset_signal_type = Nothing)

Perform the update every `n`-th time `needs_update!` receives an
`UpdateSignal` of type `update_signal_type`. The internal counter cycles
through `0, 1, …, n-1`, and the update is performed when the counter is `0`.
If `reset_signal_type` is specified, the counter is also reset to `0` whenever
`needs_update!` receives a signal of that type.

[docstring: UpdateEveryDt (src/utilities/update_signal_handler.jl, line 144)]
signature: struct UpdateEveryDt{T, BR, FTR} <: UpdateSignalHandler

    UpdateEveryDt(dt)

Perform the update whenever `needs_update!` receives a [`NewTimeStep`](@ref)
signal and the elapsed time since the last update is at least `dt`. The first
`NewTimeStep` always performs the update.

[docstring: UpdateSignal (src/utilities/update_signal_handler.jl, line 11)]
signature: abstract type UpdateSignal end

    UpdateSignal

A signal that gets passed to an `UpdateSignalHandler`
whenever a certain operation is performed.

[docstring: NewTimeStep (src/utilities/update_signal_handler.jl, line 29)]
signature: struct NewTimeStep{T} <: UpdateSignal

    NewTimeStep(t)

The signal for a new time step at time `t`.

[docstring: NewNewtonSolve (src/utilities/update_signal_handler.jl, line 39)]
signature: struct NewNewtonSolve <: UpdateSignal end

    NewNewtonSolve()

Signal emitted at the start of each Newton solve (once per implicit
Runge-Kutta stage).

[docstring: NewNewtonIteration (src/utilities/update_signal_handler.jl, line 46)]
signature: struct NewNewtonIteration <: UpdateSignal end

    NewNewtonIteration()

The signal for a new iteration of Newton's method.

[docstring: WithDSS (src/utilities/update_signal_handler.jl, line 65)]
signature: abstract type WithDSS <: UpdateSignal end

    WithDSS

Broadest DSS-site signal type. Use `UpdateEvery(WithDSS)` to fire a hook
at every `dss!` call (including pre-implicit and post-`initialize_imp!`).

[docstring: EndOfStage (src/utilities/update_signal_handler.jl, line 74)]
signature: abstract type EndOfStage <: WithDSS end

    EndOfStage

Signal type for state-ready-for-tendency-evaluation moments (post-Newton
in implicit stages, right after DSS in explicit-only stages, and end of
step). A subset of [`WithDSS`](@ref).

[docstring: EndOfStep (src/utilities/update_signal_handler.jl, line 81)]
signature: abstract type EndOfStep <: EndOfStage end

    EndOfStep

Signal type for the end of a full time step. A subset of [`EndOfStage`](@ref).


## Debugging

[docstring: KrylovMethodDebugger (src/nl_solvers/newtons_method.jl, line 291)]
signature: abstract type KrylovMethodDebugger end

    KrylovMethodDebugger

Abstract type for diagnostic hooks run before each Krylov solve. Called via
`print_debug!(method, cache, j, M)`. Allocate `cache` with
`allocate_cache(method, x_prototype)`.

See [`PrintConditionNumber`](@ref).

[docstring: PrintConditionNumber (src/nl_solvers/newtons_method.jl, line 304)]
signature: struct PrintConditionNumber <: KrylovMethodDebugger end

    PrintConditionNumber()

A [`KrylovMethodDebugger`](@ref) that prints `cond(j)` and, when a
preconditioner `M` is available, `cond(M⁻¹ j)` (the effective condition number
seen by the Krylov solver).

!!! warning
    This computes dense representations of `j` and `M⁻¹ j`, which is
    much slower than the Krylov solve itself. Use only for debugging.
