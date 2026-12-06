# Docstrings from src/integrators.jl (Julia; signature line and docstring only, code bodies not shown)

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

[docstring: SavedValues (src/integrators.jl, line 125)]
signature: struct SavedValues{tType, savevalType}

    SavedValues{tType, savevalType}

Internal container holding saved time points and corresponding values.
Used by the saving callback to accumulate solution data into
[`ODESolution`](@ref).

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

[docstring: @annotate (src/integrators.jl, line 350)]
signature: NVTX.@annotate function solve!(integrator::TimeStepperIntegrator)

    solve!(integrator)

Run the integrator to completion (until `tstops` is empty or `stepstop` is reached).

# Returns
- the [`ODESolution`](@ref) stored in `integrator.sol`

See also [`init`](@ref), [`solve`](@ref), [`step!`](@ref).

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

[docstring: get_dt (src/integrators.jl, line 458)]
signature: get_dt(integrator::TimeStepperIntegrator)

    get_dt(integrator)

Return the base timestep `dt` (the value passed to [`init`](@ref)).

[docstring: set_dt! (src/integrators.jl, line 465)]
signature: function set_dt!(integrator::TimeStepperIntegrator, dt)

    set_dt!(integrator, dt)

Set the base timestep. `dt` must be positive.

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
