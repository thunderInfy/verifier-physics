# Docstrings from src/Preprocess/setFields.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: setField_Box! (src/Preprocess/setFields.jl, line 15)]
signature: function setField_Box!(; mesh, field, value::F, min_corner::V, max_corner::V, config) where {F <: AbstractFloat, V <: AbstractVector}

    setField_Box!(; mesh, field, value::F, min_corner::V, max_corner::V, config)

Sets field values to `value` for all cells whose centre lies within the axis-aligned
box defined by `min_corner` and `max_corner`. Runs on the backend and workgroup set in
`config.hardware`.

Warning: if a cell's outer boundary extends outside the box but its centre lies
within it, that cell is still counted.

Returns the number of cells set.

[docstring: setField_Circle2D! (src/Preprocess/setFields.jl, line 54)]
signature: function setField_Circle2D!(; mesh, field, value::F, centre::V, radius::F, config) where {F <: AbstractFloat, V <: AbstractVector}

    setField_Circle2D!(; mesh, field, value::F, centre::V, radius::F, config)

Sets field values to `value` for cells whose centre is within `radius` of `centre`
(given as `[x, y]`, assumed to lie in the X-Y plane at z=0). The comparison is made
against each cell's full 3-D centre, so a cell whose centre has a non-zero z-offset
is measured with that offset intact — this is only exact for meshes lying in the
X-Y plane. Runs on the backend and workgroup set in `config.hardware`.

Returns the number of cells set.

[docstring: setField_Sphere3D! (src/Preprocess/setFields.jl, line 77)]
signature: function setField_Sphere3D!(; mesh, field, value::F, centre::V, radius::F, config) where {F <: AbstractFloat, V <: AbstractVector}

    setField_Sphere3D!(; mesh, field, value::F, centre::V, radius::F, config)

Sets field values to `value` for cells whose centre lies within `radius` of `centre`.
Runs on the backend and workgroup set in `config.hardware`.

Returns the number of cells set.

[docstring: setField_Expression! (src/Preprocess/setFields.jl, line 130)]
signature: function setField_Expression!(;

    setField_Expression!(; mesh, field, condition, value_true::F, value_false=nothing, config)

Assigns `value_true` to every cell whose centre `(x, y, z)` satisfies `condition(x, y, z)`.
If `value_false` is provided all other cells receive `value_false`; otherwise they are unchanged.
Runs on the backend and workgroup set in `config.hardware` (CPU or GPU). On GPU backends
`condition` is compiled into the kernel, so it must not allocate, and it must not read non-`const`
globals or capture arrays. Capture parameters with `let` (as below) or use `const` globals; a
named function needs no `@inline`.

Returns the number of cells where `condition` returned `true`.

# Example — Rayleigh-Taylor interface
```julia
interface = let Ly = 4.0, A = 0.05, λ = 1.0
    (x, y, z) -> y > Ly/2 + A * cos(2π * x / λ)
end
setField_Expression!(
    mesh      = mesh,
    field     = model.fluid.alpha,
    condition = interface,
    value_true  = 1.0,
    value_false = 0.0,
    config      = config,
)
```
