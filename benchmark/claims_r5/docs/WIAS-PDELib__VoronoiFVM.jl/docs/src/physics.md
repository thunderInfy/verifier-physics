# Physics & special functions

## Physics callbacks
[docstring: AbstractPhysics (src/vfvm_physics.jl, line 7)]
signature: abstract type AbstractPhysics end

$(TYPEDEF)

Abstract type for physics.

[docstring: Physics (src/vfvm_physics.jl, line 67)]
signature: mutable struct Physics{

[code block removed]

Physics data record with the following fields:

$(TYPEDFIELDS)

[docstring: Physics (src/vfvm_physics.jl, line 205)]
signature: function Physics(;

````
Physics(;data=nothing,
         flux,
         reaction,
         edgereaction,
         storage,
         source,
         breaction,
         bstorage,
         boutflow,
         outflowboundaries,
         generic,
         generic_sparsity
    )
````

Constructor for physics data. For the meaning of the optional keyword arguments, see [`VoronoiFVM.System(grid::ExtendableGrid; kwargs...)`](@ref).

[docstring: Physics (src/vfvm_physics.jl, line 67)]
signature: mutable struct Physics{

[code block removed]

Physics data record with the following fields:

$(TYPEDFIELDS)

[docstring: Physics (src/vfvm_physics.jl, line 205)]
signature: function Physics(;

````
Physics(;data=nothing,
         flux,
         reaction,
         edgereaction,
         storage,
         source,
         breaction,
         bstorage,
         boutflow,
         outflowboundaries,
         generic,
         generic_sparsity
    )
````

Constructor for physics data. For the meaning of the optional keyword arguments, see [`VoronoiFVM.System(grid::ExtendableGrid; kwargs...)`](@ref).

[docstring: show (src/vfvm_physics.jl, line 43)]
signature: Base.show(io::IO, ::MIME"text/plain", this::AbstractData) = showstruct(io, this)

    $(TYPEDSIGNATURES)

Pretty print [`AbstractData`](@ref)

[docstring: show (src/vfvm_physics.jl, line 272)]
signature: function Base.show(io::IO, physics::AbstractPhysics)

$(SIGNATURES)

Show physics object

[docstring: AbstractData (src/vfvm_physics.jl, line 18)]
signature: abstract type AbstractData{Tv} end

$(TYPEDEF)

Abstract type for user data.

It is possible but not necessary to make user data a subtype of AbstractData
and get a  prettyprinting show method.

[docstring: show (src/vfvm_physics.jl, line 43)]
signature: Base.show(io::IO, ::MIME"text/plain", this::AbstractData) = showstruct(io, this)

    $(TYPEDSIGNATURES)

Pretty print [`AbstractData`](@ref)

[docstring: show (src/vfvm_physics.jl, line 272)]
signature: function Base.show(io::IO, physics::AbstractPhysics)

$(SIGNATURES)

Show physics object

## Handling boundary conditions
Boundary conditions are handled in the  `bcondition` callback passed to the system constructor.
For being called in this callback, the following  functions are available

[docstring: boundary_dirichlet! (src/vfvm_physics.jl, line 487)]
signature: function boundary_dirichlet!(y, u, bnode::AbstractGeometryItem, ispec, ireg, val; penalty = bnode.Dirichlet)

     boundary_dirichlet!(y,u,bnode,ispec,ireg,val)

Set Dirichlet boundary condition for species ispec at boundary ibc.

[docstring: boundary_dirichlet! (src/vfvm_physics.jl, line 504)]
signature: function boundary_dirichlet!(y, u, bnode::AbstractGeometryItem; species = 1, region = bnode.region, value = 0, penalty = bnode.Dirichlet)

     boundary_dirichlet!(y,u,bnode; kwargs...)

Keyword argument version:
- `species`: species number. Default: 1
- `region`: boundary region number. By default, all boundary regions.
- `value`: value 

[docstring: boundary_dirichlet! (src/vfvm_quantities.jl, line 259)]
signature: function boundary_dirichlet!(sys::AbstractSystem, q::DiscontinuousQuantity, ibc, v)

    boundary_dirichlet(system, quantity, ibc, value)

Set Dirichlet boundary `value` for `quantity` at boundary `ibc`.

[docstring: boundary_dirichlet! (src/vfvm_system.jl, line 853)]
signature: function boundary_dirichlet!(system::AbstractSystem{Tv}, ispec, ibc, v) where {Tv}

$(SIGNATURES)

Set Dirichlet boundary condition for species ispec at boundary ibc:

``u_{ispec}=v`` on ``\\Gamma_{ibc}``

!!! info  
    Starting with version 0.14, it is preferable to define boundary conditions within the `bcondition` physics callback

[docstring: boundary_dirichlet! (src/vfvm_system.jl, line 870)]
signature: function boundary_dirichlet!(system::AbstractSystem; species = 1, region = 1, value = 0)

      boundary_dirichlet!(system; kwargs...)

Keyword argument version:
- `species`: species number
- `region`: region number
- `value`: value

!!! info  
    Starting with version 0.14, it is preferable to define boundary conditions within the `bcondition` physics callback

[docstring: boundary_dirichlet! (src/vfvm_physics.jl, line 487)]
signature: function boundary_dirichlet!(y, u, bnode::AbstractGeometryItem, ispec, ireg, val; penalty = bnode.Dirichlet)

     boundary_dirichlet!(y,u,bnode,ispec,ireg,val)

Set Dirichlet boundary condition for species ispec at boundary ibc.

[docstring: boundary_dirichlet! (src/vfvm_physics.jl, line 504)]
signature: function boundary_dirichlet!(y, u, bnode::AbstractGeometryItem; species = 1, region = bnode.region, value = 0, penalty = bnode.Dirichlet)

     boundary_dirichlet!(y,u,bnode; kwargs...)

Keyword argument version:
- `species`: species number. Default: 1
- `region`: boundary region number. By default, all boundary regions.
- `value`: value 

[docstring: boundary_dirichlet! (src/vfvm_quantities.jl, line 259)]
signature: function boundary_dirichlet!(sys::AbstractSystem, q::DiscontinuousQuantity, ibc, v)

    boundary_dirichlet(system, quantity, ibc, value)

Set Dirichlet boundary `value` for `quantity` at boundary `ibc`.

[docstring: boundary_dirichlet! (src/vfvm_system.jl, line 853)]
signature: function boundary_dirichlet!(system::AbstractSystem{Tv}, ispec, ibc, v) where {Tv}

$(SIGNATURES)

Set Dirichlet boundary condition for species ispec at boundary ibc:

``u_{ispec}=v`` on ``\\Gamma_{ibc}``

!!! info  
    Starting with version 0.14, it is preferable to define boundary conditions within the `bcondition` physics callback

[docstring: boundary_dirichlet! (src/vfvm_system.jl, line 870)]
signature: function boundary_dirichlet!(system::AbstractSystem; species = 1, region = 1, value = 0)

      boundary_dirichlet!(system; kwargs...)

Keyword argument version:
- `species`: species number
- `region`: region number
- `value`: value

!!! info  
    Starting with version 0.14, it is preferable to define boundary conditions within the `bcondition` physics callback

[docstring: boundary_neumann! (src/vfvm_physics.jl, line 533)]
signature: boundary_neumann!(y, u, bnode::AbstractGeometryItem, ispec, ireg, val)

     boundary_neumann!(y,u,bnode,ispec,ireg,val)

Set Neumann boundary condition for species ispec at boundary ibc.

[docstring: boundary_neumann! (src/vfvm_physics.jl, line 542)]
signature: function boundary_neumann!(y, u, bnode::AbstractGeometryItem; species = 1, region = bnode.region, value = 0)

     boundary_neumann!(y,u,bnode; kwargs...)
Keyword argument version:
- `species`: species number. Default: 1
- `region`: boundary region number. By default, all boundary regions.
- `value`: value

[docstring: boundary_neumann! (src/vfvm_system.jl, line 885)]
signature: function boundary_neumann!(system::AbstractSystem, ispec, ibc, v)

$(SIGNATURES)

Set Neumann boundary condition for species ispec at boundary ibc:

``\\mathrm{flux}_{ispec}\\cdot \\vec n=v`` on ``\\Gamma_{ibc}``
!!! info  
    Starting with version 0.14, it is preferable to define boundary conditions within the `bcondition` physics callback

[docstring: boundary_neumann! (src/vfvm_system.jl, line 900)]
signature: boundary_neumann!(system::AbstractSystem; species = 0, region = 0, value = 0)

      boundary_neumann!(system; kwargs...)
Keyword argument version:
- `species`: species number
- `region`: region number
- `value`: value
!!! info  
    Starting with version 0.14, it is preferable to define boundary conditions within the `bcondition` physics callback

[docstring: boundary_neumann! (src/vfvm_physics.jl, line 533)]
signature: boundary_neumann!(y, u, bnode::AbstractGeometryItem, ispec, ireg, val)

     boundary_neumann!(y,u,bnode,ispec,ireg,val)

Set Neumann boundary condition for species ispec at boundary ibc.

[docstring: boundary_neumann! (src/vfvm_physics.jl, line 542)]
signature: function boundary_neumann!(y, u, bnode::AbstractGeometryItem; species = 1, region = bnode.region, value = 0)

     boundary_neumann!(y,u,bnode; kwargs...)
Keyword argument version:
- `species`: species number. Default: 1
- `region`: boundary region number. By default, all boundary regions.
- `value`: value

[docstring: boundary_neumann! (src/vfvm_system.jl, line 885)]
signature: function boundary_neumann!(system::AbstractSystem, ispec, ibc, v)

$(SIGNATURES)

Set Neumann boundary condition for species ispec at boundary ibc:

``\\mathrm{flux}_{ispec}\\cdot \\vec n=v`` on ``\\Gamma_{ibc}``
!!! info  
    Starting with version 0.14, it is preferable to define boundary conditions within the `bcondition` physics callback

[docstring: boundary_neumann! (src/vfvm_system.jl, line 900)]
signature: boundary_neumann!(system::AbstractSystem; species = 0, region = 0, value = 0)

      boundary_neumann!(system; kwargs...)
Keyword argument version:
- `species`: species number
- `region`: region number
- `value`: value
!!! info  
    Starting with version 0.14, it is preferable to define boundary conditions within the `bcondition` physics callback

[docstring: boundary_robin! (src/vfvm_physics.jl, line 552)]
signature: boundary_robin!(y, u, bnode::AbstractGeometryItem, ispec, ireg, fac, val)

     boundary_robin!(y,u,bnode,ispec,ireg,fac,val)

Set Robin boundary condition for species ispec at boundary ibc.

[docstring: boundary_robin! (src/vfvm_physics.jl, line 562)]
signature: function boundary_robin!(y, u, bnode::AbstractGeometryItem; species = 1, region = bnode.region, factor = 0, value = 0)

     boundary_robin!(y,u,bnode, args...; kwargs...)
Keyword argument version:
- `species`: species number. Default: 1
- `region`: boundary region number. By default, all boundary regions.
- `factor`: factor
- `value`: value

[docstring: boundary_robin! (src/vfvm_system.jl, line 914)]
signature: function boundary_robin!(system::AbstractSystem, ispec, ibc, α, v)

$(SIGNATURES)

Set Robin boundary condition for species ispec at boundary ibc:

``\\mathrm{flux}_{ispec}\\cdot \\vec n + \\alpha u_{ispec}=v`` on ``\\Gamma_{ibc}``

!!! info  
    Starting with version 0.14, it is preferable to define boundary conditions within the `bcondition` physics callback

[docstring: boundary_robin! (src/vfvm_system.jl, line 930)]
signature: function boundary_robin!(system::AbstractSystem; species = 0, region = 0, factor = 0, value = 0)

      boundary_robin!(system; kwargs...)
Keyword argument version:
- `species`: species number
- `region`: region number
- `factor`: factor
- `value`: value
!!! info  
    Starting with version 0.14, it is preferable to define boundary conditions within the `bcondition` physics callback

[docstring: boundary_robin! (src/vfvm_physics.jl, line 552)]
signature: boundary_robin!(y, u, bnode::AbstractGeometryItem, ispec, ireg, fac, val)

     boundary_robin!(y,u,bnode,ispec,ireg,fac,val)

Set Robin boundary condition for species ispec at boundary ibc.

[docstring: boundary_robin! (src/vfvm_physics.jl, line 562)]
signature: function boundary_robin!(y, u, bnode::AbstractGeometryItem; species = 1, region = bnode.region, factor = 0, value = 0)

     boundary_robin!(y,u,bnode, args...; kwargs...)
Keyword argument version:
- `species`: species number. Default: 1
- `region`: boundary region number. By default, all boundary regions.
- `factor`: factor
- `value`: value

[docstring: boundary_robin! (src/vfvm_system.jl, line 914)]
signature: function boundary_robin!(system::AbstractSystem, ispec, ibc, α, v)

$(SIGNATURES)

Set Robin boundary condition for species ispec at boundary ibc:

``\\mathrm{flux}_{ispec}\\cdot \\vec n + \\alpha u_{ispec}=v`` on ``\\Gamma_{ibc}``

!!! info  
    Starting with version 0.14, it is preferable to define boundary conditions within the `bcondition` physics callback

[docstring: boundary_robin! (src/vfvm_system.jl, line 930)]
signature: function boundary_robin!(system::AbstractSystem; species = 0, region = 0, factor = 0, value = 0)

      boundary_robin!(system; kwargs...)
Keyword argument version:
- `species`: species number
- `region`: region number
- `factor`: factor
- `value`: value
!!! info  
    Starting with version 0.14, it is preferable to define boundary conditions within the `bcondition` physics callback

[docstring: ramp (src/vfvm_physics.jl, line 516)]
signature: function ramp(t; dt = (0, 0.1), du = (0, 0))

       ramp(t; kwargs...)
Ramp function for specifying time dependent boundary conditions

Keyword arguments:
- `dt`: Tuple: start and end time of ramp. Default: `(0,0.1)`
- `du`: Tuple: values at start and end time. Default: `(0,0)`


### Outflow boundary conditions
These are characterized by the `boutflow` physics callback and 
and the `outflowboundaries` keyword argument in the system
resp. physics constructor. See also the 
[corresponding notebook](https://WIAS-PDELib.github.io/VoronoiFVM.jl/dev/nbhtml/outflow/)

[docstring: hasoutflownode (src/vfvm_geometryitems.jl, line 501)]
signature: hasoutflownode(edge)

hasoutflownode(edge)

Check if one node of the edge is situated on a boundary region listed in `outflowboundaries`, see
  [`struct Physics`].

[docstring: isoutflownode (src/vfvm_geometryitems.jl, line 508)]
signature: isoutflownode(edge, inode)

isoutflownode(edge,inode)

Check if inode (1 or 2) is an outflow node.

[docstring: isoutflownode (src/vfvm_geometryitems.jl, line 515)]
signature: isoutflownode(edge, inode, iregion)

isoutflownode(edge,inode,irefgion)

Check if inode (1 or 2) is an outflow node on boundary region `iregion`.

[docstring: outflownode (src/vfvm_geometryitems.jl, line 435)]
signature: outflownode::Int

Outflow node

[docstring: outflownode (src/vfvm_geometryitems.jl, line 522)]
signature: outflownode(edge)

outflownode(edge)

Return outflow node of edge (1 or 2).

[docstring: calc_divergences (src/vfvm_formfactors.jl, line 487)]
signature: function calc_divergences(sys, evelo, bfvelo)

$(SIGNATURES)

Calculate for each Voronoi cell associated with a node of sys.grid
the divergence of the velocity field used to obtain `evelo` and `bfvelo` via 
[`edgevelocities`](@ref) and [`bfacevelocities`](@ref) by means of summing
all `evelos` and `bfvelos` per Voronoi cell.


## Coupling to flow

[docstring: edgevelocities (ext/VoronoiFVMExtendableFEMBaseExt.jl, line 114)]
signature: function VoronoiFVM.edgevelocities(grid::ExtendableGrid, vel::FEVectorBlock; kwargs...)

$(SIGNATURES)

Compute [`VoronoiFVM.edgevelocities`](@ref) for a finite element flow field computed
by [`ExtendableFEM`](https://github.com/WIAS-PDELib/ExtendableFEM.jl).

[docstring: edgevelocities (src/vfvm_formfactors.jl, line 397)]
signature: function edgevelocities(grid, velofunc::F; kwargs...) where {F}

$(SIGNATURES)

Project velocity onto grid edges.
That is, we compute the path integrals of the given `velofunc` along the 
Voronoi cell edges as provided by [`integrate`](@ref).

[docstring: bfacevelocities (ext/VoronoiFVMExtendableFEMBaseExt.jl, line 135)]
signature: function VoronoiFVM.bfacevelocities(grid::ExtendableGrid, vel::FEVectorBlock; kwargs...)

$(SIGNATURES)

Compute [`VoronoiFVM.bfacevelocities`](@ref) for a finite element flow field computed
by [`ExtendableFEM`](https://github.com/WIAS-PDELib/ExtendableFEM.jl).

[docstring: bfacevelocities (src/vfvm_formfactors.jl, line 450)]
signature: function bfacevelocities(grid::ExtendableGrid{Tc, Ti}, velofunc::F; kwargs...) where {Tc, Ti, F}

$(SIGNATURES)

Similar to [`edgevelocities`](@ref), but for boundary faces.

[docstring: bfacenodefactors (src/vfvm_formfactors.jl, line 544)]
signature: bfacenodefactors(sys)

$(SIGNATURES)

Node form factors per boundary face


## Edge and node data
[docstring: Node (src/vfvm_geometryitems.jl, line 102)]
signature: mutable struct Node{Tc, Ti} <: AbstractNode{Tc, Ti}

$(TYPEDEF)

  Structure holding local node information.

$(TYPEDFIELDS)

[docstring: BNode (src/vfvm_geometryitems.jl, line 235)]
signature: mutable struct BNode{Td, Tc, Ti} <: AbstractNode{Tc, Ti}

$(TYPEDEF)

  Structure holding local boundary  node information.

$(TYPEDFIELDS)

[docstring: Edge (src/vfvm_geometryitems.jl, line 369)]
signature: mutable struct Edge{Tc, Ti} <: AbstractEdge{Tc, Ti}

$(TYPEDEF)

  Structure holding local edge information.

$(TYPEDFIELDS)

[docstring: BEdge (src/vfvm_geometryitems.jl, line 541)]
signature: mutable struct BEdge{Tc, Ti} <: AbstractEdge{Tc, Ti}

$(TYPEDEF)

  Structure holding local edge information.

$(TYPEDFIELDS)

[docstring: time (src/vfvm_geometryitems.jl, line 6)]
signature: time(item::AbstractGeometryItem)

time(edge_or_node)

Return actual simulation time stored in node or edge

[docstring: time (src/vfvm_geometryitems.jl, line 146)]
signature: time::Float64

System time

[docstring: time (src/vfvm_geometryitems.jl, line 286)]
signature: time::Float64

System time

[docstring: time (src/vfvm_geometryitems.jl, line 413)]
signature: time::Float64

System time

[docstring: time (src/vfvm_geometryitems.jl, line 584)]
signature: time::Float64

System time

[docstring: time (src/vfvm_history.jl, line 18)]
signature: time::Float64

 Elapsed time for solution 

[docstring: region (src/vfvm_geometryitems.jl, line 20)]
signature: region(item::AbstractGeometryItem)

region(edge_or_node)

Return region number node or edge is belonging to

[docstring: region (src/vfvm_geometryitems.jl, line 111)]
signature: region::Ti

Inner region number

[docstring: region (src/vfvm_geometryitems.jl, line 254)]
signature: region::Ti

Boundary region number

[docstring: region (src/vfvm_geometryitems.jl, line 383)]
signature: region::Ti

Inner region number corresponding to edge

[docstring: region (src/vfvm_geometryitems.jl, line 555)]
signature: region::Ti

Inner region number corresponding to edge

[docstring: partition (src/vfvm_geometryitems.jl, line 27)]
signature: ExtendableGrids.partition(item::AbstractGeometryItem)

partition(edge_or_node)

Return partition number node or edge is belonging to

[docstring: partition (src/vfvm_geometryitems.jl, line 116)]
signature: partition::Ti

Partition number

[docstring: partition (src/vfvm_geometryitems.jl, line 259)]
signature: partition::Ti

Partition number

[docstring: partition (src/vfvm_geometryitems.jl, line 388)]
signature: partition::Ti

Partition number

[docstring: partition (src/vfvm_geometryitems.jl, line 560)]
signature: partition::Ti

Partition number

[docstring: parameters (src/vfvm_geometryitems.jl, line 65)]
signature: function parameters(u::AbstractNodeData)

parameters(edge_or_node)

Return abstract vector of parameters passed via vector of unknowns.
This allows differentiation with respect to these parameters.

[docstring: embedparam (src/vfvm_geometryitems.jl, line 13)]
signature: embedparam(item::AbstractGeometryItem)

embedparam(edge_or_node)

Return embedding parameter stored in node or edge

[docstring: embedparam (src/vfvm_geometryitems.jl, line 151)]
signature: embedparam::Float64

Current value of embedding parameter

[docstring: embedparam (src/vfvm_geometryitems.jl, line 291)]
signature: embedparam::Float64

Current value of embedding parameter

[docstring: embedparam (src/vfvm_geometryitems.jl, line 418)]
signature: embedparam::Float64

Current value of embedding parameter

[docstring: embedparam (src/vfvm_geometryitems.jl, line 589)]
signature: embedparam::Float64

Current value of embedding parameter

[docstring: project (src/vfvm_geometryitems.jl, line 677)]
signature: function project(edge::Edge, vec)

project(edge, vector)

Project d-vector onto d-dimensional vector, i.e. calculate the dot product
of `vector` with the difference of the edge end coordinates.

[docstring: edgelength (src/vfvm_geometryitems.jl, line 669)]
signature: edgelength(edge::AbstractEdge)

edgelength(edge)

Return length of edge

[docstring: meas (src/vfvm_geometryitems.jl, line 655)]
signature: function meas(edge::AbstractEdge)

$(TYPEDSIGNATURES)

Calculate the length of an edge.


## Special functions
[docstring: fbernoulli (src/vfvm_functions.jl, line 49)]
signature: function fbernoulli(x)

$(SIGNATURES)

Bernoulli function ``B(x)=\\frac{x}{e^x-1}`` for exponentially fitted upwinding.

The name `fbernoulli` has been chosen to avoid confusion with `Bernoulli` from JuliaStats/Distributions.jl

Returns a real number containing the result.

While `x/expm1(x)`  appears to be sufficiently accurate for all `x!=0`, 
it's derivative calculated via `ForwardDiff.jl` is not, 
so we use the polynomial approximation in the  
interval `(-bernoulli_small_threshold, bernoulli_small_threshold)`. 

Also, see the discussion in [#117](https://github.com/WIAS-PDELib/VoronoiFVM.jl/issues/117).

[docstring: fbernoulli_pm (src/vfvm_functions.jl, line 78)]
signature: function fbernoulli_pm(x)

$(SIGNATURES)

Bernoulli function ``B(x)=\\frac{x}{e^x-1}`` for exponentially
fitted upwind, joint evaluation for positive and negative
argument

Usually, we need ``B(x), B(-x)`` together, 
and it is cheaper to calculate them together.

Returns two real numbers containing the result for argument
`x` and argument `-x`. 

For the general approach to the implementation, see the discussion in [`fbernoulli`](@ref).

[docstring: inplace_linsolve! (src/vfvm_functions.jl, line 152)]
signature: @inline function inplace_linsolve!(A, b)

$(SIGNATURES)

Non-allocating, non-pivoting inplace solution of square linear system of equations `A*x=b`
using [Doolittle's method](https://en.wikipedia.org/wiki/LU_decomposition#Doolittle_algorithm).

After solution, `A` will contain the LU factorization, and `b` the result.

A pivoting version is available with Julia v1.9.

[docstring: inplace_linsolve! (src/vfvm_functions.jl, line 166)]
signature: @inline function inplace_linsolve!(A, b, ipiv)

$(SIGNATURES)

Non-allocating, pivoting, inplace solution of square linear system of equations `A*x=b`
using LU factorization from RecursiveFactorizations.jl.  

After solution, `A` will contain the LU factorization, and `b` the result.
`ipiv` must be an Int64 vector of the same length as `b`.

[docstring: inplace_linsolve! (src/vfvm_functions.jl, line 152)]
signature: @inline function inplace_linsolve!(A, b)

$(SIGNATURES)

Non-allocating, non-pivoting inplace solution of square linear system of equations `A*x=b`
using [Doolittle's method](https://en.wikipedia.org/wiki/LU_decomposition#Doolittle_algorithm).

After solution, `A` will contain the LU factorization, and `b` the result.

A pivoting version is available with Julia v1.9.

[docstring: inplace_linsolve! (src/vfvm_functions.jl, line 166)]
signature: @inline function inplace_linsolve!(A, b, ipiv)

$(SIGNATURES)

Non-allocating, pivoting, inplace solution of square linear system of equations `A*x=b`
using LU factorization from RecursiveFactorizations.jl.  

After solution, `A` will contain the LU factorization, and `b` the result.
`ipiv` must be an Int64 vector of the same length as `b`.
