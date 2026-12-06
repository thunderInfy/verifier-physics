# Docstrings from src/meshes/CutCellMeshes/geometry.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: signed_distance (src/meshes/CutCellMeshes/geometry.jl, line 7)]
signature: function signed_distance(plane::PlaneCut, pt::SVector{3})

    signed_distance(plane, point)

Compute the signed distance from `point` to the plane defined by `plane`.
Positive values are on the side of the normal.

[docstring: classify_point (src/meshes/CutCellMeshes/geometry.jl, line 17)]
signature: function classify_point(plane::PlaneCut, pt::SVector{3}; tol = 1.0e-12)

    classify_point(plane, pt; tol)

Return +1, -1, or 0 depending on whether `pt` is on the positive side,
negative side, or on the plane.

[docstring: edge_plane_intersection (src/meshes/CutCellMeshes/geometry.jl, line 34)]
signature: function edge_plane_intersection(p1::SVector{3, T}, p2::SVector{3, T}, plane::PlaneCut) where {T}

    edge_plane_intersection(p1, p2, plane)

Find the intersection point of line segment (p1, p2) with a plane.
Returns the intersection point. Assumes the segment does cross the plane.

[docstring: cell_bounding_box (src/meshes/CutCellMeshes/geometry.jl, line 51)]
signature: function cell_bounding_box(mesh::UnstructuredMesh{3}, cell::Int)

    cell_bounding_box(mesh, cell)

Compute the axis-aligned bounding box of a cell, returns (min_pt, max_pt).

[docstring: cell_nodes (src/meshes/CutCellMeshes/geometry.jl, line 77)]
signature: function cell_nodes(mesh::UnstructuredMesh{3}, cell::Int)

    cell_nodes(mesh, cell)

Get all unique node indices for a cell.

[docstring: classify_cell (src/meshes/CutCellMeshes/geometry.jl, line 101)]
signature: function classify_cell(mesh::UnstructuredMesh{3}, cell::Int, plane::PlaneCut; tol = 1.0e-12)

    classify_cell(mesh, cell, plane; tol)

Classify a cell with respect to a cutting plane.
Returns:
  - `:positive` if all nodes are on positive side (or on plane)
  - `:negative` if all nodes are on negative side (or on plane)
  - `:cut` if nodes span both sides

[docstring: clip_face_by_plane (src/meshes/CutCellMeshes/geometry.jl, line 136)]
signature: function clip_face_by_plane(

    clip_face_by_plane(face_nodes, node_points, plane; tol)

Clip a polygon (given by node indices) by a plane. Returns two sets of
polygon vertices: one for the positive side and one for the negative side.
Uses the Sutherland-Hodgman algorithm variant.

Returns (pos_poly, neg_poly) where each is a Vector{SVector{3, T}}.

[docstring: polygon_area (src/meshes/CutCellMeshes/geometry.jl, line 182)]
signature: function polygon_area(poly::Vector{SVector{3, T}}) where {T}

    polygon_area(poly)

Compute the area of a 3D planar polygon.

[docstring: polygon_centroid (src/meshes/CutCellMeshes/geometry.jl, line 203)]
signature: function polygon_centroid(poly::Vector{SVector{3, T}}) where {T}

    polygon_centroid(poly)

Compute the centroid of a 3D planar polygon.

[docstring: order_polygon_points (src/meshes/CutCellMeshes/geometry.jl, line 231)]
signature: function order_polygon_points(pts::Vector{SVector{3, T}}, normal::SVector{3, T}) where {T}

    order_polygon_points(pts, normal)

Order polygon points counter-clockwise when viewed from the direction of `normal`.

[docstring: project_to_plane (src/meshes/CutCellMeshes/geometry.jl, line 273)]
signature: function project_to_plane(pt::SVector{3, T}, plane::PlaneCut) where {T}

    project_to_plane(pt, plane)

Project a 3D point onto the cutting plane, returning 2D coordinates (u, v)
in a local coordinate system on the plane.

[docstring: project_polygon_to_2d (src/meshes/CutCellMeshes/geometry.jl, line 288)]
signature: function project_polygon_to_2d(polygon::Vector{SVector{3, T}}, plane::PlaneCut) where {T}

    project_polygon_to_2d(polygon, plane)

Project a 3D bounding polygon onto the cutting plane, returning 2D coordinates.

[docstring: point_in_polygon_2d (src/meshes/CutCellMeshes/geometry.jl, line 297)]
signature: function point_in_polygon_2d(pt::SVector{2, T}, polygon::Vector{SVector{2, T}}) where {T}

    point_in_polygon_2d(pt, polygon)

Check whether a 2D point lies inside a 2D polygon using the ray-casting algorithm.

[docstring: cell_centroid_in_bounding_polygon (src/meshes/CutCellMeshes/geometry.jl, line 319)]
signature: function cell_centroid_in_bounding_polygon(

    cell_centroid_in_bounding_polygon(mesh, cell, plane, bounding_polygon_2d)

Check whether a cell's centroid, when projected onto the cutting plane,
falls inside the 2D bounding polygon.

[docstring: cell_any_node_in_bounding_polygon (src/meshes/CutCellMeshes/geometry.jl, line 343)]
signature: function cell_any_node_in_bounding_polygon(

    cell_any_node_in_bounding_polygon(mesh, cell, plane, bounding_polygon_2d)

Check whether any of a cell's nodes, when projected onto the cutting plane,
falls inside the 2D bounding polygon. Used for the `clip_to_polygon` option
to include partially-inside cells.
