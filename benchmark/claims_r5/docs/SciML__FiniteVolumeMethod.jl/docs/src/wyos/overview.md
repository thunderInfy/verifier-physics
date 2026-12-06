# Solvers for Specific Problems, and Writing Your Own

The problems solved by this package are quite general, taking the form

```math
\pdv{u}{t} + \div\vb q = S.
```

For some problems, though, this is not the most efficient form to implement.
For example, the diffusion equation

```math
\pdv{u}{t} = D\grad^2 u
```

might be better treated by converting the problem into

```math
\dv{\vb u}{t} = \vb A\vb u + \vb b,
```

which is faster to solve than if we were to treat it as a nonlinear problem
(which is done by default). For this reason, we define some templates
for specific types of problems, namely:

 1. `DiffusionEquation`s: $\partial_tu = \div[D(\vb x)\grad u]$.
 2. `MeanExitTimeProblem`s: $\div[D(\vb x)\grad T(\vb x)] = -1$.
 3. `LinearReactionDiffusionEquation`s: $\partial_tu = \div[D(\vb x)\grad u] + f(\vb x)u$.
 4. `PoissonsEquation`: $\div[D(\vb x)\grad u] = f(\vb x)$.
 5. `LaplacesEquation`: $\div[D(\vb x)\grad u] = 0$.

The docstrings below define the templates for these problems.

[docstring: AbstractFVMProblem (src/problem.jl, line 9)]
signature: abstract type AbstractFVMProblem end

    [code block removed]

Supertype for finite-volume problems and reusable problem templates.

Subtypes that use the generic geometry and condition helpers must provide `mesh` and
`conditions` properties.

[docstring: AbstractFVMTemplate (src/specific_problems/abstract_templates.jl, line 41)]
signature: abstract type AbstractFVMTemplate <: AbstractFVMProblem end

    [code block removed]

An abstract type that defines some specific problems. These problems are those that could
be defined directly using [`FVMProblem`](@ref)s, but are common enough
that (1) it is useful to have them defined here, and (2) it is
useful to have them defined in a way that is more efficient than
with a default implementation (e.g. exploiting linearity). The
problems are all defined as subtypes of a common abstract type,
namely, `AbstractFVMTemplate` (the home of this docstring), which itself is a subtype of
`AbstractFVMProblem`.

To understand how to make use of these specific problems, either
see the docstring for each problem, or see the
"Solvers for Specific Problems, and Writing Your Own" section of the docs.

To see the full list of problems, do

```julia-repl
julia> using FiniteVolumeMethod

julia> subtypes(FiniteVolumeMethod.AbstractFVMTemplate)
5-element Vector{Any}:
 DiffusionEquation
 LaplacesEquation
 LinearReactionDiffusionEquation
 MeanExitTimeProblem
 PoissonsEquation
```

The constructor for each problem is defined in its docstring. Note that all the problems above are exported.

These problems can all be solved using the standard `solve` interface from
DifferentialEquations.jl, just like for [`FVMProblem`](@ref)s. The only exception
is for steady state problems, in which case the `solve` interface is still used, except
the interface is from LinearSolve.jl.

Custom subtypes must provide a `problem` property containing the problem passed to the
underlying `solve` implementation.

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

[docstring: solve (src/specific_problems/abstract_templates.jl, line 61)]
signature: function CommonSolve.solve(prob::AbstractFVMTemplate, args...; kwargs...)

    solve(prob::AbstractFVMTemplate, args...; kwargs...)

Solve the problem `prob` using the standard `solve` interface from DifferentialEquations.jl. For
steady state problems, the interface is from LinearSolve.jl.

[docstring: DiffusionEquation (src/specific_problems/diffusion_equation.jl, line 49)]
signature: struct DiffusionEquation{M, C, D, DP, IC, FT, A, B, OP, ODE} <: AbstractFVMTemplate

    DiffusionEquation <: AbstractFVMTemplate

A struct for defining a problem representing a diffusion equation:
```math
\pdv{u}{t} = \div\left[D(\vb x)\grad u\right]
```
inside a domain $\Omega$. 

