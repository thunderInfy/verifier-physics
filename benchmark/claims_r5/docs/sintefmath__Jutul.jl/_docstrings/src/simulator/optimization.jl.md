# Docstrings from src/simulator/optimization.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: setup_parameter_optimization (src/simulator/optimization.jl, line 43)]
signature: function setup_parameter_optimization(model, state0, param, dt, forces, G, arg...; kwarg...)

    setup_parameter_optimization(model, state0, param, dt, forces, G, opt_cfg = optimization_config(model, param);
        grad_type = :adjoint,
        config = nothing,
        print = 1,
        copy_case = true,
        param_obj = false,
        strict = false,
        kwarg...
    )

Set up function handles for optimizing the case defined by the inputs to
`simulate` together with a per-timestep objective function `G`. The objective
function should fit the format described in [`AbstractGlobalObjective`](@ref) or
[`AbstractSumObjective`](@ref).

Generally calling either of the functions will mutate the data Dict. The options are:

- `F_o(x)`: evaluate objective
- `dF_o(dFdx, x)`: evaluate gradient of objective, mutating `dFdx` (may trigger evaluation of `F_o`)
- `F_and_dF(F, dFdx, x)`: evaluate `F` and/or `dF`. If `nothing` is passed for
  an entry, the corresponding entry is skipped.

Missing forward ministep states warn by default; set `strict = true` to reject
these inputs when evaluating an adjoint gradient.
