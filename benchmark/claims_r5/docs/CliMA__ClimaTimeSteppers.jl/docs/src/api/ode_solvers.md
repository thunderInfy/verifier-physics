# ODE Solvers

```@meta
CurrentModule = ClimaTimeSteppers
```

This page documents all problem types, ODE function containers, integrator
functions, and time-stepping algorithms provided by ClimaTimeSteppers.jl.

For the mathematical formulation of these algorithms, see the
[Algorithm Formulations](../algorithm_formulations/ode_solvers.md) section.

## Problem Types

These types define *what* to solve. `ODEProblem` is the main entry point;
`SplitODEProblem` is a convenience constructor for multirate problems.
Types not exported — access them qualified (e.g. `CTS.ODEProblem`).

[docstring: ODEProblem (src/problems.jl, line 17)]
signature: struct ODEProblem{F, U, T, P}

    ODEProblem(f, u0, tspan, p)

An ordinary differential equation problem ``du/dt = f(u, p, t)``.

# Arguments
- `f`: the ODE function (`ClimaODEFunction`, `IncrementingODEFunction`, `SplitFunction`, etc.)
- `u0`: initial state
- `tspan`: time span `(t_start, t_end)`
- `p`: parameters passed to `f`

[docstring: SplitFunction (src/problems.jl, line 49)]
signature: struct SplitFunction{F1, F2}

    SplitFunction(f1, f2)

A split ODE function representing ``du/dt = f_1(u,p,t) + f_2(u,p,t)``.

Used with [`Multirate`](@ref) algorithms, where `f1` is the **fast
tendency** (advanced by the inner solver) and `f2` is the **slow tendency**
(advanced by the outer solver). Note the distinction: `f1`/`f2` are
*tendency functions*, while [`Multirate`](@ref) takes *algorithm* arguments
`fast`/`slow`.

# Arguments
- `f1`: fast tendency (typically an [`IncrementingODEFunction`](@ref)).
- `f2`: slow tendency.

[docstring: SplitODEProblem (src/problems.jl, line 61)]
signature: SplitODEProblem(f1, f2, u0, tspan, p)

    SplitODEProblem(f1, f2, u0, tspan, p)

Convenience constructor: creates an `ODEProblem(SplitFunction(f1, f2), u0, tspan, p)`.

See [`SplitFunction`](@ref) and [`ODEProblem`](@ref).

[docstring: IncrementingODEFunction (src/problems.jl, line 77)]
signature: struct IncrementingODEFunction{iip, F}

    IncrementingODEFunction{true}(f)

An ODE function that supports the incrementing call form
`f(du, u, p, t, α=true, β=false)`, which computes `du .= α .* f(u,p,t) .+ β .* du`.

Required by [`LowStorageRungeKutta2N`](@ref) methods.

# Arguments
- `f`: callable with signature `f(du, u, p, t, α, β)`

The type parameter `iip` (`true` for in-place, `false` for out-of-place) is
specified as a curly-brace parameter: `IncrementingODEFunction{true}(f)`.

[docstring: ODEFunction (src/problems.jl, line 101)]
signature: struct ODEFunction{F, JP, WF, TG}

    ODEFunction(f; jac_prototype, Wfact, tgrad)

An ODE function wrapper that optionally carries Jacobian information for
implicit solvers. Used as the `T_imp!` field of [`ClimaODEFunction`](@ref).

# Arguments
- `f`: callable with standard ODE signature `f(du, u, p, t)`

# Keyword Arguments
- `jac_prototype`: prototype matrix for the Jacobian (determines sparsity/structure)
- `Wfact`: function `Wfact(W, u, p, dtγ, t)` that computes ``W = dt\\gamma\\, J - I``.
- `tgrad`: function `tgrad(∂f∂t, u, p, t)` for the explicit time derivative.

[docstring: ODESolution (src/problems.jl, line 129)]
signature: struct ODESolution{T, U, P, A}

    ODESolution{T, U, P, A}

Solution object returned by [`solve`](@ref) and [`solve!`](@ref).

`T` is the time element type, `U` is the saved-state type, `P` is the
problem type, and `A` is the algorithm type.

# Fields
- `t::Vector{T}`: saved time points.
- `u::Vector{U}`: saved state values (one per time point).
- `prob::P`: the original [`ODEProblem`](@ref).
- `alg::A`: the algorithm used.

Calling `sol(t)` returns the saved state nearest to time `t`
(**not** an interpolation — nearest-neighbor lookup only).

[docstring: ODESolution (src/problems.jl, line 144)]
signature: function (sol::ODESolution)(t)

    (sol::ODESolution)(t)

Return the saved state nearest to time `t`. This is **not** an interpolation;
it returns `sol.u[i]` where `i = argmin(|sol.t .- t|)`. Only use this for
quick lookups when saved time points are dense enough for your purpose.


## ODE Function Types

These types define *how* the right-hand side is structured. Most users will
use [`ClimaODEFunction`](@ref) for IMEX and Rosenbrock methods, or
[`IncrementingODEFunction`](@ref) for low-storage RK methods.

[docstring: AbstractClimaODEFunction (src/functions.jl, line 12)]
signature: abstract type AbstractClimaODEFunction end

    AbstractClimaODEFunction

Abstract supertype for ODE function wrappers in ClimaTimeSteppers.

Subtypes:
- [`ClimaODEFunction`](@ref): IMEX / Rosenbrock tendency container.