You can solve this problem using [`solve`](@ref solve(::AbstractFVMTemplate, args...; kwargs...)).

!!! warning 

    The solution to this problem will have an extra component added to it. The original solution will be inside 
    `sol[begin:end-1, :]`, where `sol` is the solution returned by [`solve`](@ref solve(::AbstractFVMTemplate, args...; kwargs...)).

# Constructor 

    DiffusionEquation(mesh::FVMGeometry,
        BCs::BoundaryConditions,
        ICs::InternalConditions=InternalConditions();
        diffusion_function,
        diffusion_parameters=nothing,
        initial_condition,
        initial_time=0.0,
        final_time,
        kwargs...)

## Arguments 
- `mesh::FVMGeometry`: The [`FVMGeometry`](@ref).
- `BCs::BoundaryConditions`: The [`BoundaryConditions`](@ref). For these boundary conditions, all functions should still be of the form `(x, y, t, u, p) -> Number`, but the `t` and `u` arguments should be unused as they will be replaced with `nothing`.
- `ICs::InternalConditions=InternalConditions()`: The [`InternalConditions`](@ref). For these internal conditions, all functions should still be of the form `(x, y, t, u, p) -> Number`, but the `t` and `u` arguments should be unused as they will be replaced with `nothing`.

## Keyword Arguments 
- `diffusion_function`: The diffusion function. Should be of the form `(x, y, p) -> Number`, where `p = diffusion_parameters` below.
- `diffusion_parameters=nothing`: The argument `p` in `diffusion_function`.
- `initial_condition`: The initial condition. 
- `initial_time=0.0`: The initial time.
- `final_time`: The final time.
- `kwargs...`: Any other keyword arguments are passed to the `ODEProblem` (from DifferentialEquations.jl) that represents the problem. 

# Fields 
The struct has extra fields in addition to the arguments above:
- `A`: This is a sparse matrix `A` so that `du/dt = Au + b`.
- `b`: The `b` above.
- `Aop`: The `MatrixOperator` that represents the system so that `du/dt = Aop*u` (with `u` padded with an extra component since `A` is now inside `Aop`).
- `problem`: The `ODEProblem` that represents the problem. This is the problem that is solved when you call [`solve`](@ref solve(::AbstractFVMTemplate, args...; kwargs...)) on the struct.

[docstring: MeanExitTimeProblem (src/specific_problems/mean_exit_time.jl, line 43)]
signature: struct MeanExitTimeProblem{M, C, D, DP, A, B, LP} <: AbstractFVMTemplate

    MeanExitTimeProblem

A struct for defining a problem representing a mean exit time problem:
```math
\div\left[D(\vb x)\grad T\right] =-1
```
inside a domain $\Omega$. This problem is a special case of [`PoissonsEquation`](@ref),
but is defined separately since it is common enough to warrant its own definition;
`MeanExitTimeProblem` is constructed using [`PoissonsEquation`](@ref).

You can solve this problem using [`solve`](@ref solve(::AbstractFVMTemplate, args...; kwargs...)).

# Constructor 

    MeanExitTimeProblem(mesh::FVMGeometry,
        BCs::BoundaryConditions,
        ICs::InternalConditions=InternalConditions();
        diffusion_function,
        diffusion_parameters=nothing,
        kwargs...)

## Arguments 
- `mesh::FVMGeometry`: The [`FVMGeometry`](@ref).
- `BCs::BoundaryConditions`: The [`BoundaryConditions`](@ref).
- `ICs::InternalConditions=InternalConditions()`: The [`InternalConditions`](@ref).

The functions for `BCs` and `ICs` are not used. Whenever a [`Neumann`](@ref) condition is encountered, 
or a [`Dirichlet`](@ref) condition, it is assumed that the condition is homogeneous. If any of the 
conditions are [`Dudt`](@ref) or [`Constrained`](@ref) types, then an error is thrown.

## Keyword Arguments
- `diffusion_function`: The diffusion function. Should be of the form `(x, y, p) -> Number`, where `p = diffusion_parameters` below.
- `diffusion_parameters=nothing`: The argument `p` in `diffusion_function`.
- `kwargs...`: Any other keyword arguments are passed to the `LinearProblem` (from LinearSolve.jl) that represents the problem.

