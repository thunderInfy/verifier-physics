# Docstrings from src/meshes/CutCellMeshes/merge_faces.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: merge_coplanar_faces (src/meshes/CutCellMeshes/merge_faces.jl, line 11)]
signature: function merge_coplanar_faces(

    merge_coplanar_faces(mesh; coplanar_tol=1e-8)

Post-process a mesh by merging coplanar faces that share the same cell pair
(for interior faces) or the same cell (for boundary faces) and share at least
two nodes.  The merged polygon is re-ordered so that its normal points from
left to right cell (interior) or outward from the cell (boundary).

Returns a new `UnstructuredMesh`.

[docstring: _merge_face_group! (src/meshes/CutCellMeshes/merge_faces.jl, line 95)]
signature: function _merge_face_group!(

    _merge_face_group!(out_nodes, out_meta, fgroup, done, mesh, node_points, tol, is_boundary)

Given a group of faces that all belong to the same cell pair (interior) or
same cell (boundary), find clusters of coplanar faces that share nodes and
merge each cluster into a single face.

[docstring: _chain_boundary_edges (src/meshes/CutCellMeshes/merge_faces.jl, line 274)]
signature: function _chain_boundary_edges(edges::Vector{Tuple{Int, Int}})

    _chain_boundary_edges(edges) -> Vector{Int}

Given a set of directed/undirected edges, chain them into a single polygon
boundary.  Returns an ordered list of node indices.

[docstring: _fix_interior_orientation! (src/meshes/CutCellMeshes/merge_faces.jl, line 317)]
signature: function _fix_interior_orientation!(

    _fix_interior_orientation!(nodes, node_points, left, right, mesh)

Ensure interior face normal (computed from node ordering) points from cell
`left` toward cell `right`.  If not, reverse the node order.

[docstring: _fix_boundary_orientation! (src/meshes/CutCellMeshes/merge_faces.jl, line 343)]
signature: function _fix_boundary_orientation!(

    _fix_boundary_orientation!(nodes, node_points, cell, mesh)

Ensure boundary face normal points outward (away from the cell).

[docstring: _approx_cell_centroid (src/meshes/CutCellMeshes/merge_faces.jl, line 368)]
signature: function _approx_cell_centroid(

    _approx_cell_centroid(mesh, cell)

Compute an approximate cell centroid by averaging the centroids of all
its faces (interior + boundary).

[docstring: _rebuild_mesh (src/meshes/CutCellMeshes/merge_faces.jl, line 399)]
signature: function _rebuild_mesh(

    _rebuild_mesh(mesh, node_points, face_nodes, face_neighbors, bnd_nodes, bnd_cells)

Build a new UnstructuredMesh from merged face data.

[docstring: _is_convex_polygon (src/meshes/CutCellMeshes/merge_faces.jl, line 475)]
signature: function _is_convex_polygon(

    _is_convex_polygon(pts, normal; tol=1e-10)

Check whether a 3D planar polygon (given as ordered vertices) is convex when
projected onto its plane.  `normal` is the face normal used to define the
winding direction.  All cross products of consecutive edge pairs must point
in the same direction as `normal` (or be zero for collinear edges).
