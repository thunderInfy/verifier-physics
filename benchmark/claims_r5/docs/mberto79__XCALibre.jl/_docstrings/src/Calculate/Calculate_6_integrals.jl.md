# Docstrings from src/Calculate/Calculate_6_integrals.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: total_volume (src/Calculate/Calculate_6_integrals.jl, line 8)]
signature: function total_volume(mesh, config)

    total_volume(mesh, config) → Tf

Sum of all cell volumes in the mesh domain.  Runs on the mesh backend.

[docstring: volume_integral (src/Calculate/Calculate_6_integrals.jl, line 35)]
signature: volume_integral(phi, config)

    volume_integral(phi::ScalarField, config) → Tf
    volume_integral(phi::VectorField, config) → Vector{3}

Volume integral of a field: `∫ phi dV` (component-wise for vector fields).
Runs on the field's backend (CPU or GPU).

[docstring: weighted_volume_integral (src/Calculate/Calculate_6_integrals.jl, line 48)]
signature: function weighted_volume_integral(phi::ScalarField, weight_func::Func, config) where Func<:Function

    weighted_volume_integral(phi::ScalarField, weight_func, config) → Tf
    weighted_volume_integral(phi::VectorField, weight_func, config) → Vector{3}

`∫ phi(x) * w(x, y, z) dV` where `w = weight_func(x, y, z)` is evaluated at each
cell centroid (component-wise for vector fields).  Runs on the field's backend.
On GPU backends `weight_func` is compiled into the kernel, so it must not allocate, and it must
not read non-`const` globals or capture arrays. Capture parameters with `let`
(e.g. `w = let x0 = 0.5; (x, y, z) -> x - x0 end`) or use `const` globals; a named function
needs no `@inline`.

[docstring: volume_average (src/Calculate/Calculate_6_integrals.jl, line 82)]
signature: volume_average(phi::ScalarField, config)

    volume_average(phi::ScalarField, config) → Tf
    volume_average(phi::VectorField, config) → Vector{3}

Volume-averaged mean: `(∫ phi dV) / (∫ dV)`.