[docstring: ClimaODEFunction (src/functions.jl, line 105)]
signature: struct ClimaODEFunction{

    ClimaODEFunction(; T_imp!, [dss!], [constrain_state!], [initialize_imp!], [cache!], [cache_imp!])
    ClimaODEFunction(; T_exp!, [T_lim!], [T_imp!], [lim!], [dss!], [constrain_state!], [initialize_imp!], [cache!], [cache_imp!])
    ClimaODEFunction(; T_exp_T_lim!, [T_imp!], [lim!], [dss!], [constrain_state!], [initialize_imp!], [cache!], [cache_imp!])

Container for all tendency and auxiliary functions used by IMEX and Rosenbrock
time-stepping algorithms. Tendencies set to `nothing` are skipped, avoiding
unnecessary allocations.

# Keyword Arguments

**Tendency functions** (at least one must be provided):
- `T_exp!(du, u, p, t)`: explicit tendency (not limited).
- `T_lim!(du, u, p, t)`: explicit tendency passed through the limiter.
- `T_exp_T_lim!(du_exp, du_lim, u, p, t)`: fused alternative to separate `T_exp!`/`T_lim!`.
- `T_imp!`: implicit tendency — typically an [`ClimaTimeSteppers.ODEFunction`](@ref) carrying Jacobian info.
- `T_post_imp!(du, u, p, t)`: extra tendency evaluated at the Newton-solved stage
    state `U*` and applied as `U ← U* + dtγ · du`. This is *Lie-Trotter
    operator splitting* that approximates the fully-implicit stage equation
    `U = U_start + dtγ · (T_imp(U) + T_post_imp(U))` when including
    `T_post_imp` in the Newton residual and/or the Jacobian is inconvenient,
    expensive, or numerically fragile (e.g., upwind corrections where the sign
    of a velocity may flip during the Newton step). Instead, we solve
    `U' = U_start + dtγ · T_imp(U')` with Newton and correct
    `U ← U' + dtγ · T_post_imp(U')`. The splitting error at the stage is
    `−dtγ² · (J_imp + J_post) · T_post_imp(U*)`, i.e.
    `O(dtγ² · ‖T_post_imp‖ · ‖J‖)`; because the coefficient scales with
    `‖T_post_imp‖` rather than the whole `‖T_imp + T_post_imp‖`, it is smaller
    than what a quasi-Newton solve with the same partial Jacobian would give at
    `max_iters = 1`. The splitting error does not vanish with additional
    Newton iterations, so including this option is best reserved for
    `T_post_imp` terms whose magnitude is genuinely small (grid-scale flux
    corrections, weak nonlinear closures). The correction is folded into
    `T_imp[i]` for downstream stage assembly, but does NOT participate in the
    linear solve.

**Auxiliary functions** (default to no-ops):
- `lim!(u, p, t, u_ref)`: limiter applied after incrementing `u` from `u_ref` by `T_lim!`.
- `dss!(u, p, t)`: direct stiffness summation (spectral element continuity).
- `constrain_state!(u, p, t)`: applies physical constraints to `u`; fired at points
    controlled by `update_constrain_state` (defaults to every `EndOfStep`).
- `initialize_imp!(u, p, γdt)`: called once per implicit stage to set up the Newton solve.
- `cache!(u, p, t)`: update the parameter cache `p` to reflect state `u`; fired at
    points controlled by `update_cache` (defaults to every `EndOfStage`).
- `cache_imp!(u, p, t)`: update cache components needed by `T_imp!` (defaults to `cache!`).

**Update-signal handlers** (control when `cache!` / `constrain_state!` fire):
- `update_cache::UpdateSignalHandler`: policy for `cache!` (default: `UpdateEvery(EndOfStage)`).
- `update_constrain_state::UpdateSignalHandler`: policy for `constrain_state!`
    (default: `UpdateEvery(EndOfStep)`).

Use `UpdateEvery(EndOfStep)` to fire only at step end, `UpdateEvery(EndOfStage)` at
every state-ready-for-tendency-eval point, or `UpdateEvery(WithDSS)` immediately
before every `dss!` call (useful when constraints must be enforced on every
DSS-going state, including pre-implicit and post-`initialize_imp!` states).
Use `UpdateEveryN(n, ...)` to skip every N-th call; see [`UpdateSignalHandler`](@ref).

# Fields
- `T_exp_T_lim!`: fused explicit tendency function (built from `T_exp!`/`T_lim!` at construction).
- `T_imp!`: implicit tendency function (or `nothing`).
- `T_post_imp!`: post-Newton correction tendency function (or `nothing`).
- `lim!`: monotonicity limiter.
- `dss!`: direct stiffness summation operator.
- `constrain_state!`: physical-constraint enforcer.
- `initialize_imp!`: implicit-stage initializer.
- `cache!`: parameter cache updater.
- `cache_imp!`: implicit-specific cache updater.
- `update_cache`: signal-handler policy for `cache!`.
- `update_constrain_state`: signal-handler policy for `constrain_state!`.
- `HasLim` (type parameter): `true` when the limiter path should be used.
- `HasExp` (type parameter): `true` when there is an explicit tendency.
- `HasExpLim` (type parameter): `true` when there is a fused explicit/limiter tendency.
- `HasImp` (type parameter): `true` when there is an implicit tendency.
- `HasPostImp` (type parameter): `true` when there is a post-Newton correction tendency.

Internally, `T_exp!` and `T_lim!` are merged into a single `T_exp_T_lim!`
at construction time.

# Examples
[code block removed]

[docstring: ForwardEulerODEFunction (src/functions.jl, line 272)]
signature: struct ForwardEulerODEFunction{F, J, W, T}

    ForwardEulerODEFunction(f; jac_prototype, Wfact, tgrad)

An ODE function whose call signature is `f(un, u, p, t, dt)`, computing a
forward-Euler-style update `un .= u .+ dt * tendency(u, p, t)`.

# Arguments
- `f`: callable with signature `f(un, u, p, t, dt)`

# Keyword Arguments
- `jac_prototype`: prototype matrix for the Jacobian
- `Wfact`: function `Wfact(W, u, p, dtγ, t)` computing ``W = dt\\gamma\\, J - I``.
- `tgrad`: function `tgrad(∂f∂t, u, p, t)` for the explicit time derivative.


## Integrator

The integrator is the stateful object that advances the solution forward in
time. Create one with `init`, advance with `step!`, and run to completion
with `solve!`. The convenience function `solve` combines `init` and `solve!`.

[docstring: TimeStepperIntegrator (src/integrators.jl, line 86)]
signature: mutable struct TimeStepperIntegrator{

    TimeStepperIntegrator

The main integrator type for ClimaTimeSteppers. Created by [`init`](@ref),
advanced by [`step!`](@ref), and run to completion by [`solve!`](@ref).

# Fields

**User-facing:**
- `u`: current state vector (mutated in place).
- `p`: parameters.
- `t`: current time.
- `dt`: current timestep (adjusted near tstops).
- `sol::ODESolution`: the solution being built.

**Configuration:**
- `alg`: the time-stepping algorithm.
- `_dt`: original `dt` passed to [`init`](@ref).
- `dtchangeable::Bool`: whether `dt` may be shortened to hit tstops.
- `tstops`: min-heap of upcoming stop times.
- `_tstops`: original tstops passed to [`init`](@ref) (used by `reinit!`).
- `saveat`: min-heap of upcoming save times.
- `_saveat`: original saveat passed to [`init`](@ref) (used by `reinit!`).
- `step::Int`: current step counter.
- `stepstop::Int`: maximum number of steps (0 = unlimited).
- `callback`: discrete callbacks invoked after each step.
- `advance_to_tstop::Bool`: when `true`, [`step!`](@ref) advances to the next tstop.
- `cache`: solver-specific pre-allocated workspace.
- `tdir::Int`: `+1` for forward integration, `-1` for reverse.

[docstring: init (src/integrators.jl, line 189)]
signature: function init(

    init(prob, alg; dt, kwargs...)

Create a [`TimeStepperIntegrator`](@ref) for the given problem and algorithm.

# Arguments
- `prob`: an [`ODEProblem`](@ref)
- `alg`: a [`TimeSteppingAlgorithm`](@ref)

# Keyword Arguments
- `dt`: timestep size (required; must be positive)
- `tstops`: additional times at which the integrator must stop
- `saveat`: times at which to save the solution (default: only endpoints)
- `save_everystep`: save after every step (default: `false`)
- `callback`: a [`DiscreteCallback`](@ref) or [`CallbackSet`](@ref)
- `advance_to_tstop`: if `true`, [`step!`](@ref) advances to the next tstop
- `save_func`: function `(u, t) -> value` applied before saving (default: `copy`)
- `save`: attach the saving callback that records the solution (default: `true`);
  set to `false` for an integrator whose output is never read (e.g. the inner
  integrator of a multirate method) to avoid per-step saving allocations
- `dtchangeable`: allow dt reduction near tstops (default: `true`)
- `stepstop`: stop after this many steps (`-1` = unlimited)

# Returns
- a [`TimeStepperIntegrator`](@ref)

# Examples
```julia
import ClimaTimeSteppers as CTS

prob = CTS.ODEProblem(f, u0, (0.0, 1.0), p)
integrator = CTS.init(prob, alg; dt = 0.01)
CTS.step!(integrator)   # advance one step
CTS.solve!(integrator)  # run to completion
```

See also [`solve`](@ref), [`solve!`](@ref), [`step!`](@ref), [`reinit!`](@ref).

[docstring: solve (src/integrators.jl, line 330)]
signature: function solve(

    solve(prob, alg; kwargs...)

Solve the ODE problem. Equivalent to `init(prob, alg; kwargs...) |> solve!`.

Accepts the same keyword arguments as [`init`](@ref).

# Returns
- an [`ODESolution`](@ref)

# Examples
```julia
import ClimaTimeSteppers as CTS

prob = CTS.ODEProblem(f, u0, (0.0, 1.0), p)
sol = CTS.solve(prob, alg; dt = 0.01)
```

See also [`init`](@ref), [`solve!`](@ref).

[code block removed]
[docstring: step! (src/integrators.jl, line 372)]
signature: function step!(integrator::TimeStepperIntegrator)

    step!(integrator)
    step!(integrator, dt, stop_at_tdt=false)

Advance the integrator. The single-argument form takes one internal step
(or advances to the next tstop if `advance_to_tstop` was set).
The two-argument form advances by exactly `dt` time units.

# Arguments
- `dt`: time interval to advance (must be positive)
- `stop_at_tdt`: if `true`, add `t + dt` as a tstop to guarantee exact stopping

See also [`init`](@ref), [`solve!`](@ref).

[docstring: reinit! (src/integrators.jl, line 275)]
signature: function reinit!(

    reinit!(integrator, [u0]; t0, tf, erase_sol, tstops, saveat, reinit_callbacks)

Reset the integrator to a new initial condition without reallocating caches.

# Arguments
- `u0`: new initial state (default: original `prob.u0`)

# Keyword Arguments
- `t0`, `tf`: new time span endpoints (default: original `prob.tspan`)
- `erase_sol`: clear saved solution data (default `true`)
- `tstops`, `saveat`: new stop/save schedules (default: reuse originals)
- `reinit_callbacks`: re-run callback initialization (default `true`)

[docstring: add_tstop! (src/integrators.jl, line 476)]
signature: function add_tstop!(integrator::TimeStepperIntegrator, t)

    add_tstop!(integrator, t)

Schedule a mandatory stop at time `t`. The integrator will reduce its
timestep if necessary to land exactly on `t`.

[docstring: add_saveat! (src/integrators.jl, line 489)]
signature: function add_saveat!(integrator::TimeStepperIntegrator, t)

    add_saveat!(integrator, t)

Schedule a save point at time `t`. The solution will be recorded at
the first step on or after `t`.

[docstring: get_dt (src/integrators.jl, line 458)]
signature: get_dt(integrator::TimeStepperIntegrator)

    get_dt(integrator)

Return the base timestep `dt` (the value passed to [`init`](@ref)).

[docstring: set_dt! (src/integrators.jl, line 465)]
signature: function set_dt!(integrator::TimeStepperIntegrator, dt)

    set_dt!(integrator, dt)

Set the base timestep. `dt` must be positive.


## Abstract Types

[docstring: TimeSteppingAlgorithm (src/ClimaTimeSteppers.jl, line 70)]
signature: abstract type TimeSteppingAlgorithm end

    TimeSteppingAlgorithm

Abstract supertype for all ODE algorithms in ClimaTimeSteppers.

Concrete subtypes include [`IMEXAlgorithm`](@ref),
[`LowStorageRungeKutta2N`](@ref), [`Multirate`](@ref), and
[`RosenbrockAlgorithm`](@ref).

[docstring: AbstractAlgorithmName (src/ClimaTimeSteppers.jl, line 82)]
signature: abstract type AbstractAlgorithmName end

    AbstractAlgorithmName

Abstract supertype for algorithm name tags that identify a specific Butcher
tableau or Rosenbrock coefficient set.

Subtypes include `IMEXARKAlgorithmName` (IMEX ARK tableaux, e.g. [`ARS343`](@ref)),
`ERKAlgorithmName` (explicit RK tableaux, e.g. [`RK4`](@ref)), and
`RosenbrockAlgorithmName` (Rosenbrock tableaux, e.g. [`SSPKnoth`](@ref)).

[docstring: AbstractAlgorithmConstraint (src/ClimaTimeSteppers.jl, line 111)]
signature: abstract type AbstractAlgorithmConstraint end

    AbstractAlgorithmConstraint

A mechanism for constraining which operations can be performed by an algorithm
for solving ODEs.

For example, an unconstrained algorithm might compute a Runge-Kutta stage by
taking linear combinations of tendencies; i.e., by adding quantities of the form
`dt * tendency(state)`. On the other hand, a "strong stability preserving"
algorithm can only take linear combinations of "incremented states"; i.e., it
only adds quantities of the form `state + dt * coefficient * tendency(state)`.

[docstring: Unconstrained (src/ClimaTimeSteppers.jl, line 118)]
signature: struct Unconstrained <: AbstractAlgorithmConstraint end

    Unconstrained

Indicates that an algorithm may perform any supported operations.

[docstring: SSP (src/ClimaTimeSteppers.jl, line 130)]
signature: struct SSP <: AbstractAlgorithmConstraint end

    SSP

Indicates that an algorithm must be "strong stability preserving", which makes
it easier to guarantee that the algorithm will preserve monotonicity properties
satisfied by the initial state. For example, this ensures that the algorithm
will be able to use limiters in a mathematically consistent way.

[docstring: tableau (src/ClimaTimeSteppers.jl, line 97)]
signature: function tableau end

    tableau(name::AbstractAlgorithmName)
    tableau(name, eltype)

Return the tableau associated with the algorithm `name`: a Butcher tableau for
IMEX-ARK and explicit-RK names, a Rosenbrock tableau for `SSPKnoth`, or the
family-specific tableau for the low-storage, multirate-infinitesimal-step, and
Wicker-Skamarock methods. Those last three families additionally take an
element type, `tableau(name, eltype)`, used to convert their coefficients.

(The IMEX-ARK and explicit-RK methods are defined in `solvers/imex_tableaus.jl`
and `solvers/explicit_tableaus.jl`, where the name types are declared.)


## IMEX Algorithms

Implicit-explicit additive Runge-Kutta methods. Use with
[`ClimaODEFunction`](@ref) for problems split into stiff (implicit) and
non-stiff (explicit) tendencies. See
[IMEX ARK formulation](../algorithm_formulations/ode_solvers.md) for the
mathematical details.

[docstring: IMEXTableau (src/solvers/imex_tableaus.jl, line 35)]
signature: struct IMEXTableau{AE <: SPCO, BE <: SPCO, CE <: SPCO, AI <: SPCO, BI <: SPCO, CI <: SPCO}

    IMEXTableau(; a_exp, a_imp, [b_exp], [b_imp], [c_exp], [c_imp])

A pair of Butcher tableaux for IMEX (implicit-explicit) Runge-Kutta methods.

The explicit tableau must be strictly lower triangular and the implicit tableau
lower triangular (DIRK). Usually constructed indirectly via an algorithm name
such as [`ARS343`](@ref).

# Keyword Arguments
- `a_exp`: explicit Butcher matrix (strictly lower triangular, required)
- `a_imp`: implicit Butcher matrix (lower triangular / DIRK, required)
- `b_exp`: explicit weights (default: last row of `a_exp`, i.e. FSAL)
- `b_imp`: implicit weights (default: last row of `a_imp`)
- `c_exp`: explicit abscissae (default: row sums of `a_exp`)
- `c_imp`: implicit abscissae (default: row sums of `a_imp`)

# Fields
- `a_exp`: explicit Butcher matrix ``a^{\\mathrm{exp}}``.
- `b_exp`: explicit weight vector ``b^{\\mathrm{exp}}``.
- `c_exp`: explicit abscissa vector ``c^{\\mathrm{exp}}``.
- `a_imp`: implicit Butcher matrix ``a^{\\mathrm{imp}}``.
- `b_imp`: implicit weight vector ``b^{\\mathrm{imp}}``.
- `c_imp`: implicit abscissa vector ``c^{\\mathrm{imp}}``.

[docstring: IMEXAlgorithm (src/solvers/imex_tableaus.jl, line 124)]
signature: struct IMEXAlgorithm{

    IMEXAlgorithm(name, newtons_method, [constraint]; cast_tableau_to_state_eltype)
    IMEXAlgorithm(tableau, newtons_method, [constraint]; cast_tableau_to_state_eltype)

An implicit-explicit Runge-Kutta algorithm.

The preferred constructor takes an algorithm name (e.g. [`ARS343`](@ref)) which
determines the tableau and default constraint automatically. A raw
[`IMEXTableau`](@ref) can also be passed directly.

# Arguments
- `name`: an algorithm name such as `ARS343()`, `SSP333()`, etc.
- `newtons_method`: a [`NewtonsMethod`](@ref) for the implicit stages
  (`nothing` if the algorithm is purely explicit)
- `constraint`: [`Unconstrained`](@ref) (default) or [`SSP`](@ref)

# Keyword Arguments
- `cast_tableau_to_state_eltype::Bool`: when `true`, tableau coefficients are
  cast to `eltype(u0)` (e.g. truncated to Float32 for a Float32 state). When
  `false` (the default for named methods), the tableau's original eltype is
  preserved — typically Float64 for all built-in named methods. Higher-order
  methods (order ≥ 3) are sensitive to roundoff in the Butcher weights and
  will show visible drift or order loss if cast to Float32, so leave this as
  `false` for them. Set to `true` only for low-order methods where Float32
  coefficients are acceptable.

# Example
```julia
alg = IMEXAlgorithm(ARS343(), NewtonsMethod(; max_iters = 2))
```

[docstring: is_fsal (src/solvers/imex_tableaus.jl, line 59)]
signature: is_fsal(tableau::IMEXTableau) =

    is_fsal(tableau::IMEXTableau)
    is_fsal(alg::IMEXAlgorithm)

Return `true` iff the tableau is **FSAL** ("First Same As Last") /
strictly stiffly-accurate: `b == a[end, :]` on **both** the explicit
**and** implicit sides, in which case the final assembled step value
`u_new` equals the last stage value `U_s`.

The IMEX-ARK integrator uses this trait to skip the post-Newton
`cache!` / `constrain_state!` firing at end of stage `s` for FSAL
tableaux: since `u ≡ U_s` at end of step, the end-of-step firing
(`EndOfStepSignal`) subsumes the redundant end-of-stage-`s` call.


### ARS family ([ARS1997](@cite))
[docstring: ARS111 (src/solvers/imex_tableaus.jl, line 192)]
signature: struct ARS111 <: IMEXARKAlgorithmName end

    ARS111

An IMEX ARK algorithm from [ARS1997](@cite), section 2, with 1 implicit stage,
1 explicit stage and 1st order accuracy. Also called *IMEX Euler* or
*forward-backward Euler*.

[docstring: ARS121 (src/solvers/imex_tableaus.jl, line 204)]
signature: struct ARS121 <: IMEXARKAlgorithmName end

    ARS121

An IMEX ARK algorithm from [ARS1997](@cite), section 2, with 1 implicit stage, 2
explicit stages, and 1st order accuracy. Also called *IMEX Euler* or
*forward-backward Euler*.

[docstring: ARS122 (src/solvers/imex_tableaus.jl, line 219)]
signature: struct ARS122 <: IMEXARKAlgorithmName end

    ARS122

An IMEX ARK algorithm from [ARS1997](@cite), section 2, with 1 implicit stage, 2
explicit stages, and 2nd order accuracy. Also called *IMEX midpoint*.

[docstring: ARS233 (src/solvers/imex_tableaus.jl, line 235)]
signature: struct ARS233 <: IMEXARKAlgorithmName end

    ARS233

An IMEX ARK algorithm from [ARS1997](@cite), section 2, with 2 implicit stages,
3 explicit stages, and 3rd order accuracy.

[docstring: ARS232 (src/solvers/imex_tableaus.jl, line 260)]
signature: struct ARS232 <: IMEXARKAlgorithmName end

    ARS232

An IMEX ARK algorithm from [ARS1997](@cite), section 2, with 2 implicit stages,
3 explicit stages, and 2nd order accuracy.

[docstring: ARS222 (src/solvers/imex_tableaus.jl, line 285)]
signature: struct ARS222 <: IMEXARKAlgorithmName end

    ARS222

An IMEX ARK algorithm from [ARS1997](@cite), section 2, with 2 implicit stages,
2 explicit stages, and 2nd order accuracy.

[docstring: ARS343 (src/solvers/imex_tableaus.jl, line 309)]
signature: struct ARS343 <: IMEXARKAlgorithmName end

    ARS343

An IMEX ARK algorithm from [ARS1997](@cite), section 2, with 3 implicit stages,
4 explicit stages, and 3rd order accuracy.

[docstring: ARS443 (src/solvers/imex_tableaus.jl, line 347)]
signature: struct ARS443 <: IMEXARKAlgorithmName end

    ARS443

An IMEX ARK algorithm from [ARS1997](@cite), section 2, with 4 implicit stages,
4 explicit stages, and 3rd order accuracy.


### IMKG family ([SVTG2019](@cite))
[docstring: IMKG232a (src/solvers/imex_tableaus.jl, line 415)]
signature: struct IMKG232a <: IMEXARKAlgorithmName end

    IMKG232a

An IMEX ARK algorithm from [SVTG2019](@cite), Table 3, with 2 implicit stages,
3 explicit stages, and 2nd order accuracy.

[docstring: IMKG232b (src/solvers/imex_tableaus.jl, line 426)]
signature: struct IMKG232b <: IMEXARKAlgorithmName end

    IMKG232b

An IMEX ARK algorithm from [SVTG2019](@cite), Table 3, with 2 implicit stages,
3 explicit stages, and 2nd order accuracy.

[docstring: IMKG242a (src/solvers/imex_tableaus.jl, line 437)]
signature: struct IMKG242a <: IMEXARKAlgorithmName end

    IMKG242a

An IMEX ARK algorithm from [SVTG2019](@cite), Table 3, with 2 implicit stages,
4 explicit stages, and 2nd order accuracy.

[docstring: IMKG242b (src/solvers/imex_tableaus.jl, line 452)]
signature: struct IMKG242b <: IMEXARKAlgorithmName end

    IMKG242b

An IMEX ARK algorithm from [SVTG2019](@cite), Table 3, with 2 implicit stages,
4 explicit stages, and 2nd order accuracy.

[docstring: IMKG243a (src/solvers/imex_tableaus.jl, line 467)]
signature: struct IMKG243a <: IMEXARKAlgorithmName end

    IMKG243a

An IMEX ARK algorithm from [SVTG2019](@cite), Table 3, with 3 implicit stages,
4 explicit stages, and 2nd order accuracy.

[docstring: IMKG252a (src/solvers/imex_tableaus.jl, line 483)]
signature: struct IMKG252a <: IMEXARKAlgorithmName end

    IMKG252a

An IMEX ARK algorithm from [SVTG2019](@cite), Table 3, with 2 implicit stages,
5 explicit stages, and 2nd order accuracy.

[docstring: IMKG252b (src/solvers/imex_tableaus.jl, line 498)]
signature: struct IMKG252b <: IMEXARKAlgorithmName end

    IMKG252b

An IMEX ARK algorithm from [SVTG2019](@cite), Table 3, with 2 implicit stages,
5 explicit stages, and 2nd order accuracy.

[docstring: IMKG253a (src/solvers/imex_tableaus.jl, line 513)]
signature: struct IMKG253a <: IMEXARKAlgorithmName end

    IMKG253a

An IMEX ARK algorithm from [SVTG2019](@cite), Table 3, with 3 implicit stages,
5 explicit stages, and 2nd order accuracy.

[docstring: IMKG253b (src/solvers/imex_tableaus.jl, line 529)]
signature: struct IMKG253b <: IMEXARKAlgorithmName end

    IMKG253b

An IMEX ARK algorithm from [SVTG2019](@cite), Table 3, with 3 implicit stages,
5 explicit stages, and 2nd order accuracy.

[docstring: IMKG254a (src/solvers/imex_tableaus.jl, line 545)]
signature: struct IMKG254a <: IMEXARKAlgorithmName end

    IMKG254a

An IMEX ARK algorithm from [SVTG2019](@cite), Table 3, with 4 implicit stages,
5 explicit stages, and 2nd order accuracy.

[docstring: IMKG254b (src/solvers/imex_tableaus.jl, line 560)]
signature: struct IMKG254b <: IMEXARKAlgorithmName end

    IMKG254b

An IMEX ARK algorithm from [SVTG2019](@cite), Table 3, with 4 implicit stages,
5 explicit stages, and 2nd order accuracy.

[docstring: IMKG254c (src/solvers/imex_tableaus.jl, line 575)]
signature: struct IMKG254c <: IMEXARKAlgorithmName end

    IMKG254c

An IMEX ARK algorithm from [SVTG2019](@cite), Table 3, with 4 implicit stages,
5 explicit stages, and 2nd order accuracy.

[docstring: IMKG342a (src/solvers/imex_tableaus.jl, line 590)]
signature: struct IMKG342a <: IMEXARKAlgorithmName end

    IMKG342a

An IMEX ARK algorithm from [SVTG2019](@cite), Table 4, with 2 implicit stages,
4 explicit stages, and 3rd order accuracy.

[docstring: IMKG343a (src/solvers/imex_tableaus.jl, line 615)]
signature: struct IMKG343a <: IMEXARKAlgorithmName end

    IMKG343a

An IMEX ARK algorithm from [SVTG2019](@cite), Table 4, with 3 implicit stages,
4 explicit stages, and 3rd order accuracy.


### SSP-IMEX family
[docstring: SSP222 (src/solvers/imex_tableaus.jl, line 670)]
signature: struct SSP222 <: IMEXSSPRKAlgorithmName end

    SSP222

An IMEX SSPRK algorithm from [PR2005](@cite), with 2 implicit stages, 2 explicit
stages, and 2nd order accuracy. Also called *SSP2(222)* in [GGHRUW2018](@cite).

[docstring: SSP322 (src/solvers/imex_tableaus.jl, line 693)]
signature: struct SSP322 <: IMEXSSPRKAlgorithmName end

    SSP322

An IMEX SSPRK algorithm from [PR2005](@cite), with 3 implicit stages, 2 explicit
stages, and 2nd order accuracy.

[docstring: SSP332 (src/solvers/imex_tableaus.jl, line 717)]
signature: struct SSP332 <: IMEXSSPRKAlgorithmName end

    SSP332

An IMEX SSPRK algorithm from [PR2005](@cite), with 3 implicit stages, 3 explicit
stages, and 2nd order accuracy. Also called *SSP2(332)a* in [GGHRUW2018](@cite).

[code block removed]
[docstring: SSP433 (src/solvers/imex_tableaus.jl, line 772)]
signature: struct SSP433 <: IMEXSSPRKAlgorithmName end

    SSP433

An IMEX SSPRK algorithm from [PR2005](@cite), with 4 implicit stages, 3 explicit
stages, and 3rd order accuracy. Also called *SSP3(433)* in [GGHRUW2018](@cite).


### Other ARK methods
[docstring: DBM453 (src/solvers/imex_tableaus.jl, line 805)]
signature: struct DBM453 <: IMEXARKAlgorithmName end

    DBM453

An IMEX ARK algorithm from [VSRUW2019](@cite), Appendix A, with 4 implicit
stages, 5 explicit stages, and 3rd order accuracy.

[docstring: HOMMEM1 (src/solvers/imex_tableaus.jl, line 843)]
signature: struct HOMMEM1 <: IMEXARKAlgorithmName end

    HOMMEM1

An IMEX ARK algorithm from [GTBBS2020](@cite), section 4.1, with 5 implicit
stages, 6 explicit stages, and 2nd order accuracy.

[code block removed]
[docstring: ARK437L2SA1 (src/solvers/imex_tableaus.jl, line 904)]
signature: struct ARK437L2SA1 <: IMEXARKAlgorithmName end

    ARK437L2SA1

An IMEX ARK algorithm from [KC2019](@cite), Table 8, with 6 implicit stages, 7
explicit stages, and 4th order accuracy. Written as *ARK4(3)7L[2]SA₁* in the
paper.

[docstring: ARK548L2SA2 (src/solvers/imex_tableaus.jl, line 991)]
signature: struct ARK548L2SA2 <: IMEXARKAlgorithmName end

    ARK548L2SA2

An IMEX ARK algorithm from [KC2019](@cite), Table 8, with 7 implicit stages, 8
explicit stages, and 5th order accuracy. Written as *ARK5(4)8L[2]SA₂* in the
paper.


## Explicit Algorithms

Explicit Runge-Kutta methods for non-stiff problems.

[docstring: ExplicitTableau (src/solvers/explicit_tableaus.jl, line 22)]
signature: struct ExplicitTableau{A <: SPCO, B <: SPCO, C <: SPCO}

    ExplicitTableau(; a, [b], [c])

An explicit Butcher tableau. Usually constructed indirectly via an algorithm
name such as [`SSP33ShuOsher`](@ref).

# Keyword Arguments
- `a`: Butcher matrix (strictly lower triangular, required)
- `b`: weights (default: last row of `a`, i.e., first same as last, FSAL)
- `c`: abscissae (default: row sums of `a`)

# Fields
- `a`: Butcher matrix (size `s×s`).
- `b`: weight vector (length `s`).
- `c`: abscissa vector (length `s`).

[docstring: ExplicitAlgorithm (src/solvers/explicit_tableaus.jl, line 58)]
signature: ExplicitAlgorithm(tableau::ExplicitTableau, constraint = Unconstrained()) =

    ExplicitAlgorithm(name, [constraint])
    ExplicitAlgorithm(tableau, [constraint])

An explicit Runge-Kutta algorithm. Shorthand for an [`IMEXAlgorithm`](@ref)
with identical explicit/implicit tableaux and no Newton solver.

# Arguments
- `name`: an algorithm name such as `SSP33ShuOsher()` or `RK4()`
- `constraint`: [`Unconstrained`](@ref) (default) or [`SSP`](@ref)

# Example
```julia
alg = ExplicitAlgorithm(SSP33ShuOsher())
```

[docstring: SSP22Heuns (src/solvers/explicit_tableaus.jl, line 90)]
signature: struct SSP22Heuns <: SSPRKAlgorithmName end

    SSP22Heuns

An SSPRK algorithm from [SO1988](@cite), with 2 stages and 2nd order accuracy.
Also called Heun's method ([Heun1900](@cite)).

[docstring: SSP33ShuOsher (src/solvers/explicit_tableaus.jl, line 103)]
signature: struct SSP33ShuOsher <: SSPRKAlgorithmName end

    SSP33ShuOsher

An SSPRK algorithm from [SO1988](@cite), with 3 stages and 3rd order accuracy.

[docstring: RK4 (src/solvers/explicit_tableaus.jl, line 121)]
signature: struct RK4 <: ERKAlgorithmName end

    RK4

The RK4 algorithm from [SM2003](@cite), a Runge-Kutta method with
4 stages and 4th order accuracy.


## Low-Storage Runge-Kutta

Memory-efficient explicit methods using only two state-sized arrays.
Require an [`IncrementingODEFunction`](@ref). See the
[LSRK formulation](../algorithm_formulations/lsrk.md).

[docstring: LowStorageRungeKutta2N (src/solvers/lsrk.jl, line 15)]
signature: abstract type LowStorageRungeKutta2N <: TimeSteppingAlgorithm end

    LowStorageRungeKutta2N <: TimeSteppingAlgorithm

Low-storage Runge-Kutta methods that need only **two** state-sized arrays
(the ``2N`` family). The ODE function must support the incrementing call form
`f(du, u, p, t, α, β)` (see [`IncrementingODEFunction`](@ref)).

# Implementations
- [`LSRKEulerMethod`](@ref) — forward Euler (1 stage, order 1; for debugging)
- [`LSRK54CarpenterKennedy`](@ref) — 5 stages, order 4
- [`LSRK144NiegemannDiehlBusch`](@ref) — 14 stages, order 4 (wide stability region)

[docstring: LSRK54CarpenterKennedy (src/solvers/lsrk.jl, line 115)]
signature: struct LSRK54CarpenterKennedy <: LowStorageRungeKutta2N end

    LSRK54CarpenterKennedy()

The 4th-order, 5-stage [`LowStorageRungeKutta2N`](@ref) scheme from Solution
3 of [CK1994](@cite).

[docstring: LSRK144NiegemannDiehlBusch (src/solvers/lsrk.jl, line 151)]
signature: struct LSRK144NiegemannDiehlBusch <: LowStorageRungeKutta2N end

    LSRK144NiegemannDiehlBusch()

The 4th-order, 14-stage [`LowStorageRungeKutta2N`](@ref) scheme of
[NDB2012](@cite) with optimized stability region.

[docstring: LSRKEulerMethod (src/solvers/lsrk.jl, line 216)]
signature: struct LSRKEulerMethod <: LowStorageRungeKutta2N end

    LSRKEulerMethod()

An implementation of explicit Euler method using [`LowStorageRungeKutta2N`](@ref) infrastructure.
This is mainly for debugging.


## Multirate Methods

For problems with separated fast and slow timescales, using a
[`SplitODEProblem`](@ref). See the
[multirate formulation](../algorithm_formulations/mrrk.md).

[docstring: Multirate (src/solvers/multirate.jl, line 31)]
signature: struct Multirate{F, S} <: TimeSteppingAlgorithm

    Multirate(fast, slow)

A multirate Runge-Kutta scheme that pairs a slow (outer) algorithm with a
fast (inner) algorithm. The problem must be a [`SplitODEProblem`](@ref) where
`f1` is the fast tendency and `f2` is the slow tendency.

# Arguments
- `fast`: inner algorithm (e.g. `LSRK54CarpenterKennedy()`)
- `slow`: outer algorithm — must be one of:
  - [`LowStorageRungeKutta2N`](@ref)
  - [`MultirateInfinitesimalStep`](@ref)
  - [`WickerSkamarockRungeKutta`](@ref)

Pass `fast_dt` as a keyword argument to [`init`](@ref) or [`solve`](@ref)
to set the inner timestep.

# Example
```julia
using ClimaTimeSteppers
import ClimaTimeSteppers as CTS

prob = CTS.SplitODEProblem(f_fast, f_slow, u0, tspan, p)
alg  = Multirate(LSRK54CarpenterKennedy(), MIS3C())
sol  = CTS.solve(prob, alg; dt = 0.1, fast_dt = 0.01)
```


### Multirate Infinitesimal Step (MIS)
[docstring: MultirateInfinitesimalStep (src/solvers/mis.jl, line 17)]
signature: abstract type MultirateInfinitesimalStep <: TimeSteppingAlgorithm end

    MultirateInfinitesimalStep

Multirate Infinitesimal Step (MIS) methods of [WKG2009](@cite) and [KW2014](@cite).

The available implementations are:

 - [`MIS2`](@ref)
 - [`MIS3C`](@ref)
 - [`MIS4`](@ref)
 - [`MIS4a`](@ref)
 - [`TVDMISA`](@ref)
 - [`TVDMISB`](@ref)

[docstring: MIS2 (src/solvers/mis.jl, line 168)]
signature: struct MIS2 <: MultirateInfinitesimalStep end

    MIS2()

The MIS2 Multirate Infinitesimal Step (MIS) method of [KW2014](@cite).

[docstring: MIS3C (src/solvers/mis.jl, line 193)]
signature: struct MIS3C <: MultirateInfinitesimalStep end

    MIS3C()

The MIS3C Multirate Infinitesimal Step (MIS) method of [KW2014](@cite).

[docstring: MIS4 (src/solvers/mis.jl, line 218)]
signature: struct MIS4 <: MultirateInfinitesimalStep end

    MIS4()

The MIS4 Multirate Infinitesimal Step (MIS) method of [KW2014](@cite).

[docstring: MIS4a (src/solvers/mis.jl, line 246)]
signature: struct MIS4a <: MultirateInfinitesimalStep end

    MIS4a()

The MIS4a Multirate Infinitesimal Step (MIS) method of [KW2014](@cite).

[docstring: TVDMISA (src/solvers/mis.jl, line 277)]
signature: struct TVDMISA <: MultirateInfinitesimalStep end

    TVDMISA()

The TVDMISA Total Variation Diminishing (TVD) Multirate Infinitesimal Step (MIS)
method of [KW2014](@cite).

[docstring: TVDMISB (src/solvers/mis.jl, line 303)]
signature: struct TVDMISB <: MultirateInfinitesimalStep end

    TVDMISB()

The TVDMISB Total Variation Diminishing (TVD) Multirate Infinitesimal Step (MIS)
method of [KW2014](@cite).


### Wicker-Skamarock
[docstring: WickerSkamarockRungeKutta (src/solvers/wickerskamarock.jl, line 15)]
signature: abstract type WickerSkamarockRungeKutta <: TimeSteppingAlgorithm end

    WickerSkamarockRungeKutta <: TimeSteppingAlgorithm

Class of multirate algorithms developed in [WS1998](@cite) and [WS2002](@cite),
which can be used as slow methods in [`Multirate`](@ref).

These require two additional copies of the state vector ``u``.

Available implementations are:
- [`WSRK2`](@ref)
- [`WSRK3`](@ref)

[docstring: WSRK2 (src/solvers/wickerskamarock.jl, line 98)]
signature: struct WSRK2 <: WickerSkamarockRungeKutta end

    WSRK2()

The 2 stage, 2nd order RK2 scheme of [WS1998](@cite).

[docstring: WSRK3 (src/solvers/wickerskamarock.jl, line 106)]
signature: struct WSRK3 <: WickerSkamarockRungeKutta end

    WSRK3()

The 3 stage, 2nd order (3rd order for linear problems) RK3 scheme of [WS2002](@cite).


## Rosenbrock Methods

Linearly implicit methods that replace Newton iterations with a single
linear solve per stage. See the
[Rosenbrock formulation](../algorithm_formulations/rosenbrock.md).

[docstring: RosenbrockTableau (src/solvers/rosenbrock.jl, line 29)]
signature: struct RosenbrockTableau{N, SM <: SMatrix{N, N}, SM1 <: SMatrix{N, 1}}

    RosenbrockTableau{N}

Tableau for an `N`-stage Rosenbrock method. Stores the transformed coefficients
``A = α Γ^{-1}``, ``C = \\mathrm{diag}(Γ^{-1}) - Γ^{-1}``, and
``m = b Γ^{-1}`` used in the actual computation, along with the original
``α`` and ``Γ``.

See the [Rosenbrock algorithm formulation](@ref rosenbrock-methods) for details.

!!! note
    The diagonal of `Γ` must be constant (all `Γ[i, i]` equal): the stepper uses
    a single `dtγ = dt * Γ[1, 1]` for every stage. The constructor asserts this.

# Fields
- `A`: transformed coefficient matrix ``A = α Γ^{-1}``.
- `α`: original time-dependent coefficient matrix.
- `C`: stepping matrix ``C = \\mathrm{diag}(Γ^{-1}) - Γ^{-1}``.
- `Γ`: substage contribution matrix.
- `m`: weight vector ``m = b Γ^{-1}``, used to compute the increments `k`.

[docstring: RosenbrockAlgorithm (src/solvers/rosenbrock.jl, line 75)]
signature: struct RosenbrockAlgorithm{T <: RosenbrockTableau} <:

    RosenbrockAlgorithm(name::RosenbrockAlgorithmName)
    RosenbrockAlgorithm(tableau::RosenbrockTableau)

A Rosenbrock-type ODE algorithm. The implicit system at each stage is a single
linear solve (no Newton iteration), making Rosenbrock methods cheaper per step
than fully implicit IMEX methods when updating the Jacobian is inexpensive.

The preferred constructor takes an algorithm name (e.g. [`SSPKnoth`](@ref)); a
raw [`RosenbrockTableau`](@ref) may also be passed.

# Example
```julia
alg = RosenbrockAlgorithm(SSPKnoth())
```

[docstring: SSPKnoth (src/solvers/rosenbrock.jl, line 277)]
signature: struct SSPKnoth <: RosenbrockAlgorithmName end

    SSPKnoth

A 3-stage, 2nd-order Rosenbrock method developed by Oswald Knoth.

Use with [`RosenbrockAlgorithm`](@ref):
```julia
import ClimaTimeSteppers as CTS
alg = CTS.RosenbrockAlgorithm(CTS.tableau(SSPKnoth()))
```


## Benchmarking

[docstring: benchmark_step (ext/ClimaTimeSteppersBenchmarkToolsExt.jl, line 42)]
signature: function CTS.benchmark_step(

    benchmark_step(integrator, [device]; kwargs...)

Benchmarks one step of a `TimeStepperIntegrator` on a specific `ClimaComms`
device, along with all user-specified functions that are called during the step,
and prints a table that summarizes the measurements. Allocation and timing data
for user-specified functions is rescaled by the number of times they are called
during the step, so that the total costs of different functions can be compared.

Available keyword arguments are
 - `with_cu_prof`: `:profile` or `:bprofile`, to use either `CUDA.@profile` or
   `CUDA.@bprofile` when running on a `CUDADevice`
 - `trace`: boolean flag passed to `CUDA.@profile` (see docs for `CUDA.jl`)
 - `crop`: boolean indicating whether the table printed by `CUDA.@profile`
   should be cropped
 - `hcrop`: number of horizontal characters to include in the cropped table when
   `crop` is `true`
