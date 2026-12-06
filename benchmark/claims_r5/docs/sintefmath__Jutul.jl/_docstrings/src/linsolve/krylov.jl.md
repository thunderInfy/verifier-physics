# Docstrings from src/linsolve/krylov.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: GenericKrylov (src/linsolve/krylov.jl, line 34)]
signature: mutable struct GenericKrylov <: AbstractKrylov

    GenericKrylov(solver = :gmres; preconditioner = nothing; <kwarg>)

Solver that wraps `Krylov.jl` with support for preconditioning.