# Fields
The struct has extra fields in addition to the arguments above:
- `A`: This is a sparse matrix `A` so that `AT = b`.
- `b`: The `b` above.
- `problem`: The `LinearProblem` that represents the problem. This is the problem that is solved when you call [`solve`](@ref solve(::AbstractFVMTemplate, args...; kwargs...)) on the struct.

[docstring: LinearReactionDiffusionEquation (src/specific_problems/linear_reaction_diffusion_equations.jl, line 53)]
signature: struct LinearReactionDiffusionEquation{M, C, D, DP, S, SP, IC, FT, A, B, OP, ODE} <:

    LinearReactionDiffusionEquation

A struct for defining a problem representing a linear reaction-diffusion equation:
```math
\pdv{u}{t} = \div\left[D(\vb x)\grad u\right] + f(\vb x)u
```
inside a domain $\Omega$. 

You can solve this problem using [`solve`](@ref solve(::AbstractFVMTemplate, args...; kwargs...)).

!!! warning 

    The solution to this problem will have an extra component added to it. The original solution will be inside 
    `sol[begin:end-1, :]`, where `sol` is the solution returned by [`solve`](@ref solve(::AbstractFVMTemplate, args...; kwargs...)).

# Constructor 

    LinearReactionDiffusionEquation(mesh::FVMGeometry,
        BCs::BoundaryConditions,
        ICs::InternalConditions=InternalConditions();
        diffusion_function,
        diffusion_parameters=nothing,
        source_function,
        source_parameters=nothing,
        initial_condition,
        initial_time=0.0,
        final_time,
        kwargs...)

## Arguments
- `mesh::FVMGeometry`: The [`FVMGeometry`](@ref).
- `BCs::BoundaryConditions`: The [`BoundaryConditions`](@ref). For these boundary conditions, all functions should still be of the form `(x, y, t, u, p) -> Number`, but the `t` and `u` arguments should be unused as they will be replaced with `nothing`.
- `ICs::InternalConditions=InternalConditions()`: The [`InternalConditions`](@ref). For these internal conditions, all functions should still be of the form `(x, y, t, u, p) -> Number`, but the `t` and `u` arguments should be unused as they will be replaced with `nothing`.

## Keyword Arguments
- `diffusion_function`: The diffusion function. Should be of the form `(x, y, p) -> Number`, where `p = diffusion_parameters` below.
- `diffusion_parameters=nothing`: The argument `p` in `diffusion_function`.
- `source_function`: The source function. Should be of the form `(x, y, p) -> Number`, where `p = source_parameters` below.
- `source_parameters=nothing`: The argument `p` in `source_function`.
- `initial_condition`: The initial condition.
- `initial_time=0.0`: The initial time.
- `final_time`: The final time.
- `kwargs...`: Any other keyword arguments are passed to the `ODEProblem` (from DifferentialEquations.jl) that represents the problem.

# Fields
The struct has extra fields in addition to the arguments above:
- `A`: This is a sparse matrix `A` so that `du/dt = Au + b`.
- `b`: The `b` above.
- `Aop`: The `MatrixOperator` that represents the system so that `du/dt = Aop*u` (with `u` padded with an extra component since `A` is now inside `Aop`).
- `problem`: The `ODEProblem` that represents the problem. This is the problem that is solved when you call [`solve`](@ref solve(::AbstractFVMTemplate, args...; kwargs...)) on the struct.

[docstring: PoissonsEquation (src/specific_problems/poissons_equation.jl, line 42)]
signature: struct PoissonsEquation{M, C, D, DP, S, SP, A, B, ODE} <: AbstractFVMTemplate

    PoissonsEquation

A struct for defining a problem representing a (generalised) Poisson's equation:
```math
\div[D(\vb x)\grad u] = f(\vb x)
```
inside a domain $\Omega$. See also [`LaplacesEquation`](@ref), a special case of this 
problem with $f(\vb x) = 0$.

You can solve this problem using [`solve`](@ref solve(::AbstractFVMTemplate, args...; kwargs...)).

