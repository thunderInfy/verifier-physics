# Docstrings from src/Callbacks.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: module (src/Callbacks.jl, line 7)]
signature: module Callbacks

    ClimaTimeSteppers.Callbacks

Pre-built [`DiscreteCallback`](@ref) constructors for common triggering
patterns: wall-clock time, simulation time, and step count.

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
