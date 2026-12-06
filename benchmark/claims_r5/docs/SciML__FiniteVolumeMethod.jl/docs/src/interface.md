```@meta
CurrentModule = FiniteVolumeMethod
```

# Interface

```@contents
Pages = ["interface.md"]
```

In this section, we describe the basic interface for defining and solving PDEs using this package. This interface will also be made clearer in the tutorials. The basic summary of the discussion below is as follows:

 1. Use `FVMGeometry` to define the problem's mesh.
 2. Provide boundary conditions using `BoundaryConditions`.
 3. (Optional) Provide internal conditions using `InternalConditions`.
 4. Convert the problem into an `FVMProblem`.
 5. If you want to make the problem steady, use `SteadyFVMProblem` on the `FVMProblem`.
 6. If you want a system of equations, construct an `FVMSystem` from multiple `FVMProblem`s; if you want this problem to be steady, skip step 5 and only now apply `SteadyFVMProblem`.
 7. Solve the problem using `solve`.
 8. For a discussion of custom constraints, see the tutorials.
 9. For interpolation, we provide `pl_interpolate` (but you might prefer [NaturalNeighbours.jl](https://github.com/DanielVandH/NaturalNeighbours.jl) - see [this tutorial for an example](tutorials/piecewise_linear_and_natural_neighbour_interpolation_for_an_advection_diffusion_equation.md)).

# `FVMGeometry`: Defining the mesh

The finite volume method (FVM) requires an underlying triangular mesh, as outlined in the [mathematical details section](math.md). This triangular mesh is to be defined from [DelaunayTriangulation.jl](https://github.com/JuliaGeometry/DelaunayTriangulation.jl). The `FVMGeometry` type wraps the resulting `Triangulation` and computes information about the geometry required for solving the PDEs. The docstring for `FVMGeometry` is below; the fields of `FVMGeometry` are public API.

[docstring: FVMGeometry (src/geometry.jl, line 44)]
signature: struct FVMGeometry{T, S}

    FVMGeometry(tri::Triangulation)

This is a constructor for the [`FVMGeometry`](@ref) struct, which holds the mesh and associated data for the PDE.

!!! note

    It is assumed that all vertices in `tri` are in the triangulation, meaning `v` is in `tri` for each `v` in `DelaunayTriangulation.each_point_index(tri)`.

# Fields

  - `triangulation`: The underlying `Triangulation` from DelaunayTriangulation.jl.
  - `triangulation_statistics`: The statistics of the triangulation.
  - `cv_volumes::Vector{Float64}`: A `Vector` of the volumes of each control volume.
  - `triangle_props::Dict{NTuple{3,Int},TriangleProperties}`: A `Dict` mapping the indices of each triangle to its [`TriangleProperties`].


The `FVMGeometry` struct uses `TriangleProperties` for storing properties of a control volume that intersects a given triangle, defined below. This struct is
public API, although it is unlikely you would ever need it.

[docstring: TriangleProperties (src/geometry.jl, line 21)]
signature: struct TriangleProperties

    TriangleProperties(shape_function_coefficients, cv_edge_midpoints, cv_edge_normals, cv_edge_lengths)

This is a struct for holding the properties of a control volume's intersection with a triangle.

# Fields

  - `shape_function_coefficients::NTuple{9,Float64}`: The shape function coefficients for the triangle.
  - `cv_edge_midpoints::NTuple{3,NTuple{2,Float64}}`: The midpoints of the control volume edges. If the triangle is `(i, j, k)`, then the edges are given in the order `(i, j)`, `(j, k)`, and `(k, i)`, where 'edge' refers to the edge joining e.g. the midpoint of the edge `(i, j)` to the centroid of the triangle.
  - `cv_edge_normals::NTuple{3,NTuple{2,Float64}}`: The normal vectors to the control volume edges, in the same order as in `cv_edge_midpoints`.
  - `cv_edge_lengths::NTuple{3,Float64}`: The lengths of the control volume edges, in the same order as in `cv_edge_midpoints`.

!!! notes

    The shape function coefficients are defined so that, if `s` are the coefficients and the triangle is `T = (i, j, k)`,
    with function values `u[i]`, `u[j]`, and `u[k]` at the vertices `i`, `j`, and `k`, respectively,
    then `αxₙ + βyₙ + γₙ = u[n]` for `n = i, j, k`, where `xₙ` and `yₙ` are the `x`- and `y`-coordinates of the `n`th vertex, respectively,
    `α = s₁u₁ + s₂u₂ + s₃u₃`, `β = s₄u₁ + s₅u₂ + s₆u₃`, and `γ = s₇u₁ + s₈u₂ + s₉u₃`.


# `BoundaryConditions`: Defining boundary conditions

Once a mesh is defined, you need to associate each part of the boundary with a set of boundary nodes. Since you have a `Triangulation`, the boundary of the mesh already meets the necessary assumptions made by this package about the boundary; these assumptions are simply that they match the specification of a boundary [here in DelaunayTriangulation.jl's docs](https://juliageometry.github.io/DelaunayTriangulation.jl/dev/manual/boundaries/) (for example, the boundary points connect, the boundary is positively oriented, etc.).

You can specify boundary conditions using `BoundaryConditions`, whose docstring is below; the fields of `BoundaryConditions` are not public API, only this wrapper is.

[docstring: BoundaryConditions (src/conditions.jl, line 164)]
signature: struct BoundaryConditions{F <: Tuple, C <: Tuple}

    BoundaryConditions(mesh::FVMGeometry, functions, conditions; parameters=nothing)

This is a constructor for the [`BoundaryConditions`](@ref) struct, which holds the boundary conditions for the PDE.
See also [`Conditions`](@ref) (which [`FVMProblem`](@ref) wraps this into), [`ConditionType`](@ref), and [`InternalConditions`](@ref).

# Arguments

  - `mesh::FVMGeometry`

The mesh on which the PDE is defined.

  - `functions::Union{<:Tuple,<:Function}`

The functions that define the boundary conditions. The `i`th function should correspond to the part of the boundary of
the `mesh` corresponding to the `i`th boundary index, as defined in DelaunayTriangulation.jl.

  - `conditions::Union{<:Tuple,<:ConditionType}`

The classification for the boundary condition type corresponding to each boundary index as above. See
[`ConditionType`](@ref) for possible conditions - should be one of [`Neumann`](@ref), [`Dudt`](@ref), [`Dirichlet`](@ref), or [`Constrained`](@ref).

# Keyword Arguments

  - `parameters=ntuple(_ -> nothing, length(functions))`

The parameters for the functions, with `parameters[i]` giving the argument `p` in `functions[i]`.

# Outputs

The returned value is the corresponding [`BoundaryConditions`](@ref) struct.


There are four types of boundary conditions: `Neumann`, `Dudt`, `Dirichlet`, and `Constrained`. These types are defined below.

[docstring: ConditionType (src/conditions.jl, line 36)]
signature: @enum ConditionType begin

    ConditionType 

This is an `Enum`-type, with four instances:

  - [`Neumann`](@ref)
  - [`Dudt`](@ref)
  - [`Dirichlet`](@ref)
  - [`Constrained`](@ref)

This is used for declaring conditions in the PDEs. See
the associated docstrings, and also [`BoundaryConditions`](@ref)
and [`InternalConditions`](@ref).

[code block removed]
[code block removed]
[code block removed]
[code block removed]

# `InternalConditions`: Defining internal conditions

If you like, you can also put some constraints for nodes away from the boundary. In this case, only `Dudt` and `Dirichlet` conditions can be imposed; for `Neumann` or `Constrained` conditions, you need to consider differential-algebraic problems as considered in the tutorials. The docstring for `InternalConditions` is below; the fields of `InternalConditions` are not public API, only this wrapper is.

[docstring: InternalConditions (src/conditions.jl, line 223)]
signature: struct InternalConditions{F <: Tuple}

    InternalConditions(functions=();
        dirichlet_nodes::Dict{Int,Int}=Dict{Int,Int}(),
        dudt_nodes::Dict{Int,Int}=Dict{Int,Int}(),
        parameters::Tuple=ntuple(_ -> nothing, length(functions)))

This is a constructor for the [`InternalConditions`](@ref) struct, which holds the internal conditions for the PDE.
See also [`Conditions`](@ref) (which [`FVMProblem`](@ref) wraps this into), [`ConditionType`](@ref), and [`BoundaryConditions`](@ref).

# Arguments

  - `functions::Union{<:Tuple,<:Function}=()`

The functions that define the internal conditions. These are the functions referred to in `edge_conditions` and `point_conditions`.

# Keyword Arguments

  - `dirichlet_nodes::Dict{Int,Int}=Dict{Int,Int}()`

A `Dict` that stores all [`Dirichlet`](@ref) points `u` as keys, with keys mapping to indices
`idx` that refer to the corresponding condition function and parameters in `functions` and `parameters`.

  - `dudt_nodes::Dict{Int,Int}=Dict{Int,Int}()`

A `Dict` that stores all [`Dudt`](@ref) points `u` as keys, with keys mapping to indices
`idx` that refer to the corresponding condition function and parameters in `functions` and `parameters`.

  - `parameters::Tuple=ntuple(_ -> nothing, length(functions))`

The parameters for the functions, with `parameters[i]` giving the argument `p` in `functions[i]`.

# Outputs

The returned value is the corresponding [`InternalConditions`](@ref) struct.

!!! note

    When the internal conditions get merged with the boundary conditions,
    any internal conditions that are placed onto the boundary will
    be replaced with the boundary condition at that point on the boundary.


# `FVMProblem`: Defining the PDE

Once you have defined the mesh, the boundary conditions, and possibly the internal conditions, you can now construct the PDE itself. This is done using `FVMProblem`, whose docstring is below; the fields of `FVMProblem` are public API.

[docstring: FVMProblem (src/problem.jl, line 106)]
signature: struct FVMProblem{FG, BC, F, FP, R, RP, IC, FT} <: AbstractFVMProblem

    FVMProblem(mesh, boundary_conditions[, internal_conditions];
        diffusion_function=nothing,
        diffusion_parameters=nothing,
        source_function=nothing,
        source_parameters=nothing,
        flux_function=nothing,
        flux_parameters=nothing,
        initial_condition,
        initial_time=0.0,
        final_time)

Constructs an `FVMProblem`. See also [`FVMSystem`](@ref) and [`SteadyFVMProblem`](@ref).

# Arguments

  - `mesh::FVMGeometry`

The mesh on which the PDE is defined, given as a [`FVMGeometry`](@ref).

  - `boundary_conditions::BoundaryConditions`

The boundary conditions for the PDE, given as a [`BoundaryConditions`](@ref).

  - `internal_conditions::InternalConditions=InternalConditions()`

The internal conditions for the PDE, given as an [`InternalConditions`](@ref). This argument
is optional.

# Keyword Arguments

  - `diffusion_function=nothing`

If `isnothing(flux_function)`, then this can be provided to give the diffusion-source formulation. See also [`construct_flux_function`](@ref). Should be of the form `D(x, y, t, u, p)`.

  - `diffusion_parameters=nothing`

The argument `p` for `diffusion_function`.

  - `source_function=(x, y, t, u, p) -> zero(u)`

The source term, given in the form `S(x, y, t, u, p)`.

  - `source_parameters=nothing`

The argument `p` for `source_function`.

  - `flux_function=nothing`

The flux function, given in the form `q(x, y, t, α, β, γ, p) ↦ (qx, qy)`, where `(qx, qy)` is the flux vector, `(α, β, γ)` are the shape function coefficients for estimating `u ≈ αx+βy+γ`. If `isnothing(flux_function)`, then `diffusion_function` is used instead to construct the function.

  - `flux_parameters=nothing`

The argument `p` for `flux_function`.

  - `initial_condition`

The initial condition, with `initial_condition[i]` the initial value at the `i`th node of the `mesh`.

  - `initial_time=0.0`

The initial time.

  - `final_time`

The final time.

# Outputs

The returned value is the corresponding [`FVMProblem`](@ref) struct. You can then solve the
problem using [`solve(::Union{FVMProblem,FVMSystem}, args...; kwargs...)`](@ref) from
DifferentialEquations.jl.


For this problem, you can provide either a `diffusion_function` or a `flux_function`. In the former case, the `flux_function` is constructed from `diffusion_function` using `construct_flux_function`, whose docstring is shown below; `construct_flux_function` is not public API.

[docstring: construct_flux_function (src/problem.jl, line 435)]
signature: function construct_flux_function(q, D, Dp)

    construct_flux_function(q, D, Dp)

If `isnothing(q)`, then this returns the flux function based on the diffusion function `D` and
diffusion parameters `Dp`, so that the new function is

    (x, y, t, α, β, γ, _) -> -D(x, y, t, α*x + β*y + γ, Dp)[α, β]

Otherwise, just returns `q` again.


Additionally, `FVMProblem` merges the provided boundary conditions and internal conditions into a `Conditions` type, defined below; the documented fields of `Conditions` are public API.

[docstring: Conditions (src/conditions.jl, line 310)]
signature: struct Conditions{F <: Tuple} <: AbstractConditions

    Conditions{F} <: AbstractConditions

This is a `struct` that holds the boundary and internal conditions for the PDE. The constructor is

    Conditions(mesh::FVMGeometry, bc::BoundaryConditions, ic::InternalConditions=InternalConditions())

The fields are:

# Fields

  - `neumann_conditions::Dict{NTuple{2,Int},Int}`

A `Dict` that stores all [`Neumann`](@ref) edges `(u, v)` as keys, with keys mapping to indices
`idx` that refer to the corresponding condition function and parameters in `functions`.

  - `constrained_conditions::Dict{NTuple{2,Int},Int}`

A `Dict` that stores all [`Constrained`](@ref) edges `(u, v)` as keys, with keys mapping to indices
`idx` that refer to the corresponding condition function and parameters in `functions`.

  - `dirichlet_conditions::Dict{Int,Int}`

A `Dict` that stores all [`Dirichlet`](@ref) points `u` as keys, with keys mapping to indices
`idx` that refer to the corresponding condition function and parameters in `functions`.

  - `dudt_conditions::Dict{Int,Int}`

A `Dict` that stores all [`Dudt`](@ref) points `u` as keys, with keys mapping to indices
`idx` that refer to the corresponding condition function and parameters in `functions`.

  - `functions::F<:Tuple`

The functions that define the boundary and internal conditions. The `i`th function should correspond to the part of the boundary of
the `mesh` corresponding to the `i`th boundary index, as defined in DelaunayTriangulation.jl. The `i`th function is stored
as a [`ParametrisedFunction`](@ref).


Note that the functions in `Conditions` get wrapped into a `ParametrisedFunction` type, which is public API.

[docstring: ParametrisedFunction (src/conditions.jl, line 16)]
signature: struct ParametrisedFunction{F <: Function, P} <: Function

    ParametrisedFunction{F<:Function,P} <: Function

This is a `struct` that wraps a function `f` and some parameters `p` into a single object.

# Fields

  - `fnc::F`

The function that is wrapped.

  - `parameters::P`

The parameters that are wrapped.


# `SteadyFVMProblem`: Making the problem a steady-state problem

To make an `FVMProblem` a steady-state problem, meaning that you are solving

```math
\div \vb q(\vb x, t, u) = S(\vb x, t, u)
```

rather than

```math
\pdv{u(\vb x, t)}{t} + \div \vb q(\vb x, t, u) = S(\vb x, t, u),
```

than you need to wrap the `FVMProblem` inside a `SteadyFVMProblem`, defined below; the fields of `SteadyFVMProblem` are public API.

[docstring: SteadyFVMProblem (src/problem.jl, line 184)]
signature: struct SteadyFVMProblem{P <: AbstractFVMProblem, M <: FVMGeometry} <: AbstractFVMProblem

    SteadyFVMProblem(prob::AbstractFVMProblem)

This is a wrapper for an `AbstractFVMProblem` that indicates that the problem is to be solved as a steady-state problem.
You can then solve the problem using [`solve(::SteadyFVMProblem, args...; kwargs...)`](@ref) from NonlinearSolve.jl. Note that you
need to have set the final time to `Inf` if you want a steady state out at infinity rather than some finite actual time.

See also [`FVMProblem`](@ref) and [`FVMSystem`](@ref).


# `FVMSystem`: Defining a system of PDEs

We also allow for systems of PDEs to be defined, where this system should take the form

```math
\begin{equation*}
\begin{aligned}
\pdv{u_1(\vb x, t)}{t} + \div \vb q_1(\vb x, t, u_1, \ldots, u_n) &= S_1(\vb x, t, u_1, \ldots, u_n), \\
\pdv{u_2(\vb x, t)}{t} + \div \vb q_2(\vb x, t, u_1, \ldots, u_n) &= S_2(\vb x, t, u_1, \ldots, u_n), \\
&\vdots \\
\pdv{u_n(\vb x, t)}{t} + \div \vb q_n(\vb x, t, u_1, \ldots, u_n) &= S_n(\vb x, t, u_1, \ldots, u_n).
\end{aligned}
\end{equation*}
```

To define this system, you need to provide an `FVMProblem` for each equation, and then construct an `FVMSystem` from these problems. The docstring for `FVMSystem` is below; the fields of `FVMSystem` are public API.

[docstring: FVMSystem (src/problem.jl, line 243)]
signature: struct FVMSystem{N, FG, P, IC, FT, F, S, FF} <: AbstractFVMProblem

    FVMSystem(prob1, prob2, ..., probN)

Constructs a representation for a system of PDEs, where each `probi` is
a [`FVMProblem`](@ref) for the `i`th component of the system.

For these [`FVMProblem`](@ref)s, the functions involved, such as the condition functions, should
all be defined so that the `u` argument assumes the form `u = (u₁, u₂, ..., uN)` (both `Tuple`s and `Vector`s will be passed),
where `uᵢ` is the solution for the `i`th component of the system. For the flux functions,
which for a [`FVMProblem`](@ref) takes the form

    q(x, y, t, α, β, γ, p) ↦ (qx, qy),

the same form is used, except `α`, `β`, `γ` are all `Tuple`s so that `α[i]*x + β[i]*y + γ[i]` is the
approximation to `uᵢ`.

!!! warning "Providing default flux functions"

    Due to this difference in flux functions, and the need to provide
    `α`, `β`, and `γ` to the flux function, for `FVMSystem`s you need to
    provide a flux function rather than a diffusion function. If you do
    provide a diffusion function, it will error when you try to solve
    the problem.

This problem is solved in the same way as a [`FVMProblem`](@ref), except the problem is defined such that
the solution returns a matrix at each time, where the `(j, i)`th component corresponds to the solution at the `i`th
node for the `j`th component.

See also [`FVMProblem`](@ref) and [`SteadyFVMProblem`](@ref).

!!! note


To construct a steady-state problem for an `FVMSystem`, you need to apply
[`SteadyFVMProblem`](@ref) to the system rather than first applying it to
each individual [`FVMProblem`](@ref) in the system.


If you want to make a steady-state problem for an `FVMSystem`, you should apply `SteadyFVMProblem` to `FVMSystem` rather than to each `FVMProblem` individually.

# `solve`: Solving the PDE

You can use `solve` from the SciMLBase ecosystem to solve these PDEs. This allows you to use [any of the available algorithms from DifferentialEquations.jl](https://docs.sciml.ai/DiffEqDocs/stable/solvers/ode_solve/) for solving these problems. For non-steady problems, the relevant function is (which is public API)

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


For steady-state problems, the algorithms to use are those from [NonlinearSolve.jl](https://docs.sciml.ai/NonlinearSolve/stable/). The relevant function is still `solve` and is public API:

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


These `solve` functions rely on `fvm_eqs!` for evaluating the equations. You should never need to use `fvm_eqs!` directly, unless you are using a differential-algebraic equation. The docstring for `fvm_eqs!` is below; this function is public API.

[docstring: fvm_eqs! (src/equations/main_equations.jl, line 28)]
signature: function fvm_eqs!(du, u, p, t)

    fvm_eqs!(du, u, p, t)

Computes the finite volume method equations for the current time `t`
and solution `u`. This function is public API.

The argument `p` depends on whether the problem is being solved
in parallel or not. If it is solved serially, than the fields are:

  - `p.prob`: The `prob <: AbstractFVMProblem`.
  - `p.parallel`: `Val(false)`.

If the problem is solved in parallel, then the fields are:

  - `p.prob`: The `prob <: AbstractFVMProblem`.
  - `p.parallel`: `Val(true)`.
  - `p.duplicated_du`: A `Matrix` of the same size as `du` that is used to store the contributions to `du` from each thread.
  - `p.solid_triangles`: A `Vector` of the solid triangles in the triangulation.
  - `p.solid_vertices`: A `Vector` of the solid vertices in the triangulation.
  - `p.chunked_solid_triangles`: A `Vector` of tuples of the form `(range, chunk_idx)` where `range` is a range of indices into `p.solid_triangles` and `chunk_idx` is the index of the chunk.
  - `p.boundary_edges`: A `Vector` of the boundary edges in the triangulation.
  - `p.chunked_boundary_edges`: A `Vector` of tuples of the form `(range, chunk_idx)` where `range` is a range of indices into `p.boundary_edges` and `chunk_idx` is the index of the chunk.

These fields are public API, although note that they are not intended to be modified by the user, and we may freely
add in new fields over new versions.


# Custom constraints

You can also provide custom constraints. Rather than outlining this precisely here, it is best explained in the tutorials, namely [this tutorial](tutorials/solving_mazes_with_laplaces_equation.md). We note that one useful function for this is `compute_flux`, which allows you to compute the flux across a given edge. The docstring for `compute_flux` is below, and this function is public API.

[docstring: compute_flux (src/problem.jl, line 468)]
signature: function compute_flux(prob::AbstractFVMProblem, i, j, u, t)

    compute_flux(prob::AbstractFVMProblem, i, j, u, t)

Given an edge with indices `(i, j)`, a solution vector `u`, a current time `t`,
and a problem `prob`, computes the flux `∇⋅q(x, y, t, α, β, γ, p) ⋅ n`,
where `n` is the normal vector to the edge, `q` is the flux function from `prob`,
`(x, y)` is the midpoint of the edge, `(α, β, γ)` are the shape function coefficients,
and `p` are the flux parameters from `prob`. If `prob` is an [`FVMSystem`](@ref), the returned
value is a `Tuple` for each individual flux. The normal vector `n` is a clockwise rotation of
the edge, meaning pointing right of the edge `(i, j)`.


# Piecewise linear interpolation

You can evaluate the piecewise linear interpolation corresponding to a solution using `pl_interpolate`, defined below; this function is public API.

[docstring: pl_interpolate (src/utils.jl, line 23)]
signature: function pl_interpolate(prob, T, u, x, y)

    pl_interpolate(prob, T, u, x, y)

Given a `prob <: AbstractFVMProblem`, a triangle `T` containing a point `(x, y)`,
and a set of function values `u` at the corresponding nodes of `prob`, interpolates
the solution at the point `(x, y)` using piecewise linear interpolation.


Better interpolants are available from [NaturalNeighbours.jl](https://github.com/DanielVandH/NaturalNeighbours.jl) - see the [this tutorial](tutorials/piecewise_linear_and_natural_neighbour_interpolation_for_an_advection_diffusion_equation.md) for some examples.
