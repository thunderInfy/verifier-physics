# Docstrings from src/meshes/CutCellMeshes/types.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: PlaneCut (src/meshes/CutCellMeshes/types.jl, line 7)]
signature: struct PlaneCut{T <: Real}

    PlaneCut(point, normal)

Define a planar cutting constraint by a point on the plane and a unit normal
vector. The normal defines the positive half-space.

[docstring: PolygonalSurface (src/meshes/CutCellMeshes/types.jl, line 29)]
signature: struct PolygonalSurface{T <: Real}

    PolygonalSurface(polygons, normals)

Define a cutting surface made up of multiple planar polygons. Each polygon is a
vector of 3D points (SVector{3}). If `normals` is omitted, they are computed
from the polygon vertices.

[docstring: polygon_normal (src/meshes/CutCellMeshes/types.jl, line 48)]
signature: function polygon_normal(poly::Vector{SVector{3, T}}) where {T}

    polygon_normal(poly)

Compute the unit normal of a planar polygon from its vertices using Newell's method.
