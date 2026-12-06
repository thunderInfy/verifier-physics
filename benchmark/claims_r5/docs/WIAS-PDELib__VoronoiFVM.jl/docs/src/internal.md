# Internal API


Besides of the interface methods for `VoronoiFVMDiffEq`, 
these are not exported and therefore should not be used outside of the package


## Wrapping evaluators for physics callbacks
[docstring: hasoutflow (src/vfvm_physics.jl, line 265)]
signature: hasoutflow(physics::Physics)

$(SIGNATURES)

Check if physics object has outflow callback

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

[docstring: ResEvaluator (src/vfvm_physics.jl, line 335)]
signature: function ResEvaluator(physics, data, symb::Symbol, uproto::Vector{Tv}, geom, nspec::Int) where {Tv}

     ResEvaluator(physics,symb,uproto,geom,nspec)

Constructor for ResEvaluator
- `physics` Physics object
- `symb`: symbol naming one of the functions in physics to be wrapped.
- `uproto`: solution vector prototype,
- `geom`: node, edge...
- `nspec`: number of species

[docstring: ResEvaluator (src/vfvm_physics.jl, line 311)]
signature: struct ResEvaluator{Tv <: Number, Func <: Function, G} <: AbstractEvaluator

    $(TYPEDEF)

Evaluator for functions from physics. Allows to call different types of physic functions (flux, reaction, source)
an provides  a common interface to different function formats (with data, without data etc.)

$(TYPEDFIELDS)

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

[docstring: evaluate! (src/vfvm_physics.jl, line 447)]
signature: function evaluate!(e::ResJacEvaluator, u)

$(TYPEDSIGNATURES)

Call function in evaluator, store result and jacobian in predefined memory.

[docstring: evaluate! (src/vfvm_physics.jl, line 364)]
signature: function evaluate!(e::ResEvaluator, u)

$(TYPEDSIGNATURES)

Call function in evaluator, store result in predefined memory.

[docstring: evaluate! (src/vfvm_physics.jl, line 374)]
signature: function evaluate!(e::ResEvaluator)

$(TYPEDSIGNATURES)

Call function in evaluator, store result in predefined memory.

[docstring: evaluate! (src/vfvm_physics.jl, line 447)]
signature: function evaluate!(e::ResJacEvaluator, u)

$(TYPEDSIGNATURES)

Call function in evaluator, store result and jacobian in predefined memory.

[docstring: res (src/vfvm_physics.jl, line 384)]
signature: res(e::ResEvaluator)

$(TYPEDSIGNATURES)

Retrieve evaluation result

[docstring: res (src/vfvm_physics.jl, line 459)]
signature: res(e::ResJacEvaluator)

$(TYPEDSIGNATURES)

Retrieve evaluation result

[docstring: ResJacEvaluator (src/vfvm_physics.jl, line 394)]
signature: struct ResJacEvaluator{Tv <: Number, Func <: Function, Cfg, Res, G} <: AbstractEvaluator

    $(TYPEDEF)

Evaluator for functions from physics and their Jacobians. Allows to call different types of physic functions (flux, reaction, source)
an provides  a common interface to different function formats (with data, without data etc.)

$(TYPEDFIELDS)

[docstring: ResJacEvaluator (src/vfvm_physics.jl, line 421)]
signature: function ResJacEvaluator(physics, data, symb::Symbol, uproto::Vector{Tv}, geom, nspec) where {Tv}

    $(SIGNATURES)

Constructor for ResJEvaluator
- `physics` Physics object
- `symb`: symbol naming one of the functions in physics to be wrapped.
- `uproto`: solution vector prototype,
- `geom`: node, edge...
- `nspec`: number of species

[docstring: ResJacEvaluator (src/vfvm_physics.jl, line 394)]
signature: struct ResJacEvaluator{Tv <: Number, Func <: Function, Cfg, Res, G} <: AbstractEvaluator

    $(TYPEDEF)

Evaluator for functions from physics and their Jacobians. Allows to call different types of physic functions (flux, reaction, source)
an provides  a common interface to different function formats (with data, without data etc.)

$(TYPEDFIELDS)

[docstring: ResJacEvaluator (src/vfvm_physics.jl, line 421)]
signature: function ResJacEvaluator(physics, data, symb::Symbol, uproto::Vector{Tv}, geom, nspec) where {Tv}

    $(SIGNATURES)

