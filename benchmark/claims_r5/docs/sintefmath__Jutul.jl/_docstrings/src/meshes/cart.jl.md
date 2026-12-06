# Docstrings from src/meshes/cart.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: CartesianMesh (src/meshes/cart.jl, line 30)]
signature: struct CartesianMesh{D, Δ, O, T} <: FiniteVolumeMesh

    CartesianMesh(dims, [Δ, [origin]])

Create a Cartesian mesh with dimensions specified by the `Tuple` `dims`.

# Arguments
- `dims::Tuple`: Number of grid cells in each direction. For example, `(nx, ny)` will give a 2D grids with `nx` cells in the x-direction.
- `Δ::Tuple=Tuple(ones(length(dims)))`: Equal length to `dims`. First option: A
`Tuple` of scalars where each entry is the length of each cell in that
direction. For example, specifying `(Δx, Δy) for a uniform grid with each grid
cell having area of `Δx*Δy`. Second option: A `Tuple` of vectors where each
entry contains the cell sizes in the direction.
- `origin=zeros(length(dims))`: The origin of the first corner in the grid.

# Examples
Generate a uniform 3D mesh that discretizes a domain of 2 by 3 by 5 units with 3 by 5 by 2 cells:
```julia-repl
julia> CartesianMesh((3, 5, 2), (2.0, 3.0, 5.0))
CartesianMesh (3D) with 3x5x2=30 cells
```

Generate a non-uniform 2D mesh:
```julia-repl
julia> CartesianMesh((2, 3), ([1.0, 2.0], [0.1, 3.0, 2.5]))
CartesianMesh (2D) with 2x3x1=6 cells
```

[docstring: dims (src/meshes/cart.jl, line 32)]
signature: dims::D

Tuple of dimensions (nx, ny, [nz])

[docstring: deltas (src/meshes/cart.jl, line 34)]
signature: deltas::Δ

Either a tuple of scalars (uniform grid) or a tuple of vectors (non-uniform grid)

[docstring: origin (src/meshes/cart.jl, line 36)]
signature: origin::O

Coordinate of lower left corner

[docstring: tags (src/meshes/cart.jl, line 38)]
signature: tags::T

Tags on cells/faces/nodes

[docstring: coord_offset (src/meshes/cart.jl, line 110)]
signature: coord_offset(pos, δ::Real)

Lower corner for one dimension, without any transforms applied

[docstring: cell_index (src/meshes/cart.jl, line 118)]
signature: function cell_index(g, pos::Tuple; throw = true)

    cell_index(g, pos)

Get linear (scalar) index of mesh cell from provided IJK tuple `pos`.

[docstring: cell_dims (src/meshes/cart.jl, line 140)]
signature: function cell_dims(g, pos)

    cell_dims(g, pos)::Tuple

Get physical cell dimensions of cell with index `pos` for grid `g`.
