# Docstrings from src/ext/klu_ext.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: KLUSolver (src/ext/klu_ext.jl, line 9)]
signature: mutable struct KLUSolver

    KLUSolver(; reuse_memory = true, check = true, max_size = 50000)

Direct solver using KLU for a `SparseMatrixCSC` Jacobian. Suitable for small
systems with a low fill ratio `nnz(L + U) / nnz(J)`. Requires `using KLU`.

[docstring: check_klu_availability (src/ext/klu_ext.jl, line 26)]
signature: function check_klu_availability(; throw = true)

    check_klu_availability(; throw = true)

Check if the KLU.jl extension is available. If `throw=true` this will be an error,
otherwise a Boolean indicating if the extension is available will be returned.