Constructor for ResJEvaluator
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

[docstring: evaluate! (src/vfvm_physics.jl, line 447)]
signature: function evaluate!(e::ResJacEvaluator, u)

$(TYPEDSIGNATURES)

Call function in evaluator, store result and jacobian in predefined memory.

[docstring: res (src/vfvm_physics.jl, line 384)]
signature: res(e::ResEvaluator)

$(TYPEDSIGNATURES)

Retrieve evaluation result

[docstring: res (src/vfvm_physics.jl, line 459)]
signature: res(e::ResJacEvaluator)

$(TYPEDSIGNATURES)

Retrieve evaluation result

[docstring: jac (src/vfvm_physics.jl, line 466)]
signature: jac(e::ResJacEvaluator)

$(TYPEDSIGNATURES)

Retrieve Jacobian

[docstring: isnontrivial (src/vfvm_physics.jl, line 322)]
signature: isnontrivial::Bool

 Is the function not nofunc 

[docstring: isnontrivial (src/vfvm_physics.jl, line 408)]
signature: isnontrivial::Bool

 Is the function not nofunc 

[docstring: isnontrivial (src/vfvm_physics.jl, line 473)]
signature: isnontrivial(e::AbstractEvaluator)

$(TYPEDSIGNATURES)

Does calling the evaluator giva nontrivial (nonzero) result?


## Manipulating systems
[docstring: update_grid_cellwise! (src/vfvm_system.jl, line 639)]
signature: function update_grid_cellwise!(system::AbstractSystem{Tv, Tc, Ti, Tm}, grid) where {Tv, Tc, Ti, Tm}

    update_grid_cellwise!(system)

Update cellwise assembly data for new grid

[docstring: update_grid_edgewise! (src/vfvm_system.jl, line 690)]
signature: function update_grid_edgewise!(system::AbstractSystem{Tv, Tc, Ti, Tm}, grid) where {Tv, Tc, Ti, Tm}

    update_grid_edgewise!(system)

Update edgewise assembly data for new grid

[docstring: sysmutatelock (src/vfvm_system.jl, line 522)]
signature: const sysmutatelock

    const sysmutatelock

Reentrant lock to safeguard mutating methods [`_complete!`](@ref) and [`update_grid!`](@ref).

[docstring: _complete! (src/vfvm_system.jl, line 530)]
signature: function _complete!(system::AbstractSystem{Tv, Tc, Ti, Tm}) where {Tv, Tc, Ti, Tm}

    _complete!(system)

Update grid and compile species information for system.
Uses a lock to ensure parallel access.


## Global node and edge assembly loops
[docstring: AbstractAssemblyData (src/vfvm_assemblydata.jl, line 7)]
signature: abstract type AbstractAssemblyData{Tv, Ti} end

    $(TYPEDEF)

Assembly of residual and Jacobian comes in two flavors, cellwise and edgewise assembly loops, see [`VoronoiFVM.System(grid;kwargs...)`](@ref).
The necessary data for assembly are held in structs which are subtypes of `AbstractAssemblyData`.

[docstring: CellwiseAssemblyData (src/vfvm_assemblydata.jl, line 16)]
signature: struct CellwiseAssemblyData{Tv, Ti} <: AbstractAssemblyData{Tv, Ti}

    $(TYPEDEF)
Data for cellwise assembly.


$(TYPEDFIELDS)

[docstring: EdgewiseAssemblyData (src/vfvm_assemblydata.jl, line 39)]
signature: struct EdgewiseAssemblyData{Tv, Ti} <: AbstractAssemblyData{Tv, Ti}

    $(TYPEDEF)


$(TYPEDFIELDS)

[docstring: nodebatch (src/vfvm_assemblydata.jl, line 72)]
signature: function nodebatch end

    nodebatch(assemblydata)

Outer range for node assembly loop. 

[docstring: noderange (src/vfvm_assemblydata.jl, line 79)]
signature: function noderange end

    noderange(assemblydata, i)

Inner range for node assembly loop. 

[docstring: edgebatch (src/vfvm_assemblydata.jl, line 86)]
signature: function edgebatch end

    nodebatch(assemblydata)

Outer range for edge assembly loop. 

[docstring: edgerange (src/vfvm_assemblydata.jl, line 93)]
signature: function edgerange end

    edgerange(assemblydata, i)

Inner range for edge assembly loop. 

