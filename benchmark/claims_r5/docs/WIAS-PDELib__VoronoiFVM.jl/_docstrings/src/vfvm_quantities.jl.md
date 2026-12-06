# Docstrings from src/vfvm_quantities.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: AbstractQuantity (src/vfvm_quantities.jl, line 7)]
signature: abstract type AbstractQuantity{Ti <: Integer} end

$(TYPEDEF)

Abstract supertype of quantities

[docstring: ContinuousQuantity (src/vfvm_quantities.jl, line 17)]
signature: struct ContinuousQuantity{Ti} <: AbstractQuantity{Ti}

$(TYPEDEF)

A continuous quantity is represented by exactly one species number

$(TYPEDFIELDS)

[docstring: ispec (src/vfvm_quantities.jl, line 21)]
signature: ispec::Ti

Species number representing the quantity

[docstring: id (src/vfvm_quantities.jl, line 27)]
signature: id::Ti

Quantity identifier allowing to use the quantity as index
in parameter fields

[docstring: ContinuousQuantity (src/vfvm_quantities.jl, line 41)]
signature: function ContinuousQuantity(sys::AbstractSystem, regions::AbstractVector; ispec = 0, id = 0)

     ContinuousQuantity(system,regions; ispec=0, id=0)


Add continuous quantity to the regions listed in `regions`.

Unless specified in `ispec`, the species number is generated
automatically.

Unless specified by `id`, the quantity ID is generated automatically.

[docstring: InterfaceQuantity (src/vfvm_quantities.jl, line 65)]
signature: struct InterfaceQuantity{Ti} <: AbstractQuantity{Ti}

$(TYPEDEF)

An interface quantity is represented by exactly one species number

$(TYPEDFIELDS)

[docstring: ispec (src/vfvm_quantities.jl, line 69)]
signature: ispec::Ti

Species number representing the quantity

[docstring: bregspec (src/vfvm_quantities.jl, line 74)]
signature: bregspec::Vector{Ti}

boundary regions, where interface quantity is defined

[docstring: id (src/vfvm_quantities.jl, line 80)]
signature: id::Ti

Quantity identifier allowing to use the quantity as index
in parameter fields

[docstring: InterfaceQuantity (src/vfvm_quantities.jl, line 94)]
signature: function InterfaceQuantity(sys::AbstractSystem{Tv, Tc, Ti, Tm}, bregions::AbstractVector; ispec = 0, id = 0) where {Tv, Tc, Ti, Tm}

     InterfaceQuantity(system,regions; ispec=0, id=0)


Add interface quantity to the boundary regions given in `breg`.

Unless specified in `ispec`, the species number is generated
automatically.

Unless specified by `id`, the quantity ID is generated automatically.

[docstring: DiscontinuousQuantity (src/vfvm_quantities.jl, line 118)]
signature: struct DiscontinuousQuantity{Ti} <: AbstractQuantity{Ti}

$(TYPEDEF)

A discontinuous quantity is represented by different species
in neighboring regions.

$(TYPEDFIELDS)

[docstring: regionspec (src/vfvm_quantities.jl, line 122)]
signature: regionspec::Vector{Ti}

Species numbers representing the quantity in each region

[docstring: id (src/vfvm_quantities.jl, line 128)]
signature: id::Ti

Quantity identifier allowing to use the quantity as index
in parameter fields

