# Docstrings from src/ad/local_ad.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: numerical_eltype (src/ad/local_ad.jl, line 118)]
signature: @inline function numerical_eltype(x::AbstractArray{T}) where {T}

    numerical_eltype(x::AbstractArray{T}) where T

Get the numerical eltype (i.e. the inner type of the element type that could
potentially be AD)

[docstring: numerical_type (src/ad/local_ad.jl, line 133)]
signature: @inline function numerical_type(::T) where {T <: Real}

    numerical_type(::T) where T

Get the numerical eltype (i.e. the inner type of the element type that could
potentially be AD). This function should be overloaded if you have a custom
type that wraps a numeric/potentially AD type.

[docstring: local_ad (src/ad/local_ad.jl, line 185)]
signature: @inline function local_ad(state, index, ad_tag)

    local_ad(state::T, index::I, ad_tag::∂T) where {T, I<:Integer, ∂T}

Create local_ad for state for index I of AD tag of type ad_tag
