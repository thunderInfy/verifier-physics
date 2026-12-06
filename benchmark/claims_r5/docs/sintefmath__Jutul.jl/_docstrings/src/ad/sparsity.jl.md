# Docstrings from src/ad/sparsity.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: SparsityTracingWrapper (src/ad/sparsity.jl, line 44)]
signature: function SparsityTracingWrapper(x::AbstractArray{T, N}) where {T, N}

    SparsityTracingWrapper(x::AbstractArray{T, N}) where {T, N}

Create a sparsity tracing wrapper for a numeric array. This wrapped array
produces outputs that have the same value as the wrapped type, but contains a
SparsityTracing seeded value with seed equal to the column index (if matrix) or
linear index (if vector).
