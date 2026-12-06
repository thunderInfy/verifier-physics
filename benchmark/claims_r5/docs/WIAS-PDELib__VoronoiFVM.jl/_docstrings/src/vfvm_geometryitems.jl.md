# Docstrings from src/vfvm_geometryitems.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: time (src/vfvm_geometryitems.jl, line 6)]
signature: time(item::AbstractGeometryItem)

time(edge_or_node)

Return actual simulation time stored in node or edge

[docstring: embedparam (src/vfvm_geometryitems.jl, line 13)]
signature: embedparam(item::AbstractGeometryItem)

embedparam(edge_or_node)

Return embedding parameter stored in node or edge

[docstring: region (src/vfvm_geometryitems.jl, line 20)]
signature: region(item::AbstractGeometryItem)

region(edge_or_node)

Return region number node or edge is belonging to

[docstring: partition (src/vfvm_geometryitems.jl, line 27)]
signature: ExtendableGrids.partition(item::AbstractGeometryItem)

partition(edge_or_node)

Return partition number node or edge is belonging to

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

[docstring: parameters (src/vfvm_geometryitems.jl, line 65)]
signature: function parameters(u::AbstractNodeData)

parameters(edge_or_node)

Return abstract vector of parameters passed via vector of unknowns.
This allows differentiation with respect to these parameters.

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

[docstring: Node (src/vfvm_geometryitems.jl, line 102)]
signature: mutable struct Node{Tc, Ti} <: AbstractNode{Tc, Ti}

$(TYPEDEF)

  Structure holding local node information.

$(TYPEDFIELDS)

[docstring: index (src/vfvm_geometryitems.jl, line 106)]
signature: index::Ti

Index in grid

[docstring: region (src/vfvm_geometryitems.jl, line 111)]
signature: region::Ti

Inner region number

[docstring: partition (src/vfvm_geometryitems.jl, line 116)]
signature: partition::Ti

Partition number

[docstring: nspec (src/vfvm_geometryitems.jl, line 121)]
signature: nspec::Ti

Number of species defined in node

[docstring: icell (src/vfvm_geometryitems.jl, line 126)]
signature: icell::Ti

Number of discretization cell the node is invoked from

[docstring: coord (src/vfvm_geometryitems.jl, line 131)]
signature: coord::Matrix{Tc}

Grid coordinates

[docstring: cellnodes (src/vfvm_geometryitems.jl, line 136)]
signature: cellnodes::Array{Ti, 2}

Grid cell nodes

[docstring: cellregions (src/vfvm_geometryitems.jl, line 141)]
signature: cellregions::Vector{Ti}

Grid cell regions

[docstring: time (src/vfvm_geometryitems.jl, line 146)]
signature: time::Float64

System time

[docstring: embedparam (src/vfvm_geometryitems.jl, line 151)]
signature: embedparam::Float64

Current value of embedding parameter

[docstring: fac (src/vfvm_geometryitems.jl, line 156)]
signature: fac::Float64

Form factor

[docstring: _idx (src/vfvm_geometryitems.jl, line 161)]
signature: _idx::Ti

Local loop index

[docstring: NodeUnknowns (src/vfvm_geometryitems.jl, line 204)]
signature: struct NodeUnknowns{Tv, Tc, Ti} <: AbstractNodeData{Tv}

$(TYPEDEF)

  Unknown data on node.

[docstring: NodeRHS (src/vfvm_geometryitems.jl, line 219)]
signature: struct NodeRHS{Tv, Tc, Ti} <: AbstractNodeData{Tv}

$(TYPEDEF)

RHS data on node.

[docstring: BNode (src/vfvm_geometryitems.jl, line 235)]
signature: mutable struct BNode{Td, Tc, Ti} <: AbstractNode{Tc, Ti}

$(TYPEDEF)

  Structure holding local boundary  node information.

$(TYPEDFIELDS)

[docstring: index (src/vfvm_geometryitems.jl, line 239)]
signature: index::Ti

Index in grid

[docstring: ibface (src/vfvm_geometryitems.jl, line 244)]
signature: ibface::Ti

BFace number it is called from

[docstring: ibnode (src/vfvm_geometryitems.jl, line 249)]
signature: ibnode::Ti

local node number

[docstring: region (src/vfvm_geometryitems.jl, line 254)]
signature: region::Ti

Boundary region number

[docstring: partition (src/vfvm_geometryitems.jl, line 259)]
signature: partition::Ti

Partition number

[docstring: nspec (src/vfvm_geometryitems.jl, line 266)]
signature: nspec::Ti

Number of species defined in node

[docstring: coord (src/vfvm_geometryitems.jl, line 271)]
signature: coord::Matrix{Tc}