# Constructor 

    [code block removed]

## Arguments
- `mesh::FVMGeometry`: The [`FVMGeometry`](@ref).
- `BCs::BoundaryConditions`: The [`BoundaryConditions`](@ref). For these boundary conditions, all functions should still be of the form `(x, y, t, u, p) -> Number`, but the `t` and `u` arguments should be unused as they will be replaced with `nothing`.
- `ICs::InternalConditions=InternalConditions()`: The [`InternalConditions`](@ref). For these internal conditions, all functions should still be of the form `(x, y, t, u, p) -> Number`, but the `t` and `u` arguments should be unused as they will be replaced with `nothing`.

## Keyword Arguments
- `diffusion_function=(x,y,p)->1.0`: The diffusion function. Should be of the form `(x, y, p) -> Number`, where `p = diffusion_parameters` below.
- `diffusion_parameters=nothing`: The argument `p` in `diffusion_function`.
- `source_function`: The source function. Should be of the form `(x, y, p) -> Number`, where `p = source_parameters` below.
- `source_parameters=nothing`: The argument `p` in `source_function`.
- `kwargs...`: Any other keyword arguments are passed to the `LinearProblem` (from LinearSolve.jl) that represents the problem.

# Fields
The struct has extra fields in addition to the arguments above:
- `A`: This is a sparse matrix `A` so that `Au = b`.    
- `b`: The `b` above.
- `problem`: The `LinearProblem` that represents the problem. This is the problem that is solved when you call [`solve`](@ref solve(::AbstractFVMTemplate, args...; kwargs...)) on the struct.

[docstring: LaplacesEquation (src/specific_problems/laplaces_equation.jl, line 37)]
signature: struct LaplacesEquation{M, C, D, DP, A, B, ODE} <: AbstractFVMTemplate

    LaplacesEquation

A struct for defining a problem representing a (generalised) Laplace's equation:
```math
\div[D(\vb x)\grad u] = 0
```
inside a domain $\Omega$. See also [`PoissonsEquation`](@ref).

You can solve this problem using [`solve`](@ref solve(::AbstractFVMTemplate, args...; kwargs...)).

# Constructor 

    [code block removed]

## Arguments
- `mesh::FVMGeometry`: The [`FVMGeometry`](@ref).
- `BCs::BoundaryConditions`: The [`BoundaryConditions`](@ref). For these boundary conditions, all functions should still be of the form `(x, y, t, u, p) -> Number`, but the `t` and `u` arguments should be unused as they will be replaced with `nothing`.
- `ICs::InternalConditions=InternalConditions()`: The [`InternalConditions`](@ref). For these internal conditions, all functions should still be of the form `(x, y, t, u, p) -> Number`, but the `t` and `u` arguments should be unused as they will be replaced with `nothing`.

## Keyword Arguments
- `diffusion_function=(x,y,p)->1.0`: The diffusion function. Should be of the form `(x, y, p) -> Number`, where `p = diffusion_parameters` below.
- `diffusion_parameters=nothing`: The argument `p` in `diffusion_function`.
- `kwargs...`: Any other keyword arguments are passed to the `LinearProblem` (from LinearSolve.jl) that represents the problem.

# Fields
The struct has extra fields in addition to the arguments above:
- `A`: This is a sparse matrix `A` so that `Au = b`.    
- `b`: The `b` above.
- `problem`: The `LinearProblem` that represents the problem. This is the problem that is solved when you call [`solve`](@ref solve(::AbstractFVMTemplate, args...; kwargs...)) on the struct.


Now, again, we note that all these problems can already be implemented using the main interface `FVMProblem`. However, the templates we provide are more efficient, and also provide a good starting point for writing your own solver, meaning your own function
that evaluates the system of ODEs. In the sections that follow, we will demonstrate two things for each of the problems above:

 1. The mathematical details involved in implementing each template.
 2. Examples of using the templates from FiniteVolumeMethod.jl.

With these two steps, you should be able to also know how to write your own solver for any problem you like.

## Relevant Docstrings for Writing Your Own Solver

For writing these solvers, there are some specific functions that might be of use to you.
Here, we provide the docstrings for these functions. These functions are public API.

