# Docstrings from src/simulator/types.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: Simulator (src/simulator/types.jl, line 26)]
signature: function Simulator(model; extra_timing = false, executor = default_executor(), kwarg...)

    Simulator(model; <kwarg>)

Set up a simulator object for a `model` that can be used by [`simulate!`](@ref).
To avoid manually instantiating the simulator, the non-mutating
[`simulate`](@ref) interface can be used instead.

[docstring: evaluation_state (src/simulator/types.jl, line 55)]
signature: function evaluation_state(s::JutulSimulator)

    state = evaluation_state(s::JutulSimulator)

Get the state from a simulator for use during equation assembly.

[docstring: evaluation_state0 (src/simulator/types.jl, line 65)]
signature: function evaluation_state0(s::JutulSimulator)

    state = evaluation_state(s::JutulSimulator)

Get the state at the previous step from a simulator for use during equation assembly.

[docstring: JutulConfig (src/simulator/types.jl, line 130)]
signature: function JutulConfig(name = nothing)

JutulConfig(name = nothing)

A configuration object that acts like a `Dict{Symbol,Any}` but contains
additional data to limit the valid keys and values to those added by [`add_option!`](@ref)
