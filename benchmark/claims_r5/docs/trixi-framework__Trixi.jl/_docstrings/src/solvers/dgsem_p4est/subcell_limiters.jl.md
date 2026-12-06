# Docstrings from src/solvers/dgsem_p4est/subcell_limiters.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: get_boundary_outer_state (src/solvers/dgsem_p4est/subcell_limiters.jl, line 25)]
signature: @inline function get_boundary_outer_state(u_inner, t,

    get_boundary_outer_state(u_inner, t,
                             boundary_condition::BoundaryConditionDirichlet,
                             normal_direction
                             mesh, equations, dg, cache, indices...)
For subcell limiting, the calculation of local bounds for non-periodic domains requires the boundary
outer state. This function returns the boundary value  for [`BoundaryConditionDirichlet`](@ref) at
time `t` and for node with spatial indices `indices` at the boundary with `normal_direction`.

Should be used together with [`P4estMesh`](@ref).

!!! warning "Experimental implementation"
    This is an experimental feature and may change in future releases.
