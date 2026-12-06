# Docstrings from src/simulator/simulator.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: prepare_step_storage (src/simulator/simulator.jl, line 70)]
signature: function prepare_step_storage(storage, model, ::Missing)

    prepare_step_storage(storage, model, ::Missing)

Initialize storage for prepare_step_handler.

[docstring: simulate (src/simulator/simulator.jl, line 129)]
signature: function simulate(state0, model::JutulModel, timesteps::JUTUL_TSTEP_VECTOR_TYPE; parameters = setup_parameters(model), kwarg...)

    simulate(state0, model, timesteps, parameters = setup_parameters(model))
    simulate(state0, model, timesteps, info_level = 3)
    simulate(state0, model, timesteps; <keyword arguments>)


Simulate a set of `timesteps` with `model` for the given initial `state0` and optionally specific parameters.
Additional keyword arguments are passed onto [`simulator_config`](@ref) and [`simulate!`](@ref). This interface is
primarily for convenience, as all storage for the simulator is allocated upon use and discared upon return. If you
want to perform multiple simulations with the same model it is advised to instead instantiate [`Simulator`](@ref) 
and combine it with [`simulate!`](@ref).

# Arguments
- `state0::Dict`: initial state, typically created using [`setup_state`](@ref) for the `model` in use.
- `model::JutulModel`: model that describes the discretized system to solve, for example [`SimulationModel`](@ref) or [`MultiModel`](@ref).
- `timesteps`: Vector of desired report steps. The simulator will perform time
   integration until `sum(timesteps)`. You can also provide a single step in
   place of a vector. is reached, providing outputs at the end of each report
   step. If a `Inf` value is provided as any of the time-steps, the simulator
   will either perform an infinite step (if no max_timestep is provided) or the
   simulator will perform timestepping forever until the termination criterion
   is met. If you pass `Inf` and no termination criterion is provided, the
   simulator will error.
- `parameters=setup_parameters(model)`: Optional overrides the default
  parameters for the model.
- `forces=nothing`: Either `nothing` (for no forces), a single set of forces
  from `setup_forces(model)` or a `Vector` of such forces with equal length to
  `timesteps`.
- `restart=nothing`: If an integer is provided, the simulation will attempt to
  restart from that step. Requires that `output_path` is provided here or in the
  `config`.
- `config=simulator_config(model)`: Configuration object that holds many fine
  grained settings for output, linear solver, time-steps, outputs etc.

Additional arguments are passed onto [`simulator_config`](@ref).

See also [`simulate!`](@ref), [`Simulator`](@ref), [`SimulationModel`](@ref), [`simulator_config`](@ref).

[docstring: simulate (src/simulator/simulator.jl, line 150)]
signature: function simulate(state0, sim::JutulSimulator, timesteps::JUTUL_TSTEP_VECTOR_TYPE; parameters = nothing, kwarg...)

    simulate(state0, sim::JutulSimulator, timesteps; parameters = nothing, kwarg...)

Simulate a set of `timesteps` with `simulator` for the given initial `state0` and optionally specific parameters.

[docstring: simulate! (src/simulator/simulator.jl, line 179)]
signature: function simulate!(

    simulate!(sim::JutulSimulator, timesteps;
        forces = nothing,
        config = nothing,
        initialize = true,
        restart = nothing,
        state0 = nothing,
        parameters = nothing,
        states = Vector{JUTUL_OUTPUT_TYPE}(),
        reports = [],
        kwarg...
    )

Non-allocating (or perhaps less allocating) version of [`simulate!`](@ref).

# Arguments
- `initialize=true`: Perform internal updates as if this is the first time
- `states`, `reports`: Pre-allocated output containers. Defaults are fresh empty
  vectors. Supply your own to retain partial output when `simulate!` throws
  mid-loop (e.g. from a `post_ministep_hook`).

See also [`simulate`](@ref) for additional supported input arguments.

[docstring: solve_timestep! (src/simulator/simulator.jl, line 313)]
signature: function solve_timestep!(

    solve_timestep!(sim, dT, forces, max_its, config; <keyword arguments>)

Internal function for solving a single time-step with fixed driving forces.

# Arguments
- `sim`: `Simulator` instance.
- `dT`: time-step to be solved
- `forces`: Driving forces for the time-step
- `max_its`: Maximum number of steps/Newton iterations.
- `config`: Configuration for solver (typically output from `simulator_config`).

Note: This function is exported for fine-grained simulation workflows. The general [`simulate`](@ref) interface is
both easier to use and performs additional validation.

[docstring: extra_debug_output! (src/simulator/simulator.jl, line 842)]
signature: function extra_debug_output!(report, storage, model, config, iteration, dt)

    extra_debug_output!(report, storage, model, config, iteration, dt)

Add extra debug output to report during a nonlinear iteration.
