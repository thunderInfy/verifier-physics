# Docstrings from src/geometry.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: TriangleProperties (src/geometry.jl, line 21)]
signature: struct TriangleProperties

    TriangleProperties(shape_function_coefficients, cv_edge_midpoints, cv_edge_normals, cv_edge_lengths)

This is a struct for holding the properties of a control volume's intersection with a triangle.

# Fields

  - `shape_function_coefficients::NTuple{9,Float64}`: The shape function coefficients for the triangle.
  - `cv_edge_midpoints::NTuple{3,NTuple{2,Float64}}`: The midpoints of the control volume edges. If the triangle is `(i, j, k)`, then the edges are given in the order `(i, j)`, `(j, k)`, and `(k, i)`, where 'edge' refers to the edge joining e.g. the midpoint of the edge `(i, j)` to the centroid of the triangle.
  - `cv_edge_normals::NTuple{3,NTuple{2,Float64}}`: The normal vectors to the control volume edges, in the same order as in `cv_edge_midpoints`.
  - `cv_edge_lengths::NTuple{3,Float64}`: The lengths of the control volume edges, in the same order as in `cv_edge_midpoints`.

!!! notes

    The shape function coefficients are defined so that, if `s` are the coefficients and the triangle is `T = (i, j, k)`,
    with function values `u[i]`, `u[j]`, and `u[k]` at the vertices `i`, `j`, and `k`, respectively,
    then `αxₙ + βyₙ + γₙ = u[n]` for `n = i, j, k`, where `xₙ` and `yₙ` are the `x`- and `y`-coordinates of the `n`th vertex, respectively,
    `α = s₁u₁ + s₂u₂ + s₃u₃`, `β = s₄u₁ + s₅u₂ + s₆u₃`, and `γ = s₇u₁ + s₈u₂ + s₉u₃`.

[docstring: FVMGeometry (src/geometry.jl, line 44)]
signature: struct FVMGeometry{T, S}

    FVMGeometry(tri::Triangulation)

This is a constructor for the [`FVMGeometry`](@ref) struct, which holds the mesh and associated data for the PDE.

!!! note

    It is assumed that all vertices in `tri` are in the triangulation, meaning `v` is in `tri` for each `v` in `DelaunayTriangulation.each_point_index(tri)`.

# Fields

  - `triangulation`: The underlying `Triangulation` from DelaunayTriangulation.jl.
  - `triangulation_statistics`: The statistics of the triangulation.
  - `cv_volumes::Vector{Float64}`: A `Vector` of the volumes of each control volume.
  - `triangle_props::Dict{NTuple{3,Int},TriangleProperties}`: A `Dict` mapping the indices of each triangle to its [`TriangleProperties`].

[docstring: get_triangle_props (src/geometry.jl, line 61)]
signature: get_triangle_props(mesh::FVMGeometry, i, j, k)

    get_triangle_props(mesh, i, j, k)

Get the [`TriangleProperties`](@ref) for the triangle `(i, j, k)` in `mesh`.

[docstring: get_volume (src/geometry.jl, line 72)]
signature: get_volume(mesh::FVMGeometry, i)

    get_volume(mesh, i)

Get the volume of the `i`th control volume in `mesh`.

[docstring: get_point (src/geometry.jl, line 79)]
signature: function DelaunayTriangulation.get_point(mesh::FVMGeometry, i)

    get_point(mesh, i)

Get the `i`th point in `mesh`.