[docstring: DiscontinuousQuantity (src/vfvm_quantities.jl, line 142)]
signature: function DiscontinuousQuantity(

     DiscontinuousQuantity(system,regions; regionspec=nothing, id=0)


Add discontinuous quantity to the regions listed in `regions`.

Unless specified in `regionspec`, the species numbers for each region
are generated automatically.

Unless specified by `id`, the quantity ID is generated automatically.

[docstring: num_quantities (src/vfvm_quantities.jl, line 173)]
signature: num_quantities(system::AbstractSystem)

    $(SIGNATURES)

Number of quantities defined for system

[docstring: subgrids (src/vfvm_quantities.jl, line 181)]
signature: function subgrids(quantity::DiscontinuousQuantity, sys)

    subgrids(quantity, system)

Return a vector of subgrids containing a subgrid for each
region where discontinuous quantity is defined.

[docstring: subgrids (src/vfvm_quantities.jl, line 198)]
signature: function subgrids(quantity::InterfaceQuantity, sys)

    subgrids(quantity, system)

Return the subgrid where interface quantity is defined.

[docstring: views (src/vfvm_quantities.jl, line 209)]
signature: function views(U, quantity::DiscontinuousQuantity, subgrids, sys)

    views(quantity, subgrids,system)

Return a vector of solutions containing the solutions with respect tp
each region where discontinuous quantity is defined.

[docstring: boundary_dirichlet! (src/vfvm_quantities.jl, line 259)]
signature: function boundary_dirichlet!(sys::AbstractSystem, q::DiscontinuousQuantity, ibc, v)

    boundary_dirichlet(system, quantity, ibc, value)

Set Dirichlet boundary `value` for `quantity` at boundary `ibc`.

[docstring: getindex (src/vfvm_quantities.jl, line 320)]
signature: Base.getindex(q::ContinuousQuantity, node::AbstractNode)

    quantity[node]
    quantity[edge]
Return species number on [`AbstractNode`](@ref) or [`AbstractEdge`](@ref)

[docstring: getindex (src/vfvm_quantities.jl, line 333)]
signature: Base.getindex(q::DiscontinuousQuantity, bnode::BNode)

    quantity[bnode]
Return species number of discontinuous quantity region `ireg`  adjacent
to  [`BNode`](@ref) for outer boundary nodes.

[docstring: getindex (src/vfvm_quantities.jl, line 340)]
signature: Base.getindex(q::DiscontinuousQuantity, bnode::BNode, j)

    quantity[bnode,ireg]
Return species number of discontinuous quantity region `ireg`  adjacent
to  [`BNode`](@ref).

[docstring: getindex (src/vfvm_quantities.jl, line 346)]
signature: Base.getindex(u::AbstractEdgeData, q::AbstractQuantity, j)

    u[q,j]
Return value of quantity in unknowns on edge in flux callbacks.

[docstring: getindex (src/vfvm_quantities.jl, line 352)]
signature: Base.getindex(u::AbstractNodeData, q::AbstractQuantity)

    u[q]
Return value of quantity in unknowns on node in  node callbacks.

[docstring: setindex! (src/vfvm_quantities.jl, line 358)]
signature: Base.setindex!(f::AbstractNodeData, v, q::AbstractQuantity)

    f[q]=value
Set rhs value for quantity in callbacks

[docstring: getindex (src/vfvm_quantities.jl, line 364)]
signature: Base.getindex(u::BNodeUnknowns, q::DiscontinuousQuantity, j)

    u[q,ireg]
Return value of discontinuous quantity in unknowns adjacent to unknowns on boundary node.

[docstring: setindex! (src/vfvm_quantities.jl, line 371)]
signature: Base.setindex!(f::BNodeRHS, v, q::DiscontinuousQuantity, j)

    f[q,ireg]=v
Set rhs value for discontinuous quantity in adjacent regions of  boundary node.

[docstring: getindex (src/vfvm_quantities.jl, line 379)]
signature: Base.getindex(m::Matrix, q::AbstractQuantity, j)

    M[q,i]

Access columns  `M` using id of quantity `q`.
This is meant for nspecies x  nregions matrices e.g. defining parameters.

[docstring: setindex! (src/vfvm_quantities.jl, line 387)]
signature: Base.setindex!(m::Matrix, v, q::AbstractQuantity, j)

    M[q,i]

Set element of `M` using id of quantity `q`.
This is meant for nspecies x  nregions matrices  e.g. defining parameters.

[docstring: getindex (src/vfvm_quantities.jl, line 395)]
signature: Base.getindex(A::Vector, q::AbstractQuantity)

    A[q]

Access columns  of vectors `A` using id of quantity `q`.
This is meant for vectors indexed by species.

[docstring: setindex! (src/vfvm_quantities.jl, line 403)]
signature: Base.setindex!(A::Vector, v, q::AbstractQuantity)

    A[q]

Set element of `A` using id of quantity `q`
This is meant for vectors indexed by species.
