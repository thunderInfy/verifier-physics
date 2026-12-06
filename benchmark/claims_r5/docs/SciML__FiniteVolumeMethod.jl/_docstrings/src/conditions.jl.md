# Docstrings from src/conditions.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: ParametrisedFunction (src/conditions.jl, line 16)]
signature: struct ParametrisedFunction{F <: Function, P} <: Function

    ParametrisedFunction{F<:Function,P} <: Function

This is a `struct` that wraps a function `f` and some parameters `p` into a single object.

# Fields

  - `fnc::F`

The function that is wrapped.

  - `parameters::P`

The parameters that are wrapped.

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

[docstring: raw (src/conditions.jl, line 68)]
signature: @doc raw"""

    Neumann 

Instance of a [`ConditionType`](@ref) used for declaring that an edge 
has a `Neumann` condition. `Neumann` conditions 
take the form 

```math
\vb q(x, y, t) \vdot \vu n_\sigma = a(x, y, t, u)
```

where $\vb q$ is the flux function and $\vu n_\sigma$ is the 
outward unit normal vector field on the associated edge (meaning, for example, 
the normal vector to an edge `pq` would point to the right of `pq`).

When providing a `Neumann` condition, the function you provide 
takes the form

    a(x, y, t, u, p)

where `(x, y)` is the point, `t` is the current time, and `u` is the 
solution at the point `(x, y)` at time `t`, as above, with an extra 
argument `p` for additional parameters. 

[docstring: raw (src/conditions.jl, line 89)]
signature: @doc raw"""

    Dudt 

Instance of a [`ConditionType`](@ref) used for declaring that an edge, 
or a point, has a `Dudt`-type boundary condition. `Dudt`-type 
conditions take the form

```math
\dv{u(x, y, t)}{t} = a(x, y, t, u).
```

When providing a `Dudt` condition, the function you provide
takes the form

    a(x, y, t, u, p)

where `(x, y)` is the point, `t` is the current time, and `u` is the
solution at the point `(x, y)` at time `t`, as above, with an extra 
argument `p` for additional parameters.

