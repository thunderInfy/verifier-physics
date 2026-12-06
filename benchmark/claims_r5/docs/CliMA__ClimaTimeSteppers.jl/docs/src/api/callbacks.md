# Callbacks

```@meta
CurrentModule = ClimaTimeSteppers
```

Callbacks allow user code to run at specific points during time integration —
after every step, at fixed simulation-time intervals, or on a wall-clock
schedule. They are passed to [`init`](@ref) or [`solve`](@ref) via the
`callback` keyword argument.

## Core Types

[`DiscreteCallback`](@ref) is the primitive: a condition/action pair checked
after every integrator step. [`CallbackSet`](@ref) groups multiple callbacks.

[docstring: DiscreteCallback (src/ClimaTimeSteppers.jl, line 147)]
signature: struct DiscreteCallback{C, A, I, F}

    DiscreteCallback(condition, affect!; initialize, finalize)

A callback checked after each integrator step.

# Arguments
- `condition`: function `(u, t, integrator) -> Bool`
- `affect!`: function `(integrator) -> nothing`, called when `condition` returns `true`

# Keyword Arguments
- `initialize`: function `(cb, u, t, integrator)` called at integrator startup
- `finalize`: function `(cb, u, t, integrator)` called when [`solve!`](@ref) finishes

See also [`CallbackSet`](@ref), [`ClimaTimeSteppers.Callbacks`](@ref).

[docstring: CallbackSet (src/ClimaTimeSteppers.jl, line 167)]
signature: struct CallbackSet{DC <: Tuple}

    CallbackSet(callbacks...)

A collection of [`DiscreteCallback`](@ref)s applied after each step.
Accepts `nothing`, individual `DiscreteCallback`s, or nested `CallbackSet`s.


## Pre-Built Callbacks

```@meta
CurrentModule = ClimaTimeSteppers.Callbacks
```

The `ClimaTimeSteppers.Callbacks` module provides convenience constructors for
common triggering patterns. Import them with:

```julia
using ClimaTimeSteppers: Callbacks
using .Callbacks
```

[code block removed]
[docstring: EveryXWallTimeSeconds (src/Callbacks.jl, line 50)]
signature: function EveryXWallTimeSeconds(

    EveryXWallTimeSeconds(f!, Δwt, comm_ctx; atinit=false)

Trigger `f!(integrator)` every `Δwt` wall-clock seconds.

Timing is synchronized across all MPI ranks via `comm_ctx`
([ClimaComms context](https://clima.github.io/ClimaComms.jl/)).

# Arguments
- `f!`: callable `f!(integrator)` to execute
- `Δwt`: wall-clock interval in seconds
- `comm_ctx`: a `ClimaComms.AbstractCommsContext`

# Keyword Arguments
- `atinit`: if `true`, also trigger at initialization (default `false`)

[`Callbacks.initialize!`](@ref) and [`Callbacks.finalize!`](@ref) can be
extended for `typeof(f!)` to add setup/teardown behavior.

[docstring: EveryXSimulationTime (src/Callbacks.jl, line 101)]
signature: function EveryXSimulationTime(f!, Δt; atinit = false)

    EveryXSimulationTime(f!, Δt; atinit=false)

Trigger `f!(integrator)` every `Δt` simulation time units.

# Arguments
- `f!`: callable `f!(integrator)` to execute
- `Δt`: simulation time interval

# Keyword Arguments
- `atinit`: if `true`, also trigger at initialization (default `false`)

[`Callbacks.initialize!`](@ref) and [`Callbacks.finalize!`](@ref) can be
extended for `typeof(f!)` to add setup/teardown behavior.

[docstring: EveryXSimulationSteps (src/Callbacks.jl, line 149)]
signature: function EveryXSimulationSteps(f!, Δsteps; atinit = false)

    EveryXSimulationSteps(f!, Δsteps; atinit=false)

Trigger `f!(integrator)` every `Δsteps` simulation steps.

# Arguments
- `f!`: callable `f!(integrator)` to execute
- `Δsteps`: number of steps between triggers

# Keyword Arguments
- `atinit`: if `true`, also trigger at initialization (default `false`)

[`Callbacks.initialize!`](@ref) and [`Callbacks.finalize!`](@ref) can be
extended for `typeof(f!)` to add setup/teardown behavior.


## Extension Points

Define methods on `initialize!` and `finalize!` for your callback's `f!`
type to run setup/teardown code when the integrator starts and finishes.

[docstring: initialize! (src/Callbacks.jl, line 18)]
signature: function initialize!(f!, integrator) end

    Callbacks.initialize!(f!, integrator)

Called when the integrator starts. Extend this for your callback type `f!`
to perform setup (e.g. open files, record initial state). Default: no-op.

[docstring: finalize! (src/Callbacks.jl, line 26)]
signature: function finalize!(f!, integrator) end

    Callbacks.finalize!(f!, integrator)

Called when [`ClimaTimeSteppers.solve!`](@ref) completes. Extend this for your callback type `f!`
to perform teardown (e.g. close files, flush buffers). Default: no-op.
