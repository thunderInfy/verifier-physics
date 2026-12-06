# Docstrings from src/solvers/dgsem_unstructured/unstructured_sorted_boundary_types.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: UnstructuredSortedBoundaryTypes (src/solvers/dgsem_unstructured/unstructured_sorted_boundary_types.jl, line 16)]
signature: mutable struct UnstructuredSortedBoundaryTypes{N, BCs <: NTuple{N, Any},

    UnstructuredSortedBoundaryTypes

General struct to sort the boundary conditions by type and name for some unstructured meshes/solvers.
It stores a set of global indices for each boundary condition type and name to expedite computation
during the call to `calc_boundary_flux!`. The original `NamedTuple` of the boundary conditions
set by the user in the elixir file is also stored for printing.