Grid coordinates

[docstring: time (src/vfvm_geometryitems.jl, line 286)]
signature: time::Float64

System time

[docstring: embedparam (src/vfvm_geometryitems.jl, line 291)]
signature: embedparam::Float64

Current value of embedding parameter

[docstring: Edge (src/vfvm_geometryitems.jl, line 369)]
signature: mutable struct Edge{Tc, Ti} <: AbstractEdge{Tc, Ti}

$(TYPEDEF)

  Structure holding local edge information.

$(TYPEDFIELDS)

[docstring: index (src/vfvm_geometryitems.jl, line 373)]
signature: index::Ti

Index in grid

[docstring: node (src/vfvm_geometryitems.jl, line 378)]
signature: node::Vector{Ti}

Index

[docstring: region (src/vfvm_geometryitems.jl, line 383)]
signature: region::Ti

Inner region number corresponding to edge

[docstring: partition (src/vfvm_geometryitems.jl, line 388)]
signature: partition::Ti

Partition number

[docstring: nspec (src/vfvm_geometryitems.jl, line 393)]
signature: nspec::Ti

Number of species defined in edge

[docstring: icell (src/vfvm_geometryitems.jl, line 398)]
signature: icell::Ti

Number of discretization cell the edge is invoked from

[docstring: coord (src/vfvm_geometryitems.jl, line 403)]
signature: coord::Matrix{Tc}

Grid coordinates

[docstring: time (src/vfvm_geometryitems.jl, line 413)]
signature: time::Float64

System time

[docstring: embedparam (src/vfvm_geometryitems.jl, line 418)]
signature: embedparam::Float64

Current value of embedding parameter

[docstring: fac (src/vfvm_geometryitems.jl, line 423)]
signature: fac::Float64

Form factor

[docstring: _idx (src/vfvm_geometryitems.jl, line 428)]
signature: _idx::Ti

Local loop index

[docstring: outflownode (src/vfvm_geometryitems.jl, line 435)]
signature: outflownode::Int

Outflow node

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

[docstring: outflownode (src/vfvm_geometryitems.jl, line 522)]
signature: outflownode(edge)

outflownode(edge)

Return outflow node of edge (1 or 2).

[docstring: outflownode! (src/vfvm_geometryitems.jl, line 528)]
signature: function outflownode!(edge)

outflownode!(edge)
Set `edge.outflownode` entry.

[docstring: BEdge (src/vfvm_geometryitems.jl, line 541)]
signature: mutable struct BEdge{Tc, Ti} <: AbstractEdge{Tc, Ti}

$(TYPEDEF)

  Structure holding local edge information.

$(TYPEDFIELDS)

[docstring: index (src/vfvm_geometryitems.jl, line 545)]
signature: index::Ti

Index in grid

[docstring: node (src/vfvm_geometryitems.jl, line 550)]
signature: node::Vector{Ti}

Index

[docstring: region (src/vfvm_geometryitems.jl, line 555)]
signature: region::Ti

Inner region number corresponding to edge

[docstring: partition (src/vfvm_geometryitems.jl, line 560)]
signature: partition::Ti

Partition number

[docstring: nspec (src/vfvm_geometryitems.jl, line 565)]
signature: nspec::Ti

Number of species defined in edge

[docstring: icell (src/vfvm_geometryitems.jl, line 570)]
signature: icell::Ti

Number of discretization cell the edge is invoked from

[docstring: coord (src/vfvm_geometryitems.jl, line 575)]
signature: coord::Matrix{Tc}

Grid coordinates

[docstring: time (src/vfvm_geometryitems.jl, line 584)]
signature: time::Float64

System time

[docstring: embedparam (src/vfvm_geometryitems.jl, line 589)]
signature: embedparam::Float64

Current value of embedding parameter

[docstring: num_species (src/vfvm_geometryitems.jl, line 647)]
signature: @inline num_species(edge::AbstractEdge)

$(TYPEDSIGNATURES)

  Return number of species for edge

[docstring: meas (src/vfvm_geometryitems.jl, line 655)]
signature: function meas(edge::AbstractEdge)

$(TYPEDSIGNATURES)

Calculate the length of an edge.

[docstring: edgelength (src/vfvm_geometryitems.jl, line 669)]
signature: edgelength(edge::AbstractEdge)

edgelength(edge)

Return length of edge

[docstring: project (src/vfvm_geometryitems.jl, line 677)]
signature: function project(edge::Edge, vec)

project(edge, vector)

Project d-vector onto d-dimensional vector, i.e. calculate the dot product
of `vector` with the difference of the edge end coordinates.
