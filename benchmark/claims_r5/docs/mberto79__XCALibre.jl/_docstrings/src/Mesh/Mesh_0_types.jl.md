# Docstrings from src/Mesh/Mesh_0_types.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: Node (src/Mesh/Mesh_0_types.jl, line 15)]
signature: struct Node{SV3<:SVector{3,<:AbstractFloat}, UR<:UnitRange{<:Integer}}

[code block removed]

[docstring: Boundary (src/Mesh/Mesh_0_types.jl, line 28)]
signature: struct Boundary{S<:Symbol, UR<:UnitRange{<:Integer}}

[code block removed]

[docstring: Cell (src/Mesh/Mesh_0_types.jl, line 43)]
signature: struct Cell{F<:AbstractFloat, SV3<:SVector{3,F},UR<:UnitRange{<:Integer}}

[code block removed]

[docstring: Face3D (src/Mesh/Mesh_0_types.jl, line 101)]
signature: struct Face3D{

[code block removed]

[docstring: Mesh3 (src/Mesh/Mesh_0_types.jl, line 348)]
signature: struct Mesh3{VV, VTF, VR, VO, VI, VS, VB} <: AbstractMesh

    [code block removed]

3D unstructured mesh. `Mesh2` has identical fields. Each cell, face and node property is stored as
its own array; `mesh.cells`, `mesh.faces` and `mesh.nodes` return views that index as `Cell`,
`Face3D` and `Node` elements. Boundary faces come first in the face arrays.

```julia
    cell_centre::VV      # cell centroid coordinates
    cell_volume::VTF     # cell volumes
    cell_nodes_range::VR # range of each cell's nodes in cell_nodes
    cell_faces_range::VR # range of each cell's faces in cell_faces, cell_neighbours, cell_nsign
    cell_nodes::VI       # node IDs of each cell
    cell_faces::VI       # internal face IDs of each cell
    cell_neighbours::VI  # neighbour cell IDs across each cell face
    cell_nsign::VS       # face normal sign per cell face (1 or -1)
    face_nodes_range::VR # range of each face's nodes in face_nodes
    face_ownerCells::VO  # owner cell ID pair of each face (equal on boundary faces)
    face_centre::VV      # face centre coordinates
    face_normal::VV      # face unit normals
    face_e::VV           # unit vectors between owner cell centres
    face_area::VTF       # face areas
    face_delta::VTF      # distance between owner cell centres (boundary: cell centre to nearest face point)
    face_weight::VTF     # linear interpolation weights
    face_nodes::VI       # node IDs of each face
    face_gDiff::VTF      # Laplacian face coefficient (derived, see `_gDiff`)
    boundaries::VB       # boundary patches
    node_coords::VV      # node coordinates
    node_cells_range::VR # range of each node's cells in node_cells
    node_cells::VI       # cell IDs around each node
    get_float::VTF       # one-element array tagging the mesh float type
    get_int::VI          # one-element array tagging the mesh integer type
    boundary_cellsID::VI # owner cell ID of each boundary face
    boundary_cells::VI   # owner cells of boundary faces, each once (derived)
    boundary_cell_faces_range::VR # range of each boundary cell's faces in boundary_cell_faces
    boundary_cell_faces::VI # boundary face IDs grouped by owner cell, ascending within a cell
```

Kernels that add boundary-face contributions to cells loop over `boundary_cells` and, for each,
over its faces in `boundary_cell_faces`, so every cell sums its faces in one fixed order: results
do not depend on the thread count or the scheduling.

[docstring: print (src/Mesh/Mesh_0_types.jl, line 427)]
signature: print(io, output)

$meshType Mesh with:
-> $(length(mesh.cells)) cells
-> $(length(mesh.faces)) faces
-> $(length(mesh.nodes)) nodes
