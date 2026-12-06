# Docstrings from src/ad/gradients.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: solve_adjoint_sensitivities (src/ad/gradients.jl, line 34)]
signature: function solve_adjoint_sensitivities(

    solve_adjoint_sensitivities(model, states, reports_or_timesteps, G; extra_timing = false, state0 = setup_state(model), forces = setup_forces(model), raw_output = false, kwarg...)

Compute sensitivities of `model` parameter with name `target` for objective function `G`.

The objective function is at the moment assumed to be a sum over all states on the form:
`obj = Σₙ G(model, state, dt_n, n, forces_for_step_n)`

Solves the adjoint equations: For model equations F the gradient with respect to parameters p is
    ∇ₚG = Σₙ (∂Fₙ / ∂p)ᵀ λₙ where n ∈ [1, N].
Given Lagrange multipliers λₙ from the adjoint equations
    (∂Fₙ / ∂xₙ)ᵀ λₙ = - (∂J / ∂xₙ)ᵀ - (∂Fₙ₊₁ / ∂xₙ)ᵀ λₙ₊₁
where the last term is omitted for step n = N and G is the objective function.

Reports should contain one successful ministep per stored state. Missing
ministep states produce a warning by default; set `strict = true` to throw an
`ArgumentError` instead. For subdivided report steps, simulate with
`output_substates = true` and pass a `SimResult` to
the case overload, or explicitly expand states, timesteps and forces with
`expand_to_ministeps` before calling this method.

[docstring: setup_adjoint_storage (src/ad/gradients.jl, line 135)]
signature: function setup_adjoint_storage(

    setup_adjoint_storage(model; state0 = setup_state(model), parameters = setup_parameters(model))

Set up storage for use with `solve_adjoint_sensitivities!`.

[docstring: solve_adjoint_sensitivities! (src/ad/gradients.jl, line 322)]
signature: function solve_adjoint_sensitivities!(∇G, storage, states, state0, timesteps, G; forces, info_level = 0)

    solve_adjoint_sensitivities!(∇G, storage, states, state0, timesteps, G; forces)

Non-allocating version of `solve_adjoint_sensitivities`.

[docstring: solve_numerical_sensitivities (src/ad/gradients.jl, line 864)]
signature: function solve_numerical_sensitivities(

    solve_numerical_sensitivities(model, states, reports, G, target;
                                                forces = setup_forces(model),
                                                state0 = setup_state(model),
                                                parameters = setup_parameters(model),
                                                epsilon = 1e-8)

Compute sensitivities of `model` parameter with name `target` for objective function `G`.

This method uses numerical perturbation and is primarily intended for testing of `solve_adjoint_sensitivities`.

[docstring: optimization_step_info (src/ad/gradients.jl, line 1233)]
signature: function optimization_step_info(

    optimization_step_info(step::Int, time::Real, dt; kwarg...)

Optimization step information is normally not set up manually, but the output
from this function will be passed to objective functions as `step_info`. This
function is a `Dict` with the following fields:

# Fields
- `:time` - The time at the end of the step. To get time at the start of the
  step, use `step_info[:time] - step_info[:dt]`
- `:dt` - The time step size for this step.
- `:step` - The step number, starting at 1. Not that this is the report step,
  and multiple `step_info` entries could have the same step if substeps are
  used.
- `:Nstep` - The total number of steps in the simulation. 
- `:substep` - The substep number, starting at 1. This is used to indicate
  that multiple steps are taken within a single step.
- `:substep_global` - The global substep number, starting at 1 and will not
  reset between global steps.
- `:Nsubstep_global` - The total number of substeps in the simulation.
- `:total_time` - The total time of the simulation (i.e. time at the final
  step and substep)
