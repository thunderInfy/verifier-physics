# Docstrings from src/utilities/sparse_coeffs.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: SparseCoeffs (src/utilities/sparse_coeffs.jl, line 9)]
signature: struct SparseCoeffs{S, m, C}

    SparseCoeffs(coefficients)

A mask for coefficients. Supports `getindex(::SparseCoeffs, ijk...)`
that forwards to coefficients, and `getindex(::Type{SparseCoeffs}, ijk...)`
that forwards (at compile time) to the mask, which behaves as a
BitArray of the coefficients.