[docstring: get_dirichlet_fidx (src/conditions.jl, line 360)]
signature: @inline get_dirichlet_fidx(conds::AbstractConditions, node)

    get_dirichlet_fidx(conds, node)

Get the index of the function that corresponds to the [`Dirichlet`](@ref) condition at `node`.

[docstring: is_dirichlet_node (src/conditions.jl, line 407)]
signature: @inline is_dirichlet_node(conds::AbstractConditions, node)

    is_dirichlet_node(conds, node)

Check if `node` has a [`Dirichlet`](@ref) condition.

[docstring: get_dirichlet_nodes (src/conditions.jl, line 456)]
signature: @inline get_dirichlet_nodes(conds::AbstractConditions)

    get_dirichlet_nodes(conds)

Get all nodes that have a [`Dirichlet`](@ref) condition.

[docstring: has_dirichlet_nodes (src/conditions.jl, line 449)]
signature: @inline has_dirichlet_nodes(conds::AbstractConditions)

    has_dirichlet_nodes(conds)

Check if any node has a [`Dirichlet`](@ref) condition.

[docstring: get_dudt_fidx (src/conditions.jl, line 342)]
signature: @inline get_dudt_fidx(conds::AbstractConditions, node)

    get_dudt_fidx(conds, node)

Get the index of the function that corresponds to the [`Dudt`](@ref) condition at `node`.

[docstring: is_dudt_node (src/conditions.jl, line 390)]
signature: @inline is_dudt_node(conds::AbstractConditions, node)

    is_dudt_node(conds, node)

Check if `node` has a [`Dudt`](@ref) condition.

[docstring: get_dudt_nodes (src/conditions.jl, line 470)]
signature: @inline get_dudt_nodes(conds::AbstractConditions)

    get_dudt_nodes(conds)

Get all nodes that have a [`Dudt`](@ref) condition.

[docstring: has_dudt_nodes (src/conditions.jl, line 463)]
signature: @inline has_dudt_nodes(conds::AbstractConditions)

    has_dudt_nodes(conds)

Check if any node has a [`Dudt`](@ref) condition.

[docstring: get_neumann_fidx (src/conditions.jl, line 349)]
signature: @inline get_neumann_fidx(conds::AbstractConditions, i, j)

    get_neumann_fidx(conds, i, j)

Get the index of the function that corresponds to the [`Neumann`](@ref) condition at the edge `(i, j)`.

[docstring: is_neumann_edge (src/conditions.jl, line 396)]
signature: @inline is_neumann_edge(conds::AbstractConditions, i, j)

    is_neumann_edge(conds, i, j)

Check if the edge `(i, j)` has a [`Neumann`](@ref) condition.

[docstring: has_neumann_edges (src/conditions.jl, line 432)]
signature: @inline has_neumann_edges(conds::AbstractConditions)

    has_neumann_edges(conds)

Check if any edge has a [`Neumann`](@ref) condition.

[docstring: get_neumann_edges (src/conditions.jl, line 477)]
signature: @inline get_neumann_edges(conds::AbstractConditions)

    get_neumann_edges(conds)

Get all edges that have a [`Neumann`](@ref) condition.

[docstring: get_constrained_fidx (src/conditions.jl, line 367)]
signature: @inline get_constrained_fidx(conds::AbstractConditions, i, j)

    get_constrained_fidx(conds, i, j)

Get the index of the function that corresponds to the [`Constrained`](@ref) condition at the edge `(i, j)`.

[docstring: is_constrained_edge (src/conditions.jl, line 414)]
signature: @inline is_constrained_edge(conds::AbstractConditions, i, j)

    is_constrained_edge(conds, i, j)

Check if the edge `(i, j)` has a [`Constrained`](@ref) condition.

[docstring: has_constrained_edges (src/conditions.jl, line 425)]
signature: @inline has_constrained_edges(conds::AbstractConditions)

    has_constrained_edges(conds)

Check if any edge has a [`Constrained`](@ref) condition.

[docstring: get_constrained_edges (src/conditions.jl, line 484)]
signature: @inline get_constrained_edges(conds::AbstractConditions)

    get_constrained_edges(conds)