[docstring: _fill! (src/vfvm_assemblydata.jl, line 126)]
signature: function _fill!(

    $(SIGNATURES)

Fill node with the help of assemblydata.

[docstring: _fill! (src/vfvm_assemblydata.jl, line 143)]
signature: function _fill!(

    $(SIGNATURES)

Fill boundary node with the help of assemblydata.

[docstring: _fill! (src/vfvm_assemblydata.jl, line 167)]
signature: function _fill!(

    $(SIGNATURES)

Fill edge with the help of assemblydata.

[docstring: _fill! (src/vfvm_assemblydata.jl, line 196)]
signature: function _fill!(

    $(SIGNATURES)

Fill boundary edge with the help of assemblydata.

[docstring: _fill! (src/vfvm_assemblydata.jl, line 215)]
signature: function _fill!(node::Node, asmdata::EdgewiseAssemblyData{Tv, Ti}, k, inode) where {Tv, Ti}

    $(SIGNATURES)

Fill node with the help of assemblydata.

[docstring: _fill! (src/vfvm_assemblydata.jl, line 226)]
signature: function _fill!(edge::Edge, asmdata::EdgewiseAssemblyData{Tv, Ti}, k, iedge) where {Tv, Ti}

    $(SIGNATURES)

Fill edge with the help of assemblydata.




## Local node and edge assembly loops

Local assembly methods organize the assembly of data to those degrees of freedom (dofs) which are defined for a given node or edge.
E.g. for an node residual for `nspec` defined species, only those entries need to be assembled into the global residual vector which correspond to actually defined degrees of freedom. 

Similarly for  `nspec x nspec` node Jacobian, an for the `nparam x nspec` parameter derivatives.

These local assembly methods organize the correct loops and call back to the concrete assembly methods passed to them.
These receive global degrees of freedom and the local species numbers to be handled. The callbacks can be used as well for other purposes than assembly

[docstring: assemble_res_jac (src/vfvm_assemblydata.jl, line 245)]
signature: @inline function assemble_res_jac(

$(SIGNATURES)

Assemble residual and jacobian for node functions. Parameters:

- `system`: System to be worked with
- `node`: node

- `asm_jac(idof,jdof,ispec,jspec)`: e.g.  assemble entry `ispec,jspec` of local jacobian into entry `idof,jdof` of global matrix
- `asm_param(K,ispec,iparam)` shall assemble parameter derivatives

[docstring: assemble_res_jac (src/vfvm_assemblydata.jl, line 278)]
signature: @inline function assemble_res_jac(

$(SIGNATURES)

Assemble residual and jacobian for boundary node functions.
See [`assemble_res_jac`](@ref) for more explanations.

[docstring: assemble_res_jac (src/vfvm_assemblydata.jl, line 350)]
signature: @inline function assemble_res_jac(

$(SIGNATURES)

Assemble residual and jacobian for edge (flux) functions. Parameters:

- `system`: System to be worked with
- `edge`: edge
- `asm_res(idofK,idofL,ispec)`: e.g. assemble local ispec to global degrees of freedom in unknowns
- `asm_jac(idofK,jdofK,idofL,jdofL,ispec,jspec)`: e.g.  assemble entry `ispec,jspec` of local jacobian into entry four entries defined by `idofK` and `idofL` of global matrix
- `asm_param(icellK,icellL,ispec,iparam)` shall assemble parameter derivatives

[docstring: assemble_res_jac (src/vfvm_assemblydata.jl, line 413)]
signature: @inline function assemble_res_jac(

$(SIGNATURES)

Assemble residual and jacobian for boundary edge (flux) functions.
See [`assemble_res_jac`](@ref) for more explanations.

[docstring: assemble_res (src/vfvm_assemblydata.jl, line 310)]
signature: @inline function assemble_res(node::Node, system::AbstractSystem, asm_res::R) where {R}

$(SIGNATURES)

Assemble residual for node functions.
See [`assemble_res_jac`](@ref) for more explanations.

[docstring: assemble_res (src/vfvm_assemblydata.jl, line 328)]
signature: @inline function assemble_res(bnode::BNode, system::AbstractSystem, asm_res::R) where {R}

$(SIGNATURES)

Assemble residual for boundary node functions.
See [`assemble_res_jac`](@ref) for more explanations.

[docstring: assemble_res (src/vfvm_assemblydata.jl, line 390)]
signature: @inline function assemble_res(edge::Edge, system::AbstractSystem, asm_res::R) where {R}

$(SIGNATURES)

Assemble residual for edge (flux) functions.
See [`assemble_res_jac`](@ref) for more explanations.

[docstring: assemble_res (src/vfvm_assemblydata.jl, line 453)]
signature: @inline function assemble_res(bedge::BEdge, system::AbstractSystem, asm_res::R) where {R}

$(SIGNATURES)

Assemble residual for boundary edge (flux) functions.
See [`assemble_res_jac`](@ref) for more explanations.

[docstring: check_allocs (src/VoronoiFVM.jl, line 69)]
signature: function check_allocs()

    check_allocs()

Should allocations be checked ?

[docstring: check_allocs! (src/VoronoiFVM.jl, line 80)]
signature: function check_allocs!(v::Bool)

    check_allocs!(bool)

Control allocation checks. 
To be used in CI due to https://github.com/JuliaLang/julia/issues/58634



## Degree of Freedom management



We distinguish
- active degrees of freedom: these are the actual degrees of freedom 
- degrees of freedom (dof)  potential degrees of freedom - the may be active dofs or dummy ones
  With sparse arrays there are no dummy ones, with dense arrays dummy are maske in the node_dof field
- species: each degree of freedom has associated the species it represents and the node index where it is localized  




[docstring: isnodespecies (src/vfvm_system.jl, line 764)]
signature: isnodespecies(system::AbstractSystem, ispec, inode)

$(SIGNATURES)

Check if species is defined in node.

[docstring: isregionspecies (src/vfvm_system.jl, line 777)]
signature: isregionspecies(system::AbstractSystem, ispec, ireg)

    $(SIGNATURES)

Check if species is defined in region.

[docstring: firstnodedof (src/vfvm_system.jl, line 791)]
signature: function firstnodedof end

    firstnodedof(system, inode)

Get first degree of freedom associated with node.

[docstring: lastnodedof (src/vfvm_system.jl, line 798)]
signature: function lastnodedof end

    lastnodedof(system, inode)

Get last  degree of freedom associated with node.

[docstring: getspecies (src/vfvm_system.jl, line 805)]
signature: function getspecies end

    getspecies(system,idof)

Get species associated to degree of freedom

[docstring: getnodedof (src/vfvm_system.jl, line 784)]
signature: function getnodedof end

    getnodedof(system,ispec,inode)

Get active or dummy degree of freedom associated with node and species

[docstring: increase_num_species! (src/vfvm_system.jl, line 371)]
signature: function increase_num_species!(system, maxspec)

     increase_num_species!(system,maxspec)

Increase number of species in system to maxspec by adding new rows to all  relevant
matrices.

[docstring: addzrows (src/vfvm_system.jl, line 343)]
signature: function addzrows(matrix::Matrix, maxrow)

    addzrows(matrix,maxrow)

Return matrix with number of rows increased to maxrow, and set
the new elements to zero.

[docstring: dofs (src/vfvm_densesolution.jl, line 68)]
signature: dofs(a::DenseSolutionArray)

$(SIGNATURES)

Vector of degrees of freedom in solution array.

[docstring: dofs (src/vfvm_sparsesolution.jl, line 59)]
signature: dofs(a::SparseSolutionArray)

$(SIGNATURES)

Vector of degrees of freedom in sparse solution array.



## Geometry data
[docstring: AbstractGeometryItem (src/VoronoiFVM.jl, line 93)]
signature: abstract type AbstractGeometryItem{Tc <: Number, Ti <: Integer} end

   $(TYPEDEF)

Abstract type for geometry items (node,bnode,edge, bedge)

[docstring: AbstractNode (src/vfvm_geometryitems.jl, line 36)]
signature: abstract type AbstractNode{Tc <: Number, Ti <: Integer} <: AbstractGeometryItem{Tc, Ti} end

$(TYPEDEF)

  Abstract type for nodes.

  `node[idim]` gives the the corresponding coordinate.

[docstring: AbstractNodeData (src/vfvm_geometryitems.jl, line 46)]
signature: abstract type AbstractNodeData{Tv <: Number} <: AbstractVector{Tv} end

$(TYPEDEF)

Abstract type for data on nodes.
`u[ispec]` accesses value of species at this node.

[docstring: AbstractEdge (src/vfvm_geometryitems.jl, line 76)]
signature: abstract type AbstractEdge{Tv <: Number, Ti <: Integer} <: AbstractGeometryItem{Tv, Ti} end

$(TYPEDEF)

  Abstract type for edges

  `edge[idim,inode]` gives coordinate of node.

[docstring: AbstractEdgeData (src/vfvm_geometryitems.jl, line 86)]
signature: abstract type AbstractEdgeData{Tv <: Number} <: AbstractMatrix{Tv} end

$(TYPEDEF)

Abstract type for data on edges.
`u[ispec,inode]` accesses value of species at corresponding node.

[docstring: outflownode! (src/vfvm_geometryitems.jl, line 528)]
signature: function outflownode!(edge)

outflownode!(edge)
Set `edge.outflownode` entry.

[docstring: NodeUnknowns (src/vfvm_geometryitems.jl, line 204)]
signature: struct NodeUnknowns{Tv, Tc, Ti} <: AbstractNodeData{Tv}

$(TYPEDEF)

  Unknown data on node.

[docstring: NodeRHS (src/vfvm_geometryitems.jl, line 219)]
signature: struct NodeRHS{Tv, Tc, Ti} <: AbstractNodeData{Tv}

$(TYPEDEF)

RHS data on node.


## Global assembly & helpers

[docstring: solve_step! (src/vfvm_solver.jl, line 13)]
signature: function solve_step!(

$(SIGNATURES)

Solve time step problem. This is the core routine
for implicit Euler and stationary solve.

[docstring: solve_transient! (src/vfvm_solver.jl, line 267)]
signature: function solve_transient!(

        solve_transient(inival, system, times; kwargs...)
Solve transient or embedding problem.

[docstring: eval_and_assemble (src/vfvm_assembly.jl, line 492)]
signature: function eval_and_assemble(

   $(SIGNATURES)

Main assembly method.

Evaluate solution with result in right hand side F and 
assemble Jacobi matrix into system.matrix.

[docstring: _eval_and_assemble_generic_operator (src/vfvm_assembly.jl, line 627)]
signature: function _eval_and_assemble_generic_operator(system::AbstractSystem, matrix, generic_matrix, data, U, F)

Evaluate and assemble jacobian for generic operator part.

[docstring: _addnz (src/vfvm_assembly.jl, line 9)]
signature: @inline function _addnz(matrix::AbstractMatrix, i, j, v::Tv, fac, part = 1) where {Tv}

$(SIGNATURES)

Add value `v*fac` to matrix if `v` is nonzero

[docstring: _addnz (src/vfvm_assembly.jl, line 21)]
signature: @inline function _addnz(matrix::AbstractSparseMatrixCSC, i, j, v::Tv, fac, part = 1) where {Tv}

$(SIGNATURES)

Add value `v*fac` to matrix if `v` is nonzero

[docstring: _add (src/vfvm_densesolution.jl, line 78)]
signature: _add(U::DenseSolutionArray, idof, val)

$(TYPEDSIGNATURES)

Add residual value into global degree of freedom

(Internal method)

[docstring: _add (src/vfvm_sparsesolution.jl, line 177)]
signature: _add(U::SparseSolutionArray, idof, val)

$(TYPEDSIGNATURES)

Add residual value into global degree of freedom

(internal)


## Interface methods for `VoronoiFVMDiffEq.jl`
[docstring: _eval_res_jac! (src/vfvm_diffeq_interface.jl, line 10)]
signature: function _eval_res_jac!(state, u, t)

    $(SIGNATURES)

Evaluate functiaon and Jacobian at u if they have not been evaluated before at u.
See https://github.com/SciML/DifferentialEquations.jl/issues/521 for discussion of another way to do this.

Evaluation needs to be done with tstep=Inf, like for a stationary problem, because the ODE solvers
handle the time derivative. 

[docstring: eval_rhs! (src/vfvm_diffeq_interface.jl, line 31)]
signature: function eval_rhs!(du, u, state, t)

$(SIGNATURES)

Interpret the  discrete problem as an ODE/DAE problem. Provide the 
rhs function for [`SciMLBase.ODEFunction`](@ref).

[docstring: eval_jacobian! (src/vfvm_diffeq_interface.jl, line 44)]
signature: function eval_jacobian!(J, u, state, t)

$(SIGNATURES)

Interpret the  discrete problem as an ODE/DAE problem. Provide the 
jacobi matrix calculation function for [`SciMLBase.ODEFunction`](@ref)

[docstring: mass_matrix (src/vfvm_diffeq_interface.jl, line 58)]
signature: function mass_matrix(state::SystemState{Tv, TMatrix, TSolArray, TData}) where {Tv, TMatrix, TSolArray, TData}

$(SIGNATURES)

Calculate the mass matrix for use with [`SciMLBase.ODEFunction`](@ref).
Return a Diagonal matrix if it occurs to be diagonal, otherwise return a sparse matrix

[docstring: prepare_diffeq! (src/vfvm_diffeq_interface.jl, line 108)]
signature: function prepare_diffeq!(state, jacval, tjac)

$(SIGNATURES)
Prepare system for use with VoronoiFVMDiffEq.

- `jacval`: value at which to evaluate jacobian to obtatin prototype
- `tjac`: time moment for jacobian

Returns a prototype for the jacobian.


## Misc tools
[docstring: solutionarray (src/vfvm_densesolution.jl, line 27)]
signature: solutionarray(u::Matrix{T}) where {T}

solutionarray(a::Matrix)

[docstring: solutionarray (src/vfvm_sparsesolution.jl, line 33)]
signature: solutionarray(a::SparseMatrixCSC{Tv, Ti}) where {Tv, Ti}

solutionarray(a::SparseMatrixCSC)

[docstring: integrate (src/vfvm_formfactors.jl, line 347)]
signature: function integrate(::Type{<:Cartesian2D}, coordl, coordr, hnormal, velofunc; kwargs...)

$(SIGNATURES)

This is an internal function to integrate `velofunc` along the edge ``\\sigma=\\overline{\\mathtt{coordl}\\,\\mathtt{coordr}}``
between the ``x_K`` and ``x_L`` where ``\\mathtt{hnormal}=x_K-x_L`` using [Simpson's Rule](https://en.wikipedia.org/wiki/Simpson%27s_rule).
To be precise, compute for a cartesian coordinate system:
``\\int_{\\sigma} \\mathbf{v} \\cdot \\mathbf{n} \\,\\mathrm{ds} \\lvert x_K - x_L \\rvert / \\lvert\\sigma\\rvert``.

[docstring: integrate (src/vfvm_formfactors.jl, line 365)]
signature: function integrate(::Type{<:Cylindrical2D}, coordl, coordr, hnormal, velofunc; kwargs...)

$(SIGNATURES)

This is an internal function similar to `integrate(::Type{<:Cartesian2D},...)`, but computes instead
``\\int_{\\sigma} r \\, \\mathbf{v} \\cdot \\mathbf{n} \\,\\mathrm{ds} \\lvert x_K - x_L \\rvert / \\left ( \\lvert\\sigma\\rvert r(\\mathrm{mid}(\\sigma)) \\right )``
where ``r(\\mathrm{mid}(\\sigma))`` is the ``r``-coordinate of the mid-point of ``\\sigma``.

[docstring: integrate (src/vfvm_postprocess.jl, line 18)]
signature: function integrate(

    integrate(system,F,U; boundary=false, data=system.physics.data)

Integrate node function (same signature as reaction or storage)
 `F` of  solution vector `U` region-wise over domain or boundary.
The result is an `nspec x nregion` matrix
``\\int_{\\Omega_j} F_i(U)\\, dx`` or ``\\int_{\\Gamma_j} F_i(U)\\, ds``.

[docstring: integrate (src/vfvm_postprocess.jl, line 80)]
signature: function integrate(

    integrate(system,F, Ut; boundary=false, data=system.physics.data)

Integrate transient solution vector region-wise over domain or boundary.
The result is an `nspec x nregion x nsteps` DiffEqArray
``\\int_{\\Omega_j} F_i(U_k)\\, dx`` or ``\\int_{\\Gamma_j} F_i(U_k)\\, ds``.

[docstring: integrate (src/vfvm_postprocess.jl, line 98)]
signature: function integrate(system::AbstractSystem, U::AbstractMatrix; kwargs...)

    integrate(system,U; boundary=false)

Integrate solution vector region-wise over domain or boundary.
The result is an `nspec x nregion ` matrix
``\\int_{\\Omega_j} U_i\\, dx`` or ``\\int_{\\Gamma_j} U_i\\, ds``.

[docstring: integrate (src/vfvm_formfactors.jl, line 347)]
signature: function integrate(::Type{<:Cartesian2D}, coordl, coordr, hnormal, velofunc; kwargs...)

$(SIGNATURES)

This is an internal function to integrate `velofunc` along the edge ``\\sigma=\\overline{\\mathtt{coordl}\\,\\mathtt{coordr}}``
between the ``x_K`` and ``x_L`` where ``\\mathtt{hnormal}=x_K-x_L`` using [Simpson's Rule](https://en.wikipedia.org/wiki/Simpson%27s_rule).
To be precise, compute for a cartesian coordinate system:
``\\int_{\\sigma} \\mathbf{v} \\cdot \\mathbf{n} \\,\\mathrm{ds} \\lvert x_K - x_L \\rvert / \\lvert\\sigma\\rvert``.

[docstring: integrate (src/vfvm_formfactors.jl, line 365)]
signature: function integrate(::Type{<:Cylindrical2D}, coordl, coordr, hnormal, velofunc; kwargs...)

$(SIGNATURES)

This is an internal function similar to `integrate(::Type{<:Cartesian2D},...)`, but computes instead
``\\int_{\\sigma} r \\, \\mathbf{v} \\cdot \\mathbf{n} \\,\\mathrm{ds} \\lvert x_K - x_L \\rvert / \\left ( \\lvert\\sigma\\rvert r(\\mathrm{mid}(\\sigma)) \\right )``
where ``r(\\mathrm{mid}(\\sigma))`` is the ``r``-coordinate of the mid-point of ``\\sigma``.

[docstring: integrate (src/vfvm_postprocess.jl, line 18)]
signature: function integrate(

    integrate(system,F,U; boundary=false, data=system.physics.data)

Integrate node function (same signature as reaction or storage)
 `F` of  solution vector `U` region-wise over domain or boundary.
The result is an `nspec x nregion` matrix
``\\int_{\\Omega_j} F_i(U)\\, dx`` or ``\\int_{\\Gamma_j} F_i(U)\\, ds``.

[docstring: integrate (src/vfvm_postprocess.jl, line 80)]
signature: function integrate(

    integrate(system,F, Ut; boundary=false, data=system.physics.data)

Integrate transient solution vector region-wise over domain or boundary.
The result is an `nspec x nregion x nsteps` DiffEqArray
``\\int_{\\Omega_j} F_i(U_k)\\, dx`` or ``\\int_{\\Gamma_j} F_i(U_k)\\, ds``.

[docstring: integrate (src/vfvm_postprocess.jl, line 98)]
signature: function integrate(system::AbstractSystem, U::AbstractMatrix; kwargs...)

    integrate(system,U; boundary=false)

Integrate solution vector region-wise over domain or boundary.
The result is an `nspec x nregion ` matrix
``\\int_{\\Omega_j} U_i\\, dx`` or ``\\int_{\\Gamma_j} U_i\\, ds``.

[docstring: doolittle_ludecomp! (src/vfvm_functions.jl, line 98)]
signature: @inline function doolittle_ludecomp!(LU)

    $(SIGNATURES)

Non-pivoting inplace LU factorization using Doolittle's method.
Adapted from https://en.wikipedia.org/wiki/LU_decomposition#MATLAB_code_example.

[docstring: doolittle_lusolve! (src/vfvm_functions.jl, line 123)]
signature: @inline function doolittle_lusolve!(LU, b)

$(SIGNATURES)

Non-pivoting inplace  upper and lower triangular solve of matrix
factorized with `doolittle_ludecomp!`.
Adapted from https://en.wikipedia.org/wiki/LU_decomposition#MATLAB_code_example.

[docstring: bernoulli_horner (src/vfvm_functions.jl, line 15)]
signature: function bernoulli_horner(x)

$(SIGNATURES)

Calculation of Bernoulli function via Horner scheme based on Taylor
coefficients around 0.

[docstring: _warn (src/vfvm_logging_exceptions.jl, line 71)]
signature: function _warn(str)

    _warn(str)

Warning output, either via @warn or via println.
In Pluto notebooks, @warn is always used.

[docstring: _warn (src/vfvm_logging_exceptions.jl, line 104)]
signature: function _warn(err, backtrace)

      _warn(error, backtrace)
Print error when catching exceptions

[docstring: _info (src/vfvm_logging_exceptions.jl, line 89)]
signature: function _info(str)

    _info(str)

Info output, either via @info or via println.
