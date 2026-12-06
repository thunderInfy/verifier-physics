# Docstrings from src/DictOptimization/types.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: min (src/DictOptimization/types.jl, line 30)]
signature: min::Float64

Lower bound - for specific variable

[docstring: max (src/DictOptimization/types.jl, line 32)]
signature: max::Float64

Upper bound - for specific variable

[docstring: min_group (src/DictOptimization/types.jl, line 34)]
signature: min_group::Float64

Upper bound - for group of variables the variable belongs to

[docstring: max_group (src/DictOptimization/types.jl, line 36)]
signature: max_group::Float64

Lower bound - for group of variables the variable belongs to

[docstring: parameters (src/DictOptimization/types.jl, line 53)]
signature: parameters

Initial value of parameters for optimization

[docstring: parameters_optimized (src/DictOptimization/types.jl, line 55)]
signature: parameters_optimized

Optimized parameters after running `optimize!`

[docstring: parameter_targets (src/DictOptimization/types.jl, line 57)]
signature: parameter_targets

A dictionary containing the optimization parameters and their targets. The keys are vectors of strings/symbols representing the parameter names, and the values are tuples with the initial value, lower bound, and upper bound.

[docstring: DictParameters (src/DictOptimization/types.jl, line 101)]
signature: function DictParameters(

    DictParameters(parameters)
    DictParameters(parameters::AbstractDict, setup_function = missing;
            strict = true,
            verbose = true,
            active_type = Float64
        )

Set up a `DictParameters` object for optimization. Optionally, the setup
function that takes an instance with the same keys as `parameters` together with
a `step_info` dictionary can be provided. The setup function should return a
`JutulCase` set up from the parameters in the Dict. To be precise:

```julia
setup_function(parameters::AbstractDict, step_info = missing)::JutulCase
```

This exposes the parameters in the Dict to the optimization framework and makes
it possible to free parameters for optimization and set bounds on them using
[`free_optimization_parameter!`](@ref). The `setup_function` is used to build
the case for each evaluation of the objective function during optimization.

# Optional keyword arguments:
- `strict`: If true, the optimization will throw an error if any of the
    parameters are not set with at least one of the upper or lower bounds.
- `verbose`: If true, the optimization will print information about the
    optimization process.
- `active_type`: The type of the parameters that are considered active in
    the optimization. Defaults to `Float64`. This is used to determine which
    parameters are active and should be optimized. This means that all entries
    (and entries in nested dictionaries) of the `parameters` dictionary must
    be of this type or an array with this type as element type.

[docstring: JutulOptimizationProblem (src/DictOptimization/types.jl, line 168)]
signature: struct JutulOptimizationProblem

    JutulOptimizationProblem(dopt, objective, setup_fn = dopt.setup_function; kwargs...)

Set `clear_linear_solvers = true` to clear each solver's workspace after its
forward or adjoint solve. The default is `false`.

[docstring: evaluate (src/DictOptimization/types.jl, line 302)]
signature: function evaluate(

    obj, dobj_dx = evaluate(opt)
    obj, dobj_dx = evaluate(opt, x)

Evaluate the objective function and its gradient for a
`JutulOptimizationProblem` `opt` at a given point `x`. If `x` is not provided,
the initial guess `opt.x0` is used. The function returns the objective value and
its gradient with respect to the optimization parameters. If `x` is a `Dict`, it
will be vectorized before evaluation and the return gradient will be a `Dict`
with the same structure as `x`.

# Keyword arguments
- `gradient = true`: Compute the gradient. If false, only the objective value is
  computed (but the function still produces two outputs, `obj` and a `missing`
  instance).
- `extra_timing = false`: If true, additional timing information is printed during the
  evaluation of the objective function and its gradient.
- `dict_out`: Can be used to override the behavior of the return gradient (see
  above). If true, the gradient is returned as a `Dict` with the same structure
  as `x`, otherwise it will be a vector.

[docstring: finite_difference_gradient_entry (src/DictOptimization/types.jl, line 345)]
signature: function finite_difference_gradient_entry(I::JutulOptimizationProblem, x = I.x0; lumping = missing, index = 1, eps = 1.0e-6)

    dg = finite_difference_gradient_entry(I, x; index = 1)
    dg = finite_difference_gradient_entry(I::JutulOptimizationProblem, x = I.x0; index = 1, eps = 1e-6)

Take a finite difference approximation of the gradient of the objective function
at the given index in the optimization parameters. This is useful for testing
and verifying the correctness of the gradient computed by the adjoint method.
