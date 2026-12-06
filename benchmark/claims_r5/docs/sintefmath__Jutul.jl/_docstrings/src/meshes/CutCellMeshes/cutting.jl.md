# Docstrings from src/meshes/CutCellMeshes/cutting.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: cut_mesh (src/meshes/CutCellMeshes/cutting.jl, line 36)]
signature: function cut_mesh(

    cut_mesh(mesh::UnstructuredMesh{3}, plane::PlaneCut; kwargs...)
    cut_mesh(mesh::UnstructuredMesh{3}, surface::PolygonalSurface; kwargs...)

Cut an UnstructuredMesh in 3D by a planar constraint. Cells that are
intersected by the plane are split into two new cells, one on each side
of the plane.

- `mesh`: A 3D `UnstructuredMesh`
- `plane` or `surface`: The cutting constraint
- `min_cut_fraction`: Cells where the cut produces a sub-cell with volume
   less than this fraction of the original are left unsplit (default 0.05).
- `bounding_polygon`: Optional vector of 3D points defining a polygon in the
   cutting plane. Only cells whose centroid projects inside this polygon will
   be cut. If `nothing` (default), all intersected cells are cut.
- `clip_to_polygon`: If `true` and `bounding_polygon` is provided, cells that
   are partially inside the bounding polygon (any node projects inside) will
   also be cut. Default is `false`.
- `extra_out`: If `true`, return a tuple `(mesh, info_dict)` where `info_dict`
   contains:
   - `:cell_index`: Vector mapping each new cell to its original cell index.
   - `:face_index`: Vector mapping each new interior face to its original face
     index (0 for newly created cut faces).
   - `:boundary_face_index`: Vector mapping each new boundary face to its
     original boundary face index.
   - `:new_faces`: Vector of indices of the interior faces added by cutting.

Returns a new `UnstructuredMesh`, or `(UnstructuredMesh, Dict)` if `extra_out=true`.

[docstring: _expand_polygon (src/meshes/CutCellMeshes/cutting.jl, line 111)]
signature: function _expand_polygon(poly::Vector{SVector{3, T}}, frac = 0.02) where {T}

    _expand_polygon(poly, frac=0.02) -> Vector{SVector{3, T}}

Expand a polygon slightly outward from its centroid.  Each vertex is pushed
away from the centroid by `frac` times the centroid-to-vertex distance.  This
ensures that the point-in-polygon test reliably includes cells at shared edges
and vertices of adjacent polygons.

[docstring: cut_mesh (src/meshes/CutCellMeshes/cutting.jl, line 125)]
signature: function cut_mesh(

    cut_mesh(mesh, plane; partial_cut=:none, ...)

When `partial_cut` is `:positive` or `:negative`, only cells on the specified
side of the cutting plane are kept after cutting.  Cut cells lose their
sub-cell on the discarded side and the cut face becomes a new boundary face.
Uncut cells that lie entirely on the discarded side are removed.  When
`partial_cut=:none` (default), both sub-cells are kept (standard behaviour).

[docstring: cut_mesh (src/meshes/CutCellMeshes/cutting.jl, line 430)]
signature: function cut_mesh(

    cut_mesh(mesh::UnstructuredMesh{3}, cuts::Vector{Any}; kwargs...)

Cut an UnstructuredMesh in 3D by multiple cutting constraints. Performs one cut per element
in the vector, sequentially applying each cut to the result of the previous cut.

- `mesh`: A 3D `UnstructuredMesh`
- `cuts`: Vector of `PlaneCut` or `PolygonalSurface` objects
- `extra_out`: If `true`, return a tuple `(mesh, info_dict)` where `info_dict`
   contains:
   - `:cell_index`: Vector mapping each new cell to its original cell index.
   - `:face_index`: Vector mapping each new interior face to its original face
     index (0 for newly created cut faces).
   - `:boundary_face_index`: Vector mapping each new boundary face to its
     original boundary face index.
   - `:new_faces`: Vector of indices of the interior faces added by cutting.
   - `:cut_no`: Vector where `info_dict[:cut_no][f] = n` if face `f` was
     generated as a result of cut number `n`, and 0 if the face is not new
     (was part of the original mesh).

All other keyword arguments are passed to individual cut operations.

Returns a new `UnstructuredMesh`, or `(UnstructuredMesh, Dict)` if `extra_out=true`.

[docstring: dominant_side (src/meshes/CutCellMeshes/cutting.jl, line 556)]
signature: function dominant_side(fnodes, node_class)

    dominant_side(fnodes, node_class)

Determine which side of the plane a face is on.

[docstring: build_cut_mesh (src/meshes/CutCellMeshes/cutting.jl, line 590)]
signature: function build_cut_mesh(

    build_cut_mesh(mesh, plane, node_points, is_cut, cut_infos, node_class, get_intersection, extra_out, partial_cut, do_merge_faces)

Build the final mesh after cutting.

When `partial_cut` is `:positive` or `:negative`, only cells on the specified
side are kept.  Cut cells lose the sub-cell on the discarded side and the cut
face becomes a boundary face.  Uncut cells entirely on the discarded side are
removed.

When `do_merge_faces` is `true`, coplanar faces that share the same cell pair
(or same cell for boundary faces) and share at least two nodes are merged into
a single face.

[docstring: _add_face_or_bnd! (src/meshes/CutCellMeshes/cutting.jl, line 1028)]
signature: function _add_face_or_bnd!(nodes, left, right, old_face, add_int!, add_bnd!)

    _add_face_or_bnd!(nodes, left, right, old_face, add_int!, add_bnd!)

Helper: if both `left` and `right` are valid (non-zero) cell indices, add an
interior face; if only one is valid, add a boundary face on that cell; if
neither is valid, skip.
