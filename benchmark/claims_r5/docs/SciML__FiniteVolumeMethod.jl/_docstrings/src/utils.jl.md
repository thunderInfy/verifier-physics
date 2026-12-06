# Docstrings from src/utils.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: pl_interpolate (src/utils.jl, line 23)]
signature: function pl_interpolate(prob, T, u, x, y)

    pl_interpolate(prob, T, u, x, y)

Given a `prob <: AbstractFVMProblem`, a triangle `T` containing a point `(x, y)`,
and a set of function values `u` at the corresponding nodes of `prob`, interpolates
the solution at the point `(x, y)` using piecewise linear interpolation.

[docstring: two_point_interpolant (src/utils.jl, line 36)]
signature: function two_point_interpolant(mesh, u::AbstractVector, i, j, mx, my)

    two_point_interpolant(mesh, u, i, j, mx, my)

Given a `mesh <: FVMGeometry`, a set of function values `u` at the nodes of `mesh`,
and a point `(mx, my)` on the line segment between the nodes `i` and `j`,
interpolates the solution at the point `(mx, my)` using two-point interpolation.