[docstring: raw (src/conditions.jl, line 110)]
signature: @doc raw"""

    Dirichlet

Instance of a [`ConditionType`](@ref) used for declaring that an edge,
or a point, has a `Dirichlet` boundary condition. `Dirichlet`
conditions take the form

```math
u(x, y, t) = a(x, y, t, u).
```

When providing a `Dirichlet` condition, the function you provide
takes the form

    a(x, y, t, u, p)

where `(x, y)` is the point, `t` is the current time, and `u` is the
solution at the point `(x, y)` at time `t`, as above, with an extra 
argument `p` for additional parameters.

[docstring: wrap_functions (src/conditions.jl, line 127)]
signature: @inline function wrap_functions(functions::Tuple, parameters)

    Constrained 

Instance of a [`ConditionType`](@ref) used for declaring that an edge
has a `Constrained` condition. When an edge has this condition associated with it, 
it will be treated as any normal edge and no boundary condition will be applied.
With this condition, it is assumed that you will later setup your problem as a 
differential-algebraic equation (DAE) and provide the appropriate constraints.
See the docs for some examples.

When you provide a `Constrained` condition, for certain technical reasons 
you do still need to provide a function that corresponds to it in the function list 
provided to [`BoundaryConditions`](@ref). For this function, any function will work, 
e.g. `sin` - it will not be called. The proper constraint function is to be provided after-the-fact, 
as explained in the docs.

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

[docstring: get_dudt_fidx (src/conditions.jl, line 342)]
signature: @inline get_dudt_fidx(conds::AbstractConditions, node)

    get_dudt_fidx(conds, node)

Get the index of the function that corresponds to the [`Dudt`](@ref) condition at `node`.

[docstring: get_neumann_fidx (src/conditions.jl, line 349)]
signature: @inline get_neumann_fidx(conds::AbstractConditions, i, j)

    get_neumann_fidx(conds, i, j)

Get the index of the function that corresponds to the [`Neumann`](@ref) condition at the edge `(i, j)`.

[docstring: get_dirichlet_fidx (src/conditions.jl, line 360)]
signature: @inline get_dirichlet_fidx(conds::AbstractConditions, node)

    get_dirichlet_fidx(conds, node)

Get the index of the function that corresponds to the [`Dirichlet`](@ref) condition at `node`.

[docstring: get_constrained_fidx (src/conditions.jl, line 367)]
signature: @inline get_constrained_fidx(conds::AbstractConditions, i, j)

    get_constrained_fidx(conds, i, j)

Get the index of the function that corresponds to the [`Constrained`](@ref) condition at the edge `(i, j)`.

[docstring: eval_condition_fnc (src/conditions.jl, line 380)]
signature: @inline eval_condition_fnc(

    eval_condition_fnc(conds, fidx, x, y, t, u)

Evaluate the function that corresponds to the condition at `fidx` at the point `(x, y)` at time `t` with solution `u`.

[docstring: is_dudt_node (src/conditions.jl, line 390)]
signature: @inline is_dudt_node(conds::AbstractConditions, node)

    is_dudt_node(conds, node)

Check if `node` has a [`Dudt`](@ref) condition.

[docstring: is_neumann_edge (src/conditions.jl, line 396)]
signature: @inline is_neumann_edge(conds::AbstractConditions, i, j)

    is_neumann_edge(conds, i, j)

Check if the edge `(i, j)` has a [`Neumann`](@ref) condition.

[docstring: is_dirichlet_node (src/conditions.jl, line 407)]
signature: @inline is_dirichlet_node(conds::AbstractConditions, node)

    is_dirichlet_node(conds, node)

Check if `node` has a [`Dirichlet`](@ref) condition.

[docstring: is_constrained_edge (src/conditions.jl, line 414)]
signature: @inline is_constrained_edge(conds::AbstractConditions, i, j)

    is_constrained_edge(conds, i, j)

Check if the edge `(i, j)` has a [`Constrained`](@ref) condition.

[docstring: has_constrained_edges (src/conditions.jl, line 425)]
signature: @inline has_constrained_edges(conds::AbstractConditions)

    has_constrained_edges(conds)

Check if any edge has a [`Constrained`](@ref) condition.

[docstring: has_neumann_edges (src/conditions.jl, line 432)]
signature: @inline has_neumann_edges(conds::AbstractConditions)

    has_neumann_edges(conds)

Check if any edge has a [`Neumann`](@ref) condition.

[docstring: has_condition (src/conditions.jl, line 439)]
signature: @inline has_condition(

    has_condition(conds, node)

Check if `node` has any condition.

[docstring: has_dirichlet_nodes (src/conditions.jl, line 449)]
signature: @inline has_dirichlet_nodes(conds::AbstractConditions)

    has_dirichlet_nodes(conds)

Check if any node has a [`Dirichlet`](@ref) condition.

[docstring: get_dirichlet_nodes (src/conditions.jl, line 456)]
signature: @inline get_dirichlet_nodes(conds::AbstractConditions)

    get_dirichlet_nodes(conds)

Get all nodes that have a [`Dirichlet`](@ref) condition.

[docstring: has_dudt_nodes (src/conditions.jl, line 463)]
signature: @inline has_dudt_nodes(conds::AbstractConditions)

    has_dudt_nodes(conds)

Check if any node has a [`Dudt`](@ref) condition.

[docstring: get_dudt_nodes (src/conditions.jl, line 470)]
signature: @inline get_dudt_nodes(conds::AbstractConditions)

    get_dudt_nodes(conds)

Get all nodes that have a [`Dudt`](@ref) condition.

[docstring: get_neumann_edges (src/conditions.jl, line 477)]
signature: @inline get_neumann_edges(conds::AbstractConditions)

    get_neumann_edges(conds)

Get all edges that have a [`Neumann`](@ref) condition.

[docstring: get_constrained_edges (src/conditions.jl, line 484)]
signature: @inline get_constrained_edges(conds::AbstractConditions)

    get_constrained_edges(conds)

Get all edges that have a [`Constrained`](@ref) condition.