Get all edges that have a [`Constrained`](@ref) condition.

[docstring: eval_condition_fnc (src/conditions.jl, line 380)]
signature: @inline eval_condition_fnc(

    eval_condition_fnc(conds, fidx, x, y, t, u)

Evaluate the function that corresponds to the condition at `fidx` at the point `(x, y)` at time `t` with solution `u`.

[docstring: has_condition (src/conditions.jl, line 439)]
signature: @inline has_condition(

    has_condition(conds, node)

Check if `node` has any condition.

[docstring: get_cv_components (src/equations/control_volumes.jl, line 16)]
signature: @inline function get_cv_components(props, edge_index)

    get_cv_components(props, edge_index)

Get the quantities for a control volume edge interior to the associated triangulation,
relative to the `edge_index`th edge of the triangle corresponding to `props`.

# Outputs

  - `x`: The `x`-coordinate of the edge's midpoint.
  - `y`: The `y`-coordinate of the edge's midpoint.
  - `nx`: The `x`-component of the edge's normal vector.
  - `ny`: The `y`-component of the edge's normal vector.
  - `ℓ`: The length of the edge.

[docstring: get_boundary_cv_components (src/equations/control_volumes.jl, line 41)]
signature: @inline function get_boundary_cv_components(mesh, i, j)

    get_boundary_cv_components(tri::Triangulation, i, j)

Get the quantities for both control volume edges lying a boundary edge `(i, j)`.

# Outputs

  - `nx`: The `x`-component of the edge's normal vector.
  - `ny`: The `y`-component of the edge's normal vector.
  - `mᵢx`: The `x`-coordinate of the midpoint of the `i`th vertex and the edge's midpoint.
  - `mᵢy`: The `y`-coordinate of the midpoint of the `i`th vertex and the edge's midpoint.
  - `mⱼx`: The `x`-coordinate of the midpoint of the `j`th vertex and the edge's midpoint.
  - `mⱼy`: The `y`-coordinate of the midpoint of the `j`th vertex and the edge's midpoint.
  - `ℓᵢ`: Half the length of the boundary edge, which is the length of the control volume edge.
  - `T`: The triangle containing the boundary edge.
  - `props`: The [`TriangleProperties`](@ref) for `T`.

[docstring: get_triangle_props (src/geometry.jl, line 61)]
signature: get_triangle_props(mesh::FVMGeometry, i, j, k)

    get_triangle_props(mesh, i, j, k)

Get the [`TriangleProperties`](@ref) for the triangle `(i, j, k)` in `mesh`.

[docstring: get_volume (src/geometry.jl, line 72)]
signature: get_volume(mesh::FVMGeometry, i)

    get_volume(mesh, i)

Get the volume of the `i`th control volume in `mesh`.

[docstring: get_point (src/geometry.jl, line 79)]
signature: function DelaunayTriangulation.get_point(mesh::FVMGeometry, i)

    get_point(mesh, i)

Get the `i`th point in `mesh`.

[docstring: triangle_contributions! (src/specific_problems/abstract_templates.jl, line 76)]
signature: function triangle_contributions!(

    triangle_contributions!(A, mesh, conditions, diffusion_function, diffusion_parameters)

Add the contributions from each triangle to the matrix `A`, based on the equation 

```math 
\\dv{u_i}{t} = \\frac{1}{V_i}\\sum_{\\sigma \\in \\mathcal E_i} D(\\vb x_\\sigma)\\left[\\left(s_{k, 11}n_\\sigma^x + s_{k, 21}n_\\sigma^y\\right)u_{k1} + \\left(s_{k, 12}n_\\sigma^x + s_{k, 22}n_\\sigma^y\\right)u_{k2} + \\left(s_{k, 13}n_\\sigma^x + s_{k, 23}n_\\sigma^y\\right)u_{k3}\\right]L_\\sigma + S_i,
```
as explained in the docs. Will not update any rows corresponding to 
[`Dirichlet`](@ref) or [`Dudt`](@ref) nodes.

[docstring: apply_dirichlet_conditions! (src/specific_problems/abstract_templates.jl, line 112)]
signature: function apply_dirichlet_conditions!(initial_condition, mesh, conditions)

    apply_dirichlet_conditions!(initial_condition, mesh, conditions)

Applies the Dirichlet conditions specified in `conditions` to the `initial_condition`. The boundary 
conditions are assumed to take the form `a(x, y, t, u, p) -> Number`, but `t` and `u` are passed 
as `nothing`. Note that this assumes that the associated system `(A, b)` is such that `A[i, :]` is all 
zero, and `b[i]` is zero, where `i` is a node with a Dirichlet condition.

[docstring: apply_dudt_conditions! (src/specific_problems/abstract_templates.jl, line 130)]
signature: function apply_dudt_conditions!(b, mesh, conditions)

    apply_dudt_conditions!(b, mesh, conditions)

Applies the Dudt conditions specified in `conditions` to the `b` vector. The boundary   
conditions are assumed to take the form `a(x, y, t, u, p) -> Number`, but `t` and `u` are passed
as `nothing`. Note that this assumes that the associated system `(A, b)` is such that `A[i, :]` is all
zero, so that replacing `b[i]` with the boundary condition will set `duᵢ/dt = b[i]`.

[docstring: boundary_edge_contributions! (src/specific_problems/abstract_templates.jl, line 152)]
signature: function boundary_edge_contributions!(

    boundary_edge_contributions!(A, b, mesh, conditions, diffusion_function, diffusion_parameters)

Add the contributions from each boundary edge to the matrix `A`, based on the equation 

```math 
\\dv{u_i}{t} = \\frac{1}{V_i}\\sum_{\\sigma \\in \\mathcal E_i} D(\\vb x_\\sigma)\\left[\\left(s_{k, 11}n_\\sigma^x + s_{k, 21}n_\\sigma^y\\right)u_{k1} + \\left(s_{k, 12}n_\\sigma^x + s_{k, 22}n_\\sigma^y\\right)u_{k2} + \\left(s_{k, 13}n_\\sigma^x + s_{k, 23}n_\\sigma^y\\right)u_{k3}\\right]L_\\sigma + S_i,
```

as explained in the docs. Will not update any rows corresponding to 
[`Dirichlet`](@ref) or [`Dudt`](@ref) nodes.

[docstring: non_neumann_boundary_edge_contributions! (src/specific_problems/abstract_templates.jl, line 240)]
signature: function non_neumann_boundary_edge_contributions!(

    non_neumann_boundary_edge_contributions!(A, mesh, conditions, diffusion_function, diffusion_parameters)

Add the contributions from each non-Neumann boundary edge to the matrix `A`, based on the equation

```math
\\dv{u_i}{t} = \\frac{1}{V_i}\\sum_{\\sigma \\in \\mathcal E_i} D(\\vb x_\\sigma)\\left[\\left(s_{k, 11}n_\\sigma^x + s_{k, 21}n_\\sigma^y\\right)u_{k1} + \\left(s_{k, 12}n_\\sigma^x + s_{k, 22}n_\\sigma^y\\right)u_{k2} + \\left(s_{k, 13}n_\\sigma^x + s_{k, 23}n_\\sigma^y\\right)u_{k3}\\right]L_\\sigma + S_i,
```

as explained in the docs. Will not update any rows corresponding to 
[`Dirichlet`](@ref) or [`Dudt`](@ref) nodes.

[docstring: neumann_boundary_edge_contributions! (src/specific_problems/abstract_templates.jl, line 178)]
signature: function neumann_boundary_edge_contributions!(

    neumann_boundary_edge_contributions!(b, mesh, conditions, diffusion_function, diffusion_parameters)

Add the contributions from each Neumann boundary edge to the vector `b`, based on the equation

```math 
\\dv{u_i}{t} = \\frac{1}{V_i}\\sum_{\\sigma \\in \\mathcal E_i} D(\\vb x_\\sigma)\\left[\\grad u(\\vb x_\\sigma) \\vdot \\vu n\\right]L_\\sigma + S_i,
```

as explained in the docs. Will not update any rows corresponding to 
[`Dirichlet`](@ref) or [`Dudt`](@ref) nodes. This function will pass `nothing` in place 
of the arguments `u` and `t` in the boundary condition functions.

[docstring: neumann_boundary_edge_contributions! (src/specific_problems/abstract_templates.jl, line 208)]
signature: function neumann_boundary_edge_contributions!(

    neumann_boundary_edge_contributions!(F, mesh, conditions, diffusion_function, diffusion_parameters, u, t)

Add the contributions from each Neumann boundary edge to the vector `F`, based on the equation

```math 
\\dv{u_i}{t} = \\frac{1}{V_i}\\sum_{\\sigma \\in \\mathcal E_i} D(\\vb x_\\sigma)\\left[\\grad u(\\vb x_\\sigma) \\vdot \\vu n\\right]L_\\sigma + S_i,
```

as explained in the docs. Will not update any rows corresponding to 
[`Dirichlet`](@ref) or [`Dudt`](@ref) nodes. 

[docstring: create_rhs_b (src/specific_problems/abstract_templates.jl, line 281)]
signature: function create_rhs_b(mesh, conditions, source_function, source_parameters)

    create_rhs_b(mesh, conditions, source_function, source_parameters)

Create the vector `b` defined by

    b = [source_function(x, y, source_parameters) for (x, y) in DelaunayTriangulation.each_point(mesh.triangulation)],

and `b[i] = 0` whenever `i` is a Dirichlet node.

[docstring: apply_steady_dirichlet_conditions! (src/specific_problems/abstract_templates.jl, line 305)]
signature: function apply_steady_dirichlet_conditions!(A, b, mesh, conditions)

    apply_steady_dirichlet_conditions!(A, b, mesh, conditions)

Applies the Dirichlet conditions specified in `conditions` to the `initial_condition`. The boundary 
conditions are assumed to take the form `a(x, y, t, u, p) -> Number`, but `t` and `u` are passed 
as `nothing`. Note that this assumes that the associated system `(A, b)` is such that `A[i, :]` is all 
zero, and `b[i]` is zero, where `i` is a node with a Dirichlet condition.

For a steady problem `Au = b`, applies the Dirichlet boundary conditions specified by `conditions` 
so that `A[i, i] = 1` and `b[i]` is the condition, where `i` is a boundary node. Note that this 
assumes that all of `A[i, :]` is zero before setting `A[i, i] = 1`.

[docstring: two_point_interpolant (src/utils.jl, line 36)]
signature: function two_point_interpolant(mesh, u::AbstractVector, i, j, mx, my)

    two_point_interpolant(mesh, u, i, j, mx, my)

Given a `mesh <: FVMGeometry`, a set of function values `u` at the nodes of `mesh`,
and a point `(mx, my)` on the line segment between the nodes `i` and `j`,
interpolates the solution at the point `(mx, my)` using two-point interpolation.

[docstring: get_dirichlet_callback (src/solve.jl, line 156)]
signature: @inline function get_dirichlet_callback(

    get_dirichlet_callback(prob[, f=update_dirichlet_nodes!]; kwargs...)

Get the callback for updating [`Dirichlet`](@ref) nodes. The `kwargs...` argument is ignored,
except to detect if a user has already provided a callback, in which case the
callback gets merged into a `CallbackSet` with the [`Dirichlet`](@ref) callback. If the problem
`prob` has no [`Dirichlet`](@ref) nodes, the returned callback does nothing and is never
called.

You can provide `f` to change the function that updates the [`Dirichlet`](@ref) nodes.

[docstring: jacobian_sparsity (src/solve.jl, line 49)]
signature: jacobian_sparsity(prob::FVMProblem)

    jacobian_sparsity(prob)

Returns a prototype for the Jacobian of the given `prob`.

[docstring: fix_missing_vertices! (src/specific_problems/abstract_templates.jl, line 320)]
signature: function fix_missing_vertices!(A, b, mesh)

    fix_missing_vertices!(A, b, mesh)

Given a system `(A, b)` and a `mesh`, sets `A[i, i] = 1` and `b[i] = 0` for any vertices `i` 
that are a point in `mesh`, but not an actual vertex in the `mesh`.
