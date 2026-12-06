# Docstrings from src/meshes/CutCellMeshes/embedding.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: embed_mesh (src/meshes/CutCellMeshes/embedding.jl, line 29)]
signature: function embed_mesh(

    embed_mesh(mesh_a::UnstructuredMesh{3}, mesh_b::UnstructuredMesh{3}; kwargs...)

Embed mesh B inside mesh A by removing overlapping cells from A, cutting
partially overlapping cells, and gluing the two meshes together.

The structure of mesh B is preserved exactly.  Cells in A that are entirely
inside B are removed.  Cells in A that are partially cut by the boundary of B
are split so that only the portion outside B remains.  The trimmed A and B are
then stitched together with `glue_mesh`.

# Keyword arguments
- `extra_out::Bool = false`: If `true`, return `(mesh, info)` where `info` is a
  `Dict{Symbol, Any}` containing:
  - `:cell_origin`:  `Vector{Symbol}` — `:mesh_a` or `:mesh_b` for each cell.
  - `:cell_index_a`: `Vector{Int}` — maps each cell to its index in the original
    mesh A (0 for cells from B).
  - `:cell_index_b`: `Vector{Int}` — maps each cell to its index in the original
    mesh B (0 for cells from A).
- `min_cut_fraction::Real = 0.01`: Passed to `cut_mesh` for volume filtering.
- `tol::Real = 1e-6`: Node merging tolerance for gluing.
- `face_tol::Real = 1e-4`: Face centroid proximity tolerance for gluing.
- `coplanar_tol::Real = 1e-3`: Coplanarity tolerance for gluing.
- `merge_faces::Bool = true`: Whether to merge coplanar faces after cutting.

Returns a new `UnstructuredMesh{3}`, or `(UnstructuredMesh{3}, Dict)` when
`extra_out=true`.

[docstring: _point_inside_mesh (src/meshes/CutCellMeshes/embedding.jl, line 180)]
signature: function _point_inside_mesh(

    _point_inside_mesh(pt, polys, normals, centroids)

Test whether a 3D point is inside a closed mesh defined by boundary face
polygons.  Uses ray-casting along the +x direction and counts crossings with
boundary face triangles.

[docstring: _point_in_face_polygon (src/meshes/CutCellMeshes/embedding.jl, line 223)]
signature: function _point_in_face_polygon(

    _point_in_face_polygon(pt, poly, normal)

Test whether a 3D point (assumed to be on the polygon's plane) lies inside
the polygon.  Projects to the polygon's local 2D frame and uses ray-casting.

[docstring: _remove_cells (src/meshes/CutCellMeshes/embedding.jl, line 247)]
signature: function _remove_cells(

    _remove_cells(mesh, keep) -> (new_mesh, cell_mapping)

Remove cells from a mesh.  `keep[c]` is `true` for cells to retain.
Returns the new mesh and a vector mapping new cell indices to old cell indices.
