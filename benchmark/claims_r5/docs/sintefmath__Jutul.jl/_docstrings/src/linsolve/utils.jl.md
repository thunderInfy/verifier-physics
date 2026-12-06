# Docstrings from src/linsolve/utils.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: unsafe_reinterpret (src/linsolve/utils.jl, line 109)]
signature: function unsafe_reinterpret(Vt::Type, v::Array, n)

    unsafe_reinterpret(Vt, v, n)

Unsafely reinterpret v as a n length vector of value type Vt
