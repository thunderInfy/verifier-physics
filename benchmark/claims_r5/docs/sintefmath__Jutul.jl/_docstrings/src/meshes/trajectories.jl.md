# Docstrings from src/meshes/trajectories.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: find_enclosing_cells (src/meshes/trajectories.jl, line 60)]
signature: function find_enclosing_cells(

    find_enclosing_cells(G, traj; geometry = tpfv_geometry(G), extra_out = false)

Find the cell indices of cells in the mesh `G` that are intersected by a given
piecewise linear trajectory `traj`. `traj` can be either a matrix with equal
number of columns as dimensions in G (i.e. three columns for 3D) or a `Vector`
of `SVector` instances with the same length.

The cells are returned in the order they are first visited when traversing the
trajectory from the first to the last point.

The search is done by computing the intersections between each segment of the
trajectory and the faces of the mesh. The crossing direction at each face
determines which cell the trajectory enters, so that each part of the
trajectory between two consecutive face intersections can be assigned to a
single cell. A uniform background grid of buckets is used to limit the number of
faces that must be checked for each segment.

The optional argument `geometry` is used to define the centroids and normals
used in the calculations. You can precompute this if you need to perform many
searches.

If `extra_out = true`, the function returns `(cells, extra)` where `extra` is a
`Dict` with the following per-cell entries (ordered as `cells`):
- `:lengths`: Length of the trajectory inside the cell.
- `:direction`: Mean direction of the trajectory inside the cell, scaled so that
  `direction .* lengths` is the vector sum of the subsegments inside the cell.
- `:normed_direction`: The vector sum of the subsegments divided by the
  dimensions of the cell.
- `:centroids`: Length-weighted centroid of the subsegments inside the cell.

`use_boundary` is by default set to `false`. If set to true, the boundary
normals from the geometry are used to determine if the trajectory enters or
exits the mesh at a boundary face. This requires that the boundary normals are
oriented outwards, which is currently not the case for all meshes from
downstream packages. Otherwise, the vector from the cell centroid to the
boundary face centroid is used.

`atol` is the tolerance used when checking if faces are inside the bounding box
of the trajectory.

`cells` can be used to limit the search to a subset of cells in the mesh. By
default all cells are used. Faces between a cell in the subset and a cell
outside it are treated as boundary faces.

The keyword arguments `n` and `limit_box` are retained for backwards
compatibility and have no effect.

[docstring: segment_intersects_box (src/meshes/trajectories.jl, line 421)]
signature: function segment_intersects_box(a::SVector{D, T}, d::SVector{D, T}, lo, hi, atol) where {D, T}

    segment_intersects_box(a, d, lo, hi, atol)

Slab test: Check if the segment `a + t*d` for `t` in `[0, 1]` intersects the
axis-aligned box `[lo - atol, hi + atol]`.

[docstring: segment_face_intersections! (src/meshes/trajectories.jl, line 457)]
signature: function segment_face_intersections!(hits, a::SVector{3, T}, d::SVector{3, T}, node_points, nodes, center; ϵ = 1.0e-8) where {T}

    segment_face_intersections!(hits, a, d, node_points, nodes, center)

Find all intersections between the segment `a + t*d` for `t` in `[0, 1]` and the
face defined by `nodes`, and push `(t, cosθ)` to `hits` where `cosθ` is the
cosine of the angle between `d` and the local face normal at the intersection
(oriented by the node ordering of the face). In 3D, the face is triangulated as
a fan around `center`, and a segment can intersect a non-planar face more than
once. Segments that are parallel to the face are not considered intersecting.

[docstring: face_area_vector (src/meshes/trajectories.jl, line 515)]
signature: function face_area_vector(node_points::AbstractVector{SVector{3, T}}, nodes, center) where {T}

    face_area_vector(node_points, nodes, center)

Area-weighted normal of a face, oriented by the node ordering (consistent with
the normals used in `segment_face_intersections!`).

[docstring: find_enclosing_cell (src/meshes/trajectories.jl, line 556)]
signature: function find_enclosing_cell(

    find_enclosing_cell(G::UnstructuredMesh{D}, pt::SVector{D, T},
        normals::AbstractVector{SVector{D, T}},
        face_centroids::AbstractVector{SVector{D, T}},
        boundary_normals::AbstractVector{SVector{D, T}},
        boundary_centroids::AbstractVector{SVector{D, T}},
        cells = 1:number_of_cells(G)
    ) where {D, T}

Find enclosing cell of a point. This can be a bit expensive for larger meshes.
Recommended to use the more high level `find_enclosing_cells` instead.

[docstring: cells_inside_bounding_box (src/meshes/trajectories.jl, line 627)]
signature: function cells_inside_bounding_box(G::UnstructuredMesh, low_bb, high_bb; algorithm = :box, atol = 0.01)

cells_inside_bounding_box(G::UnstructuredMesh, low_bb, high_bb; algorithm = :box, atol = 0.01)
