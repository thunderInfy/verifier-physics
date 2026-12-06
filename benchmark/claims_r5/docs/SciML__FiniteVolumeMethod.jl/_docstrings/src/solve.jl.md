# Docstrings from src/solve.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: jacobian_sparsity (src/solve.jl, line 49)]
signature: jacobian_sparsity(prob::FVMProblem)

    jacobian_sparsity(prob)

Returns a prototype for the Jacobian of the given `prob`.

[docstring: get_dirichlet_callback (src/solve.jl, line 156)]
signature: @inline function get_dirichlet_callback(

    get_dirichlet_callback(prob[, f=update_dirichlet_nodes!]; kwargs...)

Get the callback for updating [`Dirichlet`](@ref) nodes. The `kwargs...` argument is ignored,
except to detect if a user has already provided a callback, in which case the
callback gets merged into a `CallbackSet` with the [`Dirichlet`](@ref) callback. If the problem
`prob` has no [`Dirichlet`](@ref) nodes, the returned callback does nothing and is never
called.

You can provide `f` to change the function that updates the [`Dirichlet`](@ref) nodes.

[docstring: solve (src/solve.jl, line 238)]
signature: function CommonSolve.solve(

    solve(prob::Union{FVMProblem, FVMSystem}, args...;
        specialization=SciMLBase.AutoSpecialize,
        jac_prototype=jacobian_sparsity(prob),
        parallel=Val(true), kwargs...)

Solve the time-dependent finite-volume problem `prob` with a compatible SciML solver.

!!! warning "Missing vertices"

    When the underlying triangulation has points that are not vertices, the solver does
    not update their solution values; they remain at their initial values.

# Arguments

- `prob`: An [`FVMProblem`](@ref) or [`FVMSystem`](@ref).
- `args...`: Arguments forwarded to `solve` for the generated `ODEProblem`, normally
  including the solver algorithm.

# Keyword Arguments

- `specialization=SciMLBase.AutoSpecialize`: Controls SciML function specialization.
- `jac_prototype=jacobian_sparsity(prob)`: The Jacobian sparsity prototype.
- `parallel=Val(true)`: Set to `Val(false)` to assemble equations serially.
- `kwargs...`: Forwarded to the generated `ODEProblem` and solver.

# Returns

The solver's SciML solution. For an `FVMProblem`, each solution component corresponds to
a mesh node. For an `FVMSystem`, element `(j, i)` corresponds to variable `j` at node `i`.

[docstring: solve (src/solve.jl, line 275)]
signature: function CommonSolve.solve(

    solve(prob::SteadyFVMProblem, args...;
        specialization=SciMLBase.AutoSpecialize,
        jac_prototype=jacobian_sparsity(prob),
        parallel=Val(true), kwargs...)

Solve the steady finite-volume problem `prob` with a compatible nonlinear solver.

# Arguments

- `prob`: A [`SteadyFVMProblem`](@ref).
- `args...`: Arguments forwarded to `solve` for the generated `SteadyStateProblem`,
  normally including the solver algorithm.

# Keyword Arguments

- `specialization=SciMLBase.AutoSpecialize`: Controls SciML function specialization.
- `jac_prototype=jacobian_sparsity(prob)`: The Jacobian sparsity prototype.
- `parallel=Val(true)`: Set to `Val(false)` to assemble equations serially.
- `kwargs...`: Forwarded to the generated `SteadyStateProblem` and solver.

# Returns

The nonlinear solver's SciML solution. Indexing follows the underlying `FVMProblem` or
`FVMSystem` as described for the time-dependent `solve` method.
