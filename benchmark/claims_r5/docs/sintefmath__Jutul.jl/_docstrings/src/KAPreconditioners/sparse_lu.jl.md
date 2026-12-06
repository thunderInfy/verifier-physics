# Docstrings from src/KAPreconditioners/sparse_lu.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: KASparseLUFactor (src/KAPreconditioners/sparse_lu.jl, line 8)]
signature: struct KASparseLUFactor{V, I, B, R, C}

The portable sparse LU accepts a fixed CSR pattern. With pivoting enabled it
uses a dense factor buffer so row swaps can introduce arbitrary fill. Set
`pivoting=false` to use the sparse symbolic fill pattern without row swaps.
