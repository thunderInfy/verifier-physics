# Docstrings from src/vfvm_physics.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: AbstractPhysics (src/vfvm_physics.jl, line 7)]
signature: abstract type AbstractPhysics end

$(TYPEDEF)

Abstract type for physics.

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

[docstring: Physics (src/vfvm_physics.jl, line 67)]
signature: mutable struct Physics{

[code block removed]

Physics data record with the following fields:

$(TYPEDFIELDS)

[docstring: flux (src/vfvm_physics.jl, line 88)]
signature: flux::Flux

Flux between neighboring control volumes: `flux(f,u,edge,data)`
should return in `f[i]` the flux of species i along the edge joining circumcenters
of neighboring control volumes.  u is a  2D array such that for species i,
`u[i,1]` and `u[i,2]` contain the unknown values at the corresponding ends of the edge.

[docstring: storage (src/vfvm_physics.jl, line 96)]
signature: storage::Storage

Storage term (term under time derivative): `storage(f,u,node,data)`

It should return in `f[i]` the storage term for the i-th equation. `u[i]` contains the value of
the i-th unknown.

[docstring: reaction (src/vfvm_physics.jl, line 104)]
signature: reaction::Reaction

Reaction term: `reaction(f,u,node,data)`

It should return in `f[i]` the reaction term for the i-th equation. `u[i]` contains the value of
the i-th unknown.

[docstring: edgereaction (src/vfvm_physics.jl, line 113)]
signature: edgereaction::EdgeReaction

Edge reaction term: `edgereaction(f,u,edge,data)`

It should return in `f[i]` the reaction term for the i-th equation. `u[i]` contains the value of
the i-th unknown.  u is a  2D array such that for species i,
`u[i,1]` and `u[i,2]` contain the unknown values at the corresponding ends of the edge.

[docstring: source (src/vfvm_physics.jl, line 120)]
signature: source::Source

Source term: `source(f,node,data)`.

It should return the in `f[i]` the value of the source term for the i-th equation.

[docstring: bflux (src/vfvm_physics.jl, line 126)]
signature: bflux::BFlux

Flux between neighboring control volumes on the boundary. Called on edges
fully adjacent to the boundary: `bflux(f,u,bedge,data)

[docstring: breaction (src/vfvm_physics.jl, line 132)]
signature: breaction::BReaction

Boundary reaction term: `breaction(f,u,node,data)`
Similar to reaction, but restricted to the inner or outer boundaries.

[docstring: bsource (src/vfvm_physics.jl, line 139)]
signature: bsource::BSource

Boundary source term: `bsource(f,node,data)`.

It should return in `f[i]` the value of the source term for the i-th equation.

[docstring: bstorage (src/vfvm_physics.jl, line 145)]
signature: bstorage::BStorage

Boundary storage term: `bstorage(f,u,node,data)`
Similar to storage, but restricted to the inner or outer boundaries.

[docstring: boutflow (src/vfvm_physics.jl, line 155)]
signature: boutflow::BOutflow

Outflow boundary term  `boutflow(f,u,edge,data)`
This function is called for edges (including interior ones) which have at least one ode
on one of the outflow boundaries. Within this function,
[`outflownode`](@ref) and  [`isoutflownode`](@ref) can be used to identify
that node.  There is some ambiguity in the case that both nodes are outflow
nodes, in that case it is assumed that the contribution is zero.

[docstring: outflowboundaries (src/vfvm_physics.jl, line 161)]
signature: outflowboundaries::Vector{Int}

List (Vector) of boundary regions which carry outflow boundary conditions.
Influences when `boutflow` is called.

[docstring: generic_operator (src/vfvm_physics.jl, line 168)]
signature: generic_operator::GenericOperator

Generic operator  `generic_operator(f,u,sys)`. 
This operator acts on the full solution `u` of a system. Sparsity
is detected automatically  unless `generic_operator_sparsity` is given.

[docstring: generic_operator_sparsity (src/vfvm_physics.jl, line 174)]
signature: generic_operator_sparsity::GenericOperatorSparsity

Function defining the sparsity structure of the generic operator.
This should return the sparsity pattern of the `generic_operator`.

[docstring: data (src/vfvm_physics.jl, line 180)]
signature: data::Data

User data (parameters).
This allows to pass various parameters to the callback functions.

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

[docstring: hasoutflow (src/vfvm_physics.jl, line 265)]
signature: hasoutflow(physics::Physics)

$(SIGNATURES)

Check if physics object has outflow callback

[docstring: show (src/vfvm_physics.jl, line 272)]
signature: function Base.show(io::IO, physics::AbstractPhysics)

$(SIGNATURES)

Show physics object

[docstring: AbstractEvaluator (src/vfvm_physics.jl, line 301)]
signature: abstract type AbstractEvaluator end

    $(TYPEDEF)

Abstract type for evaluator.

[docstring: ResEvaluator (src/vfvm_physics.jl, line 311)]
signature: struct ResEvaluator{Tv <: Number, Func <: Function, G} <: AbstractEvaluator

    $(TYPEDEF)

Evaluator for functions from physics. Allows to call different types of physic functions (flux, reaction, source)
an provides  a common interface to different function formats (with data, without data etc.)

$(TYPEDFIELDS)

[docstring: fwrap (src/vfvm_physics.jl, line 313)]
signature: fwrap::Func

 wrapper function in Format ready for Diffetential equations

[docstring: y (src/vfvm_physics.jl, line 315)]
signature: y::Vector{Tv}

 pre-allocated result 

[docstring: geom (src/vfvm_physics.jl, line 317)]
signature: geom::G

 Geometry object # geometry (node, edge...)

[docstring: nspec (src/vfvm_physics.jl, line 319)]
signature: nspec::Int

 number of species 

[docstring: isnontrivial (src/vfvm_physics.jl, line 322)]
signature: isnontrivial::Bool

 Is the function not nofunc 

[docstring: ResEvaluator (src/vfvm_physics.jl, line 335)]
signature: function ResEvaluator(physics, data, symb::Symbol, uproto::Vector{Tv}, geom, nspec::Int) where {Tv}

     ResEvaluator(physics,symb,uproto,geom,nspec)

Constructor for ResEvaluator
- `physics` Physics object
- `symb`: symbol naming one of the functions in physics to be wrapped.
- `uproto`: solution vector prototype,
- `geom`: node, edge...
- `nspec`: number of species

[docstring: evaluate! (src/vfvm_physics.jl, line 364)]
signature: function evaluate!(e::ResEvaluator, u)

$(TYPEDSIGNATURES)

Call function in evaluator, store result in predefined memory.

[docstring: evaluate! (src/vfvm_physics.jl, line 374)]
signature: function evaluate!(e::ResEvaluator)

$(TYPEDSIGNATURES)

Call function in evaluator, store result in predefined memory.

[docstring: res (src/vfvm_physics.jl, line 384)]
signature: res(e::ResEvaluator)

$(TYPEDSIGNATURES)

Retrieve evaluation result

[docstring: ResJacEvaluator (src/vfvm_physics.jl, line 394)]
signature: struct ResJacEvaluator{Tv <: Number, Func <: Function, Cfg, Res, G} <: AbstractEvaluator

    $(TYPEDEF)

Evaluator for functions from physics and their Jacobians. Allows to call different types of physic functions (flux, reaction, source)
an provides  a common interface to different function formats (with data, without data etc.)

$(TYPEDFIELDS)

[docstring: fwrap (src/vfvm_physics.jl, line 396)]
signature: fwrap::Func

 wrapper function in Format ready for Differential equations

[docstring: config (src/vfvm_physics.jl, line 398)]
signature: config::Cfg

 ForwardDiff.JacobianConfig 

[docstring: result (src/vfvm_physics.jl, line 400)]
signature: result::Res

 DiffResults.JacobianResult

[docstring: y (src/vfvm_physics.jl, line 402)]
signature: y::Vector{Tv}

 pre-allocated result 

[docstring: geom (src/vfvm_physics.jl, line 404)]
signature: geom::G

 Geometry object # geometry (node, edge...)

[docstring: nspec (src/vfvm_physics.jl, line 406)]
signature: nspec::Int

 number of species 

[docstring: isnontrivial (src/vfvm_physics.jl, line 408)]
signature: isnontrivial::Bool

 Is the function not nofunc 

[docstring: ResJacEvaluator (src/vfvm_physics.jl, line 421)]
signature: function ResJacEvaluator(physics, data, symb::Symbol, uproto::Vector{Tv}, geom, nspec) where {Tv}

    $(SIGNATURES)

Constructor for ResJEvaluator
- `physics` Physics object
- `symb`: symbol naming one of the functions in physics to be wrapped.
- `uproto`: solution vector prototype,
- `geom`: node, edge...
- `nspec`: number of species

[docstring: evaluate! (src/vfvm_physics.jl, line 447)]
signature: function evaluate!(e::ResJacEvaluator, u)

$(TYPEDSIGNATURES)

Call function in evaluator, store result and jacobian in predefined memory.

[docstring: res (src/vfvm_physics.jl, line 459)]
signature: res(e::ResJacEvaluator)

$(TYPEDSIGNATURES)

Retrieve evaluation result

[docstring: jac (src/vfvm_physics.jl, line 466)]
signature: jac(e::ResJacEvaluator)

$(TYPEDSIGNATURES)

Retrieve Jacobian

[docstring: isnontrivial (src/vfvm_physics.jl, line 473)]
signature: isnontrivial(e::AbstractEvaluator)

$(TYPEDSIGNATURES)

Does calling the evaluator giva nontrivial (nonzero) result?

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

[docstring: ramp (src/vfvm_physics.jl, line 516)]
signature: function ramp(t; dt = (0, 0.1), du = (0, 0))

       ramp(t; kwargs...)
Ramp function for specifying time dependent boundary conditions

Keyword arguments:
- `dt`: Tuple: start and end time of ramp. Default: `(0,0.1)`
- `du`: Tuple: values at start and end time. Default: `(0,0)`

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
