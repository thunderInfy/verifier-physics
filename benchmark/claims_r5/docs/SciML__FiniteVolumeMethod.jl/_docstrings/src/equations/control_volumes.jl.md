# Docstrings from src/equations/control_volumes.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: get_cv_components (src/equations/control_volumes.jl, line 16)]
signature: @inline function get_cv_components(props, edge_index)

    get_cv_components(props, edge_index)

Get the quantities for a control volume edge interior to the associated triangulation,
relative to the `edge_index`th edge of the triangle corresponding to `props`.

# Outputs

  - `x`: The `x`-coordinate of the edge's midpoint.
  - `y`: The `y`-coordinate of the edge's midpoint.
  - `nx`: The `x`-component of the edge's normal vector.
  - `ny`: The `y`-component of the edge's normal vector.
  - `ℓ`: The length of the edge.

[docstring: get_boundary_cv_components (src/equations/control_volumes.jl, line 41)]
signature: @inline function get_boundary_cv_components(mesh, i, j)

    get_boundary_cv_components(tri::Triangulation, i, j)

Get the quantities for both control volume edges lying a boundary edge `(i, j)`.

# Outputs

  - `nx`: The `x`-component of the edge's normal vector.
  - `ny`: The `y`-component of the edge's normal vector.
  - `mᵢx`: The `x`-coordinate of the midpoint of the `i`th vertex and the edge's midpoint.
  - `mᵢy`: The `y`-coordinate of the midpoint of the `i`th vertex and the edge's midpoint.
  - `mⱼx`: The `x`-coordinate of the midpoint of the `j`th vertex and the edge's midpoint.
  - `mⱼy`: The `y`-coordinate of the midpoint of the `j`th vertex and the edge's midpoint.
  - `ℓᵢ`: Half the length of the boundary edge, which is the length of the control volume edge.
  - `T`: The triangle containing the boundary edge.
  - `props`: The [`TriangleProperties`](@ref) for `T`.
