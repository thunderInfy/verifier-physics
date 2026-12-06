# Docstrings from src/basic_types.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: AbstractEquations (src/basic_types.jl, line 20)]
signature: abstract type AbstractEquations{NDIMS, NVARS} end

    AbstractEquations{NDIMS, NVARS}

An abstract supertype of specific equations such as the compressible Euler equations.
The type parameters encode the number of spatial dimensions (`NDIMS`) and the
number of primary variables (`NVARS`) of the physics model.

[docstring: AbstractMesh (src/basic_types.jl, line 28)]
signature: abstract type AbstractMesh{NDIMS} end

    AbstractMesh{NDIMS}

An abstract supertype of specific mesh types such as `TreeMesh` or `StructuredMesh`.
The type parameters encode the number of spatial dimensions (`NDIMS`).

[docstring: AbstractTensorProductMesh (src/basic_types.jl, line 49)]
signature: abstract type AbstractTensorProductMesh{NDIMS} <: AbstractMesh{NDIMS} end

    AbstractTensorProductMesh{NDIMS} <: AbstractMesh{NDIMS}

An abstract supertype of mesh types whose solvers (e.g., [`DGSEM`](@ref),
[`FDSBP`](@ref), and [`BlockFV`](@ref)) store solution data in a tensor-product
layout, i.e., with one index per spatial dimension for the nodes in each
element, such as `u[v, i, j, element]` in 2D.
Examples are:
- [`TreeMesh`](@ref)
- [`StructuredMesh`](@ref)
- [`UnstructuredMesh2D`](@ref)
- [`P4estMesh`](@ref)
- [`T8codeMesh`](@ref)

!!! note
    The term "tensor product" refers to this data layout, not only to the element shapes:
    A [`DGMultiMesh`](@ref) is *not* an `AbstractTensorProductMesh`,
    even if it consists of quadrilateral or hexahedral elements.

[docstring: boundary_condition_periodic (src/basic_types.jl, line 86)]
signature: const boundary_condition_periodic

    boundary_condition_periodic = Trixi.BoundaryConditionPeriodic()

A singleton struct indicating periodic boundary conditions.

[docstring: boundary_condition_do_nothing (src/basic_types.jl, line 147)]
signature: const boundary_condition_do_nothing

    boundary_condition_do_nothing = Trixi.BoundaryConditionDoNothing()

Imposing no boundary condition just evaluates the flux at the inner state.
This has the effect of extending the domain beyond the boundary with the same solution state as
in the interior.
Also applicable to parabolic equations.

[docstring: NodeIndex (src/basic_types.jl, line 172)]
signature: @enumx NodeIndex::Int8 Begin End IForward IBackward JForward JBackward

    NodeIndex

Enumeration describing how the volume node indices of an element are traversed
along one of its faces, e.g., at interfaces, boundaries, and mortars of a
[`P4estMesh`](@ref) or [`T8codeMesh`](@ref), or for a [`BoundaryConditionCoupled`](@ref).
A face is described by a tuple with one entry per spatial dimension, e.g.,
`(NodeIndex.End, NodeIndex.IForward)` in 2D for the right face (`x = +1`) of an element,
with nodes traversed in positive `y`-direction. The possible values are
- `NodeIndex.Begin`: the first node index (fixed along the face)
- `NodeIndex.End`: the last node index (fixed along the face)
- `NodeIndex.IForward`: increasing with the first surface index `i`
- `NodeIndex.IBackward`: decreasing with the first surface index `i`
- `NodeIndex.JForward`: increasing with the second surface index `j` (only in 3D)
- `NodeIndex.JBackward`: decreasing with the second surface index `j` (only in 3D)

The type of the values is `NodeIndex.T`.
