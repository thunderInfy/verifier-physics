# Docstrings from src/simulator/helper.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: HelperSimulator (src/simulator/helper.jl, line 16)]
signature: function HelperSimulator(

    HelperSimulator(model::M, T = Float64; state0 = setup_state(model), executor::E = Jutul.default_executor()) where {M, E}

Construct a helper simulator that can be used to compute the residuals and/or
accumulation terms for a given type T. Useful for coupling Jutul to other
solvers and types of automatic differentiation.

[docstring: model_residual (src/simulator/helper.jl, line 91)]
signature: function model_residual(sim::HelperSimulator{<:Any, <:Any, <:Any, T}, x, arg...; kwarg...) where {T}

    model_residual(sim::HelperSimulator, x, y = missing; kwarg...)

Out of place version of `model_residual!`

[docstring: model_residual! (src/simulator/helper.jl, line 108)]
signature: function model_residual!(

    model_residual!(r, sim, x, x0 = missing, dt = 1.0;
        forces = setup_forces(sim.model),
        include_accumulation = true,
        kwarg...
    )

Fill in the model residual into Vector r.

[docstring: model_accumulation! (src/simulator/helper.jl, line 244)]
signature: function model_accumulation!(

    model_accumulation!(acc, sim::HelperSimulator, x, dt = 1.0;
        forces = setup_forces(sim.model),
        update_secondary = true,
        kwarg...
    )

Compute the accumulation term into Vector acc.
