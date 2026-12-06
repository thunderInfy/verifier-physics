# Docstrings from src/meshes/CutCellMeshes/gluing.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: glue_mesh (src/meshes/CutCellMeshes/gluing.jl, line 43)]
signature: function glue_mesh(

    glue_mesh(mesh_a::UnstructuredMesh{3}, mesh_b::UnstructuredMesh{3}; kwargs...)

Glue two 3D `UnstructuredMesh` instances together by merging boundary faces
that are in close proximity. Nodes within distance `tol` are merged, and
overlapping boundary faces become new interior faces with the correct
neighborship. Non-overlapping boundary faces remain as boundary faces. Faces
may be split when only partially overlapping.

# Keyword arguments
- `tol::Real = 1e-6`: Distance tolerance for merging nodes.
- `face_tol::Real = 1e-4`: Tolerance for determining if two boundary face
   centroids are close enough to attempt intersection.
- `coplanar_tol::Real = 1e-3`: Maximum allowed normal-direction distance between
   two face planes for them to be considered coplanar and eligible for gluing.
- `area_tol::Real = 1e-10`: Minimum area for a face to be kept.
- `interface_point::Union{Nothing, AbstractVector} = nothing`: When provided
   together with `interface_normal`, only boundary faces whose centroids lie
   within `coplanar_tol` of the interface plane are considered for gluing.
   This prevents spurious matches between boundary faces far from the
   intended gluing interface.
- `interface_normal::Union{Nothing, AbstractVector} = nothing`: Unit normal
   of the interface plane (see `interface_point`).
- `extra_out::Bool = false`: If `true`, return `(mesh, info)` where `info` is
   a `Dict` with:
  - `:cell_index_a` – maps new cell indices to original cell indices in
    `mesh_a` (0 for cells from `mesh_b`).
  - `:cell_index_b` – maps new cell indices to original cell indices in
    `mesh_b` (0 for cells from `mesh_a`).
  - `:face_index_a` – maps new interior face to original face in `mesh_a`
    (0 otherwise).
  - `:face_index_b` – maps new interior face to original face in `mesh_b`
    (0 otherwise).
  - `:boundary_face_index_a` – maps new boundary face to original boundary
    face in `mesh_a` (0 otherwise).
  - `:boundary_face_index_b` – maps new boundary face to original boundary
    face in `mesh_b` (0 otherwise).
  - `:new_faces` – indices of newly created interior faces from gluing.

Returns a new `UnstructuredMesh`, or `(UnstructuredMesh, Dict)` when
`extra_out=true`.

[docstring: _polygon_normal_from_pts (src/meshes/CutCellMeshes/gluing.jl, line 542)]
signature: function _polygon_normal_from_pts(pts::AbstractVector{SVector{3, T}}) where {T}

    _polygon_normal_from_pts(pts)

Compute unit normal of a planar polygon from 3D points using Newell's method.

[docstring: _build_tangent_basis (src/meshes/CutCellMeshes/gluing.jl, line 563)]
signature: function _build_tangent_basis(normal::SVector{3, T}) where {T}

    _build_tangent_basis(normal)

Build an orthonormal (u, v) basis in the plane perpendicular to `normal`.

[docstring: _ensure_ccw_2d (src/meshes/CutCellMeshes/gluing.jl, line 576)]
signature: function _ensure_ccw_2d(poly::Vector{SVector{2, T}}) where {T}

    _ensure_ccw_2d(poly)

Ensure a 2D polygon has counter-clockwise winding order.
Uses the signed area (shoelace formula).

[docstring: _polygon_intersection_2d (src/meshes/CutCellMeshes/gluing.jl, line 600)]
signature: function _polygon_intersection_2d(

    _polygon_intersection_2d(subject, clip)

Compute the intersection of two 2D convex polygons using the
Sutherland-Hodgman algorithm. Both polygons are reoriented to
counter-clockwise winding before clipping. Returns a vector of 2D vertices.

[docstring: _compute_residual_polygons (src/meshes/CutCellMeshes/gluing.jl, line 650)]
signature: function _compute_residual_polygons(

    _compute_residual_polygons(face_poly, carved_polys, area_tol)

Compute the residual boundary polygon(s) after subtracting intersection regions
from a face polygon. For each carved polygon, clips the remaining pieces against
the complement of the carved polygon. Returns a list of residual convex polygons,
or empty if the face is fully consumed.

[docstring: _subtract_convex_2d (src/meshes/CutCellMeshes/gluing.jl, line 713)]
signature: function _subtract_convex_2d(

    _subtract_convex_2d(subject, clip)

Subtract convex polygon `clip` from convex polygon `subject`.
Returns a list of convex polygon pieces that cover subject \\ clip.
Uses successive clipping against the complement of each edge of clip.

[docstring: _split_polygon_by_line_2d (src/meshes/CutCellMeshes/gluing.jl, line 763)]
signature: function _split_polygon_by_line_2d(

    _split_polygon_by_line_2d(poly, point_on_line, inward_normal)

Split a 2D polygon by a line defined by a point and an inward normal.
Returns (inside, outside) where inside is the part on the inward side
and outside is the part on the outward side.

[docstring: _deduplicate_face_nodes (src/meshes/CutCellMeshes/gluing.jl, line 807)]
signature: function _deduplicate_face_nodes(nodes::Vector{Int})

    _deduplicate_face_nodes(nodes)

Remove consecutive duplicate node indices from a face node list, including
wrap-around (last == first). Returns a new vector. Faces with fewer than 3
unique nodes after deduplication are degenerate.

[docstring: _polygon_area_2d (src/meshes/CutCellMeshes/gluing.jl, line 830)]
signature: function _polygon_area_2d(poly::Vector{SVector{2, T}}) where {T}

    _polygon_area_2d(poly)

Compute the area of a 2D polygon using the shoelace formula.

[docstring: _cell_centroid_from_nodes (src/meshes/CutCellMeshes/gluing.jl, line 848)]
signature: function _cell_centroid_from_nodes(mesh::UnstructuredMesh{3}, cell::Int)

    _cell_centroid_from_nodes(mesh, cell)

Approximate centroid of a cell from all its unique node coordinates.

[docstring: _cell_centroid_from_nodes_b (src/meshes/CutCellMeshes/gluing.jl, line 863)]
signature: function _cell_centroid_from_nodes_b(

    _cell_centroid_from_nodes_b(mesh_b, cell_b, combined_nodes, node_map_b)

Approximate centroid of a cell from mesh_b using combined node coordinates.

[docstring: cut_and_displace_mesh (src/meshes/CutCellMeshes/gluing.jl, line 931)]
signature: function cut_and_displace_mesh(

    cut_and_displace_mesh(mesh::UnstructuredMesh{3}, plane::PlaneCut;
        constant = 0.0, shift_lr = 0.0, angle = 0.0,
        side = :positive, kwargs...)

Cut a 3D mesh along a plane using `cut_mesh`, displace one side, and glue the
two sides back together.  All three displacement operations act **in the plane**,
so the cut interface remains in contact (no gap, no collision).

Two in-plane tangent directions are defined automatically:

    t₁ = normalize(cross(n, ref))
    t₂ = cross(n, t₁)

where `n` is the plane normal and `ref` is a reference vector chosen to avoid
degeneracy.  `t₁` and `t₂` are orthogonal tangent directions within the cutting
plane.

The displacement applied to each node is the combination of:

1. A uniform shift along `t₁` (up-down):  `constant · t₁`
2. A uniform shift along `t₂` (left-right):  `shift_lr · t₂`
3. An in-plane rotation by `angle` (radians) around the plane normal `n`,
   pivoting at `plane.point`.

All three operations preserve the cut-surface contact (they slide points within
the plane but never move them out of it) and preserve cell volumes.

# Keyword arguments
- `constant::Real = 0.0`: Uniform shift along `t₁` (up-down direction).
- `shift_lr::Real = 0.0`: Uniform shift along `t₂` (left-right direction).
- `angle::Real = 0.0`: In-plane rotation (radians) around the plane normal `n`,
  pivoting at `plane.point`.
- `side::Symbol = :positive`: Which side to shift (`:positive` or `:negative`).
- `tol::Real = 1e-6`: Node-merge tolerance for gluing.
- `face_tol::Real = 1e-4`: Face centroid proximity tolerance.
- `coplanar_tol::Real = 1e-3`: Normal-direction coplanarity tolerance for face matching.
- `area_tol::Real = 1e-10`: Minimum face area to keep.
- `min_cut_fraction::Real = 0.05`: Passed to `cut_mesh`.
- `extra_out::Bool = false`: Return mapping information.

When `extra_out=true` the returned `Dict` contains:
- `:cell_index` – maps each new cell to its original cell index in the input
  `mesh` (composed through `cut_mesh` and `extract_submesh`).
- `:cell_side` – per cell, `:positive` or `:negative` indicating which side
  of the cut plane it belongs to.
- `:face_index_a`, `:face_index_b` – per interior face, index in the
  positive-side or negative-side sub-mesh (0 otherwise).
- `:boundary_face_index_a`, `:boundary_face_index_b` – same for boundary
  faces.
- `:new_faces` – indices of newly created interior faces from gluing.

Returns a new `UnstructuredMesh`, or `(UnstructuredMesh, Dict)` when
`extra_out=true`.

[docstring: _rebuild_mesh_with_nodes (src/meshes/CutCellMeshes/gluing.jl, line 1086)]
signature: function _rebuild_mesh_with_nodes(

    _rebuild_mesh_with_nodes(mesh, new_nodes)

Create a new UnstructuredMesh identical to `mesh` but with `new_nodes` as node
points.
