# Docstrings from src/Calculate/Calculate_0_gradient_venkat_limiter.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: Venkatakrishnan (src/Calculate/Calculate_0_gradient_venkat_limiter.jl, line 21)]
signature: struct Venkatakrishnan{T<:AbstractFloat}

    Venkatakrishnan(K=5.0)

Cell-based gradient limiter with the smooth limiter function of Venkatakrishnan (1995), selected with
`Schemes(limiter=Venkatakrishnan(K))`. Like `CellBased` it scales the cell gradient by one factor in
[0, 1] so that the values extrapolated to the faces stay within the minimum and maximum of the cell and its
face neighbours, but the factor is a smooth function of the ratio of allowed to extrapolated change instead of
`min(1, ratio)`. Limiting therefore starts gradually (the factor is 1 only from a ratio of 2) and does not
switch on and off from one iteration to the next.

`K ≥ 0` controls the threshold ε² = (K h)³ below which differences are not limited, with `h` the cell length
scale (cube root of the volume, square root of the area on 2D meshes). ε² is compared with squared differences of
the limited field, so its effect depends on the units of the field: for velocities and pressures in SI units
and cell sizes well below 1 m it is negligible unless `K` is large. `K = 0` limits all differences.
