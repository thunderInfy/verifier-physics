# Docstrings from src/linsolve/KASparseFactorizations.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: try_factorize (src/linsolve/KASparseFactorizations.jl, line 40)]
signature: function try_factorize(A::StaticSparsityMatrixCSR)

    try_factorize(A::StaticSparsityMatrixCSR)

Analyze the structural components of a square CSR matrix and compute a
pivoted LU when it decomposes into independent blocks of at most 32 rows.
The row limit applies to each block. The number of blocks is limited by the
index type and available memory, and a block of size `b` stores `b^2` factor
entries. Return `nothing` for patterns outside this path. Symbolic analysis
runs on the host once. `refactorize!` and `ldiv!` run on the matrix backend.
