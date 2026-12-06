# Docstrings from src/vfvm_assemblydata.jl (Julia; signature line and docstring only, code bodies not shown)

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

[docstring: nodefactors (src/vfvm_assemblydata.jl, line 21)]
signature: nodefactors::Array{Tv, 2}

Precomputed geometry factors for cell nodes.
This is a `ncells x nnodes_per_cell` full matrix.

[docstring: edgefactors (src/vfvm_assemblydata.jl, line 27)]
signature: edgefactors::Array{Tv, 2}

Precomputed geometry factors for cell edges
This is a `ncells x nedge_per_cell` full matrix.

[docstring: EdgewiseAssemblyData (src/vfvm_assemblydata.jl, line 39)]
signature: struct EdgewiseAssemblyData{Tv, Ti} <: AbstractAssemblyData{Tv, Ti}

    $(TYPEDEF)


$(TYPEDFIELDS)

[docstring: nodefactors (src/vfvm_assemblydata.jl, line 44)]
signature: nodefactors::SparseMatrixCSC{Tv, Ti}

Precomputed geometry factors for  nodes.
This is a `nnodes x nregions` sparse matrix.

[docstring: edgefactors (src/vfvm_assemblydata.jl, line 50)]
signature: edgefactors::SparseMatrixCSC{Tv, Ti}

Precomputed geometry factors for  edges
    This is a `nedges x nregions` sparse matrix.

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

[docstring: assemble_res_jac (src/vfvm_assemblydata.jl, line 350)]
signature: @inline function assemble_res_jac(

$(SIGNATURES)

Assemble residual and jacobian for edge (flux) functions. Parameters:

- `system`: System to be worked with
- `edge`: edge
- `asm_res(idofK,idofL,ispec)`: e.g. assemble local ispec to global degrees of freedom in unknowns
- `asm_jac(idofK,jdofK,idofL,jdofL,ispec,jspec)`: e.g.  assemble entry `ispec,jspec` of local jacobian into entry four entries defined by `idofK` and `idofL` of global matrix
- `asm_param(icellK,icellL,ispec,iparam)` shall assemble parameter derivatives

[docstring: assemble_res (src/vfvm_assemblydata.jl, line 390)]
signature: @inline function assemble_res(edge::Edge, system::AbstractSystem, asm_res::R) where {R}

$(SIGNATURES)

Assemble residual for edge (flux) functions.
See [`assemble_res_jac`](@ref) for more explanations.

[docstring: assemble_res_jac (src/vfvm_assemblydata.jl, line 413)]
signature: @inline function assemble_res_jac(

$(SIGNATURES)

Assemble residual and jacobian for boundary edge (flux) functions.
See [`assemble_res_jac`](@ref) for more explanations.

[docstring: assemble_res (src/vfvm_assemblydata.jl, line 453)]
signature: @inline function assemble_res(bedge::BEdge, system::AbstractSystem, asm_res::R) where {R}

$(SIGNATURES)

Assemble residual for boundary edge (flux) functions.
See [`assemble_res_jac`](@ref) for more explanations.
