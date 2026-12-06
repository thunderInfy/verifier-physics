# Docstrings from src/DictOptimization/interface.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: optimize (src/DictOptimization/interface.jl, line 105)]
signature: function optimize(

    optimized_dict = optimize(dopt, objective)
    optimize(dopt::DictParameters, objective, setup_fn = dopt.setup_function;
        grad_tol = 1e-6,
        obj_change_tol = 1e-6,
        max_it = 25,
        opt_fun = missing,
        maximize = false,
        simulator = missing,
        config = missing,
        solution_history = false,
        backend_arg = (
            use_sparsity = false,
            di_sparse = true,
            single_step_sparsity = false,
            do_prep = true,
        ),
        kwarg...
    )

Optimize parameters defined in a [`DictParameters`](@ref) object using the
provided objective function. At least one variable has to be declared to be free
using `free_optimization_parameter!` prior to calling the optimizer.

# Arguments
- `dopt::DictParameters`: Container with parameters to optimize
- `objective`: The objective function to minimize (or maximize)
- `setup_fn`: Function to set up the optimization problem. Defaults to `dopt.setup_function`

# Keyword Arguments
- `grad_tol`: Gradient tolerance for stopping criterion
- `obj_change_tol`: Objective function change tolerance for stopping criterion
- `max_it`: Maximum number of iterations
- `optimizer`: Symbol defining the optimization algorithm to use. Available
  options are `:lbfgs` (default), `:lbfgsb_qp` and `:lbfgsb` (requires LBFGSB.jl
  to be imported)
- `opt_fun`: Optional custom optimization function. If missing, L-BFGS will be
  used. Takes in a NamedTuple containing fields `f`, `g`, `x0`, `min`, `max`.
  Here, `f(x)` returns the objective function value at `x`, `g(dFdx, x)` fills
  `dFdx` with the gradient at `x`, `x0` is the initial guess, and `min` and
  `max` are the lower and upper bounds, respectively. The functions `u =
  F.scale(x)` and `x = F.descale(u)` can be used to convert between scaled and
  unscaled variables. Nominally, the initial values are scaled to the unit cube
  and the solution must thus be unscaled before usage. Gradients and internal
  scaling/descaling is automatically handled.
- `maximize`: Set to `true` to maximize the objective instead of minimizing
- `gradient_scaling`: If `true`, internally scales the objective gradient
  according to the initial 2-norm of the gradient. If a `Float64` value is
  provided, that value is used as a global scaling factor for the gradient. The
  internal gradient and objective value is divided by the chosen scaling.
- `simulator`: Optional simulator object used in forward simulations
- `config`: Optional configuration for the setup
- `clear_linear_solvers`: Clear the linear solve workspaces after the forward
  and adjoint solves. This can save memory at the cost of the preconditioners
  being reallocated before each solve.
- `solution_history`: If `true`, stores all intermediate solutions
- `deps`: One of `:case`, `:parameters`, `:parameters_and_state0`. Defines the
  dependencies for the adjoint computation. See notes for more details.
- `backend_arg`: Options for the autodiff backend:
  - `use_sparsity`: Enable sparsity detection for the objective function
  - `di_sparse`: Use sparse differentiation
  - `single_step_sparsity`: Enable single step sparsity detection (if sparsity
    does not change during timesteps). This means that the solver will assume
    that the sparsity pattern will be determined entirely by the first and last
    steps of the simulation. Alternatively, this can be set to `:unique_forces`
    to use the sparsity pattern determined by all unique force terms in the
    solve, `:firstlast` to only use the first and last time steps or `:allsteps`
    to use all time steps (the latter is equivalent to setting `use_sparsity` to
    `true`).
  - `do_prep`: Perform preparation step
  - `output_path`: If provided, the optimization results will be stored in the
    given path as a JLD2 file named `final.jld2`, with intermediate steps being
    stored as `step_1.jld2`, `step_2.jld2`, etc if `solution_history` is enabled.
  - `randomized_start`: If `true`, the initial guess will be randomized within
    the provided limits instead of using the initial values in
    `dopt.parameters`.

# Returns
The optimized parameters as a dictionary.

# Notes
- The function stores the optimization history and optimized parameters in the
  input `dopt` object.
- If `solution_history` is `true` or :x, intermediate solutions are stored in
  `dopt.history.solutions`. If it is set to `:full`, the full states are also
  copied and stored for each iteration. This can use a lot of memory for large
  simulations.
- The default optimization algorithm is L-BFGS with box constraints.

## Type of dependencies in `deps`
The `deps` argument is used to set the type of dependency the `case` setup
function has on the active optimization parameters. The default, `:case`, is
fully general and allows dependencies on everything contained within the `case`
instance. This can be slow, however, as the setup function must be called for
every time-step. If you know that the model instance and forces are independent
of the active parameters, you can use `deps = :parameters_and_state0`. If there
is no dependence on `state0`, you can set `deps = :parameters`. This can
substantially speed up the optimization process, but as there is no programmatic
verification that this assumption is true, it should be used with care.

This interface is dependent on the model supporting use of
`vectorize_variables!` and `devectorize_variables!` for `state0/parameters`,
which should be the case for most Jutul models.

[docstring: parameters_gradient (src/DictOptimization/interface.jl, line 376)]
signature: function parameters_gradient(

    parameters_gradient(dopt::DictParameters, objective, setup_fn = dopt.setup_function)
    f, dfdx = parameters_gradient(dopt, objective)

Compute the gradient of the objective function with respect to the parameters
defined in the `DictParameters` object. This function will return the gradient
as a dictionary with the same structure as the input parameters, where each
entry is a vector of gradients for each parameter. Only gradients with respect
to free parameters will be computed.

Setting the `output_cache` argument to `true` will also return a `cache` object
that can be passed to subsequent calls as `cache` to reuse setup and memory:
```julia
f, dfdx, cache = parameters_gradient(dopt, objective)
# ... Mutate parameters in dopt ...
f, dfdx = parameters_gradient(dopt, objective, cache = cache)
```

[docstring: optimization_problem (src/DictOptimization/interface.jl, line 444)]
signature: function optimization_problem(dopt::DictParameters, objective, setup_fn = dopt.setup_function; kwarg...)

    opt = optimization_problem(dopt::DictParameters, objective)
    opt = optimization_problem(dopt, objective, setup_fn = dopt.setup_function; kwarg...)

Set up a standalone optimization problem from a [`DictParameters`](@ref)
instance and an objective function that can be used to efficiently evaluate
objectives and gradients for use in external optimization routines (or
debugging/testing).

# Keyword arguments
See [`optimize`] for more details on possible keyword arguments.

Once set up, the optimization problem can be used to evaluate using the following interface:
```julia
opt = optimization_problem(dopt, objective)
# Evaluate objective and gradient at x
# Note that x can be either a vector of optimization parameters
# or a parameter Dict. The output will be on the same format
# (Vector output for Vector input and Dict output for Dict input)
f, g = opt(x)
# Evaluate objective only
f, _ = opt(x; gradient = false)
f = first(opt(x; gradient = false))
```

# Notes
This is structure used internally by the `optimize` function and takes care to
avoid redundant memory allocations and setup. This is *highly* advantageous for
multiple evaluations of the objective and gradient.

[docstring: freeze_optimization_parameter! (src/DictOptimization/interface.jl, line 458)]
signature: function freeze_optimization_parameter!(dopt::DictParameters, parameter_name, val = missing)

    freeze_optimization_parameter!(dopt, "parameter_name")
    freeze_optimization_parameter!(dopt, ["dict_name", "parameter_name"])
    freeze_optimization_parameter!(dopt::DictParameters, parameter_name, val = missing)

Freeze an optimization parameter in the `DictParameters` object. This will
remove the parameter from the optimization targets and set its value to `val` if
provided. Any limits/lumping/scaling settings for this parameter will be
removed.

[docstring: free_optimization_parameter! (src/DictOptimization/interface.jl, line 525)]
signature: function free_optimization_parameter!(

    free_optimization_parameter!(dopt, "parameter_name", rel_min = 0.01, rel_max = 100.0)
    free_optimization_parameter!(dopt, ["dict_name", "parameter_name"], abs_min = -8.0, abs_max = 7.0)

Free an existing parameter for optimization in the `DictParameters` object. This
will allow the parameter to be optimized through a call to [`optimize`](@ref).

# Nesting structures
If your `DictParameters` has a nesting structure, you can use a vector of
strings or symbols to specify the parameter name, e.g. `["dict_name",
"parameter_name"]` to access the parameter located at
`["dict_name"]["parameter_name"]`.

# Setting limits
The limits can be set using the following keyword arguments:
- `abs_min`: Absolute minimum value for the parameter.  If not set, no absolute
  minimum will be applied.
- `abs_max`: Absolute maximum value for the parameter. If not set, no absolute
  maximum will be applied.
- `rel_min`: Relative minimum value for the parameter. If not set, no relative
  minimum will be applied.
- `rel_max`: Relative maximum value for the parameter. If not set, no relative
  maximum will be applied.

For either of these entries it is possible to pass either a scalar, or an array.
If an array is passed, it must have the same size as the parameter being set.

Note that if `dopt.strict` is set to `true`, at least one of the upper or lower
bounds must be set for free parameters. If `dopt.strict` is set to `false`, the
bounds are optional and the `DictParameters` object can be used to compute
sensitivities, but the built-in optimization routine assumes that finite limits
are set for all parameters.

# Other keyword arguments
- `initial`: Initial value for the parameter. If not set, the current value in
  `dopt.parameters` will be used.
- `scaler=missing`: Optional scaler for the parameter. If not set, no scaling
  will be applied. Available scalers are:
    - `:log`: Logarithmic scaling. This value uses shifts to avoid issues with zero
      values.
    - `:exp`: Exponential scaling
    - `:linear`: Linear scaling (scaling to bounds of values, guaranteeing
      values between between 0 and 1 for initial values.)
    - `linear_limits`: Linear scaling with limits (scaling to bounds of values,
      guaranteeing values between between 0 and 1 for all values within the
      limits.)
    - `reciprocal`: Reciprocal scaling
    - `log10`: Base-10 logarithmic scaling
    - `log`: Base-e logarithmic scaling without shifts
    - A custom scaler object implementing the `DictOptimizationScaler` interface.
- `lumping=missing`: Optional lumping array for the parameter. If not set, no
  lumping will be applied. The lumping array should have the same size as the
  parameter and contain positive integers. The lumping array defines groups of
  indices that should be lumped together, i.e. the same value will be used for
  all indices in the same group. The lumping array should contain all integers
  from 1 to the maximum value in the array, and all indices in the same group
  should have the same value in the initial parameter, otherwise an error will
  be thrown.

[docstring: set_optimization_parameter! (src/DictOptimization/interface.jl, line 616)]
signature: function set_optimization_parameter!(dopt::DictParameters, parameter_name, value)

    set_optimization_parameter!(dopt::DictParameters, parameter_name, value)

Set a specific optimization parameter in the `DictParameters` object. This
function will update the value of the parameter in the `dopt.parameters` dictionary.

[docstring: add_optimization_multiplier! (src/DictOptimization/interface.jl, line 629)]
signature: function add_optimization_multiplier!(

    add_optimization_multiplier!(dprm::DictParameters, name_of_target; abs_min = 0.2, abs_max = 5.0)
    add_optimization_multiplier!(dprm, target1, target2, target3; abs_min = 0.2, abs_max = 5.0, initial = 2.0)

Add an optimization multiplier that acts on one or more targets to the
`DictParameters` object. The multiplier will be optimized during the
optimization process. All parameters with the same multiplier must have the same
dimensions.
