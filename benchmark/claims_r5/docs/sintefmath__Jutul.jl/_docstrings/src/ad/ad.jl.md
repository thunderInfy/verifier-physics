# Docstrings from src/ad/ad.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: number_of_entities (src/ad/ad.jl, line 6)]
signature: @inline number_of_entities(c::JutulAutoDiffCache)

Get number of entities a cache is defined on.

[docstring: number_of_entities (src/ad/ad.jl, line 12)]
signature: @inline number_of_entities(c::T) where {T <: AbstractVector}

Number of entities for vector stored in state (just the number of elements)

[docstring: number_of_entities (src/ad/ad.jl, line 17)]
signature: @inline number_of_entities(c::T) where {T <: AbstractArray}

Number of entities for matrix stored in state (convention is number of columns)

[docstring: get_entries (src/ad/ad.jl, line 24)]
signature: @inline function get_entries(e::JutulEquation)

Get the entries of the main autodiff cache for an equation.

Note: This only gets the .equation field's entries.

[docstring: convert_state_ad (src/ad/ad.jl, line 322)]
signature: function convert_state_ad(model, state, tag = nothing)

Convert a state containing variables as arrays of doubles
to a state where those arrays contain the same value as Dual types.
The dual type is currently taken from ForwardDiff.

[docstring: allocate_array_ad (src/ad/ad.jl, line 417)]
signature: function allocate_array_ad(n::R...; context::JutulContext = DefaultContext(), diag_pos = nothing, npartials = 1, kwarg...) where {R <: Integer}

    allocate_array_ad(n[, m]; <keyword arguments>)

Allocate vector or matrix as AD with optionally provided context and a specified non-zero on the diagonal.

# Arguments
- `n::Integer`: number of entries in vector, or number of rows if `m` is given.
- `m::Integer`: number of rows (optional)

# Keyword arguments
- `npartials = 1`: Number of partials derivatives to allocate for each element
- `diag_pos = nothing`: Indices of where to put entities on the diagonal (if any)

Other keyword arguments are passed onto `get_ad_entity_scalar`.

# Examples:

Allocate a vector with a single partial:
```julia-repl
julia> allocate_array_ad(2)
2-element Vector{ForwardDiff.Dual{nothing, Float64, 1}}:
 Dual{nothing}(0.0,0.0)
 Dual{nothing}(0.0,0.0)
```
Allocate a vector with two partials, and set the first to one:
```julia-repl
julia> allocate_array_ad(2, diag_pos = 1, npartials = 2)
2-element Vector{ForwardDiff.Dual{nothing, Float64, 2}}:
 Dual{nothing}(0.0,1.0,0.0)
 Dual{nothing}(0.0,1.0,0.0)
```
Set up a matrix with two partials, where the first column has partials [1, 0] and the second [0, 1]:
```julia-repl
julia> allocate_array_ad(2, 2, diag_pos = [1, 2], npartials = 2)
2×2 Matrix{ForwardDiff.Dual{nothing, Float64, 2}}:
 Dual{nothing}(0.0,1.0,0.0)  Dual{nothing}(0.0,1.0,0.0)
 Dual{nothing}(0.0,0.0,1.0)  Dual{nothing}(0.0,0.0,1.0)
```

[docstring: allocate_array_ad (src/ad/ad.jl, line 440)]
signature: function allocate_array_ad(v::AbstractVector; kwarg...)

    allocate_array_ad(v::AbstractVector, ...)
Convert vector to AD vector.

[docstring: allocate_array_ad (src/ad/ad.jl, line 451)]
signature: function allocate_array_ad(v::AbstractMatrix; kwarg...)

    allocate_array_ad(v::AbstractMatrix, ...)
Convert matrix to AD matrix.

[docstring: get_ad_entity_scalar (src/ad/ad.jl, line 470)]
signature: function get_ad_entity_scalar(v::T, npartials, diag_pos = nothing; diag_value = 1.0, tag = nothing) where {T <: Real}

    get_ad_entity_scalar(v::Real, npartials, diag_pos = nothing; <keyword_arguments>)

Get scalar with partial derivatives as AD instance.

# Arguments
- `v::Real`: Value of AD variable.
- `npartials`: Number of partial derivatives each AD instance holds.
- `diag_pos` = nothing: Position(s) of where to set 1 as the partial derivative instead of zero.

# Keyword arguments
- `tag = nothing`: Tag for AD instance. Two AD values of the different tag cannot interoperate to avoid perturbation confusion (see ForwardDiff documentation).

[docstring: update_values! (src/ad/ad.jl, line 493)]
signature: @inline function update_values!(v::AbstractArray{<:ForwardDiff.Dual{Tag}}, next::AbstractArray{<:Real}) where {Tag}

    update_values!(x, dx)

Replace values of `x` in-place by `y`, leaving `x` with the values of y and the partials of `x`.

[docstring: update_values! (src/ad/ad.jl, line 515)]
signature: @inline function update_values!(v::AbstractArray{<:Any}, next::AbstractArray{<:Any})

    update_values!(x, dx)

Replace values (for non-Real types, direct assignment)

[docstring: value (src/ad/ad.jl, line 570)]
signature: @inline function value(x::ForwardDiff.Dual{T, V, N}) where {T, V, N}

Take value of AD.

[docstring: value (src/ad/ad.jl, line 599)]
signature: function value(d::AbstractDict)

    value(d::Dict)
Call value on all elements of some Dict.

[docstring: as_value (src/ad/ad.jl, line 612)]
signature: @inline function as_value(x::AbstractArray)

Create a mapped array that produces only the values when indexed.

Only useful for AD arrays, otherwise it does nothing.

[docstring: get_entity_tag (src/ad/ad.jl, line 630)]
signature: get_entity_tag(basetag, entity)

    get_entity_tag(basetag, entity)

Combine a base tag (which can be nothing) with a entity to get a tag that
captures base tag + entity tag for use with AD initialization.
